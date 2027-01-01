# Round 8 Review Memo — Premise-Gated Disjoint Frontier

**Status:** planning-only review, pass `1-1-task`. 0 derivations, 0 brute force, 0 media re-fetch, 0 ASR, 0 OCR, no `sweep.sh` for this memo. Review findings F1–F4 are in §4b; the plan's false "12! is disjoint from 11!" claim is corrected and the 12!/exhausted-11! overlap is recorded as a structural gap rather than re-planned.
**Session:** plan authored under `1-0-task-20270101-084738-223b57`; reviewed in `1-1-task-20270101-085030-e4f7ee` (branch `1-1-task`, worktree `.worktrees/1-1-task`) · target `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV` · `todos.md` `#1` remains `[ ]`.
**Reviewed:** `brain/plans/round7-frontier/{overview,phases,review}.md`, `brain/learnings/seedphrase-challenge-round7.md`, `data/round6-paradigm-shift.md §6.3–6.4`, `data/round7-paradigm-shift.md`, `todos.md`, commit `cbc5255` (base of active `round8-asr-audio`).

---

## 1. Baseline verification and why this order is plan-first

| Commit | Fact verified |
|---|---|
| `ab3a392` | R6 Stage 1: `4,924,128` zero-repeat derivations, 42 modes, 19 passphrases, 0 matches; R1–R6 ≈ `43.5M` |
| `43738ce` | R7 design (R7-A..E, gates G1–G6, §5 Stage-1 plan) — **design-only**, no R7-A..E sweep scripts or results in that worktree |
| `996c3f6`, `6cd326b` | R7 `1-1-execute`: capture-only manifest `917,196` entropies; 3 pinned sets × 11! (`w1=duck`) + Tier B = `24,804,042` derivations, 0 matches; A3b French passphrases `1,500,000` derivations, 0 matches; audio DTMF/Morse negative; Hough red-string not Eulerian; L3 closed |
| `8fb3620`, `103cfa1`, `cbc5255` | L4 no-auth capability gap: `tweet.replies=136` is an `int`, parent-only payload, 6 endpoints tried, 0 tokens, 0 new BIP39 words, exit `3`, 0 derivations; Phase 6 handoff recorded |

Cumulative ≈`69.8M` distinct Solana derivations, 0 exact matches. The Round 7 frontier plan has **no actionable phases left**: L3 closed, L4 descheduled, Phase 5 gated/skipped, Phase 6 done. Dispatching a generic execute sweep would repeat exhausted bounds or collide with the active `round8-asr-audio` order. A 0-derivation plan-first order (cost-aware-delegation + subtract-before-you-add) is the correct next move.

**Claim lock:** `round8-asr-audio` owns the ASR audio modality; this plan only consumes its reported findings (Phase 4).

---

## 2. Four candidate leads — premise-gate evaluation

| Lead | Premise test | Verdict | Phase |
|---|---|---|---|
| **1. Card-level red-string graph segmentation + multi-frame linking (R7-D D1)** | Prior Hough line-segment approaches failed: 1 frame = 24 segments / 25 nodes / 20 odd-degree; 24-frame accumulation = 654 segments / 55 nodes / 102 edges / 2 components / 32 odd-degree. Cached scene-2 frames exist in `analyze/out/r7/`; card-level identity segmentation + multi-frame endpoint linking is a **new mechanism** (never run). Gate: ≥12/14 cards segment, repeatable card-to-card edges, connected walk. | **KEEP — evidence-gated** (not another Hough pass) | Phase 2, ≤600 s, 0 bulk derivations |
| **2. Every-frame OCR on both official videos (R7-C C2 / R7-D D2)** | R6 audited frames with VLM/quadrant crops only; R7-C C2 was designed but never executed. EasyOCR/Tesseract path exists. Gate: cached local media + importable OCR engine; expansion only on ≥1 new BIP39 word or exact 12-word pin. | **KEEP — evidence-gated** (no media re-fetch) | Phase 3, ≤900 s, ≤200k derivations |
| **3. Conditional 12! without duck pin on ONE pinned set** | Requires exact 12-word pin **and** ambiguous/contradicted duck pin. Current state: 12-word set is **unpinned** (only 11 exact corkboard words + 3 non-BIP39 substitutions), so the premise currently **fails**. 12! is disjoint from the 3 exhausted 11! sweeps (`--pin none` ≠ `w1=duck`), but must stay gated until Phase 2/3/4 pin the set. | **KEEP — strictly gated / skipped until pinned** | Phase 5, ≤7,200 s, ≤90M derivations, 1 set |
| **4. Integration of active `round8-asr-audio` findings** | ASR modality is owned by the active order; no report consumed yet. Gate: reproducible report with ≥1 exact BIP39 word or a new non-R6 passphrase. No ASR run here. | **KEEP — integration-only, pending report** | Phase 4, ≤300 s, ≤500k derivations (0 if negative) |

### Discarded leads (do not re-open)

- **L3 / non-English BIP39 mnemonics & French A3b passphrases:** CLOSED. A3a failed language-list-wide (1/11 anchors in French, 0/11 in every other installed list); A3b completed 1.5M derivations with 0 matches (`6cd326b`, `8fb3620`).
- **L4 / X reply threads:** DESCHEDULED on a recorded no-auth capability gap (`cbc5255`); no authenticated read-only X token exists. Re-open only if auth/new clue source appears — not part of Round 8.
- **3 pinned sets × 11! with `w1=duck`:** exhausted (`24,804,042` derivations, `data/round6-paradigm-shift.md §6.4`).
- **DTMF/Morse/spectrogram audio pass and single-/multi-frame Hough pass:** exhausted negatives, `§6.4`.
- **R6-A..G, 42 modes on their Tier-B1/B2 slices, 19 R6 passphrases on Tier-B3, Stage-0 probes, R1–R5 families:** do-not-repeat baseline.
- **Any 11!/12! on an unpinned set or wider 14-choose-12 Cartesian product:** duplicates `R6-A`; use `overview.md §5` unpinned-set fallback instead.

---

## 3. Disjointness audit by `(phrase, passphrase, path)`

| Prior / active work | Round 8 phase | Relation |
|---|---|---|
| R1–R6 families, 42 modes, 19 passphrases | Phases 2–5 | New card-identity graph walks, every-frame OCR pinning, ASR-derived evidence, and 12! `--pin none`; shared 42-mode/3-path infrastructure only, never the same `(phrase, passphrase, path)` triple |
| 3 pinned sets × 11! `w1=duck` (`fruit`, `mix`, `hat`) | Phase 5 | 12! `--pin none` includes all 12! orderings, so it is a superset of the exhausted 11! slices: on one of these three sets it re-derives the `w1=duck` 1/12 (39,916,800 raw / 2,494,800 valid / 7,484,400 Tier-A) and may re-cover that set's Tier B top 20k. It is gated on an exact pin from new evidence and explicit acceptance on an exhausted set; the phase reports the overlap, not a zero-overlap claim |
| 1-frame / multi-frame Hough line segments | Phase 2 | Card-level segmentation + multi-frame card-endpoint linking, not line-segment snapping |
| VLM quadrant frame audit | Phase 3 | Every-frame multi-engine OCR over 68 frames + variants, not VLM visual review |
| DTMF/Morse/spectrogram pass | Phase 4 | Consumes `round8-asr-audio` transcript report only; 0 audio processing |
| French A3b (25 passphrases × 20k phrases) | Phase 4 | Only non-R6, non-A3b passphrase strings reported by ASR on ≤2k highest-evidence phrases |
| No-auth X reply probe | none | Descheduled; not re-run |

**Zero-repeat guard:** any emitting phase (2–5) loads the capture-only `917,196`-entropy manifest (`458,412` prior incl. 1,042 Stage-0 + `458,784` R6-A..G new) via `analyze/round7_permute_verify.py --capture-only` before deriving; Phases 2–3 additionally drop any R6-A `CORK_ORDERS`/rotation/swap/completion slice reproduced verbatim. Every phase logs `raw / checksum-valid / unique / derivations / seconds / result`.

---

## 4. Arithmetic correction and throughput note

