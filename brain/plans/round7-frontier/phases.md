# Round 7 Frontier Plan — Phase Details

Companion to `brain/plans/round7-frontier/overview.md`. Six phases, one primary command each. Phases 1–3 cost zero derivations (Phase 3 is CLOSED). Only Phase 4 (L4) and Phase 6 (handoff) remain active in this pipeline; Phase 5 is gated/skipped.

**In-flight owner:** `round7-paradigm-shift-1-execute` @ `43738ce` owns R7-A..R7-E. This plan does not re-run them. If the in-flight order reports a match, stop everything. If it is descheduled/fails, Phase 1 escalates this plan into a full Round 7 attack on the unclaimed remainder.

**Unit of disjointness:** `(phrase, passphrase, path)`. Never repeat R6-A..R6-G, the R6 Tier-B1/B2 mode slices, the 19 R6 passphrases on Tier-B3, or the Stage-0 probes.

---

## Phase 1 — Review/record the in-flight R7 design and freeze the claim mapping

**Hypothesis.** The committed R7 design (`43738ce`, `data/round7-paradigm-shift.md`, families R7-A..R7-E) is executable and disjoint from R6, and its claim mapping is correct. The genuine gaps are: R7-D's budget arithmetic (3 × 11! is ~119.75M raw / ~7.48M valid / ~22.45M derivations, not the doc's "~30M raw / ~10M valid"), R7-A3 French being unbudgeted, the missing X reply-thread lead, and the un-costed 12! fallback (~73 min/set).

**Entry point / command (one).**
```
git -C /Users/user/m0n3r0/x-seedphrase-challenge show 43738ce:data/round7-paradigm-shift.md
```

**Candidate-set construction.** None — static review. Build the scope matrix from §2 of `overview.md`: L1 → R7-D, L2a → R7-D D1, L2b → R7-C C1, L2c → R7-C C2 + R7-D D2, L3 → R7-A A3 (unbudgeted), L4 → none. Record the R7-D budget correction and the Phase 3/4 gaps.

**Hard budget.** 0 derivations, ≤120 s.

**Verification.** Confirm `43738ce` exists on `main` and `round7-paradigm-shift-1-execute`; confirm the design doc defines R7-A..E with premise gates G1–G6; confirm every §6.3 lead has an owner or is explicitly marked unclaimed. Write findings to `brain/plans/round7-frontier/review.md`.

**Deschedule / stop.** Stop all if an exact match is reported. If the in-flight order is descheduled, failed, or its worktree/doc is absent, stop this review and escalate to a full Round 7 attack (re-plan, do not duplicate). If the design doc is missing or uncommitted, stop and hand off with the do-not-repeat list.

**Record.** Append the review findings and the corrected R7-D budget to `review.md`.

---

## Phase 2 — Combined-manifest capture-only preflight (0 PBKDF2/Ed25519)

**Hypothesis.** R6's 458,784 new 16-byte entropies were never persisted, so a combined manifest (prior 458,412 + R6 new 458,784 = 917,196 unique entropies) must be rebuilt capture-only before any R7 family. Without it, zero-repeat across Rounds 1–7 is not guaranteed.

**Entry point / command (one).** New script contract, `analyze/round7_preflight.py`:
```
python3 analyze/round7_preflight.py --capture-only --self-test --out analyze/out/r7/manifest.txt --max-seconds 120
```
Contract: import the R6-A..G family generators, iterate them with `tier_b_sink` only (no PBKDF2/Ed25519), write one 16-byte entropy (hex) per line, preload the 458,412 prior entropies, run the existing 42/42 self-test, run the equivalent count-only `--dry-run` cross-check internally, assert the expected baseline, print manifest size/time, and exit non-zero if the manifest is incomplete. Expected baseline: `raw=7,642,424 valid=477,151 tierA_unique=458,784 planned_derivs=4,924,128`.

**Candidate-set construction.** 16-byte BIP39 entropies from R6-A..G generators + the 458,412 prior preload (including 1,042 Stage-0 probe entropies). Capture-only means no phrase is derived; the manifest is a dedup/seen set, not a candidate list.

**Hard budget.** ≤120 s, 0 PBKDF2/Ed25519 derivations, ≤917,196 entropy records; dry-run cross-check ≤60 s.

