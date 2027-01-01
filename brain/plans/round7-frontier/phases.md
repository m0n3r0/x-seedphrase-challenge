# Round 7 Frontier Plan — Phase Details

Companion to `brain/plans/round7-frontier/overview.md`. Six phases, **one primary command each**. Phases 1–3 cost zero new derivations. Phases 4–6 are the only brute-force phases and are premise-gated. No phase starts while concurrency is 4/4.

**In-flight owners (do not duplicate):** `round7-paradigm-shift-1-execute` owns R7-A..R7-E and hosts the active independent-review stage + pending record stage for backlog `#1`; `1-1-execute` owns the pinned-set 11! (`w1=duck`), French A3a/A3b, audio DTMF/Morse, and Hough graph slices. If either reports an exact match, stop everything. If both are descheduled/failed, Phase 1 escalates to a full attack re-plan without duplicating their logged bounds.

**Unit of disjointness:** `(phrase, passphrase, path)`. Never repeat R6-A..R6-G, the R6 Tier-B1/B2 mode slices, the 19 R6 passphrases on Tier-B3, or the logged R7/1-1-execute slices in `data/round6-paradigm-shift.md §6.4`.

---

## Phase 1 — Review/record in-flight R7-A..E and freeze the claim mapping

**Hypothesis.** The committed R7 design (`43738ce`, `data/round7-paradigm-shift.md`, families R7-A..R7-E) is executable and disjoint from R6, and its claim mapping is correct. The genuine gaps are: R7-D's budget arithmetic (3 × 11! is ~119.75M raw / ~7.48M valid / ~22.45M derivations, not the doc's "~30M raw / ~10M valid"), R7-A3 French being unbudgeted, the missing X reply-thread lead, and the un-costed 12! fallback.

**Entry point / command (one).**
```
git -C /Users/user/m0n3r0/x-seedphrase-challenge show 43738ce:data/round7-paradigm-shift.md
```

**Candidate-set construction.** None — static review. Build the scope matrix from §2 of `overview.md`: L1 → R7-D, L2a → R7-D D1, L2b → R7-C C1, L2c → R7-C C2 + R7-D D2, L3 → R7-A A3 (unbudgeted), L4 → none. Record the R7-D budget correction, the active `--family d --d-sets bubble` sweep, and the pending independent-review/record stages.

**Hard budget.** 0 derivations, ≤120 s.

**Verification.** Confirm `43738ce` exists on `main` and `round7-paradigm-shift-1-execute`; confirm the design doc defines R7-A..E with premise gates G1–G6; confirm every §6.3 lead has an owner or is explicitly marked unclaimed. Write findings to `brain/plans/round7-frontier/review.md`.

**Deschedule / stop.** Stop all if an exact match is reported. If the in-flight order is descheduled, failed, or its worktree/doc is absent, stop this review and escalate to a full Round 7 attack (re-plan, do not duplicate). If the design doc is missing or uncommitted, stop and hand off with the do-not-repeat list. Never kill or preempt the active independent-review/record stages.

**Record.** Append the review findings and the corrected R7-D budget to `review.md`.

---

## Phase 2 — Verify/record the combined `917,196` entropy manifest + 42/42 self-test

**Hypothesis.** R6's 458,784 new 16-byte entropies were never persisted, so a combined manifest (prior 458,412 + R6 new 458,784 = 917,196 unique entropies) must be verified before any new R7 family. Both in-flight orders already built it capture-only; this phase is a read-only preflight check, not a rebuild.

**Entry point / command (one).**
```
python3 analyze/round6_verify.py --dry-run --self-test
```

**Candidate-set construction.** 16-byte BIP39 entropies from R6-A..G generators + the 458,412 prior preload (including 1,042 Stage-0 probe entropies). Capture-only means no phrase is derived; the manifest is a dedup/seen set, not a candidate list. Expected baseline from in-flight logs: `raw=7,642,424 valid=477,151 tierA_unique=458,784 planned_derivs=4,924,128`, combined manifest `917,196`.

**Hard budget.** ≤120 s, 0 PBKDF2/Ed25519 derivations, ≤917,196 entropy records.

