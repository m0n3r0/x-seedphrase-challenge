# Round 37 schedule refresh — empty orders-next; #11 Phase 2 recorded, order failed at merge check; #1/#5 gated

**Status:** RECORD / IDLE (no new order). `.noodle/orders-next.json` written as
`{"action_needed": [], "orders": []}` — schema-valid — and the loop consumed and removed it on read
(normal idle handoff; `orders.json` was not written directly and still holds the same 5 orders).
0 derivations, 0 sweeps, 0 media/ASR/OCR work, 0 branches merged by this session. HEAD at session
start was `9d41d7e` (Round 9 Phase 2 record).

**What changed since R36:** order `11` stage 1 (Phase 2 re-pin/shortlist, 0 derivations, ≤300 s) ran
to completion — its worktree commit `0899834` was merged to `main` as `9d41d7e`
("docs(round9): record phase 2 re-pin scoring and deschedule handoff", +78 lines to
`brain/plans/round9-frontier/review.md`). The cook session `11-1-execute-20270101-150410-373929` is
recorded `completed` in `mise.json` recent_history (305 s), but the order then failed at the merge
check with exit 128 (loop-events seq 317–318, 15:09:16Z). The failure is a merge-check artifact
after the content was already merged, not lost work: `main` HEAD `9d41d7e` contains the full
Phase 2 record, including the §6 decision to deschedule the order with the exact gap (no pin;
11/12 words; Phase 4 premise gate FAIL; no 11!/12!/C(14,12); no manifest edit). The order remains
`failed` in `orders.json` with stages `[completed, failed, pending×4]`; its pending stages 2–5 are
descheduled by the Phase 2 review and must not be re-dispatched. The loop regenerated `mise.json`
at 15:09:16Z (`active_summary` 3 total / 2 execute / 1 schedule; `resources.available` 1).

**Why nothing was dispatchable (2027-01-02 JST, schedule session
`schedule-20270101-150720-57bf03`, ~15:11Z):**

| Item | Order state | Why not dispatchable |
|---|---|---|
| #11 | order `11` failed, stages `[completed, failed, pending×4]`; Phase 2 recorded on `main` (`9d41d7e`) and explicitly descheduled the order | Re-emitting `11` would duplicate a failed order and re-run descheduled phases; after a merge-check failure, avoid immediately re-scheduling the affected order. Phase 3 G1 fails (no pin); Phase 4 premise fails (no new source/authorized expansion); Phases 5–6 are record-only and already covered by the Phase 2 commit. |
| #1 | open/stopped, no separate order | Shortlist STOP rule: no card-anchored 12th word, no new evidence; bounded pinning sweep negative (`feea414`). Its own title redirects execution to Round 9. Never mark done; re-running duplicates a logged negative. |
| #5 | open/GATED, no separate order | Conditional on a pinned 12-word set; G1 fails (no pin), so the premise cannot be satisfied. Phase 3 of order `11` was the only authorized spend and was never reached. |

**Duplicate-dispatch guard applied:** order ids in `orders.json` are `11`, `6`,
`round7-stage1-sweep-recovery`, `round7-stage1-sweep-recovery-repair`, `schedule`. No new order id
was created. `6` and the repair order remain `failed` on merge-check exit 128 with their work
already merged (`6` closeout `9287aff`/`532694d`; repair D1/D2 `02263f4`/`8cd6ad4`, R7-E
`7a88ea9`) — no re-dispatch per *after repeated failures of the same order, split or deschedule it
rather than retrying blindly*, the #9 duplicate-dispatch guard, and *subtract-before-you-add*.

**Plan state:** `brain/plans/round9-frontier` — Phases 1–2 executed/recorded (`7a2fd14`,
`9d41d7e`; 0 new BIP39 words, 0 new ambiguities, manifest 917,196 healthy/unmodified, pin NONE).
Phases 3–6 are not actionable: Phase 3 is premise-gated on a pin that does not exist; Phase 4 has
no new/authorized source; Phases 5–6 are record-only and already covered by the Phase 2 commit.
No other plan has a remaining phase to schedule (round8 P5 gated, round7 none). The order-11
backlog entry stays `open` because the plan is descheduled, not done.

**Re-dispatch triggers (unchanged; all require a new artifact, not more compute):** a written
12-word pin record with ≥12 individually evidenced words plus G2–G4 → re-evaluate G1–G4 (one set
only, ≤7,200 s, ≤90,592,800 derivations, exact SLIP-0010 `m/44'/501'/0'/0'`); new media yielding
an independently evidenced 12th word; authenticated read-only X replies; author confirmation; a
newly authorized source URL. For #1 specifically, a card-anchored 12th word or new evidence —
never a wider `C(14,12)` product.

**Hard prohibitions observed:** no 11!/12!/C(14,12) outside order `11` Phase 3 and only on a pinned
set with G1–G4 passing, no unpinned brute force, no media re-fetch, no `sweep.sh`, no fund
transfers, no manifest edit, no secrets/phrases committed, no re-run of the 88 logged-not-run
drop-2 subsets or the three exhausted 11! sets (24,804,042 derivations), and no re-queue of the
failed `6`/repair orders or order `11`'s pending descheduled stages.

**Runtime notes:** the loop consumed `orders-next.json` on read and removed it (normal idle
handoff); `orders.json` was not written directly. It initially listed 5 orders with order `11`
`failed` and its pending stages descheduled; after the recovery skip below it lists 4 (the failed
order `11` is removed; `6` and the repair order remain failed archive candidates). No
advance/add-stage was used; `skip` archived the failed order. Working tree clean at commit time;
this note is the only change.

### Recovery addendum — stage_failed order 11 stage 1 (2027-01-02 00:16Z)

- The loop notified `stage_failed` for order `11` stage 1 (merge check exit 128, loop-events seq
  317–318). The phase 2 work was already merged to `main` as `9d41d7e`; the failure is a
  merge-check artifact, not lost work.
- Control recovery: `POST /api/control` with `{"id":"r37-skip-11","action":"skip","order_id":"11",
  "reason":"..."}` returned `ok` (ack `r37-skip-11` at 2027-01-02T00:16:55+09:00). Order `11`
  was removed from the loop's orders/snapshot; pending stages 2–5 are gone with it. `orders.json`
  now lists only `round7-stage1-sweep-recovery` (active), `6` (failed),
  `round7-stage1-sweep-recovery-repair` (failed), and `schedule` (active);
  `active_order_ids` is `["schedule"]`.
- `park-review` is not accepted by the running loop's control API (`unknown action: park-review`);
  `skip` was the supported action that archived the failed order. `advance`/`add-stage` were not
  used because the next stages are descheduled by the phase 2 review and advancing would risk
  running unpinned 11!/12! work.
- No re-run of phase 2; no new derivations; no new orders. `#1`/`#5` remain gated; the `#11`
  plan remains descheduled. The loop should archive `6`/`round7-stage1-sweep-recovery-repair` on
  its next startup/cleanup; their work is already merged (`6` `9287aff`/`532694d`; repair
  `02263f4`/`8cd6ad4`, R7-E `7a88ea9`).