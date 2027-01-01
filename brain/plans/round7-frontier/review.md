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
| L3 non-English wordlists | R7-A A3 (unbudgeted) | **Phase 3** |
| L4 X reply threads/contextual clues | none | **Phase 4** |
| 12! without duck pin | R7-D next-step note (uncosted) | **Phase 5 (conditional)** |

The genuinely unclaimed frontier is therefore L3, L4, and the uncosted 12! fallback. Everything else is a review/record/handoff of the in-flight R7-A..E work.

---

## 4. Recommended sequencing

1. Phase 1 review/record (this memo) — 0 derivations, ≤120 s.
2. Phase 2 combined-manifest capture-only preflight — 0 derivations, ≤120 s; cross-check `--dry-run` baseline.
3. In-flight R7-A..E execution (owner: `round7-paradigm-shift-1-execute`) — do not duplicate; stop on match.
4. Phase 3 French/non-English — after Phase 2, or in parallel only if the runner shares the manifest and has ≥10 free cores.
5. Phase 4 X reply threads — after Phase 2; 0 derivations if no auth/new words.
6. Phase 5 12! fallback — only after R7-D pins an exact 12-word set and the duck pin is ambiguous/fails; one set, ≤7,200 s.
7. Phase 6 record/commit — only plan/index files; emit `stage_yield`.

Parallelization note: R7-C (audio/OCR) and Phase 3 (French) can share CPU only if the combined manifest is shared and the runner enforces a global wall-clock cap; otherwise run sequentially to avoid skewing the R6-measured throughput assumptions (6,807 valid phrases/s on 10 cores).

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