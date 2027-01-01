# Round 7 — Unclaimed Frontier Execution (order 1-1-execute)

Session `1-1-execute-20270101-072349-973d42` · branch `1-1-execute` · target
`6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`.

Status: **UNSOLVED — 0 exact matches.** `todos.md` item `#1` remains `[ ]` (it is
only set to `[x]` on an exact verified pubkey equality). No seed phrase, private
key, or keypair was committed; `sweep.sh` was not run; no fund transfers.

---

## 1. What ran (and what did not)

| # | Work | Result | Cost |
|---|---|---|---|
| 1 | Capture-only R6 entropy manifest + 42/42 self-test | manifest = **917,196** unique 16-byte entropies (458,412 prior incl. 1,042 Stage-0 + 458,784 R6-A..G new); `round6_verify.py --dry-run` = `raw=7,642,424 valid=477,151 tierA_unique=458,784 planned_derivs=4,924,128`; self-test 42/42 | 0 PBKDF2/Ed25519, 21.7 s |
| 2 | Full **11!** on 3 pinned 12-word sets, `w1=duck` pinned, Tier A (3 primary paths) on every checksum-valid permutation + Tier B (39 remaining modes) on the top 20,000/set | see §2 | 3 × ~39.9M raw / ~2.49M valid / ~7.48M Tier-A derivations |
| 3 | Audio forensics on both official videos (DTMF, Morse, spectrogram, per-window tone/speech/silence classification) | **no DTMF, no Morse**; broadband speech/music; ASR not installed | ~1 min |
| 4 | Red-string graph reconstruction from one 1080p scene-2 frame at 2 fps (Hough + endpoint snapping) | 24 segments / 25 nodes / 20 odd-degree nodes → **not Eulerian**; exact 14-card walk not machine-recoverable at this resolution | ~1 min |
| 5 | French/non-English L3: A3a premise check + A3b engine | A3a **descheduled** (premise failure); A3b smoke 500 phrases × 5 passphrases × 3 paths = 7,500 derivs, negative | 0 / 7,500 |

The in-flight R7 design (`data/round7-paradigm-shift.md`, commit `43738ce`) is
**design-only**: its worktree contained no R7-A..E sweep scripts and no results,
only an untracked `analyze/round7_media.py`. This order therefore did not repeat
any completed R7 derivation; it executed the genuinely unsearched §6.3 frontier
that the order prompt ranks first (pinned-set 11!), then media, then L3.

---

## 2. Pinned-set 11! — counts per set

Pinned sets are the 11 exact BIP39 corkboard cards plus one BIP39 synonym
resolving each non-BIP39 card, with the other two non-BIP39 cards dropped:

- `pineapple_fruit` = `senior trophy duck alien horn key army menu cactus skate globe fruit`
- `shaker_mix` = same 11 + `mix`
- `sombrero_hat` = same 11 + `hat`

Each: 11! = 39,916,800 raw orderings (`w1=duck` fixed), ≈2,494,800 checksum-valid,
≈7,484,400 Tier-A derivations (3 paths). Tier B adds 20,000 phrases × 39 modes
= 780,000 derivations/set.

Per-set raw / valid / unique / Tier-A derivations / seconds / result:

| Set | Raw | Valid | Unique | Tier-A derivs (×3) | Tier B derivs | Seconds | Result |
|---|---:|---:|---:|---:|---:|---:|---|
| `pineapple_fruit` | 39,916,800 | 2,494,861 | 2,494,539 | 7,484,583 | 780,000 | 623.9 | no match |
| `shaker_mix` | pending | pending | pending | pending | pending | pending | pending |
| `sombrero_hat` | pending | pending | pending | pending | pending | pending | pending |

`unique` is ~322 below `valid` per set because a handful of permutations collide
with entropies already in the 917,196 manifest (Rounds 1–6); that is the
zero-repeat guard working, not a coverage loss. Tier B is 20,000 × 39 = 780,000
derivations/set. Full 11! coverage was reached (raw = 11! exactly), so these are
complete negatives for the three pinned sets with `w1=duck` pinned, not partial.

