# Round 25 schedule refresh — empty orders-next; #1/#5 gated; R24 record is HEAD

**Status:** RECORD / IDLE. No order dispatched; `.noodle/orders-next.json` was written as
`{"action_needed": [], "orders": []}`, the loop consumed and deleted it (promotion), and it is
ready for the loop to idle. 0 derivations, 0 sweeps, 0 media/ASR/OCR work, 0 commits from this
session's cook, and no new backlog/ticket change since R24. This is the second consecutive idle
refresh (R24 `46f136a` at 14:20:43Z is HEAD; `mise.json` generated_at 14:23:53Z is ~3 min later).

**Why nothing was dispatchable (2027-01-01 JST, schedule session
`schedule-20270101-142353-b42171`, 14:23:53Z):**

| Item | State | Why not dispatchable |
|---|---|---|
| #1 | open, stopped | Shortlist STOP rule: no card-anchored 12th word, no new evidence; bounded pinning sweep negative (`feea414`, 91/3/88 enumerated/retained/logged-not-run, 661 unique / 1,983 Tier-A derivs / 0 matches). Never mark done; re-running the same sweep would duplicate a logged negative (subtract-before-you-add). |
| #5 | GATED / NO-GO | Backlog text is conditional: run 12! on *exactly one pinned* 12-word set, never on an unpinned set. The set is unpinned (`shortlist.md` §7 NO PIN; `review.md` §9–§11 NO-GO; G1 fails), so the premise cannot be satisfied. Re-dispatching would be an unpinned 12!. |

**Plan state (all recorded, no unchecked phase):** `brain/plans/round8-disjoint-frontier` — P2 COMPLETED/NEGATIVE (`ddcfbc5`, 82 candidates / 82 exact / 0 matches / 23.67 s), P3 COMPLETED/NEGATIVE (`9bcafcd`, 73/73 frames, 10 ambiguous new words, 0 core words, 0 derivations, 914.22 s), P4 explicitly PARKED (no trustworthy ASR word; 9-token hallucinated union, 0 usable), P5 explicitly NOT SCHEDULED / GATED (no exact 12-word pin), P6 COMPLETED (`11.6`). `brain/plans/round7-frontier` has no actionable phase (L3 closed, L4 descheduled, Phase 5 gated, Phase 6 done).

**Stale ledger — do not re-queue.** `orders.json` still lists `round7-stage1-sweep-recovery` (stage 1 `active`, stages 2–3 `pending`), `6` (stage 1 `failed`), and `round7-stage1-sweep-recovery-repair` (stage 2 R7-E `failed`, stage 3 `pending`). All their outputs are in `main`: R7-E at `d6c6f1a` (29,080,038 derivs / 0 hits, #7 complete `7a88ea9`), D1/D2 at `8cd6ad4`/`6e2d6f4`/`e627b60`, #6 shortlist at `57c0210`, #9 postmortem at `399009d`, #6 handoff `532694d`. The recovery order's `stage 1 active` / `stage 2 pending` flags are stale metadata, not live work. Per *after repeated failures of the same order, split or deschedule rather than retry blindly*, *subtract-before-you-add*, and the #9 duplicate-dispatch guard, no order was created and the stale recovery queue was not re-dispatched (R14–R25 diagnosis stands). Same for the four archived failures: every output is merged, so none is re-queued.

**State check:** `git status` clean; HEAD `46f136a` = `origin/main`; `todos.md` `#1`/`#5` `[ ]`, `#2`–`#4`/`#6`–`#10` `[x]`; `tickets.json` and `pending-review.json` empty; `noodle status` = `active cooks=1 | orders=4 | loop=running` (the 1 active is this scheduler; `mise.json`'s `active_summary` 3 active / 2 execute + 1 schedule is stale ledger metadata). The empty `orders-next` was accepted: the loop consumed it, deleted it, and left the stale entries in `orders.json` (that is its documented idle behavior, not an error to repair).

**Re-dispatch triggers (all require a new artifact, not more compute):** a written 12-word pin record with the six required elements plus G2–G4 → re-evaluate G1–G4 (one set only, ≤7,200 s, ≤90,592,800 derivations, exact SLIP-0010 `m/44'/501'/0'/0'` check); new media yielding an independently evidenced 12th word; authenticated read-only X replies; author confirmation. For #1 specifically, a card-anchored 12th word or new evidence — never a wider `C(14,12)` product.

**Hard prohibitions observed:** no 11!/12!/C(14,12), no unpinned brute force, no OCR/ASR re-run (OCR budget exhausted at the cap), no reply probe (no auth), no `sweep.sh`, no fund transfers, no manifest edit, no secrets/phrases committed, no re-run of the 88 logged-not-run drop-2 subsets or the three exhausted 11! sets (24,804,042 derivations), and no merge of the three stale branches (`ead898d`, `9bcafcd`, `feea414`).