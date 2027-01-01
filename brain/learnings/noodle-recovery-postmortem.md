# #9 — Noodle recovery ledger check and merge-failure postmortem

**Status:** COMPLETE / ledger-only. 0 derivations, 0 sweeps, 0 media/ASR/OCR work, no re-queue, no merge attempted. Read-only check of `.noodle/orders.json` and `.noodle/loop-events.ndjson`; no edits to `.noodle/`, no secrets, no order dispatch.
**Order/session:** `6-1-execute` · branch `6-1-execute` · base `9287aff` (root `main` at the shortlist commit; `origin/main` at `d0ea0f8`).
**Target:** `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV` · `todos.md` #1 remains `[ ]`.

## 1. Failure causes observed in the ledger

| Order / stage | Event | Reason (ledger text) | Recorded cause / resolution |
|---|---|---|---|
| Order 2 — Independent review (stage 0) | `stage.failed` seq 39; `order.failed` seq 40; 04:08:13Z | `merge check: exit status 128` | Merge pre-check exit 128; the ledger records no deeper reason. Resolved by commit `aaf6b30` (`review: independent multi-backend analysis of puzzle clues`) with `data/independent-review.md` and `brain/learnings/independent-review-backends.md`. |
| `round7-paradigm-shift` (stage 2) | `stage.completed` seq 181 (stage 1); `stage.failed` seq 182; `order.failed` seq 183; 08:26:40Z | `merge failed: merge round7-paradigm-shift-2-execute: root checkout has uncommitted changes — commit or stash before merging` | The merge itself was blocked by uncommitted changes in the root checkout; the order was archived instead of retried. |
| `round7-unclaimed-frontier` (stage 0) | `stage.failed` seq 191; `order.failed` seq 192; 08:38:37Z | `merge check: exit status 128` | Merge pre-check exit 128; L3 was already exhausted by `6cd326b`, so the order was a 0-derivation no-op. |
| `round8-asr-audio` (stage 1) | `stage.completed` seq 211 (stage 0); `stage.failed` seq 214; `order.failed` seq 215; 09:31:26Z | `merge check: exit status 128` | Merge pre-check exit 128; stage 0 had already completed the ASR negative, recorded in `c6a1b05` / learnings §7 and `review.md` §9–10. |

Common thread: the root checkout was not clean at merge time (uncommitted changes) or the merge pre-check exited 128. The loop archived the order rather than retrying. The recovery order was dispatched to requeue pending stages and retry merges once the root was clean. Order 1 also logged merge failures (seq 69–70, 97–98, 184–185, 195–196) but was retried and completed (seq 200–205); it is not one of the four archived failures.

## 2. Coverage map — what the failed-order work is, and who owns it now

| Archived failure | Current disposition | Owner / evidence |
|---|---|---|
| Order 2 — Independent review | Complete; review committed | `aaf6b30` — `data/independent-review.md`, `brain/learnings/independent-review-backends.md` |
| `round7-paradigm-shift` (stage 2 merge failure) | Recovered by `round7-stage1-sweep-recovery` stages 0–3: stage 0 R7-A2/B (completed; results in main via `8ad306a`/`62c5f2d`), stage 1 R7-D1/D2 (active; 3 unmerged commits `6e2d6f4`/`8cd6ad4`/`e627b60` on `round7-stage1-sweep-recovery-1-execute`), stage 2 R7-E (pending; new Round-1 wallet-link scope), stage 3 handoff (pending) | Recovery order `round7-stage1-sweep-recovery`; only the stage-0 results are in main. The failed order's stage-1 code blobs are identical to main's, and its old R7-E path-lattice record is in main via `d6c6f1a`/`dbcf3e4`; that is not the recovery order's pending stage-2 Round-1 wallet-link scope. |
| `round7-unclaimed-frontier` (stage 0 merge failure) | L3 already exhausted by `6cd326b`; 0-derivation no-op (`8fb3620` closes it) | No disjoint L3 slice survives (language-list check: 1/11 anchors in French, 0/11 in every other installed list); nothing to re-run |
| `round8-asr-audio` (stage 1 merge failure) | Complete/negative; ASR negative recorded | `c6a1b05` (learnings §7) + `b701e85`/`review.md` §9–10; 9-token do-not-repeat union; 0 usable words; 803,000 + 42,255 derivations; 0 matches; capability gap |

