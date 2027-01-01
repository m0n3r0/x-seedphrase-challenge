#!/usr/bin/env python3
"""Round 8 new-modality lead: ASR transcription of both official videos.

Scope (order round8-asr-audio):
  1. Re-fetch H0VkB2cHjIxNcHpl.mp4 (59s) and fZdJXoKtF5CDgfdL.mp4 (9s) via
     api.fxtwitter.com/inno_sol/status/<id> media, with tweet HTML fallback;
     log exact URLs / HTTP / bytes.
  2. ffprobe audio stream, extract 16 kHz mono WAV, transcribe with faster-whisper
     (base + small) installed in a scratch venv (never committed).
  3. Filter transcript tokens to exact BIP39 English words, union with the 11
     corkboard anchors, and run a bounded candidate expansion
     (<= 2,000,000 derivations, <= 900 s total) against the capture-only
     917,196-entropy zero-repeat manifest using exact SLIP-0010
     m/44'/501'/0'/0' pubkey equality only. Stop on an exact match.
  4. If no audio stream, no ASR install, or no new BIP39 word, record an
     explicit capability gap with 0 derivations.

Usage:
  python3 analyze/round8_asr_verify.py --asr-python /path/to/scratch/venv/bin/python
  python3 analyze/round8_asr_verify.py --selftest

Exit 0 = completed/negative, 3 = capability gap (no audio/ASR/new word),
4 = exact match (recorded gitignored in analyze/out/r8/found.txt), 2 = setup error.
"""
import argparse
import itertools
import json
import multiprocessing as mp
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# --asr-worker runs in the scratch ASR venv, which has no crypto deps.
if "--asr-worker" not in sys.argv:
    try:
        import round5_verify as r5
        import round6_verify as r6
        import round7_permute_verify as r7p
    except ImportError as exc:
        sys.stderr.write(f"ERROR: missing required crypto dependency: {exc}\n")
        sys.exit(2)
else:
    r5 = r6 = r7p = None

from manifest_guard import (  # noqa: E402  (stdlib-only fail-closed manifest guard)
    ManifestGuardError,
    load_r1_r6_manifest,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "analyze", "out", "r8")
FOUND_FILE = os.path.join(OUT_DIR, "found.txt")
MAIN_FOUND_FILE = os.path.join(os.path.dirname(ROOT), "analyze", "out", "r8", "found.txt")
R7_FOUND_FILE = os.path.join(ROOT, "analyze", "out", "r7", "found.txt")
MAIN_R7_FOUND_FILE = os.path.join(os.path.dirname(ROOT), "analyze", "out", "r7", "found.txt")

if r6 is not None:
    TARGET = r6.TARGET
    TARGET_BYTES = r6.TARGET_BYTES
    CORK_EXACT_11 = r6.CORK_EXACT_11
    BIP39_SET = set(r6.WORDLIST)
else:
    TARGET = TARGET_BYTES = CORK_EXACT_11 = BIP39_SET = None
MAX_DERIVATIONS = 2_000_000
MAX_SECONDS = 900
RETRIEVAL_TIMEOUT = 60
USER_AGENT = "Mozilla/5.0 (compatible; round8-asr-verify/1.0)"

OFFICIAL_VIDEOS = [
    {"name": "H0VkB2cHjIxNcHpl.mp4", "tweet": "2138698716211257439",
     "expected_s": 59.0},
    {"name": "fZdJXoKtF5CDgfdL.mp4", "tweet": "2138682599203639712",
     "expected_s": 9.056},
]

_W = {}


def _w_init(target_bytes):
    _W["target"] = target_bytes


def _check_slip0010(seed, target_bytes):
    """Exact SLIP-0010 m/44'/501'/0'/0' pubkey equality; returns mode or None."""
    mk, mc = r6.master_key(seed)
    k44, c44 = r6.derive_child(mk, mc, 44 | r6.HARDENED)
    k501, c501 = r6.derive_child(k44, c44, 501 | r6.HARDENED)
    k0, c0 = r6.derive_child(k501, c501, 0 | r6.HARDENED)
    k00h, _ = r6.derive_child(k0, c0, 0 | r6.HARDENED)
    if r6._ed25519_pub_bytes(k00h) == target_bytes:
        return "m/44'/501'/0'/0'"
    return None


