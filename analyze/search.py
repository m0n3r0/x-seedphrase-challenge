#!/usr/bin/env python3
"""Search candidate 12-word phrases against the target Solana pubkey.

Usage: python3 analyze/search.py candidates.json [--workers N] [--paths ...]
candidates.json is a list of 12 lists of candidate BIP39 words (one per position).
"""
import json, sys, os, itertools, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify import pubkey_from_words, TARGET

DEFAULT_PATHS = ["m/44'/501'/0'/0'", "m/44'/501'/0'", "m/44'/501'/0'/0", "m/44'/501'"]

_STATE = {}

def _init(paths, passphrase):
    _STATE["paths"] = paths
    _STATE["passphrase"] = passphrase

def _test(phrase):
    for path in _STATE["paths"]:
        if pubkey_from_words(phrase, _STATE["passphrase"], path) == TARGET:
            return (phrase, path)
    return None

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("candidates")
    ap.add_argument("--workers", type=int, default=max(1, os.cpu_count() or 1))
    ap.add_argument("--passphrase", default="")
    ap.add_argument("--paths", nargs="*", default=DEFAULT_PATHS)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    lists = json.load(open(args.candidates))
    assert len(lists) == 12, "need 12 position lists"
    total = 1
    for l in lists: total *= len(l)
    print(f"candidates: {total:,} x {len(args.paths)} paths, workers={args.workers}", flush=True)
    t0 = time.time()
    phrases = (" ".join(p) for p in itertools.product(*lists))
    found = None
    count = 0
    with Pool(args.workers, initializer=_init, initargs=(args.paths, args.passphrase)) as pool:
        for res in pool.imap_unordered(_test, phrases, chunksize=64):
            count += 1
            if res:
                found = res
                break
            if args.limit and count >= args.limit:
                break
            if count % 50000 == 0:
                print(f"  {count:,}/{total:,} ({time.time()-t0:.0f}s)", flush=True)
    if found:
        print("MATCH FOUND")
        print("path:", found[1])
        print("phrase:", found[0])
    else:
        print(f"no match after {count:,} candidates ({time.time()-t0:.1f}s)")

if __name__ == "__main__":
    main()
