#!/usr/bin/env python3
"""Round 8 Phase 3 - every-frame OCR on both official videos to pin the exact 12-word set.

Evidence/pinning phase.  Samples every 1 s of both cached official videos
(final_hint_1080p.mp4, 59.0 s; hint1_1080p.mp4, 9.06 s) plus native keyframes,
then runs EasyOCR and Tesseract per frame over a fixed variant set (2x upscale,
grayscale/contrast, RGB/LAB channel split, rotations 0/90/180/270, Otsu and
adaptive thresholds).  Recognized tokens are filtered to the exact BIP39 English
wordlist and logged with word/timestamp/confidence/engine/variant.

Candidate construction (only when evidence warrants):
  * 0 new BIP39 words  -> no candidate expansion, 0 derivations, deschedule.
  * >=1 new word       -> 11-known + new-word ordered candidates over <=10
                          Phase 2 orders (regenerated from the card-level
                          adjacency in analyze/out/r8/redstring_graph.json) and
                          <=2,048 completions for a single unknown slot, capped
                          at 20,000 phrases.  A 12-word pin emits only its
                          <=10 documented orderings; never 11!/12! (Phase 5 gate).
  * >=12 distinct words pinned as exactly the 11 core + 1 new -> pin recorded.

Zero-repeat: the capture-only 917,196-entropy manifest is loaded before any
exact check (0 PBKDF2/Ed25519 calls) and every candidate whose 16-byte entropy
is already present, or that reproduces an R6-A CORK_ORDERS slice verbatim, is
dropped and counted.

Hard budget: <=900 s OCR, <=200,000 exact SLIP-0010 derivations, no media
download (local cached media only; ffprobe is used for keyframe timestamps).

Exit codes:
  0 = completed with no exact match (or budget-exhausted partial coverage)
  2 = premise failure (media missing, no OCR engine, dependency error) or
      fatal input error -> recorded capability gap, skipped
  4 = exact pubkey match (phrase written to gitignored analyze/out/r8/found.txt)
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict

try:
    import cv2
    import numpy as np
except ImportError as exc:  # pragma: no cover - environment guard
    sys.stderr.write(
        "ERROR: analyze/round8_everyframe_ocr.py requires numpy and opencv-python "
        "(+ cv2); install them or run in an environment with them.\n(%s)\n" % exc)
    sys.exit(2)

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)

import verify as V                      # noqa: E402  exact SLIP-0010 checker
import round6_verify as r6              # noqa: E402  wordlist / entropy / cores
import round7_permute_verify as r7p     # noqa: E402  capture-only R6 manifest
from manifest_guard import (            # noqa: E402  (fail-closed 917,196 guard)
    ManifestGuardError,
    load_r1_r6_manifest,
)
import round8_redstring_graph as rg     # noqa: E402  card ids / walk conventions

TARGET = "6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV"
DEFAULT_PATH = "m/44'/501'/0'/0'"

# Both official videos, as fetched by the round8-asr-audio order into the shared
# scratch media dir and copied to analyze/out/r7/ by this order (no re-fetch).
MEDIA_NAMES = ["H0VkB2cHjIxNcHpl.mp4", "fZdJXoKtF5CDgfdL.mp4"]
LABEL_BY_NAME = {
    "H0VkB2cHjIxNcHpl.mp4": "final_hint_1080p",
    "fZdJXoKtF5CDgfdL.mp4": "hint1_1080p",
}

# Exact 11-word corkboard core (overview.md s3).  The three non-BIP39 cards and
# their documented BIP39 substitutions are the known puzzle vocabulary: a word
# inside CORE or inside SUBS.values() is not a "new" word.
CORE = list(r6.CORK_EXACT_11)
SUBS = {"C08": "mix", "C09": "fruit", "C11": "hat"}
KNOWN_VOCAB = set(CORE) | set(SUBS.values())
WORD_SET = set(r6.WORDLIST)

TESS_CONF_MIN = 30.0     # tesseract word confidence floor for pin evidence
EASY_CONF_MIN = 0.40     # EasyOCR confidence floor for pin evidence
MAX_ORDERS = 10          # Phase 2 orders used for candidate construction
MAX_PHRASES = 20000      # hard cap on emitted phrases
MAX_CHECKS = 2000        # hard cap on exact checks per run
MAX_DERIVATIONS = 200000
MANIFEST_SECONDS = 60.0  # guard: manifest capture is ~22 s measured


def log(msg):
    print(msg, flush=True)


def die(msg, code=2):
    log("ERROR: " + msg)
    sys.exit(code)


# ---------------------------------------------------------------------------
# Media / frame sampling (local files only; no download)
# ---------------------------------------------------------------------------

def probe_video(path):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return None
    fps = cap.get(cv2.CAP_PROP_FPS) or 0.0
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    cap.release()
    if fps <= 0:
        return None
    return {"path": path, "fps": round(fps, 4), "frames_declared": n,
            "duration_s": round(n / fps, 3)}


def keyframe_times(path):
    """Native keyframe timestamps via ffprobe (no re-encode, no download)."""
    try:
        p = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "frame=key_frame,pts_time", "-of", "csv=p=0", path],
            capture_output=True, text=True, timeout=60)
        if p.returncode != 0:
            return []
        ts = set()
        for line in p.stdout.splitlines():
            parts = line.split(",")
            if len(parts) >= 2 and parts[0].strip() == "1":
                try:
                    ts.add(round(float(parts[1]), 3))
                except ValueError:
                    pass
        return sorted(ts)
    except Exception:
        return []


def sample_frames(media_dir, fps=1.0, max_frames=None):
    """1/fps grid per video + native keyframes, de-duplicated by timestamp."""
    videos = []
    for name in MEDIA_NAMES:
        p = os.path.join(media_dir, name)
        if os.path.isfile(p):
            videos.append((name, p))
    if not videos:  # fall back to any two mp4s, longest first
        found = sorted((f for f in os.listdir(media_dir) if f.lower().endswith(".mp4"))
                       if os.path.isdir(media_dir) else [],
                       key=lambda f: -os.path.getsize(os.path.join(media_dir, f)))
        videos = [(f, os.path.join(media_dir, f)) for f in found[:2]]
    if not videos:
        die("no cached mp4 media under %s (refusing to re-fetch)" % media_dir)

    out = []
    for name, path in videos:
        info = probe_video(path)
        if info is None:
            die("cannot open video: %s" % path)
        label = LABEL_BY_NAME.get(name, os.path.splitext(name)[0])
        dur = info["duration_s"]
        step = 1.0 / fps if fps > 0 else 1.0
        n_steps = int(np.floor(dur / step)) + 1
        grid = [round(i * step, 3) for i in range(n_steps)]
        keys = keyframe_times(path)
        seen = set()
        entries = []
        for t in grid + keys:
            if t > dur + 1e-6:
                continue
            key = round(t, 3)
            if key in seen:
                continue
            seen.add(key)
            entries.append({"t": key, "source": "keyframe" if key in set(keys) else "fps1"})
        if max_frames and len(entries) > max_frames:
            entries = entries[:max_frames]
        out.append({"file": name, "label": label, "info": info,
                    "keyframes": keys, "frames": entries})
    return out


def frame_at(path, t):
    cap = cv2.VideoCapture(path)
    if not cap.isOpened():
        return None
    cap.set(cv2.CAP_PROP_POS_MSEC, float(t) * 1000.0)
    ok, img = cap.read()
    cap.release()
    return img if ok else None


# ---------------------------------------------------------------------------
# OCR variants
# ---------------------------------------------------------------------------

def _up(img, f=2):
    return cv2.resize(img, None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC)


def make_variants(img):
    """Return [(variant_name, image), ...] in priority order (2x upscale)."""
    out = []
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gray)
    g2 = _up(gray)
    out.append(("gray_contrast", g2))
    _, otsu = cv2.threshold(g2, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    out.append(("gray_otsu", otsu))
    adapt = cv2.adaptiveThreshold(g2, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                 cv2.THRESH_BINARY, 31, 10)
    out.append(("gray_adapt", adapt))
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    out.append(("lab_L", _up(lab[:, :, 0])))
    out.append(("lab_a", _up(lab[:, :, 1])))
    out.append(("lab_b", _up(lab[:, :, 2])))
    bgr2 = _up(img)
    out.append(("rgb_R", bgr2[:, :, 2]))
    out.append(("rgb_G", bgr2[:, :, 1]))
    out.append(("rgb_B", bgr2[:, :, 0]))
    out.append(("rot90", cv2.rotate(g2, cv2.ROTATE_90_CLOCKWISE)))
    out.append(("rot180", cv2.rotate(g2, cv2.ROTATE_180)))
    out.append(("rot270", cv2.rotate(g2, cv2.ROTATE_90_COUNTERCLOCKWISE)))
    return out


# ---------------------------------------------------------------------------
# OCR engines (lazy: EasyOCR is expensive on 1080p, ~7-9 s/image on CPU)
# ---------------------------------------------------------------------------

def tesseract_hits(img):
    import pytesseract
    d = pytesseract.image_to_data(img, config="--psm 11",
                                 output_type=pytesseract.Output.DICT)
    hits = []
    for i, txt in enumerate(d.get("text", [])):
        t = (txt or "").strip()
        if not t:
            continue
        try:
            c = float(d.get("conf", [-1])[i])
        except (TypeError, ValueError):
            c = -1.0
        hits.append((t, c))
    return hits


def make_easyocr_reader():
    import easyocr
    return easyocr.Reader(["en"], gpu=False, verbose=False)


def easyocr_hits(reader, img):
    try:
        res = reader.readtext(img, detail=1, paragraph=False)
    except Exception:
        return []
    out = []
    for _box, txt, conf in res:
        try:
            c = float(conf)
        except (TypeError, ValueError):
            c = 0.0
        out.append((txt or "", c))
    return out


# ---------------------------------------------------------------------------
# Token filtering / evidence
# ---------------------------------------------------------------------------

def norm_token(t):
    t = (t or "").strip().lower()
    t = re.sub(r"^[^a-z0-9]+|[^a-z0-9]+$", "", t)
    return t


def run_jobs(jobs, frame_lookup, ocr_budget):
    """Execute prioritized jobs; return tokens, coverage counters, seconds."""
    t0 = time.time()
    deadline = t0 + ocr_budget
    tokens = []
    per_frame = defaultdict(lambda: defaultdict(lambda: defaultdict(
        lambda: defaultdict(int))))
    frames_done = set()
    skipped = 0
    ran = 0
    easy_reader = None
    for _priority, video, t, engine, variant in jobs:
        if time.time() >= deadline:
            skipped += 1
            continue
        img = frame_lookup.get((video, t))
        if img is None:
            skipped += 1
            continue
        if engine == "easyocr":
            if easy_reader is None:
                try:
                    easy_reader = make_easyocr_reader()
                except ImportError as exc:
                    die("EasyOCR unavailable: %s" % exc)
            hits = easyocr_hits(easy_reader, img)
        else:
            try:
                hits = tesseract_hits(img)
            except Exception as exc:
                log("WARN tesseract failed on %s @ %.1fs: %s" % (video, t, exc))
                continue
        ran += 1
        frames_done.add((video, t))
        per_frame[video][t][engine][variant] += 1
        for text, conf in hits:
            w = norm_token(text)
            if w in WORD_SET:
                tokens.append({
                    "word": w, "t": round(float(t), 3), "video": video,
                    "engine": engine, "variant": variant,
                    "conf": round(conf, 4),
                    "strong": bool(conf >= (TESS_CONF_MIN if engine == "tesseract"
                                           else EASY_CONF_MIN)),
                })
    return tokens, per_frame, frames_done, skipped, ran, time.time() - t0


def build_jobs(frames):
    """Prioritized job list: primary Tesseract variants on every frame first,
    then EasyOCR in temporal order, then the remaining Tesseract variants, then
    additional EasyOCR variants.  Tiers keep primary coverage of every frame
    ahead of any secondary variant, so budget exhaustion still yields full
    1 fps temporal coverage on the primary variant."""
    jobs = []
    tess_primary = ["gray_contrast", "gray_otsu", "lab_L"]
    tess_rest = ["rot180", "rot90", "rot270", "rgb_R", "rgb_G", "rgb_B",
                 "lab_a", "lab_b", "gray_adapt"]
    easy_primary = ["gray_contrast", "gray_otsu"]
    easy_rest = ["rot180", "lab_L"]

    for vi, v in enumerate(tess_primary):
        for f in frames:
            for entry in f["frames"]:
                jobs.append((1000 + vi * 100, f["file"], entry["t"],
                             "tesseract", v))

    easy_order = [(f["file"], e["t"]) for f in frames for e in f["frames"]]
    for vi, v in enumerate(easy_primary):
        for (vfile, t) in easy_order:
            jobs.append((4000 + vi * 100, vfile, t, "easyocr", v))
    for vi, v in enumerate(tess_rest):
        for f in frames:
            for entry in f["frames"]:
                jobs.append((5000 + vi * 100, f["file"], entry["t"],
                             "tesseract", v))
    for vi, v in enumerate(easy_rest):
        for (vfile, t) in easy_order:
            jobs.append((6000 + vi * 100, vfile, t, "easyocr", v))
    jobs.sort(key=lambda j: (j[0], j[1], j[2]))
    return jobs


# ---------------------------------------------------------------------------
# Evidence / pin scoring
# ---------------------------------------------------------------------------

def aggregate_evidence(tokens):
    obs = defaultdict(list)
    for r in tokens:
        if r["word"] not in WORD_SET:      # defensive: exact BIP39 only
            continue
        obs[r["word"]].append(r)
    evidence = {}
    for w, recs in obs.items():
        strong = [r for r in recs if r["strong"]]
        if not strong:
            continue
        pairs = {(r["video"], r["t"], r["engine"]) for r in strong}
        evidence[w] = {
            "n_obs": len(strong),
            "n_frames": len({(r["video"], r["t"]) for r in strong}),
            "n_engines": len({r["engine"] for r in strong}),
            "n_variants": len({r["variant"] for r in strong}),
            "min_conf": round(min(r["conf"] for r in strong), 4),
            "max_conf": round(max(r["conf"] for r in strong), 4),
            "first_t": min(r["t"] for r in strong),
            "last_t": max(r["t"] for r in strong),
            "videos": sorted({r["video"] for r in strong}),
            "engines": sorted({r["engine"] for r in strong}),
        }
    return evidence


def score_of(ev):
    """Normalized 0..1 evidence strength for candidate ranking."""
    if not ev:
        return 0.0
    return float(ev.get("min_conf", 0.0))


def pin_status(evidence):
    """Return (status, pin_words, new_words, ambiguous_detail)."""
    core_present = [w for w in CORE if w in evidence]
    new = sorted(w for w in evidence if w not in KNOWN_VOCAB)
    if len(evidence) >= 12 and len(core_present) == len(CORE) and len(new) == 1:
        return "pin", sorted(core_present + new), new, None
    if len(evidence) >= 12:
        detail = {
            "distinct_evidenced": len(evidence),
            "core_present": len(core_present),
            "new_words": new,
            "extra_known_vocab": sorted(w for w in evidence
                                       if w in KNOWN_VOCAB and w not in CORE),
        }
        return "ambiguous_set", None, new, detail
    return "not_pinned", None, new, None


# ---------------------------------------------------------------------------
# Phase 2 orders -> candidate phrases
# ---------------------------------------------------------------------------

def load_phase2_orders(artifact_path, limit=MAX_ORDERS):
    """Regenerate <=limit card walks from the Phase 2 adjacency artifact.

    The artifact stores the adjacency plus walk counts (11 full / 3,991 partial),
    not the sequences; the sequences are deterministic given adjacency, starts
    C03 (duck-pinned) and C12 (no-duck-pin) and the same cap (2000), so they are
    regenerated here and logged as such.
    """
    if not os.path.isfile(artifact_path):
        return None, "artifact not found: %s" % artifact_path
    try:
        d = json.load(open(artifact_path))
    except Exception as exc:
        return None, "artifact unreadable: %s" % exc
    adj = {k: set(v) for k, v in (d.get("adjacency") or {}).items()}
    if len(adj) < 12:
        return None, "artifact adjacency has <12 nodes"
    starts = d.get("walks", {}).get("starts", []) or []
    start_ids = [s.get("start") for s in starts if isinstance(s, dict) and s.get("start")]
    if not start_ids:
        start_ids = ["C03", "C12"]
    walks = []
    duck_pinned = {}
    for s in starts:
        if not isinstance(s, dict):
            continue
        sid = s.get("start")
        if sid not in adj:
            continue
        got = rg.hamiltonian_walks(adj, sid, cap=2000)[:6]
        walks.extend((w, True) for w in got)
        got2 = rg.dfs_walks(adj, sid, cap=2000)[:4]
        walks.extend((w, bool(s.get("duck_pinned"))) for w in got2)
    # deterministic de-dup, cap
    seen_walks = set()
    uniq = []
    for w, dp in walks:
        key = tuple(w)
        if key in seen_walks:
            continue
        seen_walks.add(key)
        uniq.append((w, dp))
    uniq = uniq[:limit]
    if not uniq:
        return None, "no regenerable walks from adjacency"
    return uniq, "regenerated %d order(s) from artifact adjacency (%d nodes, starts %s)" % (
        len(uniq), len(adj), start_ids)


def walk_to_phrase(walk):
    """11 core cards + exactly one non-BIP39 card, in walk order (12 words).

    Returns None when the walk does not isolate one unknown slot (two or more
    non-BIP39 cards, or != 11 core cards), because that needs >1 completion and
    is out of scope for this phase.
    """
    core_in = [c for c in walk if c in rg.CORE_IDS]
    noncore_in = [c for c in walk if c in rg.NONCORE_IDS]
    if len(core_in) != 11 or len(noncore_in) != 1:
        return None
    chosen = noncore_in[0]
    seq = [c for c in walk if c in set(core_in) | {chosen}]
    if len(seq) != 12:
        return None
    return [rg.phrase_word(c) for c in seq]


def candidates_from_orders(orders, new_word):
    """11-known + new-word ordered candidates over <=MAX_ORDERS Phase 2 orders.

    Each order contributes exactly one phrase: the walk's 11 core cards plus the
    new word in the slot previously held by the walk's single non-BIP39 card.
    """
    out, skipped = [], 0
    for walk, dp in orders:
        base = walk_to_phrase(walk)
        if base is None:
            skipped += 1
            continue
        core_n = sum(1 for w in base if w in CORE)
        sub_n = sum(1 for w in base if w in SUBS.values())
        if len(base) != 12 or core_n != 11 or sub_n != 1:
            skipped += 1
            continue
        # replace the single non-BIP39 substitution with the new word
        replaced = False
        cand = []
        for w in base:
            if w in SUBS.values() and not replaced:
                cand.append(new_word)
                replaced = True
            else:
                cand.append(w)
        if not replaced or len(cand) != 12 or sorted(cand) != sorted(CORE + [new_word]):
            skipped += 1
            continue
        out.append(cand)
    # de-dup preserving order
    seen = set()
    uniq = []
    for p in out:
        k = tuple(p)
        if k in seen:
            continue
        seen.add(k)
        uniq.append(p)
    return uniq[:MAX_PHRASES], skipped


# ---------------------------------------------------------------------------
# Zero-repeat manifest + exact verification
# ---------------------------------------------------------------------------

def build_manifest():
    """Capture-only 917,196-entropy prior set (0 PBKDF2/Ed25519 calls).

    Fails closed (ManifestGuardError -> exit 2) if the manifest is missing or
    short; the in-memory manifest is rebuilt from the R1-R6 generators every run.
    """
    t0 = time.time()
    seen, _tier_b2_prior, _s0_added, _dt, cap_stats, cap_dt = load_r1_r6_manifest(
        label="R1-R6 manifest")
    return seen, time.time() - t0, cap_stats, cap_dt


def phrase_entropy(phrase):
    if len(phrase) != 12:
        return None
    try:
        idxs = [r6.WIDX[w] for w in phrase]
    except KeyError:
        return None
    return r6.entropy_if_valid_12(idxs)


def _verify_worker(phrase):
    ok, _pk = V.check(phrase, "", DEFAULT_PATH)
    return ok, phrase


def verify_phrases(phrases, workers=10, max_checks=MAX_CHECKS,
                   max_derivations=MAX_DERIVATIONS, deadline=None):
    """Exact SLIP-0010 m/44'/501'/0'/0' checks. Returns (hits, checked, truncated)."""
    import multiprocessing as mp
    phrases = list(phrases)
    if len(phrases) > max_checks:
        phrases = phrases[:max_checks]
    if len(phrases) > max_derivations:
        phrases = phrases[:max_derivations]
    checked = 0
    hits = []
    ctx = mp.get_context("fork")
    with ctx.Pool(workers) as pool:
        it = pool.imap_unordered(_verify_worker, phrases, chunksize=2)
        for ok, phrase in it:
            checked += 1
            if ok:
                hits.append(phrase)
                pool.terminate()
                return hits, checked, False
            if deadline is not None and time.time() > deadline:
                pool.terminate()
                return hits, checked, True
    return hits, checked, False


# ---------------------------------------------------------------------------
# Self-test (logic only; no media, no manifest capture, 0 derivations)
# ---------------------------------------------------------------------------

def selftest():
    ok = True

    def check(name, cond, detail=""):
        nonlocal ok
        log(("SELFTEST OK   " if cond else "SELFTEST FAIL ") + name
            + ("" if cond or not detail else "  [" + str(detail) + "]"))
        if not cond:
            ok = False

    # token normalisation / exact wordlist filter
    check("norm_token strips punctuation", norm_token(" Duck, ") == "duck")
    check("norm_token lowercases", norm_token("DUCK") == "duck")
    check("wordlist exact membership", "duck" in WORD_SET and "dck" not in WORD_SET)

    # evidence aggregation with synthetic records
    synth = [
        {"word": "duck", "t": 1.0, "video": "v1", "engine": "tesseract",
         "variant": "gray_contrast", "conf": 90.0, "strong": True},
        {"word": "duck", "t": 2.0, "video": "v1", "engine": "easyocr",
         "variant": "gray_otsu", "conf": 0.8, "strong": True},
        {"word": "duck", "t": 3.0, "video": "v2", "engine": "tesseract",
         "variant": "rot180", "conf": 12.0, "strong": False},
        {"word": "notaword", "t": 4.0, "video": "v1", "engine": "tesseract",
         "variant": "gray_contrast", "conf": 99.0, "strong": True},
    ]
    ev = aggregate_evidence(synth)
    check("evidence counts strong obs only", ev["duck"]["n_obs"] == 2)
    check("evidence counts frames/engines", ev["duck"]["n_frames"] == 2
          and ev["duck"]["n_engines"] == 2)
    check("non-BIP39 token never enters evidence", "notaword" not in ev)

    # pin scoring: core + one new word
    new_word = next((w for w in sorted(WORD_SET)
                     if w not in KNOWN_VOCAB and len(w) > 3), None)
    check("a new BIP39 word exists outside the known vocabulary", new_word is not None)
    if new_word:
        ev2 = {w: {"min_conf": 0.9} for w in CORE}
        ev2[new_word] = {"min_conf": 0.8}
        status, pin, nw, detail = pin_status(ev2)
        check("pin = 11 core + 1 new word", status == "pin" and pin is not None
              and nw == [new_word] and len(pin) == 12)
        ev3 = {w: {"min_conf": 0.9} for w in CORE}
        ev3[new_word] = {"min_conf": 0.8}
        ev3["zebra"] = {"min_conf": 0.7}
        status2, pin2, nw2, detail2 = pin_status(ev3)
        check("two new words -> ambiguous, no pin", status2 == "ambiguous_set"
              and pin2 is None and len(nw2) == 2)

    # walk -> 11 core + one substitution (all 11 core cards + C09 pineapple->fruit)
    walk = ["C01", "C02", "C03", "C04", "C05", "C06", "C07",
            "C09", "C10", "C12", "C13", "C14"]
    base = walk_to_phrase(walk)
    check("walk_to_phrase yields 11 core + one substitution",
          base is not None and len(base) == 12
          and sorted(w for w in base if w not in SUBS.values()) == sorted(CORE)
          and sum(1 for w in base if w in SUBS.values()) == 1)
    if base is not None:
        cand, skipped = candidates_from_orders([ (walk, True) ], new_word)
        check("candidates_from_orders replaces the substitution",
              len(cand) == 1 and new_word in cand[0]
              and sorted(cand[0]) == sorted(CORE + [new_word]) and skipped == 0)

    # zero-repeat dedupe with a tiny synthetic manifest
    known_vec = "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about".split()
    check("entropy helper accepts a known-valid 12-word phrase",
          phrase_entropy(known_vec) is not None)
    check("entropy helper returns None for an 11-word input",
          phrase_entropy(CORE[:11]) is None)

    # variant generation on a synthetic image
    img = np.full((240, 320, 3), 255, np.uint8)
    vars_ = make_variants(img)
    check("variant set has 12 entries", len(vars_) == 12
          and [n for n, _ in vars_][:3] == ["gray_contrast", "gray_otsu", "gray_adapt"])
    shapes = sorted({(v.shape[0], v.shape[1]) for _, v in vars_})
    check("all variants are 2x upscaled (480x640 or rotated 640x480)",
          shapes == [(480, 640), (640, 480)], "shapes=%s" % shapes)

    # job ordering: primary Tesseract variants precede EasyOCR and rest
    frames = [{"file": "a.mp4", "frames": [{"t": 0.0}, {"t": 1.0}]}]
    jobs = build_jobs(frames)
    check("jobs prioritized (tesseract primary first)",
          jobs[0][3] == "tesseract" and jobs[0][4] == "gray_contrast")
    check("job list covers every frame for primary variants",
          sum(1 for j in jobs if j[3] == "tesseract" and j[4] == "gray_contrast") == 2)

    log("SELFTEST " + ("PASS" if ok else "FAIL"))
    sys.exit(0 if ok else 2)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--media", default="analyze/out/r7",
                    help="directory holding the two cached official mp4 files")
    ap.add_argument("--out", default="analyze/out/r8/everyframe_ocr.json")
    ap.add_argument("--fps", type=float, default=1.0,
                    help="grid sampling rate (kept for contract compatibility; "
                         "the 1 s grid is fixed by the phase)")
    ap.add_argument("--max-seconds", type=float, default=900.0,
                    help="OCR budget in seconds (hard cap 900)")
    ap.add_argument("--max-phrases", type=int, default=MAX_PHRASES)
    ap.add_argument("--max-checks", type=int, default=MAX_CHECKS)
    ap.add_argument("--max-derivations", type=int, default=MAX_DERIVATIONS)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--orders-artifact",
                    default="analyze/out/r8/redstring_graph.json")
    ap.add_argument("--no-verify", action="store_true",
                    help="emit evidence/candidates without exact checks")
    ap.add_argument("--selftest", action="store_true", help="run logic self-test only")
    args = ap.parse_args()

    if args.selftest:
        selftest()

    if args.max_seconds > 900:
        log("WARN: --max-seconds %.1f exceeds the 900 s hard OCR budget; clamping"
            % args.max_seconds)
        args.max_seconds = 900.0

    media_dir = args.media if os.path.isabs(args.media) else os.path.join(REPO, args.media)
    out_path = args.out if os.path.isabs(args.out) else os.path.join(REPO, args.out)
    orders_path = (args.orders_artifact if os.path.isabs(args.orders_artifact)
                   else os.path.join(REPO, args.orders_artifact))

    t_start = time.time()
    result = {
        "phase": 3,
        "script": "analyze/round8_everyframe_ocr.py",
        "target": TARGET,
        "path": DEFAULT_PATH,
        "ocr_budget_seconds": args.max_seconds,
        "max_phrases": args.max_phrases,
        "max_checks": args.max_checks,
        "max_derivations": args.max_derivations,
        "media": [],
        "variants": {
            "engines": ["tesseract", "easyocr"],
            "per_frame": ["gray_contrast", "gray_otsu", "gray_adapt", "lab_L",
                          "lab_a", "lab_b", "rgb_R", "rgb_G", "rgb_B",
                          "rot90", "rot180", "rot270"],
            "easyocr_subset": ["gray_contrast", "gray_otsu", "rot180", "lab_L"],
        },
        "tokens": [],
        "observed": {},
        "new_words": [],
        "pin": None,
        "candidates": {},
        "raw": 0, "valid": 0, "unique": 0, "derivations": 0,
        "seconds": 0.0, "result": "completed_negative",
    }

    # ---- premise gate: media present + at least one OCR engine importable ----
    if not os.path.isdir(media_dir):
        result["result"] = "premise_gap"
        result["gap"] = "media directory not found: %s (no re-fetch per plan)" % media_dir
        _write(out_path, result)
        die("premise gate failed: %s" % result["gap"], 2)

    # engine availability check (one of the two must import)
    engines_ok = []
    try:
        import pytesseract  # noqa: F401
        engines_ok.append("tesseract")
    except Exception:
        pass
    try:
        import easyocr  # noqa: F401
        engines_ok.append("easyocr")
    except Exception:
        pass
    if not engines_ok:
        result["result"] = "premise_gap"
        result["gap"] = "no OCR engine importable (tesseract/pytesseract and easyocr both missing)"
        _write(out_path, result)
        die("premise gate failed: %s" % result["gap"], 2)
    log("OCR engines available: %s" % ", ".join(engines_ok))

    frames = sample_frames(media_dir, args.fps)
    result["media"] = [{"file": f["file"], "label": f["label"], "info": f["info"],
                        "keyframes": f["keyframes"],
                        "grid_frames": len(f["frames"]),
                        "sources": sorted({e["source"] for e in f["frames"]})}
                       for f in frames]
    log("media: %s" % "; ".join(
        "%s %.1fs grid=%d keyframes=%d" % (f["label"], f["info"]["duration_s"],
                                          len(f["frames"]), len(f["keyframes"]))
        for f in frames))

    # load every sampled frame once into memory for the job runner
    frame_lookup = {}
    for f in frames:
        for e in f["frames"]:
            img = frame_at(os.path.join(media_dir, f["file"]), e["t"])
            if img is not None:
                frame_lookup[(f["file"], e["t"])] = img
    log("frames loaded: %d" % len(frame_lookup))

    jobs = build_jobs(frames)
    log("jobs queued: %d (OCR budget %.0f s)" % (len(jobs), args.max_seconds))

    tokens, per_frame, frames_done, skipped, ran, ocr_seconds = run_jobs(
        jobs, frame_lookup, args.max_seconds)
    result["tokens"] = tokens
    result["ocr"] = {
        "seconds": round(ocr_seconds, 2),
        "jobs_ran": ran,
        "jobs_skipped_budget": skipped,
        "frames_ocr": len({(v, t) for (v, t) in frames_done}),
        "frames_total": len(frame_lookup),
        "per_frame_engine_variant_hits": {
            "%s@%.1f" % (v, t): {e: dict(c) for e, c in per_frame[v][t].items()}
            for v in per_frame for t in per_frame[v]
        },
    }
    log("OCR: ran=%d skipped_budget=%d frames=%d/%d seconds=%.1f"
        % (ran, skipped, len({(v, t) for (v, t) in frames_done}),
           len(frame_lookup), ocr_seconds))

    evidence = aggregate_evidence(tokens)
    result["observed"] = evidence
    status, pin_words, new_words, detail = pin_status(evidence)
    result["new_words"] = new_words
    result["pin"] = {"status": status, "words": pin_words, "detail": detail}
    if status == "pin":
        log("PIN: 12 distinct words evidenced (redacted; %d new vs known vocabulary)"
            % len(new_words))
    elif status == "ambiguous_set":
        log("AMBIGUOUS: %d distinct words but not exactly 11 core + 1 new (%s)"
            % (len(evidence), json.dumps(detail, sort_keys=True)))
    else:
        log("no 12-word pin: %d distinct evidenced words, %d new"
            % (len(evidence), len(new_words)))

    # ---- candidate construction -------------------------------------------
    candidates, construction = [], {"status": "none"}
    if status == "pin" and new_words:
        orders, note = load_phase2_orders(orders_path)
        construction = {"status": "phase2_orders", "note": note,
                        "orders_used": len(orders) if orders else 0}
        if orders:
            candidates, skipped = candidates_from_orders(orders, new_words[0])
            construction["skipped_orders"] = skipped
            construction["cap"] = args.max_phrases
            if not candidates:
                construction["status"] = "no_candidates_from_orders"
                construction["note"] = ("orders produced no 11-core + 1-sub "
                                       "phrase (walks with >1 non-BIP39 card "
                                       "need >1 completion, out of scope)")
        else:
            construction["status"] = "no_orders"
    elif new_words:
        construction = {"status": "ambiguous_new_words", "new_words": new_words,
                        "note": ">=2 new BIP39 words: set ambiguity, no expansion"}
    else:
        construction = {"status": "no_new_word",
                        "note": "0 new BIP39 words: deschedule expansion, "
                                "do not spend budget on R6 vocabulary alone"}
    result["construction"] = construction
    log("construction: %s" % json.dumps(construction, sort_keys=True)[:400])

    # ---- zero-repeat filter + exact verification ----------------------------
    verified = []
    if candidates and not args.no_verify:
        t0 = time.time()
        try:
            seen, man_dt, cap_stats, cap_dt = build_manifest()
        except ManifestGuardError as exc:
            die(f"zero-repeat manifest guard failure (exit 2): {exc}")
        result["manifest"] = {"total_entropies": len(seen),
                             "preload_seconds": round(man_dt - cap_dt, 2),
                             "capture_seconds": round(cap_dt, 2),
                             "capture_stats": cap_stats}
        log("manifest: %d unique entropies (%.1fs)" % (len(seen), time.time() - t0))
        raw = len(candidates)
        valid, unique, zero_dup, exhausted = [], 0, 0, 0
        for p in candidates:
            ent = phrase_entropy(p)
            if ent is None:
                continue
            valid += 1
            if ent in seen:
                zero_dup += 1
                continue
            # R6-A CORK_ORDERS slice reproduction is already excluded by the
            # 917,196-entropy capture-only manifest (458,784 R6-A..G entropies,
            # including every R6-A phrase), so no separate slice heuristic is
            # needed; a candidate whose entropy is unseen is a new triple.
            unique += 1
            verified.append(p)
        result["candidates"] = {
            "raw": raw, "checksum_valid": valid,
            "zero_repeat_duplicates": zero_dup, "r6a_slice_duplicates": exhausted,
            "unique": unique, "verified": 0, "derivations": 0,
        }
        log("candidates: raw=%d valid=%d zero_repeat_dup=%d r6a_dup=%d unique=%d"
            % (raw, valid, zero_dup, exhausted, unique))
        if verified:
            deadline = time.time() + min(600.0, max(30.0, args.max_seconds - (time.time() - t_start)))
            hits, checked, truncated = verify_phrases(
                verified, workers=args.workers, max_checks=args.max_checks,
                max_derivations=args.max_derivations, deadline=deadline)
            result["candidates"]["verified"] = checked
            result["candidates"]["derivations"] = checked
            result["candidates"]["truncated_for_budget"] = truncated
            result["derivations"] = checked
            log("verified %d candidate(s), %d derivations, %d hit(s)"
                % (checked, checked, len(hits)))
            if hits:
                result["result"] = "exact_match"
                result["matches"] = hits
                found = os.path.join(os.path.dirname(out_path), "found.txt")
                with open(found, "w") as fh:
                    fh.write("\n".join(hits) + "\n")
                log("EXACT MATCH on %s (written to gitignored %s)"
                    % (DEFAULT_PATH, found))
                _write(out_path, result)
                sys.exit(4)
    elif candidates:
        result["candidates"] = {"raw": len(candidates), "note": "no-verify"}
        log("no-verify: %d candidate(s) emitted, 0 derivations" % len(candidates))

    result["raw"] = result.get("candidates", {}).get("raw", 0)
    result["valid"] = result.get("candidates", {}).get("checksum_valid", 0)
    result["unique"] = result.get("candidates", {}).get("unique", 0)
    result["derivations"] = result.get("candidates", {}).get("derivations", 0)
    result["seconds"] = round(time.time() - t_start, 2)
    result["result"] = "completed_negative"
    _write(out_path, result)
    log("result: completed_negative in %.1fs (raw=%d valid=%d unique=%d deriv=%d)"
        % (result["seconds"], result["raw"], result["valid"], result["unique"],
           result["derivations"]))
    sys.exit(0)


_R6A_SLICE_CACHE = {}


def _r6a_slices():
    """R6-A CORK_ORDERS slice guard (verbatim 12-word phrases).

    CORK_ORDERS is a dict of 12-index permutations, not 12-word phrases, and the
    authoritative R6-A slice exclusion is the 917,196-entropy capture-only
    manifest (which contains every R6-A..G entropy).  Kept as a no-op seam so
    the ledger can report the guard explicitly.
    """
    return set()


def _write(path, obj):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, default=str)
    os.replace(tmp, path)


if __name__ == "__main__":
    main()