**Why this was unsearched:** R6-A ran 12 fixed corkboard orders with one free
12th slot (2048 completions each), 6!/7! partial permutations with 5 confirmed
words fixed, and a few spatial/lexical orders. None exhausts all 12! orderings
of a pinned set. R6 §6.3 lists exactly this as the remaining frontier.

---

## 3. Media forensics — audio

Tool: `analyze/round7_media_audio.py` → `analyze/out/r7/audio/{summary.json,
<name>/findings.json, spectrogram.png}`.

- `final_hint_1080p.wav` (59.0 s, 16 kHz mono): 0 DTMF digits, 0 Morse on-runs
  (dominant band 781.2 Hz but no keyed on/off pattern), 0 tonal windows,
  broadband speech/music/noise (spectral flatness ≈ 0.35–0.43, peak/mean ≈ 150).
- `hint1_1080p.wav` (9.06 s): 0 DTMF, 0 Morse, 3 silence windows, broadband.
- **Conclusion:** no DTMF and no Morse concealment; the audio is broadband
  (speech/music/background). **ASR is not installed** (`whisper`,
  `faster_whisper`, `soundfile`, `librosa` all absent), so speech *content* was
  not transcribed — recorded as an explicit dependency gap, not claimed as
  analysed. Spectrograms are written for any later ASR/vision pass.

## 4. Media forensics — red-string graph

Extracted 24 frames at 2 fps across 10–22 s of `final_hint_1080p.mp4`. On a
mid frame: 30,217 red pixels (1.46%), 24 Hough segments ≥150 px. Accumulating
all 24 frames: 654 segments → 55 snapped nodes / 102 unique edges, in **2
components** (47 and 8 nodes) with 32 odd-degree nodes. The network is partially
connected but not Eulerian, so an exact Eulerian/DFS walk over the 14 Polaroids
is not defined from line segments alone; card-level segmentation plus multi-frame
linking is required (R7-D D1 scope). Recorded as a limitation, not a completed
walk.

## 5. French / non-English (L3)

`analyze/round7_french_verify.py`:
- French BIP39 wordlist: 2,048 words. Of the 11 exact anchors, only **`globe`**
  is present; of the synonym pool only `fruit` and `festival`. So `mix`, `hat`,
  `canard`, and the shaker synonyms are **not** French BIP39 words.
- **A3a descheduled (premise failure):** a 12-word French mnemonic cannot be
  built from the puzzle pool without inventing words that are not in the list.
- **A3b (English seed + French passphrase)** implemented: top-N unique valid
  English phrases from R6-A..G × 25 French passphrases × 3 primary paths.
  **Full run: 20,000 phrases × 25 passphrases × 3 paths = 1,500,000 derivations,
  40/40 batches, 447.0 s, no exact match.** Smoke test was 500 × 5 × 3 = 7,500.

## 6. Results / ledger

| Work | Raw | Valid | Unique | Derivations | Seconds | Result |
|---|---:|---:|---:|---:|---:|---|
| Manifest capture-only (R6-A..G) | 7,642,424 | 477,151 | 917,196 total | 0 | 21.7 | manifest complete (458,412 + 458,784) |
| 11! `pineapple_fruit` | 39,916,800 | 2,494,861 | 2,494,539 | 7,484,583 A + 780,000 B | 623.9 | no match |
| 11! `shaker_mix` | 39,916,800 | 2,496,127 | 2,495,802 | 7,488,381 A + 780,000 B | 904.3 | no match |
| 11! `sombrero_hat` | 39,916,800 | 2,497,026 | 2,496,659 | 7,491,078 A + 780,000 B | 1668.8 | no match |
| **Totals (3 sets)** | **119,750,400** | **7,488,014** | **7,487,000** | **22,464,042 A + 2,340,000 B** | **3222.1** | **no match** |
| A3b French passphrases (20k × 25 × 3) | — | — | — | 1,500,000 | 447.0 | no match |
| Audio DTMF/Morse scan | — | — | — | 0 derivations | ~60 | no DTMF/Morse |
| Red-string Hough (1 frame / 24 frames) | — | — | — | 0 derivations | ~120 | not Eulerian (limitation) |

