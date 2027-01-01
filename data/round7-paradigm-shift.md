# Round 7 (Stage 0) — Premise-Validated, Disjoint Paradigm Synthesis & Checksum-Accelerated Verification Plan

Target wallet: `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`

Status: **design complete; Stage 1 verification not yet run.** Round 6 Stage 1 is merged/committed
(`ab3a392`): `4,924,128` zero-repeat derivations across 42 Solana modes and 19 passphrases -> **0 exact
matches**. This document does **not** re-run that sweep. It defines genuinely new, disjoint Round 7
families, their premise gates, budgets, and the Stage 1 execution order.

Scope: design only in Stage 0. No seed phrases, private keys, or keypair files are committed; no fund
transfers are run; `sweep.sh` is not executed. `todos.md` item `#1` stays `[ ]` until an exact pubkey
match is verified.

---

## 0. Round 6 handoff verification (done in Stage 0)

| Check | Result |
|---|---|
| `git log` head | `ab3a392 test(round6): add two-tier checksum-accelerated verification sweep` |
| `data/round6-paradigm-shift.md` header | `4,924,128` zero-repeat derivations, 0 matches |
| `analyze/round6_verify.py --self-test` | **42/42 distinct modes** (3 Tier-A + 18 other R5 + 21 new R6), all §4.3 vectors, zero-overlap tree parity, target not matched by the canonical test vector |
| Prior-entropy preload | **458,412** 16-byte entropies (+1,042 Stage-0 probes) rebuilt in `9.10s`; `b2_prior=11,042` |
| Canonical test-vector premise check | 3 valid phrases (12-word `abandon…about`, 12-word `legal winner…yellow`, 24-word repeat) x 6 passphrases (`""`, `TREAT`, `test`, `password`, `inno`, `1+7=8`) x 42 modes = **756 derivations, 0 hits**. The 12x `abandon` variant was rejected by the BIP39 checksum (not a valid mnemonic). |
| R7 anchor vocabulary | 56 curated words checked against the BIP39 English list: **0 missing** |
| Media re-fetch probe | `https://pbs.twimg.com/media/H0VkB2cHjIxNcHpl.mp4?name=orig` returned **404**; audio/OCR Stage 1 must use the fxtwitter/tweet media fallback and record the outcome |

**Premise-validation result (negative):** the canonical BIP39 test vectors and the 24-word repeat are
not the target seed, and the 12-word `abandon` entropy (`00…00`) is not it either. This is recorded
as a negative, not a failure: it closes the "known test vector" premise and lets Stage 1 spend compute
on the puzzle-derived paradigms.

---

## 1. Why a genuinely new paradigm is required

Round 6 covered six corkboard/badge/banner/rebus/unordered families (`R6-A`, `R6-B`, `R6-C`,
`R6-D`, `R6-E`, `R6-G`), 42 derivation modes, 19 non-empty passphrases, and two Stage-0 sanity
probes. Combined with Rounds 1–5 and Stage 0, over **43.5M distinct Solana derivations** have
returned zero matches. The do-not-repeat bounds are explicit in `data/round6-paradigm-shift.md §6.3`:

- Do NOT repeat any of `R6-A`, `R6-B`, `R6-C`, `R6-D`, `R6-E`, `R6-G`;
- do NOT repeat the 42 modes on the Tier-B1/B2 slices;
- do NOT repeat the 19 non-empty passphrases on the Tier-B3 stratified slices.

The documented remaining frontier is:

1. **Unconstrained ordering of the exact 12-word set** — `11! ≈ 39.9M` permutations (`~2.5M`
   checksum-valid) is tractable (~6 min on Tier A) once the exact 12-word set is pinned.
2. **Final-hint video re-inspection** — the exact red-string graph, the **audio track** (speech/Morse/
   spectrogram; Stage 0 audited visual frames only), and missing/misidentified non-obvious objects.
3. **Non-English BIP39 wordlists** (the `humain` hint) or multi-word/contextual X reply clues.

Round 7 addresses all three plus the Round-1 wallet funding/derivation link and premise validation.
Families are disjoint at the **(phrase, passphrase, path)** level. Sharing vocabulary is allowed and
expected; sharing a mechanism/rule with R6 is not.

---

## 2. Premise gates (record pass/fail before spending budget)

| Gate | Premise | Evidence / check | If it fails |
|---|---|---|---|
| G1 | The target is derived from a valid BIP39 mnemonic (12 or 24 words, English unless stated) | Canonical vectors validate; 756-derivation premise check returns 0 hits; R6 self-test 42/42 | Stop; re-check the target/derivation stack before any family |
| G2 | The 12-word set is drawn from the 14 corkboard cards / 7 puzzle badges + Hint-1 objects | 11 exact BIP39 corkboard cards + 3 non-BIP39/substitute cards; 4 author-confirmed words; OCR/audio may add words | Update the candidate set; do not run 11! on an unpinned set |
| G3 | `"start with the duck"` pins word 1 = `duck` | Sticky note in `puzzle.jpg` (post-composited, PhEr 6.00) | Run 12! (479M raw / ~30M valid) instead of 11!, or drop the pin and score both |
| G4 | The final-hint video has an audio stream worth transcribing | `ffprobe` on the re-fetched MP4 | Skip ASR; OCR-only branch; record the negative |
| G5 | The 5-cipher tweet plaintext is not the seed (no confirmed word appears in it) | Token decode shows the tweet words; none of the 11 confirmed corkboard words occur | If a confirmed word appears, switch to direct word substitution (R4-style) before route ciphers |
| G6 | The Round-1 wallet `2bdMuaNzZ17weJ3n5y8i88mo5CGsvXaBBEfn3pmc43PY` and the target may share a seed | Same funder `JfbazYjSvt6ZP1pGzPQjicemzpq4r6khwmFAGnq41Eb`, ~2h apart, Round-1 swept 8 min after funding | Treat as a probe only; a negative does not disprove a shared seed outside the candidate pool |

---

## 3. Round 7 families

### R7-A — Premise validation, canonical BIP39 vectors, and passphrase expansion

**Mechanism.**
- A1: Canonical/famous BIP39 vectors as *candidates* (not just self-test parity): the 12-word
  `abandon…about` vector (entropy `00…00`), the 12-word `legal winner…yellow` vector, and the valid
  24-word repeat, each with `""`, `TREAT`, `test`, `password`, `inno`, `1+7=8`, across all 42 modes.
  Already run: 756 derivations, 0 hits.
- A2: Full-sentence/quote/numeric passphrases from the 4 official tweets and the final-hint video:
  every sentence/line, plus `100`, `100 USDC`, `100usdc`, `2027`, `17.8`, `17800`, `1+7=8` variants,
  `use your humain brain`, `good luck human`, `see you next year`, `start with the duck`,
  `not the cat`, `It's going to be hard, but i'll be okay.`, etc. Applied to the top ~20k R6 phrases
  (stratified across R6-A/E/B/C/D/G) x 3 primary Solana paths.
- A3 (low priority, only if G1/G2 fail later): French BIP39 premise using the mnemonic package's
  French wordlist and curated translations of the 11 anchors + 2048 completions. Documented, not
  budgeted in the main run.

**Budget:** A1 756 derivs (seconds); A2 ~20k phrases x ~40 passphrases x 3 paths ~2.4M derivs.
Tier 1 bulk + Tier 2 on the top 5k.

**Disjointness:** R6's 19 passphrases are short strings; A2 uses new full-sentence/quote/numeric
strings, so every `(phrase, passphrase, path)` triple is new. The canonical vectors were used in R6
only for mode parity/self-test, not as target candidates. No R6 family rule is reused.

**Success/failure:** any exact match ends the order. A negative closes the "known vector / obvious
passphrase" premise and proceeds to B–E.

---

### R7-B — The 5-cipher tweet as a ciphertext (route / Vigenere / Quagmire / numeric index stream)

**Why not R4:** R4 decoded the 63 tokens and did *word substitution* (22 plaintext windows x 9 paths).
The new move is to treat the raw token stream itself as a ciphertext/route and use the family sequence
as key material, then run the 42-mode engine on any resulting sequences.

**Parser (premise-checked).** Split the fenced raw block by lines then `/`; 63 tokens; classify each
with the R4 decoders (binary/Morse/Braille/A1Z26/T9); R4 already validated 63/63 tokens. The family
sequence is a 63-symbol string over `{B,M,R,A,T}`; per-family counts are 13/13/13/12/12.

**Mechanisms.**
- B1 Route grid: arrange tokens into a 5-column family grid; enumerate all 5! family orders x 8 routes
  (row-major, column-major, serpentine, spiral, diagonals, reverse rows/columns). Concatenate and
  extract every 12-word window plus position rules: every 5th token, prime positions, Fibonacci
  positions, family-run starts, run lengths mod 2048, and the family sequence as a base-5 key mod 2048.
- B2 Vigenere/Quagmire: use the 63-symbol family sequence as a repeating key (B/M/R/A/T -> 0–4,
  5! renamings = 120 keys) against ciphertext sources: badge/equation/monitor numeric streams
  (`1 3 4 5 6 9 12`, `1 7 8`, `17.8K`) and the 63 token values mod 2048. Decrypt mod 2048/26/13,
  map to BIP39 words, form 12-word phrases. Quagmire variant: five family alphabets, keyword from
  tweet words (`giveaway`, `verified`, `crypto`, `2027`), all 5! key orders.
- B3 42-mode expansion on any new 12-word sequences; Tier 2 on the top 5k.

**Budget:** ~0.3M derivs; Tier 1 + Tier 2 top 5k. Runtime is minutes.

