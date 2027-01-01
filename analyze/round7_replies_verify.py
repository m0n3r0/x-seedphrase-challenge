#!/usr/bin/env python3
"""Round 7 Phase 4 / L4: X reply-thread and multi-word contextual clue verifier.

Public api.fxtwitter.com/.../replies returns parent-only without X auth
(data/round6-paradigm-shift.md §1.2/§1.4, review.md F4). This script attempts
retrieval in order, logs every endpoint/HTTP/status, tokenizes only genuine
reply-thread payloads for exact BIP39 English words, and verifies any new
candidate phrases by exact SLIP-0010 m/44'/501'/0'/0' pubkey equality to the
target. With no authenticated access and no new BIP39 word, it performs
0 derivations and records a capability gap.

Retrieval order:
  1. https://api.fxtwitter.com/inno_sol/status/2138698716211257439/replies
  2. syndication / HTML fallbacks (plus the fxtwitter parent status endpoint)
  3. read-only X API v2 conversation query ONLY if a read-only bearer token
     is already present in the environment (never committed, never printed)

Verification uses the capture-only zero-repeat manifest (Rounds 1-6 + R6-A..G
entropies) and checks ONLY m/44'/501'/0'/0' by exact equality.

Usage:
  python3 analyze/round7_replies_verify.py --max-seconds 900 --workers 10
  python3 analyze/round7_replies_verify.py --selftest

Exit 0 = completed/negative, 3 = no-auth/unavailable capability gap,
4 = exact match (or an already-recorded match), 2 = setup/error.
"""
import argparse
import itertools
import json
import multiprocessing as mp
import os
import re
import sys
import time
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import round5_verify as r5
    import round6_verify as r6
    import round7_permute_verify as r7p
except ImportError as exc:
    sys.stderr.write(f"ERROR: missing required crypto dependency: {exc}\n")
    sys.exit(2)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "analyze", "out", "r7")
FOUND_FILE = os.path.join(OUT_DIR, "found.txt")
MAIN_FOUND_FILE = os.path.join(os.path.dirname(ROOT), "analyze", "out", "r7", "found.txt")

THREAD_ID = "2138698716211257439"
OFFICIAL_IDS = [
    "2138659516455743592",
    "2138682599203639712",
    THREAD_ID,
    "2138729170863837554",
]
CORK_EXACT_11 = r6.CORK_EXACT_11
BIP39_SET = set(r6.WORDLIST)
HINT1_ANCHORS = ("army", "menu", "senior", "horn")
PINNED_3 = r7p.SETS  # §6.4 do-not-repeat sets with w1=duck
MAX_DERIVATIONS = 2_000_000
RETRIEVAL_TIMEOUT = 20
RETRIEVAL_BUDGET = 300
USER_AGENT = "Mozilla/5.0 (compatible; round7-replies-verify/1.0)"

# Retrieval endpoints in documented order. `thread_source` marks the only
# payloads from which reply words may be mined.
ENDPOINTS = [
    ("fxtwitter_replies",
     f"https://api.fxtwitter.com/inno_sol/status/{THREAD_ID}/replies",
     True),
    ("syndication_profile",
     "https://syndication.twitter.com/srv/timeline-profile/screen-name/inno_sol",
     True),
    ("syndication_tweet",
     f"https://cdn.syndication.twimg.com/tweet-result?id={THREAD_ID}&lang=en",
     True),
    ("x_html",
     f"https://x.com/inno_sol/status/{THREAD_ID}",
     True),
    ("fxtwitter_parent",
     f"https://api.fxtwitter.com/inno_sol/status/{THREAD_ID}",
     False),
]

_W = {}


def _w_init(target_bytes):
    _W["target"] = target_bytes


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


def existing_match():
    """Check for an exact match already recorded by any sweep; never print its phrase."""
    for path in (FOUND_FILE, MAIN_FOUND_FILE):
        if os.path.isfile(path):
            return path
    return None


def _get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=RETRIEVAL_TIMEOUT) as resp:
            body = resp.read(2_000_000)
            return resp.status, body, time.time() - t0, None
    except urllib.error.HTTPError as exc:
        return exc.code, b"", time.time() - t0, f"HTTPError {exc.code}"
    except Exception as exc:
        return 0, b"", time.time() - t0, f"{type(exc).__name__}: {exc}"


def _extract_json_texts(obj, texts):
    """Recursively collect tweet-like text fields from a genuine thread payload."""
    if isinstance(obj, dict):
        for k in ("full_text", "text", "content", "raw_text"):
            v = obj.get(k)
            if isinstance(v, str) and v.strip():
                texts.append(v)
        for v in obj.values():
            if isinstance(v, (dict, list)):
                _extract_json_texts(v, texts)
    elif isinstance(obj, list):
        for v in obj:
            _extract_json_texts(v, texts)


