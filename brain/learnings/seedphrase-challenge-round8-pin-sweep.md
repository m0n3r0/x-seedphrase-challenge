# Round 8 bounded pinning sweep — backlog #1 (negative)

**Status:** COMPLETED / NEGATIVE — 661 unique candidates / 1,983 Tier-A derivations / 0 exact
matches / 22.03 s / coverage 1.0000 / `completed_negative` (exit 0). No 11!, no 12!, no
C(14,12) Cartesian expansion, no 42-mode, no passphrase expansion. `todos.md` #1 remains
`[ ]` (no exact pubkey match); #5 remains GATED/blocked.

**Refs:** order `round8-pin-sweep-1-execute` (session `1-0-execute-20270101-114630-ec38d4`);
stage commit `feea414` (created this file and `analyze/round8_pin_sweep.py`, recorded
`data/round7-paradigm-shift.md` §6.5); handoff commit `afd1ead`
(`docs(round8): record bounded pinning sweep negative and handoff gated #5`);
`brain/plans/round8-disjoint-frontier/review.md` §11.5; `data/round7-paradigm-shift.md` §6.5.
Target: `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`.

**Provenance / recreation:** `feea414` created this learning on branch
`round8-pin-sweep-1-execute`, but that commit is not on `origin/main`; `afd1ead` consolidated
the sweep record into `data/round7-paradigm-shift.md` §6.5 and did not carry the learning
forward. This closeout recreates the file on `origin/main` from the stage-0 record and the
§11.5/§6.5 tables. The two tables agree on every number; no disagreement required a stop.

**Worktree / basis:** `.worktrees/round8-pin-sweep-1-execute`, branch
`round8-pin-sweep-1-execute`, base `f661139` (origin/main at completion; descends from
`b0cd3bd`, which carried `analyze/manifest_guard.py`; the branch was rebased onto `f661139`
before commit). The branch was not merged at stage time; the loop merges.

## Result

| Metric | Value |
|---|---:|
| Drop-2 subsets enumerated / retained / logged-not-run | 91 / 3 / 88 |
| Synonym tuples / raw 2048-completion slots | 5 / 10,240 |
| Unique checksum-valid candidates | 661 |
| Manifest duplicates / local duplicates / exhausted slices / invalid | 0 / 0 / 0 / 0 |
| Checked candidates / Tier-A derivations (×3 paths) | 661 / 1,983 |
| Wall seconds (preload 9.01 + capture 12.21 + verify ~0.8) | 22.03 |
| Budget (≤2M phrases / ≤300 s) used / cap hit | 661 / 22.03 s / no |
| Space / new coverage | 1.0000 / 1.0000 |
| Per set (`pineapple_fruit` / `sombrero_hat` / `shaker_mix`) | 151 / 390 / 120 |
| Exact matches | 0 |
| Result / exit | `completed_negative` / 0 |

The three retained subsets are the D2 top-3 / 11!-exhausted word sets, but every candidate is
non-duck/senior-first and the explicit filter logged 0 exhausted-slice skips; the sweep did not
re-derive their 11! slices. The other 88 subsets drop two of the three non-BIP39 cards and do
not retain the 11-word core; they were logged, not run. This is not a `C(14,12)` Cartesian
product and was not widened. No 11!, no 12!, no 42-mode, no passphrase expansion, no
media/ASR/OCR, no manifest edit, no `sweep.sh`, no fund transfers. No 12-word pin was
established: a 2048 completion is not a pin, and no candidate matched. `todos.md` #1 remains
`[ ]`; #5 remains GATED/blocked.

## Do-not-repeat bounds

- No 11! or 12! on an unpinned set; no 42-mode or passphrase expansion.
- No `C(14,12)` Cartesian expansion and no widening of the 91-subset space.
- No media/OCR/ASR re-run (the sweep used no media and no ASR/OCR).
- No manifest edit (the 917,196-entropy manifest was only read/loaded fail-closed).
- No `sweep.sh`; no fund transfers; no credential purchase.
- Never commit seeds, phrases, private keys, keypairs, `.env`, `analyze/out/`, or generated outputs.

