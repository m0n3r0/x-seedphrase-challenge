# Round 7 Frontier Plan — Review/Record/Handoff + Unclaimed Remainder

**Status:** planning-only. No derivations, brute force, media re-fetch, ASR, OCR, or sweeps were run in this stage.
**Session:** `1-2-task-20270101-082138-163ea4` · **Worktree:** `.worktrees/1-2-task` (branch `1-2-task`, base `507cad1`).
**Target:** `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`
**Success definition:** exact BIP39 → SLIP-0010 Ed25519 Solana pubkey equality with the target. No partial, visual, or probabilistic match counts. Never commit seeds, private keys, or keypair files; never run `sweep.sh` or fund transfers.

**Baseline:** R6 Stage 1 = `4,924,128` derivations across 42 Solana modes and 19 passphrases → 0 exact matches; combined Rounds 1–6 ≈ `43.5M` distinct derivations → 0 matches. `todos.md` item `#1` stays `[ ]` until an exact verified pubkey match.

## 1. In-flight orders — why this is a review/record/handoff plan

Two Round 7 orders are **actively producing brute-force results** at planning time, so this plan does not duplicate their sweeps:

| Order / branch | Worktree | Owner & live work | Logs / record |
|---|---|---|---|
| `round7-paradigm-shift-1-execute` | `.worktrees/round7-paradigm-shift-1-execute` | Design `43738ce` (`data/round7-paradigm-shift.md`, R7-A..R7-E). Completed: R7-B (`76,863` streams / `4,018` valid / `168,756` derivs, no match), R7-C (`756` phrases / `31,752` derivs, no match; new BIP39 word `gain`). **Active:** `python3 analyze/round7_verify.py --family d --max-seconds 1500 --workers 9 --d-sets bubble` (R7-D permutation sweep; ≥10M raw / 624,593 valid reached). Also hosts the active **independent-review stage** and its pending **record stage** for backlog `#1`. | `analyze/out/r7/`, `/Users/user/.hermes/cache/scratch/r7/{b,c,d}_run.log,d_bubble.log` |
| `1-1-execute` | main checkout (`brain/learnings/seedphrase-challenge-round7.md`, `data/round6-paradigm-shift.md §6.4`) | Unclaimed-frontier execution: capture-only `917,196` manifest; full 11! on 3 pinned sets with `w1=duck` (`pineapple_fruit`, `shaker_mix` complete with 0 matches; `sombrero_hat` **PARKED / IN FLIGHT** via `analyze/round7_permute_verify.py --sets pineapple_fruit,shaker_mix,sombrero_hat --pin duck --workers 10 --tier2-cap 20000 --max-seconds 2400`, with a duplicate writer race to resolve); audio DTMF/Morse scan (0 DTMF; **"0 Morse" PARKED as a false negative from a timing bug**; ASR not installed); Hough red-string counts **PARKED as unverifiable**; French A3a descheduled, A3b `20k × 25 × 3 = 1,500,000` derivs / 24 distinct passphrases, 0 matches. | `analyze/out/r7/`, `brain/learnings/seedphrase-challenge-round7.md`, independent audit `data/round7-independent-review.md` (`3b308ee`) |

**Independent audit (`3b308ee`, `data/round7-independent-review.md`): VERDICT BLOCKED** on parked claims and inaccurate bounds. Two pinned 11! sets and French A3b are honest, complete negatives; no exact match exists anywhere in the executed work. The pending record stage for backlog `#1` must resolve the parked claims before any further descheduling; this plan preserves that gate and does not duplicate it.

**Claim boundary:** R7-A..R7-E and the already-executed 1-1-execute slices are owned by those orders. This plan is strictly (a) review/record/handoff of them and (b) the genuinely unclaimed remainder. Its own brute-force phases are premise-gated and additive, never overlapping an in-flight `(phrase, passphrase, path)` triple.