def _w_batch(batch):
    """Batch = list of (phrase, ent16). Exact SLIP-0010 m/44'/501'/0'/0' only."""
    target = _W["target"]
    pbkdf2 = r6._pbkdf2_sha512
    hits = []
    for phrase, _ent in batch:
        seed = pbkdf2(phrase.encode("utf-8"), b"mnemonic")
        if _check_slip0010(seed, target) is not None:
            hits.append((phrase, "m/44'/501'/0'/0'"))
    return hits


def _batch_iter(candidates, size):
    buf = []
    for item in candidates:
        buf.append(item)
        if len(buf) >= size:
            yield buf
            buf = []
    if buf:
        yield buf


def existing_match():
    for path in (FOUND_FILE, MAIN_FOUND_FILE, R7_FOUND_FILE, MAIN_R7_FOUND_FILE):
        if os.path.isfile(path):
            return path
    return None


def _get(url, timeout=RETRIEVAL_TIMEOUT):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read(), time.time() - t0, None
    except urllib.error.HTTPError as exc:
        return exc.code, b"", time.time() - t0, f"HTTPError {exc.code}"
    except Exception as exc:
        return 0, b"", time.time() - t0, f"{type(exc).__name__}: {exc}"


def _pick_video_url(tweet_obj, name):
    """Return the 1080p MP4 URL from fxtwitter media.all, or None."""
    media = tweet_obj.get("media", {}).get("all", [])
    for item in media:
        if item.get("type") == "video" and name in str(item.get("url", "")):
            return item["url"], item.get("duration"), item.get("width"), item.get("height")
    for item in media:
        if item.get("type") == "video":
            return item.get("url"), item.get("duration"), item.get("width"), item.get("height")
    return None, None, None, None


def fetch_media(scratch_dir, log):
    """Re-fetch both official videos via fxtwitter media, HTML fallback."""
    media_dir = os.path.join(scratch_dir, "media")
    os.makedirs(media_dir, exist_ok=True)
    paths = {}
    for spec in OFFICIAL_VIDEOS:
        name, tid = spec["name"], spec["tweet"]
        api_url = f"https://api.fxtwitter.com/inno_sol/status/{tid}"
        status, body, dt, err = _get(api_url)
        entry = {"name": name, "tweet_id": tid, "api_url": api_url,
                  "api_http": status, "api_bytes": len(body), "api_seconds": round(dt, 2),
                  "api_error": err}
        video_url = None
        if status == 200 and body[:1] == b"{":
            try:
                obj = json.loads(body.decode("utf-8", "replace"))
                video_url, dur, w, h = _pick_video_url(obj.get("tweet", {}), name)
                entry.update({"video_duration": dur, "width": w, "height": h})
            except Exception as exc:
                entry["api_error"] = f"json: {exc}"
        if video_url is None:
            html_url = f"https://x.com/inno_sol/status/{tid}"
            hstatus, hbody, hdt, herr = _get(html_url)
            entry["html_url"] = html_url
            entry["html_http"] = hstatus
            entry["html_bytes"] = len(hbody)
            m = re.search(r'https://video\.twimg\.com/[^"\\ ]+' + re.escape(name) + r'[^"\\ ]*',
                          hbody.decode("utf-8", "replace"))
            if m:
                video_url = m.group(0).replace("\\u0026", "&").replace("\\/", "/")
        entry["video_url"] = video_url
        if video_url:
            vstatus, vbody, vdt, verr = _get(video_url)
            entry["video_http"] = vstatus
            entry["video_bytes"] = len(vbody)
            entry["video_seconds"] = round(vdt, 2)
            entry["video_error"] = verr
            if vstatus == 200 and len(vbody) > 100_000:
                path = os.path.join(media_dir, name)
                with open(path, "wb") as fh:
                    fh.write(vbody)
                entry["local_path"] = path
                paths[name] = path
        print(f"FETCH {name} api={status} video={entry.get('video_http')} "
              f"bytes={entry.get('video_bytes', 0)} url={video_url}", flush=True)
        log.append(entry)
    return paths


