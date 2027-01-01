# Learning: validate author cipher hints as decoders before searching

- The @inno_sol tweet hint (`data/tweet-hint.md`) supplies 5 cipher families (8-bit binary ASCII,
  Morse, Unicode Braille, A1Z26, T9 multi-tap) interleaved with `/` separators. Implement and
  self-test all 5 decoders against the raw tweet text first: 63/63 tokens decode unambiguously
  and reproduce the normalized plaintext (`100 USDC`, with Morse `.---- ----- -----` = `100`)
  exactly.
- The attached 1428x628 image is a wallet balance screenshot ($100.00 / 100 USDC) with 0
  trailing bytes — balance proof, not a cipher mapping.
- Applying the 5 families to every visible numeric token in `puzzle.jpg` yields only A1Z26:
  the 7 confirmed badges `1 3 4 5 6 9 12` -> `ACDEFIL` (Round 5's
  [[learnings/seedphrase-challenge-round5-visual]] definitively refuted `(675,933)` as the
  Zcash `Z` logo, not marker `2`), equation `1 7 8` -> `AGH`. A1Z26 badge->word-initial
  disagrees with the wordlist-constrained rule-R mapping 0/7 (and 0/8 even if the refuted
  coin-2 were included); padded 8-bit badge numbers are control chars; T9 badge/equation
  streams contain `1` (no letter key) and yield no BIP39 words.
- Lesson: an author-style hint is not automatically a puzzle ciphertext. Confirm the ciphertext
  actually exists in the target artifact before constructing a search space from it; record the
  negative result so subsequent rounds do not re-derive the same dead end.
