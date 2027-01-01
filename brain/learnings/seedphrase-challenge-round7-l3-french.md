# Round 7 L3 (French/non-English) — verifier and negative result

**Date:** 2027-01-01 · **Phase:** Round 7 Phase 3 (unclaimed L3) · **Target:**
`6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`

## What was built

`analyze/round7_french_verify.py` implements the Phase 3 contract:

- **A3a** — 14-card corkboard pool → `C(14,12) = 91` drop-2 subsets, each card mapped
  to a French BIP39 word **only if it exists in the French list**, top-3 sets ranked by
  evidence, then either 11! (≥11 pinned) or a bounded 2M-phrase completion on the top
  set (unknown slots last, 12th word from the BIP39 checksum so every phrase is valid).
- **A3b** — exact R6-B3 slice (20,542) plus the 20,000 phrases after it, × 24 new
  non-English passphrases + `humain` (on post-B3 only), × 3 primary Solana paths.
- Exit 0 negative / 2 premise failure / 4 match; per-slice `raw/valid/unique/derivs/
  seconds/result` logging; match written to gitignored `analyze/out/r7/found.txt`.

## Key finding: the A3a premise does not hold

Only **8 of the 14** cards have a French BIP39 word:
horn→trombone, duck→caneton, army→soldat, pineapple→fruit, alien→visage,
senior→seigneur, sombrero→festival, globe→globe. The other six (trophy, cactus,
menu, key, skate, shaker) have no French BIP39 equivalent.

The plan's example `duck → canard` is wrong: `canard` is **not** in the BIP39 French
wordlist (`caneton` is). With the plan's own "do not invent translations" rule, the
maximum pinned count over the 91 subsets is **8**, never 11, so the 11! branch and its
22.45M-derivation budget are unreachable. A3a Tier 2 was descheduled per the contract.

This is a premise failure of the *plan's construction*, not evidence that a French
mnemonic is impossible — it means the pool-translation construction cannot express
the candidate space.

## Run result (no match)

| Slice | Derivs | Seconds | Result |
|---|---:|---:|---|
| A3a bounded (460,224 phrases; 300 s sub-cap; 2.6e-8 of 2048^4) | 1,380,672 | 263.9 | partial, no match |
| A3b-A (20,542 × 24 new pps × 3 paths) | 1,479,024 | 629.8 | no match |
| A3b-B (20,000 × `humain` × 3 paths) | 60,000 | 23.9 | no match |
| **Total** | **2,919,696** | **1,027.2** | **NO MATCH** |

Exit 0. No exact pubkey match, no `found.txt`. Backlog item `#1` stays open.

## Disjointness notes

- A3b-A uses the R6-B3 slice with 24 passphrases new to R6's 19 and R7-A2's 30.
- A3b-B uses the 20k phrases after the B3 slice with `humain` (one of R6's 19), so
  no `(phrase, passphrase, path)` triple repeats.
- `use your humain brain` is owned by R7-A2 and was not repeated.
- The 458,784 R6 new entropies were preloaded, so the A3b pools add no prior repeats.

## Reproduce

```
python3 analyze/round7_french_verify.py --self-test
python3 analyze/round7_french_verify.py --max-seconds 2400 --workers 4 \
    --a3a-cap 2000000 --a3a-seconds 300
```

Run under heavy external load (69–105 on 10 CPUs from concurrent cooks) with
`--workers 4` per the order; A3a then hits its 300 s sub-cap and records partial
coverage rather than auto-expanding.