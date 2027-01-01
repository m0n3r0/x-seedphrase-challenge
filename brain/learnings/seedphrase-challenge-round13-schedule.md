# Round 13 schedule refresh — empty orders-next; #1/#5 gated; state unchanged since round 12

**Status:** RECORD / IDLE. No order dispatched; `.noodle/orders-next.json` written as
`{"action_needed": [], "orders": []}`. 0 derivations, 0 sweeps, 0 media/ASR/OCR work,
and no work commits by a cook.

**Why nothing was dispatchable (2027-01-01 JST, schedule session
`schedule-20270101-131633-7061f9`):**

| Item | State | Why not dispatchable |
|---|---:|---|
| #1 | open, stopped | Shortlist STOP rule: no card-anchored 12th word, no new evidence; bounded pinning sweep negative (`feea414`, 661 candidates / 1,983 Tier-A derivs / 0 matches). Never mark done. |
| #5 | GATED / NO-GO | No written 12-word pin record (six required elements per `review.md` §12). Re-dispatch only when such a record exists; otherwise idle and spend nothing. |

**State check:** `git status` clean; HEAD still `a98c4b8` (round12, 22:06 JST) — no new
commits, artifacts, backlog changes, or tickets since round12. `todos.md` unchanged
(`#1`/`#5` `[ ]`, `#2`–`#4`/`#6`–`#10` `[x]`).

**Plan state — `brain/plans/round8-disjoint-frontier`:** P1/P2/P3/P6 done, P4 parked
(ASR union = 9 hallucinated tokens, 0 usable words), P5 not scheduled (no pin; never
on an unpinned set). No unchecked phase, so no plan-first order is warranted.

**Not re-dispatched — stale recovery ledger:** `round7-stage1-sweep-recovery` still shows
stage 1 `active` with no cook holding it (`noodle status`: active cooks=1, orders=4). Its
stage 2 (R7-E) and stage 3 (handoff/record) are superseded by recorded work — todo #7
already records the E1 link, E2 at 29,080,038 derivs / 0 hits, and E3 not run (R1 seed
not recoverable, link unfunded) — and the failed repair order has nothing actionable
left. Per *after repeated failures of the same order, split or deschedule it rather than
retrying blindly* and the #9 duplicate-dispatch guard, no order was created to re-run
it; the stale flag is not clearable with the available CLI
(`status`/`start`/`worktree`/`event`/`schema`/`skills`/`reset` — no
`advance`/`add-stage`/`park`), so the loop or an operator should clear it, not a
duplicate execute order.

**Re-dispatch triggers (all require a new artifact, not more compute):** a written
12-word pin record → re-evaluate G1–G4 (with explicit acceptance of the 1/12
re-derivation only for an exhausted set); new media yielding an independently evidenced
12th word; authenticated read-only X replies; author confirmation.

**Hard prohibitions observed:** no 11!/12!/C(14,12), no unpinned brute force, no
OCR/ASR re-run (OCR budget exhausted at the cap), no reply probe (no auth), no
`sweep.sh`, no fund transfers, no manifest edit, no secrets/phrases committed. Do not
re-run the 88 logged-not-run drop-2 subsets or the three exhausted 11! sets
(24,804,042 derivations).