`data/round7-paradigm-shift.md §3 R7-D` understated 3 × 11! as "~30M raw, ~10M valid, ~30–40 min"; actual is `119,750,400` raw / `7,488,014` valid / `7,487,000` unique / `24,804,042` derivations (`6cd326b`). Throughput measured on that run ≈`5,450` valid phrases/s on 10 cores (vs R6 Tier A `6,807` valid/s). Therefore:

- `12! = 479,001,600` raw / `29,937,600` valid / `89,812,800` Tier-A derivations (3 paths) + `780,000` Tier-B derivations.
- Wall clock ≈`5,492 s` (≈92 min) at `5,450` valid/s, ≈`4,397 s` (≈73 min) at `6,807` valid/s. The `7,200 s` cap covers one full set under either rate; `3,600 s` covers ≈`19.6M–24.5M` valid phrases (≈65.5–81.9% of 29,937,600), not ≈15.5–16.4%. One set only per invocation.

## 4b. Review findings — `1-1-task` (this pass)

Review scope: static read of `overview.md`, `phases.md`, this memo, `brain/plans/index.md`, `data/round6-paradigm-shift.md §6.3–6.4`, `brain/learnings/seedphrase-challenge-round7.md`, and `brain/plans/round7-frontier/*`. No derivations, sweeps, media re-fetch, ASR, OCR, or `sweep.sh`.

**(a) Do-not-repeat overlap — no actionable overlap; two enforcement gaps found and fixed.**
The plan does not re-run R1–R6 families, the 42-mode Tier-B1/B2 slices, the 19 R6 passphrases on Tier-B3, the two Stage-0 probes, the three pinned-set 11! with `w1=duck`, A3b's 25-passphrase slice, the DTMF/Morse/spectrogram pass, either Hough pass, or the no-auth X probe. Gaps fixed in place:
- Phases 2 and 3 asserted disjointness from R6-A but did not say how. Both now carry a mandatory zero-repeat filter: drop any phrase in the 917,196-entropy capture-only manifest and drop any slice reproducing an R6-A `CORK_ORDERS`/rotation/swap/completion set verbatim, before any exact check, logging skipped counts.
- Phase 4's premise gate now excludes the 25 French A3b passphrases, not only the 19 R6 ones, so a passphrase already covered by A3b cannot slip into the ≤2,000-phrase slice.

**Known structural overlap (recorded, not re-planned).** Phase 5's `--pin none` is a superset of the exhausted `w1=duck` 11!, not disjoint from it. On one of the three exhausted sets it re-derives that set's 11! slice (1/12: 39,916,800 raw / 2,494,800 valid / 7,484,400 Tier-A) and may re-cover that set's Tier B top 20k. `data/round6-paradigm-shift.md §6.4` itself treats `--pin none` (12!) as a different search rather than a repeat, so the phase is allowed; what was wrong was calling it *disjoint*. The plan now reports the overlap, requires explicit acceptance on an exhausted set, and does not claim zero-overlap. `analyze/round7_permute_verify.py` exposes only `--pin duck|none`, so a strictly disjoint non-duck search would need a new engine mode (out of scope for this review).

**(b) Active `round8-asr-audio` — no duplication.** The plan runs no ASR and no media re-fetch. Phase 3 uses cached `analyze/out/r7` media only; Phase 4 consumes the order's report and never transcodes or re-transcribes. The active order's worktree `@ cbc5255` has no execution commits yet, so there is no report to duplicate; Phase 4 stays parked until a report exists.

**(c) Phase contract — all six phases now have one command, hard budget, premise gate, exact SLIP-0010 `m/44'/501'/0'/0'` verification, and a deschedule/stop rule.** Phases 1 and 6 initially lacked an explicit premise gate; both were added. Phase 1 is review-only (no candidate phrase; any external match is still re-verified) and Phase 6 is record/commit (no new candidates), so their "no candidate phrase" verification entries are correct.

**(d) Gated 12! — one set only, never on an unpinned set.** G1 requires all 12 words individually confirmed with no synonym guess, 2048 completion, or 14-choose-12 assumption; the deschedule rule says to skip if G1–G4 fail and "do not run 12! on an unpinned set". The only correction is the overlap disclosure in (a), not a change to the one-set/unpinned gate.

**(e) Git.** At the start of this review, `git status --short` was clean at `c7cdccd` and the diff was empty. This commit touches only `brain/plans/round8-disjoint-frontier/{overview,phases,review}.md`; no `data/`, `analyze/`, secrets, or generated outputs. `git diff --check` is clean (verified at commit time).

### Findings recorded (structural — no re-planning)

- **F1 — 12! vs exhausted 11! overlap.** `--pin none` re-derives the exhausted `w1=duck` slice as 1/12 on any of the three sets. Future order: run 12! only on a pinned set that is not one of the three exhausted sets, or add a non-duck pin mode to `analyze/round7_permute_verify.py`; until then require explicit acceptance on an exhausted set and record the overlap fraction.
- **F2 — 3,600 s coverage arithmetic.** The plan claimed ≈4.65M–4.90M valid phrases (15.5–16.4%); at the stated rates it is ≈19.6M–24.5M (65.5–81.9%). Corrected in `overview.md §4` and this memo §4.
- **F3 — Phase 5 budget below the phase total.** Hard budget said ≤90,000,000; the phase total is 90,592,800 (89,812,800 + 780,000). Corrected to ≤90,592,800 in `phases.md` and `overview.md §6`.
- **F4 — unpinned fallback threshold.** `overview.md §5` step 2 said "≥11 pinned words", but 11!/12! operate on 12 words. Corrected to 12 pinned words (11 + one resolved synonym/duplicate-tag 12th), with exhausted sets requiring explicit acceptance instead of a silent 12!.

---

## 5. Stop / deschedule matrix

| Result | Action |
|---|---|
| Exact pubkey match (SLIP-0010 `m/44'/501'/0'/0'` equality to target) | Stop all remaining phases; re-verify with `analyze/verify.py`; record redacted evidence; update `todos.md` `#1` to `[x]` **only then**; commit no secrets |
| Premise failure (G1–G3 Phase 2, missing local media/OCR Phase 3, no ASR report/new word Phase 4, unpinned set or duck pin solid Phase 5) | Deschedule that phase only; record the exact negative/gate; continue disjoint phases |
| Budget cap reached without match | Deschedule that phase with partial coverage and exact counts; do not auto-expand search space |
| `round8-asr-audio` reports findings | Activate Phase 4 with its report path; do not run ASR; if it reports a match, stop all |
| Exact 12-word pin obtained | Re-evaluate Phase 5 gates; do not auto-launch 12! without the ambiguous-duck-pin gate |
| Dirty worktree / missing plan file / secret detected | Stop; resolve before committing; never commit seeds, keys, keypairs, `.env`, or credentials |

---

## 6. Recommended sequencing