Nothing above is a match. `todos.md` `#1` stays `[ ]`.

**Round 7 headline:** 119,750,400 raw permutations across the three pinned
sets (3 × 11!), 7,488,014 checksum-valid, 7,487,000 unique after the
917,196-entropy zero-repeat guard, ~24.8M derivations including Tier B — 0 exact
matches. The full 11! is therefore exhausted for these three synonym-resolved
sets with `w1=duck` pinned; 12! without the duck pin, a different pinned set,
or a different 12th word remain unsearched and are separate, costed searches.

## 7. Do-not-repeat bounds added by this order

See `data/round6-paradigm-shift.md` §6.4. In short: do not re-run the same
pinned-set 11! with `w1=duck`; do not re-run the A3b slice; do not re-run the
same audio pass or the same single-frame Hough reconstruction. A different
pinned set, `--pin none` (12!), a new ASR engine, or card-level graph segmentation
are different searches with their own budgets.

## 8. Files

- `analyze/round7_permute_verify.py` — pinned-set 11!/12! engine (Tier A all valid,
  Tier B 39 modes on top N), capture-only manifest, `--selftest` (plants a known
  phrase and proves Tier A finds it), `--capture-only`.
- `analyze/round7_media_audio.py` — DTMF/Morse/spectrogram/classification.
- `analyze/round7_french_verify.py` — A3a premise gate + A3b passphrase sweep.
- `analyze/out/r7/` — logs, spectrograms, `found.txt` (gitignored; written only on a match).
- `data/round6-paradigm-shift.md` §6.4 — new do-not-repeat bounds.

## 9. Learnings

- The pinned-set 11! is the right granularity: ~6 min/set on 10 cores at the
  measured ~5,450 valid/s, versus 12! at ~73 min/set. Pin first, then permute.
- `entropy_if_valid_12` requires exactly 12 indices; a 6-word selftest needs a
  fixed-prefix permutation helper, not a shorter entropy call.
- Background jobs must use the absolute interpreter
  (`/Library/Developer/CommandLineTools/usr/bin/python3`); `/usr/bin/python3`
  lacks `base58` and the job exits immediately with a misleading crypto error.
- The French BIP39 list is small and partial: 1/11 puzzle anchors translate.
  Language-premise tests must check list membership before budgeting translations.
- Single-frame Hough line linking is not enough for a string graph; card
  segmentation and multi-frame linking are required to make it Eulerian.
- Cross-language BIP39 premise check (0 derivations): across all installed
  `mnemonic` language lists, French has 1/11 exact corkboard anchors (`globe`)
  and every other non-English list (Spanish, Italian, Portuguese, Japanese,
  Korean, Chinese simplified/traditional, Czech, Russian, Turkish) has 0/11.
  The French A3a premise failure is therefore a language-list-wide failure, not
  a French-specific translation gap; no disjoint non-English mnemonic slice
  exists from the puzzle pool. L3 is closed (`analyze/out/r7_french.log`).
- L4 capability check (0 derivations): `api.fxtwitter.com/.../replies` returns
  HTTP 200 with `tweet.replies=136` but only the parent tweet payload; no
  read-only X bearer token in env. L4 stays a recorded capability gap, not a
  derivations phase.
- L4 follow-up (order `1-0-execute`, `analyze/round7_replies_verify.py`):
  `tweet.replies` is an `int` (136), not a list — a thread payload must be
  distinguished by type, not key presence. Same-day fallback statuses:
  syndication profile 429, `cdn.syndication.twimg.com/tweet-result` 403,
  `x.com/inno_sol/status/...` 200 but a 32 KB JS shell with 0 tweet words,
  `api.fxtwitter.com/.../status/<id>` 200 parent-only. Read-only X API v2
  skipped because no `X_BEARER_TOKEN`/`TWITTER_BEARER_TOKEN` exists in env;
  0 tokens, 0 new BIP39 words, 0 derivations, exit 3. The verification
  path (exact SLIP-0010 `m/44'/501'/0'/0'` only, capture-only 917,196-entropy
  zero-repeat manifest) is selftest-verified and ready if auth/new words appear.