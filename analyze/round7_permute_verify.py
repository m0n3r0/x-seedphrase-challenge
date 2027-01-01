#!/usr/bin/env python3
"""Round 7: exhaustive 11! (or 12!) permutation sweep over a PINNED 12-word set.

This is the unsearched frontier recorded in data/round6-paradigm-shift.md §6.3:
"Unconstrained ordering of the 12 words ... 11! ≈ 39.9M permutations (~2.5M
checksum-valid) is only tractable once the exact 12-word set is pinned down."

R6-A did NOT cover this: it ran 12 fixed corkboard orders with one free 12th
slot (2048 completions each), 6!/7! partial permutations with 5 confirmed words
fixed, and a handful of spatial/lexical orders. None of those exhausts all
12! orderings of a pinned set.

Disjointness: the 16-byte entropy preload includes Rounds 1-6 (458,412 prior +
458,784 R6 new, captured capture-only here), so no (phrase, passphrase, path)
triple repeats. Tier A = 3 primary Solana paths; Tier B = the remaining 39 of
the 42 verified modes on the top `--tier2-cap` valid phrases.

Usage:
  python3 analyze/round7_permute_verify.py --selftest
  python3 analyze/round7_permute_verify.py --sets pineapple_fruit,shaker_mix,sombrero_hat \
      --pin duck --max-seconds 2400 --workers 10

Exit 0 = completed with no exact match (or healthy capture-only);
2 = premise/unpinned failure or manifest guard failure (missing/short);
4 = exact match (found in analyze/out/r7/found.txt, gitignored).
"""
import argparse
import itertools
import multiprocessing as mp
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import round6_verify as r6
import round5_verify as r5

from manifest_guard import (
    EXPECTED_MANIFEST_ENTROPIES,
    ManifestGuardError,
    load_r1_r6_manifest,
)

WIDX = r6.WIDX
entropy_if_valid_12 = r6.entropy_if_valid_12
idxs_to_phrase = r6.idxs_to_phrase
TARGET_BYTES = r6.TARGET_BYTES
CORK_EXACT_11 = r6.CORK_EXACT_11

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "analyze", "out", "r7")
FOUND_FILE = os.path.join(OUT_DIR, "found.txt")

# The three pinned 12-word sets: 11 exact BIP39 corkboard cards + one BIP39
# synonym resolving each non-BIP39 card (pineapple->fruit, shaker->mix,
# sombrero->hat), with the other two non-BIP39 cards dropped.
SETS = {
    "pineapple_fruit": CORK_EXACT_11 + ["fruit"],
    "shaker_mix": CORK_EXACT_11 + ["mix"],
    "sombrero_hat": CORK_EXACT_11 + ["hat"],
}
R6_GEN_NAMES = [
    "gen_R6_A_corkboard",
    "gen_R6_B_counts_dups",
    "gen_R6_C_wider_badges",
    "gen_R6_D_rebus_length_letter",
    "gen_R6_E_banner_arith",
    "gen_R6_G_unordered",
]

_W = {}


def _w_init(kind, target_bytes):
    _W["kind"] = kind
    _W["target"] = target_bytes


def _w_batch(batch):
    """Batch = list of (phrase, ent16). Returns list of (phrase, mode) hits."""
    kind = _W["kind"]
    target = _W["target"]
    pbkdf2 = r6._pbkdf2_sha512
    hits = []
    if kind == "tier_a":
        for phrase, _ent in batch:
            seed = pbkdf2(phrase.encode("utf-8"), b"mnemonic")
            hit = r6._check_tier_a_seed(seed, target)
            if hit is not None:
                hits.append((phrase, hit))
    elif kind == "tier_b_rem39":
        for phrase, ent in batch:
            pbytes = phrase.encode("utf-8")
            seed = pbkdf2(pbytes, b"mnemonic")
            hit = r6._check_tier_b_remaining_39(seed, pbytes, ent, target)
            if hit is not None:
                hits.append((phrase, hit))
    else:
        raise ValueError(f"unknown worker kind {kind}")
    return hits


def capture_r6_entropies(seen):
    """Capture-only pass over R6-A..G: adds their 16-byte entropies to `seen`
    with zero PBKDF2/Ed25519 calls. Returns (stats, seconds)."""
    stats = {"raw": 0, "valid": 0, "unique": 0}
    t0 = time.time()
    for name in R6_GEN_NAMES:
        fn = getattr(r6, name)
        for _ in fn(seen, stats):
            pass
    return stats, time.time() - t0


def _perm_tuples(base, pin_duck, fixed=()):
    if fixed:
        fixed = set(fixed)
        free_idx = [i for i in range(len(base)) if i not in fixed]
        head = [base[i] for i in sorted(fixed)]
        rest = [base[i] for i in free_idx]
        for p in itertools.permutations(rest):
            out = list(base)
            for i, v in zip(sorted(fixed), head):
                out[i] = v
            for i, v in zip(free_idx, p):
                out[i] = v
            yield tuple(out)
    elif pin_duck:
        head = base[0]
        rest = base[1:]
        for p in itertools.permutations(rest):
            yield (head,) + p
    else:
        for p in itertools.permutations(base):
            yield p


