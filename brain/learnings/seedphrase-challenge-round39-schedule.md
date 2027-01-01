# Round 39 schedule refresh — empty orders-next; #1/#5/#11 gated; order 11 archived, round7 recovery order stale

**Status:** RECORD / IDLE (no new order). `.noodle/orders-next.json` was written as
`{"action_needed": [], "orders": []}` — schema-valid — and is consumed by the loop on read
(normal idle handoff; `orders.json` was not written directly). 0 derivations, 0 sweeps,
0 media/OCR/ASR, 0 cooks dispatched by this session. HEAD at session start was
`97c97ba`; this note is the only change.

**Why nothing was dispatchable (2027-01-02 JST, schedule session
`schedule-20270101-152957-04ccd2`, ~15:30Z):**

| Item | Order state | Why not dispatchable |
|---|---|---|
| #11 | order `11` archived via control skip (`r37-skip-11`, ok) after stage 1 failed the merge check (exit 128) at 15:09:16Z | Phase 2 work was already merged as `9d41d7e`; the Phase 2 review descheduled phases 3–6 with a written handoff. G1 fails (11 core + open 12th, no pin); Phase 4 premise fails (no new source / authorized expansion). Re-emitting would duplicate a failed order and re-run descheduled phases; after a merge-check failure the skill says avoid immediately re-scheduling the affected order. |
| #1 | open/stopped, no separate order | Shortlist STOP rule: no card-anchored 12th word, no new evidence; bounded pinning sweep negative (`feea414`, 661 candidates / 1,983 derivs / 0). Never mark done; re-running duplicates a logged negative. Its title redirects execution to Round 9, which is descheduled. |
| #5 | open/GATED, no separate order | Conditional on a pinned 12-word set that does not exist; G1 fails, so the premise cannot be satisfied. Phase 3 of order `11` was the only authorized spend and was never reached. |

**Duplicate-dispatch guard applied:** order ids in `orders.json` are `round7-stage1-sweep-recovery`
(stage 0 completed, stage 1 `active` with a stale flag, stages 2–3 pending; the work was
merged by the repair order `3c3f135` / R7-E `7a88ea9`), `6` (failed merge check exit 128;
closeout `9287aff`/`532694d`), `round7-stage1-sweep-recovery-repair` (failed merge check
exit 128; D1/D2 `02263f4`/`8cd6ad4`, R7-E `7a88ea9`), and `schedule` (active). No new
order id was created. The failed and stale orders were not re-dispatched, per *after repeated
failures of the same order, split or deschedule it rather than retrying blindly*, the #9
duplicate-dispatch guard, and *subtract-before-you-add*. The stale round7 order was left
alone; if it must be retired, the correct action is to archive it, not re-run it.

**Plan state:** `brain/plans/round9-frontier` — Phases 1–2 executed/recorded (`7a2fd14`,
`9d41d7e`; 0 new BIP39 words, 0 new ambiguities, manifest 917,196 healthy/unmodified, pin
NONE). Phases 3–6 are not actionable: Phase 3 is premise-gated on a pin that does not exist;
Phase 4 has no new/authorized source; Phases 5–6 are record-only and already covered by the
Phase 2 commit. No other plan has a remaining phase (round8 P5 gated, round7 none). Backlog
`#11` stays `open` because the plan is descheduled, not done.

**Runtime notes:** `noodle status` reports `active cooks=1 | orders=4 | loop=running`
(the one active cook is `schedule`); `mise.json` `resources.active` 3 is stale against the
live loop, and `active_order_ids` is `["schedule"]`. The loop consumed `orders-next.json`
on read and removed it (normal idle handoff); `orders.json` was not written directly. No
`advance`/`add-stage`/`skip` was used this tick — there was no failed order to recover and
no actionable pending stage to advance. Working tree clean at commit time; this note is the
only change.

**Re-dispatch triggers (unchanged; all require a new artifact, not more compute):** a
written 12-word pin record with ≥12 individually evidenced words plus G2–G4 → re-evaluate
G1–G4 (one set only, ≤7,200 s, ≤90,592,800 derivations, exact SLIP-0010
`m/44'/501'/0'/0'`); new media yielding an independently evidenced 12th word;
authenticated read-only X replies; author confirmation; a newly authorized source URL. For
#1 specifically, a card-anchored 12th word or new evidence — never a wider `C(14,12)`
product.

**Hard prohibitions observed:** no 11!/12!/C(14,12) outside order `11` Phase 3 and only on
a pinned set with G1–G4 passing, no unpinned brute force, no media re-fetch, no `sweep.sh`,
no fund transfers, no manifest edit, no secrets/phrases committed, no re-run of the 88
logged-not-run drop-2 subsets or the three exhausted 11! sets (24,804,042 derivations), and
no re-queue of the failed `6`/repair orders or order `11`'s pending descheduled stages.