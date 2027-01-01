# Round 7 Frontier Plan — Review/Record/Handoff + Unclaimed Leads

**Status:** Phase 3 closeout (0-derivation no-op) + Phase 4 executed (0 derivations, recorded capability gap) + Phase 6 handoff recorded by order `1-0-execute` / session `1-0-execute-20270101-083914-0f12d8`. Only Phase 5 (12! without duck pin) remains gated/skipped; no derivations, brute force, media re-fetch, or sweeps were run in this stage.
**Target:** `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`
**Closeout (Phase 3 / L3):** CLOSED — exhausted by `1-1-execute` (commit `6cd326b`, `data/round6-paradigm-shift.md` §6.4, `brain/learnings/seedphrase-challenge-round7.md` §5, `analyze/out/r7_french.log`). A3a premise failure (only `globe` of 11 anchors in the French BIP39 list) and A3b full negative (20,000 English phrases × 25 French passphrases × 3 paths = `1,500,000` derivations, `447.0 s`, 0 matches). No disjoint L3 slice survives: an independent check of all installed BIP39 language lists found 1/11 anchors in French and 0/11 in every other non-English list. Do NOT re-run `analyze/round7_french_verify.py`'s default A3a/A3b path. Only Phase 4 (L4) and Phase 6 (handoff) remain active in this pipeline; Phase 5 stays gated/skipped.
**Success definition:** exact BIP39 → SLIP-0010 Ed25519 Solana pubkey equality with the target. No partial, visual, or probabilistic match counts.
**Baseline:** R6 Stage 1 = `4,924,128` derivations across 42 Solana modes and 19 passphrases → 0 exact matches; combined Rounds 1–6 ≈ `43.5M` distinct derivations → 0 matches.
**In-flight owner:** branch `round7-paradigm-shift-1-execute` @ commit `43738ce`, worktree `.worktrees/round7-paradigm-shift-1-execute`, design doc `data/round7-paradigm-shift.md` (families R7-A..R7-E). That order owns R7-A..E. This plan does **not** re-run them.
**This plan's scope:** review/record/handoff for R7-A..E plus the genuinely unclaimed §6.3 frontier — French/non-English BIP39 with a real budget, X reply-thread/contextual clues (authenticated access or a recorded negative), and a conditional 12! fallback without the duck pin.

---

## 1. Why this is not a re-run

The in-flight order has already committed a premise-validated, disjoint R7 design (R7-A premise/passphrases, R7-B 5-cipher tweet as ciphertext, R7-C audio + every-frame OCR, R7-D physical/graph orders + full 11!, R7-E Round-1 wallet index lattice). Its Stage 1 is the next execution step.

Round 6 already exhausted, and this plan must never repeat:

- `R6-A_corkboard`, `R6-E_banner_arith`, `R6-B_counts_dups`, `R6-C_wider_badges`, `R6-D_rebus_len_ltr`, `R6-G_unordered`;
- the 42 derivation modes on the R6 Tier-B1/Tier-B2 slices;
- the 19 non-empty R6 passphrases on the Tier-B3 stratified slice;
- the two Stage-0 sanity probes (`r6_s0_cork_direct`, `r6_s0_hint1_badges`);
- Rounds 1–5 families, including the unbounded/bounded phase-4, phase-3, and canonical-mapping families logged in `data/track-a-visual.md`.

A combined `(phrase, passphrase, path)` triple is the unit of disjointness. Sharing vocabulary is allowed; sharing a mechanism/rule is not.

---

## 2. The four unsearched §6.3 leads — claimed vs. unclaimed

| Lead | Sub-leads | Owner in in-flight R7 design | This plan |
|---|---|---|---|
| **L1 — Exact 12-word set + full 11! ordering** | D1 physical/graph orders; D2 set pinning; D3 11! per pinned set | R7-D (D1–D3) | Review/record only; Phase 5 is a conditional 12! fallback, not a re-run of 11! |
| **L2 — Media forensics on the two official videos** | L2a exact red-string graph walk; L2b audio track / speech / Morse / spectrogram; L2c missing/misidentified non-obvious objects + every-frame OCR | R7-D D1 (L2a); R7-C C1 (L2b); R7-C C2 + R7-D D2 (L2c) | Review/record only; no re-run |
| **L3 — Non-English BIP39 wordlists** (`humain` is French for "human") | French/other-language mnemonics; French/non-English passphrases | R7-A A3 exists but is explicitly "documented, not budgeted in the main run" | **CLOSED — Phase 3 exhausted by `1-1-execute` / `6cd326b` (A3a premise failure, A3b 1,500,000 derivs, 0 matches); 0-derivation no-op** |
| **L4 — Multi-word/contextual X reply-thread clues** | Reply threads, quote context, authenticated access | Not covered by R7-A..E | **Phase 4 — unclaimed, with recorded negative if no auth** |

Counting L2 as one media-forensics headline gives four leads (L1–L4); splitting L2 into red-string/audio/missing-objects gives six sub-leads, all mapped above.

