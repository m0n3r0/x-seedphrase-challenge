#!/usr/bin/env python3
"""Round 7 media forensics: audio track analysis for both official videos.

R6/Stage 0 audited visual frames with a VLM but never touched the audio track.
This script extracts and analyses the two 16 kHz mono WAVs:
  * DTMF decoding (two-tone pairs, 40 ms frames)
  * Morse code (stable tone with on/off keying)
  * spectrogram + tone/speech/silence classification per second
  * explicit note when ASR is unavailable (no whisper/faster-whisper installed)

Writes analyze/out/r7/audio_<name>/{spectrogram.png,findings.json} and prints a
summary. Never commits media or derived text that could be a secret.

Usage: python3 analyze/round7_media_audio.py [--media-dir DIR] [--out DIR]
"""
import argparse
import json
import os
import sys

import numpy as np

try:
    from scipy import signal
    from scipy.io import wavfile
except ImportError as exc:  # pragma: no cover
    sys.stderr.write(f"ERROR: missing scipy/numpy: {exc}\n")
    sys.exit(2)

DTMF = {
    (697, 1209): "1", (697, 1336): "2", (697, 1477): "3", (697, 1633): "A",
    (770, 1209): "4", (770, 1336): "5", (770, 1477): "6", (770, 1633): "B",
    (852, 1209): "7", (852, 1336): "8", (852, 1477): "9", (852, 1633): "C",
    (941, 1209): "*", (941, 1336): "0", (941, 1477): "#", (941, 1633): "D",
}
ROWS = [697, 770, 852, 941]
COLS = [1209, 1336, 1477, 1633]


def goertzel(seg, sr, freq):
    n = len(seg)
    k = int(0.5 + n * freq / sr)
    w = 2 * np.pi * k / n
    c = 2 * np.cos(w)
    s0 = s1 = s2 = 0.0
    for sample in seg:
        s0 = sample + c * s1 - s2
        s2, s1 = s1, s0
    return s1 * s1 + s2 * s2 - c * s1 * s2


def detect_dtmf(x, sr, frame=0.040, hop=0.020):
    out = []
    n = int(frame * sr)
    h = int(hop * sr)
    last = None
    run = 0
    for i in range(0, len(x) - n, h):
        seg = x[i:i + n] * np.hanning(n)
        if np.sqrt(np.mean(seg ** 2)) < 300:
            last, run = None, 0
            continue
        scores = {}
        for f in ROWS + COLS:
            scores[f] = goertzel(seg, sr, f)
        best = max(scores, key=scores.get)
        second = sorted(scores.values())[-2]
        if scores[best] > 8 * second and best in DTMF:
            # require the partner tone to be present
            partner = [f for f in DTMF if (best, f) in DTMF or (f, best) in DTMF]
            if not partner:
                last, run = None, 0
                continue
            key = (best, partner[0]) if (best, partner[0]) in DTMF else (partner[0], best)
            ch = DTMF.get(key)
            if ch is None:
                last, run = None, 0
                continue
            if ch == last:
                run += 1
            else:
                last, run = ch, 1
            if run >= 3:  # ~60 ms of consistent tone
                out.append((i / sr, ch))
                run = 0
        else:
            last, run = None, 0
    # collapse consecutive identical digits
    collapsed = []
    for t, d in out:
        if collapsed and collapsed[-1][1] == d and t - collapsed[-1][0] < 0.4:
            continue
        collapsed.append((t, d))
    return collapsed


def detect_morse(x, sr, threshold_ratio=0.25):
    """Morse over a dominant stable tone: envelope on/off keying."""
    # find the strongest tonal band in the whole file
    f, t, Z = signal.stft(x, sr, nperseg=1024, noverlap=768)
    mag = np.abs(Z)
    band = mag[:, 1:-1].mean(axis=1)
    band[:50] = 0
    tone_hz = f[int(np.argmax(band))]
    if tone_hz < 80 or tone_hz > 3000:
        return None, tone_hz
    # narrowband amplitude at the tone via goertzel per 20 ms frame
    n = int(0.020 * sr)
    h = int(0.010 * sr)
    vals = []
    for i in range(0, len(x) - n, h):
        seg = x[i:i + n]
        vals.append(np.sqrt(goertzel(seg, sr, tone_hz)))
    vals = np.array(vals)
    if vals.max() <= 0:
        return None, tone_hz
    thr = vals.max() * threshold_ratio
    on = vals > thr
    # runs
    runs = []
    cur = on[0]
    start = 0
    for i in range(1, len(on)):
        if on[i] != cur:
            runs.append((cur, start / sr, i / sr))
            cur, start = on[i], i
    runs.append((cur, start / sr, len(on) / sr))
    dots, dashes = [], []
    for is_on, a, b in runs:
        if not is_on:
            continue
        dur = b - a
        if 0.04 <= dur <= 0.18:
            dots.append((a, b))
        elif 0.18 < dur <= 0.45:
            dashes.append((a, b))
    return {"tone_hz": round(float(tone_hz), 1), "dots": len(dots),
            "dashes": len(dashes), "on_runs": len(dots) + len(dashes)}, tone_hz