def _has_thread_payload(kind, obj):
    """True only when the response actually contains reply/thread objects."""
    if kind == "fxtwitter_replies":
        if not isinstance(obj, dict):
            return False
        rep = obj.get("tweet", {}).get("replies")
        return isinstance(rep, (list, dict)) and bool(rep)
    if kind == "syndication_profile":
        if isinstance(obj, dict):
            entries = obj.get("entries") or []
            if isinstance(entries, list) and any(
                isinstance(e, dict) and ("content" in e or "tweet" in e) for e in entries
            ):
                return True
        return False
    if kind == "syndication_tweet":
        return isinstance(obj, dict) and bool(obj.get("id_str") or obj.get("id"))
    if kind == "x_html":
        return False  # x.com serves a JS shell with no tweet/reply text
    return False


def _parse_json_body(body):
    try:
        return json.loads(body.decode("utf-8", "replace"))
    except Exception:
        return None


def _next_data_json(html):
    m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', html, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except Exception:
        return None


def retrieve(deadline):
    """Attempt all endpoints in order. Returns (log, texts, threads_found, auth_available)."""
    log = []
    texts = []
    threads_found = 0
    auth_available = False

    for kind, url, thread_source in ENDPOINTS:
        if time.time() > deadline:
            log.append({"endpoint": kind, "url": url, "http": None,
                        "status": "retrieval_budget_stop"})
            break
        status, body, dt, err = _get(url)
        obj = _parse_json_body(body) if body[:1] in (b"{", b"[") else None
        if status == 200 and err is None:
            if kind == "fxtwitter_replies" and isinstance(obj, dict):
                rep = obj.get("tweet", {}).get("replies")
                status_note = (f"parent_only (tweet.replies={rep})"
                               if isinstance(rep, int) else
                               "thread_payload" if _has_thread_payload(kind, obj) else "parent_only")
            elif kind == "x_html":
                status_note = "html_shell (no tweet/reply text)"
            elif _has_thread_payload(kind, obj):
                status_note = "thread_payload"
            else:
                status_note = "no_thread_payload"
        else:
            status_note = err or "unavailable"

        extracted = []
        if thread_source and status == 200 and obj is not None and _has_thread_payload(kind, obj):
            threads_found += 1
            _extract_json_texts(obj, extracted)
        elif thread_source and status == 200 and kind == "syndication_profile" and obj is None:
            next_data = _next_data_json(body.decode("utf-8", "replace"))
            if _has_thread_payload(kind, next_data):
                threads_found += 1
                _extract_json_texts(next_data, extracted)
        texts.extend(extracted)
        log.append({"endpoint": kind, "url": url, "http": status, "status": status_note,
                    "bytes": len(body), "seconds": round(dt, 2),
                    "extracted_texts": len(extracted)})
        print(f"RETRIEVE {kind} HTTP={status} {status_note} bytes={len(body)} "
              f"texts={len(extracted)} ({dt:.1f}s)", flush=True)

    # Read-only X API v2: only if a read-only bearer token already exists in env.
    # Never print or commit the token value.
    bearer = None
    for var in ("X_BEARER_TOKEN", "TWITTER_BEARER_TOKEN"):
        val = os.environ.get(var, "").strip()
        if val:
            bearer = val
            break
    v2_url = (f"https://api.twitter.com/2/tweets/search/recent"
              f"?query=conversation_id:{THREAD_ID}&max_results=100&tweet.fields=text,author_id,conversation_id")
    if bearer is None:
        auth_available = False
        log.append({"endpoint": "x_api_v2", "url": v2_url, "http": None,
                    "status": "skipped_no_bearer"})
        print("RETRIEVE x_api_v2 skipped_no_bearer", flush=True)
    elif time.time() > deadline:
        log.append({"endpoint": "x_api_v2", "url": v2_url, "http": None,
                    "status": "retrieval_budget_stop"})
        print("RETRIEVE x_api_v2 retrieval_budget_stop", flush=True)
    else:
        status, body, dt, err = _get(v2_url, {"Authorization": "Bearer " + bearer})
        obj = _parse_json_body(body) if body else None
        extracted = []
        if status == 200 and isinstance(obj, dict) and isinstance(obj.get("data"), list):
            auth_available = True
            threads_found += 1
            _extract_json_texts(obj["data"], extracted)
            note = f"thread_payload ({len(obj['data'])} tweets)"
        else:
            note = err or ("auth_rejected" if status in (401, 403) else "unavailable")
        texts.extend(extracted)
        log.append({"endpoint": "x_api_v2", "url": v2_url, "http": status,
                    "status": note, "bytes": len(body), "seconds": round(dt, 2),
                    "extracted_texts": len(extracted)})
        print(f"RETRIEVE x_api_v2 HTTP={status} {note} bytes={len(body)} "
              f"texts={len(extracted)} ({dt:.1f}s)", flush=True)
    return log, texts, threads_found, auth_available


