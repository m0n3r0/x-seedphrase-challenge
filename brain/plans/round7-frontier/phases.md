# Round 7 Frontier Plan — Phase Details

Companion to `brain/plans/round7-frontier/overview.md`. Six phases, one primary command each. Phases 1–2 cost zero derivations. Phases 3–5 are the only brute-force phases and are premise-gated. Phase 6 is record/commit.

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

## Phase 3 — Unclaimed L3: French / non-English BIP39 (real budget)

**Hypothesis.** `@inno_sol` wrote "use your humain brain!" — `humain` is the French spelling of "human". Either (A3a) the 12-word seed is a French BIP39 mnemonic, or (A3b) the seed is English and a French/non-English passphrase is required. R7-A A3 currently documents French but does not budget it; this phase gives it a real, bounded budget.

**Entry point / command (one).** New script contract, `analyze/round7_french_verify.py`:
```
python3 analyze/round7_french_verify.py --max-seconds 2400 --workers 10
```
Contract: load the `mnemonic` package French wordlist (verified 2048 words; `abaisser, abandon, abdiquer, ...`), build the A3a/A3b candidate sets below, run Tier A (3 primary paths, `passphrase=""`) then Tier 2 (42 modes on top 20k per set; 25 new non-English passphrases on top 20k English phrases), log per-slice raw/valid/unique/derivs/seconds/result, and stop on the first exact pubkey match. Exit 0 on completion/negative, 2 on premise failure, 4 on match.

**Candidate-set construction.**
- **A3a French mnemonics.** Use the 14-card corkboard pool (§4.2). Enumerate `C(14,12) = 91` drop-2 subsets. Translate each card to the closest French BIP39 word where one exists (`duck → canard`, `menu → menu`, `cactus → cactus`, etc.); where no translation is a French BIP39 word, the card is unpinned for that set. Take the top 3 sets by evidence (author-confirmed words, tag uniqueness, object co-occurrence). For each set with ≥11 pinned words, run 11! with `w1=canard` if `canard` is in the French list, else test both pinned and unpinned. For sets with fewer pinned words, use the 2048-word French list for the unknown slots on the top set only, capped at 2M phrases total. Do not invent translations that are not in the French BIP39 list.
- **A3b non-English passphrases.** Take the top ~20k stratified English R6 phrases (R6-A/E/B/C/D/G) and test new non-English/non-empty passphrases × 3 primary paths, including `humain`, `use your humain brain`, `utilise ton cerveau humain`, `bonjour humain`, `le mot secret`, `voici le mot de passe`, and any other short French string from the official tweets/video that is not in the R6 19-passphrase list. These are new `(phrase, passphrase, path)` triples.

**Hard budget.** A3a pinning ≤2M phrases / ≤300 s; A3a 3 pinned sets × 11! = 119.75M raw / 7.48M valid / 22.45M derivations / ≈1,100 s Tier A, plus Tier 2 42 modes on top 20k/set = 2.52M derivations / ≈41 s; A3b 20k × 25 passphrases × 3 paths = 1.5M derivations / ≈600 s. Total ≤2,400 s and ≤24M derivations on 10 cores. If the 11! portion exceeds 1,800 s, deschedule Tier 2 and keep the Tier A result.

**Verification.** Derive SLIP-0010 `m/44'/501'/0'/0'` (and `m/44'/501'/0'` where specified) and compare the pubkey to `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`. Only exact equality stops the work. Log the phrase/passphrase/path redacted (no secrets committed).

**Deschedule / stop.** If the French wordlist is unavailable or fewer than 11 anchors translate and the 2M-phrase cap is hit, deschedule A3a Tier 2 and record the negative; A3b continues independently. If a match occurs, stop all remaining phases and update `todos.md` `#1` only on exact equality. If the 2,400 s cap is reached, deschedule with partial coverage recorded; do not auto-expand to more sets.

**Record.** Log A3a/A3b slices, pinning evidence, and the exact new passphrase list (redacted if needed) in `review.md`.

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