**Verification.** `--self-test` prints `42/42 distinct modes` and all §4.3 vectors; `--dry-run` prints the exact baseline above; confirm the `917,196` manifest line count from the in-flight preflight logs (`b_run.log`, `c_run.log`, `d_bubble.log`). If the capture-only generator is unavailable, fall back to the explicit do-not-repeat list and record that the manifest was not rebuilt.

**Deschedule / stop.** Stop and hand off if the dry-run baseline or 42/42 self-test fails. Do not launch any new R7 sweep without either a complete manifest or an explicitly accepted risk note. Deschedule Phase 2 only if the preflight script is intentionally deferred; never skip the self-test.

**Record.** Log manifest count, prior count, new count, self-test result, and the exact command in `overview.md`/`review.md`.

---

## Phase 3 — Review/record 1-1-execute frontier results and parked claims (pinned 11!, L3 French, audio, Hough)

**Hypothesis.** 1-1-execute's confirmed slices (`pineapple_fruit`, `shaker_mix` 11!, French A3a/A3b) are complete/negative as logged, so their `(phrase, passphrase, path)` space is do-not-repeat and L3 is descheduled on a premise failure. The independent audit (`3b308ee`, `data/round7-independent-review.md`) parks three claims (`sombrero_hat` 11!, "0 Morse", Hough counts) that must **not** be fenced off as complete; reviewing the record prevents accidental duplication and pins the remaining ambiguity.

**Entry point / command (one).**
```
git -C /Users/user/m0n3r0/x-seedphrase-challenge diff data/round6-paradigm-shift.md
```

**Candidate-set construction.** Recorded sets from `brain/learnings/seedphrase-challenge-round7.md` and `data/round6-paradigm-shift.md §6.4`:
- Pinned-set 11! with `w1=duck` on `{senior, trophy, duck, alien, horn, key, army, menu, cactus, skate, globe}` + one synonym resolving each non-BIP39 card: `pineapple_fruit` (`2,494,861` valid, `7,484,583` Tier-A + `780,000` Tier-B derivs, `623.9s`, no match), `shaker_mix` (`2,496,127` valid, `7,488,381` + `780,000`, `904.3s`, no match), `sombrero_hat` (active at review time).
- French A3a descheduled: only `globe` of the 11 anchors exists in the 2048-word French BIP39 list; `mix`, `hat`, `canard`, shaker synonyms absent. French A3b: top-20k R6 English phrases × 25 passphrase entries (24 distinct due to duplicate `"ton cerveau"`) × 3 primary paths = `1,500,000` derivs, `447.0s`, no match.
- **PARKED claims (do not fence off):** `sombrero_hat` 11! has only a header line in `analyze/out/r7_permute.log` and is still executing (PID 54640 plus duplicate PID 90368 appending to the same log — resolve the writer race first); "0 Morse" is a false negative because `round7_media_audio.py:125-127` computes run times from frame indices `start/sr`, `i/sr` at a 10 ms hop (`h=int(0.010*sr)`), compressing durations ~160×; the Hough counts (24/25/20 and 654/55/102/2/32) have no persisted script or structured artifact under `analyze/out/r7/`.

**Hard budget.** 0 new derivations, ≤180 s.

**Verification.** Confirm each confirmed slice's exact pubkey comparison returned 0 matches to `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`; check `analyze/out/r7/found.txt` does not exist. If a match is reported, stop all remaining phases immediately.

**Deschedule / stop.** Stop all on exact match. Deschedule L3 permanently on the recorded premise failure (do not repeat A3a or A3b). Leave the three parked claims unresolved until the pending record stage for backlog `#1` resolves them; do not duplicate `sombrero_hat` or claim the buggy Morse/Hough passes as negatives.

**Record.** Append the frozen do-not-repeat bounds and the L3 deschedule to `review.md`.

---

## Phase 4 — Unclaimed L2 remainder: corrected Morse + ASR speech transcript + card-level red-string graph

**Hypothesis.** DTMF is exhausted, but **Morse with corrected frame timing**, **speech content** (ASR), and **card-level red-string graph segmentation** are genuinely unsearched. The final-hint video's spoken/keyed audio or the exact graph walk over the 14 Polaroids may supply a BIP39 word or word order not recoverable from visual frames alone.