def tokenize(texts):
    """Return (total_tokens, bip39_tokens, unique_bip39, new_words)."""
    all_tokens = []
    bip39 = set()
    for t in texts:
        toks = re.findall(r"[A-Za-z]+", t.lower())
        all_tokens.extend(toks)
        bip39.update(w for w in toks if w in BIP39_SET)
    new_words = sorted(bip39 - set(CORK_EXACT_11))
    return len(all_tokens), sum(1 for t in texts for w in re.findall(r"[A-Za-z]+", t.lower()) if w in BIP39_SET), sorted(bip39), new_words


def _orders():
    def asc(c): return tuple(c)
    def rot(c): return tuple(c[2:]) + tuple(c[:2])
    def step(c): return tuple(c[i % 7] for i in (0, 3, 6, 2, 5, 1, 4))
    def rev(c): return tuple(reversed(c))
    return [asc, rot, step, rev]


def bounded_candidates(pinned_idx, new_idx_set, seen, stats, t0, max_seconds, max_phrases):
    """C(n,7) x orders x 2048-slot completions, every phrase containing a new word."""
    tail = [r6.WIDX[w] for w in HINT1_ANCHORS]
    for combo in itertools.combinations(sorted(pinned_idx), 7):
        for order in _orders():
            head = order(combo)
            used = set(head)
            tail_free = [w for w in tail if w not in used]
            if len(tail_free) < 4:
                continue
            prefix11 = tuple(head + tail_free[:4])
            if not (set(prefix11) & new_idx_set):
                continue
            for _ent, idxs12 in r6.complete_slot_indices(prefix11, 11):
                if time.time() - t0 > max_seconds or stats["phrases"] >= max_phrases:
                    return
                stats["raw"] += 1
                ent = r6.entropy_if_valid_12(idxs12)
                if ent is None or ent in seen:
                    continue
                seen.add(ent)
                stats["phrases"] += 1
                stats["valid"] += 1
                yield (r6.idxs_to_phrase(idxs12), ent)


def pinned_candidates(pinned_idx, pin_duck, seen, stats, t0, max_seconds, max_phrases):
    """11! (or 12!) over a pinned set disjoint from §6.4's three sets, budget-capped."""
    base = list(pinned_idx)
    if pin_duck and r6.WIDX["duck"] in base:
        base.remove(r6.WIDX["duck"])
        perm_iter = itertools.permutations(base)
        prefix = (r6.WIDX["duck"],)
    else:
        perm_iter = itertools.permutations(base)
        prefix = ()
    for p in perm_iter:
        idxs12 = prefix + p
        if time.time() - t0 > max_seconds or stats["phrases"] >= max_phrases:
            return
        stats["raw"] += 1
        ent = r6.entropy_if_valid_12(idxs12)
        if ent is None or ent in seen:
            continue
        seen.add(ent)
        stats["phrases"] += 1
        stats["valid"] += 1
        yield (r6.idxs_to_phrase(idxs12), ent)


def run_sweep(candidates, stats, workers, max_seconds, t0, tag):
    """Exact SLIP-0010 m/44'/501'/0'/0' check over a candidate generator."""
    ctx = mp.get_context("fork")
    pool = ctx.Pool(workers, initializer=_w_init, initargs=(r6.TARGET_BYTES,))
    try:
        for res in pool.imap_unordered(_w_batch, _batch_iter(candidates, 1000), chunksize=1):
            if res:
                return res[0]
    finally:
        pool.terminate()
        pool.join()
    return None


def _batch_iter(candidates, size):
    buf = []
    for item in candidates:
        buf.append(item)
        if len(buf) >= size:
            yield buf
            buf = []
    if buf:
        yield buf


