#!/usr/bin/env python3
"""R7-B — the 5-cipher tweet as a ciphertext: route grid / Vigenere-Quagmire / 42-mode.

Implements data/round7-paradigm-shift.md §3 R7-B:
  B1 5-column route grid: 5! family orders x 8 routes over the 63-token
     5-family stream (13 binary / 13 Morse / 13 Braille / 12 A1Z26 / 12 T9),
     concatenating every 12-word window plus position rules (every 5th,
     prime/Fibonacci positions, run lengths mod 2048, family sequence base-5
     mod 2048).
  B2 Vigenere/Quagmire with the 63-symbol family sequence as key: 5! renamings
     (120 keys), decrypt mod 2048/26/13 of the badge/equation/monitor numeric
     streams and the 63 token values mod 2048, map to BIP39 words, form
     12-word phrases.  Quagmire variant: five family alphabets, keyword from
     tweet words, all 5! key orders.
  B3 42-mode expansion on the new 12-word sequences + Tier 2 on the top 5k,
     hard cap 900 s / <=1M derivations.

The token stream and its 5-family classification come from
analyze/round4_tweet_hint.py (63/63 tokens decoded unambiguously in R4); R4's
22 plaintext windows with 9 paths are NOT re-run.  Here the raw token stream
is treated as a ciphertext and new route/key/index sequences are produced.

Usage:
  python3 analyze/round7_b_tweet_verify.py --selftest
  python3 analyze/round7_b_tweet_verify.py --workers 8 --max-seconds 900

Exit 0 = completed, no exact match; 2 = premise/budget failure;
4 = exact match (found in analyze/out/r7/found_b.txt, gitignored).
"""
import argparse
import itertools
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import round6_verify as r6
import round4_tweet_hint as r4

OUT_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "analyze", "out", "r7"
)
FOUND_FILE = os.path.join(OUT_DIR, "found_b.txt")
TWEET_HINT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "tweet-hint.md"
)

FAMILIES = ("B", "M", "R", "A", "T")
DECODER_TO_FAMILY = {
    "binary": "B", "morse": "M", "braille": "R", "a1z26": "A", "t9": "T",
}
# Numeric ciphertext sources documented in data/round4-tweet-hint.md §2/§3.
NUMERIC_SOURCES = {
    "badges_7": [1, 3, 4, 5, 6, 9, 12],
    "badges_8": [1, 2, 3, 4, 5, 6, 9, 12],
    "equation": [1, 7, 8],
    "monitor_17800": [17, 8, 1000],
    "monitor_17.8K": [17800],
}
QUAGMIRE_KEYWORDS = ["giveaway", "verified", "crypto", "2027"]


# ---------------------------------------------------------------------------
# Token stream + B1 route grid
# ---------------------------------------------------------------------------


def load_token_stream():
    """Return [(token, word, family)] for the 63 fenced tokens."""
    raw = open(TWEET_HINT).read()
    block = re.search(r"```\n(.*?)\n```", raw, re.S).group(1)
    tokens = [t.strip() for line in block.strip().splitlines() for t in line.split("/") if t.strip()]
    if len(tokens) != 63:
        raise SystemExit(f"premise gate: expected 63 tokens, parsed {len(tokens)}")
    out = []
    for tok in tokens:
        hits = r4.classify(tok)
        if not hits:
            raise SystemExit(f"premise gate: token {tok!r} decoded in no family")
        name, word = next(iter(hits.items()))
        family = DECODER_TO_FAMILY.get(name)
        if family is None:
            raise SystemExit(f"premise gate: unknown decoder {name!r} for {tok!r}")
        out.append((tok, word.lower(), family))
    counts = {f: sum(1 for _t, _w, fam in out if fam == f) for f in FAMILIES}
    if counts != {"B": 13, "M": 13, "R": 13, "A": 12, "T": 12}:
        raise SystemExit(f"premise gate: unexpected family counts {counts}")
    return out


def build_grid(fam_words, order):
    """5-column grid; column j = family order[j], rows in original token order."""
    cols = [fam_words[f] for f in order]
    nrow = max(len(c) for c in cols)
    return [
        [cols[c][r] if r < len(cols[c]) else None for c in range(5)]
        for r in range(nrow)
    ]