def _batch_iter(base, pin_duck, batch_size, seen, stats, t0, max_seconds, tier2,
                tier2_cap, fixed=()):
    buf = []
    for idxs in _perm_tuples(base, pin_duck, fixed):
        stats["raw"] += 1
        ent = entropy_if_valid_12(idxs)
        if ent is None:
            continue
        stats["valid"] += 1
        if ent in seen:
            continue
        seen.add(ent)
        stats["unique"] += 1
        phrase = idxs_to_phrase(idxs)
        buf.append((phrase, ent))
        if len(tier2) < tier2_cap:
            tier2.append((phrase, ent))
        if len(buf) >= batch_size:
            yield buf
            buf = []
        if time.time() - t0 > max_seconds:
            if buf:
                yield buf
            return
    if buf:
        yield buf


def _run_phase(base, pin_duck, workers, tier2_cap, max_seconds, stats, t0, tag, fixed=()):
    """Tier A over every valid permutation, then Tier B (39 modes) on the top tier2_cap valid phrases."""
    tier2 = []
    batch_iter = _batch_iter(base, pin_duck, 2000, _G_SEEN, stats, t0, max_seconds,
                            tier2, tier2_cap, fixed)
    hits = []
    ctx = mp.get_context("fork")
    pool = ctx.Pool(workers, initializer=_w_init, initargs=("tier_a", TARGET_BYTES))
    try:
        for res in pool.imap_unordered(_w_batch, batch_iter, chunksize=1):
            if res:
                hits.extend(res)
                break
    finally:
        pool.terminate()
        pool.join()
    if hits:
        return hits, tier2, stats, True

    # Tier B: remaining 39 of the 42 modes on the top tier2_cap valid phrases.
    stats_t2 = {"raw": 0, "valid": 0, "unique": 0}
    t2_start = time.time()
    batches = [tier2[i:i + 2000] for i in range(0, len(tier2), 2000)]
    with ctx.Pool(workers, initializer=_w_init,
                  initargs=("tier_b_rem39", TARGET_BYTES)) as pool:
        for res in pool.imap_unordered(_w_batch, batches, chunksize=1):
            if res:
                hits.extend(res)
    stats_t2["derivs"] = len(tier2) * 39
    print(f"[{tag}] Tier B: {len(tier2)} phrases x 39 modes = {stats_t2['derivs']} derivs "
          f"({time.time() - t2_start:.1f}s)", flush=True)
    return hits, tier2, stats, False


_G_SEEN = None


def _make_set(name):
    if name not in SETS:
        raise SystemExit(f"unknown set {name!r}; choose from {sorted(SETS)}")
    words = SETS[name]
    if len(words) != 12:
        raise SystemExit(f"set {name} has {len(words)} words, expected 12")
    if len(set(words)) != 12:
        raise SystemExit(f"set {name} contains duplicate words: {words}")
    return [WIDX[w] for w in words]


def run_set(name, pin_duck, workers, tier2_cap, max_seconds, t_start_global, fixed=()):
    base = _make_set(name)
    total_expected = math_perm_count(len(base), pin_duck) if not fixed else \
        math.factorial(len(base) - len(fixed))
    stats = {"raw": 0, "valid": 0, "unique": 0}
    t0 = time.time()
    print(f"=== set {name}: {len(base)} words, pin_duck={pin_duck}, fixed={fixed}, "
          f"expected permutations={total_expected:,} ===", flush=True)
    hits, tier2, stats, aborted = _run_phase(
        base, pin_duck, workers, tier2_cap, max_seconds, stats, t0, name, fixed)
    elapsed = time.time() - t0
    if aborted:
        print(f"[{name}] BUDGET STOP after {elapsed:.1f}s "
              f"(raw={stats['raw']:,} valid={stats['valid']:,} unique={stats['unique']:,})",
              flush=True)
        return None, stats, elapsed, "budget"
    if hits:
        phrase, mode = hits[0]
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(FOUND_FILE, "w") as fh:
            fh.write(f"set={name}\nphrase={phrase}\nmode={mode}\n"
                     f"target={r6.TARGET}\n")
        print(f"*** EXACT MATCH [{name}] mode={mode}\n    phrase={phrase}\n"
              f"    (recorded gitignored: {FOUND_FILE})", flush=True)
        return phrase, stats, elapsed, "match"
    print(f"[{name}] no match: raw={stats['raw']:,} valid={stats['valid']:,} "
          f"unique={stats['unique']:,} tier2={len(tier2):,} "
          f"({elapsed:.1f}s)", flush=True)
    return None, stats, elapsed, "negative"


def math_perm_count(n, pin_duck):
    import math
    return math.factorial(n - 1) if pin_duck else math.factorial(n)


