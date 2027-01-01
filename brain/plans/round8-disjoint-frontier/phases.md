# Round 8 Disjoint Frontier Plan — Phase Details

Companion to `brain/plans/round8-disjoint-frontier/overview.md`. Six phases, one primary command each. Phases 1–4 are evidence/pinning phases with hard derivation caps; Phase 5 is the only bulk brute-force phase and is strictly premise-gated; Phase 6 is record/commit.

**Unit of disjointness:** `(phrase, passphrase, path)`. Mechanisms must be disjoint from every do-not-repeat bound in `overview.md §2`; vocabulary sharing is allowed.
**Active claim:** `round8-asr-audio` owns ASR audio. Phase 4 integrates its report; no phase runs ASR or re-fetches media.
**Verification contract (every phase):** any candidate phrase emitted by a phase is checked by `analyze/verify.py` (or the bulk engine's exact SLIP-0010 Ed25519 derivation) against `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV` on `m/44'/501'/0'/0'`; equality of the 32-byte pubkey is the **only** success condition. A phase that emits no phrase performs 0 PBKDF2/Ed25519 derivations. No phase ever commits a phrase, key, or credential.

---

## Phase 1 — Baseline freeze, claim map, and premise gates

**Hypothesis.** The cumulative ≈69.8M negative derivations are complete and correctly recorded, the Round 7 frontier pipeline has no actionable phases, and `round8-asr-audio` owns the ASR modality; therefore a 0-derivation plan-first order is cheaper and safer than re-dispatching a generic execute sweep.

**Entry point / command (one).**
```
git -C /Users/user/m0n3r0/x-seedphrase-challenge log --oneline -5 cbc5255
```
Static reads (no fetches, no derivations): `brain/learnings/seedphrase-challenge-round7.md`, `data/round6-paradigm-shift.md §6.3–6.4`, `brain/plans/round7-frontier/overview.md`, and `todos.md`.

**Premise gate.** The review may proceed only if the cited records exist and agree: `ab3a392`, `43738ce`, `996c3f6`, `6cd326b`, `8fb3620`, `103cfa1`, and `cbc5255` are present; `brain/learnings/seedphrase-challenge-round7.md`, `data/round6-paradigm-shift.md §6.3–6.4`, and `brain/plans/round7-frontier/*` agree on the `43.5M` / `24,804,042` / `1,500,000` / `917,196` figures; and the Round 7 pipeline has no actionable phase (L3 closed, L4 descheduled, Phase 5 gated, Phase 6 done). If any record is missing, inconsistent, or a Round 7 phase is actionable, stop and re-baseline before planning; do not plan against a stale ledger.

**Candidate-set construction.** None — review only. Freeze the claim map: L3 closed, L4 descheduled, R7-A..E design-only, R7 3×11! + A3b exhausted, ASR owned by `round8-asr-audio`. Map the four candidate leads to Phases 2–5 and confirm the 917,196-entropy capture-only manifest path (`analyze/round7_permute_verify.py --capture-only`, `6cd326b`) for future zero-repeat dedup.

**Hard budget.** 0 derivations, ≤120 s.

**Exact SLIP-0010 verification.** No candidate phrase produced. Any externally reported match must still be re-verified with `analyze/verify.py` exact pubkey equality before `todos.md` `#1` changes.

**Deschedule / stop.** Stop all if an exact match is reported. If `round8-asr-audio` has already reported a match, stop and hand off to verification. If a do-not-repeat bound is found to be violated by a phase below, deschedule that phase before spending budget.

**Record.** Append the frozen claim map and active-order status to `review.md`.

---

## Phase 2 — Card-level red-string graph segmentation + multi-frame linking (lead 1; R7-D D1 scope)

**Hypothesis.** The exact 14-card walk/ordering of the Evidence Corkboard is encoded by red strings between Polaroid cards. Prior single-frame Hough (24 segments / 25 nodes / 20 odd-degree) and multi-frame accumulation (654 segments / 55 nodes / 102 edges / 2 components / 32 odd-degree) were not Eulerian because they linked raw line segments rather than card/pushpin endpoints. Card-level segmentation plus multi-frame endpoint linking can recover a consistent 14-card graph and an exact ordering.

**Premise gate (0 derivations, before any candidate build).** Using already-cached scene-2 frames only (`analyze/out/r7/`; **no media re-fetch**): (G1) segment ≥12 of 14 Polaroid card regions with stable identity across frames; (G2) attach ≥1 string endpoint to a card/pushpin region per frame and reproduce the same edge in ≥2 frames; (G3) produce a connected walk/path visiting ≥12 distinct cards. Fail any gate → deschedule, record negative.

**Entry point / command (one).** New script contract, `analyze/round8_redstring_graph.py` (evidence-only; 0 bulk derivations):
```
python3 analyze/round8_redstring_graph.py --frames analyze/out/r7/frames --min-cards 12 --max-seconds 600
```
Contract: detect 14 Polaroid cards via template/color/edge segmentation; map each red-string segment endpoint to its nearest card/pushpin centroid; accumulate edges across frames with a repeatability threshold; emit the graph adjacency, all Eulerian/DFS/Hamiltonian-path candidate card walks from the Duck card (tag 3) / highest-degree card, and the corresponding 11-word + 1-completion or 12-word phrase candidates; log frames, card count, edge count, degree histogram, walk count, elapsed. Exit 0 = completed/negative, 2 = premise failure, 4 = exact match.

**Candidate-set construction.** Only orderings implied by the recovered card walk(s), applied to the 14-card pool (`overview.md §3`): resolve the 3 non-BIP39 cards (`pineapple` 8, `sombrero` 10, `cocktail shaker` 7) and duplicate tags (`7`, `12`) according to walk endpoints, then emit 12-word sequences with ≤1 unknown slot completed over the 2048-word English list (no duck pin assumed unless the walk starts at the Duck card). Cap emitted phrases at ≤2,000. Disjoint from `R6-A`'s 12 `CORK_ORDERS`/rotations/swaps/completions and from the Hough line-segment pass: this uses card-identity graph walks, a new mechanism.

**Zero-repeat filter (mandatory before any exact check).** Load the 917,196-entropy capture-only manifest and drop every emitted phrase whose 16-byte entropy is already present; drop any candidate that reproduces an R6-A `CORK_ORDERS`/rotation/swap/completion slice verbatim (same 12-word phrase). Log the skipped count. Only unseen `(phrase, passphrase, path)` triples reach `analyze/verify.py`; a "new order" that regenerates a known phrase is not a new derivation and must not be counted as coverage.

**Hard budget.** ≤600 s, 0 bulk derivations, ≤2,000 exact SLIP-0010 checks (≤6,000 derivations on primary path), no media download.

**Exact SLIP-0010 verification.** For each emitted 12-word phrase, run `analyze/verify.py` on `m/44'/501'/0'/0'` (SLIP-0010 Ed25519) and compare the 32-byte pubkey to the target; exact equality only.

**Deschedule / stop.** Deschedule Phase 2 on premise failure (<12 cards segmented, no repeatable card-to-card edge, or no connected walk); record the exact card/edge counts and continue Phase 3. Stop all on an exact match. Budget exhaustion → deschedule with partial coverage; do not lower the repeatability threshold to force a walk.

**Record.** Log frame list, card/edge/degree counts, walk(s), raw/valid/unique/derivations/seconds/result in `review.md`.

---

## Phase 3 — Every-frame OCR on both official videos to pin the exact 12-word set (lead 2; R7-C C2 / R7-D D2)

**Hypothesis.** R6 audited video frames with VLM/quadrant crops only; no every-frame OCR pass has ever been run on either official video (`final_hint_1080p.mp4` 59.0 s, `hint1_1080p` 9.06 s). Exhaustive OCR variants may surface a BIP39 word, sticky-note text, or timestamp-specific label that pins the exact 12-word set (including the occluded tag 6 or the 5 missing badge slots).

**Premise gate (0 derivations).** Cached local video/frame files exist under `analyze/out/r7/` and at least one OCR engine (EasyOCR / Tesseract) is importable; **no media re-fetch**. If media is missing or no OCR engine is installed, deschedule with a recorded capability gap.

**Entry point / command (one).** New script contract, `analyze/round8_everyframe_ocr.py`:
```
python3 analyze/round8_everyframe_ocr.py --media analyze/out/r7 --fps 1 --max-seconds 900
```
Contract: sample every 1 s frame of both videos (≈68 frames) plus native-1080p keyframes; run EasyOCR + Tesseract with 2× upscale, grayscale/contrast, RGB/LAB channel split, rotations 0/90/180/270, and threshold variants; filter recognized tokens to the exact BIP39 English wordlist; log word/timestamp/confidence/engine/variant; emit newly confirmed words and a scored 12-word pin if ≥12 distinct words are independently evidenced. Exit 0 = completed/negative, 2 = premise failure, 4 = exact match.

**Candidate-set construction.** Only the exact BIP39 words observed with timestamp + confidence, unioned with the 11 exact corkboard core words (`overview.md §3`). If OCR yields ≥1 **new** BIP39 word not in the R6 vocabulary, build 11-known + new-word ordered candidates over ≤10 physical/graph orders (from Phase 2 if available) and ≤2048 completions for any remaining single unknown slot. If ≥12 distinct words are pinned, emit their orderings only under the Phase 5 gate (never a silent 11!/12! expansion). Cap emitted phrases at ≤20,000. Disjoint from R6's VLM quadrant audit and R7's DTMF/Morse/spectrogram pass: new modality and frame coverage.

**Zero-repeat filter (mandatory before any exact check).** Load the 917,196-entropy capture-only manifest and drop every emitted phrase whose entropy is already present; drop any slice that reproduces an R6-A `CORK_ORDERS`/2048-completion set verbatim, even if a new word appears elsewhere in the same batch. Log the skipped count. Only unseen `(phrase, passphrase, path)` triples enter the ≤200,000-derivation budget; a new word attached to an exhausted order is not new coverage for the exhausted portion.

**Hard budget.** ≤900 s OCR, ≤200,000 exact SLIP-0010 derivations on the bounded completion slice, no media download.

**Exact SLIP-0010 verification.** `analyze/verify.py` on `m/44'/501'/0'/0'` for each emitted candidate phrase; exact 32-byte pubkey equality only.

**Deschedule / stop.** Deschedule candidate expansion if OCR yields 0 new BIP39 words and no 12-word pin (record every OCR token/negative); do not spend the derivation budget on R6 vocabulary alone. Stop all on an exact match. Budget exhaustion → deschedule with partial frame coverage recorded; do not re-fetch media or widen orders.

**Record.** Log frame coverage, OCR tokens with timestamps/confidences, new BIP39 words, pin status, raw/valid/unique/derivations/seconds/result in `review.md`.

---

## Phase 4 — Integration of active `round8-asr-audio` findings (lead 4)

**Hypothesis.** The active `round8-asr-audio` order will report a transcript, audio-derived BIP39 word(s), or a spoken passphrase that can pin the exact 12-word set or supply a genuinely new `(phrase, passphrase, path)` triple. Integration is 0-duplication: this phase consumes that order's report and never runs ASR itself.

**Premise gate.** `round8-asr-audio` has reported a reproducible artifact (report path + engine/model + transcript or explicit negative) and the reported text contains ≥1 exact BIP39 English word or a passphrase string that is not in the R6 19-passphrase list **and** not in the 25 French A3b passphrases. If the order is still running, failed, or reports a negative with no new word/passphrase, park/deschedule this phase with a recorded integration gap.

**Entry point / command (one).** New script contract, `analyze/round8_integrate_asr.py`:
```
python3 analyze/round8_integrate_asr.py --report analyze/out/r8/asr_report.json --verify-exact
```
Contract: read the reported transcript/passphrase strings; tokenize and filter to the exact BIP39 English wordlist (case-insensitive, strip punctuation); diff against the 11-word corkboard core and the 917,196-entropy zero-repeat manifest; emit a 12-word pin when ≥12 distinct words are evidenced, or bounded 11-known + new-word completions (≤10 orders, ≤2048 completions) when 1 new word appears; if a new passphrase is reported, test it only on the highest-evidence ≤2,000 English phrases × 3 primary paths (new `(phrase, passphrase, path)` triples, disjoint from the 19 R6 passphrases and A3b's 25 French passphrases). Log report path, engine, word/passphrase counts, and verification counts. Exit 0 = completed/negative, 2 = no usable report, 4 = exact match.

**Candidate-set construction.** Strictly derived from the ASR report: exact BIP39 transcript words, new passphrase strings, and bounded completions only. No transcription, no audio reprocessing, no vocabulary invention, no repetition of the DTMF/Morse/spectrogram pass.

**Hard budget.** ≤300 s, ≤500,000 derivations (0 derivations if the ASR report is negative or yields no new word/passphrase).

**Exact SLIP-0010 verification.** `analyze/verify.py` on `m/44'/501'/0'/0'` (plus `m/44'/501'/0'` only if the ASR report explicitly specifies a non-default path); exact 32-byte pubkey equality only.

**Deschedule / stop.** Park/deschedule if the ASR order has not reported or reports no new word/passphrase; re-activate only on a new report. Stop all on an exact match. Budget exhaustion → deschedule with partial coverage; never infer words from untranscribed audio.

**Record.** Log the exact ASR report path, engine/model, new words/passphrases, and raw/valid/unique/derivations/seconds/result in `review.md`.

---

## Phase 5 — Conditional 12! without the duck pin on ONE pinned set (lead 3)

**Hypothesis.** If the exact 12-word set is pinned by Phase 2/3/4 evidence, but "start with the duck" does not reliably pin `w1=duck` (it may name a starting card in the graph, a different duck, or a narrative cue), then full 12! over that pinned set is the one remaining exhaustive ordering search. This is **not** a standalone re-run of the three exhausted 11! sweeps with `w1=duck`, but `--pin none` is a superset, not a disjoint search: for any set that is one of the three exhausted sets it re-derives that set's exhausted 11! slice (`w1=duck`, 1/12 of the run, 39,916,800 raw / 2,494,800 valid / 7,484,400 Tier-A derivations) and may re-cover the Tier B top-20k. The phase must report that overlap explicitly; it must not be presented as zero-overlap.

**Premise gates (all must pass; 0 derivations to check).**
- G1: **exact 12-word set pinned** — all 12 words individually confirmed by graph/OCR/ASR evidence (no synonym guess, no 2048 completion, no 14-choose-12 assumption).
- G2: **duck pin ambiguous or contradicted** — evidence does not establish `w1=duck`; or the set's 11! with `w1=duck` was already exhausted with 0 matches (in which case 12! with `--pin none` adds the 11 non-duck starting positions but re-derives the exhausted duck slice as 1/12 — a superset, not a new ordering set).
- G3: the pinned set is **not** one of the three 11!-exhausted sets with `w1=duck`, unless the operator explicitly records acceptance of the known 1/12 re-derivation. `--pin none` is a superset of `w1=duck`, so it is not disjoint from 11! by ordering set; if the set is exhausted and no explicit acceptance is recorded, skip Phase 5 and record the structural gap (the engine exposes only `--pin duck|none`, with no non-duck pin mode).
- G4: capture-only 917,196-entropy zero-repeat manifest available (`analyze/round7_permute_verify.py --capture-only`), and no competing ASR/analysis job consuming cores.

**Entry point / command (one).** Existing engine (`996c3f6`, available on `main`/`1-1-execute` branch; not in the `507cad1` worktree):
```
python3 analyze/round7_permute_verify.py --set <pinned_set> --pin none --max-seconds 7200 --workers 10
```
Contract: load the single pinned 12-word set; generate all 12! permutations; dedup against the 917,196-entropy manifest; Tier A (3 primary paths, `passphrase=""`) on every checksum-valid permutation; Tier B (39 remaining modes) on the top 20,000; log coverage/elapsed; stop on first exact match. Exit 0 = completed/negative, 2 = unpinned premise failure, 4 = exact match.

**Candidate-set construction.** One pinned 12-word set only. `12! = 479,001,600` raw / `29,937,600` checksum-valid / `89,812,800` Tier-A derivations (3 paths), plus `20,000 × 39 = 780,000` Tier-B derivations. At the measured `5,450` valid/s (R7 permute) ≈ `5,492 s` (≈92 min); at `6,807` valid/s (R6 Tier A) ≈ `4,397 s` (≈73 min). `passphrase=""` only; no passphrase expansion in this phase. If the pinned set is one of the three exhausted sets, log the already-covered slice (11! with `w1=duck`: `39,916,800` raw / `2,494,800` valid / `7,484,400` Tier-A derivations, plus that set's prior `780,000` Tier-B derivations on its top 20k if run) and report the result as 11/12 new orderings plus a disclosed 1/12 re-derivation — not as a clean 12! search.

**Hard budget.** ≤7,200 s and ≤90,592,800 derivations on 10 cores (89,812,800 Tier A + 780,000 Tier B), **one set only**. Never auto-expand to a second set, a passphrase, or a newly proposed set without a new review/approval.

**Exact SLIP-0010 verification.** The engine derives SLIP-0010 Ed25519 `m/44'/501'/0'/0'` (plus `m/44'/501'/0'` and `raw:seed[:32]` on Tier A) and compares the 32-byte pubkey to the target; exact equality only. `analyze/verify.py` re-verifies any reported match before `todos.md` `#1` is updated.

**Deschedule / stop.** Skip entirely if G1–G4 fail (especially if the exact 12-word set is unpinned — do not run 12! on an unpinned set); record which gate failed. Stop all on an exact match. Budget exhaustion → deschedule with exact coverage fraction recorded; do not auto-expand.

**Record.** Log the pinned-set label (redacted), gate results, pin mode, raw/valid/unique/derivations/seconds/coverage/result in `review.md`.

---

## Phase 6 — Record, commit, deschedule logic

**Hypothesis.** A later cook needs a clean, cost-capped handoff: evidence outputs, exact commands, budgets, gate results, and a verified no-secret commit.

**Entry point / command (one).**
```
git add brain/plans/round8-disjoint-frontier brain/plans/index.md && git commit -m "docs(round8): record disjoint frontier results and handoff"
```
Before committing: `git status --short` and `git diff --check`; confirm only plan/index files are staged.

**Premise gate.** The commit may proceed only if `git status --short` shows only `brain/plans/round8-disjoint-frontier/*` and `brain/plans/index.md`, `git diff --check` is clean, no secret/generated path is staged, and the active `round8-asr-audio` order has not been silently duplicated. Otherwise stop and resolve before retrying; never commit generated sweep outputs or credentials.

Then emit `noodle event emit --session 1-1-task-20270101-085030-e4f7ee stage_yield --payload '{"message":"Round 8 disjoint frontier plan reviewed; 12! overlap and budget arithmetic corrected; ASR integration pending active order"}'`. Review-stage commit message: `docs(round8): review disjoint frontier plan and correct 12! overlap/arithmetic` (the plan author's original handoff commit used `docs(round8): record disjoint frontier results and handoff`).

**Candidate-set construction.** None.

**Hard budget.** 0 derivations, ≤300 s.

**Exact SLIP-0010 verification.** No new candidates; if any phase above reported an exact match, re-verify with `analyze/verify.py` before marking `todos.md` `#1` `[x]`.

**Deschedule / stop.** Stop all if a match is reported. If the commit fails due to a dirty worktree or missing file, stop and resolve before retrying; never commit secrets, generated sweep outputs, `data/`, or `analyze/` artifacts. If `round8-asr-audio` reports findings after this commit, record the integration outcome in a follow-up plan/record commit without re-running ASR.

**Record.** Append final phase status, active-order integration state, and next owner to `overview.md`/`review.md`.
