# Round 36 schedule refresh — empty orders-next; #11 in flight at Phase 2; #1/#5 gated

**Status:** RECORD / IDLE (no new order). `.noodle/orders-next.json` written as
`{"orders": []}` — schema-valid (single `orders` key, empty array, no `status`/`skill`
fields) — and the loop consumed and removed it on read (normal idle handoff — `orders.json`
was not written directly and still holds the same 5 orders). 0 derivations, 0 sweeps, 0
media/ASR/OCR work, 0 branches merged by this session. HEAD at session start was
`7a2fd14` (Round 9 Phase 1 record).

**What changed since R35:** the Round 9 pivot order `11` is now genuinely in flight —
stage 0 (Phase 1 evidence inventory/audit, 0 derivations, ≤120 s) completed and was
recorded in `brain/plans/round9-frontier/review.md` §1–9 with commit `7a2fd14`, and
stage 1 (Phase 2 re-pin/shortlist, 0 derivations, ≤300 s) is `active`. The recovery
order `round7-stage1-sweep-recovery` still has stage 1 `active` with stages 2–3 pending.
`6` and `round7-stage1-sweep-recovery-repair` remain `failed` on merge-check exit 128.
`mise.json` `generated_at` 2027-01-01T15:02:42Z; backlog unchanged at 3 open items.

**Why nothing was dispatchable (2027-01-01 JST, schedule session
`schedule-20270101-150241-dc38cc`, ~15:03Z):**

| Item | Order state | Why not dispatchable |
|---|---|---|
| #11 | order `11` active, stages `[completed, active, pending×4]` | Already scheduled in R35 with one stage per remaining phase; Phase 1 done and committed, Phase 2 running. Re-emitting `11` would duplicate a live six-stage order. |
| #1 | open/stopped, no separate order | Shortlist STOP rule: no card-anchored 12th word, no new evidence; bounded pinning sweep negative (`feea414`). Its own title redirects execution to Round 9. Never mark done; re-running would duplicate a logged negative. |
| #5 | open/GATED, no separate order | Conditional on a pinned 12-word set; G1 fails (no pin), so the premise cannot be satisfied. Phase 3 of order `11` is the only place that spend is authorized. |

**Duplicate-dispatch guard applied:** order ids present in `orders.json` are
`11`, `6`, `round7-stage1-sweep-recovery`, `round7-stage1-sweep-recovery-repair`,
`schedule`. No new order id was created; the two failed orders were not re-dispatched
because every substep is already recorded/merged in `main` (R7-E `7a88ea9`, D1/D2
`02263f4`/`8cd6ad4`, #6 handoff `57c0210`/`532694d`) — per *after repeated failures of
the same order, split or deschedule it rather than retrying blindly*, the #9
duplicate-dispatch guard, and *subtract-before-you-add*.

**Plan state:** `brain/plans/round9-frontier` — Phase 1 executed/recorded (`7a2fd14`,
0 new BIP39 words, 0 new ambiguities, premise gate PASS); Phases 2–6 remain pending and
are already covered by the pending stages of the active order `11`. No other plan has a
remaining phase to schedule (round8 P5 gated, round7 has none).

**Re-dispatch triggers (unchanged; all require a new artifact, not more compute):** a
written 12-word pin record with the six required elements plus G2–G4 → re-evaluate G1–G4
(one set only, ≤7,200 s, ≤90,592,800 derivations, exact SLIP-0010 `m/44'/501'/0'/0'`);
new media yielding an independently evidenced 12th word; authenticated read-only X replies;
author confirmation. For #1 specifically, a card-anchored 12th word or new evidence — never
a wider `C(14,12)` product.

**Hard prohibitions observed:** no 11!/12!/C(14,12) outside order `11` Phase 3 and only on a
pinned set with G1–G4 passing, no unpinned brute force, no media re-fetch, no `sweep.sh`,
no fund transfers, no manifest edit, no secrets/phrases committed, no re-run of the 88
logged-not-run drop-2 subsets or the three exhausted 11! sets (24,804,042 derivations), and
no merge of the stale branches (`ead898d`, `9bcafcd`, `feea414`).

**Runtime repair observed (2027-01-01T15:04Z):** order `11` stage 0 (`execute`, Phase 1)
emitted its terminal result but its session lingered alive; the runtime auto-closed it and
advanced. loop-events seq 314–315 record `worktree.merged` for `11-0-execute` and
`stage.completed` for order `11` stage_index 0 (session
`11-0-execute-20270101-150100-7546ea`). No re-run of Phase 1 occurred — `orders.json` still
shows stages `[completed, active, pending, pending, pending, pending]` with stage 1 (Phase 2)
active and 0 derivations, 0 sweeps, clean merge. This is a session-lifetime issue, not a
work failure; no order was re-emitted and no duplicate dispatch was created.