def route_cells(grid, route):
    nrow, ncol = len(grid), 5
    valid = lambda r, c: grid[r][c] is not None
    if route == "row_major":
        return [(r, c) for r in range(nrow) for c in range(ncol) if valid(r, c)]
    if route == "col_major":
        return [(r, c) for c in range(ncol) for r in range(nrow) if valid(r, c)]
    if route == "serpentine_rows":
        out = []
        for r in range(nrow):
            for c in (range(ncol) if r % 2 == 0 else range(ncol - 1, -1, -1)):
                if valid(r, c):
                    out.append((r, c))
        return out
    if route == "serpentine_cols":
        out = []
        for c in range(ncol):
            for r in (range(nrow) if c % 2 == 0 else range(nrow - 1, -1, -1)):
                if valid(r, c):
                    out.append((r, c))
        return out
    if route == "reverse_rows":
        return [(r, c) for r in range(nrow - 1, -1, -1) for c in range(ncol) if valid(r, c)]
    if route == "reverse_cols":
        return [(r, c) for c in range(ncol - 1, -1, -1) for r in range(nrow) if valid(r, c)]
    if route == "spiral":
        out, top, bottom, left, right = [], 0, nrow - 1, 0, ncol - 1
        while top <= bottom and left <= right:
            for c in range(left, right + 1):
                if valid(top, c):
                    out.append((top, c))
            top += 1
            for r in range(top, bottom + 1):
                if valid(r, right):
                    out.append((r, right))
            right -= 1
            if top <= bottom:
                for c in range(right, left - 1, -1):
                    if valid(bottom, c):
                        out.append((bottom, c))
                bottom -= 1
            if left <= right:
                for r in range(bottom, top - 1, -1):
                    if valid(r, left):
                        out.append((r, left))
                left += 1
        return out
    if route == "diagonals":
        out = []
        for s in range(0, nrow + ncol - 1):
            rng = range(s, -1, -1) if s % 2 == 0 else range(0, s + 1)
            for r in rng:
                c = s - r
                if 0 <= r < nrow and 0 <= c < ncol and valid(r, c):
                    out.append((r, c))
        return out
    raise ValueError(f"unknown route {route!r}")


ROUTES = [
    "row_major", "col_major", "serpentine_rows", "serpentine_cols",
    "reverse_rows", "reverse_cols", "spiral", "diagonals",
]


def _is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def _fib_upto(n):
    a, b, out = 1, 1, []
    while a <= n:
        out.append(a)
        a, b = b, a + b
    return out


def _seq_from_cells(grid, cells):
    return [grid[r][c] for r, c in cells]


def b1_routes(fam_words):
    """Yield (route_id, word_sequence) for all 5! family orders x 8 routes."""
    for perm in itertools.permutations(FAMILIES):
        grid = build_grid(fam_words, perm)
        for route in ROUTES:
            yield f"{'/'.join(perm)}|{route}", _seq_from_cells(grid, route_cells(grid, route))


def rule_word_windows(words):
    """Position rules over a word sequence -> list of (rule_id, word_subsequence)."""
    out = []
    if len(words) >= 12:
        out.append(("all", words))
    out.append(("every5th", words[4::5]))
    out.append(("prime_positions", [w for i, w in enumerate(words, start=1) if _is_prime(i)]))
    fibs = _fib_upto(len(words))
    out.append(("fibonacci_positions", [w for i, w in enumerate(words, start=1) if i in fibs]))
    return [(rid, seq) for rid, seq in out if len(seq) >= 12]


def rule_value_sequences(words, fam_words, order):
    """Position rules that yield integers mod 2048 (run lengths, base-5 family)."""
    seq = "".join(fam_words_inv(words, fam_words, order))
    # family-run lengths mod 2048
    runs, cur, prev = [], 1, seq[0] if seq else None
    for ch in seq[1:]:
        if ch == prev:
            cur += 1
        else:
            runs.append(cur)
            cur, prev = 1, ch
    if prev is not None:
        runs.append(cur)
    run_vals = [r % 2048 for r in runs[:12]]
    while len(run_vals) < 12:
        run_vals.append(run_vals[-1] if run_vals else 0)
    # sliding 5-symbol base-5 windows mod 2048
    base5 = []
    for i in range(0, max(0, len(seq) - 4)):
        v = 0
        for ch in seq[i:i + 5]:
            v = v * 5 + FAMILIES.index(ch)
        base5.append(v % 2048)
    base5_vals = (base5[:12] if len(base5) >= 12 else
                  (base5 + [0] * 12)[:12])
    return {"run_lengths_mod2048": run_vals, "family_base5_mod2048": base5_vals}