None is re-queued. Re-queueing would duplicate completed work or repeat a do-not-repeat pass. The 9-token ASR union (`boring, game, have, this, water, what, you, next, video`) is do-not-repeat for that engine/modality/audio; a re-run needs new audio, a different engine/model family, or a new modality.

## 3. Ledger check results

- `orders.json` contains exactly three active orders: `round7-stage1-sweep-recovery` (4 stages: 0 completed, 1 active, 2 pending, 3 pending), `6` (2 stages: 0 completed, 1 active), and `schedule` (1 active). The four failed orders are absent → archived.
- No pending stage of `round7-paradigm-shift` is unowned: recovery stages 0–3 cover R7-A2/B (stage 0), R7-D1/D2 (stage 1), R7-E (stage 2), and handoff (stage 3).
- No separate R7-E/Stage-1 order exists. Only recovery stage 2 dispatches R7-E; order 6 mentions R7-E only in a handoff prohibition, not a dispatch.
- Root checkout is clean at the start and end of this order; all work is in worktrees; no root edits.
- No worktree merge is pending for a failed order. The failed worktrees (`round7-paradigm-shift-2-execute`, `round7-unclaimed-frontier-0-execute`, `round8-asr-audio-1-execute`, `2-0-execute`) are gone from `git worktree list`. `round7-paradigm-shift-1-execute` remains as a stale leftover at `ead898d`, but its code blobs are identical to main's (`analyze/round7_path_lattice.py` `b6a5165`, `analyze/round7_permute_verify.py` `6e9ba28`) and its log files are superseded by the later main records `62c5f2d`/`d6c6f1a`; it has no uncommitted changes and no missing content. `noodle worktree list` still flags the branch as 1 unmerged commit because `ead898d` is not an ancestor of main, but that commit adds no code absent from main. It was not deleted (outside this order's scope).
- The only merge activity is normal stage merging for active orders (`6` stage 0 merged at seq 227–228; the recovery stage 1 is active and not yet merged); no merge event belongs to a failed order.

## 4. Retry / requeue decision

- Root is clean; no worktree to retry for the failed orders (failed worktrees gone; the stale `round7-paradigm-shift-1-execute` has no pending merge and its code is in main).
- None is re-queued. Closing them as archived/resolved is correct: order 2 is complete, `round7-paradigm-shift` is covered by recovery stages 0–3, `round7-unclaimed-frontier` is a 0-derivation no-op, and `round8-asr-audio` is a recorded negative.
- If a genuinely new slice were required later, dispatch a new order with a new `(phrase, passphrase, path)` unit — do not re-queue the failed order.

## 5. Duplicate-dispatch guard

- R7-E/Stage-1 appears only in `round7-stage1-sweep-recovery` stage 2 (pending); no other order dispatches it. Order 6 only references it as prohibited.
- The failed `round7-paradigm-shift` order is not re-queued and is absent from `orders.json`.
- No order dispatches the same `(phrase, passphrase, path)` slice as the recovery sweep (R7-A2/B, R7-D1/D2, R7-E) or the 82 Phase-2 candidates. Order 6 is 0 derivations and does not re-run or re-check the 82; the `schedule` order is the loop, not a derivation order. The 917,196-entropy manifest remains in use by the recovery sweep and is not rebuilt/re-edited.

## 6. Operational fix — before re-queueing a merge-failed order

1. Check the merged ledger and coverage first: is the order/stage archived, are its outputs in main (commit/blob), and is the slice already covered? If covered, do not re-queue; close as resolved/no-op.
2. If a worktree exists and the root is clean, retry the merge (worktree merge / `git merge`) and record the result.
3. If the root is dirty, clean/commit the owner's work first (or stash only with explicit authorization), then retry; never merge with a dirty root.
4. Never re-run a do-not-repeat pass or an exhausted slice. If coverage is already present, do not re-queue; record the structural gap instead.
5. If a genuinely new slice is required, open a new order with a new `(phrase, passphrase, path)` unit and a new review/approval, not a re-queue.

## 7. Current state

The root is clean and the recovery/R8 pipelines are advancing normally: the recovery order's stage 1 (R7-D1/D2) is active, stages 2–3 (R7-E, handoff) are pending; order 6's stage 1 is active; the R8 execution order and the gated-12 review are complete; the ASR negative is recorded. No new merge failure occurred in this order (no merge was attempted); this postmortem is ledger-based and preventive.