**Entry point / command (one).** New script contract, `analyze/round7_asr_graph.py`:
```
python3 analyze/round7_asr_graph.py --max-seconds 900 --workers 4
```

**Contract.** Check `ffprobe` for an audio stream on the re-fetched `final_hint_1080p.mp4` (59 s) and `hint1_1080p.wav` (9.06 s); re-run Morse with corrected hop timing (`i*h/sr`, `h=int(0.010*sr)`) instead of the buggy `start/sr`, `i/sr`, and persist the detector output under `analyze/out/r7/`. If `whisper`/`faster_whisper`/`Vosk` is installed, transcribe and filter exact BIP39 English words (case-insensitive, strip punctuation); otherwise emit an explicit dependency blocker and skip ASR (do not claim audio was analysed). For the graph, segment the 14 Polaroid cards in 1080p scene-2 frames, snap red-string endpoints to card centers, build the card-level adjacency graph, and enumerate Eulerian/DFS/shortest-path walks from the Duck card (tag 3); persist the script, node/edge counts, and walk list under `analyze/out/r7/`. Derive candidate 12-word orders from the 11 exact corkboard core + any new transcript/Morse BIP39 word + 2048-word completion on the unknown slot(s), dedup against the `917,196` manifest, and run Tier A (3 primary paths) + Tier 2 (42 modes on top 5k). Exit 0 on completion/negative, 2 on premise failure, 4 on match.

**Candidate-set construction.** Transcript words ∩ BIP39 English list; card-level graph walk orders over the 14-card pool (§5.2 of `overview.md`), using the 11-word exact core plus at most one 2048-word completion or one synonym resolution for `pineapple`/`sombrero`/`shaker`. Any phrase already in the manifest or in R6-A/R7-D/1-1-execute physical orders is dropped.

**Hard budget.** ≤900 s, ≤0.5M derivations on 4 workers; ASR ≤300 s, graph segmentation ≤300 s, verification ≤300 s.

**Verification.** Exact SLIP-0010 Ed25519 pubkey equality to `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV` on `m/44'/501'/0'/0'`, `m/44'/501'/0'`, `raw:seed[:32]` (Tier A) and 42 modes (Tier 2). Log `raw / valid / unique / derivations / seconds / result`.

**Deschedule / stop.** Deschedule the ASR sub-branch if no ASR engine is installed or no audio stream exists; deschedule the graph sub-branch if fewer than 10 card centers are segmentable; record the blocker and continue Phase 5. Stop all on exact match. Budget exhaustion deschedules the phase with partial coverage recorded; do not auto-expand.

**Record.** Log transcript/BIP39 hits, graph node/edge counts and walk orders, and the exact command in `review.md`.

---

## Phase 5 — Unclaimed L4: X reply-thread / multi-word contextual clues

**Hypothesis.** Reply threads, quote context, or authenticated timeline access contain a multi-word clue or a BIP39 word not present in the four official tweets. Public `api.fxtwitter.com/.../replies` returned parent-only in R6 §1.2, so this lead needs authenticated read access or an alternative source; if neither exists, it is a recorded capability gap, not a failure.

**Entry point / command (one).** New script contract, `analyze/round7_replies_verify.py`:
```
python3 analyze/round7_replies_verify.py --max-seconds 900 --workers 10
```

**Contract.** Attempt retrieval in order — `https://api.fxtwitter.com/inno_sol/status/2138698716211257439/replies`, syndication/HTML fallbacks, then a read-only X API v2 thread/recent query only if a read-only bearer token is present in the environment (never committed, never printed). Tokenize retrieved text, keep exact BIP39 English words (case-insensitive, strip punctuation), union with the 11 confirmed corkboard words, build 91 drop-2 subsets, and if ≥12 words are pinned run 11! on the top set; otherwise run a bounded `C(n,7)` × orders × 2048-completion sweep (≤2M phrases). Log retrieval URLs/HTTP/status, token counts, new BIP39 words, and slices. Exit 0 on completion/negative, 3 on no-auth/unavailable, 4 on match.