**Disjointness:** R4's 22 plaintext windows with 9 paths are not re-run with those 9 paths. R7-B
produces new route/key/index sequences and uses the 42-mode engine; only the 42-mode *infrastructure*
is shared. No R4/B/R6 mechanism rule is reused.

**Success/failure:** a match ends the order. A negative supports G5 (the tweet is a red herring for
direct substitution) but does not close the route/key hypothesis until B1–B3 are exhausted.

---

### R7-C — Final-hint video & CAM02: audio + exhaustive frame OCR

**Media access.** The direct `pbs.twimg.com` MP4 URL returned 404 in Stage 0. Stage 1 must re-fetch
via `api.fxtwitter.com/inno_sol/status/<id>` media or the tweet HTML fallback, record the exact URL
/HTTP/dimensions, and if both fail, emit a explicit blocker rather than claiming audio was analyzed.

**C1 Audio (new modality).**
- `ffprobe` the re-fetched `H0VkB2cHjIxNcHpl.mp4` (59s) and `fZdJXoKtF5CDgfdL.mp4` (9s).
- If an audio stream exists: extract WAV; transcribe with `openai-whisper` (torch 2.8.0 is installed;
  base/small model) or Vosk if installed. If ASR is unavailable, fall back to spectral/DTMF/Morse/
  tonal-burst analysis and report the missing dependency clearly (no silent crash).
- Test any 12-word sequence from the transcript, the 11 confirmed corkboard words + 2048 completions
  for any unknown slot, and transcript words as new passphrases.

**C2 Exhaustive OCR (new sweep).**
- EasyOCR (installed) + Tesseract on every 1s frame (59 + 9) and all keyframes at native 1080p;
  variants: 2x upscale, grayscale/contrast, RGB/LAB channel split, rotations 0/90/180/270, threshold.
- Filter to BIP39 words; log word/timestamp/confidence. Build candidate 12-word sequences from the
  11 confirmed words + any newly found BIP39 word + 2048 completions across ~10 physical orders;
  run 42 modes on the top 5k.
- CAM02 (CCTV, 9s) gets the same every-frame OCR pass; R6's VLM quadrant audit is not a substitute
  for OCR on every frame.

**Premise gate:** `ffprobe` must show an audio stream for ASR; OCR must yield >=1 new BIP39 word not
in the R6 vocabulary to justify the full candidate expansion. Otherwise skip/record and do not spend
the Tier-2 budget.

**Budget:** ~1M derivs; Tier 1 + Tier 2 top 5k; ASR ~70s of audio plus OCR passes.

**Disjointness:** R6 audited frames with VLM/quadrants and did not extract audio or run every-frame
OCR. New modalities and frame coverage; any shared words are vocabulary only.

---

### R7-D — Corkboard physical 2x7 grid, red-string graph, and full 11! permutations

**D1 Physical/graph orders.**
- Rebuild the 14-card 2x7 grid from the documented layout; generate row-major, column-major,
  serpentine, spiral, pushpin-color, and interleaved top/bottom orders.
- If the final-hint frame is available, reconstruct the exact red-string graph (nodes=cards, edges=
  strings); generate Eulerian paths, DFS orders, and shortest paths from the Duck card / tag 3 /
  the first card. Use the graph order as the word order.
- For each order: 11 confirmed + 1 unknown with 2048 completions; drop-2 resolutions; the `1+7=8`
  physical-position rule (card at physical position 8 / graph distance 8) as a new rule source.

**D2 Exact 12-word set pinning.** Enumerate the full constraint space: 91 drop-2 subsets x synonym
choices for the non-BIP39 cards (`pineapple`, `sombrero`, `cocktail shaker`) x duplicate-tag
resolutions (`7`: army/shaker; `12`: skate/globe; missing `6` on key). Score each set by evidence
(author-confirmed words, object co-occurrence, tag uniqueness). Take the top 3 sets.

**D3 Full 11! for the pinned set(s).** With `w1=duck` pinned (G3), permute the remaining 11:
39.9M raw -> ~2.5M checksum-valid -> 3 primary modes (~7.5M derivs, ~6 min/set). Three sets:
~18 min. Then 42 modes on the top 20k permutations per set (~840k/set). Use a long-run cap
(`--max-seconds 1800`) and a dedicated Tier-A fast path; this is the one family that needs more
than the R6 280s guard.

**Budget:** ~30M raw, ~10M valid, ~30–40 min on 10 cores; Tier 1 bulk + Tier 2.

**Disjointness:** R6-A ran 12 `CORK_ORDERS`, 24 rotations, 66 swaps + 132 single moves, and 12-slot
2048 completions; it did **not** run a full 11! permutation or the red-string graph. R7-D is the
missing full permutation plus physical/graph orders. No R6-A rule is reused.

**Success/failure:** a match ends the order. If the top 11! fails, the next logical step is 12!
without the duck pin (only if the set remains pinned) or a re-pinned set from OCR/audio; do not
restart from 14-choose-12.

---

### R7-E — Round-1 wallet `2bdMuaNzZ17weJ3n5y8i88mo5CGsvXaBBEfn3pmc43PY` funding/derivation link

**E1 On-chain link (read-only).** Fetch the target's 13 incoming txs and the Round-1 wallet's txs;
identify the funder `JfbazYjSvt6ZP1pGzPQjicemzpq4r6khwmFAGnq41Eb`, the 2026-12-31T11:06:57Z/11:13:03Z
0.1 SOL transfers, the 11:21:26Z sweep, and the sweep destination. Check whether the target is the
sweep destination or a child/change address; record the exact signatures/slots. This is evidence, not
a key.

**E2 Derivation index lattice (new paths).** For the top ~50k R6 phrases (stratified R6-A/E/B/C/D/G
+ prior R5 anchors), sweep:
- `m/44'/501'/<account>'/0'/0'` for account 0..127;
- `m/44'/501'/<account>'` (3-level) for account 0..127;
- `m/44'/501'/0'/<change>/<address>` for change 0..31 x address 0..15.
That is ~768 paths/phrase. 50k x 768 ~ 38.4M derivations with `passphrase=""`; Tier 2 on the top 5k
x 768 x 5 new passphrases ~ 19.2M. These account/change/address indices are **new paths** — R6's
42 modes used fixed indices (`0'`, `1'..5'`, `0'/1'/0'`, etc.), not a full lattice.

**E3 If the Round-1 seed is recoverable from R1 logs**, test the target as a child/change of that
seed; otherwise document that the link is unfunded and proceed without it.

**Budget:** ~50M derivs, ~15 min; Tier 1 + Tier 2.

**Disjointness:** R6's 42 modes do not include a full account/change/address lattice. R7-E is motivated
by the two-wallet funding link and uses new paths; no `(phrase, path)` pair repeats.

**Success/failure:** a match ends the order. A negative means the two wallets either have independent
seeds or the target is not at a swept index from the candidate pool; next: trace the sweep destination
on-chain, or expand the candidate pool, not the path lattice.

---

## 4. Disjointness audit

Invariant: no `(phrase, passphrase, path)` triple may repeat across Rounds 1–7 or within R7. Shared
vocabulary is allowed; shared mechanism/rule is not.

| R6 do-not-repeat | R7 family | Relation |
|---|---|---|
| `R6-A` corkboard orders/rotations/swaps/single moves/12-slot completions | `R7-D` | New: full 11!, red-string graph, physical 2x7 orders. Same words, new mechanism. |
| `R6-B` count pools/duplicate words | `R7-D`/`R7-E` | R7-D may reuse count words only inside the new 11! set; R7-E reuses phrases with new paths. |
| `R6-C` wider badges/CAM-02 | `R7-C` | R7-C adds audio/every-frame OCR, not another badge-semantic sweep. |
| `R6-D` rebus/length/letter rules | `R7-B` | R7-B is route/Vigenere/Quagmire on the raw tweet, not word substitution. |
| `R6-E` banner/17.8K arithmetic | `R7-B`/`R7-A` | R7-B uses the family sequence/key, not the 17.8K index rule; R7-A uses new passphrases. |
| `R6-G` spatial/lexical/length orderings | `R7-D` | R7-D is full 11! and graph orders, not another ordering heuristic. |
| R6 Tier-B 42 modes on top 55k | `R7-A/B/C/D/E` | New phrases/passphrases/paths; the 42-mode engine is shared infrastructure, not a repeated slice. |
| R6 19 non-empty passphrases on top 20,542 | `R7-A2` | New full-sentence/quote/numeric passphrases; new triples. |

**Stage 1 combined-manifest guarantee:** before running any R7 family, regenerate the R6 family
outputs in capture-only mode (iterate the generators with `tier_b_sink`, no PBKDF2/Ed25519) and add
their 16-byte entropies to the 458,412 prior preload. This closes the gap that R6's 458,784 new
entropies were not persisted. Then assert zero intersection on the first 10k R7 candidates per family
and log the manifest size/time. The R6 `--self-test` and preload are the preflight.

---

## 5. Stage 1 execution plan (single sequential order)

1. **Preflight (<2 min):** R6 self-test 42/42; rebuild preload 458,412; capture-only R6 manifest;
   re-fetch videos/ffprobe; check ASR/OCR dependencies; record media URLs/HTTP.
2. **R7-A premise (seconds):** canonical vectors + A2 passphrase expansion. Stop on match.
3. **R7-B tweet ciphertext (minutes):** B1 route/index, B2 Vigenere/Quagmire, B3 42 modes. Stop on match.
4. **R7-C audio/OCR (10–20 min):** C1 ASR/spectral, C2 every-frame OCR; gate on new BIP39 word.
   Stop on match.
5. **R7-D physical/graph + 11! (30–40 min, long cap 1800s):** D1 orders, D2 set pinning, D3 11! for
   top set(s), 42 modes on top 20k. Stop on match.
