---
title: "Round 7 Stage 1 — D 11! and E path lattice"
repo: x-seedphrase-challenge
tags: [round7, seedphrase, verification, r7-d, r7-e]
---

# Round 7 Stage 1 — D 11! and E path lattice

## Result

No exact match. R7-D swept three pinned 12-word sets (duck at w1) through all 11!
permutations with Tier A (3 primary Solana paths) plus Tier B (39 remaining modes on
the top 20k per set). R7-E is the account/change/address index lattice over a
stratified 48k R6 phrase pool, Tier 1 (767 paths) plus Tier 2 (5k x 5 passphrases).

## R7-D numbers

| Set | Raw | Valid | Unique | Tier B | Seconds | Result |
|---|---|---|---|---|---|---|
| pineapple_fruit | 39,916,800 | 2,494,861 | 2,494,539 | 780,000 | 424.4 | no match |
| shaker_mix | 39,916,800 | 2,496,127 | 2,495,802 | 780,000 | 423.5 | no match |
| sombrero_hat | 39,916,800 | 2,497,026 | 2,496,659 | 780,000 | 489.2 | no match |
| Total | 119,750,400 | 7,488,014 | 7,487,000 | 2,340,000 | 1358.7 | no match |

Derivations: ~2.495M valid x 3 primary paths + 780k Tier B per set (~8.26M/set),
~24.8M total.

## R7-E numbers

- Tiny smoke: 200 phrases x 767 paths = 153,400 derivations, 11.0s, no match.
- Full (completed 18:14Z): 48,128 phrases x 767 paths = 36,914,176 derivations, 0 hits,
  732.0s; Tier 2 budget-stopped after 4,864 phrases x 5 passphrases x 767 =
  18,653,440 derivations, 0 hits, 471.4s. Total 55,567,616 derivations / 1231.0s,
  E NEGATIVE, no found.txt. Pool = 8k per R6-A/E/B/C/D/G; 767 unique paths.

## Implementation notes

- `analyze/round7_permute_verify.py` (vendored from the main checkout) implements the
  R7-D 11! engine: capture-only R6 manifest (917,196), duck-pinned 11! per set,
  Tier A 3 paths, Tier B 39 modes on the top 20k. `--selftest` passes.
- `analyze/round7_path_lattice.py` implements R7-E: 767 unique paths (128 3-level
  account' + 128 5-level account'/0'/0' + 511 account-0 0'/change/address, skipping
  the 0/0 duplicate), BIP32 via `r6._bip32_child`, 48k stratified pool, 5 passphrases.
  `--selftest` plants a phrase at `m/44'/501'/0'/0'/0'` and finds it.

## Lessons / failures

- The worktree was reset to HEAD 507cad1, deleting the untracked `round7_verify.py`
  and `round7_media.py` (R7 driver/media). `git fsck` found no commit containing them;
  the D engine was recovered from the main checkout's untracked
  `analyze/round7_permute_verify.py`. E was rewritten.
- Background jobs must use the absolute Python
  `/Library/Developer/CommandLineTools/usr/bin/python3`; the bare `python3` in a
  background context lacked `base58`/`numpy`.
- The combined manifest must be rebuilt per process (917,196); it is not persisted.
- Media artifacts in `analyze/out/` can disappear between runs; append results to the
  design doc, not only scratch logs.