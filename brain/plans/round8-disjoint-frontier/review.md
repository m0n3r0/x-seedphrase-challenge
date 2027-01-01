# Round 8 Review Memo — Premise-Gated Disjoint Frontier

**Status:** planning-only review. 0 derivations, 0 brute force, 0 media re-fetch, 0 ASR, 0 OCR, no `sweep.sh` for this memo.
**Session:** `1-0-task-20270101-084738-223b57` · target `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV` · `todos.md` `#1` remains `[ ]`.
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
| 3 pinned sets × 11! `w1=duck` (`fruit`, `mix`, `hat`) | Phase 5 | 12! includes all 12! orderings; gated on an exact pin from new evidence and `--pin none`; a different search per `§6.4`, not a re-run |
| 1-frame / multi-frame Hough line segments | Phase 2 | Card-level segmentation + multi-frame card-endpoint linking, not line-segment snapping |
| VLM quadrant frame audit | Phase 3 | Every-frame multi-engine OCR over 68 frames + variants, not VLM visual review |
| DTMF/Morse/spectrogram pass | Phase 4 | Consumes `round8-asr-audio` transcript report only; 0 audio processing |
| French A3b (25 passphrases × 20k phrases) | Phase 4 | Only non-R6, non-A3b passphrase strings reported by ASR on ≤2k highest-evidence phrases |
| No-auth X reply probe | none | Descheduled; not re-run |

**Zero-repeat guard:** any bulk phase loads the capture-only `917,196`-entropy manifest (`458,412` prior incl. 1,042 Stage-0 + `458,784` R6-A..G new) via `analyze/round7_permute_verify.py --capture-only` before deriving, and logs `raw / checksum-valid / unique / derivations / seconds / result`.

---

## 4. Arithmetic correction and throughput note

`data/round7-paradigm-shift.md §3 R7-D` understated 3 × 11! as "~30M raw, ~10M valid, ~30–40 min"; actual is `119,750,400` raw / `7,488,014` valid / `7,487,000` unique / `24,804,042` derivations (`6cd326b`). Throughput measured on that run ≈`5,450` valid phrases/s on 10 cores (vs R6 Tier A `6,807` valid/s). Therefore:

- `12! = 479,001,600` raw / `29,937,600` valid / `89,812,800` Tier-A derivations (3 paths) + `780,000` Tier-B derivations.
- Wall clock ≈`5,492 s` (≈92 min) at `5,450` valid/s, ≈`4,397 s` (≈73 min) at `6,807` valid/s. The `7,200 s` cap covers one full set under either rate; `3,600 s` covers ≈15.5–16.4%. One set only per invocation.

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
5. Phase 5 conditional 12! — only if G1–G4 pass; one set, ≤7,200 s, ≤90M derivations.
6. Phase 6 record/commit — only plan/index files; emit `stage_yield` for session `1-0-task-20270101-084738-223b57`.

---

## 7. Acceptance

- [x] Four candidate leads evaluated with premise gates; closed/overlapping leads discarded.
- [x] Six phases max, each with hypothesis, one command, candidate-set construction, hard budget, exact SLIP-0010 verification, deschedule/stop rule.
- [x] Do-not-repeat bounds, 14-card pool, 7-badge set, 11!/12! arithmetic, unpinned-set fallback recorded in `overview.md`.
- [x] Handoff card with exact paths, commits, verifier CLI, forbidden actions in `overview.md §7`.
- [x] Only `brain/plans/round8-disjoint-frontier/*` and `brain/plans/index.md` committed; no `data/`, `analyze/`, or secrets.
- [x] Conventional commit message and `stage_yield` emitted for session `1-0-task-20270101-084738-223b57`.