def probe_and_extract(paths, scratch_dir, log):
    """ffprobe audio streams; extract 16 kHz mono WAVs. Returns (wavs, audio_log)."""
    wavs = {}
    for name, path in paths.items():
        cmd = ["ffprobe", "-v", "error", "-show_entries",
               "stream=index,codec_type,codec_name,sample_rate,channels,bit_rate,duration",
               "-show_entries", "format=duration,size", "-of", "json", path]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        info = json.loads(p.stdout) if p.returncode == 0 else {}
        streams = info.get("streams", [])
        audio = [s for s in streams if s.get("codec_type") == "audio"]
        entry = {"name": name, "ffprobe_rc": p.returncode, "streams": streams,
                 "audio_streams": audio, "format": info.get("format", {})}
        log.append(entry)
        print(f"FFPROBE {name} streams={len(streams)} audio={len(audio)} "
              f"codec={audio[0].get('codec_name') if audio else None} "
              f"sr={audio[0].get('sample_rate') if audio else None}", flush=True)
        if not audio:
            continue
        wav_path = os.path.join(scratch_dir, "wav_" + name.replace(".mp4", ".wav"))
        cmd = ["ffmpeg", "-y", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", wav_path]
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if p.returncode == 0 and os.path.isfile(wav_path):
            wavs[name] = wav_path
            entry["wav"] = wav_path
            entry["wav_bytes"] = os.path.getsize(wav_path)
        else:
            entry["ffmpeg_error"] = p.stderr.strip()[:400]
    return wavs


# ---- ASR worker mode (run under the scratch venv's python) ----
def asr_worker(args):
    """Transcribe WAVs with faster-whisper; write JSON to --asr-out."""
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        sys.stderr.write(f"ASR_UNAVAILABLE: faster_whisper not installed: {exc}\n")
        return 3
    os.makedirs(args.asr_out, exist_ok=True)
    wavs = json.loads(args.asr_wavs)
    models = [m.strip() for m in args.models.split(",") if m.strip()]
    results = []
    for size in models:
        t0 = time.time()
        model = WhisperModel(size, device="cpu", compute_type="int8",
                             download_root=args.model_root)
        print(f"ASR loaded {size} in {time.time() - t0:.1f}s", flush=True)
        for name, wav in wavs.items():
            for mode in ("auto", "forced_en"):
                t1 = time.time()
                kwargs = {"beam_size": 5, "vad_filter": False}
                if mode == "forced_en":
                    kwargs.update({"language": "en", "no_speech_threshold": 0.99,
                                   "compression_ratio_threshold": 10.0,
                                   "log_prob_threshold": -10.0,
                                   "condition_on_previous_text": False})
                segs, info = model.transcribe(wav, **kwargs)
                out = [{"start": round(s.start, 2), "end": round(s.end, 2),
                        "text": s.text.strip(), "avg_logprob": round(s.avg_logprob, 3),
                        "no_speech_prob": round(s.no_speech_prob, 3)} for s in segs]
                rec = {"model": size, "mode": mode, "video": name, "wav": wav,
                       "language": info.language,
                       "language_probability": round(info.language_probability, 3),
                       "seconds": round(time.time() - t1, 1), "segments": out}
                results.append(rec)
                print(f"ASR {size}/{mode} {name}: lang={rec['language']} "
                      f"p={rec['language_probability']} segs={len(out)} "
                      f"({rec['seconds']}s)", flush=True)
        del model
    with open(os.path.join(args.asr_out, "transcripts.json"), "w") as fh:
        json.dump(results, fh, indent=1)
    return 0


def run_asr(wavs, asr_python, scratch_dir, out_dir, models, deadline):
    """Invoke the ASR worker in the scratch venv with a bounded deadline."""
    if not asr_python or not os.path.isfile(asr_python):
        print("CAPABILITY GAP: no ASR python/venv installed; 0 derivations.", flush=True)
        return None, 3
    worker = os.path.abspath(__file__)
    cmd = [asr_python, worker, "--asr-worker", "--asr-out", out_dir,
           "--models", models, "--model-root", os.path.join(scratch_dir, "models"),
           "--asr-wavs", json.dumps(wavs)]
    remaining = max(10, int(deadline - time.time()))
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=remaining)
    except subprocess.TimeoutExpired:
        print(f"ASR timed out after {remaining}s", flush=True)
        return None, 3
    print(p.stdout.strip(), flush=True)
    if p.returncode != 0:
        print(p.stderr.strip()[:1000], flush=True)
        return None, 3
    with open(os.path.join(out_dir, "transcripts.json")) as fh:
        return json.load(fh), 0


