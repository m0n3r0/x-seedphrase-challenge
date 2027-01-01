# Round 19 schedule refresh — empty orders-next; #1/#5 gated; recovery queue still deliberately not re-dispatched

**Status:** RECORD / IDLE. No order dispatched; `.noodle/orders-next.json` written as
`{"action_needed": [], "orders": []}`. 0 derivations, 0 sweeps, 0 media/ASR/OCR work,
and no cook commits. This is the first schedule run after the R18 record itself
(`f9ad4af`), so there is no new commit, learning, or backlog change since R18.

**Why nothing was dispatchable (2027-01-01 JST, schedule session
`schedule-20270101-135652-e14369`, 13:56Z):**

| Item | State | Why not dispatchable |
|---|---|---|
| #1 | open, stopped | Shortlist STOP rule: no card-anchored 12th word, no new evidence; bounded pinning sweep negative (`feea414`, 661 candidates / 1,983 Tier-A derivs / 0 matches). Never mark done. Re-running the same sweep would duplicate a logged negative and violate subtract-before-you-add. |
| #5 | GATED / NO-GO | Backlog text is conditional: run 12! on *exactly one pinned* 12-word set, never on an unpinned set. The set is unpinned (`shortlist.md` COMPLETE / NO PIN; `review.md` §9–§10 NO-GO; G1 fails), so the premise cannot be satisfied. Re-dispatching would be an unpinned 12!. |

**State check:** `git status` clean; HEAD `f9ad4af` = `origin/main` (the R18 record,
22:55:49 +0900 / 13:55:49Z). `todos.md` `#1`/`#5` `[ ]`, `#2`–`#4`/`#6`–`#10` `[x]`.
Plan `brain/plans/round8-disjoint-frontier` has P1–P4 done, P5 gated (no pin), P6 done —
no unchecked phase, so no plan-first order. Round 7 plan has no actionable phases
(L3 closed, L4 descheduled, Phase 5 gated, Phase 6 done). `noodle status`: loop running,
the only active cook is this scheduler; 1 of 4 slots free but the free slot is not spendable
(nothing unclaimed). Runtime: `active cooks=1 | orders=4 | loop=running`.

**Ledger mechanics (observed):** `orders.json` retains archived/failed orders (the four
archived failures plus the superseded recovery order) even after an empty schedule is
promoted; `status.json` is authoritative for live cooks (`active: ["schedule"]`,
loop running, 1/4 slots free). The loop consumes and deletes `orders-next.json` on
promotion. A scheduler should not re-create a stale recovery order to "clean up" the
ledger; idle instead.

**Stale recovery queue — still not re-dispatched (R14–R18 diagnosis stands):**
`orders.json` still lists `round7-stage1-sweep-recovery` (stage 1 `completed`; stages 2–3
`pending` metadata) and `6` (stage 1 `completed`; stage 2 `failed` with infra merge-check
exit 128). Their work is in `main`: R7-D1/D2 at `02263f4`/`8cd6ad4`, R7-E at `7a88ea9`
(29,080,038 derivs; no re-run), #6 shortlist + handoff at `532694d`/`57c0210`/`d2998c5`,
#9/#10 closed, recovery closeout at `399009d`. Re-running would duplicate R7-E or repeat
completed handoffs. Per *after repeated failures of the same order, split or deschedule it
rather than retrying blindly*, the #9 duplicate-dispatch guard (R7-E claimed only by the
superseded stage; no other order dispatches it), and *subtract-before-you-add*, no order
was created. If a future scheduler sees these pending stages, treat them as stale metadata,
not live work.

**Re-dispatch triggers (all require a new artifact, not more compute):** a written 12-word
pin record with the six required elements plus G2–G4 → re-evaluate G1–G4 (one set only,
≤7,200 s, ≤90,592,800 derivations, exact SLIP-0010 `m/44'/501'/0'/0'` check); new media
yielding an independently evidenced 12th word; authenticated read-only X replies; author
confirmation. For #1 specifically, a card-anchored 12th word or new evidence — never a
wider `C(14,12)` product.

**Hard prohibitions observed:** no 11!/12!/C(14,12), no unpinned brute force, no
OCR/ASR re-run (OCR budget exhausted at the cap), no reply probe (no auth), no `sweep.sh`,
no fund transfers, no manifest edit, no secrets/phrases committed, no re-run of the 88
logged-not-run drop-2 subsets or the three exhausted 11! sets (24,804,042 derivations),
and no merge of the three stale branches (`ead898d`, `9bcafcd`, `feea414`).