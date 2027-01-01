# Round 24 schedule refresh — empty orders-next; #1/#5 gated; R23 record is HEAD, no new work

**Status:** RECORD / IDLE. No order dispatched; `.noodle/orders-next.json` was written as
`{"action_needed": [], "orders": []}` and is ready for the loop to promote. 0 derivations,
0 sweeps, 0 media/ASR/OCR work, and no execute/cook commits from this session. This is the
first schedule run after the R23 record correction (`a5c97b7`, `docs(round23)`, 14:20:43Z),
so there is no new commit, learning, backlog change, or artifact since R23.

**Why nothing was dispatchable (2027-01-01 JST, schedule session
`schedule-20270101-142122-b460f5`, 14:21Z):**

| Item | State | Why not dispatchable |
|---|---|---|
| #1 | open, stopped | Shortlist STOP rule: no card-anchored 12th word, no new evidence; bounded pinning sweep negative (`feea414`, 661 candidates / 1,983 Tier-A derivs / 0 matches). Never mark done. Re-running the same sweep would duplicate a logged negative and violate subtract-before-you-add. |
| #5 | GATED / NO-GO | Backlog text is conditional: run 12! on *exactly one pinned* 12-word set, never on an unpinned set. The set is unpinned (`shortlist.md` COMPLETE / NO PIN; `review.md` §9–§11 NO-GO; G1 fails), so the premise cannot be satisfied. Re-dispatching would be an unpinned 12!. |

**State check:** `git status` clean; HEAD `a5c97b7` = `origin/main` (the R23 correction,
14:20:43Z), only 39 s before this session's `mise.json` (14:21:23Z). `todos.md` `#1`/`#5`
`[ ]`, `#2`–`#4`/`#6`–`#10` `[x]`. `tickets.json` and `pending-review.json` are empty.
`brain/plans/round8-disjoint-frontier` has P1–P4 done, P5 gated (no pin), P6 done —
no unchecked phase, so no plan-first order. Round 7 plan has no actionable phases
(L3 closed, L4 descheduled, Phase 5 gated, Phase 6 done).
`noodle status`: loop running, the only active cook is this scheduler (`status.json`:
`active: ["schedule"]`); 1 of 4 slots free but the free slot is not spendable
(nothing unclaimed). `mise.json`'s `active_summary` (3 active, 2 execute + 1 schedule) is
stale ledger metadata from before the failed orders were archived.

**Failed-order disposition (details carried into this round): do not re-queue any.**
Order `6` stage 0 completed (shortlist) and stage 1 failed (handoff/postmortem), but both
outputs are in `main` (`532694d`, `57c0210`, `399009d`); the failed stage is stale metadata.
Order `round7-stage1-sweep-recovery-repair` stage 0 `completed`, stage 1 `failed` (merge
check), stage 2 `pending` (R7-E), but R7-E is in `main` at `d6c6f1a` (29,080,038 derivs,
0 hits) and todo #7 records it complete (`7a88ea9`); the failed/pending stages are stale.
Order `round7-stage1-sweep-recovery` still shows stage 1 `active` and stages 2–3 `pending`
metadata, but its outputs are merged (`8cd6ad4`/`02263f4`, `d6c6f1a`, `57c0210`,
`399009d`); those entries are stale, not live work.

**Ledger mechanics (observed, unchanged from R22–R23):** `orders.json` still lists the
recovery order (stage 1 `active`, stages 2–3 `pending`) and `6`/`repair` (`failed`) even
after an empty schedule is promoted. The loop consumes and deletes `orders-next.json` on
promotion; a scheduler should not re-create a stale recovery order to "clean up" the
ledger; idle instead.

**Stale recovery queue — still not re-dispatched (R14–R24 diagnosis stands):** re-running
would duplicate R7-E (`d6c6f1a`, 29,080,038 derivs) or repeat completed handoffs
(`57c0210`, `399009d`). Per *after repeated failures of the same order, split or
deschedule it rather than retrying blindly*, the #9 duplicate-dispatch guard (R7-E claimed
only by the superseded stage; no other order dispatches it), and
*subtract-before-you-add*, no order was created.

**Re-dispatch triggers (all require a new artifact, not more compute):** a written 12-word
pin record with the six required elements plus G2–G4 → re-evaluate G1–G4 (one set only,
≤7,200 s, ≤90,592,800 derivations, exact SLIP-0010 `m/44'/501'/0'/0'` check); new media
yielding an independently evidenced 12th word; authenticated read-only X replies; author
confirmation. For #1 specifically, a card-anchored 12th word or new evidence — never a
wider `C(14,12)` product.

**Hard prohibitions observed:** no 11!/12!/C(14,12), no unpinned brute force, no
OCR/ASR re-run (OCR budget exhausted at the cap), no reply probe (no auth), no
`sweep.sh`, no fund transfers, no manifest edit, no secrets/phrases committed, no
re-run of the 88 logged-not-run drop-2 subsets or the three exhausted 11! sets
(24,804,042 derivations), and no merge of the three stale branches
(`ead898d`, `9bcafcd`, `feea414`).