---

## 3. Six-phase summary (one command per phase)

| # | Phase | Lead | Entry point / command | Hard budget | Stop / deschedule |
|---|---|---|---|---|---|
| 1 | Review/record in-flight R7 design and freeze claim mapping | all (review) | `git -C /Users/user/m0n3r0/x-seedphrase-challenge show 43738ce:data/round7-paradigm-shift.md` | 0 derivations, ≤120 s | Stop all on an exact match; escalate to full attack if the in-flight order is descheduled/failed |
| 2 | Combined-manifest capture-only preflight (0 PBKDF2/Ed25519) | all (preflight) | `python3 analyze/round7_preflight.py --capture-only --self-test --out analyze/out/r7/manifest.txt --max-seconds 120` | ≤120 s, 0 derivations | Stop and hand off if the manifest is incomplete or the self-test is not 42/42 |
| 3 | **CLOSED (0-derivation no-op) L3:** French/non-English BIP39 — exhausted by `1-1-execute` / `6cd326b` | L3 | none — verify recorded negative (`analyze/out/r7_french.log`, §6.4, `brain/learnings/seedphrase-challenge-round7.md` §5) | 0 derivations, ≤60 s | Do NOT re-run A3a/A3b; descheduled on premise failure (A3a) + full negative (A3b) |
| 4 | **ACTIVE — Unclaimed L4:** X reply-thread / multi-word contextual clues | L4 | `python3 analyze/round7_replies_verify.py --max-seconds 900 --workers 10` | ≤900 s, ≤2M derivations; 0 if no auth/new words | Deschedule if no authenticated access and no new BIP39 word; stop all on a match |
| 5 | **GATED / SKIPPED — Conditional L1 fallback:** 12! without the duck pin (only if the exact 12-word set is pinned) | L1 fallback | `python3 analyze/round7_permute_verify.py --set top1 --pin none --max-seconds 7200 --workers 10` | ≤7200 s, ≤90M derivations for one set | Skip entirely if the exact set is unpinned; stop all on a match; do not auto-expand to more sets |
| 6 | **ACTIVE — Handoff**, record, commit, deschedule logic | record/commit | `git add brain/plans/round7-frontier brain/plans/index.md && git commit -m "docs(round7): plan unclaimed frontier and handoff to in-flight execute"` | 0 derivations, ≤300 s | Stop all if a match is reported; never commit seeds/keys/keypairs |

Phases 1–3 are review/preflight/closeout and cost zero derivations. Phase 4 is the only active brute-force phase (0 derivations if no auth/new words); Phase 5 is gated/skipped. Phase 6 is the record/commit handoff. Only Phase 4 and Phase 6 remain in this pipeline.

---

## 4. Handoff card (for a later cook without rediscovery)

### 4.1 Exact paths, branches, commits

- Repo root: `/Users/user/m0n3r0/x-seedphrase-challenge`
- Planning worktree: `.worktrees/1-0-task` (branch `1-0-task`, base `ab3a392`)
- In-flight execute worktree: `.worktrees/round7-paradigm-shift-1-execute` (branch `round7-paradigm-shift-1-execute`, HEAD `43738ce`)
- In-flight design doc: `data/round7-paradigm-shift.md` in the execute worktree (R7-A..R7-E, premise gates G1–G6, disjointness audit, Stage-1 order)
- R6 baseline doc: `data/round6-paradigm-shift.md` (§4 families, §4.3 modes/passphrases, §6.3 do-not-repeat and remaining frontier)
- Track A record: `data/track-a-visual.md` (badge census, phase-5 negative, remaining unknowns)
- Verifier: `analyze/verify.py` (CLI: `verify.py w1 ... w12 [passphrase] [path]`; SLIP-0010 `m/44'/501'/0'/0'` by default, plus `m/44'/501'/0'` and non-hardened variants)
- Bulk engine: `analyze/round6_verify.py` (`--self-test`, `--dry-run`, `--tier`, `--family`, `--max-seconds`, `--workers`, `--pp-limit`)
- Do **not** run `sweep.sh` (invalid `solana-keygen recover` flag) and do **not** run fund transfers.

### 4.2 The 14-card Evidence Corkboard pool

14 cards, 12 needed, two tags have two cards, tag 6 is occluded. 11 cards are exact BIP39 words; 3 are non-BIP39.