def selftest():
    """Plant a known 12-word phrase and prove the pipeline finds it via Tier A."""
    import base58
    from mnemonic import Mnemonic
    words = Mnemonic("english").generate(128).split()
    base = [WIDX[w] for w in words]
    phrase = " ".join(words)
    target = r5.derive_mode_pubkey(phrase, "", "m/44'/501'/0'/0'")
    global TARGET_BYTES, _G_SEEN
    old = TARGET_BYTES
    TARGET_BYTES = base58.b58decode(target)
    _G_SEEN = set()
    try:
        stats = {"raw": 0, "valid": 0, "unique": 0}
        hits, tier2, stats, _ = _run_phase(base, False, 4, 1000, 120, stats,
                                          time.time(), "selftest", fixed=(0, 1, 2, 3, 4, 5))
        if hits and hits[0][0] == phrase:
            print(f"SELFTEST OK: found planted phrase via {hits[0][1]} "
                  f"(valid={stats['valid']}, unique={stats['unique']})")
            return 0
        print(f"SELFTEST FAIL: hits={hits} valid={stats['valid']} unique={stats['unique']}")
        return 1
    finally:
        TARGET_BYTES = old


def _load_manifest():
    """Rebuild the in-memory R1-R6 manifest and fail closed before deriving.

    Returns (seen, tier_b2_prior, s0_added, dt, cap_stats, cap_dt).  Raises
    ManifestGuardError (process exit 2) when the manifest is missing or short;
    no sweep/derivation has started by the time it raises.
    """
    print("preloading Rounds 1-6 entropies ...", flush=True)
    print("capturing R6-A..G entropies capture-only ...", flush=True)

    def _on_prior(seen, s0_added, dt):
        print(f"prior entropies={len(seen)} (stage0 added={s0_added}) in {dt:.1f}s",
              flush=True)

    seen, tier_b2_prior, s0_added, dt, cap_stats, cap_dt = load_r1_r6_manifest(
        expected=EXPECTED_MANIFEST_ENTROPIES, label="R1-R6 manifest",
        on_prior=_on_prior)
    print(f"R6 capture: raw={cap_stats['raw']:,} valid={cap_stats['valid']:,} "
          f"unique_total_after_capture={len(seen):,} in {cap_dt:.1f}s", flush=True)
    return seen, tier_b2_prior, s0_added, dt, cap_stats, cap_dt


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sets", default="pineapple_fruit,shaker_mix,sombrero_hat")
    ap.add_argument("--pin", choices=["duck", "none"], default="duck")
    ap.add_argument("--workers", type=int, default=10)
    ap.add_argument("--tier2-cap", type=int, default=20000)
    ap.add_argument("--max-seconds", type=float, default=2400)
    ap.add_argument("--capture-only", action="store_true",
                    help="rebuild the R6 entropy manifest capture-only (0 derivations)")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--list-sets", action="store_true")
    args = ap.parse_args(argv)

    if args.list_sets:
        for name, words in SETS.items():
            print(f"{name}: {' '.join(words)}")
        return 0
    if args.selftest:
        # Explicit planted-phrase pipeline self-test: it does not build the
        # R1-R6 manifest and is not an R8 sweep, so the fail-closed guard
        # intentionally does not apply here.
        return selftest()

    global _G_SEEN
    t_start = time.time()
    print(f"target={r6.TARGET}", flush=True)
    try:
        seen, tier_b2_prior, s0_added, dt, cap_stats, cap_dt = _load_manifest()
    except ManifestGuardError as exc:
        print(f"MANIFEST GUARD FAILURE (exit 2): {exc}", file=sys.stderr, flush=True)
        return 2
    _G_SEEN = seen
    if args.capture_only:
        print(f"CAPTURE-ONLY OK: manifest={len(seen):,} unique 16-byte entropies")
        return 0

    names = [s.strip() for s in args.sets.split(",") if s.strip()]
    overall = {"raw": 0, "valid": 0, "unique": 0}
    results = []
    for name in names:
        if time.time() - t_start > args.max_seconds:
            print(f"GLOBAL BUDGET reached before {name}; descheduling remaining sets",
                  flush=True)
            results.append((name, None, 0, "budget"))
            break
        phrase, stats, elapsed, status = run_set(
            name, args.pin == "duck", args.workers, args.tier2_cap,
            args.max_seconds, t_start)
        results.append((name, phrase, stats, elapsed, status))
        for k in ("raw", "valid", "unique"):
            overall[k] += stats[k]
        if status == "match":
            print("MATCH FOUND — stopping all sets.", flush=True)
            break

    print("\n=== SUMMARY ===", flush=True)
    for name, phrase, stats, elapsed, status in results:
        if stats is None:
            print(f"{name}: {status}")
        else:
            print(f"{name}: {status} raw={stats['raw']:,} valid={stats['valid']:,} "
                  f"unique={stats['unique']:,} seconds={elapsed:.1f}")
    print(f"TOTAL raw={overall['raw']:,} valid={overall['valid']:,} "
          f"unique={overall['unique']:,} wall={time.time() - t_start:.1f}s")
    if any(r[4] == "match" for r in results):
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())