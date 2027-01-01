# Round 7 Review Memo — In-Flight R7-A..E, 1-1-execute Results, and Unclaimed Frontier

**Status:** review/record only; no derivations or brute force run for this memo.
**Session:** `1-2-task-20270101-082138-163ea4` · **Worktree:** `.worktrees/1-2-task` (base `507cad1`).
**Reviewed artifacts:** commit `43738ce` (`data/round7-paradigm-shift.md`, R7-A..R7-E), 1-1-execute record (`brain/learnings/seedphrase-challenge-round7.md`, `data/round6-paradigm-shift.md §6.4`), and live process/log state.

---

## 1. What the in-flight orders own (do not duplicate)

| Owner | Family / slice | Status at review |
|---|---|---|
| `round7-paradigm-shift-1-execute` @ `43738ce` | R7-A premise/passphrase expansion | Design committed; A3 French unbudgeted, later descheduled by 1-1-execute |
| " | R7-B 5-cipher tweet as route/Vigenere/Quagmire | **Complete:** `76,863` streams / `4,018` valid / `168,756` derivs, 0 matches (`b_run.log`) |
| " | R7-C audio + every-frame OCR | **Complete:** `756` phrases / `31,752` derivs, 0 matches; new BIP39 word `gain` (`c_run.log`) |
| " | R7-D physical/graph + 11! | **Active:** `analyze/round7_verify.py --family d --max-seconds 1500 --workers 9 --d-sets bubble` (≥10M raw / `624,593` valid, `1,541,292` seen); earlier `d_run.log` hit a BrokenPipeError |
| " | R7-E Round-1 wallet index lattice | Design committed |
| " | Independent-review stage + pending record stage for backlog `#1` | **Active** (two cook processes in this worktree); must not be killed, preempted, or duplicated |
| `1-1-execute` (main checkout) | Capture-only combined manifest | **Complete:** `917,196` unique entropies (`458,412` prior + `458,784` R6 new) |
| " | Pinned-set 11! with `w1=duck` on 3 synonym sets | `pineapple_fruit` (`2,494,861` valid, `623.9s`) and `shaker_mix` (`2,496,127` valid, `904.3s`) **complete, 0 matches**; `sombrero_hat` **PARKED / IN FLIGHT** (header-only log line, duplicate PID writer race) |
| " | Audio DTMF/Morse/spectrogram | **0 DTMF honest**; **"0 Morse" PARKED** (timing bug in `round7_media_audio.py:125-127`); ASR not installed |
| " | Hough red-string reconstruction | **PARKED — unverifiable** (no persisted script or structured artifact for the 24/25/20 or 654/55/102/2/32 counts) |
| " | French A3a / A3b | A3a **descheduled** (premise failure); A3b `20k × 25 × 3 = 1,500,000` derivs / 24 distinct passphrases, `447.0s`, 0 matches |

**Independent audit (`3b308ee`, `data/round7-independent-review.md`): VERDICT BLOCKED** on parked claims and inaccurate bounds. No exact match exists anywhere in the executed work; exact-match path and secrets scan are clean. The pending record stage for backlog `#1` must resolve the three parked claims before any further descheduling.

The genuinely unclaimed remainder is therefore: **L2 corrected Morse + ASR transcript + card-level red-string graph (with persisted artifacts)**, **L4 X reply-thread/contextual clues**, and the **conditional 12! without the duck pin** (plus its unpinned-set fallback). L3 is closed on a recorded premise failure.

---

## 2. Review findings and corrections

### F1 — R7-D budget arithmetic is wrong (corrected in `overview.md §5.4`)
R7-D D3 says "~30M raw, ~10M valid, ~30–40 min" for three pinned sets. Actual 11! math: `39,916,800` raw/set; `/16 ≈ 2,494,800` valid/set; ×3 primary paths = `7,484,400` derivations/set. 3 sets: `119,750,400` raw / `~7.48M` valid / `~22.45M` derivations. Measured 1-1-execute runtime for two sets was `623.9s + 904.3s` under CPU contention; the doc's "~30M/~10M" understates raw by ~4× and valid by ~2.2×.

### F2 — The 12! fallback is uncosted
`12! = 479,001,600` raw / `29,937,600` valid / `89,812,800` derivations (3 paths) per set; at `6,807` valid/s ≈ `4,397 s` (≈73 min)/set. A `7,200 s` cap covers one full set; `3,600 s` covers ≈15.5%. Phase 6 makes it explicit, one-set-only, and conditional on the exact set being pinned.

### F3 — R7-A3 French is resolved as a premise failure
1-1-execute verified the French BIP39 list: only `globe` of the 11 exact anchors exists; `mix`, `hat`, `canard`, and shaker synonyms are absent. A3a (French mnemonic) is descheduled; A3b (English seed + 25 French passphrases on top-20k R6 phrases) returned 0 matches. Do not repeat either slice.

### F4 — X reply-thread lead is still absent
R6 §1.2 records `api.fxtwitter.com/.../replies` as parent-only without X auth. R7-A..E does not include a reply-thread/contextual-clue family. Phase 5 adds retrieval with a recorded negative if no authenticated read access exists; it does not purchase access or commit tokens.

### F5 — Combined-manifest capture-only is now built and verified
The `917,196` entropy manifest (`458,412` prior + `165,940` distinct R6 new after intra-R6 dedup) was built by both in-flight orders in 30–41 s. Phase 2 is a read-only `--dry-run --self-test` verification of `raw=7,642,424 valid=477,151 tierA_unique=458,784 planned_derivs=4,924,128` and `42/42` mode parity, not a rebuild.

