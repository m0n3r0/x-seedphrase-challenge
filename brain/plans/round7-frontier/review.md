# Round 7 Review Memo — In-Flight R7-A..E and Unclaimed Frontier

**Status:** review/record only; no derivations or brute force run for this memo.
**Reviewed artifact:** commit `43738ce` (`docs(round7): add premise-validated disjoint paradigm synthesis and Stage-1 plan`), branch `round7-paradigm-shift-1-execute`, worktree `.worktrees/round7-paradigm-shift-1-execute`, design doc `data/round7-paradigm-shift.md` (R7-A..R7-E).
**R6 baseline verified by dry-run:** `analyze/round6_verify.py --dry-run` printed `raw=7,642,424 valid=477,151 tierA_unique=458,784 planned_derivs=4,924,128` and `self-test OK ... 42/42 distinct modes`; this matches the R6 record exactly.

---

## 1. What the in-flight order owns (do not duplicate)

| R7 family | Mechanism | §6.3 lead | Status at review |
|---|---|---|---|
| R7-A | Canonical vectors/passphrase expansion; French A3 documented only | L3 (partial) | Design committed; A3 unbudgeted |
| R7-B | 5-cipher tweet as route/Vigenere/Quagmire ciphertext | new (not §6.3) | Design committed; low expected value vs R4 word substitution |
| R7-C | Final-hint/CAM02 audio + every-frame OCR | L2b/L2c | Design committed; media URL 404 fallback needs scripting |
| R7-D | Physical 2x7 orders, red-string graph, set pinning, full 11! | L1/L2a | Design committed; budget arithmetic wrong; 12! uncosted |
| R7-E | Round-1 wallet funding link + account/change/address index lattice | new (not §6.3) | Design committed; ~50M derivs budget |

The in-flight order is the owner of R7-A..E. This plan reviews it, records the gaps, and adds only the genuinely unclaimed remainder: L3 (Phase 3), L4 (Phase 4), and the conditional 12! fallback (Phase 5).

---

## 2. Review findings and corrections

### F1 — R7-D budget arithmetic is wrong (correct before execution)
R7-D D3 says "~30M raw, ~10M valid, ~30–40 min" for three pinned sets. The actual 11! math is:

- `11! = 39,916,800` raw/set; `/16 = 2,494,800` checksum-valid/set; ×3 primary paths = `7,484,400` derivations/set.
- 3 sets: `119,750,400` raw / `7,484,400` valid / `22,453,200` derivations.
- At the measured R6 Tier A rate (`1,376,352` derivs / `67.4 s` ≈ `20,420` deriv/s, or `6,807` valid phrases/s): `7,484,400 / 6,807 ≈ 1,100 s` for 3 sets, plus Tier 2 `3 × 20,000 × 42 = 2,520,000` derivations ≈ `41 s` at ~61.5k deriv/s.
- The doc's "~30M/~10M" understates raw by ~4× and valid by ~2.2×. Correct it before the 11! run; otherwise the wall-clock guard will be too tight.

### F2 — The 12! fallback is uncosted
`12! = 479,001,600` raw / `29,937,600` valid / `89,812,800` derivations (3 paths) per set; at `6,807` valid/s ≈ `4,397 s` (≈73 min)/set. A 7,200 s cap covers one full set; 3,600 s covers ≈15.5%. R7-D mentions 12! only as a next step with no budget. Phase 5 makes it explicit and one-set-only.

### F3 — R7-A3 French is documented but unbudgeted
The design says A3 is "low priority ... documented, not budgeted in the main run." That leaves the `humain`/French lead unsearched. Phase 3 adds a real budget: A3a pinning ≤2M phrases/300 s, 3 pinned sets × 11! ≈ 1,100 s Tier A + 41 s Tier 2, A3b 20k × 25 passphrases × 3 paths = 1.5M derivations/≈600 s; total ≤2,400 s/≤24M derivations.

### F4 — X reply-thread lead is absent
R6 §1.2 records `api.fxtwitter.com/.../replies` as parent-only without X auth. The in-flight R7-A..E does not include a reply-thread/contextual-clue family. Phase 4 adds retrieval with a recorded negative if no authenticated read access exists; it does not purchase access or commit tokens.

### F5 — Combined-manifest capture-only is described but not implemented
R7 §4 says to regenerate R6 family outputs in capture-only mode and add their entropies to the 458,412 preload, but no script/flag exists. Phase 2 specifies `analyze/round7_preflight.py --capture-only --self-test` and cross-checks the real `--dry-run` baseline. Without it, the zero-repeat guarantee across Rounds 1–7 rests on an in-memory preload, not a persisted manifest.