## Next action

The stage-0 sweep is complete and negative. Continued pinning only with a new evidence source
or a written pin record; otherwise idle and spend nothing. The remaining path is continued
OCR/reply/author pinning (a new pin record with ≥12 independently evidenced words, the 12th by
evidence rather than a completion/synonym/duplicate guess) or a new evidence source. If a pin
record later appears, re-evaluate G1–G4; on one of the three exhausted sets
(`pineapple_fruit`, `shaker_mix`, `sombrero_hat`) require explicit acceptance of the disclosed
1/12 re-derivation (7,484,400 Tier-A + up to 780,000 Tier-B) before running `12! --pin none`;
one set only, ≤7,200 s, ≤90,592,800 derivations. If the duck pin is solid and the set is not
exhausted, the correct search is 11! with `w1=duck` on a non-exhausted pinned set, not 12!.

## Learnings

1. **The hard "contain all 11 exact core words" rule collapses C(14,12) to 3 subsets.**
   Enumerating all 91 drop-2 subsets is the space definition; only the 3 that drop two of the
   three non-BIP39 cards keep the 11-word core. The other 88 are logged, not swept — this is
   how the order's 91-subset space and its no-Cartesian-product rule coexist without widening.
2. **D2 canonical board orders are checksum-invalid for all five synonyms.** The resolved
   synonym is not testable in the D2 order, so one deterministic checksum-valid, non-exhausted
   order per synonym is required (identity / pair swaps / reversal / rotations + a seeded
   deterministic tail, cap 256; 0 derivations, candidate construction only — not a permutation
   run). `sun` needed 128 tries; all five resolved valid orders (`fruit` 2, `hat` 4, `sun` 128,
   `festival` 2, `mix` 7). Recording the chosen orders is useful audit, but they are candidate
   phrases, so they stay in the gitignored JSON, not the commit.
3. **Duplicate-tag variants are audit-only.** Tag 7 (`C07`/`C08`) and tag 12 (`C13`/`C14`)
   resolution variants do not change the word tuple; 8 such records across the retained sets
   must not multiply candidates. Keep them as metadata.
4. **The zero-repeat manifest found 0 duplicates and 0 exhausted-slice skips.** None of the 661
   candidates was in the 917,196 R1–R6 entropy set, and none was an exhausted 11! slice. The
   sweep is genuinely new coverage (non-exhausted orderings + 12th-slot completions), not a
   re-run. A 2048 completion is still not a pin; no candidate matched, so no 12-word pin and
   no gated #5 dispatch.
5. **`verify.py` trap:** its output contains both `derived:`, `target :`, and a final
   `MATCH`/`MISMATCH` line; `'MATCH' in stdout` is also true for `MISMATCH`. Check the last
   line exactly (`== "MATCH"`), as an independent spot-check initially got wrong.

## Handoff / files

Gated #5 remains NO-GO/blocked: no exact 12-word pin, and no 11!/12! was launched. A future pin
record (≥12 independently evidenced words, the 12th by evidence rather than a
completion/synonym/duplicate guess) plus G1–G4 is required before any 11!/12!; one set only,
≤7,200 s / ≤90,592,800 derivations, exact default-path equality, `verify.py` re-verification,
and explicit acceptance of the 1/12 overlap only for an exhausted set. Next owner: gated #5 / a
new pinning-evidence order, not a re-run of this sweep.

Original commit `feea414` changed `analyze/round8_pin_sweep.py` (new),
`data/round7-paradigm-shift.md` §6.5 (appended), and this learning; no `analyze/out/`,
secrets, `todos.md`, or `brain/index.md`. This recreation adds the `brain/index.md` entry per
the R8 closeout.