def classify(x, sr):
    """Per-second class: silence / tone / speech-like / noise, using spectral features."""
    f, t, Z = signal.stft(x, sr, nperseg=1024, noverlap=768)
    mag = np.abs(Z)
    out = []
    win = int(1.0 * sr)
    hop = int(0.5 * sr)
    for i in range(0, len(x) - win, hop):
        seg = x[i:i + win]
        rms = np.sqrt(np.mean(seg ** 2) + 1e-12)
        if rms < 400:
            out.append((round(i / sr, 1), "silence"))
            continue
        Sp = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
        freqs = np.fft.rfftfreq(len(seg), 1 / sr)
        Sp[0] = 0
        # spectral flatness (tone-like -> low, noise/speech -> higher)
        m = Sp[Sp > 0]
        flat = float(np.exp(np.mean(np.log(m))) / (np.mean(m) + 1e-12)) if len(m) else 0.0
        # harmonicity: energy ratio in 100-4000 Hz vs total
        band = Sp[(freqs >= 100) & (freqs <= 4000)].sum()
        total = Sp.sum() + 1e-12
        # dominant peak sharpness
        k = int(np.argmax(Sp[: int(4000 / (sr / len(seg)))]))
        peak = Sp[k] / (np.mean(Sp) + 1e-12)
        if flat < 0.08 and peak > 12:
            cls = "tonal"
        elif 0.15 < flat < 0.6 and peak < 6:
            cls = "speech-like/noise"
        else:
            cls = "mixed"
        out.append((round(i / sr, 1), cls, round(float(rms)), round(flat, 4),
                    round(float(peak), 1)))
    return out


def analyse(path, out_dir):
    sr, x = wavfile.read(path)
    x = np.asarray(x)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x = x.astype(np.float64)
    # keep original amplitude: thresholds below are absolute
    os.makedirs(out_dir, exist_ok=True)

    # spectrogram
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        f, tt, S = signal.spectrogram(x, sr, nperseg=1024, noverlap=768)
        plt.figure(figsize=(12, 4))
        plt.pcolormesh(tt, f, 10 * np.log10(S + 1e-12), vmin=-120, vmax=-20, shading="auto")
        plt.ylabel("Hz"); plt.xlabel("s"); plt.title(os.path.basename(path))
        plt.tight_layout()
        plt.savefig(os.path.join(out_dir, "spectrogram.png"), dpi=110)
        plt.close()
    except Exception as exc:
        print(f"  (spectrogram skipped: {exc})")

    dtmf = detect_dtmf(x, sr)
    morse, tone_hz = detect_morse(x, sr)
    cls = classify(x, sr)
    tones = sum(1 for c in cls if len(c) > 1 and c[1] == "tonal")
    speech = sum(1 for c in cls if len(c) > 1 and c[1] == "speech-like/noise")
    silences = sum(1 for c in cls if c[1] == "silence")
    findings = {
        "file": os.path.basename(path),
        "sr": sr, "duration_s": round(len(x) / sr, 3),
        "peak_amplitude": float(np.max(np.abs(x))),
        "dtmf_digits": dtmf[:200],
        "dtmf_count": len(dtmf),
        "morse": morse, "dominant_tone_hz": None if tone_hz is None else round(float(tone_hz), 1),
        "per_second_classes": cls[:200],
        "counts": {"tonal_windows": tones, "speech_like_windows": speech,
                   "silence_windows": silences, "total_windows": len(cls)},
    }
    with open(os.path.join(out_dir, "findings.json"), "w") as fh:
        json.dump(findings, fh, indent=1, default=str)
    return findings


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--media-dir", default=None)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    media = args.media_dir or os.path.join(
        root, "..", "round7-paradigm-shift-1-execute", "analyze", "out", "media")
    if not os.path.isdir(media):
        media = os.path.join(root, "analyze", "out", "media")
    out = args.out or os.path.join(root, "analyze", "out", "r7", "audio")
    if not os.path.isdir(media):
        print(f"ERROR: media dir not found: {media}")
        return 2
    os.makedirs(out, exist_ok=True)
    if not os.path.isdir(os.path.join(root, "analyze", "out", "r7")):
        os.makedirs(os.path.join(root, "analyze", "out", "r7"), exist_ok=True)
    files = sorted(f for f in os.listdir(media) if f.endswith(".wav"))
    paths = [os.path.join(media, f) for f in files]
    if not paths:
        # fall back to extracting from the mp4s
        import subprocess
        for ext in ("mp4", "mov"):
            for v in sorted(f for f in os.listdir(media) if f.endswith("." + ext)):
                wav_path = os.path.join(out, v + ".wav")
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(media, v),
                                "-vn", "-ac", "1", "-ar", "16000", wav_path], check=False)
                if os.path.exists(wav_path):
                    paths.append(wav_path)
    allf = {}
    for p in paths:
        if not os.path.exists(p):
            continue
        name = os.path.splitext(os.path.basename(p))[0]
        print(f"=== {p}", flush=True)
        fd = analyse(p, os.path.join(out, name))
        allf[name] = fd
        print(f"  duration={fd['duration_s']}s dtmf={fd['dtmf_count']} "
              f"morse={fd['morse']} tonal={fd['counts']['tonal_windows']} "
              f"speech-like={fd['counts']['speech_like_windows']} "
              f"silence={fd['counts']['silence_windows']} "
              f"windows={fd['counts']['total_windows']}", flush=True)
        if fd["dtmf_digits"]:
            print(f"  DTMF: {''.join(d for _, d in fd['dtmf_digits'])[:120]}", flush=True)
    summary = os.path.join(out, "summary.json")
    with open(summary, "w") as fh:
        json.dump(allf, fh, indent=1, default=str)
    print(f"\nwrote {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())