### Do-not-repeat ledger (freeze before any later sweep)
- Rounds 1–5 families in `data/track-a-visual.md`; Stage-0 probes `r6_s0_cork_direct`, `r6_s0_hint1_badges`.
- `R6-A, R6-B, R6-C, R6-D, R6-E, R6-G`, the 42 modes on R6 Tier-B1/B2 slices, and the 19 passphrases on the R6 Tier-B3 slice (`data/round6-paradigm-shift.md §6.3`).
- R7-A..R7-E mechanisms once their logged negatives are recorded (`data/round7-paradigm-shift.md`), including R7-D `bubble` while active.
- 1-1-execute **confirmed** bounds: `pineapple_fruit` and `shaker_mix` 11! with `w1=duck` (Tier A 3 primary paths + Tier B 39 remaining modes = 42 total on top 20k/set); French A3a (premise failure) and A3b `20k × 25 × 3` (24 distinct passphrases). **NOT exhausted / do not fence off:** `sombrero_hat` 11! (in flight, incomplete), the buggy "0 Morse" audio pass (requires corrected timing `i*h/sr`), and the ad-hoc Hough counts (no reproducible artifact).

---

## 2. The four unsearched §6.3 leads — claimed vs. unclaimed

| Lead | Sub-leads | In-flight owner / status | This plan |
|---|---|---|---|
| **L1 — Exact 12-word set + full 11! ordering** | D1 physical/graph orders; D2 set pinning; D3 11! per pinned set | R7-D D1–D3 (active `bubble`); 1-1-execute completed 2 of 3 pinned sets with `w1=duck`, 3rd (`sombrero_hat`) **PARKED / in flight** | Review/record only; **Phase 6** conditional 12! without the duck pin + unpinned-set fallback |
| **L2 — Final-hint video re-inspection** | L2a exact red-string graph walk; L2b audio track / speech / Morse / spectrogram; L2c missing/misidentified objects + every-frame OCR | R7-D D1 (L2a Hough, unverifiable); R7-C C1/C2 (audio pass, every-frame OCR, new word `gain`); 1-1-execute DTMF/Morse (Morse false negative) + Hough (no artifact) | Review/record; **Phase 4** corrected Morse timing + ASR transcript + card-level graph segmentation with persisted artifacts |
| **L3 — Non-English BIP39 wordlists** (`humain` is French for "human") | French mnemonic; French/non-English passphrases | R7-A A3 unbudgeted; 1-1-execute A3a **descheduled on premise failure** (only `globe` of 11 anchors in French BIP39 list), A3b negative | **Phase 3** review/record of the deschedule and negative; no repeat |
| **L4 — Multi-word/contextual X reply-thread clues** | Reply threads, quote context, authenticated access | Not covered by R7-A..E | **Phase 5** unclaimed, with recorded negative if no auth/new words |

---

## 3. Six-phase summary (one command per phase)

| # | Phase | Lead | Entry point / command | Hard budget | Stop / deschedule |
|---|---|---|---|---|
| 1 | Review/record in-flight R7-A..E and freeze claim mapping | all (review) | `git -C /Users/user/m0n3r0/x-seedphrase-challenge show 43738ce:data/round7-paradigm-shift.md` | 0 derivations, ≤120 s | Stop all on exact match; escalate to full attack only if both in-flight orders are descheduled/failed |
| 2 | Verify/record combined `917,196` entropy manifest + 42/42 self-test | all (preflight) | `python3 analyze/round6_verify.py --dry-run --self-test` | 0 derivations, ≤120 s | Stop and hand off if dry-run baseline or 42/42 parity fails; manifest is already built by in-flight orders |
| 3 | Review/record 1-1-execute frontier results and parked claims (pinned 11!, L3 French, audio, Hough) | L1/L2/L3 | `git -C /Users/user/m0n3r0/x-seedphrase-challenge diff data/round6-paradigm-shift.md` | 0 new derivations, ≤180 s | Stop all on exact match; deschedule L3 permanently on recorded premise failure; do not fence off parked claims |
| 4 | Unclaimed L2 remainder: corrected Morse + ASR speech transcript + card-level red-string graph | L2 | `python3 analyze/round7_asr_graph.py --max-seconds 900 --workers 4` (new script contract, `phases.md §4`) | ≤900 s, ≤0.5M derivations; 0 if ASR unavailable | Deschedule if no ASR engine or no audio stream; stop all on match |
| 5 | Unclaimed L4: X reply-thread / multi-word contextual clues | L4 | `python3 analyze/round7_replies_verify.py --max-seconds 900 --workers 10` (new script contract, `phases.md §5`) | ≤900 s, ≤2M derivations; 0 if no auth/new words | Deschedule if no authenticated access and no new BIP39 word; stop all on match |
| 6 | Conditional L1 fallback: 12! without duck pin + unpinned-set fallback | L1 fallback | `python3 analyze/round7_permute_verify.py --set top1 --pin none --max-seconds 7200 --workers 10` | ≤7,200 s, ≤90M derivations for one set | Skip entirely if exact set unpinned; run bounded pinning fallback first; stop all on match; do not auto-expand to more sets |