def fam_words_inv(words, fam_words, order):
    """Recover the family letter of each word in a route sequence."""
    rev = {}
    for f in order:
        for w in fam_words[f]:
            rev.setdefault(w, f)
    return [rev.get(w, "?") for w in words]


def values_to_phrase(vals12):
    """12 integers mod 2048 -> 12-word BIP39 phrase if the checksum is valid."""
    idxs = [int(v) % 2048 for v in vals12[:12]]
    while len(idxs) < 12:
        idxs.append(0)
    if r6.entropy_if_valid_12(idxs) is None:
        return None
    return r6.idxs_to_phrase(idxs)


def b2_candidates(fam_words, token_fams, token_idx):
    """Vigenere/Quagmire over the family sequence as key -> 12-word phrases."""
    cands = set()
    seq = [FAMILIES.index(w) for w in token_fams]
    # 120 renamings of the 5 symbols to key values 0-4
    for perm in itertools.permutations(range(5)):
        key = [perm[s] for s in seq]
        for sname, src in NUMERIC_SOURCES.items():
            for M in (2048, 26, 13):
                vals = [(int(c) - k) % M for c, k in zip(src, itertools.cycle(key))]
                # tile the short stream to 12 values with the key stream
                vals = (vals * ((12 // len(vals)) + 1))[:12] if vals else []
                ph = values_to_phrase(vals)
                if ph:
                    cands.add(ph)
        # 63 token values mod 2048 as a second ciphertext source
        tv = list(token_idx)
        vals = [(c - k) % 2048 for c, k in zip(tv, itertools.cycle(key))]
        for i in range(0, max(0, len(vals) - 11)):
            ph = values_to_phrase(vals[i:i + 12])
            if ph:
                cands.add(ph)
    # Quagmire: five family alphabets, keyword-derived 5-symbol key
    for kw in QUAGMIRE_KEYWORDS:
        k5 = [sum(ord(c) for c in kw) % 5] * 5
        key_stream = []
        for s in seq:
            key_stream.append((s + k5[len(key_stream) % 5]) % 5)
        for perm in itertools.permutations(range(5)):
            key = [perm[s] for s in key_stream]
            tv = list(token_idx)
            vals = [(c - k) % 2048 for c, k in zip(tv, itertools.cycle(key))]
            for i in range(0, max(0, len(vals) - 11)):
                ph = values_to_phrase(vals[i:i + 12])
                if ph:
                    cands.add(ph)
    return cands


# ---------------------------------------------------------------------------
# Candidate assembly
# ---------------------------------------------------------------------------


def build_candidates(log=print):
    stream = load_token_stream()
    token_words = [w for _tok, w, _fam in stream]
    token_fams = [fam for _tok, _w, fam in stream]
    token_idx = [r6.WIDX[w] % 2048 if w in r6.WIDX else 0 for w in token_words]
    non_bip39 = sum(1 for w in token_words if w not in r6.WIDX)
    if non_bip39:
        log(f"[B1] non-BIP39 decoded tokens (value 0 in mod-2048 source): {non_bip39}")
    fam_words = {f: [w for _t, w, fam in stream if fam == f] for f in FAMILIES}
    log(f"[B1] tokens={len(stream)} families=" +
        ", ".join(f"{f}={len(v)}" for f, v in fam_words.items()))

    phrases, seen = [], set()

    def add(p):
        if p and p not in seen:
            seen.add(p)
            phrases.append(p)

    for route_id, words in b1_routes(fam_words):
        for rid, seq in rule_word_windows(words):
            for i in range(len(seq) - 11):
                add(" ".join(seq[i:i + 12]))
        order = tuple(route_id.split("|")[0].split("/"))
        for rname, vals in rule_value_sequences(words, fam_words, order).items():
            ph = values_to_phrase(vals)
            if ph:
                add(ph)
    log(f"[B1] route/rule candidates: {len(phrases):,}")

    b2 = b2_candidates(fam_words, token_fams, token_idx)
    log(f"[B2] vigenere/quagmire candidates: {len(b2):,}")
    for p in b2:
        add(p)
    # A BIP39 mnemonic with a bad checksum has no entropy and cannot derive the
    # target, so only checksum-valid 12-word phrases are sweepable.
    valid, dropped = [], 0
    for p in phrases:
        words = p.split()
        if all(w in r6.WIDX for w in words):
            idxs = [r6.WIDX[w] for w in words]
            if r6.entropy_if_valid_12(idxs) is not None:
                valid.append(p)
                continue
        dropped += 1
    log(f"[B] checksum-valid 12-word candidates: {len(valid):,} "
        f"(dropped {dropped:,} non-BIP39/invalid-checksum)")
    return valid


def append_report(path, block):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "a") as fh:
        fh.write(block)


def selftest():
    """Prove the 42-mode worker and the candidate plumbing with a planted phrase."""
    import base58
    from mnemonic import Mnemonic

    words = Mnemonic("english").generate(128).split()
    phrase = " ".join(words)
    target = r6.derive_mode_pubkey_r6(phrase, "", "m/44'/501'/0'/0'")
    old_target = r6.TARGET_BYTES
    r6.TARGET_BYTES = base58.b58decode(target)
    try:
        found, checked, _ = r6._run_pooled_stream(
            r6._make_pool(4, "tier_b_pp", [""]),
            iter([phrase]),
            4,
            time.time() + 60,
            batch_size=8,
        )
        if found and found[0] == phrase:
            print(f"SELFTEST OK: found planted phrase via 39-mode worker ({found[1]})")
            return 0
        print(f"SELFTEST FAIL: found={found} checked={checked}")
        return 1
    finally:
        r6.TARGET_BYTES = old_target


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--max-seconds", type=float, default=900.0)
    ap.add_argument("--max-derivs", type=int, default=1_000_000)
    ap.add_argument("--tier1-candidates", type=int, default=50_000)
    ap.add_argument("--tier2-candidates", type=int, default=5_000)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--report", default=None)
    args = ap.parse_args()

    if args.selftest:
        sys.exit(selftest())

    os.makedirs(OUT_DIR, exist_ok=True)
    t_start = time.time()
    print(f"target={r6.TARGET}", flush=True)

    # ---- premise: manifest must be complete before any spend ----
    seen_prior, prior_b2, s0_added, dt_pre = r6.preload_prior_entropies()
    prior_base = len(seen_prior)
    cap_stats, cap_dt = r7p_capture(seen_prior)
    print(f"[preload] prior_base={prior_base:,} r6_capture raw={cap_stats['raw']:,} "
          f"valid={cap_stats['valid']:,} unique_total={len(seen_prior):,} "
          f"in {cap_dt:.1f}s", flush=True)
    if len(seen_prior) != 917_196:
        print(f"PREMISE GATE FAILED: manifest {len(seen_prior):,} != 917,196; "
              f"refusing to sweep", flush=True)
        sys.exit(2)

    phrases = build_candidates()
    if len(phrases) < 100:
        print(f"PREMISE GATE FAILED: only {len(phrases)} candidates", flush=True)
        sys.exit(2)

    tier1 = phrases[: args.tier1_candidates]
    tier2 = phrases[: args.tier2_candidates]
    planned = (len(tier1) * len(r6.TIER_A_MODES)
               + len(tier2) * len(r6.ALL_42_MODES))
    print(f"[budget] tier1={len(tier1):,} x {len(r6.TIER_A_MODES)} = "
          f"{len(tier1) * len(r6.TIER_A_MODES):,} | tier2={len(tier2):,} x "
          f"{len(r6.ALL_42_MODES)} = {len(tier2) * len(r6.ALL_42_MODES):,} | "
          f"total={planned:,} / cap {args.max_derivs:,}", flush=True)
    if planned > args.max_derivs:
        print("BUDGET GATE FAILED: planned total exceeds cap", flush=True)
        sys.exit(2)

    deadline = t_start + args.max_seconds
    t0 = time.time()
    t1_items = tier1
    found, checked1, _ = r6._run_pooled_stream(
        r6._make_pool(args.workers, "tier_b_pp", [""]),
        iter(t1_items),
        args.workers,
        deadline,
        batch_size=128,
    )
    t1 = time.time()
    t1_derivs = checked1 * len(r6.TIER_A_MODES)
    if found is not None:
        phrase, pp, mode = found
        ok = r6.derive_mode_pubkey_r6(phrase, pp, mode) == r6.TARGET
        print(f"*** TIER-1 HIT: phrase={phrase!r} mode={mode} confirmed={ok}", flush=True)
        if ok:
            with open(FOUND_FILE, "w") as fh:
                fh.write(f"phrase={phrase}\npassphrase={pp}\nmode={mode}\n"
                         f"target={r6.TARGET}\n")
        print(f"[R7-B tier1] candidates={checked1:,} derivations={t1_derivs:,} "
              f"seconds={t1 - t0:.1f} result={'MATCH' if ok else 'UNCONFIRMED'}")
        if args.report:
            append_report(args.report, (
                f"\n### R7-B (tier 1) — "
                f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t1))}\n\n"
                f"| candidates | derivations | seconds | result |\n|---:|---:|---:|---|\n"
                f"| {checked1:,} | {t1_derivs:,} | {t1 - t0:.1f} | "
                f"{'MATCH' if ok else 'UNCONFIRMED'} |\n"))
        sys.exit(4 if ok else 1)

    # Tier 2: 39 remaining modes on tuples + 3 primary on phrases
    t2_tuples = [(p, r6.phrase_to_entropy(p)) for p in tier2]
    t2_start = time.time()
    t2_deadline = min(deadline, time.time() + max(1.0, args.max_seconds - (t2_start - t_start)))
    found2, checked2a, _ = r6._run_pooled_stream(
        r6._make_pool(args.workers, "tier_b_rem39", []),
        iter(t2_tuples),
        args.workers,
        t2_deadline,
        batch_size=128,
    )
    checked2b = 0
    if found2 is None and time.time() < t2_deadline:
        found2, checked2b, _ = r6._run_pooled_stream(
            r6._make_pool(args.workers, "tier_b_pp", [""]),
            iter(tier2),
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
        ok = r6.derive_mode_pubkey_r6(phrase, pp, mode) == r6.TARGET
        print(f"*** TIER-2 HIT: phrase={phrase!r} mode={mode} confirmed={ok}", flush=True)
        if ok:
            with open(FOUND_FILE, "w") as fh:
                fh.write(f"phrase={phrase}\npassphrase={pp}\nmode={mode}\n"
                         f"target={r6.TARGET}\n")
        print(f"[R7-B tier2] candidates={checked2:,} derivations={t2_derivs:,} "
              f"seconds={t2_end - t2_start:.1f} result={'MATCH' if ok else 'UNCONFIRMED'}")
        if args.report:
            append_report(args.report, (
                f"\n### R7-B (tier 2) — "
                f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t2_end))}\n\n"
                f"| candidates | derivations | seconds | result |\n|---:|---:|---:|---|\n"
                f"| {checked2:,} | {t2_derivs:,} | {t2_end - t2_start:.1f} | "
                f"{'MATCH' if ok else 'UNCONFIRMED'} |\n"))
        sys.exit(4 if ok else 1)

    total = t1_derivs + t2_derivs
    print(f"[R7-B] NEGATIVE tier1={t1_derivs:,} tier2={t2_derivs:,} total={total:,} "
          f"seconds={t2_end - t_start:.1f} candidates_total={len(phrases):,}",
          flush=True)
    if args.report:
        append_report(args.report, (
            f"\n### R7-B — {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t2_end))}\n\n"
            f"candidates={len(phrases):,} (tier1 checked={checked1:,}, "
            f"tier2 checked={checked2:,})\n\n"
            f"| pass | derivations | seconds | result |\n|---|---:|---:|---|\n"
            f"| tier1 (3 primary paths) | {t1_derivs:,} | {t1 - t0:.1f} | no match |\n"
            f"| tier2 (42 modes, top {len(tier2):,}) | {t2_derivs:,} | "
            f"{t2_end - t2_start:.1f} | no match |\n"
            f"| total | {total:,} | {t2_end - t_start:.1f} | NEGATIVE |\n"
        ))
    sys.exit(0)


def r7p_capture(seen):
    """Capture-only R6-A..G entropies (0 PBKDF2/Ed25519), imported lazily."""
    import round7_permute_verify as r7p
    return r7p.capture_r6_entropies(seen)


if __name__ == "__main__":
    main()