**Verification.** Manifest line count = 917,196 ±0 (or a printed exact dedup count with explanation); self-test 42/42; zero intersection between the manifest and the first 10k R7 candidates per family; manifest size/time logged. If the capture-only generator is unavailable, fall back to the existing `--dry-run` counts plus the explicit do-not-repeat list, and record that the full manifest was not rebuilt.

**Deschedule / stop.** Stop and hand off if the manifest is incomplete (<917,196) or the self-test is not 42/42. Do not launch any R7 sweep without either a complete manifest or an explicitly accepted risk note. Deschedule Phase 2 only if the preflight script is intentionally deferred; never skip the self-test.

**Record.** Log manifest count, prior count, new count, self-test result, and the exact command in `overview.md`/`review.md`.

---

## Phase 3 — CLOSED: L3 French / non-English BIP39 (0-derivation no-op)

**Status: CLOSED / DO NOT RE-RUN.** Exhausted by `1-1-execute` (commit `6cd326b`; `data/round6-paradigm-shift.md` §6.4; `brain/learnings/seedphrase-challenge-round7.md` §5; raw log `analyze/out/r7_french.log`). This phase is a 0-derivation no-op: its original command `python3 analyze/round7_french_verify.py --max-seconds 2400 --workers 10` MUST NOT be executed.

**Verified negative.**
- **A3a (French mnemonic) — descheduled on premise failure:** French BIP39 list has 2,048 words, but only `globe` of the 11 exact corkboard anchors is present (`fruit`, `festival` from the synonym pool); `mix`, `hat`, `canard` and the shaker synonyms are absent. Independent check of all installed BIP39 language lists (`mnemonic` package): French 1/11 anchors, Spanish/Italian/Portuguese/Japanese/Korean/Chinese (simplified & traditional)/Czech/Russian/Turkish 0/11. No disjoint non-English mnemonic slice exists without inventing non-list words.
- **A3b (English seed + French passphrase) — full negative:** `20,000` English phrases × `25` French passphrases × `3` primary paths = `1,500,000` derivations, `40/40` batches, `447.0 s`, **0 exact matches** (`analyze/out/r7_french.log` line 6–7). Logged as a do-not-repeat bound in §6.4.

**Entry point / command (one).** None — verify the recorded negative instead:
```
git show 6cd326b:data/round6-paradigm-shift.md | sed -n '298,303p'
```

**Hard budget.** 0 derivations, ≤60 s. Any future L3 work needs a genuinely disjoint mechanism (e.g., a new passphrase source or a different language-premise artifact), not a re-run of A3a/A3b.

**Record.** Closeout recorded in `review.md` §3 and `brain/learnings/seedphrase-challenge-round7.md` §5; `todos.md` `#1` remains `[ ]` with no exact match anywhere (`found.txt` absent).

---

## Phase 4 — Unclaimed L4: X reply-thread / multi-word contextual clues

**Hypothesis.** Reply threads, quote context, or authenticated timeline access contain a multi-word clue or a BIP39 word not present in the four official tweets. Public `api.fxtwitter.com/.../replies` returned parent-only in R6 §1.2, so this lead needs authenticated read access or an alternative source; if neither exists, it is a recorded capability gap, not a failure.

**Entry point / command (one).** New script contract, `analyze/round7_replies_verify.py`:
```
python3 analyze/round7_replies_verify.py --max-seconds 900 --workers 10
```
Contract: attempt retrieval in order — `https://api.fxtwitter.com/inno_sol/status/2138698716211257439/replies`, syndication/HTML fallbacks, then a read-only X API v2 thread/recent query only if a read-only bearer token is present in the environment (never committed, never printed). Tokenize retrieved text, keep exact BIP39 English words (case-insensitive, strip punctuation), union with the 11 confirmed corkboard words, build 91 drop-2 subsets, and if ≥12 words are pinned run 11! on the top set; otherwise run a bounded `C(n,7)` × orders × 2048-completion sweep (≤2M phrases). Log retrieval URLs/HTTP/status, token counts, new BIP39 words, and slices. Exit 0 on completion/negative, 3 on no-auth/unavailable, 4 on match.

**Candidate-set construction.** Retrieved tokens filtered to the exact BIP39 English list; no words from unreliable OCR/VLM guesses. If a reply supplies 12 distinct words, pin the set and use 11! (with `w1=duck` if "start with the duck" is confirmed in the reply). If it supplies <12, use bounded combinations and 2048 completions on the highest-evidence set. Do not re-run R6-A orderings.

