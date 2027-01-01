#!/usr/bin/env python3
"""R7-A2: new full-sentence/quote/numeric passphrases on the top ~20k R6 phrases.

Scope (data/round7-paradigm-shift.md §3 R7-A / §5 step 2):
  A2 = top ~20k R6 phrases (stratified R6-A/E/B/C/D/G) x ~40 NEW passphrases
       x 3 primary Solana paths, Tier 1 bulk + Tier 2 on the top 5k,
       hard cap 900 s / <=2.5M derivations.

Disjointness: the passphrase set is filtered against
r6.R6_PASSPHRASES_NONEMPTY (the 19 R6 passphrases) and against the empty
passphrase, so every (phrase, passphrase, path) triple is new.  R6's own
42-mode slices and its 19 passphrases are never re-run; only the 42-mode
*engine* and the 3 primary paths are shared infrastructure.

Usage:
  python3 analyze/round7_a2_passphrase_verify.py --selftest
  python3 analyze/round7_a2_passphrase_verify.py --workers 8 --max-seconds 900

Exit 0 = completed, no exact match; 2 = premise/budget failure;
4 = exact match (found in analyze/out/r7/found_a2.txt, gitignored).
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import round6_verify as r6
import round7_permute_verify as r7p

OUT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "analyze", "out", "r7"
)
FOUND_FILE = os.path.join(OUT_DIR, "found_a2.txt")

# R6 family generators, in the plan's stratification order.
R6_FAMILY_NAMES = [
    "gen_R6_A_corkboard",
    "gen_R6_E_banner_arith",
    "gen_R6_B_counts_dups",
    "gen_R6_C_wider_badges",
    "gen_R6_D_rebus_length_letter",
    "gen_R6_G_unordered",
]
R6_FAMILY_SHORT = ["R6-A", "R6-E", "R6-B", "R6-C", "R6-D", "R6-G"]

# Candidate passphrases from the four official tweets / final-hint captions.
# build_passphrase_list() drops anything already used by R6 (see below).
PP_CANDIDATES = [
    "100 USDC",
    "100usdc",
    "100Usdc",
    "100 usdc",
    "2027",
    "17.8",
    "17.8K followers",
    "17.8k followers",
    "use your humain brain",
    "good luck human",
    "good luck, human",
    "see you next year",
    "it's going to be hard, but i'll be okay",
    "its going to be hard but i'll be okay",
    "it is going to be hard but i'll be okay",
    "hard but okay",
    "the duck starts it",
    "duck first",
    "not the cat not the dog",
    "not the cat, not the dog",
    "rule R",
    "rule-r",
    "rule R: literal BIP39 name",
    "one plus seven equals eight",
    "seven eight",
    "1 + 7 = 8 followers",
    "1+7=8 is the key",
    "the monitor says 17.8K",
    "your solana quant 17.8K followers",
    "start with the duck, not the cat",
    "the parrot is first",
    "the trophy is second",
    "guitar leaf panda book tower sock",
    "alien stole the globe",
    "panda not cat",
    "cocktail shaker",
    "pineapple fruit",
    "sombrero hat",
    "missing tag 6",
    "tag 6 occluded",
    "duplicate tag 7",
    "duplicate tag 12",
    "2x7 grid",
    "two by seven",
    "red string graph",
    "Eulerian path",
    "checksum",
    "BIP39",
    "SLIP-0010",
    "m/44'/501'/0'/0'",
]


def build_passphrase_list():
    """New passphrases only: drop R6's 19 and the empty passphrase."""
    r6_pp = set(r6.R6_PASSPHRASES_NONEMPTY)
    kept, dropped = [], []
    for pp in PP_CANDIDATES:
        (dropped if pp in r6_pp or pp == "" else kept).append(pp)
    seen, uniq = set(), []
    for pp in kept:
        if pp not in seen:
            seen.add(pp)
            uniq.append(pp)
    return uniq, dropped


