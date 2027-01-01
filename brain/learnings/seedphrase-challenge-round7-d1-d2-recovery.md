# Round 7 D1/D2 recovery — pinning record, physical/graph sweep, and the D3 pin caveat

Session `round7-stage1-sweep-recovery-1-execute-20270101-092203-630015`,
worktree `.worktrees/round7-stage1-sweep-recovery-1-execute` @ c7fd655.
Scope: D2 record + D1 physical/graph orders; D3 orphan-aware skip; no media.

## Outcome

- D2 record was absent. `analyze/round7_d2_pinning.py` enumerates 91 drop-2
  subsets x synonym choices x duplicate-tag resolutions: 247 synonym-choice
  combinations, 268 duplicate-resolution variants, 716 variant records, 91
  unique 12-card sets, 4 canonical-order valid. Top 3 are the plan-pinned
  sets: `pineapple_fruit` (34.0), `sombrero_hat` (34.0), `shaker_mix` (33.0).
  0 PBKDF2/Ed25519 derivations.
- D1: 402 orders (5 physical 14-card sequences, 11 12-card Hamiltonian,
  364 11-card DFS, 22 short shortest paths), 66,224 raw / 64,908
  checksum-valid / 63,476 unique, 190,428 derivations, 73.5s, exhausted,
  14 D3-overlap skips, negative. `analyze/round7_d1_orders.py`.
- D3 skipped: `analyze/out/r7_permute.log` has all three sets + SUMMARY, so
  the order's skip rule applied. `analyze/out/r7/d_new.log` does not exist.

## Reusable lessons

1. **`--pin duck` in `round7_permute_verify.py` pins `base[0]`, not `duck`.**
   `SETS[name]` starts with `CORK_EXACT_11`, whose first word is `senior`, and
   `_perm_tuples` uses `head = base[0]`. The orphan log's `pin_duck=True` is
   therefore a senior-lead 11!, not a duck-lead 11!. The skip rule still
   applied (all three sets complete), but the duck-lead 11! is not covered by
   that log. Any future D3 run must explicitly rotate/assert `duck` at w1.
2. **BIP39 checksum is order-dependent.** A pinned word set can be invalid in
   the canonical board order while having millions of valid permutations.
   D2's `canonical_order_valid` is not a set-validity claim; the D3 11! is the
   set-validity evidence.
3. **2x7 grid geometry collapses pairs.** Column-major == interleaved and
   serpentine == spiral for two rows; 7 named physical entries yield 5 unique
   sequences. Record the coincidence rather than forcing six distinct orders.
4. **The red-string graph has diameter 4 and >2 odd nodes.** There are 0
   Eulerian trails and no distance-8 node; the 22 BFS shortest paths are
   lengths 2-4, so they are graph evidence, not 12-word orders. The 11
   Hamiltonian paths and 364 length-11 DFS orders are the usable full/partial
   graph orders.
5. **Candidate helpers must normalize strings vs word tuples.** A phrase string
   must be split before `WIDX` lookups; passing a word tuple through a
   string-oriented `add()` causes silent zero-candidate runs. Likewise, an
   11-card order must not be added as a 12-word mnemonic — complete the 12th
   slot instead.
6. **Multiprocessing workers must be module-level.** Local closures/initializers
   are not picklable under the `fork` pool; define `_w_batch`/`_w_init` at
   module scope.

## Not done, deliberately

D3 11! was not rerun (orphan complete per the order's skip rule); R7-C media/
ASR is owned by `round8-asr-audio`; R7-E was already negative in the prior
order. No exact match; `todos.md` #1 remains `[ ]`.