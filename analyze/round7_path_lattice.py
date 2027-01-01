#!/usr/bin/env python3
"""Round 7: R7-E derivation index lattice (account/change/address paths).

For the top R6 phrase pool, sweep the BIP44-ish paths that R6's fixed 42 modes
do not cover:

  m/44'/501'/<account>'                       account 0..127 (3-level)
  m/44'/501'/<account>'/0'/0'                 account 0..127, change 0, addr 0 (4-level)
  m/44'/501'/0'/<change>/<address>             account 0, change 0..31, addr 0..15 (5-level)

The pool is stratified over the R6-A/E/B/C/D/G generators (capture-only, no
PBKDF2/Ed25519), so no (phrase, passphrase, path) triple repeats Rounds 1-6:
R6 used fixed indices, not this lattice.

Usage:
  python3 analyze/round7_path_lattice.py --selftest
  python3 analyze/round7_path_lattice.py --limit 48000 --tier2-limit 5000 \
      --workers 9 --max-seconds 1800
Exit 0 = completed, no exact match; 4 = exact match (phrase written to the
gitignored analyze/out/r7/found.txt).
"""
import argparse
import hashlib
import hmac
import multiprocessing as mp
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import round6_verify as r6
import round7_permute_verify as d7

HARDENED = 0x80000000
R6_GEN_NAMES = d7.R6_GEN_NAMES
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "analyze", "out", "r7")
FOUND_FILE = os.path.join(OUT_DIR, "found.txt")

# Five new passphrases for the E3/Tier-2 slice (R7-A2 full-sentence/numeric list).
E_PASS2 = [
    "correct horse battery staple",
    "if YOU are READING this YOU'RE smart",
    "start with the duck",
    "sailor",
    "abandon",
]

_W = {}


def _w_init(target_bytes, passphrases):
    _W["target"] = target_bytes
    _W["pps"] = passphrases


def _pub(k):
    from coincurve import PublicKey
    return PublicKey.from_valid_secret(k).format(compressed=True)


def _master(phrase, passphrase):
    seed = r6._pbkdf2_sha512(
        (phrase + (" " + passphrase if passphrase else "")).encode("utf-8"),
        b"mnemonic")
    i = hmac.new(b"Bitcoin seed", seed, hashlib.sha512).digest()
    return i[:32], i[32:]


def _check_paths(k, c, target):
    """Return the first matching path string, or None. 767 unique checks.

    128 x 3-level account' + 128 x 5-level account'/0'/0' + 511 x
    0'/change/address (change 0..31, address 0..15, skipping the 0/0 duplicate
    of the account-0 5-level above).
    """
    k44, c44 = r6._bip32_child(k, c, 44 | HARDENED)
    k501, c501 = r6._bip32_child(k44, c44, 501 | HARDENED)
    for acc in range(128):
        ka, ca = r6._bip32_child(k501, c501, acc | HARDENED)
        if _pub(ka) == target:
            return f"m/44'/501'/{acc}'"
        k00, c00 = r6._bip32_child(ka, ca, 0)
        k000, c000 = r6._bip32_child(k00, c00, 0)
        if _pub(k000) == target:
            return f"m/44'/501'/{acc}'/0'/0'"
        if acc == 0:
            for ch in range(32):
                kc, cc = r6._bip32_child(ka, ca, ch)
                for ad in range(16):
                    if ch == 0 and ad == 0:
                        continue  # duplicate of the account-0 5-level above
                    ka2, ca2 = r6._bip32_child(kc, cc, ad)
                    if _pub(ka2) == target:
                        return f"m/44'/501'/0'/{ch}/{ad}"
    return None


def _w_batch(batch):
    target = _W["target"]
    pps = _W["pps"]
    hits = []
    for phrase in batch:
        for pp in pps:
            k, c = _master(phrase, pp)
            path = _check_paths(k, c, target)
            if path is not None:
                hits.append((phrase, pp, path))
                break
    return hits


def _capture_r6(seen):
    """Add every R6-A..G entropy to `seen` with zero PBKDF2/Ed25519 calls."""
    stats = {"raw": 0, "valid": 0, "unique": 0}
    t0 = time.time()
    for name in R6_GEN_NAMES:
        fn = getattr(r6, name)
        for _ in fn(seen, stats):
            pass
    return stats, time.time() - t0


def _build_pool(limit, per_family):
    """Stratified R6-A/E/B/C/D/G phrase pool (capture-only)."""
    seen_prior, prior, s0_added, dt = r6.preload_prior_entropies()
    cap_seen = set(seen_prior)
    cap_stats, cap_dt = _capture_r6(cap_seen)
    manifest = len(cap_seen)
    pool_seen = set(seen_prior)
    pool = []
    t0 = time.time()
    for name in R6_GEN_NAMES:
        if len(pool) >= limit:
            break
        fn = getattr(r6, name)
        stats = {"raw": 0, "valid": 0, "unique": 0}
        n = 0
        for phrase in fn(pool_seen, stats):
            pool.append(phrase)
            n += 1
            if n >= per_family or len(pool) >= limit:
                break
    return pool, manifest, len(seen_prior), s0_added, dt, cap_dt, time.time() - t0