Phases 1–3 cost zero new derivations. Phases 4–6 are the only brute-force phases and each is premise-gated. No phase starts while concurrency is 4/4.

---

## 4. Scheduling & pipeline preservation (binding)

- **Preserve the active independent-review stage and its pending record stage for backlog `#1`.** Two cook processes are running in `.worktrees/round7-paradigm-shift-1-execute`; do not kill, preempt, or duplicate them, and do not orphan the review gate. The independent audit (`3b308ee`, `data/round7-independent-review.md`) is **BLOCKED** on parked claims; the pending record stage must resolve `sombrero_hat` completion (including the duplicate writer race), the corrected Morse detector, and the persisted red-string artifact before any further descheduling, then emit `stage_yield` for its order.
- **One-order-per-plan:** this document is the sole Round 7 frontier plan. Do not spawn a second plan/order or a second brute-force cook for the same frontier.
- **Never-block-on-the-human:** proceed autonomously with recorded decisions; no permission wait on the human.
- **Cost-aware-delegation:** at 4/4 concurrency with two active brute-force sweeps, add **zero** new cooks. This planning stage is documentation-only (0 derivations, ≤300 s total).
- **Verification invariant for every brute-force phase:** derive SLIP-0010 `m/44'/501'/0'/0'` (plus `m/44'/501'/0'` and `raw:seed[:32]` on Tier A; 42 modes on Tier 2) and compare the 32-byte Ed25519 pubkey to `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`. Only exact equality succeeds. Log `raw / checksum-valid / unique / derivations / seconds / result` per slice.

---

## 5. Handoff card (for a later cook without rediscovery)

### 5.1 Exact paths, branches, commits
- Repo root: `/Users/user/m0n3r0/x-seedphrase-challenge`
- Planning worktree: `.worktrees/1-2-task` (branch `1-2-task`, base `507cad1`)
- In-flight R7 design/execute: `.worktrees/round7-paradigm-shift-1-execute` (branch `round7-paradigm-shift-1-execute`, design `43738ce`, doc `data/round7-paradigm-shift.md`)
- 1-1-execute record: `brain/learnings/seedphrase-challenge-round7.md` + `data/round6-paradigm-shift.md §6.4` (main checkout)
- Independent audit: `data/round7-independent-review.md` + `brain/learnings/seedphrase-challenge-round7-review.md` (commit `3b308ee`, branch `1-2-task`) — BLOCKED verdict and parked-claim list
- R6 baseline: `data/round6-paradigm-shift.md` (§4 families, §4.3 modes/passphrases, §6.3 do-not-repeat and remaining frontier)
- Track A record: `data/track-a-visual.md` (badge census, phase-5 negative, remaining unknowns)
- Verifier: `analyze/verify.py` (CLI: `verify.py w1 ... w12 [passphrase] [path]`; SLIP-0010 `m/44'/501'/0'/0'` by default)
- Bulk engines: `analyze/round6_verify.py` (`--self-test`, `--dry-run`, `--max-seconds`, `--workers`), `analyze/round7_verify.py` (R7-A..E), `analyze/round7_permute_verify.py` (pinned-set 11!/12!), `analyze/round7_french_verify.py`, `analyze/round7_media_audio.py`
- Logs: `analyze/out/r7/` and `/Users/user/.hermes/cache/scratch/r7/` (gitignored; `found.txt` written only on a match)
- Do **not** run `sweep.sh` (invalid `solana-keygen recover` flag) and do **not** run fund transfers.