### F6 — Media 404 fallback is not scripted
R7 §0 records `pbs.twimg.com/...H0VkB2cHjIxNcHpl.mp4?name=orig` → 404. R7-C must re-fetch via fxtwitter/tweet HTML and record the exact URL/HTTP; if both fail, emit an explicit blocker rather than claiming audio was analyzed. Phase 4's retrieval contract and R7-C's preflight should share this fallback logic.

### F7 — R7-B is a new mechanism but shares the 63-token stream
R7-B treats the raw 63-token family sequence as a route/Vigenere/Quagmire ciphertext; R4 did word substitution on 22 plaintext windows × 9 paths. The mechanisms are disjoint, but the token stream is shared, and the expected hit probability is lower than R7-C/R7-D. Keep it in the in-flight order, but do not let it crowd out L3/L4 or the 11! fallback.

### F8 — Premise gates G1–G6 are mostly sound; G3 and G4 are the weak points
- G1 (valid BIP39 premise) is supported by the 756-derivation canonical-vector check and the 42/42 self-test.
- G2 (12-word set from the 14 cards/7 badges) is the core assumption; F1/F2 and the unpinned-set fallback protect against running 11!/12! without a pinned set.
- G3 (`w1=duck`) is the weakest; Phase 5 tests 12! without the pin only when the set is pinned.
- G4 (audio stream exists) is unverified because the direct media URL 404'd; the re-fetch/ffprobe gate must pass before ASR, otherwise skip and record.

---

## 3. Claim mapping and unclaimed remainder

| Lead | In-flight owner | This plan |
|---|---|---|
| L1 exact set + 11! | R7-D D1–D3 | Review only; Phase 5 conditional 12! fallback |
| L2a red-string graph | R7-D D1 | Review only |
| L2b audio/spectrogram | R7-C C1 | Review only |
| L2c missing objects/every-frame OCR | R7-C C2 + R7-D D2 | Review only |
| L3 non-English wordlists | R7-A A3 (unbudgeted) | **CLOSED — Phase 3 exhausted by `1-1-execute` / `6cd326b`** |
| L4 X reply threads/contextual clues | none | **Phase 4 (active)** |
| 12! without duck pin | R7-D next-step note (uncosted) | **Phase 5 (conditional, gated/skipped)** |

Everything else is a review/record/handoff of the in-flight R7-A..E work.

### 3.1 Phase 3 / L3 closeout — 0-derivation no-op (verified)
Commit `6cd326b` (`data/round6-paradigm-shift.md` §6.4, `brain/learnings/seedphrase-challenge-round7.md` §5) plus the raw log `analyze/out/r7_french.log` confirm the L3 slice is exhausted, so this stage performs **0 derivations** and does not re-run A3a or A3b:
- **A3a:** French BIP39 list = 2,048 words; only `globe` of the 11 exact anchors is present (`fruit`, `festival` from synonyms). `mix`, `hat`, `canard`, shaker synonyms absent → premise failure. Independent check of all installed BIP39 language lists: French 1/11, every other non-English list 0/11 → no genuinely disjoint non-English mnemonic slice.
- **A3b:** `20,000` English phrases × `25` French passphrases × `3` primary paths = `1,500,000` derivations, `40/40` batches, `447.0 s`, **0 exact matches** (`analyze/out/r7_french.log`).
- **Exact-match check:** no `found.txt` or `found_french.txt` anywhere in the repo; `analyze/out/r7_permute.log` ends with `TOTAL raw=119,750,400 ... wall=3222.1s` and all three pinned sets negative. `todos.md` `#1` stays `[ ]`.
- **Do-not-repeat bounds confirmed:** `data/round6-paradigm-shift.md` §6.4 forbids repeating the pinned-set 11! with `w1=duck` on the three synonym-resolved sets, the French A3b slice, the audio DTMF/Morse/spectrogram pass, and the single-frame/multi-frame Hough red-string pass.

