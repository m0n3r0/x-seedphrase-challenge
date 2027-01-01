# Learning: round-7 Stage-0 design — premise gates, disjoint families, and the 11! frontier

- **Round 6 handoff is solid:** `ab3a392` reports `4,924,128` zero-repeat derivations (42 modes +
  19 passphrases) with 0 matches. Re-running `analyze/round6_verify.py --self-test` passes
  `42/42` distinct modes (3 Tier-A + 18 other R5 + 21 new R6), all §4.3 vectors, and zero-overlap
  tree parity. `preload_prior_entropies()` rebuilds **458,412** prior 16-byte entropies
  (+1,042 Stage-0 probes) in `9.10s`; `b2_prior=11,042`. Do not re-run the R6 sweep.
- **Premise validation is cheap and worth doing first:** 3 valid canonical phrases (12-word
  `abandon…about` with entropy `00…00`, 12-word `legal winner…yellow` with entropy `7f7f…`,
  24-word repeat) x 6 passphrases (`""`, `TREAT`, `test`, `password`, `inno`, `1+7=8`) x 42 modes
  = **756 derivations, 0 hits**. The 12x `abandon` variant is checksum-invalid. This closes the
  "known test vector" premise and is a good model for a fast Tier-0 gate before any large family.
- **Media access is a real blocker:** the direct `pbs.twimg.com/media/H0VkB2cHjIxNcHpl.mp4?name=orig`
  URL returns **404**. The final-hint audio/OCR family must use `api.fxtwitter.com`/tweet HTML media
  fallback and record the exact URL/HTTP; if that also fails, emit an explicit blocker rather than
  claiming audio was analyzed.
- **R6's 458,784 new entropies were not persisted.** For a zero-repeat R7 sweep, regenerate the R6
  family outputs in capture-only mode (iterate generators with `tier_b_sink`, no PBKDF2/Ed25519) and
  add their entropies to the 458,412 preload before running R7. This is the combined-manifest step.
- **The big remaining frontier is the full 11! permutation**, not another order heuristic: R6-A ran
  12 `CORK_ORDERS`, 24 rotations, 66 swaps + 132 single moves, and 12-slot 2048 completions, but not
  all permutations of the pinned 12-word set. With `w1=duck` pinned, 11! = 39.9M raw -> ~2.5M valid
  -> 3 primary modes (~7.5M derivs, ~6 min/set). This needs a long-run cap (1800s), unlike R6's 280s.
- **Design rule that kept Round 7 disjoint:** share vocabulary, never mechanism. R7-D may reuse the
  11 corkboard words but must use full 11!/graph orders, not R6-A's order list. R7-E may reuse top
  phrases but must use account/change/address paths outside R6's 42 fixed-index modes. R7-B must use
  route/Vigenere/Quagmire/numeric index on the raw 63-token stream, not R4's word substitution.
- **Premise gates before compute:** G1 valid BIP39/12-24 words; G2 exact 12-word set from the
  corkboard/badge pool; G3 `w1=duck`; G4 video audio stream; G5 tweet plaintext is not the seed;
  G6 Round-1/target shared-seed evidence. A failed gate skips the expensive branch and records why.
- **Round 7 family map:** A canonical vectors + full-sentence/numeric passphrases; B tweet ciphertext
  route/Vigenere/Quagmire/index stream; C audio + every-frame OCR (new modalities vs R6's VLM
  quadrants); D physical 2x7 + red-string graph + full 11!; E Round-1 funding link + derivation
  index lattice. Optional F: French/non-English or remaining passphrase premise.
- **Next action:** Stage 1 implements/executes A-E in order with the combined manifest, 42-mode
  self-test, and stop-on-match; logs per-family counts and appends to `data/round7-paradigm-shift.md`.
  `todos.md` `#1` stays `[ ]` until an exact pubkey match is verified.