**Commit:** `docs(noodle): recovery postmortem and no-requeue disposition for failed orders`.

## Update — order 6 stage 1 merge failure (2027-01-01T10:07:14Z)

- Order `6` stage 1 failed at 2027-01-01T10:07:14Z with `merge check: exit status 128` and was archived. The failure was a merge pre-check only (exit status 128); the work itself was complete and already committed.
- The stage worktree and branch were cleaned up and no merge is pending; the archived work adds no uncommitted content.
- Deliverables are in main via commit `532694d`: the `## Handoff — #6 complete as a ranked shortlist (6-1-execute)` section in `brain/plans/round8-disjoint-frontier/shortlist.md` and this postmortem's no-requeue conclusion.
- No re-queue was made and none is needed: the shortlist handoff is recorded and no disjoint work remains. The four archived failures are not re-queued (§2, §4).
- `todos.md` #1/#5/#7/#8/#10 are unchanged by this update; #6 is closed and #9 remains open (the repair path is loop infrastructure and has not been exercised by a real retry).

## 8. Order 9 stage 1 — ledger/repair dry-run closeout (2027-01-01T10:22Z)

**Status:** COMPLETE — ledger-only dry-run. 0 derivations, 0 sweeps, 0 media/ASR/OCR, 0 re-queue, 0 merge retry, 0 `.noodle/` edits, 0 `todos.md` edits. Root clean before/after; work in `9-0-execute` (fast-forwarded to `d2998c5` = origin/main). Target `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`; `todos.md` #1 remains `[ ]` (no exact match).

**Order/session:** order `9`, stage index 0, session `9-0-execute-20270101-101559-9486f1`; branch `9-0-execute` at `d2998c5`.
**Scope:** read-only scan of `.noodle/orders.json` and `.noodle/loop-events.ndjson`, worktree/merge reconciliation, duplicate-dispatch guard, manifest check, and this closeout. Expected outcome (no concrete requeue/merge) held.

### 8.1 Failed-order ledger scan (all `stage.failed`/`order.failed` events, seq 39–236)