**Candidate-set construction.** Retrieved tokens filtered to the exact BIP39 English list; no words from unreliable OCR/VLM guesses. If a reply supplies 12 distinct words, pin the set and use 11! (with `w1=duck` only if "start with the duck" is confirmed in the reply). If it supplies <12, use bounded combinations and 2048 completions on the highest-evidence set. Do not re-run R6-A orderings.

**Hard budget.** Retrieval/parsing ≤300 s; bounded sweep ≤600 s / ≤2M derivations; total ≤900 s. If no authenticated access and the replies endpoint is parent-only, 0 derivations and a recorded negative.

**Verification.** Exact SLIP-0010 Ed25519 pubkey equality to the target; Tier A 3 primary paths + Tier 2 42 modes on top 5k. Only exact equality stops the work.

**Deschedule / stop.** If no authenticated access and no new BIP39 word is found, deschedule Phase 5 and record the capability gap; do not purchase API access, create credentials, or commit tokens. If a match occurs, stop all. If the 900 s cap is reached, deschedule with partial coverage recorded.

**Record.** Log the exact retrieval endpoints/HTTP statuses, whether auth was available, new BIP39 words (if any), and the negative/result in `review.md`.

---

## Phase 6 — Conditional L1 fallback: 12! without the duck pin + unpinned-set fallback

**Hypothesis.** If the exact 12-word set is pinned but "start with the duck" does not reliably pin word 1 (it may name an object, a starting point in another order, or a different duck), the full 12! over the pinned set must be tested. This is a contingency, not a re-run of R7-D's or 1-1-execute's 11! with `w1=duck`.

**Entry point / command (one).** Existing engine `analyze/round7_permute_verify.py`:
```
python3 analyze/round7_permute_verify.py --set top1 --pin none --max-seconds 7200 --workers 10
```

**Contract.** Load the pinned 12-word set from the best-evidence pinning (R7-D2 / Phase 4 / Phase 5), generate all 12! permutations when `--pin none` (or 11! when `--pin duck`), run Tier A (3 primary paths, every checksum-valid permutation) and Tier 2 (39 remaining modes on top 20k), log coverage/elapsed, and stop on the first exact match. Exit 0 on completion/negative, 2 on unpinned set, 4 on match. **Unpinned-set fallback:** if the exact 12-word set cannot be pinned, do not run 12!; instead run the bounded pinning sweep from `overview.md §5.5` (`C(14,12)=91` × up to 3 synonym resolutions × 2048 completions, Tier A only, ≤2M phrases / ≤300 s), promote any set reaching ≥11 pinned words to 11!, and otherwise record the ambiguous cards/slots and stop the permutation track.

**Candidate-set construction.** The exact 12-word set from the best-evidence pinning. No duck pin: `12! = 479,001,600` raw / `29,937,600` checksum-valid / `89,812,800` derivations (3 primary paths) per set. If `--pin duck`, `11! = 39,916,800` raw / `~2,494,800` valid / `~7,484,400` derivations per set. One set only per invocation.

**Hard budget.** ≤7,200 s and ≤90M derivations per set on 10 cores; 3,600 s covers ≈4.65M valid phrases (≈15.5% of 29.94M). Do not run a second set in the same phase without a new review/approval.

**Verification.** Exact SLIP-0010 Ed25519 pubkey equality to `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`. Stop all on a match.

**Deschedule / stop.** Skip entirely if the exact 12-word set is not pinned (do not run 12! on an unpinned set); execute the unpinned-set fallback instead. If a match occurs, stop all. If the 7,200 s cap is reached without a match, deschedule with partial coverage recorded; do not auto-expand to more sets or to 12! on a newly proposed set.

**Record.** Log the pinned set, pin mode, raw/valid/derivs/seconds, coverage fraction, and result in `review.md`.

---

## Omitted phase 7 (six-phase cap)
Record/commit and `stage_yield` are performed by this planning stage after committing the plan files, and by the in-flight execute order's pending record stage for backlog `#1`. Do not add a duplicate cook at 4/4 concurrency (cost-aware-delegation); one-order-per-plan and never-block-on-the-human keep the review gate intact.
