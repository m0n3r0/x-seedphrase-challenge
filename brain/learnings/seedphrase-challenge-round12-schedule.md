# Round 12 schedule refresh — empty orders-next; #1/#5 gated; recovery ledger still stale

**Status:** RECORD / IDLE. No order dispatched; `.noodle/orders-next.json` written as
`{"action_needed": [], "orders": []}`. 0 derivations, 0 sweeps, 0 media/ASR/OCR work,
and no work commits by a cook (one docs commit records this idle round).

**Why nothing was dispatchable (2027-01-01 JST, schedule session
`schedule-20270101-130401-9dc760`):**

| Item | State | Why not dispatchable |
|---|---:|---|
| #1 | open, stopped | Shortlist STOP rule: no card-anchored 12th word, no new evidence; bounded pinning sweep negative (`feea414`, 661 candidates / 1,983 Tier-A derivs / 0 matches). Never mark done. |
| #5 | GATED / NO-GO | No written 12-word pin record (six required elements per `review.md` §12). `review.md` §12: "Re-dispatch `#5` only when a written pin record ... exists; otherwise idle and spend nothing." |

No backlog changes and no new commits/artifacts since `f5efcff` (round11, 22:01 JST);
this refresh sees the same two gated items and the same plan state.

**Plan state — `brain/plans/round8-disjoint-frontier`:** P1 baseline freeze done,
P2 red-string graph done negative (`ddcfbc5`, 82 checks / 0 matches),
P3 every-frame OCR done negative (`9bcafcd`, 73 frames, 10 ambiguous new words,
0 core words, not_pinned), P4 **parked** (ASR union = 9 hallucinated tokens,
0 usable words; `c6a1b05` / `b701e85`; no new artifact since), P5 **not scheduled**
(no pin; never on an unpinned set), P6 done. No remaining unchecked phase.
Round 7 is closed (#7 negative, 0 derivations; #9/#10 closed).

**Not re-dispatched — stale recovery ledger:** `round7-stage1-sweep-recovery` stage 1
still shows `active`, but `noodle status` reports only the schedule cook active
(`active cooks=1`), so the flag is stale relative to the D1/D2 work already merged
(`02263f4`, `3c3f135`) and `#7` closed negative. The repair order
(`round7-stage1-sweep-recovery-repair`) is failed/archived with nothing actionable
left (R7-E/E2 negative, E3 not run, link unfunded). Per *after repeated failures of
the same order, split or deschedule it rather than retrying blindly* and the #9
duplicate-dispatch guard, no order was created to re-run it. This CLI exposes only
`status` / `start` / `worktree` / `event` / `schema` / `skills` / `reset` — no
`advance` / `add-stage` / `park` control subcommand — so the stale flag cannot be
cleared from here; the loop or an operator should clear it, not a duplicate execute
order.

**Re-dispatch triggers (all require a new artifact, not more compute):** a written
12-word pin record → re-evaluate G1–G4 (and explicit acceptance of the 1/12
re-derivation only for an exhausted set); new media yielding an independently
evidenced 12th word; authenticated read-only X replies; author confirmation.

**Hard prohibitions observed in this round:** no 11!/12!/C(14,12), no unpinned brute
force, no OCR/ASR re-run (OCR budget exhausted at the cap — do not lower thresholds or
re-fetch), no reply probe (no auth), no `sweep.sh`, no fund transfers, no manifest
edit, no secrets/phrases committed. Do not re-run the 88 logged-not-run drop-2
subsets or the three exhausted 11! sets (24,804,042 derivations).