def _run_tier_exact(phrases, workers, pps, tag, max_seconds):
    """Tier with exact accounting; stops on first hit."""
    ctx = mp.get_context("fork")
    hits = []
    checked = 0
    derivs = 0
    batch_size = 256
    batches = [phrases[i:i + batch_size] for i in range(0, len(phrases), batch_size)]
    t0 = time.time()
    with ctx.Pool(workers, initializer=_w_init,
                  initargs=(r6.TARGET_BYTES, pps)) as pool:
        for bi, res in enumerate(pool.imap_unordered(_w_batch, batches, chunksize=1)):
            checked += len(batches[bi])
            derivs += len(batches[bi]) * len(pps) * 767
            if res:
                hits.extend(res)
                pool.terminate()
                break
            if time.time() - t0 > max_seconds:
                print(f"[{tag}] budget stop after {checked:,d} phrases", flush=True)
                pool.terminate()
                break
    return {"checked": checked, "derivs": derivs, "hits": hits,
            "seconds": round(time.time() - t0, 1)}


def selftest():
    from mnemonic import Mnemonic
    words = Mnemonic("english").generate(128).split()
    phrase = " ".join(words)
    k, c = _master(phrase, "")
    k44, c44 = r6._bip32_child(k, c, 44 | HARDENED)
    k501, c501 = r6._bip32_child(k44, c44, 501 | HARDENED)
    ka, ca = r6._bip32_child(k501, c501, 0 | HARDENED)
    k00, c00 = r6._bip32_child(ka, ca, 0)
    k000, c000 = r6._bip32_child(k00, c00, 0)
    target = _pub(k000)
    got = _check_paths(k, c, target)
    if got == "m/44'/501'/0'/0'/0'":
        print(f"SELFTEST OK: planted {phrase} found at {got}")
        return 0
    print(f"SELFTEST FAIL: got {got}")
    return 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit", type=int, default=48000)
    ap.add_argument("--per-family", type=int, default=8000)
    ap.add_argument("--tier2-limit", type=int, default=5000)
    ap.add_argument("--workers", type=int, default=9)
    ap.add_argument("--max-seconds", type=float, default=1800)
    ap.add_argument("--tier1-only", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()

    t_start = time.time()
    print(f"target={r6.TARGET}", flush=True)
    pool, manifest, prior_n, s0_added, preload_dt, cap_dt, build_dt = _build_pool(
        args.limit, args.per_family)
    print(f"preflight: prior={prior_n:,} stage0_added={s0_added:,} manifest={manifest:,} "
          f"in {preload_dt:.1f}s; R6 capture={cap_dt:.1f}s; pool={len(pool):,} "
          f"({build_dt:.1f}s)", flush=True)

    pps1 = [""]
    t1 = _run_tier_exact(pool, args.workers, pps1, "E-tier1", args.max_seconds)
    print(f"[E-tier1] checked={t1['checked']:,d} derivs={t1['derivs']:,d} "
          f"hits={len(t1['hits'])} seconds={t1['seconds']:.1f}", flush=True)
    if t1["hits"]:
        _write_hit(t1["hits"][0])
        print("*** EXACT MATCH (Tier 1)", flush=True)
        return 4

    if args.tier1_only:
        print("E TIER-1 NEGATIVE", flush=True)
        return 0

    top = pool[:args.tier2_limit]
    t2 = _run_tier_exact(top, args.workers, E_PASS2, "E-tier2", args.max_seconds - t1["seconds"])
    print(f"[E-tier2] checked={t2['checked']:,d} derivs={t2['derivs']:,d} "
          f"hits={len(t2['hits'])} seconds={t2['seconds']:.1f}", flush=True)
    if t2["hits"]:
        _write_hit(t2["hits"][0])
        print("*** EXACT MATCH (Tier 2)", flush=True)
        return 4

    print(f"E NEGATIVE: pool={len(pool):,} tier1_derivs={t1['derivs']:,d} "
          f"tier2_derivs={t2['derivs']:,d} wall={time.time() - t_start:.1f}s", flush=True)
    return 0


def _write_hit(hit):
    os.makedirs(OUT_DIR, exist_ok=True)
    phrase, pp, path = hit
    with open(FOUND_FILE, "w") as fh:
        fh.write(f"phrase={phrase}\npassphrase={pp}\npath={path}\n"
                 f"target={r6.TARGET}\n")
    print(f"recorded gitignored: {FOUND_FILE}", flush=True)


if __name__ == "__main__":
    sys.exit(main())