**Hard budget.** Retrieval/parsing ≤300 s; bounded sweep ≤600 s / ≤2M derivations; total ≤900 s. If no authenticated access and the replies endpoint is parent-only, 0 derivations and a recorded negative.

**Verification.** Same exact SLIP-0010 pubkey comparison to the target. Only exact equality stops the work.

**Deschedule / stop.** If no authenticated access and no new BIP39 word is found, deschedule Phase 4 and record the capability gap; do not purchase API access, create credentials, or commit tokens. If a match occurs, stop all. If the 900 s cap is reached, deschedule with partial coverage recorded.

**Record.** Log the exact retrieval endpoints/HTTP statuses, whether auth was available, new BIP39 words (if any), and the negative/result in `review.md`.

---

## Phase 5 — Conditional L1 fallback: 12! without the duck pin

**Hypothesis.** If the exact 12-word set is pinned but "start with the duck" does not reliably pin word 1 (it may name an object, a starting point in another order, or a different duck), the full 12! over the pinned set must be tested. This is a contingency, not a re-run of R7-D's 11!.

**Entry point / command (one).** New script contract, `analyze/round7_permute_verify.py`:
```
python3 analyze/round7_permute_verify.py --set top1 --pin none --max-seconds 7200 --workers 10
```
Contract: load the pinned 12-word set from R7-D2/top evidence, generate all 12! permutations when `--pin none` (or 11! when `--pin duck`), run Tier A (3 primary paths) and Tier 2 (42 modes on top 20k), log coverage/elapsed, and stop on the first exact match. Exit 0 on completion/negative, 2 on unpinned set, 4 on match.

**Candidate-set construction.** The exact 12-word set from the best-evidence pinning (R7-D2/top 3 sets). No duck pin: 12! = 479,001,600 raw / 29,937,600 checksum-valid / 89,812,800 derivations (3 primary paths) per set. If `--pin duck`, 11! = 39,916,800 / 2,494,800 / 7,484,400 per set. One set only per invocation.

**Hard budget.** ≤7,200 s and ≤90M derivations per set on 10 cores; 3,600 s covers ≈4.65M valid phrases (≈15.5% of 29.94M). Do not run a second set in the same phase without a new review/approval.

**Verification.** Exact SLIP-0010 pubkey equality to the target. Stop all on a match.

**Deschedule / stop.** Skip entirely if the exact 12-word set is not pinned (do not run 12! on an unpinned set). If a match occurs, stop all. If the 7,200 s cap is reached without a match, deschedule with partial coverage recorded; do not auto-expand to more sets or to 12! on a newly proposed set.

**Record.** Log the pinned set, pin mode, raw/valid/derivs/seconds, coverage fraction, and result in `review.md`.

---

## Phase 6 — Handoff, record, commit, and deschedule logic

**Hypothesis.** A later cook needs a clean, executable handoff: the in-flight R7-A..E status, the unclaimed phases, exact commands, budgets, and a record that never commits secrets.

**Entry point / command (one).**
```
git add brain/plans/round7-frontier brain/plans/index.md && git commit -m "docs(round7): plan unclaimed frontier and handoff to in-flight execute"
```
Before committing: `git status --short` and `git diff --check`; confirm only plan/index files are staged. After committing, emit `noodle event emit --session 1-0-task-20270101-071648-ed1816 stage_yield --payload '{"message":"Round 7 frontier plan delivered: review/record handoff for in-flight R7-A..E plus unclaimed French, X-reply, and 12! fallback phases"}'`.

**Candidate-set construction.** None.

**Hard budget.** 0 derivations, ≤300 s.

**Verification.** `git status --short` shows only `brain/plans/round7-frontier/*` and `brain/plans/index.md`; no `data/` or `analyze/` modifications; no `.env`, seeds, private keys, or keypair files; `git diff --check` clean; commit succeeds; `stage_yield` emitted. If the in-flight order reports an exact match, deschedule all remaining phases, update `todos.md` `#1` to `[x]` only with the verified pubkey equality, and record the evidence without secrets.

**Deschedule / stop.** Stop all if a match is reported. If the commit fails because of a dirty worktree or missing file, stop and resolve before retrying; never commit secrets or generated sweep outputs. If the in-flight order is descheduled/failed, escalate this plan to a full Round 7 attack and record the escalation in `review.md`.

**Record.** Append a result/state line to `overview.md` (phase status, in-flight commit, any match/negative, next owner) and commit only plan/index files.