def tokenize_transcripts(transcripts):
    """Return per-record and aggregate exact BIP39 words."""
    records = []
    for rec in transcripts:
        toks = []
        for seg in rec["segments"]:
            toks.extend(re.findall(r"[A-Za-z]+", seg["text"].lower()))
        bip = sorted(set(t for t in toks if t in BIP39_SET))
        records.append({"model": rec["model"], "mode": rec["mode"], "video": rec["video"],
                        "language": rec["language"], "segments": len(rec["segments"]),
                        "tokens": len(toks), "bip39": bip,
                        "new": sorted(set(bip) - set(CORK_EXACT_11))})
    auto = sorted(set(w for r in records if r["mode"] == "auto" for w in r["bip39"]))
    forced = sorted(set(w for r in records if r["mode"] == "forced_en" for w in r["bip39"]))
    all_bip = sorted(set(auto) | set(forced))
    return records, auto, forced, all_bip


def candidate_stream(new_words, seen, stats, t0, deadline, max_derivations):
    """Bounded 12-word expansion containing >=1 new BIP39 word, zero-repeat."""
    def emit(idxs12):
        """Return [(phrase, ent16)] or None when the budget is exhausted."""
        if time.time() > deadline or stats["derivations"] >= max_derivations:
            return None
        stats["raw"] += 1
        ent = r6.entropy_if_valid_12(idxs12)
        if ent is None or ent in seen:
            return []
        seen.add(ent)
        stats["valid"] += 1
        stats["derivations"] += 1
        return [(r6.idxs_to_phrase(idxs12), ent)]

    base = [r6.WIDX[w] for w in CORK_EXACT_11]
    duck = r6.WIDX["duck"]
    orders = [tuple(base), (duck,) + tuple(w for w in base if w != duck),
               tuple(reversed(base)), tuple(sorted(base))]
    new_idx = [r6.WIDX[w] for w in new_words]

    # Phase 1: insert each new word into all 12 positions of canonical anchor orders.
    for w in new_idx:
        for order in orders:
            for pos in range(12):
                idxs12 = order[:pos] + (w,) + order[pos:]
                yield from emit(idxs12)

    # Phase 2: C(13,11) x 4 orders x 2048-slot completions, requiring >=1 new word.
    pinned = sorted(set(base) | set(new_idx))
    new_set = set(new_idx)
    for combo in itertools.combinations(pinned, 11):
        if time.time() > deadline or stats["derivations"] >= max_derivations:
            return
        for _order in orders:
            used = set(combo)
            tail_free = [w for w in CORK_EXACT_11 if r6.WIDX[w] not in used]
            if len(tail_free) < 4:
                continue
            prefix11 = tuple(combo) + tuple(r6.WIDX[w] for w in tail_free[:4])
            if not (set(prefix11) & new_set):
                continue
            for _ent, idxs12 in r6.complete_slot_indices(prefix11, 11):
                items = emit(idxs12)
                if items is None:
                    return
                yield from items


def run_sweep(candidates, workers, deadline):
    ctx = mp.get_context("fork")
    pool = ctx.Pool(workers, initializer=_w_init, initargs=(TARGET_BYTES,))
    try:
        for res in pool.imap_unordered(_w_batch, _batch_iter(candidates, 1000), chunksize=1):
            if res:
                return res[0]
            if time.time() > deadline:
                break
    finally:
        pool.terminate()
        pool.join()
    return None


