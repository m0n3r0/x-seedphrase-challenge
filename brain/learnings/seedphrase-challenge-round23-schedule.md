# Round 23 schedule refresh — empty orders-next; #1/#5 gated; R22 record is HEAD, no new work

**Status:** RECORD / IDLE. No order dispatched; `.noodle/orders-next.json` was written as
`{"action_needed": [], "orders": []}` and is ready for the loop to promote. 0 derivations,
0 sweeps, 0 media/ASR/OCR work, and no cook commits from this session. This is the first
schedule run after the R22 record (`6746371`, `docs(round22)`, 14:15:58Z), so there is
no new commit, learning, backlog change, or artifact since R22.

**Why nothing was dispatchable (2027-01-01 JST, schedule session
`schedule-20270101-141621-8113ba`, 14:16Z):**

| Item | State | Why not dispatchable |
|---|---|---|
| #1 | open, stopped | Shortlist STOP rule: no card-anchored 12th word, no new evidence; bounded pinning sweep negative (`feea414`, 661 candidates / 1,983 Tier-A derivs / 0 matches). Never mark done. Re-running the same sweep would duplicate a logged negative and violate subtract-before-you-add. |
| #5 | GATED / NO-GO | Backlog text is conditional: run 12! on *exactly one pinned* 12-word set, never on an unpinned set. The set is unpinned (`shortlist.md` COMPLETE / NO PIN; `review.md` §9–§11 and §11.8 NO-GO; G1 fails), so the premise cannot be satisfied. Re-dispatching would be an unpinned 12!. `review.md` §11.8 re-asserts: re-dispatch only on a written pin record with the six required elements plus G2–G4; none exists. |

**Failed-order disposition (details carried into this round): do not re-queue any.**
- Order `6` (backlog #6 fold): stage 0 completed (shortlist) and stage 1 failed (handoff/postmortem), but both outputs are in `main` — shortlist/handoff at `532694d`, follow-up at `57c0210`, postmortem `brain/learnings/noodle-recovery-postmortem.md`. The failed stage is stale metadata; re-running would repeat a completed handoff.
- Order `round7-stage1-sweep-recovery-repair`: stage 0 `completed`, stage 1 `failed` (merge check), and stage 2 `pending` (R7-E), but R7-E is in `main` at `d6c6f1a` (29,080,038 derivs, 0 hits) and todo #7 records it complete (`7a88ea9`). The failed/pending stages are stale; re-running would duplicate R7-E.
- Order `round7-stage1-sweep-recovery` still shows stage 0 `completed`, stage 1 `active` (R7-D1/D2), and stages 2–3 `pending` metadata in `orders.json`, but its outputs are merged (`8cd6ad4`/`02263f4`, `d6c6f1a`, `57c0210`, closeout `399009d`). Those active/pending entries are stale, not live work.

**State check:** `git status` clean; HEAD `6746371` = `origin/main` (the R22 record,
14:15:58Z). `todos.md` `#1`/`#5` `[ ]`, `#2`–`#4`/`#6`–`#10` `[x]`.
`tickets.json` and `pending-review.json` are empty.
`brain/plans/round8-disjoint-frontier` has P1–P4 done, P5 gated (no pin), P6 done —
no unchecked phase, so no plan-first order. Round 7 plan has no actionable phases
(L3 closed, L4 descheduled, Phase 5 gated, Phase 6 done).
`noodle status`: loop running, active cooks=1, orders=4; `status.json` is authoritative
(`active: ["schedule"]`). `mise.json`'s `active_summary` (3 active, 2 execute + 1
schedule) is stale ledger metadata from before the failed orders were archived; the live
loop has only the scheduler cook. 1 of 4 slots is free but not spendable (nothing
unclaimed).

**Ledger mechanics (observed, unchanged from R19–R22):** `orders.json` still lists the recovery order (stage 1 `active`, stages 2–3 `pending`) and `6`/`repair` (`failed`) even after an empty schedule is promoted. The loop consumes and deletes `orders-next.json` on promotion; a scheduler
should not re-create a stale recovery order to "clean up" the ledger; idle instead.

**Stale recovery queue — still not re-dispatched (R14–R23 diagnosis stands):**
Re-running would duplicate R7-E (`d6c6f1a`, 29,080,038 derivs) or repeat completed
handoffs (`57c0210`, `399009d`). Per *after repeated failures of the same order, split
or deschedule it rather than retrying blindly*, the #9 duplicate-dispatch guard (R7-E
claimed only by the superseded stage; no other order dispatches it), and
*subtract-before-you-add*, no order was created.

**Re-dispatch triggers (all require a new artifact, not more compute):** a written
12-word pin record with the six required elements plus G2–G4 → re-evaluate G1–G4
(one set only, ≤7,200 s, ≤90,592,800 derivations, exact SLIP-0010
`m/44'/501'/0'/0'` check); new media yielding an independently evidenced 12th word;
authenticated read-only X replies; author confirmation. For #1 specifically, a
card-anchored 12th word or new evidence — never a wider `C(14,12)` product.

**Hard prohibitions observed:** no 11!/12!/C(14,12), no unpinned brute force, no
OCR/ASR re-run (OCR budget exhausted at the cap), no reply probe (no auth), no
`sweep.sh`, no fund transfers, no manifest edit, no secrets/phrases committed, no
re-run of the 88 logged-not-run drop-2 subsets or the three exhausted 11! sets
(24,804,042 derivations), and no merge of the three stale branches
(`ead898d`, `9bcafcd`, `feea414`).