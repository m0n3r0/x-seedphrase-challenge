#!/usr/bin/env python3
"""R7-E Round-1 wallet scope: E1 ledger + new E2 slices only.

The old R7-E run (d6c6f1a / analyze/out/r7/e_lattice.log) is recorded on main:
  Tier 1: 48,128 R6-only phrases x 767 paths = 36,914,176 derivs
  Tier 2: top 4,864 of that pool x 5 passphrases x 767 paths = 18,653,440 derivs
  Total: 55,567,616 derivs, 0 hits, 1231.0s (budget stop at 1200s).

This driver runs ONLY new (phrase, passphrase, path) triples:
  - 11,042 R5/Stage-0 anchor phrases (not in the old R6-only pool) x 767
  - 4,872 extra R6 phrases beyond the recorded 48,128 (the 50,000 R6 pool minus
    the 48,000 default pool, minus a 128-phrase buffer for the log's 48,128 vs
    48,000 discrepancy)
  - top 5,000 new-pool phrases (anchors first) x 5 new passphrases x 767

It reuses analyze/round7_path_lattice.py's path check and passphrase list.  The
old slices are skipped, not re-derived.  Cap: 1800s / 60M derivations / 8 workers.
Exit 0 = complete negative or budget stop; 4 = exact match (gitignored found.txt);
2 = missing dependency / bad cap.
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import round6_verify as r6
    import round7_permute_verify as d7
    from round7_path_lattice import _master, _check_paths, E_PASS2
except ImportError as exc:
    sys.stderr.write(f"ERROR: missing required module/dependency: {exc}\n")
    sys.exit(2)

MAX_DERIVS = 60_000_000
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "analyze", "out", "r7")
FOUND_FILE = os.path.join(OUT_DIR, "found.txt")
_WORKER_STATE = {}

# Old recorded slices (from d6c6f1a / analyze/out/r7/e_lattice.log).
OLD_TIER1_PHRASES = 48_128
OLD_TIER2_PHRASES = 4_864
OLD_PATHS = 767
OLD_TIER1_DERIVS = OLD_TIER1_PHRASES * OLD_PATHS
OLD_TIER2_DERIVS = OLD_TIER2_PHRASES * len(E_PASS2) * OLD_PATHS
OLD_BUFFER = 128  # log says pool 48,000 but checked/derivs say 48,128


def _build_r6_pool(limit, per_family):
    """R6-only stratified pool, same order/coverage as round7_path_lattice.py."""
    seen_prior, prior, s0_added, dt = r6.preload_prior_entropies()
    pool_seen = set(seen_prior)
    pool = []
    for name in d7.R6_GEN_NAMES:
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
    return pool, prior


def _w_init(target_bytes, passphrases):
    _WORKER_STATE["target"] = target_bytes
    _WORKER_STATE["pps"] = passphrases


def _w_batch(batch):
    target = _WORKER_STATE["target"]
    pps = _WORKER_STATE["pps"]
    hits = []
    for phrase in batch:
        for pp in pps:
            k, c = _master(phrase, pp)
            path = _check_paths(k, c, target)
            if path is not None:
                hits.append((phrase, pp, path))
                break
    return hits


def _run_tier_exact(phrases, workers, pps, tag, max_seconds, deriv_cap=MAX_DERIVS):
    """Run one tier; stop on hit or budget.  Returns accounting."""
    import multiprocessing as mp

    planned = len(phrases) * len(pps) * 767
    if planned > deriv_cap:
        raise RuntimeError(f"{tag}: planned {planned:,} > cap {deriv_cap:,}")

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
            "seconds": round(time.time() - t0, 1), "planned": planned}


def _write_hit(hit):
    os.makedirs(OUT_DIR, exist_ok=True)
    phrase, pp, path = hit
    with open(FOUND_FILE, "w") as fh:
        fh.write(f"phrase={phrase}\npassphrase={pp}\npath={path}\n"
                 f"target={r6.TARGET}\n")
    print(f"recorded gitignored: {FOUND_FILE}", flush=True)


def _selftest():
    from mnemonic import Mnemonic
    words = Mnemonic("english").generate(128).split()
    phrase = " ".join(words)
    k, c = _master(phrase, "")
    k44, c44 = r6._bip32_child(k, c, 44 | 0x80000000)
    k501, c501 = r6._bip32_child(k44, c44, 501 | 0x80000000)
    ka, ca = r6._bip32_child(k501, c501, 0 | 0x80000000)
    k00, c00 = r6._bip32_child(ka, ca, 0)
    k000, c000 = r6._bip32_child(k00, c00, 0)
    from coincurve import PublicKey
    target = PublicKey.from_valid_secret(k000).format(compressed=True)
    got = _check_paths(k, c, target)
    if got == "m/44'/501'/0'/0'/0'":
        print(f"SELFTEST OK: planted phrase found at {got}")
        return 0
    print(f"SELFTEST FAIL: got {got}")
    return 1


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--max-seconds", type=float, default=1800)
    ap.add_argument("--max-derivations", type=int, default=MAX_DERIVS)
    ap.add_argument("--tier1-only", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        return _selftest()

    t_start = time.time()
    print(f"target={r6.TARGET}", flush=True)

    r6_50k, prior = _build_r6_pool(50_000, 9_000)
    old_48k = r6_50k[:48_000]
    extras = r6_50k[48_000:48_000 + 5_000]
    old_48128 = old_48k + extras[:OLD_BUFFER]
    new_r6 = extras[OLD_BUFFER:]
    old_set = {r6.phrase_to_entropy(p) for p in old_48128}
    print(f"ledger: old Tier1={OLD_TIER1_PHRASES:,} x {OLD_PATHS} "
          f"({OLD_TIER1_DERIVS:,}); old Tier2={OLD_TIER2_PHRASES:,} x "
          f"{len(E_PASS2)} x {OLD_PATHS} ({OLD_TIER2_DERIVS:,}); "
          f"old buffer={OLD_BUFFER}", flush=True)
    print(f"R6 50k pool={len(r6_50k):,}; old 48k={len(old_48k):,}; "
          f"extras={len(extras):,}; new R6={len(new_r6):,}", flush=True)

    # Anchors: the high-conviction R5/Stage-0 prior phrases, not in the R6 pool.
    seen_ent = set()
    anchor_unique = []
    for p, _ in prior:
        ent = r6.phrase_to_entropy(p)
        if ent is None or ent in seen_ent:
            continue
        seen_ent.add(ent)
        anchor_unique.append(p)
    print(f"anchors={len(anchor_unique):,} (prior entries={len(prior):,})", flush=True)

    tier1_phrases = anchor_unique + new_r6
    seen = set()
    tier1_unique = []
    for p in tier1_phrases:
        ent = r6.phrase_to_entropy(p)
        if ent is None or ent in seen:
            continue
        seen.add(ent)
        tier1_unique.append(p)
    assert not (seen & old_set), "new Tier 1 overlaps the recorded old Tier 1"
    print(f"new Tier 1 phrases={len(tier1_unique):,} "
          f"(anchors {len(anchor_unique):,} + new R6 {len(new_r6):,})", flush=True)

    # Tier 2: top 5,000 of the new pool (anchors first).  The old Tier 2 was
    # the top 4,864 R6-only phrases; anchors are disjoint from it.
    tier2_phrases = anchor_unique[:5_000]
    old_t2_set = {r6.phrase_to_entropy(p) for p in old_48128[:OLD_TIER2_PHRASES]}
    tier2_unique = []
    seen2 = set()
    for p in tier2_phrases:
        ent = r6.phrase_to_entropy(p)
        if ent is None or ent in seen2 or ent in old_t2_set:
            continue
        seen2.add(ent)
        tier2_unique.append(p)
    print(f"new Tier 2 phrases={len(tier2_unique):,} "
          f"(of top-5k anchors; old Tier2 skipped)", flush=True)

    planned1 = len(tier1_unique) * 767
    planned2 = len(tier2_unique) * len(E_PASS2) * 767
    total_planned = planned1 + planned2
    print(f"planned: Tier1={planned1:,} Tier2={planned2:,} TOTAL={total_planned:,} "
          f"(cap {args.max_derivations:,})", flush=True)
    if args.dry_run:
        print("DRY RUN: no derivations started", flush=True)
        return 0
    if total_planned > args.max_derivations:
        print(f"ERROR: planned {total_planned:,} exceeds cap {args.max_derivations:,}; "
              f"refusing to start", flush=True)
        return 2

    t1 = _run_tier_exact(tier1_unique, args.workers, [""], "E-tier1",
                         args.max_seconds, args.max_derivations)
    print(f"[E-tier1] checked={t1['checked']:,d} derivs={t1['derivs']:,d} "
          f"hits={len(t1['hits'])} seconds={t1['seconds']:.1f}", flush=True)
    if t1["hits"]:
        _write_hit(t1["hits"][0])
        print("*** EXACT MATCH (Tier 1)", flush=True)
        return 4
    if args.tier1_only:
        print("E TIER-1 NEGATIVE", flush=True)
        return 0

    remaining = max(0.0, args.max_seconds - t1["seconds"])
    t2_cap = max(0, args.max_derivations - t1["derivs"])
    t2 = _run_tier_exact(tier2_unique, args.workers, E_PASS2, "E-tier2",
                         remaining, t2_cap)
    print(f"[E-tier2] checked={t2['checked']:,d} derivs={t2['derivs']:,d} "
          f"hits={len(t2['hits'])} seconds={t2['seconds']:.1f}", flush=True)
    if t2["hits"]:
        _write_hit(t2["hits"][0])
        print("*** EXACT MATCH (Tier 2)", flush=True)
        return 4

    total_derivs = t1["derivs"] + t2["derivs"]
    print(f"E NEGATIVE (new slices only): tier1_derivs={t1['derivs']:,d} "
          f"tier2_derivs={t2['derivs']:,d} total={total_derivs:,d} "
          f"wall={time.time() - t_start:.1f}s", flush=True)
    print(f"ledger: old slices skipped 48,128x767 + 4,864x{len(E_PASS2)}x767; "
          f"new slices only; no exact match", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())