def build_phrase_pool(per_family_cap, total, log=print):
    """Stratified R6 phrase pool from the six R6 generators (no PBKDF2).

    A fresh dedupe set is used on purpose: the R6 phrases themselves are the
    candidate base and are re-used only with NEW passphrases, so they must not
    be filtered out by the prior 917,196-entropy manifest.
    """
    pool, pool_seen = [], set()
    per_fam = {}
    for name, short in zip(R6_FAMILY_NAMES, R6_FAMILY_SHORT):
        st = {"raw": 0, "valid": 0, "unique": 0}
        sink = []
        fn = getattr(r6, name)
        for _ in fn(pool_seen, st, tier_b_sink=sink, tier_b_cap=per_family_cap):
            pass
        per_fam[short] = len(sink)
        log(f"[pool] {short:5s} raw={st['raw']:9,d} valid={st['valid']:8,d} "
            f"unique={st['unique']:8,d} -> sink={len(sink):6,d}")
        pool.extend(sink)
    # de-duplicate across families while preserving order
    seen, uniq = set(), []
    for phrase, ent in pool:
        if ent not in seen:
            seen.add(ent)
            uniq.append((phrase, ent))
    pool = uniq
    # stratify: equal share per family, then fill from the tail
    offsets, start = {}, 0
    for short in R6_FAMILY_SHORT:
        offsets[short] = (start, start + per_fam[short])
        start += per_fam[short]
    per_slot = max(1, total // len(R6_FAMILY_SHORT))
    picked, picked_set = [], set()
    for i in range(per_slot):
        for short in R6_FAMILY_SHORT:
            a, b = offsets[short]
            if i < (b - a):
                item = pool[a + i]
                if item[1] not in picked_set:
                    picked_set.add(item[1])
                    picked.append(item)
    if len(picked) < total:
        for item in pool:
            if len(picked) >= total:
                break
            if item[1] not in picked_set:
                picked_set.add(item[1])
                picked.append(item)
    picked = picked[:total]
    log(f"[pool] stratified={len(picked):,} unique phrases "
        f"(per-family caps={per_family_cap}, sink={sum(per_fam.values()):,})")
    return picked


def append_report(path, block):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "a") as fh:
        fh.write(block)


