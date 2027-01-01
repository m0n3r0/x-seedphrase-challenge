# Round 28 schedule refresh — empty orders-next; #1/#5 gated; R27 record is HEAD

**Status:** RECORD / IDLE. No order dispatched; `.noodle/orders-next.json` written as
`{"action_needed": [], "orders": []}` and validated as JSON before the loop consumed and
removed it on read (the normal idle handoff — `orders.json` was not written directly).
0 derivations, 0 sweeps, 0 media/ASR/OCR work, 0 branches merged. This is the fifth
consecutive idle refresh (R27 `3dc58ce` at 2027-01-01T14:31:02Z is HEAD at session start;
`mise.json` `generated_at` 14:32:04Z is ~2 min later, so the backlog snapshot itself did
not change).

**Why nothing was dispatchable (2027-01-01 JST, schedule session
`schedule-20270101-143203-629f17`, ~14:38Z):**

| Item | State | Why not dispatchable |
|---|---|---|
| #1 | open, stopped | Shortlist STOP rule: no card-anchored 12th word, no new evidence; bounded pinning sweep negative (`feea414`, 91/3/88 enumerated/retained/logged-not-run, 661 unique / 1,983 Tier-A derivs / 0 matches). Never mark done; re-running would duplicate a logged negative. |
| #5 | GATED / NO-GO | Backlog text is conditional: run 12! on *exactly one pinned* 12-word set, never on an unpinned set. The set is unpinned (`shortlist.md` §7 NO PIN; `review.md` §9–§11 NO-GO; G1 fails), so the premise cannot be satisfied. Re-dispatching would be an unpinned 12!. |

**No backlog change since R27:** backlog still 2 open items (`#1`, `#5`), `tickets` empty,
`todos.md` unchanged (`#1`/`#5` `[ ]`, `#2`–`#4`/`#6`–`#10` `[x]`), `git status` clean at
session start, HEAD `3dc58ce` (R27) with `origin/main` at `739ee67` (R26) — the R27 record
was local-only at start. `mise.json`'s `active_summary` 3 active / 2 execute + 1 schedule is
stale ledger metadata (R27 §21 stands); `noodle status` shows 1 active cook (the scheduler)
and the failed entries (`6`, `round7-stage1-sweep-recovery-repair`) are merged-output
bookkeeping, not live work; `round7-stage1-sweep-recovery` remains active but all its
substages are recorded/merged in `main`.

**Plan state (all recorded, no unchecked phase):** `brain/plans/round8-disjoint-frontier` —
P1/P2/P3/P6 COMPLETED-NEGATIVE, P4 PARKED, P5 NOT SCHEDULED / GATED (no exact 12-word pin,
G1 fails). `brain/plans/round7-frontier` has no actionable phase (L3 closed, L4 descheduled,
Phase 5 gated, Phase 6 done). No plan has a remaining phase to schedule.

**Re-dispatch triggers (unchanged, all require a new artifact, not more compute):** a written
12-word pin record with the six required elements plus G2–G4 → re-evaluate G1–G4 (one set
only, ≤7,200 s, ≤90,592,800 derivations, exact SLIP-0010 `m/44'/501'/0'/0'` check); new
media yielding an independently evidenced 12th word; authenticated read-only X replies;
author confirmation. For #1 specifically, a card-anchored 12th word or new evidence — never
a wider `C(14,12)` product.

**Hard prohibitions observed:** no 11!/12!/C(14,12), no unpinned brute force, no OCR/ASR
re-run (OCR budget exhausted at the cap), no reply probe (no auth), no `sweep.sh`, no fund
transfers, no manifest edit, no secrets/phrases committed, no re-run of the 88 logged-not-run
drop-2 subsets or the three exhausted 11! sets (24,804,042 derivations), and no merge of the
three stale branches (`ead898d`, `9bcafcd`, `feea414`).