### F6 — Media 404 fallback is resolved; Morse timing bug, ASR gap, and unverifiable Hough
R7 §0 recorded `pbs.twimg.com/...H0VkB2cHjIxNcHpl.mp4?name=orig` → 404, but usable MP4/WAV files were obtained by the in-flight orders. The independent audit (`3b308ee`) found that `round7_media_audio.py:125-127` computes Morse run times from frame indices `start/sr`, `i/sr` at a 10 ms hop (`h=int(0.010*sr)`), compressing durations ~160× at 16 kHz; "0 Morse" is a false negative and needs a corrected detector (`i*h/sr`). `whisper`, `faster_whisper`, `soundfile`, `librosa` are absent, so speech *content* was not transcribed. The Hough counts have no persisted script/artifact. Phase 4 addresses all three with persisted outputs under `analyze/out/r7/`.

### F7 — R7-B is a new mechanism but shares the 63-token stream
R7-B treats the raw 63-token family sequence as a route/Vigenere/Quagmire ciphertext; R4 did word substitution on 22 plaintext windows × 9 paths. Mechanisms are disjoint; R7-B completed with 0 matches.

### F8 — Premise gates G1–G6 status
- G1 (valid BIP39 premise) supported: 756-derivation canonical-vector check, 42/42 self-test.
- G2 (12-word set from 14 cards/7 badges) is the core assumption; F1/F2 and the unpinned-set fallback protect against running 11!/12! without a pinned set.
- G3 (`w1=duck`) is the weakest; 1-1-execute exhausted 11! on 3 pinned sets with this pin, and Phase 6 tests 12! without it only when the set is pinned.
- G4 (audio stream exists) is true; ASR dependency is the remaining gap.
- G5 (5-cipher tweet plaintext is not the seed) supported by R7-B negative.
- G6 (Round-1 wallet shared seed) remains an on-chain evidence lead, not a derivation premise.

---

## 3. Claim mapping and unclaimed remainder

| Lead | In-flight owner | This plan |
|---|---|---|
| L1 exact set + 11! | R7-D (active `bubble`); 1-1-execute (2 complete, 1 parked/in-flight) | Review only; Phase 6 conditional 12! fallback + unpinned-set fallback |
| L2a red-string graph | R7-D D1 (Hough, unverifiable) | Review only; Phase 4 card-level segmentation with persisted artifact |
| L2b audio/spectrogram | R7-C C1 + 1-1-execute DTMF (0 Morse parked) | Review only; Phase 4 corrected Morse + ASR transcript |
| L2c missing objects/every-frame OCR | R7-C C2 + R7-D D2 (`gain` found) | Review only; Phase 4 uses any new transcript words |
| L3 non-English wordlists | R7-A A3 (unbudgeted); 1-1-execute A3a descheduled, A3b negative | **Phase 3 review/record only; no repeat** |
| L4 X reply threads/contextual clues | none | **Phase 5 unclaimed** |
| 12! without duck pin | R7-D next-step note (uncosted) | **Phase 6 conditional** |

---

## 4. Scheduling & pipeline preservation

- **Preserve the active independent-review stage and its pending record stage for backlog `#1`.** Those stages live in `.worktrees/round7-paradigm-shift-1-execute`; keep the review gate intact and let the record stage consume R7-A..E results and emit `stage_yield`.
- **One-order-per-plan:** this is the sole Round 7 frontier plan; no second plan/order may be spawned.
- **Never-block-on-the-human:** proceed autonomously with recorded decisions; no permission wait.
- **Cost-aware-delegation:** at 4/4 concurrency with two active brute-force sweeps, add **zero** new cooks. This stage is documentation-only (0 derivations, ≤300 s).
- **Recommended sequencing after in-flight completion:** Phase 1 → Phase 2 → Phase 3 → Phase 4 → Phase 5 → Phase 6 (only if pinned and duck pin ambiguous/failed). Phases 4/5 may run sequentially to avoid skewing the R6-measured throughput assumptions (6,807 valid phrases/s on 10 cores).

---

## 5. Stop/deschedule matrix

| Result | Action |
|---|---|
| Exact pubkey match | Stop all remaining phases; record phrase/passphrase/path redacted; update `todos.md` `#1` to `[x]` only on exact equality; commit evidence without secrets. |
| Premise failure (no ASR engine / no audio stream, no auth/new BIP39 word, unpinned 12-word set, French A3a) | Deschedule that phase only; record the negative; continue disjoint phases. |
| Budget cap reached without match | Deschedule that phase with partial coverage recorded; do not auto-expand the space. |
| In-flight R7-A..E or 1-1-execute descheduled/fails | Escalate to a full Round 7 attack on the unclaimed remainder; do not duplicate their logged sweeps. |
| Dirty worktree / missing plan file / secret detected | Stop; resolve before committing; never commit secrets or generated outputs. |

---

## 6. Acceptance

- [ ] Review memo records both in-flight orders, their live sweeps, the 1-1-execute negatives/deschedule, the three parked claims from `3b308ee`, the R7-D budget correction, the 12! cost, and the preserved independent-review/record stages.
- [ ] `overview.md` and `phases.md` contain six phases, one command each, candidate-set construction, hard budgets, Ed25519 verification, and deschedule/stop rules.
- [ ] The 14-card pool and 7-badge set are recorded exactly; 11!/12! arithmetic is explicit; the unpinned-set fallback is explicit.
- [ ] Only `brain/plans/round7-frontier/*` are committed; no `data/` or `analyze/` modifications; no secrets.
- [ ] `stage_yield` emitted for session `1-2-task-20270101-082138-163ea4`.