1. Phase 1 review/record (this memo) — 0 derivations.
2. Phase 2 card-level red-string graph (0 bulk derivations) and Phase 3 every-frame OCR (≤200k derivations) — evidence/pinning first; run sequentially if cores are shared with `round8-asr-audio`.
3. Phase 4 ASR integration — activate when `round8-asr-audio` reports; otherwise park.
4. Unpinned-set fallback (`overview.md §5`) if Phases 2–4 fail to pin 12 words; do not start Phase 5.
5. Phase 5 conditional 12! — only if G1–G4 pass; one set, ≤7,200 s, ≤90,592,800 derivations; on an exhausted set only with explicit acceptance of the disclosed 1/12 re-derivation.
6. Phase 6 record/commit — only plan/index files; emit `stage_yield` for session `1-1-task-20270101-085030-e4f7ee` (the plan author's original handoff used `1-0-task-20270101-084738-223b57`).

---

## 7. Acceptance

- [x] Four candidate leads evaluated with premise gates; closed/overlapping leads discarded.
- [x] Six phases max, each with hypothesis, one command, premise gate, candidate-set construction, hard budget, exact SLIP-0010 verification, and deschedule/stop rule (premise gates added to Phases 1 and 6 in this review).
- [x] Do-not-repeat bounds, 14-card pool, 7-badge set, 11!/12! arithmetic, unpinned-set fallback, and the zero-repeat filter recorded in `overview.md`/`phases.md`.
- [x] Review findings F1–F4 recorded in §4b; the 12!/exhausted-11! overlap is disclosed as a structural gap, not re-planned or silently expanded.
- [x] Handoff card with exact paths, commits, verifier CLI, forbidden actions in `overview.md §7`.
- [x] Only `brain/plans/round8-disjoint-frontier/*` and `brain/plans/index.md` committed; no `data/`, `analyze/`, or secrets; `git diff --check` clean.
- [x] Review-stage commit `docs(round8): review disjoint frontier plan and correct 12! overlap/arithmetic` and `stage_yield` emitted for session `1-1-task-20270101-085030-e4f7ee`.

---

## 8. Round 8 Phase 2 execution — card-level red-string graph (order `round8-disjoint-frontier-execution-0-execute`, session `round8-disjoint-frontier-execution-0-execute-20270101-090148-d19da2`)

**Status:** COMPLETED / NEGATIVE — exit 0, 0 exact matches. 23.7 s wall, 82 exact SLIP-0010 checks (82 derivations on the primary path), 0 bulk PBKDF2/Ed25519 derivations, no OCR, no ASR, no media re-fetch, no `sweep.sh`. Worktree branch `round8-disjoint-frontier-execution-0-execute`; committed script + this record only.

**Precondition / duplication check (0 derivations).** No already-consistent 14-card graph/walk exists in the recovery order's records. `brain/plans/round7-frontier/*`, `data/round7-paradigm-shift.md §6.3–6.4`, and `brain/learnings/seedphrase-challenge-round7.md §4` record the Hough result as a negative (1 frame: 24 segments / 25 nodes / 20 odd-degree; 24 frames: 654 segments / 55 nodes / 102 edges / 2 components / 32 odd-degree), explicitly **not Eulerian** and no walk artifact. The 14-card card-level graph was therefore never derived; segmentation ran rather than skipping at 0 derivations.

**Command (exact).**
```
python3 analyze/round8_redstring_graph.py \
  --frames analyze/out/r7/frames --min-cards 12 --max-seconds 600 --workers 10
```
Frames used: the 24 cached scene-2 PNGs `s2_01.png`..`s2_24.png` only (no media download; scene 2 only, not full coverage).

**Observed evidence (logged in `analyze/out/r8/redstring_graph.json`, gitignored).**

| Metric | Value |
|---|---:|
| Frames | 24 |
| Cards expected / atlas | 14 / 14 (2x7 grid from `s2_01.png`) |
| Stable cards (>=4 frames) | 13 (`C08` unstable, presence 2) |
| Detections per frame (min / max) | 1 / 14 |
| Unique red-string edges | 31 |
| Repeatable edges (>=2 frames) | 25 |
| Self-loops / dangling endpoints | 240 / 1065 |
| Graph nodes | 12 |
| Degree histogram | deg 1×1, 2×1, 3×1, 4×4, 5×4, 8×1 |
| Components / largest | 1 / 12 |
| G1 (>=12/14 stable cards) | PASS |
| G2 (>=1 repeatable edge across >=2 frames) | PASS |
| G3 (connected walk >=12 cards) | PASS |
| Walks | C03 duck-pinned: 6 Hamiltonian + 2,000 DFS; C12 no-duck-pin: 5 Hamiltonian + 2,000 DFS; 4,002 unique (11 full / 3,991 partial); Eulerian 0 (>2 odd) |
| Zero-repeat manifest | 917,196 unique 16-byte entropies (preload 9.2 s + capture 12.4 s; R6 capture raw 7,642,424 / valid 477,151 / new 458,784) |
| Candidates raw / checksum-valid | 2,978 / 161 |
| Zero-repeat duplicates / exhausted duck-first | 0 / 79 |
| Unique candidates | 82 |
| Provenance (generated / unique) | C03 duck-pinned 79 / 0; C12 no-duck-pin 82 / 82 |
| Exact checks / derivations | 82 / 82 (via `analyze/verify.py` CLI, `m/44'/501'/0'/0'`) |
| Exact matches | 0 |
| Result / seconds | `completed_negative` / 23.7 s |

**Card/position note.** `C01` (senior) is stable across 20 frames but is incident to no repeatable red-string edge, so it is the single unknown position; the 12-word construction inserts `senior` at 11 positions for duck-pinned walks and 12 positions for no-duck-pin walks. `C08` (cocktail shaker) is unstable (2 frames) and is not needed because the graph supplies `C09` (pineapple->fruit) and `C11` (sombrero->hat) as the non-BIP39 slot. The 12 graph nodes are `C02,C03,C04,C05,C06,C07,C09,C10,C11,C12,C13,C14`.

**Interpretation / disjointness.** All 79 duck-pinned candidates were permutations of the three R7-exhausted 11! sets (`pineapple_fruit`, `shaker_mix`, `sombrero_hat`) with `w1=duck`; they were dropped by the mandatory exhausted-duck filter, not re-derived. The 82 unique candidates are non-duck-first orderings implied by highest-degree `C12` walks (10 core + one of `C09`/`C11` + inserted `C01`); they are absent from the 917,196-entropy manifest and from the exhausted duck-first 11! slices. All 82 were checked exactly; 0 matched. This is new `(phrase, passphrase, path)` coverage from a card-identity graph mechanism, not a Hough or R6-A repeat.

**Handoff / artifact.** The artifact is `analyze/out/r8/redstring_graph.json` (gitignored; no `found.txt`). The recovery order's R7-D1 stage, if it runs afterwards, MUST consume this artifact (frames, 14-card atlas, 25 repeatable edges, 12-node adjacency, walks, candidate provenance) and must NOT re-derive the graph or re-run the Hough pass. If the artifact is absent, re-run the exact command above (23.7 s) before any graph-based candidate work. `todos.md` `#1` remains `[ ]`: 0 exact pubkey matches.

**Exit-code contract.** 0 = completed/negative or budget-exhausted partial; 2 = premise failure (G1/G2/G3) or fatal input/dependency error; 4 = exact match (phrase written to gitignored `analyze/out/r8/found.txt`, never committed).

---

## 9. Gating review (backlog item 10) — independent go/no-go for the gated 12!

**Status:** provisional **NO-GO for 12!** as of 2027-01-01 (JST). This review runs 0 derivations: no 12!, no 11!, no 14-choose-12 Cartesian product, no OCR/ASR re-run, no media re-fetch, no `sweep.sh`. It is an independent read of `brain/plans/round8-disjoint-frontier/{overview,phases}.md` and the complete ASR evidence before any dispatch; it does not execute Phase 5.

**Prerequisite check (0 derivations).** `round8-disjoint-frontier-execution` stage 1 — every-frame OCR — is still in flight: `python3 analyze/round8_everyframe_ocr.py --media analyze/out/r7 --fps 1 --max-seconds 900`, PID 2221 at review time, elapsed ~1 min, ~28% CPU. It was not stopped, and no partial OCR output was read or consumed; the pin record must be built only from that order's completed/filtered output. Active claims: `round8-asr-audio` owns ASR; `round7-stage1-sweep-recovery` stage 2 owns R7-E. Backlog dispositions: item 6 in-flight (OCR), item 7 queued (R7-E), item 8 deferred (manifest-preflight overlap), item 9 loop infrastructure (not agent work). `todos.md` `#1` remains `[ ]`.

### ASR evidence review (complete, 0 matches)

Two independent executions of the active ASR order, both negative and both capability gaps:

| Execution | New hallucinated BIP39 tokens | Derivations | Seconds | Result |
|---|---|---:|---:|---|
| `round8-asr-audio-0-execute` | `boring, game, have, this, water, what, you` (7) | 803,000 | 416.7 | 0 matches |
| `round8-asr-audio-1-execute` | `next, video, water, you` (4) | 42,255 | 20.3 | 0 matches |

- **No intelligible speech.** Both videos carry music/SFX; forced-English runs repeat one hallucinated sentence every 2 s with identical `avg_logprob`/`no_speech_prob` — the textbook Whisper music-hallucination class, not spoken content. The union of both samples is 9 tokens, every one an artifact; no genuine transcript-derived BIP39 word exists in either run.
- The two runs share `water`/`you`; quote each run's own count rather than summing as if the expansion sets were disjoint.
- **Do-not-repeat:** do not re-run faster-whisper `base`/`small` on the two 16 kHz WAVs or either expansion. The union of 9 tokens is the exhausted ASR vocabulary; a re-run needs new audio, a different engine/model family, or a new modality.
- **Gating consequence:** ASR contributes zero usable words. The GO pin must be carried by OCR/reply/author evidence; the ASR integration must be recorded as a confirmed negative, not as a candidate source.

### (a) Exact GO criteria for 12!

12! may dispatch only when ALL of the following hold, on ONE pinned set:

1. **Exact 12-word pin.** All 12 words individually confirmed. The admissible pin shape is the 11 exact corkboard core words (`senior, trophy, duck, alien, horn, key, army, menu, cactus, skate, globe`) plus a 12th word resolved by independent evidence. No synonym guess, no duplicate-tag guess (`7`: army/cocktail shaker; `12`: skate/globe), no 14-choose-12 assumption.
2. **No completion standing in for a word.** A 2048 completion is not a pin. It is the bounded pinning sweep only (11 known + one unresolved slot, ≤2048 completions, ≤2M phrases, ≤300 s, Tier A only); it can surface a 12th word, but it promotes to GO only when that 12th word itself carries independent evidence (OCR timestamp/confidence, ASR transcript segment, reply text, or author confirmation). A set pinned only by a completion does not qualify.
3. **One set only.** A single pinned 12-word set per invocation; never auto-expand to a second set, a passphrase, or a newly proposed set without a new review.
4. **Never on an unpinned set.** If G1 fails, skip 12! and record the structural gap; the unpinned fallback is `overview.md §5` (bounded pinning sweep), not a 12! expansion.
5. **G2 (duck pin ambiguous/contradicted) must also hold.** 12! is the remaining ordering search only if "start with the duck" does not reliably pin `w1=duck`. If the duck pin is solid, the correct search is 11! with `w1=duck` on a non-exhausted pinned set, not 12!.
6. **G3/G4** as in `phases.md` Phase 5: not one of the three 11!-exhausted sets unless explicit acceptance is recorded; capture-only 917,196-entropy manifest available; no competing ASR/analysis job consuming cores.

### (b) F1 disclosure — the 12!/exhausted-11! overlap

`12! --pin none` is a superset, not a disjoint search. On any of the three 11!-exhausted sets (`pineapple_fruit`, `shaker_mix`, `sombrero_hat`) it re-derives that set's exhausted `w1=duck` slice as exactly 1/12:

- raw 39,916,800 (= 11!), checksum-valid 2,494,800, Tier-A 7,484,400 (= 3 × 2,494,800);
- plus up to 780,000 Tier-B derivations if the 12! top-20k slice covers that set's prior Tier-B top 20k (each prior run used 780,000/set);
- disclosed re-derivation is therefore 7,484,400 of 90,592,800 Tier-A+B (8.26%) before any Tier-B re-cover; report the overlap fraction per run.

**Acceptance rule:** explicit acceptance is required **only** for an exhausted set. Otherwise dispatch 12! only on a pinned set that is not one of the three exhausted sets, or add a non-duck pin mode to `analyze/round7_permute_verify.py` (the engine exposes only `--pin duck|none`). On an exhausted set without recorded explicit acceptance, skip Phase 5 and record the structural gap — do not run 12! silently and do not present it as zero-overlap.

### (c) Budget and verification contract

- **One set:** ≤7,200 s and ≤90,592,800 derivations = 89,812,800 Tier-A (12! raw 479,001,600 / 16 checksum-valid 29,937,600 × 3 primary paths) + 780,000 Tier-B (20,000 × 39 modes).
- **Exact equality only:** success is exact 32-byte SLIP-0010 Ed25519 `m/44'/501'/0'/0'` pubkey equality to `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV` (Tier A additionally includes `m/44'/501'/0'` and `raw:seed[:32]`, already inside the 89,812,800 count). No partial, visual, phonetic, OCR, or probabilistic match counts. `analyze/verify.py` re-verifies any reported match before `todos.md` `#1` changes.
- **Stop everything on a match** (exit 4): re-verify, record redacted evidence, commit no secrets. Budget exhaustion → deschedule with the exact coverage fraction; no auto-expand.
- At the measured rates (5,450 valid/s R7 permute; 6,807 valid/s R6 Tier A) the full set is ≈5,492 s / ≈4,397 s, so 7,200 s covers one set under either rate; 3,600 s covers ≈19.6M–24.5M valid phrases (65.5–81.9% of 29,937,600). The 7,200 s cap must not be silently extended.

### (d) Provisional verdict and the single GO condition

**Verdict: NO-GO for 12! now.** The 12-word set is unpinned (11 exact core words plus 3 non-BIP39 cards; only synonym-resolved 11! sets exist) and stage 1 OCR is still in flight. No 12! dispatch, no unpinned 11!/12!, no second set.

**Single condition that flips it to GO:** an exact 12-word pin from the OCR/ASR/reply integration — all 12 words independently evidenced, with the 12th resolved by evidence rather than a 2048 completion, and the duck-pin ambiguity gate (G2) satisfied. Because ASR contributes zero usable words (all 9 tokens hallucinated), the pin must be carried by OCR/reply/author evidence; the ASR integration must be recorded as a confirmed negative.

**Record that must exist first:** a written pin record in `brain/plans/round8-disjoint-frontier/review.md` (or the producing order's record) containing, before any 12! dispatch:

- the exact 12 words and a set label;
- per-word evidence: source (OCR/ASR/reply/author), location/timestamp or quote, confidence/token value, and confirmation that each of the 11 core words matches the exact board text;
- how the 12th was resolved, and an explicit statement that no word is a synonym, duplicate-tag, or 2048-completion guess;
- the duck-pin evidence: why "start with the duck" does/doesn't pin `w1=duck` (G2), and whether the set is one of the three 11!-exhausted sets;
- confirmation that the 917,196-entropy manifest is loaded and the zero-repeat filter will run;
- the producing order/session and timestamp.

Until that record exists, 12! stays NO-GO. If the pin arrives with a solid duck pin, the correct next search is 11! on a non-exhausted pinned set, not 12!.

### (e) Non-actions

- No 12!, no 11!, no 14-choose-12 Cartesian product, no sweep on an unpinned set.
- No OCR/ASR re-run and no consumption of partial OCR output (stage 1 in flight, PID 2221); no media re-fetch.
- No edit to `analyze/round7_permute_verify.py` or the 917,196-entropy manifest — both are in use by the active recovery sweep; a non-duck pin mode would be a separate reviewed change, not a side edit.
- No secrets, seed phrases, private keys, keypair files, `analyze/out/`, `data/`, or `sweep.sh` in any commit.
- Only `brain/plans/round8-disjoint-frontier/review.md` (and, if needed, `brain/plans/index.md`) changes in this review.

### Backlog dispositions (no dispatch)

- Item 5 (gated 12!): blocked by this review — no pin; remains `[ ]` until the pin record exists and G1–G4 pass.
- Item 6 (OCR/ASR/reply → pinned set): in-flight, stage 1 OCR claimed by `round8-disjoint-frontier-execution`; not duplicated.
- Item 7 (R7-E funding trace): queued in `round7-stage1-sweep-recovery` stage 2; not started here.
- Item 8 (917,196 manifest refresh): deferred — overlaps the active recovery order's manifest preflight.
- Item 9 (noodle recovery): loop infrastructure, not agent work.

---

## 10. Final provisional verdict and blocked conditions — `round8-gated-12-review-1-execute` (2027-01-01, JST)

This is the record/handoff pass for the gated 12!. It is an independent static read of `overview.md`, `phases.md`, and the complete ASR evidence in this memo, plus the live state of the in-flight orders. It runs **0 derivations**: no 12!, no 11!, no 14-choose-12 Cartesian product, no OCR/ASR re-run, no media re-fetch, no `sweep.sh`. It does not dispatch Phase 5 and does not consume partial OCR output.

**Final provisional verdict: NO-GO for 12!** — unchanged from §9(d). The exact 12-word set is still unpinned (11 exact corkboard core words plus three non-BIP39 cards; only synonym-resolved 11! sets exist). Stage 1 every-frame OCR was still running at review time (`analyze/round8_everyframe_ocr.py --media analyze/out/r7 --fps 1 --max-seconds 900`); its output was not read or consumed. No exact match was reported: `analyze/out/r8/found.txt` and `analyze/out/r7/found.txt` are absent, no recent commit reports a match, and `todos.md` `#1` remains `[ ]`. No `analyze/verify.py` re-run was needed because there is no candidate to re-verify.

### Backlog status (no dispatch)

| Item | Status | Basis |
|---|---|---|
| 5 — gated 12! | **GATED / blocked** | No exact 12-word pin; 12! never runs on an unpinned set; §9(d) NO-GO |
| 6 — OCR/ASR/reply → pinned set | **IN FLIGHT** | `round8-disjoint-frontier-execution` stage 1 every-frame OCR still running; integration/shortlist **not yet dispatched** |
| 7 — R7-E funding trace | **IN FLIGHT** | `round7-stage1-sweep-recovery` stage 2 R7-E |
| 8 — manifest refresh | **DEFERRED** | Overlaps the active recovery preflight; manifest healthy at 917,196 entropies |
| 9 — noodle recovery | **NOT AGENT WORK** | Loop infrastructure |
| 10 — this review | **COMPLETE** | This record; 0 derivations |

### GO condition — single, all must hold

An exact 12-word pin record exists in `brain/plans/round8-disjoint-frontier/review.md` or the producing order's record and contains:

1. the exact 12 words and a set label;
2. per-word evidence — source (OCR/ASR/reply/author), location/timestamp or quote, confidence/token value, and confirmation that each of the 11 core words matches the exact board text;
3. how the 12th word was resolved, with an explicit statement that no word is a synonym, duplicate-tag, or 2048-completion guess;
4. the duck-pin evidence: why "start with the duck" does/does not pin `w1=duck` (G2), and whether the set is one of the three 11!-exhausted sets;
5. confirmation that the 917,196-entropy manifest is loaded and the zero-repeat filter will run;
6. the producing order/session and timestamp.

Plus **G2** (duck pin ambiguous/contradicted), **G3** (not an exhausted set without recorded explicit acceptance of the disclosed 1/12 re-derivation), and **G4** (manifest available, no competing ASR/analysis job consuming cores). 12! dispatches on **ONE pinned set only**, ≤7,200 s and ≤90,592,800 derivations; exact 32-byte SLIP-0010 `m/44'/501'/0'/0'` equality is the only success; stop all on a match.

### Blocked conditions — any one keeps 12! NO-GO

| Blocked condition | Required action |
|---|---|
| Exact 12-word pin absent / set unpinned | Do not run 11!/12!; run the `overview.md §5` bounded pinning sweep (≤2M phrases, ≤300 s, Tier A) or continue OCR/reply/author pinning |
| Duck pin solid and the set is not exhausted | Search is 11! with `w1=duck` on a non-exhausted pinned set, not 12! |
| Pin relies only on a 2048 completion or a synonym/duplicate-tag guess | Not a pin; resolve the word with independent evidence |
| Pin is ASR-only / all ASR tokens hallucinated | ASR contributes zero usable words; the pin must be OCR/reply/author evidence; record the ASR integration as a confirmed negative |
| Set is one of `pineapple_fruit`, `shaker_mix`, `sombrero_hat` and no explicit acceptance is recorded | Skip 12!, record the structural gap; the `--pin none` 1/12 overlap is disclosed (7,484,400 Tier-A re-derivation plus up to 780,000 Tier-B) |
| Budget cap reached without a match | Deschedule with exact coverage; do not auto-expand to a second set |
| Competing ASR/analysis job consumes cores | Wait/deschedule; G4 fails |
| Match reported | Re-verify with `analyze/verify.py` exact equality; record redacted references only; set `todos.md` `#1` `[x]` only then; stop all |

**Handoff:** the producing order for item 6 must complete stage 1 OCR, then dispatch integration/shortlist only from its filtered output. Item 7's R7-E stage 2 is in flight in `round7-stage1-sweep-recovery`; item 8 remains deferred behind that order's manifest preflight. No new order is opened by this review.

---

## 11. Round 8 Phase 6 — record, commit, deschedule (this stage)

**Stage identity.** Order `round8-disjoint-frontier-execution`; this stage session `round8-disjoint-frontier-execution-2-execute-20270101-094659-d9ab63`; worktree `.worktrees/round8-disjoint-frontier-execution-2-execute` (branch `round8-disjoint-frontier-execution-2-execute`, base `d0ea0f8`); target `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`; `todos.md` `#1` remains `[ ]`. This is the record/handoff stage: **0 derivations, 0 sweeps, 0 media work, 0 ASR/OCR re-runs, no `sweep.sh`, no fund transfers, no credential purchase.** Phases 2 and 3 were executed by `round8-disjoint-frontier-execution-1-execute` (Phase 2 committed as `ddcfbc5`; Phase 3 committed as `9bcafcd` with `analyze/round8_everyframe_ocr.py` and the Phase 3 review append). This stage brings the Phase 3 script into the current worktree, consolidates both final statuses, records the handoff, and applies the explicit non-scheduling rules. No exact match was reported, so no `analyze/verify.py` re-run and no `todos.md` `#1` change were needed.

### 11.1 Final status — Phase 2 (card-level red-string graph; committed `ddcfbc5`)

**Status: COMPLETED / NEGATIVE — exit 0, 0 exact matches, 82 exact SLIP-0010 checks (82 derivations on the primary path), 0 bulk PBKDF2/Ed25519 derivations, 23.67 s** (review §8 rounds to 23.7 s). No OCR, ASR, media re-fetch, Hough re-run, 11!/12!, or `sweep.sh`; no `found.txt`.

| Metric | Value |
|---|---:|
| Frames used | 24 cached scene-2 PNGs `s2_01.png`..`s2_24.png` (no download; scene 2 only) |
| Cards expected / atlas | 14 / 14 (2x7 grid) |
| Stable cards (>=4 frames) | 13 (`C08` unstable, presence 2) |
| Unique / repeatable red-string edges | 31 / 25 (>=2 frames) |
| Graph nodes / component | 12 / 1 component, largest 12 |
| Degree histogram | deg 1×1, 2×1, 3×1, 4×4, 5×4, 8×1 |
| G1 (>=12/14 stable cards) | PASS |
| G2 (>=1 repeatable edge across >=2 frames) | PASS |
| G3 (connected walk >=12 cards) | PASS |
| Walks | C03 duck-pinned: 6 Hamiltonian + 2,000 DFS; C12 no-duck-pin: 5 Hamiltonian + 2,000 DFS; 4,002 unique (11 full / 3,991 partial); Eulerian 0 (>2 odd) |
| Zero-repeat manifest | 917,196 unique 16-byte entropies (preload 9.17 s + capture 12.39 s; capture raw 7,642,424 / valid 477,151 / new 458,784) |
| Candidates raw / checksum-valid | 2,978 / 161 |
| Zero-repeat duplicates / exhausted duck-first | 0 / 79 |
| Unique candidates | 82 |
| Provenance (generated / unique) | C03 duck-pinned 79 / 0; C12 no-duck-pin 82 / 82 |
| Exact checks / derivations | 82 / 82 (`analyze/verify.py`, `m/44'/501'/0'/0'`) |
| Exact matches | 0 |
| Result / seconds | `completed_negative` / 23.67 s |

**Interpretation.** The 79 duck-pinned candidates were permutations of the three R7-exhausted 11! sets (`pineapple_fruit`, `shaker_mix`, `sombrero_hat`) with `w1=duck`; they were dropped by the mandatory exhausted-duck filter, not re-derived. The 82 unique candidates are non-duck-first orderings implied by highest-degree `C12` walks (10 core + one of `C09`/`C11` + inserted `C01`); they were absent from the 917,196-entropy manifest and from the exhausted duck-first 11! slices, and all 82 were checked exactly with 0 matches. `C01` (senior) is stable across 20 frames but incident to no repeatable red-string edge, so it is the single unknown position; the 12-word construction inserts it at 11 positions for duck-pinned walks and 12 for no-duck-pin walks. `C08` (cocktail shaker) is unstable (2 frames) and is not needed because `C09` (pineapple->fruit) and `C11` (sombrero->hat) supply the non-BIP39 slots. The 12 graph nodes are `C02,C03,C04,C05,C06,C07,C09,C10,C11,C12,C13,C14`.

**Artifact / handoff.** `analyze/out/r8/redstring_graph.json` (gitignored, 4,001 bytes; present in the primary checkout and the execution-1 worktree, not in this worktree because gitignored outputs are not shared). The recovery order's R7-D1 stage MUST consume this artifact (frames, 14-card atlas, 25 repeatable edges, 12-node adjacency, walks, candidate provenance) and must NOT re-derive the graph or re-run the Hough pass. If the artifact is absent, re-run the exact §8 command (23.7 s) before any graph-based candidate work. Exit-code contract: 0 = completed/negative or budget-exhausted partial; 2 = premise failure (G1/G2/G3) or fatal input/dependency error; 4 = exact match (phrase written to gitignored `found.txt`, never committed).

### 11.2 Final status — Phase 3 (every-frame OCR; committed as `9bcafcd`)

**Status: COMPLETED / NEGATIVE — exit 0, 0 exact matches, 0 candidates, 0 exact checks, 0 derivations, 914.22 s total / 900.2 s OCR** (hard cap 900 s; the overshoot is one job-boundary granularity). 73 / 73 readable frames, 1,007 / 1,184 job slots ran, 247 token observations (221 strong), **10 distinct BIP39 words, 0 core-word observations, no 12-word pin, 0 candidates / 0 checksum-valid / 0 zero-repeat duplicates / 0 unique / 0 derivations**. No media re-fetch, no ASR, no DTMF/Morse/spectrogram, no Hough, no 11!/12!, no `sweep.sh`; no `found.txt`.

**Precondition / duplication check (0 derivations).** Both cached MP4s were present and byte-identical to the copies the ASR order fetched (md5 pairs matched: `H0VkB2cHjIxNcHpl.mp4`, `fZdJXoKtF5CDgfdL.mp4`); tesseract 5.5.3 and easyocr/torch were importable. No existing every-frame OCR record: R6 used VLM quadrant crops only and R7-C C2 was designed but never executed, so this is not a duplicate. The Phase 2 artifact `analyze/out/r8/redstring_graph.json` existed (12-node adjacency, 25 repeatable edges, 11 full / 3,991 partial walks) but was **not consumed**: the candidate path needs a pin or exactly one new word, and neither held. If a pin had occurred, <=10 orders would have been regenerated deterministically from that adjacency (starts C03/C12, cap 2,000) and logged as regenerated, since the artifact stores counts rather than sequences.

**Command (exact, as run).**
```
python3 analyze/round8_everyframe_ocr.py \
  --media analyze/out/r7 --fps 1 --max-seconds 900 \
  --out analyze/out/r8/everyframe_ocr.json
```
(`--selftest`: 17/17 logic assertions pass, 0 derivations, no media, exit 0.)

**Frame sampling (no download).** `final_hint_1080p` 59.0 s / 24 fps / 1,416 frames -> 64 sampled timestamps (59 at 1 fps + 5 native keyframes); `hint1_1080p` 9.056 s / 24 fps / 217 frames -> 10 timestamps (9 + 1 keyframe). 74 timestamps total, **73 yielded readable frames**; all 73 were OCR'd. One timestamp produced no decodable frame (16 job slots for it, 14 of them in the skip accounting).

**OCR coverage (budget-scheduled, 900.2 s).** Job priority: Tesseract primary (`gray_contrast`, `gray_otsu`, `lab_L`) every frame -> EasyOCR primary (`gray_contrast`, `gray_otsu`) -> Tesseract rest (`rot180`, `rot90`, `rot270`, `rgb_R/G/B`, `lab_a/b`, `gray_adapt`) -> EasyOCR rest (`rot180`, `lab_L`). 1,007 slots ran:

| Engine | Variants run | Slots | Frames covered |
|---|---|---:|---|
| tesseract | `gray_contrast`, `gray_otsu`, `lab_L`, `rot180`, `rot90`, `rot270`, `rgb_R/G/B`, `lab_a/b` | 861 | 73 / 73 |
| tesseract | `gray_adapt` | 58 | 58 / 73 |
| easyocr | `gray_contrast`, `gray_otsu` | 146 | 73 / 73 |
| easyocr | `rot180`, `lab_L` (secondary) | 0 | 0 / 74 |

177 slots were not run: 148 EasyOCR secondary-variant slots (budget exhausted before tier 6), 16 `gray_adapt` slots (15 readable frames after the budget cutoff + 1 for the unreadable timestamp), and 13 remaining slots of the unreadable timestamp. **Partial coverage is recorded, not widened**: the plan forbids lowering thresholds or re-fetching to force coverage.

**Tokens (word / obs-strong / timestamps / engines / variants / conf range).** All 247 observations are from `H0VkB2cHjIxNcHpl.mp4`; `hint1_1080p.mp4` produced **0 tokens at any confidence**. 221 observations meet the evidence floor (tesseract >=30, EasyOCR >=0.40); 26 are weaker repeats of the same words (no word is weak-only).

| Word | Obs / strong | Timestamps (s) | Engines | Variants | Conf range |
|---|---:|---|---|---:|---|
| `hard` | 44 / 44 | 57, 58 | tesseract | 11 | 54–96 |
| `okay` | 40 / 38 | 50–58 | easyocr, tesseract | 11 | 0.4–78 |
| `near` | 36 / 36 | 20, 21, 23 | tesseract | 12 | 32–56 |
| `follow` | 32 / 32 | 49–58 | easyocr, tesseract | 12 | 0.9–96 |
| `any` | 24 / 12 | 16, 25 | tesseract | 12 | 11–60 |
| `ill` | 23 / 11 | 49, 57 | tesseract | 12 | 0–34 |
| `all` | 12 / 12 | 13 | tesseract | 12 | 44 |
| `lend` | 12 / 12 | 34 | tesseract | 12 | 37 |
| `age` | 12 / 12 | 34 | tesseract | 12 | 39 |
| `wet` | 12 / 12 | 47 | tesseract | 12 | 64 |

The concentrated 49–58 s text (`follow`, `okay`, `hard`, plus `ill`) is consistent with the R6-E monitor-banner vocabulary; `start`/`will` are not BIP39 words and were not tokenized. The 13/16/20–23/34/47 s hits are single-frame or few-frame occurrences. **Zero observations of any of the 11 core words** (`senior trophy duck alien horn key army menu cactus skate globe`) at any confidence, and zero of the three non-BIP39 substitutions (`fruit`/`mix`/`hat`).

**New BIP39 words / pin status.** New words outside the known puzzle vocabulary (11 core + `fruit`/`mix`/`hat`): `age, all, any, follow, hard, ill, lend, near, okay, wet` — **10**, all real exact-BIP39 tokens with timestamps and confidences, but none is a core word and the set is not 11 core + 1. Pin status: `not_pinned` — 10 distinct evidenced words (<12), 0 core words, and >1 new word so the 12-word set is ambiguous rather than merely missing one slot. Per `phases.md` Phase 3, candidate expansion is **descheduled**: no 12-word pin and no single unambiguous new word, so the derivation budget was not spent on R6 vocabulary or a speculative 12th word. The <=10-order / <=2,048-completion path was not triggered, and no 11!/12! expansion was run (Phase 5 gate).

**Ledger (raw / valid / unique / derivations / seconds / result).**

| Metric | Value |
|---|---:|
| Candidate phrases raw | 0 |
| Checksum-valid | 0 |
| Zero-repeat duplicates | 0 |
| Unique | 0 |
| Exact SLIP-0010 checks / derivations | 0 / 0 |
| OCR seconds / total seconds | 900.2 / 914.2 |
| Result | `completed_negative` (exit 0) |

**Interpretation / disjointness.** New modality (text detection) over new frame coverage (1 fps + native keyframes, both official videos), disjoint from R6's VLM quadrant audit, R7's DTMF/Morse/spectrogram pass, both Hough passes, and the active `round8-asr-audio` ASR modality (0 ASR work here). Because 0 phrases were emitted, 0 `(phrase, passphrase, path)` triples were created and the 917,196-entropy manifest was not loaded (no exact check -> no manifest capture, 0 derivations). No exact match; `todos.md` `#1` remains `[ ]`; no phrase/key/credential was written to git (`analyze/out/` is gitignored; `found.txt` was not created).

**Capability gap vs completed negative.** The media/engine premise gate passed (cached MP4s + importable engines), so this is a completed negative, not a premise failure; the result is a **capability gap for pinning** — OCR yielded only ambiguous/weak tokens and no 12-word pin — not a reason to re-run. Do not re-run the same 900 s pass; do not treat the 10 words as a 12-word set; a later phase must not use them as core words. A later phase must not re-run the same engines/variants on the same two MP4s; a re-run needs a different modality/engine or new media.

**Artifact / handoff.** Machine record: `analyze/out/r8/everyframe_ocr.json` (71,239 bytes; every token observation, per-frame engine/variant counts, evidence, pin status, construction and ledger), `everyframe_ocr.log` (807 bytes), `smoke.json` (14,690 bytes; selftest 17/17, 0 derivations, no media). Script: `analyze/round8_everyframe_ocr.py` (944 lines; committed in `9bcafcd` by the execution-1 stage and now present in this worktree). The 73-frame coverage is sufficient to close this pass as negative; a later phase MUST NOT re-run the same 900 s pass. If the set is re-pinned by another modality (ASR report, card graph), this artifact supplies the observed-word/negative evidence and the coverage matrix; the Phase 2 orders remain regenerable from `redstring_graph.json` adjacency. Next owner: Phase 4 stays parked until `round8-asr-audio` reports; Phase 5 stays gated (no exact 12-word pin).

### 11.3 Handoff to the recovery order's R7-D1/D2 stage

- **R7-D1 (card-level red-string graph):** consume `analyze/out/r8/redstring_graph.json` if it exists. It contains 24 frames, the 14-card atlas, 13 stable cards, 31 unique / 25 repeatable edges, the 12-node adjacency, degree histogram, 4,002 walks, candidate provenance, and the ledger (2,978 raw / 161 checksum-valid / 0 zero-repeat duplicates / 79 exhausted duck-first / 82 unique / 82 verified / 0 matches / 23.67 s). Use the adjacency to regenerate <=10 orders deterministically (starts C03/C12, cap 2,000) if a pin occurs, and log regenerated vs new. Do **NOT** re-derive the graph, re-run the Hough pass, or re-run the 24-frame accumulation. If the artifact is absent, re-run the exact §8 command (23.7 s) before any graph-based candidate work. The graph has no exact match; the 82 candidates are new relative to the manifest/exhausted slices but all 82 were checked and missed, so do not present them as uncovered coverage.
- **R7-D2 (every-frame OCR):** consume `analyze/out/r8/everyframe_ocr.json` + `.log` + `smoke.json` if they exist. They record 73/73 frames, 1,007/1,184 jobs, 247/221 observations, 10 ambiguous new words, 0 core words, no pin, 0 candidates/checks/derivations, and 914.22 s. Use them as the negative/evidence baseline; do **NOT** re-run the 900 s OCR pass or the same engines/variants on the same two MP4s. If a later phase needs OCR, it must use a different modality/engine or new media and record why the existing artifact is insufficient. If the artifacts are absent, re-run the exact command from the execution-1 record (900 s cap; actual 914.22 s) before OCR-based candidate work, and commit the script.
- The recovery stage must not re-run Phase 2/3, spend derivations on the 10 ambiguous OCR words, treat `C01` as pinned, or launch 12! on the unpinned set. The next unblocking action is a new pin record (>=12 independently evidenced words, the 12th by evidence rather than a 2048 completion / synonym / duplicate-tag guess) from OCR/reply/author/ASR; only then re-evaluate Phase 5 G1–G4.

### 11.4 Explicit non-scheduling — Phase 4 (ASR integration)

**Status: PARKED / DESCHEDULED.** The ASR report/executions yield **no trustworthy new BIP39 word or passphrase**. Two executions of the active `round8-asr-audio` order, both negative/capability gap: `round8-asr-audio-0-execute` hallucinated tokens `boring, game, have, this, water, what, you` (7), 803,000 derivations / 416.7 s; `round8-asr-audio-1-execute` hallucinated tokens `next, video, water, you` (4), 42,255 / 20.3 s. The union is 9 tokens, all Whisper music-hallucination artifacts; there is no intelligible speech, no genuine transcript-derived BIP39 word, and no new passphrase. 0 exact matches. No reproducible `asr_report.json` / new-word report exists in the artifacts; the record is the commits `c6a1b05` / `b701e85` and `brain/learnings/seedphrase-challenge-round8.md` §7.

**Do not schedule Phase 4** until a reproducible report exists with >=1 exact BIP39 English word (not in the 11 core and not a known substitution) or a passphrase string not in the 19 R6 passphrases and not in the 25 French A3b passphrases, including the report path + engine/model + transcript or explicit negative. On that report, run `analyze/round8_integrate_asr.py --report <path> --verify-exact` (0 ASR, 0 media re-fetch), log the report path / engine / word-passphrase counts, and stop all on an exact match. If the report is negative or yields no new word/passphrase, keep it parked; do not re-run ASR or re-fetch media. The 9 hallucinated tokens are do-not-repeat for this engine/modality/audio; a re-run needs new audio, a different ASR engine/model family, or a new modality.

### 11.5 Explicit non-scheduling — Phase 5 (conditional 12!)

**Status: NOT SCHEDULED / GATED.** Phase 5 requires an **exact 12-word pin** (all 12 individually confirmed; the 12th resolved by evidence, not a 2048 completion, synonym, or duplicate-tag guess) **and** an ambiguous/contradicted duck pin. The exact pin does not exist: Phase 2 produced a 12-node graph but no exact 12-word set (`C01` is the single unknown position; the 11 core + 3 non-BIP39 cards are not a 12-word set), and Phase 3 produced 10 ambiguous new words with 0 core-word observations and `not_pinned`. Therefore **12! must never run on an unpinned set**; no 11!/12! was run in this stage.

**Bounded pinning sweep result (backlog #1) — completed negative.** Stage-0 ran the `overview.md §5` step-1 sweep (`round8-pin-sweep-1-execute`, commit `feea414`; record `data/round7-paradigm-shift.md §6.5` and `brain/learnings/seedphrase-challenge-round8-pin-sweep.md`):

| Metric | Value |
|---|---:|
| Drop-2 subsets enumerated / retained / logged-not-run | 91 / 3 / 88 |
| Synonym tuples / raw 2048-completion slots | 5 / 10,240 |
| Unique checksum-valid candidates | 661 |
| Manifest duplicates / local duplicates / exhausted slices / invalid | 0 / 0 / 0 / 0 |
| Checked candidates / Tier-A derivations (×3 paths) | 661 / 1,983 |
| Wall seconds (preload 9.01 + capture 12.21 + verify ~0.8) | 22.03 |
| Budget (≤2M phrases / ≤300 s) used / cap hit | 661 / 22.03 s / no |
| Space / new coverage | 1.0000 / 1.0000 |
| Per set (`pineapple_fruit` / `sombrero_hat` / `shaker_mix`) | 151 / 390 / 120 |
| Exact matches | 0 |
| Result / exit | `completed_negative` / 0 |

The three retained subsets are the D2 top-3 / 11!-exhausted word sets, but every candidate is non-duck/senior-first and the explicit filter logged 0 exhausted-slice skips; the sweep did not re-derive their 11! slices. The other 88 subsets drop two of the three non-BIP39 cards and do not retain the 11-word core; they were logged, not run. This is not a `C(14,12)` Cartesian product and was not widened. No 11!, no 12!, no 42-mode, no passphrase expansion, no media/ASR/OCR, no manifest edit, no `sweep.sh`, no fund transfers. No 12-word pin was established: a 2048 completion is not a pin, and no candidate matched. `todos.md` #1 remains `[ ]`; #5 remains GATED/blocked.

**Correct next action:** the bounded stage-0 sweep is complete and negative; the remaining path is continued OCR/reply/author pinning (a new pin record with ≥12 independently evidenced words, the 12th by evidence rather than a completion/synonym/duplicate guess) or a new evidence source. If a pin record later appears, re-evaluate G1–G4; on one of the three exhausted sets (`pineapple_fruit`, `shaker_mix`, `sombrero_hat`) require explicit acceptance of the disclosed 1/12 re-derivation (7,484,400 Tier-A + up to 780,000 Tier-B) before running `12! --pin none`; one set only, <=7,200 s, <=90,592,800 derivations. If the duck pin is solid and the set is not exhausted, the correct search is 11! with `w1=duck` on a non-exhausted pinned set, not 12!.

**Single GO condition (unchanged):** an exact 12-word pin record containing the six required elements (set label; per-word source/location/confidence and 11-core confirmation; how the 12th was resolved with no synonym/duplicate-tag/2048-completion guess; duck-pin evidence and whether the set is exhausted; manifest 917,196 loaded + zero-repeat filter confirmation; producing order/session and timestamp) **plus** G2 (ambiguous/contradicted duck pin), G3 (not an exhausted set without recorded acceptance of the 1/12 re-derivation), and G4 (manifest available, no competing analysis job). No such record exists; #5 stays GATED.

**No 12!, no 11!, no full 14-choose-12 Cartesian product, no 42-mode/passphrase expansion, and no unpinned full sweep in this stage; the bounded stage-0 pinning sweep (91 subsets enumerated, 3 core-retaining swept) completed negative. No order dispatches 12!/11!/C(14,12).**

### 11.6 Commit / verify / deschedule actions

- 0 derivations. `git status --short` and `git diff --check` were checked before commit; only `brain/plans/round8-disjoint-frontier/review.md`, `brain/learnings/seedphrase-challenge-round7.md`, `brain/index.md`, and `analyze/round8_everyframe_ocr.py` (script) are staged; no `data/`, `analyze/out/`, secrets, generated outputs, or `found.txt`. Commit messages: `feat(round8): add every-frame OCR script` (script) and `docs(round8): record phases 2-3 final results and phase 6 handoff` (review/learning/index). Merge latest `origin/main`; resolve only these own files; leave the root checkout clean. No phrase/key/credential is committed; `todos.md` `#1` remains `[ ]` because there is no exact pubkey equality. If a match is reported later, re-verify with `analyze/verify.py` exact 32-byte SLIP-0010 `m/44'/501'/0'/0'` equality, record redacted references only, set `#1` `[x]` only on exact equality, and stop all.
- `stage_yield` is emitted for session `round8-disjoint-frontier-execution-2-execute-20270101-094659-d9ab63` with a one-line summary.

### 11.7 Acceptance

- [x] Phase 2 final status: completed negative, 0/82 exact, 82 derivations, 23.67 s, gates G1–G3 PASS, artifact handoff.
- [x] Phase 3 final status: completed negative, 0/0 exact, 0 derivations, 914.22 s, 73/73 frames, 10 ambiguous new words, no pin, artifact/script handoff.
- [x] Handoff to R7-D1/D2: consume `redstring_graph.json` / `everyframe_ocr.json`+log; no re-derivation/re-run.
- [x] Phase 4 explicitly parked pending a reproducible ASR report with a trustworthy new word/passphrase.
- [x] Phase 5 explicitly not scheduled: no exact 12-word pin; never 12! on an unpinned set.
- [x] 0 derivations, no sweeps/media/ASR/OCR re-runs, no secrets; `todos.md` `#1` remains `[ ]`; `stage_yield` emitted.

---

## 12. #10 closeout — review complete, NO-GO unchanged (2027-01-01 JST)

**Status:** #10 (independent gating review of the gated 12!) is CLOSED. This is a record-only closeout: 0 derivations, no 11!/12!, no `C(14,12)`, no OCR/ASR re-run, no media re-fetch, no `sweep.sh`, no fund transfers, and no new order.

- **Review complete:** `review.md` §9–§11 (gating review §9/§10 and the Phase 6 record §11) were re-read and checked. The provisional NO-GO for 12! stands unchanged; `shortlist.md` §7 still records NO PIN / NO-GO and does not authorize a pinning sweep without independent evidence for one 12th-slot candidate.
- **Basis:** the exact 12-word set remains unpinned (11 core words + one open 12th slot); ASR contributed 0 usable words (9-token hallucinated union); OCR produced 10 ambiguous words and 0 core-word observations; Phase 2 produced 82 candidates with 0 matches; the three exhausted 11! sets total 24,804,042 derivations with 0 matches. F1–F4 remain recorded (§4b). G1–G4 gates and the stop rule stand. The single GO condition remains a written pin record plus G2–G4; no pin record exists.
- **Commit check:** `da434a5` and `b701e85` are ancestors of `origin/main` (`git merge-base --is-ancestor` verified).
- **Backlog:** #5 remains gated/blocked with no pin; #7 remains owned by `round7-stage1-sweep-recovery` stage 2 (R7-E); #8 remains in use by that order's manifest preflight (917,196-entropy manifest); #1 remains open (`[ ]`) — no exact pubkey match. #9 was closed by the stage-1 ledger/repair dry-run (commit `399009d`).
- **No new order / no derivation:** this stage opens no order and runs no sweep; the recovery order owns R7-E/Stage-2 and the manifest preflight. No `analyze/`, `data/`, or generated artifacts were touched.

---

### 11.8 #1 closeout reconciliation

**Order `1` completed negative.** Order `round8-pin-sweep-1-execute` (stage commit `feea414`; consolidated by `afd1ead`) ran the `overview.md §5` bounded pinning sweep and completed negative: 91/3/88 enumerated/retained/logged-not-run, 661 unique checksum-valid candidates, 1,983 Tier-A derivations, 0 exact matches, 22.03 s, `completed_negative`/0. It established no 12-word pin.

**Backlog #1 status.** The loop closed backlog #1 on order completion, but #1 means "find the secret key". No key was found: there is no exact 32-byte SLIP-0010 `m/44'/501'/0'/0'` pubkey match, and `analyze/out/r8/found.txt` and `analyze/out/r7/found.txt` are absent. The closeout is therefore an **exhausted negative investigation**, not a solved puzzle. `#1` is **not marked solved**. `todos.md` still shows `[ ]` with the STOP-rule note; this order does not edit `todos.md` (the loop/backlog adapter owns it).

**#5 gate re-asserted.** `#5` remains GATED/NO-GO with no pin and the single GO condition plus G1–G4 unchanged: a written 12-word pin record containing the six required elements (set label; per-word source/location/confidence and 11-core confirmation; how the 12th was resolved with no synonym/duplicate-tag/2048-completion guess; duck-pin evidence and whether the set is exhausted; manifest 917,196 loaded + zero-repeat filter confirmation; producing order/session and timestamp), plus G2 (ambiguous/contradicted duck pin), G3 (not an exhausted set without recorded acceptance of the 1/12 re-derivation), and G4 (manifest available, no competing analysis job). No such record exists.

**No order dispatches 12!/11!/C(14,12).** The bounded sweep enumerated 91 drop-2 subsets but swept only the 3 core-retaining subsets; the other 88 were logged, not run. This is not a `C(14,12)` Cartesian product. No 11!, no 12!, no 42-mode, no passphrase expansion, no media/OCR/ASR, no manifest edit, no `sweep.sh`, no fund transfers, and no derivations in this closeout stage (0 derivations, 0 sweeps). If a pin record later appears, re-evaluate G1–G4; on one of the three exhausted sets (`pineapple_fruit`, `shaker_mix`, `sombrero_hat`) require explicit acceptance of the disclosed 1/12 re-derivation before running `12! --pin none`; one set only, ≤7,200 s, ≤90,592,800 derivations. If the duck pin is solid and the set is not exhausted, the correct search is 11! with `w1=duck` on a non-exhausted pinned set, not 12!.

**Precondition check (0 derivations).** `analyze/out/r8/found.txt` and `analyze/out/r7/found.txt` are absent; `review.md` §11.5 records 0 exact matches and no 12-word pin. No match was reported, so no `analyze/verify.py` re-run was needed.

---

## Next owner / re-evaluation trigger

Re-dispatch `#5` only when a written pin record with the six required elements plus G2–G4 exists; otherwise idle and spend nothing.

Re-evaluation triggers:
- new media (a different video/frame set that yields an independently evidenced 12th word);
- authenticated read-only X replies (a new reply-thread source with usable text; the no-auth probe remains descheduled);
- author confirmation of the 12th word or of the 12-word set;
- a new plan that explicitly re-opens the pinning/permutation frontier with its own gates, budget, and stop rules.

Until then, no dispatch: no 11!/12!/C(14,12), no media re-fetch, no ASR/OCR re-run, no manifest edit, no `sweep.sh`, no fund transfers. The next owner is a pinning-evidence order that produces the written record, not a re-run of the stage-0 sweep.
