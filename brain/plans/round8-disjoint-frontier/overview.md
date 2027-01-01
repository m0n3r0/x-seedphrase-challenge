# Round 8 Disjoint Frontier Plan — Pin First, Then Permute

**Status:** planning-only. 0 derivations, 0 brute force, 0 media re-fetch, 0 ASR, 0 OCR, no `sweep.sh` in this stage.
**Session:** `1-0-task-20270101-084738-223b57` · branch `1-0-task` (base `507cad1`) · worktree `.worktrees/1-0-task`
**Target:** `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`
**Success definition:** exact BIP39 → SLIP-0010 Ed25519 `m/44'/501'/0'/0'` pubkey equality with the target. No partial, visual, phonetic, OCR, or probabilistic match counts. `todos.md` item `#1` is set to `[x]` **only** on an exact verified pubkey equality.

---

## 1. Baseline ledger (all negatives — do not re-run)

| Round / order | Coverage | Derivations | Result |
|---|---|---:|---|
| Rounds 1–6 (`ab3a392`) | R1–R6 families, 42 Solana modes, 19 R6 passphrases, 2 Stage-0 probes | ≈`43,500,000` | 0 matches |
| R7 unclaimed frontier (`1-1-execute`, `6cd326b`) | 3 pinned sets × 11! with `w1=duck` + Tier B 39 modes on top 20k/set | `22,464,042` A + `2,340,000` B = **`24,804,042`** | 0 matches |
| R7 French A3b (`1-1-execute`, `6cd326b`) | 20,000 R6 English phrases × 25 French passphrases × 3 paths | **`1,500,000`** | 0 matches |
| R7 media + manifest + L4 (`1-1-execute`, `1-0-execute`, `cbc5255`) | DTMF/Morse/spectrogram, 1-frame + multi-frame Hough, capture-only manifest, no-auth reply probe | **0** | negatives / capability gap |
| **Cumulative** | — | **≈`69,800,000`** | **0 exact matches** |

`brain/learnings/seedphrase-challenge-round7.md`, `data/round6-paradigm-shift.md §6.3–6.4`, and `brain/plans/round7-frontier/{overview,phases,review}.md` are the authoritative record. The Round 7 frontier plan has **no actionable phases left**: L3 is closed, L4 is descheduled on a no-auth capability gap, Phase 5 is gated/skipped, Phase 6 is done. `data/round7-paradigm-shift.md` (`43738ce`) is design-only — its R7-A..E Stage 1 scripts were never executed in that worktree, so no R7-A..E derivation negatives exist to claim or repeat.

**Active order claim:** `round8-asr-audio` (base `cbc5255`) owns the ASR audio modality. This plan does **not** run ASR or re-fetch media; Phase 4 integrates whatever that order reports.

---

## 2. Explicit do-not-repeat bounds

A combined `(phrase, passphrase, path)` triple is the unit of disjointness; mechanism/rule disjointness is required, vocabulary sharing is allowed. Never repeat:

1. Any Rounds 1–5 family in `data/track-a-visual.md`, including unbounded/bounded phase-4, phase-3, and canonical-mapping families.
2. `R6-A_corkboard`, `R6-E_banner_arith`, `R6-B_counts_dups`, `R6-C_wider_badges`, `R6-D_rebus_len_ltr`, `R6-G_unordered`; the 42 derivation modes on their Tier-B1/Tier-B2 slices; the 19 non-empty R6 passphrases on the Tier-B3 stratified slice; and the two Stage-0 probes (`r6_s0_cork_direct`, `r6_s0_hint1_badges`).
3. Full 11! with `w1=duck` on the three synonym-resolved sets `pineapple_fruit`, `shaker_mix`, `sombrero_hat` (~24.8M derivations, `6cd326b`, `data/round6-paradigm-shift.md §6.4`).
4. The French A3b passphrase slice (20k × 25 × 3 = 1.5M derivations) and any non-English BIP39 mnemonic (L3 closed language-list-wide: 1/11 anchors in French, 0/11 in every other installed language list).
5. The DTMF/Morse/spectrogram/speech-classification audio pass (`analyze/round7_media_audio.py`) and the active `round8-asr-audio` order's ASR modality.
6. The single-frame (24 segments / 25 nodes / 20 odd-degree) and multi-frame (654 segments / 55 nodes / 102 edges / 2 components / 32 odd-degree) Hough red-string pass. Card-level segmentation + multi-frame linking is a **new** mechanism, not another Hough pass.
7. The no-auth X reply-thread probe (`analyze/round7_replies_verify.py`, L4 descheduled, `cbc5255`) unless authenticated read-only X access or a new contextual clue source appears.
8. `sweep.sh` (invalid `solana-keygen recover` flag), any fund transfer, and any credential purchase/creation.

