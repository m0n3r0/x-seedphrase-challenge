# Round 16 schedule refresh — empty orders-next; #1/#5 gated; no new work since R15

**Status:** RECORD / IDLE. No order dispatched; `.noodle/orders-next.json` written as
`{"action_needed": [], "orders": []}`. 0 derivations, 0 sweeps, 0 media/ASR/OCR work,
and no cook commits. No new commits, learnings, or backlog changes since the R15 record.

**Why nothing was dispatchable (2027-01-01 JST, schedule session
`schedule-20270101-133955-a261d2`):**

| Item | State | Why not dispatchable |
|---|---|---|
| #1 | open, stopped | Shortlist STOP rule: no card-anchored 12th word, no new evidence; bounded pinning sweep negative (`feea414`, 661 candidates / 1,983 Tier-A derivs / 0 matches). Never mark done. |
| #5 | GATED / NO-GO | Backlog text is conditional: run 12! on *exactly one pinned* 12-word set, never on an unpinned set. The set is unpinned (`shortlist.md` COMPLETE / NO PIN; `review.md` §9–10 NO-GO; G1 fails), so the premise cannot be satisfied. Re-dispatching would be an unpinned 12!. |

**State check:** `git status` clean; HEAD `ce63571` (round15, 22:36:44 +0900 /
13:36:44Z) — the only change since round15 is this record. `todos.md`
`#1`/`#5` `[ ]`, `#2`–`#4`/`#6`–`#10` `[x]`. Plan
`brain/plans/round8-disjoint-frontier` has P1–P4 done, P5 gated (no pin), P6 done —
no unchecked phase, so no plan-first order.

**Stale recovery queue — still not re-dispatched (R14/R15 diagnosis stands):**
`orders.json` still lists `round7-stage1-sweep-recovery` (stage 1 stale `active`;
D1/D2 merged at `02263f4`/`8cd6ad4`; R7-E at `7a88ea9`), `round7-stage1-sweep-recovery-repair`
(stage 1 `failed` with infra merge-check exit 128, not a finding that R7-E was unrun),
and `6` (stage 1 handoff already committed in `532694d`/`57c0210`). Their pending
stages are stale metadata; re-running would duplicate R7-E (29,080,038 derivs) or
repeat completed handoffs. Per *after repeated failures of the same order, split or
deschedule it rather than retrying blindly*, the #9 duplicate-dispatch guard, and
*subtract-before-you-add*, no order was created. Loop reports `active cooks=1 |
orders=4 | loop=running` — the only active cook is this scheduler.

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
(24,804,042 derivations).