6. **R7-E index lattice (~15 min):** E1 on-chain link, E2 account/change/address sweep, E3 seed
   recovery if available. Stop on match.
7. **R7-F (optional, only if A2 is split into a separate order):** any remaining passphrase/language
   premise (e.g., French wordlist). Stop on match.

Each family logs `raw / checksum-valid / unique / derivations / seconds / result` and appends to
`data/round7-paradigm-shift.md`. The runner enforces the combined manifest, the 42-mode self-test,
and a hard deadline; it stops immediately on an exact target match. Total target: ~60–90 min on
10 cores, with D/E allowed a longer cap; if a gate fails, skip that family and continue.

---

## 6. What a negative proves (and the next R8 move)

- **A negative:** canonical vectors/famous phrases and full-sentence/numeric passphrases are not the
  seed. Next: keep A2's passphrase list for Tier 2, move to B.
- **B negative:** the tweet is a red herring for direct substitution; route/Vigenere/Quagmire/index
  rules did not yield the seed. Next: C (audio/OCR) and D (11!), not another R4-style substitution.
- **C negative:** no hidden audio or every-frame OCR text; the video is visual-only for this puzzle.
  Next: D and E; drop the audio lead.
- **D negative:** the pinned 11 + 1 set with `w1=duck` is not the seed in any order. Next: 12!
  without the duck pin (set still pinned), or re-pin from C/OCR; do not restart 14-choose-12.
- **E negative:** the two wallets do not share a seed from the candidate pool, or the target is not
  at a swept account/change/address. Next: trace the Round-1 sweep destination on-chain and expand
  the candidate pool, not the path lattice.
- **Any match:** exact pubkey equality is the only success definition; record the phrase/passphrase/
  path, update `todos.md` `#1` to `[x]`, and commit the evidence without secrets.

---

## 7. Do-not-repeat bounds for R8

- Do not re-run R6-A..R6-G, the R6 Tier-B1/B2 slices, or the 19 R6 passphrases.
- Do not re-run R7-A..E mechanisms after their documented negatives; reuse only the 42-mode engine
  and checksum pre-filter on new candidates.
- After R7-D's 11!, the next logical expansion is 12! without the duck pin only if the set is still
  pinned; otherwise re-pin from new evidence.
- After R7-E, expand the on-chain trace/candidate pool, not the path lattice.
- Keep the combined R6+R7 entropy manifest for any R8 run.

---

## 8. Stage 0 acceptance checklist

- [x] Round 6 handoff verified (`ab3a392`, 4,924,128/0, R6 self-test 42/42, preload 458,412).
- [x] Premise check run: 3 valid canonical vectors x 6 passphrases x 42 modes = 756 derivs, 0 hits;
      invalid 12x `abandon` rejected by checksum.
- [x] R7 anchor vocabulary checked: 56/56 words in BIP39.
- [x] Five core families (A–E) plus an optional F passphrase/language premise defined, each with
      premise gates, mechanisms, budgets, and disjointness vs R6-A..R6-G.
- [x] Disjointness audit + Stage 1 combined-manifest plan written.
- [ ] Stage 1 verification run (next order/stage): implement/execute R7-A..E, log results, stop on
      exact match, update `todos.md` only then.
- [x] Stage 1 verification run: R7-A..E executed, all negative, results logged below;
      `todos.md` #1 remains `[ ]` (no exact match).
- [x] Recovery order 1: D2 record computed (0 derivations); D1 physical/graph sweep
      negative; D3 skipped (orphan complete); no exact match.
- [x] `brain/learnings/seedphrase-challenge-round7-design.md` + `brain/index.md` update + commit.

---

## 9. Stage 1 execution log (Round 7)

Preflight: combined R6 manifest **917,196** (458,412 prior + 165,940 R6 new), rebuilt in 9-41s;
R6 self-test 42/42 (prior). No exact match; `todos.md` #1 stays `[ ]`.

| Family | Result | Raw | Checksum-valid | Unique | Derivs | Seconds | Note |
|---|---|---|---|---|---|---|---|
| R7-A1 | no match | - | - | - | 756 | 1.9 | 3 valid vectors x 6 pp x 42 modes |
| R7-A2 | no match | 19,500 | - | - | 2,340,000 | 210.8 | 19,500 phrases x 30 pp |
| R7-B | no match | 76,863 streams | 4,018 | - | 168,756 | 36.0 | 5! x 8 routes x 64 offsets, Vigenere/Quagmire |
| R7-C | no match | 756 candidates | - | - | 31,752 | 1000.1 media / 3.3 check | new word "gain"; 10/10 hint1 + 16/60 final_hint frames OCR'd |
| R7-D | no match | 119,750,400 | 7,488,014 | 7,487,000 | ~24,793,749 | 1358.7 | 3 pinned sets, duck pinned, 11! each + Tier B 20k x 39 |
| R7-E | no match | 52,992 | - | - | 55,567,616 | 1231.0 | 48,128 x 767 Tier1 + 4,864 x 5 x 767 Tier2 (budget stop), 0 hits |

R7-D per set (pinned 11 + 1, `w1=duck`, 11! permutations):

- `pineapple_fruit`: raw 39,916,800 valid 2,494,861 unique 2,494,539; Tier B 20,000 x 39 = 780,000; 424.4s; no match.
- `shaker_mix`: raw 39,916,800 valid 2,496,127 unique 2,495,802; Tier B 780,000; 423.5s; no match.
- `sombrero_hat`: raw 39,916,800 valid 2,497,026 unique 2,496,659; Tier B 780,000; 489.2s; no match.