### 3.2 Phase 4 / L4 capability check — recorded negative (0 derivations)
Live read-only probe of `https://api.fxtwitter.com/inno_sol/status/2138698716211257439/replies`: HTTP `200 OK`, `code=200`, `tweet.replies=136`, but response contains only the parent tweet (`tweet` key, no `replies` thread payload) — matching R6 §1.4. No read-only X bearer token is present in the environment. Therefore L4 is **descheduled with a recorded capability gap**: 0 derivations, 0 new BIP39 words, no credentials created or committed. `analyze/round7_replies_verify.py` remains a future script contract only if authenticated read access becomes available.

**Phase 4 execution record (order `1-0-execute`, session `1-0-execute-20270101-083914-0f12d8`):**
`analyze/round7_replies_verify.py --selftest` passed (`SELFTEST OK: exact SLIP-0010 m/44'/501'/0'/0' match`), proving the single-path verifier and batched worker path. Then `python3 analyze/round7_replies_verify.py --max-seconds 900 --workers 10` ran in ~1 s (log `analyze/out/r7_replies.log`, gitignored), exit `3` (no-auth/unavailable), 0 derivations, no `found.txt` match. Exact endpoint log:

| Endpoint | HTTP | Status | Texts |
|---|---:|---|---:|
| `https://api.fxtwitter.com/inno_sol/status/2138698716211257439/replies` | 200 | `parent_only (tweet.replies=136)` | 0 |
| `https://syndication.twitter.com/srv/timeline-profile/screen-name/inno_sol` | 429 | `HTTPError 429` | 0 |
| `https://cdn.syndication.twimg.com/tweet-result?id=2138698716211257439&lang=en` | 403 | `HTTPError 403` | 0 |
| `https://x.com/inno_sol/status/2138698716211257439` | 200 | `html_shell (no tweet/reply text)` | 0 |
| `https://api.fxtwitter.com/inno_sol/status/2138698716211257439` | 200 | `no_thread_payload` | 0 |
| `https://api.twitter.com/2/tweets/search/recent?query=conversation_id:2138698716211257439&max_results=100&tweet.fields=text,author_id,conversation_id` | — | `skipped_no_bearer` | 0 |

`TOKENS total=0 bip39=0 unique_bip39=0 new_words=0`, `NEW_BIP39_WORDS exact=[]`, `AUTH auth_available=False thread_payloads=0`. L4 remains descheduled with a recorded capability gap; no credentials created or committed. The script's 11! / bounded `C(n,7) x orders x 2048` branches (reusing the capture-only 917,196-entropy zero-repeat manifest, verifying SLIP-0010 `m/44'/501'/0'/0'` by exact equality only, ≤2M derivations) are implemented and selftest-verified for any future authenticated/new-word input.

### 3.3 Handoff for this pipeline
Only Phase 4 (L4, blocked on auth) and Phase 6 (handoff/record) remain; Phase 5 (12! without duck pin) stays gated on an exact 12-word set with an ambiguous duck pin. The order identity (`round7-unclaimed-frontier`, session `1-0-task-20270101-071648-ed1816`) is preserved. Do not dispatch a second plan or CPU-heavy sweeps while the orphan duplicate 11! sweep consumes ~9 cores.

---

## 4. Recommended sequencing

1. Phase 1 review/record (this memo) — 0 derivations, ≤120 s.
2. Phase 2 combined-manifest capture-only preflight — 0 derivations, ≤120 s; cross-check `--dry-run` baseline.
3. In-flight R7-A..E execution (owner: `round7-paradigm-shift-1-execute`) — do not duplicate; stop on match.
4. Phase 3 French/non-English — **CLOSED** (exhausted by `1-1-execute` / `6cd326b`); 0-derivation no-op, do not re-run.
5. Phase 4 X reply threads — after Phase 2; 0 derivations if no auth/new words (current capability check: parent-only, no auth).
6. Phase 5 12! fallback — only after R7-D pins an exact 12-word set and the duck pin is ambiguous/fails; one set, ≤7,200 s.
7. Phase 6 record/commit — only plan/index files; emit `stage_yield`.

Parallelization note: no CPU-heavy sweeps should be launched while the orphan duplicate 11! sweep consumes ~9 cores; Phase 3 and Phase 4 cost 0 derivations.

---

## 5. Stop/deschedule matrix

| Result | Action |
|---|---|
| Exact pubkey match | Stop all remaining phases; record phrase/passphrase/path; update `todos.md` `#1` to `[x]` only on exact equality; commit evidence without secrets. |
| Premise failure (no audio stream, no French wordlist/translations, no auth/new BIP39 word, unpinned 12-word set) | Deschedule that phase only; record the negative; continue disjoint phases. |
| Budget cap reached without match | Deschedule that phase with partial coverage recorded; do not auto-expand the space. |
| In-flight R7-A..E descheduled/fails | Escalate this plan to a full Round 7 attack on the unclaimed remainder; do not duplicate its sweeps. |
| Dirty worktree / missing plan file / secret detected | Stop; resolve before committing; never commit secrets or generated outputs. |