def selftest():
    """Plant a checksum-valid 11-anchor + new-word phrase and prove the full path finds it."""
    import base58
    anchor_idx = [r6.WIDX[w] for w in CORK_EXACT_11]
    completions = r6.complete_slot_indices(anchor_idx, 11)
    ent, idxs12 = next((e, ix) for e, ix in completions
                       if r6.WORDLIST[ix[11]] not in CORK_EXACT_11)
    phrase = r6.idxs_to_phrase(idxs12)
    new_word = r6.WORDLIST[idxs12[11]]
    target = r5.derive_mode_pubkey(phrase, "", "m/44'/501'/0'/0'")
    seed = r6._pbkdf2_sha512(phrase.encode("utf-8"), b"mnemonic")
    hit = _check_slip0010(seed, base58.b58decode(target))
    if hit != "m/44'/501'/0'/0'":
        print(f"SELFTEST FAIL: planted phrase not found (hit={hit})")
        return 1
    global TARGET_BYTES
    old = TARGET_BYTES
    TARGET_BYTES = base58.b58decode(target)
    try:
        stats = {"raw": 0, "valid": 0, "derivations": 0}
        gen = candidate_stream([new_word], set(), stats, time.time(),
                                time.time() + 60, 1000)
        hit2 = run_sweep(gen, 4, time.time() + 60)
        if hit2 and hit2[0] == phrase:
            print(f"SELFTEST OK: exact SLIP-0010 m/44'/501'/0'/0' match "
                  f"(raw={stats['raw']}, valid={stats['valid']}, new_word={new_word})")
            return 0
        print(f"SELFTEST FAIL: worker did not find planted phrase (raw={stats['raw']})")
        return 1
    finally:
        TARGET_BYTES = old


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--asr-python", default=os.environ.get("ASR_PYTHON", ""))
    ap.add_argument("--scratch-dir", default=os.path.join(
        os.environ.get("TMPDIR", "/tmp"), "r8asr"))
    ap.add_argument("--models", default="base,small")
    ap.add_argument("--max-seconds", type=float, default=MAX_SECONDS)
    ap.add_argument("--max-derivations", type=int, default=MAX_DERIVATIONS)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--transcripts", default="",
                    help="reuse a transcripts.json produced by this script's ASR worker")
    ap.add_argument("--selftest", action="store_true")
    # Internal ASR worker args (invoked under the scratch venv python).
    ap.add_argument("--asr-worker", action="store_true")
    ap.add_argument("--asr-out", default="")
    ap.add_argument("--model-root", default="")
    ap.add_argument("--asr-wavs", default="{}")
    args = ap.parse_args()

    if args.asr_worker:
        return asr_worker(args)
    if args.selftest:
        return selftest()

    t_start = time.time()
    deadline = t_start + args.max_seconds
    os.makedirs(OUT_DIR, exist_ok=True)
    m = existing_match()
    if m:
        print(f"EXACT MATCH already recorded ({m}); stopping all phases.", flush=True)
        return 4
    print(f"target={TARGET}", flush=True)
    print("found.txt check: no exact match", flush=True)

    log = {"target": TARGET, "asr_python": args.asr_python, "models": args.models,
           "fetch": [], "probe": [], "transcripts": [], "tokenize": {},
           "manifest": {}, "sweep": {}, "result": None}
    scratch_dir = os.path.abspath(args.scratch_dir)
    os.makedirs(scratch_dir, exist_ok=True)

    paths = fetch_media(scratch_dir, log["fetch"])
    if len(paths) != len(OFFICIAL_VIDEOS):
        log["result"] = "capability_gap_no_video"
        with open(os.path.join(OUT_DIR, "asr_result.json"), "w") as fh:
            json.dump(log, fh, indent=1)
        print("CAPABILITY GAP: could not re-fetch both official videos; 0 derivations.", flush=True)
        return 3

    wavs = probe_and_extract(paths, scratch_dir, log["probe"])
    if len(wavs) != len(OFFICIAL_VIDEOS):
        log["result"] = "capability_gap_no_audio_stream"
        with open(os.path.join(OUT_DIR, "asr_result.json"), "w") as fh:
            json.dump(log, fh, indent=1)
        print("CAPABILITY GAP: at least one video has no audio stream; 0 derivations.", flush=True)
        return 3

    if args.transcripts:
        with open(args.transcripts) as fh:
            transcripts = json.load(fh)
        rc = 0
    else:
        transcripts, rc = run_asr(wavs, args.asr_python, scratch_dir, OUT_DIR,
                                  args.models, deadline)
    if transcripts is None:
        log["result"] = "capability_gap_no_asr_install"
        with open(os.path.join(OUT_DIR, "asr_result.json"), "w") as fh:
            json.dump(log, fh, indent=1)
        print(f"CAPABILITY GAP: ASR unavailable (rc={rc}); 0 derivations.", flush=True)
        return 3

    log["transcripts"] = transcripts
    records, auto, forced, all_bip = tokenize_transcripts(transcripts)
    new_words = sorted(set(all_bip) - set(CORK_EXACT_11))
    log["tokenize"] = {"records": records, "auto_bip39": auto,
                       "forced_en_bip39": forced, "all_bip39": all_bip,
                       "new_words": new_words}
    print(f"TOKENS auto_bip39={auto} forced_en_bip39={forced} new_words={new_words}",
          flush=True)

    if not new_words:
        log["result"] = "capability_gap_no_new_bip39_word"
        with open(os.path.join(OUT_DIR, "asr_result.json"), "w") as fh:
            json.dump(log, fh, indent=1)
        print("CAPABILITY GAP: no new BIP39 word in genuine ASR transcripts; "
              "0 derivations.", flush=True)
        return 3

    # Conservative bounded verification of any BIP39 word surfaced by ASR.
    print("preloading 917,196-entropy zero-repeat manifest ...", flush=True)
    try:
        seen, _prior, _s0, dt, cap_stats, cap_dt = load_r1_r6_manifest(
            label="R1-R6 manifest")
    except ManifestGuardError as exc:
        print(f"MANIFEST GUARD FAILURE (exit 2): {exc}", file=sys.stderr, flush=True)
        return 2
    log["manifest"] = {"unique_entropies": len(seen), "preload_seconds": round(dt, 1),
                       "capture_seconds": round(cap_dt, 1), "capture_raw": cap_stats["raw"]}
    print(f"manifest={len(seen):,} unique entropies (preload {dt:.1f}s + "
          f"capture {cap_dt:.1f}s)", flush=True)

    stats = {"raw": 0, "valid": 0, "derivations": 0}
    t0 = time.time()
    gen = candidate_stream(new_words, seen, stats, t0, deadline, args.max_derivations)
    hit = run_sweep(gen, args.workers, deadline)
    elapsed = time.time() - t0
    log["sweep"] = {**stats, "seconds": round(elapsed, 1),
                    "mode": "m/44'/501'/0'/0'", "new_words": new_words}
    if hit:
        phrase, path = hit
        with open(FOUND_FILE, "w") as fh:
            fh.write(f"source=round8_asr_verify\nnew_words={' '.join(new_words)}\n"
                     f"phrase={phrase}\npath={path}\ntarget={TARGET}\n")
        log["result"] = "exact_match"
        with open(os.path.join(OUT_DIR, "asr_result.json"), "w") as fh:
            json.dump(log, fh, indent=1)
        print(f"*** EXACT MATCH mode={path}\n    phrase={phrase}\n"
              f"    (recorded gitignored: {FOUND_FILE})", flush=True)
        return 4

    log["result"] = "negative"
    with open(os.path.join(OUT_DIR, "asr_result.json"), "w") as fh:
        json.dump(log, fh, indent=1)
    print(f"RESULT negative: raw={stats['raw']:,} valid={stats['valid']:,} "
          f"derivations={stats['derivations']:,} seconds={elapsed:.1f} "
          f"(0 exact SLIP-0010 m/44'/501'/0'/0' matches)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
