# Round 17 schedule refresh — empty orders-next; #1/#5 gated; stale branches inventoried

**Status:** RECORD / IDLE. No order dispatched; `.noodle/orders-next.json` written as
`{"action_needed": [], "orders": []}`. 0 derivations, 0 sweeps, 0 media/ASR/OCR work,
and no cook commits. No new commits, learnings, or backlog changes since the R16 record.

**Why nothing was dispatchable (2027-01-01 JST, schedule session
`schedule-20270101-134449-fa50eb`):**

| Item | State | Why not dispatchable |
|---|---|---|
| #1 | open, stopped | Shortlist STOP rule: no card-anchored 12th word, no new evidence; bounded pinning sweep negative (`feea414`, 661 candidates / 1,983 Tier-A derivs / 0 matches). Never mark done. |
| #5 | GATED / NO-GO | Backlog text is conditional: run 12! on *exactly one pinned* 12-word set, never on an unpinned set. The set is unpinned (`shortlist.md` COMPLETE / NO PIN; `review.md` §9–§10 NO-GO; G1 fails), so the premise cannot be satisfied. Re-dispatching would be an unpinned 12!. |

**State check:** `git status` clean; HEAD `1320741` (round16 record, 22:41:55 +0900 /
13:41:55Z) — the only change since round16 is this record. `todos.md`
`#1`/`#5` `[ ]`, `#2`–`#4`/`#6`–`#10` `[x]`. Plan
`brain/plans/round8-disjoint-frontier` has P1–P4 done, P5 gated (no pin), P6 done —
no unchecked phase, so no plan-first order. Runtime: `active cooks=1 | orders=4 |
loop=running`; the only active cook is this scheduler, and no failed order was
listed in the session handoff, so no recovery action was needed.

**Stale worktree branches — inventoried, none mergeable as-is (R14 diagnosis carried forward):**

| Branch | Commit | Behind main | Assessment |
|---|---|---:|---|
| `round7-paradigm-shift-1-execute` | `ead898d` | 51 | Stale failed-order leftover; `analyze/round7_permute_verify.py` and `analyze/round7_path_lattice.py` blobs identical to `origin/main`, logs superseded by `62c5f2d`/`d6c6f1a`. Merging would bring stale deletions. Prune eligible. |
| `round8-disjoint-frontier-execution-1-execute` | `9bcafcd` | 35 | Completed-order leftover; OCR script blob identical to `03307db` (main); `review.md` on the branch is stale relative to later appends. Prune eligible. |
| `round8-pin-sweep-1-execute` | `feea414` | 11 | Only copy of `analyze/round8_pin_sweep.py` (692 lines). Results are fully recorded in `data/round7-paradigm-shift.md` §6.5 and the learning, and the sweep is complete and must never be re-run. Merging is **harmful**: the branch predates R9–R16, so a merge would delete those learnings and revert `review.md`/`todos.md`. Do not merge; a single-file cherry-pick of the script is a provenance nicety, not scheduled work (no runbook, no re-run path). |

The stale recovery queue itself is unchanged and still deliberately not re-dispatched:
`round7-stage1-sweep-recovery` (stage 1 stale `active`; D1/D2 merged at `02263f4`/`8cd6ad4`;
R7-E merged at `7a88ea9`, 516 insertions), `round7-stage1-sweep-recovery-repair`
(stage 1 `failed` with infra merge-check exit 128, not a finding that R7-E was unrun),
and `6` (stage 1 handoff already committed in `532694d`/`57c0210`). Their pending
stages are stale metadata; re-running would duplicate R7-E or repeat completed
handoffs. Per *after repeated failures of the same order, split or deschedule it
rather than retrying blindly*, the #9 duplicate-dispatch guard, and
*subtract-before-you-add*, no order was created.

**Re-dispatch triggers (all require a new artifact, not more compute):** a written
12-word pin record with the six required elements plus G2–G4 → re-evaluate G1–G4
(one set only, ≤7,200 s, ≤90,592,800 derivations, exact SLIP-0010 check); new media
yielding an independently evidenced 12th word; authenticated read-only X replies;
author confirmation. For #1 specifically, a card-anchored 12th word or new evidence —
never a wider `C(14,12)` product.

**Hard prohibitions observed:** no 11!/12!/C(14,12), no unpinned brute force, no
OCR/ASR re-run (OCR budget exhausted at the cap), no reply probe (no auth), no
`sweep.sh`, no fund transfers, no manifest edit, no secrets/phrases committed, no
re-run of the 88 logged-not-run drop-2 subsets or the three exhausted 11! sets
(24,804,042 derivations), and no merge of the three stale branches above.