### 5.2 The 14-card Evidence Corkboard pool
14 cards, 12 needed; two tags have two cards, tag 6 is occluded. 11 cards are exact BIP39 words; 3 are non-BIP39.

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
Non-BIP39 cards: `pineapple` (8), `sombrero` (10), `cocktail shaker` (7). Duplicate tags: `7` = `army` + `cocktail shaker`; `12` = `skate` + `globe`.

### 5.3 The 7-badge set in `puzzle.jpg`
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

### 5.4 11! and 12! budget math
- `11! = 39,916,800` raw permutations per pinned 12-word set with `w1=duck` fixed.
- BIP39 12-word checksum validity ≈ `1/16` → `~2,494,800` checksum-valid per set (measured `2,494,861` / `2,496,127` on the first two 1-1-execute sets).
- 3 primary paths (`m/44'/501'/0'/0'`, `m/44'/501'/0'`, `raw:seed[:32]`) → `~7,484,400` derivations per set; Tier 2 (39 remaining modes = 42 total on top 20k) adds `780,000` derivations/set.
- 3 pinned sets → `119,750,400` raw / `~7.48M` valid / `~22.45M` Tier-A derivations; measured 1-1-execute runtime `623.9s` + `904.3s` for the first two sets (~5,450 valid phrases/s on 10 cores under contention).
- `12! = 479,001,600` raw; `/16 = 29,937,600` valid; ×3 = `89,812,800` derivations per set; at `6,807` valid/s ≈ `4,397 s` (≈73 min) per set. A `7,200 s` cap covers one full set; `3,600 s` covers ≈`4.65M` valid phrases (≈15.5% of 29.94M).

### 5.5 Fallback if the exact 12-word set cannot be pinned
Do **not** run 11! or 12! on an unpinned set. Instead:
1. Run the bounded pinning sweep: `C(14,12) = 91` drop-2 subsets × up to 3 synonym/duplicate-tag resolutions × 2048 completions on the highest-evidence set(s), Tier A only (3 primary paths, no 42-mode expansion). Cap at ≤2M phrases and ≤300 s.
2. If a set reaches ≥11 pinned words, run its 11! under Phase 6/R7-D rules.
3. If still unpinned after OCR/ASR/reply-clue re-pinning, record the exact ambiguous cards/slots and stop the permutation track. Do not fall back to a wider 14-choose-12 Cartesian product — that would duplicate `R6-A`.

### 5.6 Verification and stop conditions
- Verification: exact SLIP-0010 Ed25519 pubkey equality to `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`. Only exact equality stops the work; record phrase/passphrase/path redacted (no secrets committed) and update `todos.md` `#1` to `[x]` only then.
- Deschedule (not stop) a phase on a premise failure: no ASR engine / no audio stream, no authenticated X access and no new BIP39 word, or an unpinned 12-word set for the 12! phase. Record the negative and continue disjoint phases.
- Hard budget exhaustion: deschedule that phase with partial coverage recorded; do not auto-expand the search space.

---

## 6. Operating rules for this stage
- Planning only: do not run derivations, brute force, media re-fetch, ASR, OCR, or `sweep.sh`.
- Do not modify `analyze/` search outputs or `data/` results in this worktree. Commit only `brain/plans/round7-frontier/*`.
- Never commit seed phrases, private keys, keypair files, `.env`, or credentials.
- Emit `noodle event emit --session 1-2-task-20270101-082138-163ea4 stage_yield ...` after committing the plan files.

## 7. Acceptance
- [ ] Six phases documented with hypothesis, one command/entry point, candidate-set construction, hard budget, Ed25519 verification, and deschedule/stop rule.
- [ ] 14-card pool and 7-badge set recorded exactly; 11!/12! arithmetic recorded; unpinned-set fallback recorded.
- [ ] Claim mapping shows both in-flight orders owned externally, L3 descheduled on premise failure, L4 and L2 (corrected Morse/ASR/card-level graph) explicitly unclaimed, parked claims not fenced off, and active independent-review + pending record stage preserved.
- [ ] `git status` shows only `brain/plans/round7-frontier/*` changes; no `data/` or `analyze/` modifications; no secrets.
- [ ] Conventional commit message; `stage_yield` emitted for session `1-2-task-20270101-082138-163ea4`.