| Order / stage | Ledger time | Reason | Final disposition |
|---|---|---|---|
| 2 / 0 | 04:08:13Z | merge check exit 128 | Archived; outputs in main via `aaf6b30` (`data/independent-review.md`, `brain/learnings/independent-review-backends.md`). Resolved/no-op. |
| 3 / 0 | 04:14:32Z | merge check exit 128 | Retried; `3-0-execute` merged 04:38:07Z; order 3 completed 04:38:07Z. Resolved. |
| 1 / 2 | 04:37:49Z | merge check exit 128 | Retried; `1-1-execute` merged 05:48:31Z; order 1 completed 05:48:31Z. Resolved. |
| 1 / 1 | 05:03:39Z | merge check exit 128 | Retried; same `1-1-execute` merge/order completion. Resolved. |
| 4 / 0 | 05:52:13Z | merge failed: root checkout uncommitted | Retried; `4-0-execute` merged 05:57:17Z; order 4 completed 05:57:17Z. Resolved. |
| round7-paradigm-shift / 2 | 08:26:40Z | merge failed: root checkout uncommitted | Archived; recovered by `round7-stage1-sweep-recovery` stages 0–3. Stage-1 content in main (`ead898d` script blobs identical; logs superseded); stages 2–3 pending in the recovery order. Covered; no re-queue. |
| 1 / 2 (`1-2-task`) | 08:28:14Z | merge failed: root checkout uncommitted | Retried later; `1-0-task`/`1-1-task` merged 08:50:29Z/08:58:06Z; order 1 completed 08:58:06Z. Resolved. |
| round7-unclaimed-frontier / 0 | 08:38:37Z | merge check exit 128 | Archived; L3 already exhausted by `6cd326b`; 0-derivation no-op (`8fb3620`). Resolved/no-op. |
| 1 / 0 (`1-0-execute`) | 08:41:49Z | merge check exit 128 | Retried; `1-0-task` merged 08:50:29Z; order 1 completed 08:58:06Z. Resolved. |
| round8-asr-audio / 1 | 09:31:26Z | merge check exit 128 | Archived; stage 0 completed 09:20:57Z; ASR negative in `c6a1b05`/learnings §7 and review §9–10; 9-token do-not-repeat union. Covered; no re-queue. |
| 6 / 1 | 10:07:14Z | merge check exit 128 | Archived; work complete; shortlist handoff in `532694d`/shortlist.md §8. `6-closeout` completed 10:12:02Z with `57c0210` (postmortem addendum + #6 tick); that follow-up was unmerged at scan start, but the loop merged it via `6-closeout-merge` as `d2998c5` at 10:21:24Z (seq 235–236). Covered; no re-queue; no action needed here. |

The four archived failures are 2, `round7-paradigm-shift`, `round7-unclaimed-frontier`, and `round8-asr-audio`. Orders 1, 3, 4, and 6 also logged merge failures but were retried/completed or closed by `6-closeout`/`6-closeout-merge`; they are not re-queued.

### 8.2 No-requeue / no-retry decision and reasons

- **No re-queue.** Every archived failure is covered by main or exhausted: order 2 review complete (`aaf6b30`); `round7-paradigm-shift` covered by recovery stages 0–3 (stage 1 content in main; stages 2–3 pending there); `round7-unclaimed-frontier` L3 exhausted (`6cd326b`, no-op `8fb3620`); `round8-asr-audio` negative recorded (`c6a1b05`, review §9–10, 9-token do-not-repeat). Re-queueing would duplicate completed work or repeat a do-not-repeat pass.
- **No merge retry.** At scan start the root was clean, but no failed-order worktree was pending: their worktrees are gone or merged (`round7-paradigm-shift-2-execute`, `round7-unclaimed-frontier-0-execute`, `round8-asr-audio-1-execute`, `6-1-execute`, `2-0-execute`, `1-2-task`, `4-0-execute`, `3-0-execute` all absent/merged). The only unmerged commit not belonging to an active/stale-content case was `57c0210`, a completed-order follow-up; the loop merged it as `d2998c5` before this closeout. The remaining unmerged commits are the active recovery stage-1 worktree (in-flight) and stale leftovers whose content is already in main (`ead898d`, `9bcafcd`); merging those would be a no-op or harmful (old bases bring deletions, active work is mid-flight). No merge was attempted or performed by this order.
- **Rule for the future.** Before re-queueing a merge-failed order: check the merged ledger and coverage; if covered, close as resolved/no-op; if a worktree exists and the root is clean, retry only that merge; if the root is dirty, clean/commit the owner's work first. Never merge dirty. Never re-run an exhausted slice or a do-not-repeat pass.

### 8.3 Worktree / merge reconciliation (`noodle worktree list`, final)

| Worktree | Tip | Commits ahead of main | State / action |
|---|---|---|---|
| `6-closeout-0-execute-2` | `57c0210` | 0 | Merged via `d2998c5` (`6-closeout-merge`, seq 235–236); clean. |
| `6-closeout-merge-0-execute` | `532694d` | 0 | Temporary merge worktree; clean; no commits ahead. |
| `round7-paradigm-shift-1-execute` | `ead898d` | 1 | Stale failed-order stage-1 leftover. `analyze/round7_permute_verify.py` and `analyze/round7_path_lattice.py` blobs are identical to `origin/main`; logs superseded; base 23 commits behind, so merging would bring stale deletions, not a content repair. No-op; prune eligible. |
| `round8-disjoint-frontier-execution-1-execute` | `9bcafcd` | 1 | Completed-order stage-1 leftover. OCR script blob identical to `03307db` (main); review.md stale; base 7 commits behind. No-op; prune eligible. |
| `round7-stage1-sweep-recovery-1-execute` | `8cd6ad4` | 3 | ACTIVE order stage 1 (R7-D1/D2), in-flight. Do not merge. Next owner: active recovery stage 1. |
| `round7-stage1-sweep-recovery-0-execute` | `c7cdccd` | 0 | Merged. |
| `1-1-execute`, `6-closeout-0-execute`, `9-0-execute` | — | 0 | Clean / current. |

All worktrees are clean (`git status --short` empty). Root checkout clean before and after. No merge was attempted or performed by this order.

### 8.4 Duplicate-dispatch guard

- R7-E/Stage-1 is claimed only by `round7-stage1-sweep-recovery` stage 2 (pending). No other order dispatches it; order 6 mentions R7-E only in a handoff prohibition. The failed `round7-paradigm-shift` order is absent from `orders.json` (archived) and is not re-queued.
- No order dispatches the same `(phrase, passphrase, path)` slice as the recovery sweep (R7-A2/B, R7-D1/D2, R7-E) or the 82 Phase-2 candidates. Order 6 is 0-derivation and explicitly does not re-run or re-check the 82; this order is read-only 0-derivation; `schedule` is the loop, not a derivation order.
- No duplicate claim found; the active owner was not killed.

### 8.5 917,196-entropy manifest

No manifest file is tracked. The manifest is generated in memory by the recovery scripts: `r6.preload_prior_entropies()` (458,412 prior) + capture-only R6-A..G (`capture_r6_entropies`, 458,784 new) = 917,196 unique 16-byte entropies. Root is clean and no rebuild/edit was performed. The recovery order is the only consumer; order 6 and order 9 prompts explicitly forbid rebuilding/editing. Manifest untouched.

### 8.6 Next owner / handoff

- **Order 9 stage index 1 (#10 review closeout):** append the closeout to `brain/plans/round8-disjoint-frontier/review.md` (or `brain/learnings/r8-closeout.md`), tick `#9` and `#10` in `todos.md`, commit only the review/closeout doc and `todos.md`, verify clean, emit `stage_yield`.
- **Loop / next order:** prune stale leftovers `ead898d` / `9bcafcd`; leave the active recovery stage-1 worktree to its owner. The 6-closeout merge is done (`d2998c5`).
- **Active recovery order:** stage 1 (R7-D1/D2) in flight; stages 2 (R7-E) and 3 (handoff) pending. If a genuinely new slice is required later, dispatch a new order with a new `(phrase, passphrase, path)` unit — do not re-queue.

**0 derivations. No exact match. No secrets. No `.noodle/` or `todos.md` edits.**

---

## 9. Repair closeout / stage-1 merge-check failure (2027-01-01T11:04Z)

**Status:** COMPLETE — record/closeout only. 0 derivations, 0 sweeps, 0 media/ASR/OCR,
0 re-queue, 0 merge retry, 0 `.noodle/` edits. The only `todos.md` change is the #7 note
required by this stage; `#1` stays `[ ]`.

**Failure mode:** The repair order's stage 1 exited 0 after committing the completed R7-E
work to `main` at `7a88ea9` (and amending it). The loop's merge pre-check then failed with
`merge check: exit status 128` because there was no separate worktree branch to merge. This
is a bookkeeping/pre-check failure, not a lost-work or compute failure.

**Evidence:**
- `7a88ea9` contains `analyze/round7_e_wallet_scope.py`, the R7-E learning
  (`brain/learnings/seedphrase-challenge-round7-e-wallet-scope.md`),
  `data/round7-paradigm-shift.md` §12, and `brain/index.md`;
  `git merge-base --is-ancestor 7a88ea9 main` exits 0.
- `02263f4`/`8cd6ad4` contain D1/D2/D3; both are ancestors of `main`.
- Root was clean at `7a88ea9`; no `round7-stage1-sweep-recovery-repair-1*` branch or
  worktree was left behind (`git branch --list` empty; `git worktree list | grep repair-1`
  no match).
- Stage 0's commit `e42f4d3` is on `main`; this stage builds on it with 0 derivations.

**Disposition:** Do not re-run R7-E (29,080,038 derivs) or D1/D2 (190,428 derivs). The
superseded `round7-stage1-sweep-recovery` order's stages 1–3 are merged/superseded and must
be skipped if re-dispatched. The repair order's stage 1 is recovered by commit-to-main;
stage 2 handoff closes the order.

**Prevention:** When a stage's deliverables are already on `main` and the root is clean,
record them and skip the merge pre-check. Never retry a 29M-derivation run solely because a
merge pre-check failed. The loop's merge check should treat an ancestor commit on `main` as
merged (`git merge-base --is-ancestor <commit> main` exit 0) instead of requiring a separate
worktree branch.

**Files changed:** `brain/learnings/noodle-recovery-postmortem.md` (this section),
`data/round7-paradigm-shift.md` §13.7, `todos.md` (#7 note; `#1` stays `[ ]`). No new
learning file, no `brain/index.md` entry, no secrets, no `analyze/out/`, no generated logs.