| Tag | Card object | BIP39? | Notes |
|---|---|---:|---|
| 1 | senior | yes | author-confirmed (Tweet #2) |
| 2 | trophy | yes | non-BIP39 alternatives: `cup`, `prize` |
| 3 | duck | yes | clue: "start with the duck" |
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

### 4.3 The 7-badge set in `puzzle.jpg`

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

### 4.4 11! and 12! budget math

- `11! = 39,916,800` raw permutations per pinned 12-word set.
- BIP39 12-word checksum validity ≈ `1/16` → `2,494,800` checksum-valid per set.
- 3 primary paths (`m/44'/501'/0'/0'`, `m/44'/501'/0'`, `raw:seed[:32]`) → `7,484,400` derivations per set.
- 3 pinned sets → `119,750,400` raw, `7,484,400` valid, `22,453,200` derivations.
- Measured R6 Tier A throughput: `1,376,352` derivations / `67.4 s` ≈ `20,420` derivations/s, or `6,807` valid phrases/s on 10 cores.
- 11! on 3 sets: `7,484,400 / 6,807 ≈ 1,100 s` (≈18 min) Tier A. Tier 2 42 modes on top 20k/set: `3 × 20,000 × 42 = 2,520,000` derivations ≈ `41 s` at ~61.5k derivations/s.
- `12! = 479,001,600` raw; `/16 = 29,937,600` valid; ×3 = `89,812,800` derivations per set; at `6,807` valid/s ≈ `4,397 s` (≈73 min) per set. A `7200 s` cap covers one full set; `3600 s` covers ≈`4.65M` valid phrases (≈15.5% of 29.94M).

### 4.5 Fallback if the exact 12-word set cannot be pinned

Do **not** run 11! or 12! on an unpinned set. Instead:

1. Run the bounded pinning sweep: `C(14,12) = 91` drop-2 subsets × up to 3 synonym/duplicate-tag resolutions × 2048 completions on the highest-evidence set(s), Tier A only (3 primary paths, no 42-mode expansion). Cap at ≤2M phrases and ≤300 s.
2. If a set reaches ≥11 pinned words, run its 11! under Phase 5/R7-D rules.
3. If still unpinned after OCR/audio/reply-clue re-pinning, record the exact ambiguous cards/slots and stop the permutation track. Do not fall back to a wider 14-choose-12 Cartesian product — that would duplicate `R6-A`.

### 4.6 Verification and stop conditions

- Verification: `analyze/verify.py` / the bulk engine must derive SLIP-0010 `m/44'/501'/0'/0'` (and `m/44'/501'/0'` where the family specifies it) and compare the 32-byte pubkey to the target address. Only exact equality succeeds.
- Stop all remaining phases on an exact match; record phrase/passphrase/path, update `todos.md` item `#1` to `[x]` only then, and commit evidence without secrets.
- Deschedule (not stop) a phase on a premise failure: missing audio stream, unusable French wordlist/translation set, no authenticated X access and no new BIP39 word, or an unpinned 12-word set for the 12! phase. Record the negative and continue disjoint phases.
- Hard budget exhaustion: deschedule that phase with partial-coverage recorded; do not auto-expand the search space.

---

## 5. Operating rules for this stage

- Planning only: do not run derivations, brute force, media re-fetch, ASR, OCR, or `sweep.sh`.
- Do not modify `analyze/` search outputs or `data/` results. This stage commits only plan/index files.
- Never commit seed phrases, private keys, keypair files, `.env`, or credentials. Never commit a phrase even if a future stage finds one; record a redacted reference and keep secrets out of git.
- Every phase must log `raw / checksum-valid / unique / derivations / seconds / result` and append to the Round 7 record.
- The in-flight R7-A..E sweeps are owned by `round7-paradigm-shift-1-execute`; do not start them from this plan.

---

## 6. Acceptance

- [ ] Six phases documented with hypothesis, one command/entry point, candidate-set construction, hard budget, Ed25519 verification, and deschedule/stop rule.
- [ ] 14-card pool and 7-badge set recorded exactly; 11!/12! arithmetic recorded; unpinned-set fallback recorded.
- [x] Claim mapping shows R7-A..E owned by the in-flight order, L3 CLOSED (exhausted by `6cd326b`), and L4 with a recorded capability gap.
- [ ] `git status` shows only `brain/plans/round7-frontier/*` and `brain/plans/index.md` changes; no `data/` or `analyze/` modifications; no secrets.
- [ ] Commit message conventional; `stage_yield` emitted for session `1-0-task-20270101-071648-ed1816`.

**Phase 3 closeout state:** 0 derivations, no `found.txt` match, no disjoint L3 slice identified; only Phase 4 and Phase 6 remain active in this pipeline.

**Phase 4 / Phase 6 handoff state (order `1-0-execute`):** `analyze/round7_replies_verify.py` implemented and selftest-verified; live run returned exit `3` (no-auth/unavailable), 0 derivations, 0 new BIP39 words, exact endpoint/HTTP log in `review.md` §3.2 and `analyze/out/r7_replies.log`. No `found.txt` match; `todos.md` `#1` stays `[ ]`. L4 is descheduled with a recorded capability gap; Phase 5 (12! without duck pin) remains gated/skipped on an exact pinned 12-word set. Next owner: any future cook with authenticated read-only X access or a new contextual clue source; do not re-run R6-A..G, the 19 R6 passphrases, the A3b slice, or the three pinned-set 11! sweeps.