---

## 6. Acceptance

- [ ] Review memo records the in-flight commit/worktree, the R7-D budget correction, the 12! cost, the unbudgeted French gap, the missing X-reply lead, and the unimplemented capture-only manifest.
- [ ] `overview.md` and `phases.md` contain six phases, one command each, candidate-set construction, hard budgets, Ed25519 verification, and deschedule/stop rules.
- [ ] The 14-card pool and 7-badge set are recorded exactly; 11!/12! arithmetic is explicit; the unpinned-set fallback is explicit.
- [ ] Only `brain/plans/round7-frontier/*` and `brain/plans/index.md` are committed; no `data/` or `analyze/` modifications; no secrets.
- [ ] `stage_yield` emitted for session `1-0-task-20270101-071648-ed1816`.

---

## 7. Round 8 ASR execution record (order `round8-asr-audio-1-execute`, session `round8-asr-audio-1-execute-20270101-092058-528866`)

**Status: NEGATIVE / CAPABILITY GAP — 0 exact matches.** The ASR order ran the §6.4 new-modality pass end-to-end: re-fetch both official videos via `api.fxtwitter.com` (HTTP 200; 12,053 B / 8,798 B JSON), download the 1080p MP4s (HTTP 200; 23,973,286 B / 2,817,001 B), ffprobe the AAC audio (48 kHz stereo 59.000 s; 32 kHz stereo 9.056 s), extract 16 kHz mono WAVs (1,888,078 B / 289,870 B), transcribe with faster-whisper 1.2.1 + ctranslate2 4.9.5 (`base` + `small`, int8, beam 5, VAD off, auto + forced-en), filter exact BIP39 tokens, and run a bounded zero-repeat expansion against the 917,196-entropy manifest. Total wall 235.8 s; manifest 21.2 s (preload 9.0 + capture 12.2); sweep 20.3 s; **169,152 raw / 42,255 checksum-valid / 42,255 unique / 42,255 derivations; 0 exact `m/44'/501'/0'/0'` matches**. Selftest passed (`raw=48, valid=1`).

**Transcript outcome:** no intelligible speech. All 8 runs produced only interjections or repeated Whisper hallucinations (`no_speech_prob` 0.525–0.878; language p 0.337–0.528, forced-en pinned `en` at 1.0 with repeated sentences at identical `avg_logprob`): base auto `I did it.` / `You`; base forced `I'm not going to do it.` ×14, `Oh`, `You're going to be in the next video.`; small auto `Oh` / `Oh`; small forced `I'm going to get some water.` ×13, `You`; 9 s `Mm.` / `Uh.` / `Mm-hmm.` / `嗯`. The prior 0-execute run's sample was the same hallucination class (`I'm going to have to go.` ×14, `I'm going to get some water.` ×13, `I'm going to go get the dog.` ×13, `This game is so boring.`); the exact sentence set is not run-stable, so only the artifact class is reproducible.

**New BIP39 words:** this run `next, video, water, you` (4, all artifacts); prior run `boring, game, have, this, water, what, you` (7, all artifacts); union 9, all artifacts. No genuine speech-derived word in either sample.

**Do-not-repeat:** do not re-run this ASR pass or either expansion (`{next, video, water, you}` and the prior 7-word set). A re-run needs new audio, a different ASR engine/model family, or a new modality.

**Remaining gated/deferred leads:** Phase 5 (12! without duck pin) remains **NOT scheduled** (needs an exact pinned 12-word set; §6.4 exhausts the three synonym-resolved 11! sets with `w1=duck`; unpinned 12! would duplicate R6-A). L4 remains blocked on authenticated X read access. L3 is closed. R7-E E2 (~50M-derivation path lattice, ~15 min) is deferred until the orphan duplicate 11! sweep frees ~9 cores; this ASR pass used 2 workers.

**Handoff:** `todos.md` `#1` stays `[ ]`; `analyze/out/r8/asr_result.json` and `transcripts.json` are gitignored evidence; no `found.txt`. The ASR modality is recorded as a capability gap for speech content (no intelligible speech), not as a solved lead.