def selftest():
    """Plant a known phrase and prove the passphrase worker finds it."""
    import base58
    from mnemonic import Mnemonic

    words = Mnemonic("english").generate(128).split()
    phrase = " ".join(words)
    pp = "100 USDC"
    target = r6.derive_mode_pubkey_r6(phrase, pp, "m/44'/501'/0'/0'")
    old_target = r6.TARGET_BYTES
    r6.TARGET_BYTES = base58.b58decode(target)
    try:
        pool = [phrase]
        found, checked, timed_out = r6._run_pooled_stream(
            r6._make_pool(4, "tier_b_pp", [pp]),
            iter(pool),
            4,
            time.time() + 60,
            batch_size=8,
        )
        if found and found[0] == phrase and found[1] == pp:
            print(f"SELFTEST OK: found planted phrase via passphrase {found[1]!r} "
                  f"(checked={checked}, timed_out={timed_out})")
            return 0
        print(f"SELFTEST FAIL: found={found} checked={checked} timed_out={timed_out}")
        return 1
    finally:
        r6.TARGET_BYTES = old_target


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--max-seconds", type=float, default=900.0)
    ap.add_argument("--max-derivs", type=int, default=2_500_000)
    ap.add_argument("--phrases", type=int, default=20_000)
    ap.add_argument("--per-family-cap", type=int, default=4000)
    ap.add_argument("--tier2-phrases", type=int, default=5_000)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--report", default=None, help="append a markdown block to this file")
    args = ap.parse_args()

    if args.selftest:
        sys.exit(selftest())

    os.makedirs(OUT_DIR, exist_ok=True)
    t_start = time.time()
    print(f"target={r6.TARGET}", flush=True)
    print(f"workers={args.workers} max_seconds={args.max_seconds:.0f} "
          f"max_derivs={args.max_derivs:,} phrases={args.phrases:,} "
          f"tier2_phrases={args.tier2_phrases:,}", flush=True)

    # ---- premise: combined manifest must be complete before any spend ----
    # 458,412 Rounds 1-6 + capture-only R6-A..G (0 PBKDF2/Ed25519) == 917,196
    seen_prior, prior_b2, s0_added, dt_pre = r6.preload_prior_entropies()
    prior_base = len(seen_prior)
    cap_stats, cap_dt = r7p.capture_r6_entropies(seen_prior)
    print(f"[preload] prior_base={prior_base:,} "
          f"(stage0={s0_added:,}) captured_b2_prior={len(prior_b2):,} "
          f"r6_capture raw={cap_stats['raw']:,} valid={cap_stats['valid']:,} "
          f"unique_total={len(seen_prior):,} in {cap_dt:.1f}s", flush=True)
    if len(seen_prior) != 917_196:
        print(f"PREMISE GATE FAILED: manifest is {len(seen_prior):,}, expected 917,196; "
              f"refusing to sweep", flush=True)
        sys.exit(2)

    pp_list, dropped = build_passphrase_list()
    print(f"[passphrases] new={len(pp_list)} dropped_as_r6={len(dropped)}", flush=True)
    if len(pp_list) < 38:
        print(f"PREMISE GATE FAILED: only {len(pp_list)} new passphrases, need >=38", flush=True)
        sys.exit(2)

    pool = build_phrase_pool(args.per_family_cap, args.phrases)
    if len(pool) < 1000:
        print(f"PREMISE GATE FAILED: phrase pool only {len(pool)}", flush=True)
        sys.exit(2)

    # ---- budget: reserve Tier 2 (42 modes x top N) then fit Tier 1 ----
    n_phrases = len(pool)
    tier2_derivs = args.tier2_phrases * len(r6.ALL_42_MODES)
    per_phrase_pp = len(r6.TIER_A_MODES)
    room = args.max_derivs - tier2_derivs
    max_pp = max(0, room // (n_phrases * per_phrase_pp))
    use_pp = pp_list[:min(len(pp_list), max_pp)]
    tier1_derivs = n_phrases * len(use_pp) * per_phrase_pp
    print(f"[budget] tier1={n_phrases:,} phrases x {len(use_pp)} pp x "
          f"{per_phrase_pp} paths = {tier1_derivs:,} | tier2={args.tier2_phrases:,} x "
          f"{len(r6.ALL_42_MODES)} = {tier2_derivs:,} | total="
          f"{tier1_derivs + tier2_derivs:,} / cap {args.max_derivs:,}", flush=True)
    if tier1_derivs + tier2_derivs > args.max_derivs:
        print("BUDGET GATE FAILED: planned total exceeds cap", flush=True)
        sys.exit(2)

    deadline = t_start + args.max_seconds
    t0 = time.time()
    tier1_items = [phrase for phrase, _ent in pool]
    found, checked, timed_out = r6._run_pooled_stream(
        r6._make_pool(args.workers, "tier_b_pp", use_pp),
        iter(tier1_items),
        args.workers,
        deadline,
        batch_size=128,
    )
    t1 = time.time()
    t1_derivs = checked * len(use_pp) * per_phrase_pp
    if found is not None:
        phrase, pp, mode = found
        confirm = r6.derive_mode_pubkey_r6(phrase, pp, mode)
        ok = confirm == r6.TARGET
        print(f"*** TIER-1 HIT: phrase={phrase!r} pp={pp!r} mode={mode} "
              f"confirmed={ok} pubkey={confirm}", flush=True)
        if ok:
            with open(FOUND_FILE, "w") as fh:
                fh.write(f"phrase={phrase}\npassphrase={pp}\nmode={mode}\n"
                         f"target={r6.TARGET}\n")
            print(f"recorded (gitignored): {FOUND_FILE}", flush=True)
        print(f"[R7-A2 tier1] phrases_checked={checked:,} derivations={t1_derivs:,} "
              f"seconds={t1 - t0:.1f} result={'MATCH' if ok else 'UNCONFIRMED'}")
        if args.report:
            append_report(args.report, (
                f"\n### R7-A2 (tier 1) — "
                f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t1))}\n\n"
                f"| phrases_checked | checksum-valid | unique | derivations | seconds "
                f"| result |\n|---:|---:|---:|---:|---:|---|\n"
                f"| {checked:,} | {checked:,} | {checked:,} | {t1_derivs:,} | "
                f"{t1 - t0:.1f} | {'MATCH' if ok else 'UNCONFIRMED'} |\n"
            ))
        sys.exit(4 if ok else 1)

    # ---- Tier 2: 42 modes on the top tier2_phrases (39 remaining + 3 primary) ----
    t2 = pool[: args.tier2_phrases]
    t2_phrases = [phrase for phrase, _ent in t2]
    t2_start = time.time()
    t2_deadline = min(deadline, time.time() + max(1.0, args.max_seconds - (t2_start - t_start)))
    found2, checked2a, _ = r6._run_pooled_stream(
        r6._make_pool(args.workers, "tier_b_rem39", []),
        iter(t2),
        args.workers,
        t2_deadline,
        batch_size=128,
    )
    checked2b = 0
    if found2 is None and time.time() < t2_deadline:
        found2, checked2b, _ = r6._run_pooled_stream(
            r6._make_pool(args.workers, "tier_b_pp", [""]),
            iter(t2_phrases),
            args.workers,
            t2_deadline,
            batch_size=128,
        )
    t2_end = time.time()
    checked2 = checked2a + checked2b
    t2_derivs = (checked2a * (len(r6.ALL_42_MODES) - len(r6.TIER_A_MODES))
                 + checked2b * len(r6.TIER_A_MODES))
    if found2 is not None:
        phrase, pp, mode = found2
        confirm = r6.derive_mode_pubkey_r6(phrase, pp, mode)
        ok = confirm == r6.TARGET
        print(f"*** TIER-2 HIT: phrase={phrase!r} pp={pp!r} mode={mode} "
              f"confirmed={ok} pubkey={confirm}", flush=True)
        if ok:
            with open(FOUND_FILE, "w") as fh:
                fh.write(f"phrase={phrase}\npassphrase={pp}\nmode={mode}\n"
                         f"target={r6.TARGET}\n")
        print(f"[R7-A2 tier2] phrases_checked={checked2:,} derivations={t2_derivs:,} "
              f"seconds={t2_end - t2_start:.1f} result={'MATCH' if ok else 'UNCONFIRMED'}")
        if args.report:
            append_report(args.report, (
                f"\n### R7-A2 (tier 2) — "
                f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t2_end))}\n\n"
                f"| phrases_checked | checksum-valid | unique | derivations | seconds "
                f"| result |\n|---:|---:|---:|---:|---:|---|\n"
                f"| {checked2:,} | {checked2:,} | {checked2:,} | {t2_derivs:,} | "
                f"{t2_end - t2_start:.1f} | {'MATCH' if ok else 'UNCONFIRMED'} |\n"
            ))
        sys.exit(4 if ok else 1)

    total_derivs = t1_derivs + t2_derivs
    print(f"[R7-A2 tier2] phrases={len(t2):,} x 42 modes -> derivations={t2_derivs:,} "
          f"({t2_end - t2_start:.1f}s)", flush=True)
    print(f"[R7-A2] NEGATIVE tier1_derivs={t1_derivs:,} tier2_derivs={t2_derivs:,} "
          f"total={total_derivs:,} seconds={t2_end - t_start:.1f} "
          f"(timed_out_tier1={timed_out})", flush=True)
    if args.report:
        append_report(args.report, (
            f"\n### R7-A2 — "
            f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t2_end))}\n\n"
            f"phrases={n_phrases:,} new_passphrases_used={len(use_pp)} "
            f"(of {len(pp_list)} candidates; budget-trimmed to the "
            f"{args.max_derivs:,} cap)\n\n"
            f"| pass | phrases_checked | derivations | seconds | result |\n"
            f"|---|---:|---:|---:|---|\n"
            f"| tier1 (3 paths x new pp) | {checked:,} | {t1_derivs:,} | "
            f"{t1 - t0:.1f} | no match |\n"
            f"| tier2 (42 modes, top {len(t2):,}, pp=\"\") | {checked2:,} | "
            f"{t2_derivs:,} | {t2_end - t2_start:.1f} | no match |\n"
            f"| total | | {total_derivs:,} | {t2_end - t_start:.1f} | NEGATIVE |\n"
        ))
    sys.exit(0)


if __name__ == "__main__":
    main()