---

## 3. The 14-card Evidence Corkboard pool

14 cards, 12 needed; two tags have two cards; tag 6 is occluded. 11 cards are exact BIP39 words; 3 are non-BIP39.

| Tag | Card object | BIP39? | Notes |
|---|---|---:|---|
| 1 | senior | yes | author-confirmed (Tweet #2) |
| 2 | trophy | yes | non-BIP39 alternatives: `cup`, `prize` |
| 3 | duck | yes | sticky note: "start with the duck" |
| 4 | alien | yes | CCTV: alien stole the globe |
| 5 | horn | yes | author-confirmed |
| 6 | key | yes | occluded by Panda; tag 6 is the missing/occluded slot |
| 7 | army | yes | author-confirmed; duplicate tag 7 |
| 7 | cocktail shaker | no | non-BIP39; Scene 4 bubbles/foam/mix |
| 8 | pineapple | no | non-BIP39; `1+7=8` motif |
| 9 | menu | yes | author-confirmed |
| 10 | sombrero | no | non-BIP39; `hat`/`sun`/`festival` alternatives |
| 11 | cactus | yes | |
| 12 | skate | yes | duplicate tag 12 |
| 12 | globe | yes | CCTV: globe stolen; alternatives `world`, `earth`, `planet`, `orbit` |

Exact 11-word fixed core: `senior, trophy, duck, alien, horn, key, army, menu, cactus, skate, globe`.
Non-BIP39 cards: `pineapple` (8), `sombrero` (10), `cocktail shaker` (7).
Duplicate tags: `7` = `army` + `cocktail shaker`; `12` = `skate` + `globe`.

### 3.1 The 7-badge set in `puzzle.jpg`

Exactly 7 white circular badges, digits `1,3,4,5,6,9,12`. Digits `2,7,8,10,11` are absent in that style.

| Digit | Center (1280 px) | Object (VLM consensus) | Notes |
|---:|---:|---|---|
| 1 | (1162,448) | parrot / framed art | |
| 3 | (282,593) | guitar / leaf | |
| 4 | (46,656) | panda (not cat) | "not the cat" |
| 5 | (1224,769) | pineapple / book | sharpest discriminator |
| 6 | (517,686) | PC tower / scissors | |
| 9 | (1067,944) | shoe / sock / duck / cactus | |
| 12 | (157,817) | trophy / cup | |

`puzzle_1200.jpg` has the same 7 badges at 0.9375-scaled coordinates and no extra content. The badge set is an anchor set, not a complete 12-word set; the 5 missing badge numbers and their objects are unresolved.

---

## 4. 11! and 12! arithmetic

- `11! = 39,916,800` raw permutations per pinned 12-word set with `w1=duck`.
- BIP39 12-word checksum validity ≈ `1/16` → `2,494,800` checksum-valid per set (empirically `2,494,861` / `2,496,127` / `2,497,026` in `1-1-execute`).
- 3 primary paths (`m/44'/501'/0'/0'`, `m/44'/501'/0'`, `raw:seed[:32]`) → `7,484,400` derivations per set; Tier B 39 modes on top 20k/set adds `780,000` derivations.
- 3 exhausted sets → `119,750,400` raw / `7,488,014` valid / `7,487,000` unique / `24,804,042` derivations → **0 matches**.
- Measured throughput: R6 Tier A `1,376,352` derivs / `67.4 s` ≈ `20,420` derivs/s ≈ `6,807` valid phrases/s on 10 cores; R7 pinned-set 11! ≈ `5,450` valid phrases/s (slower with manifest dedup).
- **`12! = 479,001,600` raw; `/16 = 29,937,600` checksum-valid; ×3 = `89,812,800` derivations per set.** At `6,807` valid/s ≈ `4,397 s` (≈73 min); at the measured R7 `5,450` valid/s ≈ `5,492 s` (≈92 min). A `7,200 s` cap covers one full set; `3,600 s` covers ≈`19.6M–24.5M` valid phrases (≈65.5–81.9% of 29,937,600). One set only per invocation; never auto-expand to a second set.

## 5. Unpinned-set fallback

If the exact 12-word set cannot be pinned by Phase 2/3/4 evidence, **do not run 11! or 12!**:

1. Run the bounded pinning sweep: `C(14,12) = 91` drop-2 subsets × up to 3 synonym/duplicate-tag resolutions × 2048 completions on the highest-evidence set(s), Tier A only (3 primary paths, no 42-mode expansion). Cap at ≤2M phrases and ≤300 s.
2. If a set has 12 pinned words (11 plus one resolved synonym/duplicate-tag 12th) and is not one of the three 11!-exhausted sets: run 11! with `w1=duck` if the duck pin is confirmed, or 12! with `--pin none` if the duck pin is ambiguous. For a set that is one of the three exhausted sets, 11! with `w1=duck` is already negative, so 12! with `--pin none` runs only with explicit acceptance of the disclosed 1/12 re-derivation (see Phase 5 G3); do not run 12! silently.
3. If still unpinned after graph/OCR/ASR re-pinning, record the exact ambiguous cards/slots and stop the permutation track. Never fall back to a wider 14-choose-12 Cartesian product — that duplicates `R6-A`.

---

## 6. Six-phase summary (one primary command per phase)

| # | Phase | Lead | Entry point / command | Hard budget | Stop / deschedule |
|---|---|---|---|---|---|
| 1 | Baseline freeze, claim map, premise gates | all (review) | `git -C /Users/user/m0n3r0/x-seedphrase-challenge log --oneline -5 cbc5255` | 0 derivations, ≤120 s | Stop all on an exact match; do not duplicate `round8-asr-audio` |
| 2 | Card-level red-string graph segmentation + multi-frame linking (R7-D D1) | 1 | `python3 analyze/round8_redstring_graph.py --frames analyze/out/r7/frames --min-cards 12 --max-seconds 600` | ≤600 s, ≤O(1k) exact checks, 0 bulk derivations | Deschedule if <12/14 cards segment or no consistent multi-frame edge; stop all on match |
| 3 | Every-frame OCR on both official videos to pin the exact 12-word set (R7-C C2 / R7-D D2) | 2 | `python3 analyze/round8_everyframe_ocr.py --media analyze/out/r7 --fps 1 --max-seconds 900` | ≤900 s, ≤200k derivations | Deschedule if no new BIP39 word / no 12-word pin; stop all on match |
| 4 | Integrate active `round8-asr-audio` findings (no ASR here) | 4 | `python3 analyze/round8_integrate_asr.py --report analyze/out/r8/asr_report.json --verify-exact` | ≤300 s, ≤500k derivations (0 if ASR negative) | Deschedule/park if ASR order has not reported or reports no new word/passphrase; stop all on match |
| 5 | Conditional 12! without duck pin on ONE pinned set | 3 | `python3 analyze/round7_permute_verify.py --set <pinned_set> --pin none --max-seconds 7200 --workers 10` | ≤7,200 s, ≤90,592,800 derivations (89,812,800 Tier A + 780,000 Tier B) | Skip unless exact 12-word pin AND ambiguous duck pin; on an exhausted set only with explicit acceptance of the disclosed 1/12 re-derivation; stop all on match; no second set |
| 6 | Record, commit, deschedule logic | record/commit | `git add brain/plans/round8-disjoint-frontier brain/plans/index.md && git commit -m "docs(round8): record disjoint frontier results and handoff"` | 0 derivations, ≤300 s | Stop all if a match is reported; never commit seeds/keys/keypairs |

Phases 1–4 are evidence/pinning phases with strict derivation caps; Phase 5 is the single brute-force phase and is premise-gated on both an exact 12-word pin and a failed/ambiguous `w1=duck` assumption. Phase 6 is the record/commit handoff.

---

## 7. Handoff card (no rediscovery)

### 7.1 Exact paths, branches, commits, CLI

- Repo root: `/Users/user/m0n3r0/x-seedphrase-challenge`
- Planning worktree: `.worktrees/1-0-task` (branch `1-0-task`, base `507cad1`; `origin/1-0-task` is `9c2043d`, a divergent duplicate of `507cad1`)
- Review stage (this session): branch `1-1-task`, worktree `.worktrees/1-1-task`, session `1-1-task-20270101-085030-e4f7ee`; the plan was authored under `1-0-task` and committed at `c7cdccd` on `main`/`1-1-task`
- Round 7 baseline commits: `ab3a392` (R6 Stage 1), `43738ce` (R7 design, design-only), `507cad1` (Round 7 frontier plan), `996c3f6` (11!/audio/French engines), `6cd326b` (R7 execution counts + §6.4), `8fb3620`, `103cfa1`, `cbc5255` (L4 cap-gap + Phase 6 handoff; base of `round8-asr-audio`)
- Authoritative records: `brain/learnings/seedphrase-challenge-round7.md`, `data/round6-paradigm-shift.md §6.3–6.4`, `data/round7-paradigm-shift.md`, `brain/plans/round7-frontier/{overview,phases,review}.md`
- Verifier CLI: `analyze/verify.py` — `verify.py w1 ... w12 [passphrase] [path]`; SLIP-0010 `m/44'/501'/0'/0'` by default, plus `m/44'/501'/0'` and non-hardened variants; exact 32-byte pubkey equality only.
- Bulk engines: `analyze/round6_verify.py --self-test --dry-run --tier --family --max-seconds --workers --pp-limit`; `analyze/round7_permute_verify.py --selftest --capture-only --sets <label> --pin duck|none --max-seconds --workers` (capture-only 917,196-entropy zero-repeat manifest, Tier A 3 primary paths, Tier B 39 modes on top N).
- Media/ASR: local gitignored frames/WAVs under `analyze/out/r7/`; logs `analyze/out/r7_permute.log`, `analyze/out/r7_french.log`, `analyze/out/r7_replies.log`; match file `analyze/out/r7/found.txt` (gitignored).

### 7.2 Forbidden actions

- No derivations, brute force, media re-fetch, ASR, OCR, or `sweep.sh` in this planning stage.
- No `data/` or `analyze/` modifications in this stage; commit only `brain/plans/round8-disjoint-frontier/*` and `brain/plans/index.md`.
- Never commit seed phrases, private keys, keypair files, `.env`, or credentials; never print/commit a token or a phrase even if a future stage finds one — record a redacted reference and keep secrets out of git.
- Never mark `todos.md` `#1` `[x]` without an exact verified pubkey match.
- Do not duplicate `round8-asr-audio` (ASR) or any item in §2 do-not-repeat bounds.

---

## 8. Acceptance

- [x] Six phases max (6), each with hypothesis, one command/entry point, candidate-set construction, hard budget, exact SLIP-0010 verification, deschedule/stop rule.
- [x] Explicit do-not-repeat bounds, 14-card pool, 7-badge set, 11!/12! arithmetic, unpinned-set fallback.
- [x] Four candidate leads evaluated with premise gates in `review.md`; non-disjoint/closed leads discarded.
- [x] Active `round8-asr-audio` claim respected; integration planned, not duplicated.
- [x] `git status` shows only `brain/plans/round8-disjoint-frontier/*` and `brain/plans/index.md` changes; no `data/`, `analyze/`, or secrets.
- [x] Conventional commit message and `stage_yield` emitted for session `1-0-task-20270101-084738-223b57`.
