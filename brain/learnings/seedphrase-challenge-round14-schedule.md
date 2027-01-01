# Round 14 schedule refresh — empty orders-next; #1/#5 gated; stale recovery queue diagnosed

**Status:** RECORD / IDLE. No order dispatched; `.noodle/orders-next.json` written as
`{"action_needed": [], "orders": []}`. 0 derivations, 0 sweeps, 0 media/ASR/OCR work,
and no work commits by a cook.

**Why nothing was dispatchable (2027-01-01 JST, schedule session
`schedule-20270101-132916-54d144`):**

| Item | State | Why not dispatchable |
|---|---|---|
| #1 | open, stopped | Shortlist STOP rule: no card-anchored 12th word, no new evidence; bounded pinning sweep negative (`feea414`, 661 candidates / 1,983 Tier-A derivs / 0 matches). Never mark done. |
| #5 | GATED / NO-GO | No written 12-word pin record with the six required elements (`review.md` §12 / the single GO condition). Re-dispatch only when such a record exists; otherwise idle and spend nothing. |

**State check:** `git status` clean; HEAD `a5b2abe` (round13, 22:27:36 +0900) — only
`brain/index.md` and the round13 learning added since round12. `todos.md` unchanged
(`#1`/`#5` `[ ]`, `#2`–`#4`/`#6`–`#10` `[x]`). `data/plans/.../shortlist.md` is
`COMPLETE / NO PIN`; `review.md` §12 still records that no pin record exists.

**Plan state — `brain/plans/round8-disjoint-frontier`:** P1–P4 done, P5 gated (no pin),
P6 done. No unchecked phase, so no plan-first order is warranted.

**New this round — stale recovery queue, and why it is NOT re-dispatched:**

`.noodle/orders.json` still lists three superseded orders. Their pending stages are stale
metadata, not missing work:

1. `round7-stage1-sweep-recovery` — stage 0 `completed` (R7-A2/B); stage 1 `active`
   (D1/D2) although that work was merged separately at `02263f4`; stages 2–3 pending but
   R7-E is recorded at `7a88ea9`. Re-dispatching would repeat R7-E.
2. `round7-stage1-sweep-recovery-repair` — stage 0 `completed` (merge of `8cd6ad4`); stage 1
   `failed` with reason `merge check: exit status 128` (loop-events seq 250, 10:56:29Z). That
   failure is an **infrastructure merge-check error, not a finding that R7-E was unrun**.
   R7-E is already on `main`: E1 negative/unfunded (target is not the sweep destination
   `FUHR6Guebv4ErmErPRBENpWSgLuVj1XBCswZBy28CyRs`, not a child/change of the Round-1 wallet),
   E2 new slices **29,080,038 derivations / 0 hits / 248.3 s**, E3 not run (R1 seed not
   recoverable). Re-running E2 would duplicate 29M derivations; the repair order's stage 2
   (handoff/record) would duplicate the record already at `7a88ea9`.
3. `6` — backlog #6, checked `[x]`; stage 0 `completed`, stage 1 `failed` (handoff). The
   handoff content (shortlist written, NO-GO re-asserted, recovery postmortem) is already
   committed in `532694d`/`57c0210`.

Per *after repeated failures of the same order, split or deschedule it rather than retrying
blindly*, the #9 duplicate-dispatch guard, and *subtract-before-you-add*, no order was
created to re-run, re-merge, or re-record any of the three. The stale `active`/`failed`
flags are runtime bookkeeping the loop (or an operator) must clear; no CLI exposes that
transition from the schedule stage, and faking progress by re-running a completed stage would
be the exact duplicate the guard exists to prevent.

**Re-dispatch triggers (all require a new artifact, not more compute):** a written 12-word pin
record with the six required elements plus G2–G4 → re-evaluate G1–G4 (one set only,
≤7,200 s, ≤90,592,800 derivations, exact SLIP-0010 check); new media yielding an independently
evidenced 12th word; authenticated read-only X replies; author confirmation. For #1 specifically,
a card-anchored 12th word or new evidence — never a wider `C(14,12)` product.

**Hard prohibitions observed:** no 11!/12!/C(14,12), no unpinned brute force, no OCR/ASR re-run
(OCR budget exhausted at the cap), no reply probe (no auth), no `sweep.sh`, no fund transfers,
no manifest edit, no secrets/phrases committed, no re-run of the 88 logged-not-run drop-2
subsets or the three exhausted 11! sets (24,804,042 derivations).