def selftest():
    """Plant a known 12-word phrase and prove the exact single-path verifier finds it."""
    import base58
    from mnemonic import Mnemonic
    words = Mnemonic("english").generate(128).split()
    phrase = " ".join(words)
    target = r5.derive_mode_pubkey(phrase, "", "m/44'/501'/0'/0'")
    seed = r6._pbkdf2_sha512(phrase.encode("utf-8"), b"mnemonic")
    hit = _check_slip0010(seed, base58.b58decode(target))
    if hit != "m/44'/501'/0'/0'":
        print(f"SELFTEST FAIL: planted phrase not found (hit={hit})")
        return 1
    # Exercise the worker path too.
    old = r6.TARGET_BYTES
    r6.TARGET_BYTES = base58.b58decode(target)
    try:
        stats = {"raw": 0, "valid": 0, "phrases": 0}
        gen = pinned_candidates([r6.WIDX[w] for w in words], False, set(), stats,
                                time.time(), 60, 1000)
        hit2 = run_sweep(gen, stats, 4, 60, time.time(), "selftest")
        if hit2 and hit2[0] == phrase:
            print(f"SELFTEST OK: exact SLIP-0010 m/44'/501'/0'/0' match "
                  f"(raw={stats['raw']}, valid={stats['valid']})")
            return 0
        print(f"SELFTEST FAIL: worker did not find planted phrase (raw={stats['raw']})")
        return 1
    finally:
        r6.TARGET_BYTES = old


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--max-seconds", type=float, default=900)
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--max-derivations", type=int, default=MAX_DERIVATIONS)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        return selftest()

    t_start = time.time()
    m = existing_match()
    if m:
        print(f"EXACT MATCH already recorded ({m}); stopping all phases.", flush=True)
        return 4
    print(f"target={r6.TARGET}", flush=True)
    print("found.txt check: no exact match", flush=True)

    deadline = t_start + min(args.max_seconds, RETRIEVAL_BUDGET)
    log, texts, threads_found, auth_available = retrieve(deadline)
    total_tokens, bip39_tokens, bip39_words, new_words = tokenize(texts)
    print(f"TOKENS total={total_tokens} bip39={bip39_tokens} unique_bip39={len(bip39_words)} "
          f"new_words={len(new_words)}", flush=True)
    print(f"NEW_BIP39_WORDS exact={new_words}", flush=True)
    print(f"AUTH auth_available={auth_available} thread_payloads={threads_found}", flush=True)

    if not new_words:
        print("CAPABILITY GAP: no authenticated/thread reply payload and no new BIP39 word; "
              "0 derivations. Phase 4 descheduled with recorded negative.", flush=True)
        return 3

    # Capture-only zero-repeat manifest (Rounds 1-6 + R6-A..G).
    print("preloading capture-only zero-repeat manifest ...", flush=True)
    seen, _prior, _s0, dt = r6.preload_prior_entropies()
    cap_stats, cap_dt = r7p.capture_r6_entropies(seen)
    print(f"manifest={len(seen):,} unique entropies (preload {dt:.1f}s + "
          f"capture {cap_dt:.1f}s)", flush=True)

    pinned = sorted(set(CORK_EXACT_11) | set(new_words))
    new_idx = {r6.WIDX[w] for w in new_words}
    stats = {"raw": 0, "valid": 0, "phrases": 0}
    t0 = time.time()
    max_phrases = min(args.max_derivations, int((args.max_seconds - (t0 - t_start)) * 20000))
    max_phrases = max(0, max_phrases)
    hit = None
    mode_tag = None

    if len(pinned) >= 12:
        # 11! only on a set disjoint from §6.4's three pinned sets.
        disjoint = [set(pinned) != set(v) for v in PINNED_3.values()]
        if all(disjoint) and max_phrases > 0:
            mode_tag = "pinned_11"
            print(f"PINNED {len(pinned)} words; running 11! (budget-capped {max_phrases:,} "
                  f"derivations, disjoint from §6.4 sets)", flush=True)
            gen = pinned_candidates([r6.WIDX[w] for w in pinned], "start with the duck" in " ".join(texts).lower(),
                                    seen, stats, t0, t_start + args.max_seconds, max_phrases)
            hit = run_sweep(gen, stats, args.workers, args.max_seconds, t0, mode_tag)
        else:
            print("PINNED set overlaps §6.4's three exhausted sets; falling to bounded sweep", flush=True)

    if hit is None and max_phrases > 0:
        mode_tag = "bounded_c_7"
        print(f"BOUNDED C({len(pinned)},7) x orders x 2048 completions "
              f"(<= {max_phrases:,} derivations)", flush=True)
        gen = bounded_candidates([r6.WIDX[w] for w in pinned], new_idx, seen, stats,
                                t0, t_start + args.max_seconds, max_phrases)
        hit = run_sweep(gen, stats, args.workers, args.max_seconds, t0, mode_tag)

    elapsed = time.time() - t0
    print(f"SLICE {mode_tag} raw={stats['raw']:,} valid={stats['valid']:,} "
          f"derivations={stats['phrases']:,} seconds={elapsed:.1f}", flush=True)
    if hit:
        phrase, path = hit
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(FOUND_FILE, "w") as fh:
            fh.write(f"source=round7_replies_verify\nmode={mode_tag}\nphrase={phrase}\n"
                     f"path={path}\ntarget={r6.TARGET}\n")
        print(f"*** EXACT MATCH mode={path}\n    phrase={phrase}\n"
              f"    (recorded gitignored: {FOUND_FILE})", flush=True)
        return 4
    print("RESULT negative (0 exact SLIP-0010 m/44'/501'/0'/0' matches)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