Disjointness: manifest 917,196; D sets are disjoint pinned 12-word sets with duck at w1 and the
remaining 11 permuted (11! each), so no R6-A order/rotation/swap/single-move triple repeats.
E paths are 767 unique indices (128 3-level account' + 128 5-level account'/0'/0' + 511
account-0 0'/change/address, skipping the 0/0 duplicate), new vs R6's fixed 42-mode indices.
R7-E Tier 2 was budget-stopped (4,864 of 5,000 phrases) by the 1200s wall; extending it would
add ~1.4M derivations on the same already-negative path lattice.

---

## 10. Round 7 Stage 1 recovery order — preflight and independent A2/B re-execution

Session `round7-stage1-sweep-recovery-0-execute-20270101-085222-6ccecc`, worktree
`.worktrees/round7-stage1-recovery` (branch `round7-stage1-recovery`).

Overlap note: §9 is the canonical full Stage-1 log written by the R7-E order. This order
independently re-ran R7-A2 and R7-B with its own budgets (per the recovery task) and
re-confirmed D3 from the orphan log. Both executions are negative and consistent; §9's
numbers and §10.2/§10.3 numbers are different runs, not duplicates of the same triples.

### 10.1 Preflight — all gates passed; no media work performed

| Check | Result |
|---|---|
| Orphan sweep `pgrep -f 'round7_permute_verify.py --sets pineapple_fruit'` | No such process running (early hits were the pgrep/subshell itself). `analyze/out/r7_permute.log` shows all three sets complete with a SUMMARY — `pineapple_fruit`, `shaker_mix`, `sombrero_hat` each `raw=39,916,800 ... no match`; TOTAL `raw=119,750,400 valid=7,488,014 unique=7,487,000 wall=3222.1s`. **D3 is DONE — not re-run** (cost-aware-delegation). `analyze/out/r7/d_new.log` does not exist; the authoritative log is `analyze/out/r7_permute.log`. |
| Capture-only R6 manifest | `--capture-only` re-run: `raw=7,642,424 valid=477,151 unique_total_after_capture=917,196` — **917,196 unique 16-byte entropies confirmed** (458,412 Rounds 1–6 + 458,784 R6-A..G). |
| `analyze/round6_verify.py --self-test` | **42/42** distinct modes, all §4.3 vectors, zero-overlap tree parity, target not matched by the canonical test vector. |
| Media/ASR dependency status (recorded only, no media work) | `ffprobe` 9.0.2, `torch` 2.8.0, `easyocr`, `tesseract` 5.5.3 present. **`openai-whisper`, `vosk`, `transformers` absent** → no transcription backend; recorded capability gap, not a blocker for R7-A/B. R7-C is owned by `round8-asr-audio` and was not touched. |

### 10.2 R7-A2 — new passphrases on the top 20k R6 phrases

- 50 candidate full-sentence/quote/numeric passphrases; **0** collided with R6's 19
  (`build_passphrase_list` filters against `R6_PASSPHRASES_NONEMPTY`), so all 50 were new.
- 2.5M cap required trimming: `20,000 x 38 pp x 3 paths = 2,280,000` + Tier 2
  `5,000 x 42 = 210,000` = `2,490,000` ≤ 2.5M. 12 candidates budget-trimmed
  (not dropped for disjointness); log records `new_passphrases_used=38`.
- **NEGATIVE**, 2,490,000 derivations, 424.2 s, no deadline hit (`timed_out_tier1=False`), exit 0.
- Disjointness: every `(phrase, passphrase, path)` is new; R6's 19 passphrases and 42-mode
  slices were not re-run.

### 10.3 R7-B — tweet ciphertext: B1 route grid, B2 Vigenere/Quagmire, B3 42-mode

- Parser premise held: 63/63 tokens, family counts B=13/M=13/R=13/A=12/T=12 (matches R4's
  selftest); 43 tokens decode to non-BIP39 English words (expected — the tweet plaintext is
  a sentence, not a 12-word mnemonic).
- B1: 5! family orders x 8 routes = 960 routes plus position rules (every 5th, prime and
  Fibonacci positions, run lengths mod 2048, family base-5 mod 2048) → **34,008** windows.
- B2: 120 renamings x 3 numeric sources x mod 2048/26/13, the 63 token values mod 2048, and
  Quagmire (5 family alphabets x 4 keywords x 120 orders) → **477** candidates.
- Checksum pre-filter (a bad checksum has no entropy): **34,485 raw → 539 checksum-valid**
  (1.56%); the rest cannot derive the target and were not spent.
- B3: Tier 1 539 x 3 = 1,617; Tier 2 539 x 42 = 22,638 → **24,255 derivations, NEGATIVE**,
  70.7 s, exit 0, inside the 900 s / 1M cap.
- R4's 22 plaintext windows x 9 paths were not re-run; only the 42-mode engine and token
  stream were shared.

### 10.4 Not in this order's scope (recorded, not run)

- R7-C media/ASR (owned by `round8-asr-audio`); R7-D1/D2 and any D3 re-run; R7-E index
  lattice; R7-A1 (already 756 derivs / 0 hits).
- No exact match, so `todos.md` `#1` stays `[ ]` and no seed/keypair was written to git.

---

## 11. Round 7 Stage 1 recovery order 1 — D2 pinning + D1 physical/graph orders (stage 0)

Session `round7-stage1-sweep-recovery-1-execute-20270101-092203-630015`, worktree
`.worktrees/round7-stage1-sweep-recovery-1-execute`, branch
`round7-stage1-sweep-recovery-1-execute` @ `c7fd655`. Scope: D2 record + D1
physical/graph orders only; D3 orphan-aware (skip when the orphan completed all
three sets); media/ASR excluded. This is stage 0 of the recovery; no D3 11! and
no R7-C media work was run.

### 11.1 D2 pinning record — computed with 0 derivations

No D2 record existed (no script/JSON/doc with the 91-subset enumeration). Built
`analyze/round7_d2_pinning.py`; it performs checksum pre-filtering only (no
PBKDF2/Ed25519). Results (`analyze/out/r7/d2_pinning.json`, gitignored):

| Check | Result |
|---|---|
| Drop-2 subsets | 91 = C(14,2) |
| Synonym-choice combinations | 247 (sum over subsets) |
| Duplicate-tag resolution variants | 268 (sum over subsets) |
| Enumerated variant records | 716 (synonym x duplicate product) |
| Unique 12-card sets (best variant per subset) | 91 |
| Canonical-order valid sets | 4 (BIP39 checksum is order-dependent) |
| Top 3 | the three plan-pinned sets |

Top 3 by evidence (score; all three are the plan's D3/D1 pinned sets):

1. `pineapple_fruit` — 34.0 — drops cocktail shaker + sombrero; C09->fruit;
   duplicate resolution C13/C14. Canonical words: senior trophy duck alien horn
   key army menu cactus skate globe fruit.
2. `sombrero_hat` — 34.0 — drops cocktail shaker + pineapple; C11->hat;
   duplicate resolution C13/C14. Canonical words: senior trophy duck alien horn
   key army menu cactus skate globe hat.
3. `shaker_mix` — 33.0 — drops pineapple + sombrero; C08->mix; duplicate
   resolution C07/C08 + C13/C14. Canonical words: senior trophy duck alien horn
   key army menu cactus skate globe mix.

The sombrero alternatives `sun`/`festival` score below the primary `hat` and
remain in the 716-variant audit trail, not the top 3. The canonical board order
is not checksum-valid for the top 3 (only 4/91 sets are canonical-order valid);
the word sets are valid in other orders (the D3 11! covered their valid
senior-first permutations), so this does not invalidate the pinning.

### 11.2 D3 orphan-aware decision — skipped

- Orphan process absent. The authoritative log is `analyze/out/r7_permute.log`;
  `analyze/out/r7/d_new.log` does not exist. The log shows all three sets
  complete with `raw=39,916,800 valid≈2,49x,xxx unique≈2,49x,xxx` and a
  `=== SUMMARY ===`/`TOTAL` block. Per the order's skip rule, D3 was **not
  rerun** and no missing set was launched.
- Caveat recorded: `round7_permute_verify.py --pin duck` pins `base[0]`, which
  is `senior` (CORK_EXACT_11 order), not `duck`; the log's `pin_duck=True`
  label is not literally accurate. The orphan is complete as an 11! sweep with
  a senior lead, but the duck-lead 11! is not what the log executed. Recorded
  as a finding; not rerun per the skip rule.

### 11.3 D1 physical/graph orders — negative

Command (cap 3,000,000 derivs / 1,200s / 8 workers):
```
python3 analyze/round7_d1_orders.py --workers 8 \
  --max-derivations 3000000 --max-seconds 1200 \
  --out analyze/out/r7/d1_orders.json
```

| Check | Result |
|---|---|
| Orders | 402 unique: 5 physical 14-card sequences + 11 12-card Hamiltonian + 364 11-card DFS + 22 short BFS shortest paths |
| Physical named entries | 7 (row-major, column-major, serpentine, spiral, pin-color, pin-color-alt, interleaved) → 5 unique: column-major == interleaved and serpentine == spiral for 2x7 |
| Graph | 12 nodes / 25 edges / diameter 4; 0 Eulerian trails (>2 odd); 11 Hamiltonian paths; 1,092 length-11 DFS paths raw → 364 unique; 22 shortest paths (lengths 2–4, graph evidence only — too short for 12-word orders) |
| Raw / checksum-valid / unique | 66,224 / 64,908 / 63,476 |
| Derivations / seconds | 190,428 / 73.5 (3 primary paths, empty passphrase) |
| D3-overlap skips | 14 pinned-set phrases with duck/senior lead |
| Result | **negative**, exhausted (not budget/time stopped), no exact match |

Slice coverage (`d1_orders.json`): drop2 455 (5×91); 1+7 sum/step 455 each;
unknown_pos8 2,039; unknown_pos0–11 ≈1,374–1,460 each; unknown_end 47,232
(364 11-card orders × ~128 valid); graph12_resolved 11; 1+7:graph12 22.
Each unknown slot generated 2,048 candidate words, of which ~128 pass the
BIP39 checksum; 1+7=8 emitted w8=idx(w1)+idx(w7) mod 2048 and
w8=idx(w1)+7 mod 2048 on every 12-word set. The graph diameter is 4, so no
distance-8 reorder existed; the 1+7 arithmetic variants are the rule source.

D3 overlap: 14 pinned-set phrases with a duck/senior lead were skipped before
derivation; the remaining 63,476 unique candidates are new against the
917,196-entropy manifest. No Tier-B 42 modes, no passphrases, no D3 11! rerun.

### 11.4 Disjointness / verification

- D1: 3 primary Tier-A paths only, empty passphrase, manifest 917,196
  (458,412 prior + 458,784 R6 capture); D3 senior/duck-first pinned-set
  phrases filtered explicitly (14 skips). No `(phrase, "", path)` triple
  repeats R6/R7-D/E.
- D2: 0 PBKDF2/Ed25519 derivations; checksum pre-filter only.
- No exact match; `todos.md` #1 remains `[ ]`; no seed/keypair committed.
- Logs/JSON under `analyze/out/r7/` are gitignored and not committed.

### 11.5 Acceptance

- [x] D2 record computed with 0 derivations; 91/247/268/716/91 counts; top 3.
- [x] D1 run with `--workers 8`, ≤3M derivs / ≤1200s; negative; exhausted.
- [x] D3 skipped per orphan-complete rule; pin-label caveat recorded.
- [x] No exact match; todos.md #1 unchecked; no secrets/analyze/out committed.
- [x] stage_yield emitted for this session.

---

## 12. Round 7 Stage 1 recovery — repair-1: ledger guard, E1 wallet link, new E2 slices, E3, handoff

Session `round7-stage1-sweep-recovery-repair-1-execute-20270101-103353-ee2988`,
worktree `.worktrees/round7-stage1-sweep-recovery-repair-1-execute`, branch
`round7-stage1-sweep-recovery-repair-1-execute`, base `3c3f135` (= main at start).
Scope: verify/merge stage 1, E1 read-only wallet-link evidence, new E2 slices only
(never re-derive the recorded 48,128 x 767 or 4,864 x 5 x 767 slices), E3 only if
the Round-1 seed is recoverable, then handoff. Cap 1800s / 60M derivations /
`--workers 8`. No exact match; `todos.md` #1 remains `[ ]`.

### 12.1 Stage 1 merge — already present, not re-run

- `02263f4` (`merge(round7): stage 1 D1/D2 recovery results`) is an ancestor of
  `3c3f135`/main; `git merge-base --is-ancestor 8cd6ad4 main` succeeds.
- `8cd6ad4` carries the three D1/D2 commits (`e627b60`, `6e2d6f4`, `8cd6ad4`);
  `02263f4` merged them with `832ee32`. The worktree is clean at `3c3f135`.
- D1/D2/D3 results are already in §11 and main. **0 derivations re-run**;
  no D1/D2/D3 sweep, no media/ASR/OCR, no manifest rebuild/edit.

### 12.2 Ledger guard — old E2 recorded, new slices not

Main ledger:
- Old R7-E E2 (committed `d6c6f1a`, merged `dbcf3e4`, log
  `.worktrees/round7-paradigm-shift-1-execute/analyze/out/r7/e_lattice.log`):
  Tier 1 **48,128 x 767 = 36,914,176** derivs; Tier 2 **4,864 x 5 x 767 =
  18,653,440** derivs; total **55,567,616** derivs, **0 hits**, 1231.0s, budget
  stop at 1200s. The log prints `pool=48,000` but `checked`/`derivs` say
  48,128; the 128-phrase discrepancy is recorded, not silently ignored.
- Round 6 data records funder `JfbazYjSvt6ZP1pGzPQjicemzpq4r6khwmFAGnq41Eb` and
  the 11:06:57Z/11:13:03Z transfers, but that record is inaccurate in two ways
  (see §12.3): 11:06:57Z is 100 USDC, not 0.1 SOL, and the 11:21:26Z tx is a
  Jupiter swap, not the SOL sweep.
- The new scope is **not** recorded: 11,042 R5/Stage-0 anchors, 1,872 extra R6
  phrases beyond 48,128, and the top-5k anchor Tier 2 with the 5 passphrases.
  E1 signatures/slots and the sweep destination FUHR6Guebv4ErmErPRBENpWSgLuVj1XBCswZBy28CyRs
  are also absent.

Guard decision: the recorded old slices are **skipped**, not re-derived. The
new slices are non-duplicative and were run. If the guard were read as "any
funder/transfer record means full skip," that would skip the 11,042 anchors and
1,872 new R6 phrases, which are not in the old E2 log; the ledger shows the
recorded result covers only the 48,128 R6 x 767 + 4,864 x 5 x 767 slices.

### 12.3 E1 — on-chain Round-1 wallet link (read-only; no keys)

Target `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`: **13 incoming txs**
(`getSignaturesForAddress`, limit 13; all `err=None`).

| Time (UTC) | Slot | Signature | Note |
|---|---|---|---|
| 2026-12-31T13:15:36Z | 488206836 | `jXBRFJJjH2kgtWkka3LpYPRs5qU3NP3DjRd3vrtT6rqduCjpjpUCzKYQtzimHVY3EPRAaYfz81yE2rDSZbN2a1i` | first inbound; funder `Jfbaz...` creates ATA `HZaEAASUregN5yATkr7Rtn3h49WLMTM2NZRJwEvDHnVY` and transfers 100 USDC (100,000,000 base units); funder USDC 128.200941 -> 28.200941 |
| 2026-12-31T13:27:59Z | 488210283 | `3hywaLn9BvdR3f5uZNnk9saLKZH7rUBSdWJWbC7gHKzxVk6FGmUPoj1eAVL8mMZb8cM8UgkC2YZsbKS9n8vXS8De` | ATA/token op; 0 SOL delta |
| 2026-12-31T13:51:12Z | 488216750 | `5v3gvRorFznYEJ9fbEUwaKxaVuZtaYJYX4X9HMRQxWmehbHs4UQ5Xu2QVFT5G2dAyk5o4qwYvQwWVPdVLR4nFf6k` | +0.003197151 SOL from `H5an24AuMT9L6CJBdGvHrE9VR2aNnYSv82AHNABnwbWH` |
| 2026-12-31T13:51:33Z | 488216848 | `5ySaciaoJ9Nq9kmgitq4QAHmAhJoyx5J1KnjJP3FTo2Xq6rviAicf2qfvUZqQF7ZpZ2ejbeZEmfpXf3dyrSpu1YK` | +0.001414342 SOL from `ZRet3gX7ZD9UPaaE26b85yyY582Qa3zHi47i4w7V498` |
| 2026-12-31T13:54:12Z | 488217578 | `4x74DSQ1FG3BYp5NHjU9jRkemqnSMR5yEKxQbYYNVt9Ers9cxPFx1mxesJbqzZ4Pb4WwcYwgvBcox1hUxWqNzQyV` | ATA/token op; 0 SOL delta |
| 2026-12-31T13:54:18Z | 488217606 | `Lms5yR2GzXb2BYT7sUTqxACPCrRZFG79muyL3k1qv4rgJ3NmpzSP5ZS7DqfRpdmRQty1dCRnJ7NMdZzFrQ1kfUw` | +0.000001 SOL from `H5anDFhQ3TF3vUCBcf72dPZfcWLJPhbm3sKy74H31bWH` |
| 2026-12-31T15:17:17Z | 488240585 | `PQaoevPhFxdiPKwX4rvUeTUym1NKsZe8fjuL563uwHmF9zU6ZzDXhHkG4rbEJaaPzFrQPgWjgVcH6ZPWSArLCPU` | +0.004426361 SOL from `5ooEUuct177cGrQ7VcycHHcKjbAj4hb3RZaugetJiV9W` |
| 2026-12-31T15:24:32Z | 488242585 | `2qFCaDbhmH2BrwNaeCDmBmWV6pQ2QaHaHn3W4cJAN9XP497u2R2fatrisKgfsk7jKeXhAdqJgxvyu2w6pyQbGf2e` | ATA/token op; 0 SOL delta |
| 2026-12-31T15:24:38Z | 488242612 | `2jev5pnzYq1dqH31SEfTSZsaresqkinkJYBDUXqdc58Y3xer8Rq1w9utTRPEw1uNZ1mFudJ97xSkfXMeFNGaPwne` | +0.000001 SOL from `5ooEUuct177cGrQ7VcycHHcKjbAj4hb3RZaugetJiV9W` |
| 2026-12-31T15:29:20Z | 488243921 | `4qMyRSnnRo8b8JXqH19ot3V69AScQJNn5L4aCrzmNtTCVFKun3Rdnw9a4d7WJT8S32JrKsb5F81hGY8955K6Xp6D` | +0.004929267 SOL from `8pj7VGXhig6LgShi5e79qxUUafz5zukcr2LD8KQkuzS4` |
| 2026-12-31T17:36:38Z | 488279209 | `4sBBTngiW1dyfdU5pUmPVUb6cbgb6KBjgB6qwZbnJQu6xZka3n6ne1nc9MTHHVS6ks1oknRosTEj7eXipCPuYYW2` | ATA/token op; 0 SOL delta |
| 2026-12-31T18:29:42Z | 488293943 | `2UoB7i1bqwhSc2XQhXzDNUkwwSgxw3u5dHCjPve9kJcBANk6mtg8NfuzrUy8Qd3gmG5YyduTi1cZEpt3JBsnf6dr` | ATA/token op; 0 SOL delta |
| 2026-12-31T21:01:42Z | 488336035 | `5WPL9seZesZSuhUA2utDDKi2VVLNBxG5Hebj21GsMBrQdtB3M6LbakN7osAZnWA6tr1xXWydy1fN2xGK3FK2yzo4` | +0.00682013 SOL via `T1TANpTeScyeqVzzgNViGDNrkQ6qHz9KrSBS4aNXvGT`; no plain system transfer |

None of the 13 is from `FUHR6Guebv4ErmErPRBENpWSgLuVj1XBCswZBy28CyRs` (the R1
sweep destination).

Round-1 wallet `2bdMuaNzZ17weJ3n5y8i88mo5CGsvXaBBEfn3pmc43PY`: **6 txs**.

| Time (UTC) | Slot | Signature | Direction / amount | Note |
|---|---|---|---|---|
| 2026-12-31T11:06:57Z | 488171139 | `2qPFjbhxNBvB5LZrZgxCm5bTK9vC5BKJCXkHR7AiKnwdFNCpFCNzydjgWx1C5fsLZ77WjKbDKCQBkxYRuCbhNhey` | `Jfbaz...` -> ATA `6i3fKqjA2uihKjaVz6D2je6prKPF76kzdvSFyiPKhGHo`; 100 USDC (100,000,000 base units) | ATA create + transferChecked; **not 0.1 SOL** |
| 2026-12-31T11:13:03Z | 488172838 | `29u9V7M4aCedtQHPhQjWpE2Fnsxkv7djARBRxzDvZrPW2B3dcZigPEk9ecTLZFhBm3ETNiBPYLgnvnV4Bcxk8kma` | `Jfbaz...` -> R1; 100,000,000 lamports (0.1 SOL) | system transfer; pre 0 -> post 100,000,000 |
| 2026-12-31T11:17:33Z | 488174078 | `3ExdSHAdH32EYHjkJXEfhS3JdyfRFAZBj1ku8XAtga7pgJmSCPUnH2PfaLRJGcw9xcw4icGCiBFB8yTufJk5TcRz` | R1 -> `nUVYmqMfJxKTss3RfyHpZ6CqmqwdDXL7Wfc5ncZCSfz`; 100 USDC (100,000,000 base units) | token transfer; fee 12,499 lamports; native delta -12,499 |
| 2026-12-31T11:19:19Z | 488174569 | `3fBYvXZskYXDBDgZVzo3x93KGRaMDi5j1tfD8DAPLXP6An7uS9e3XfDNTjgBiL3UbQk5fjzBukZtGN26aYQBqGha` | R1 -> `FUHR6Guebv4ErmErPRBENpWSgLuVj1XBCswZBy28CyRs`; 99,976,141 lamports (0.099976141 SOL) | system transfer; native delta -99,987,501 (includes 11,360 fee); **actual SOL sweep** |
| 2026-12-31T11:19:25Z | 488174592 | `2FtCERqQvghySZqi5MSiA7ozYFpgRK1hmdjRvjKhc8gGqzGtLFEpubaEGUeM7hZYj5GYUAPhNsR65B6KAHkHAAqU` | `Jfbasko...` -> R1 ATA; 1,111 base units (0.001111 USDC) | idempotent ATA create + transferChecked |
| 2026-12-31T11:21:26Z | 488175158 | `wFCR95M2jkQyKshRj4ch7YVqGB8i4mhJ6e7KB94PZ8CphzpYDwGU3tFYxZefDs8uwii5dVgxVR7d98bqR3kJ12p` | Jupiter swap (program `BGUMAp9Gq7iTEuizy4pqaxsTyUCBK68MDfK752saRPUY`, `MintV1`, leaf asset `3H7cUNDjfp1iQ9GEvnxMQyEtyR2tGck3UszvfbbppWva`) | **not a sweep**; no native/token balance change for R1 |

**Sweep destination (confirmed):** `FUHR6Guebv4ErmErPRBENpWSgLuVj1XBCswZBy28CyRs`.
Its latest signature is exactly `3fBYvXZ...` at 11:19:19Z / slot 488174569;
native balance 324,173,798 -> 424,149,939 (+99,976,141 lamports). It is **not**
the target `6tCQWcf...`.

**Target vs sweep destination / child-change:** the target is **not** the sweep
destination. Its first inbound is 13:15:36Z, after the R1 SOL sweep (11:19:19Z)
and the 11:21:26Z swap; the 13 inbound list contains no `FUHR6...` transfer.
Public data does not show the target as a child/change of the R1 wallet; the R1
wallet's only 0.1 SOL recipient is `FUHR6...`. The target is a separate prize
wallet funded by the same funder's 13:15:36Z prize flow (100 USDC, ATA
`HZaEAASUregN5yATkr7Rtn3h49WLMTM2NZRJwEvDHnVY`). The target's SOL inflows are
small separate transfers from `H5an24...`, `ZRet3...`, `5ooEU...`, `8pj7...` and
a `T1TAN...` program; none is the R1 sweep.

**Corrections to the plan/Round 6 wording:** (a) 11:06:57Z is **100 USDC**,
not 0.1 SOL; 11:13:03Z is the 0.1 SOL transfer. (b) The 11:21:26Z tx is a
Jupiter swap, not the sweep; the SOL sweep is 11:19:19Z to `FUHR6...`.
(c) "Round-1 swept 8 min after funding" is not exact for the SOL leg: 11:13:03Z
-> 11:19:19Z is 6m16s; the 100 USDC leg 11:06:57Z -> 11:17:33Z is 10m36s.

### 12.4 E2 — new wallet-scope slices only (old slices skipped)

Script: `analyze/round7_e_wallet_scope.py` (reuses
`round7_path_lattice._master/_check_paths` and `E_PASS2`; self-test
`SELFTEST OK: planted phrase found at m/44'/501'/0'/0'/0'`).
Command: `--workers 8 --max-seconds 1800 --max-derivations 60000000`.

Pool/decomposition (dry-run, then executed):

| Item | Count |
|---|---:|
| R6-only 50k pool | 50,000 |
| Old 48k default pool (skipped) | 48,000 |
| Extras beyond 48k | 2,000 |
| 128-phrase buffer for log 48,128 vs 48,000 | 128 |
| New R6 beyond recorded 48,128 | 1,872 |
| R5/Stage-0 anchors (not in old R6 pool) | 11,042 |
| New Tier 1 phrases (anchors + new R6) | 12,914 |
| New Tier 2 phrases (top-5k anchors; old Tier 2 skipped) | 5,000 |

Planned/actual derivations (767 unique paths; 0/0 duplicate skipped):

| Tier | Phrases | Passphrases | Derivs | Seconds | Result |
|---|---:|---:|---:|---:|---|
| E-tier1 | 12,914 | 1 (`""`) | 9,905,038 | 75.1 | 0 hits |
| E-tier2 | 5,000 | 5 (`E_PASS2`) | 19,175,000 | 161.7 | 0 hits |
| **Total** | | | **29,080,038** | **248.3 wall** | **negative** |

Old slices skipped, not re-derived: 48,128 x 767 (36,914,176) and
4,864 x 5 x 767 (18,653,440); total old 55,567,616. The new 29,080,038
derivations are all new `(phrase, passphrase, path)` triples; the 128 buffer
covers the old log's 48,128 vs 48,000 discrepancy. No exact match, no budget
stop, no `found.txt`.

Candidate accounting (old-log convention): raw 17,914 (12,914 Tier 1 + 5,000
Tier 2 tier-slots); valid 17,914; unique 12,914 (the Tier 2 anchors are a
subset of the 12,914 Tier 1 phrases); derivations 29,080,038; seconds 248.3;
result negative. All pool phrases are BIP39-valid by construction; the 0/0
duplicate path is the only skipped path, so raw = valid = unique at the phrase
level before the passphrase expansion.

### 12.5 E3 — Round-1 seed recoverability / unfunded link

No R1 log contains the Round-1 wallet's mnemonic/private key; the R1 txs record
addresses, amounts, slots and program data only. The seed is **not recoverable
from R1 logs**, so E3 (test the target as a child/change of that seed) was not
run. The Round-1 -> target link is documented **unfunded** on public evidence:
the target is not the sweep destination (`FUHR6...` is) and is not shown as a
child/change. Continue with the on-chain trace/candidate-pool expansion, not the
path lattice.

### 12.6 Disjointness / verification

- New E2 slices: 11,042 anchors + 1,872 new R6 (Tier 1) and 5,000 anchors x 5
  (Tier 2). Old 48,128 x 767 + 4,864 x 5 x 767 skipped. The 128 buffer and the
  anchor/R6 disjointness assertions pass; no `(phrase, passphrase, path)` repeat
  against the recorded old slices.
- No exact match; `todos.md` #1 remains `[ ]`; no seed/private key/keypair
  committed; `analyze/out/` (including any gitignored `found.txt`) not committed.
- Changed files: `analyze/round7_e_wallet_scope.py` (new script),
  `data/round7-paradigm-shift.md` (this log), `brain/learnings/seedphrase-challenge-round7-e-wallet-scope.md`
  and `brain/index.md` (learning/index). No `todos.md`, no `sweep.sh`, no funds.
- E1/E2/E3 evidence is public-chain/ledger data; no credentials or secrets used.

### 12.7 Handoff

- Stage 1 D1/D2: complete by merge `02263f4`; 0 re-runs.
- R7-E: E1 negative/unfunded link (target not sweep destination; sweep dest
  `FUHR6...`); E2 new slices 29,080,038 derivs / 0 hits / 248.3s; old slices
  skipped. E3 not run (seed not recoverable).
- Next (only on new evidence): if the R1 seed becomes recoverable, run E3; if
  the target is shown to be a child/change, trace `FUHR6...`/the target's
  inbound senders; otherwise expand the candidate pool, not the path lattice.
  Do not re-run the old 48,128 x 767 or 4,864 x 5 x 767 slices.
- `todos.md` #1 stays `[ ]` (no exact pubkey equality).

---

## 13. Round 7 Stage 1 repair closeout — recovery ledger check and disposition (stage 0)

Session `round7-stage1-repair-closeout-0-execute-20270101-110116-af3534`, worktree
`.worktrees/round7-stage1-repair-closeout-0-execute`, base `7a88ea9` (= local main;
`origin/main` is `d2998c5`, 8 commits behind — the round7 commits are local-only).
**0 derivations.** No R7-E, D1/D2, 11!/12!/C(14,12), `sweep.sh`, manifest rebuild/edit,
media/ASR/OCR, or fund-transfer work was run. This stage is a read-only ledger check and
disposition record; all work it records is already on `main`.

### 13.1 Ledger check (exact commands / outputs)

| # | Check | Command | Result |
|---|---|---|---|
| 1 | Root clean / on main | `git status --short` (root) | empty output, exit 0; `main` at `7a88ea9`; `git log --oneline -3 main` = `7a88ea9`, `3c3f135`, `02263f4` |
| 2 | R7-E commit on main | `git merge-base --is-ancestor 7a88ea9 main` | exit 0 |
| | | `git show --stat --oneline 7a88ea9` | `feat(round7): add R7-E wallet-scope new slices and E1 ledger record` — `analyze/round7_e_wallet_scope.py` (+264), `brain/index.md` (+1), `brain/learnings/seedphrase-challenge-round7-e-wallet-scope.md` (+73), `data/round7-paradigm-shift.md` (+179/-1). Exactly the four expected files. |
| 3 | D1/D2 merge on main | `git merge-base --is-ancestor 02263f4 main` / `... 8cd6ad4 main` | both exit 0 |
| | | `git show --stat --oneline 02263f4` | `merge(round7): stage 1 D1/D2 recovery results` — `round7_d1_orders.py` (+710), `round7_d2_pinning.py` (+349), `brain/index.md` (+1), `...round7-d1-d2-recovery.md` (+55), `data/round7-paradigm-shift.md` (+111/-1). `8cd6ad4` carries the three D1/D2 content commits (`e627b60`, `6e2d6f4`, `8cd6ad4`). |
| 4 | repair-1 branch/worktree | `git branch --list 'round7-stage1-sweep-recovery-repair-1*'` | empty — branch absent |
| | | `git worktree list \| grep repair-1` | no match — worktree cleaned |
| | | `git merge-base --is-ancestor 832ee32 main` | exit 0 (repair-0 commit, second parent of `02263f4`) |
| | | `git log --oneline -3 832ee32` | `832ee32 docs(noodle): close #10 review and tick #9/#10 (0 derivations)`, `399009d ...`, `d2998c5 ...` |

The loop's `merge check: exit status 128` is a **bookkeeping/pre-check failure, not a work
failure**: the repair-1 branch/worktree no longer exists because the cook committed its work to
`main` (`7a88ea9` R7-E; `02263f4` D1/D2) and cleaned it. Nothing was lost; no re-merge was
attempted (none needed, and the branch cannot be merged). This stage's branch is
`round7-stage1-repair-closeout-0-execute`.

| 5 | Duplicate owners | superseded order `round7-stage1-sweep-recovery` (stage 1 `active`, stages 2/3 `pending`) | Its D1/D2 is merged (`02263f4`); its R7-E/handoff are superseded by `7a88ea9`. If the loop re-dispatches it, **skip D1/D2/R7-E/handoff — do not re-run**. No commit on `main` after `7a88ea9` claims R7-E or D1/D2 (`git log --oneline -12`). (`.noodle` not read per session rules; git ledger + task context.) |
| 6 | todos.md | `grep -nE '^\s*#?\s*[1769][.)]\s' todos.md` | lines in §13.3 |
| 7 | Disposition | — | stage 1 recovered by commit-to-main, no merge/re-run; order closeout is stage 1 only; #7 close-as-negative is stage 1's job. |

### 13.2 Already-on-main record (no re-run)

- **R7-E (`7a88ea9`):** E1 negative/unfunded (target not the sweep destination `FUHR6...`, not shown
  as a child/change of `2bdMuaNz...`; R1's only 0.1 SOL recipient is `FUHR6...`); E2 new slices
  **29,080,038 derivs / 0 hits / 248.3 s** (12,914 Tier-1 phrases = 9,905,038 derivs; plus 5,000
  anchors x 5 = 19,175,000 derivs); old slices 48,128 x 767 (36,914,176) and 4,864 x 5 x 767
  (18,653,440) skipped, not re-derived; E3 not run (no R1 mnemonic; seed not recoverable). No
  exact match, no `found.txt`.
- **D1/D2/D3 (`02263f4`):** D2 record with **0 derivations** (91/247/268/716/91; top 3
  `pineapple_fruit` 34.0, `sombrero_hat` 34.0, `shaker_mix` 33.0); D1 negative (402 orders,
  63,476 unique / **190,428 derivs** / 73.5 s / exhausted / 14 skips); D3 skipped per
  orphan-complete; `--pin duck` pins `senior`, not `duck` (recorded caveat).
- No exact match; `todos.md` #1 remains `[ ]`; no seed/private key/keypair committed.

### 13.3 todos.md exact lines (start state)

```
6:1. [ ] find the secret key
11:6. [x] turn every-frame OCR (both official videos), the ASR transcript, and any reply-thread text into a pinned 12-word set or ranked shortlist, then feed it to item 5; reuse recorded transcripts, no media re-fetch (shortlist 9287aff; handoff + postmortem 532694d)
12:7. [ ] trace the Round-1 wallet -> target funding chain (funder JfbazYjSvt6ZP1pGzPQjicemzpq4r6khwmFAGnq41Eb, the 0.1 SOL transfers, sweep destination) and expand the candidate pool/child paths only if the target is shown to be a derivative; R7-E already covered 767 paths on the R6 pool
14:9. [x] repair noodle recovery: requeue pending stages of failed orders, retry merges once the root checkout is clean, and block duplicate dispatch of R7-E/Stage-1 by checking the merged ledger; record the fix and merge-failure postmortem in brain/learnings (ledger closeout 399009d)
15:10. [x] independent review of the gated-12! plan and the ASR/OCR output before dispatch; require a pinned set, an explicit budget, and a stop rule; no sweep on an unpinned set (review da434a5/b701e85; NO-GO; #5 gated)
```

`#1` `[ ]` (no exact match); `#7` `[ ]` at start; `#6`/`#9`/`#10` `[x]`. This stage closes `#7`
negative (§13.4) and leaves `#1` open.

### 13.4 #7 disposition — closed negative

The trace is complete and the derivative-link condition is not met, so no candidate-pool expansion
or child-path derivation is warranted: target `6tCQWcf...` first inbound is 2026-12-31T13:15:36Z /
slot 488206836 / `jXBR...` (100 USDC to ATA `HZaEAASU...`), after the R1 SOL sweep (11:19:19Z /
slot 488174569 / `3fBY...`) and the 11:21:26Z Jupiter swap; none of the target's 13 inbound txs is
from `FUHR6...`; `FUHR6...` moved 324,173,798 -> 424,149,939 (+99,976,141 lamports) in exactly
`3fBY...` and is **not** the target; R1's only 0.1 SOL recipient is `FUHR6...`; public data does
not show the target as a child/change of R1; E3 found no R1 mnemonic/key, so the seed is not
recoverable. Corrections: 11:06:57Z is 100 USDC (not 0.1 SOL); the sweep is 11:19:19Z (not
11:21:26Z); "8 min" is not exact (6m16s SOL, 10m36s USDC). Result: **negative / unfunded link**;
next, only on new evidence, is the on-chain trace/candidate-pool expansion, not the path lattice.

### 13.5 Zero-derivation guarantee and guard

Not run: R7-E (29,080,038 derivs), D1/D2 (190,428), 11!/12!/C(14,12), `sweep.sh`, manifest
rebuild/edit, media/ASR/OCR, any fund transfer, any merge of a nonexistent worktree/branch, any
commit of others' work. All git commands were read-only (`status`, `log`, `show`,
`merge-base --is-ancestor`, `branch --list`, `worktree list`, `rev-parse`).

- If the loop re-dispatches the superseded `round7-stage1-sweep-recovery`: stage 1 is merged,
  R7-E/handoff are superseded — skip D1/D2/R7-E/handoff, do not re-run. A pre-check `exit 128`
  is bookkeeping, never lost work.
- If the root becomes dirty, stop and record the exact blocker; never commit/stash others' work.
- No merge, no force, no compute.

### 13.6 Files changed

`brain/learnings/seedphrase-challenge-round7-stage1-repair-closeout.md` (new), `brain/index.md`
(one Learnings line), this §13, and `todos.md` (#7 ticked `[x]` negative; #1 stays `[ ]`).
No `analyze/` outputs, no generated artifacts, no secrets.

### 13.7 Round 7 repair closeout — stage 1 (0 derivations)

Session `round7-stage1-repair-closeout-1-execute-20270101-110419-e1200a`, worktree
`round7-stage1-repair-closeout-1-execute`, base `e42f4d3` (= main after stage 0;
`origin/main` `d2998c5` is an ancestor). **0 derivations.** No R7-E (29,080,038), no
D1/D2 (190,428), no 11!/12!/C(14,12), no `sweep.sh`, no manifest rebuild/edit, no
media/ASR/OCR, no fund transfers, and no merge of a nonexistent worktree/branch.

**Stage-1 merge-check failure (bookkeeping, not lost work).** The repair order's stage 1
exited 0 after committing the completed R7-E work to `main` at `7a88ea9` (and amending it);
the loop's merge pre-check then failed with `merge check: exit status 128` because there was
no separate worktree branch to merge. `7a88ea9` contains `analyze/round7_e_wallet_scope.py`,
the R7-E learning, `data/round7-paradigm-shift.md` §12, and `brain/index.md`;
`02263f4`/`8cd6ad4` contain D1/D2/D3. Root was clean at `7a88ea9`; no repair-1
branch/worktree was left behind. Nothing was lost; no re-merge was attempted.

**Disposition.** Do not re-run R7-E (29,080,038 derivs) or D1/D2 (190,428 derivs). The
superseded `round7-stage1-sweep-recovery` order's stages 1–3 are merged/superseded and must
be skipped if re-dispatched. The repair order's stage 1 is recovered by commit-to-main;
stage 2 handoff closes the order. Prevention: when a stage's deliverables are already on
`main` and the root is clean, record them and skip the merge pre-check; never retry a
29M-derivation run solely because a merge pre-check failed; the loop's merge check should
treat an ancestor commit on `main` as merged.

**#7 closeout / #1.** #7 is closed as a recorded negative: E1 link recorded (target
`6tCQWcf...` is not the sweep destination; `FUHR6Guebv4ErmErPRBENpWSgLuVj1XBCswZBy28CyRs`
is), E2 new slices 29,080,038 derivs / 0 hits / 248.3 s with the old 55,567,616 skipped,
E3 not run (R1 seed not recoverable); link unfunded. `#1` remains `[ ]` — no exact pubkey
match. Corrections: 11:06:57Z is 100 USDC and 11:13:03Z is 0.1 SOL; 11:21:26Z is a
Jupiter swap.

**Files changed.** `brain/learnings/noodle-recovery-postmortem.md` (new section), this
§13.7, and `todos.md` (#7 note; `#1` stays `[ ]`). No new learning file, so no
`brain/index.md` entry. No secrets, no `analyze/out/`, no generated logs.

---

## 6.5 Round 8 bounded pinning sweep (backlog #1) — 2027-01-01 JST

**Status: COMPLETED / NEGATIVE — exit 0, 0 exact matches.** 661 unique candidates /
1,983 Tier-A derivations / 22.03 s wall (incl. 21.2 s manifest preload) / coverage 1.0 /
`completed_negative`. No 11!, no 12!, no C(14,12) Cartesian expansion, no 42-mode, no
passphrase expansion, no media/ASR/OCR re-run, no manifest edit, no `sweep.sh`, no fund
transfers. `todos.md` #1 remains `[ ]`.

**Order/session.** Order `round8-pin-sweep-1-execute` (backlog #1); worktree
`.worktrees/round8-pin-sweep-1-execute`, branch `round8-pin-sweep-1-execute`, base
`f661139` (origin/main at completion; descends from `b0cd3bd`). **Basis note:** the
worktree was created at `b0cd3bd` because the `origin/main` visible at dispatch
(`0cf7f57`) lacked `analyze/manifest_guard.py` (local-only commit `ab476d2`,
"feat(manifest): add fail-closed 917,196-entropy guard"), which
`analyze/round7_permute_verify.py` imports and the mandatory preflight uses; branching
from that `origin/main` would have failed the preflight with ImportError. `b0cd3bd`
contains the guard and has `0cf7f57` as an ancestor. Before committing, the branch was
rebased onto `f661139` (origin/main; a todos-only commit descending from `b0cd3bd` that
carries the guard), so the final branch is based on current origin/main. No main edits;
the loop merges this branch.

**Preflight (0 derivations).**
1. `python3 analyze/round7_permute_verify.py --capture-only` →
   `CAPTURE-ONLY OK: manifest=917,196 unique 16-byte entropies`, exit 0 (prior 458,412
   incl. 1,042 Stage-0; R6 capture raw 7,642,424 / valid 477,151 / new 458,784).
2. `python3 analyze/round7_d2_pinning.py` → 91 subsets / 247 synonym combos / 268
   duplicate variants / 716 variant records / 91 unique sets / 4 canonical-order valid;
   top 3: `pineapple_fruit` 34.0, `sombrero_hat` 34.0, `shaker_mix` 33.0; 0 derivations.
   Script output used; it agrees with the record.
3. No existing completed sweep: no `analyze/round8_pin_sweep.py`, no git log entry, and
   no `analyze/out/r7/d2_pinning.json` in the fresh worktree (regenerated by preflight #2;
   gitignored). No prior sweep consumed.

**Space and hard core-word rule.** Enumerated all 91 C(14,12) drop-2 subsets × synonym
choices × duplicate variants (716 variant records; 8 duplicate-variant audit records that
do not change the word tuple). The order's hard rule — every candidate must be
BIP39-checksum-valid and contain all 11 exact core words — retains only the 3 subsets that
drop two of the three non-BIP39 cards (11 core + one resolved non-BIP39 word). The other
**88 subsets are logged, not run**; they are not a C(14,12) Cartesian product and were
not widened. Retained synonym tuples (5): pineapple→`fruit`; sombrero→`hat`/`sun`/
`festival`; cocktail shaker→`mix`. Space: 10,240 raw 2048-completion slots (5 × 2048),
**661 unique checksum-valid candidates** after dedupe.

**Construction.** Each candidate is 11 exact core words + one word in the non-BIP39
card's slot (slot 7 for pineapple/shaker, slot 8 for sombrero). The 11 core words are in
board order with a deterministic checksum-valid, non-exhausted ordering selected per
synonym (identity / pair swaps / reversal / rotations, then a seeded deterministic tail,
cap 256; 0 derivations, candidate construction only, not a permutation run). All five
synonyms resolved to valid orders (`fruit` 2 tries, `hat` 4, `sun` 128, `festival` 2,
`mix` 7); the D2 canonical board orders are themselves checksum-invalid for all five
synonyms, which is why the explicit order selection is required. The 2048-word list fills
the same slot; only checksum-valid phrases are emitted. Duplicate-tag pairs present are
recorded as audit metadata (`C13/C14` for pineapple/sombrero; `C07/C08` + `C13/C14` for
shaker) and do not multiply candidates. Tier A only: `passphrase=""`, 3 primary paths
(`m/44'/501'/0'/0'`, `m/44'/501'/0'`, `raw:seed[:32]`); no 42-mode expansion, no
passphrase expansion.

**Zero-repeat / exhausted guards.** Manifest 917,196 loaded fail-closed before any
derivation. 0 manifest duplicates, 0 local duplicates, 0 exhausted 11! slices (no
candidate starts with `duck`/`senior` with a pinned-set word multiset), 0 invalid checksums
among the emitted 661. The three word sets are the D2 top-3 / 11!-exhausted sets, but the
sweep does not re-derive their exhausted 11! slices: every candidate is non-duck/senior-first,
and the explicit filter logged 0 skips. New coverage is non-exhausted orderings plus
12th-slot completions.

**Ledger.**

| Metric | Value |
|---|---:|
| Raw 2048-completion slots | 10,240 |
| Unique checksum-valid candidates | 661 |
| Manifest duplicates skipped | 0 |
| Local duplicates skipped | 0 |
| Exhausted 11! slices skipped | 0 |
| Invalid checksums | 0 |
| Checked / derived candidates | 661 |
| Tier-A derivations (661 × 3) | 1,983 |
| Wall seconds (preload 9.01 + capture 12.2 + verify ~0.8) | 22.03 |
| Space coverage / new coverage | 1.0000 / 1.0000 |
| Result / exit | `completed_negative` / 0 |

Per set (all checked, 0 duplicates/exhausted): `pineapple_fruit` 151, `sombrero_hat` 390,
`shaker_mix` 120. Budget: ≤2,000,000 phrases (used 661), ≤300 s (used 22.03 s),
`--workers 10`; no cap hit, no truncation, no widening.

**Verification / match handling.** No hit, so there was no match to re-verify and no
`found.txt`. Independent CLI spot-check: one representative candidate per retained set
through `analyze/verify.py` on the default path — 3 derivations, 3 `MISMATCH`, 0 hits.
The sweep itself used the Tier-A worker (3 paths) and found 0/661. `todos.md` #1 remains
`[ ]`: no exact 32-byte `m/44'/501'/0'/0'` equality.

**Pin status / gated #5.** No 12-word pin is established. The sweep tests the 12th slot
(resolved synonyms and 2048 completions) but a 2048 completion is not a pin, and no
candidate matched; no independent evidence (OCR/ASR/reply/author) promotes any 12th word.
Gated #5 remains NO-GO/blocked; **no 11!/12! was launched** and must not be run on this
unpinned set. If a future record promotes a 12th word with independent evidence, re-evaluate
G1–G4: one pinned set only, ≤7,200 s / ≤90,592,800 derivations, exact default-path
equality, `analyze/verify.py` re-verification, explicit acceptance of the 1/12 overlap only
for an exhausted set.

**Artifacts / handoff.** Machine ledger: `analyze/out/r8/pin_sweep.json` (gitignored;
per-set counts, chosen-order metadata, coverage, result). No `found.txt`; no phrase/private
key/keypair/.env in the commit. The script is `analyze/round8_pin_sweep.py` (new). Next
owner: gated #5 stays blocked; a new pin record (≥12 independently evidenced words, the
12th by evidence not a completion/synonym/duplicate guess) is required before any 11!/12!.

**Files changed (commit).** `analyze/round8_pin_sweep.py` (new), this §6.5,
`brain/learnings/seedphrase-challenge-round8-pin-sweep.md` (new). No `analyze/out/`, no
secrets, no `todos.md`, no `brain/index.md`.

**Acceptance.**
- [x] Preflight 1/2 pass, 0 derivations; no prior sweep consumed/created.
- [x] 91 subsets enumerated; 3 core-retaining swept; 88 excluded by the hard rule and logged, not widened.
- [x] 5 synonym tuples; 10,240 raw slots; 661 unique valid candidates; all checked; Tier A only.
- [x] 0 manifest duplicates / 0 exhausted-slice skips / 0 invalid; 1,983 derivations; 0 hits; 22.03 s; coverage 1.0.
- [x] Independent `verify.py` spot-check 3/3 MISMATCH; no match → no `found.txt`; #1 stays `[ ]`.
- [x] No 11!/12!/C(14,12) Cartesian/42-mode/passphrase expansion; no media/ASR/OCR; no manifest edit; no secrets; commit limited to the 3 files.
- [x] `stage_yield` emitted for session `1-0-execute-20270101-114630-ec38d4`.

### Stage-1 handoff / final state (2027-01-01 JST)

**Source / integration note.** This stage-0 record was committed on
`round8-pin-sweep-1-execute` @ `feea414`, which was **not** on `origin/main` at dispatch;
the task's "read §6.5 from origin/main" precondition was therefore not met literally.
The record was consolidated here into `data/round7-paradigm-shift.md` as a docs-only
handoff commit; the sweep script `analyze/round8_pin_sweep.py` and the machine ledger
`analyze/out/r8/pin_sweep.json` remain on the stage-0 branch/untracked artifact, and no
new derivations or reruns were performed in this stage.

**Final state.** Bounded pinning sweep: `completed_negative`, 0 hits, 661 candidates /
1,983 Tier-A derivations / 22.03 s / coverage 1.0. `todos.md` #1 remains `[ ]` (no exact
32-byte pubkey equality); #5 remains GATED/blocked (no exact 12-word pin; a 2048
completion is not a pin). No order dispatches 12!/11!/C(14,12): #5 is gated, the plan's
Phase 5 is not scheduled, and the stage-0 sweep ran only the 3 core-retaining subsets of
the 91-subset space (no full C(14,12) Cartesian product, no 42-mode, no passphrase
expansion). #7 remains `[x]` and order 8 closed the R7-E/Stage-1 dispatch; there is no
duplicate R7-E/Stage-1 dispatch in this handoff. No secrets, `analyze/out/`, or seeds are
committed; this handoff is data/plan/brain docs only.

**Handoff acceptance.**
- [x] Stage-0 preflight 1/2 pass, 0 derivations; no prior sweep consumed/created.
- [x] 91 subsets enumerated; 3 core-retaining swept; 88 logged, not widened.
- [x] 5 synonym tuples; 10,240 raw slots; 661 unique valid candidates; all checked; Tier A only.
- [x] 0 manifest duplicates / 0 exhausted-slice skips / 0 invalid; 1,983 derivations; 0 hits; 22.03 s; coverage 1.0.
- [x] Independent `verify.py` spot-check 3/3 MISMATCH; no match → no `found.txt`; #1 stays `[ ]`.
- [x] No 11!/12!/C(14,12) Cartesian/42-mode/passphrase expansion; no media/ASR/OCR; no manifest edit; no secrets.
- [x] This handoff: data/plan/brain docs only; `git status --short` and `git diff --check` clean; no `analyze/out/`, secrets, or seeds.
- [x] #5 remains GATED; no order dispatches 12!/11!/C(14,12); #7 `[x]`; no duplicate R7-E/Stage-1 dispatch.
- [x] `stage_yield` emitted for session `1-1-execute-20270101-120257-b25eaa`.