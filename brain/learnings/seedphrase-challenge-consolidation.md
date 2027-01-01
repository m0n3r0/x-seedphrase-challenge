# Learning: consolidate negative search space before the next decode round

- Across Track A and two independent reviews (`data/independent-review.md`,
  `data/independent-review-opencode.md`), all backends agree on the three sticky notes but
  disagree on one badge (`1` vs `2`) and on adjacent-object names. Only 7 markers are
  reproducibly detected, so a 1..12 object numbering is not established by the pixels.
- BIP39 wordlist membership is a hard, cheap filter on object-to-word hypotheses:
  `pineapple`, `plant`, `computer`, `feather`, `sneaker`, `bottle` are not BIP39 words,
  while `duck`, `coin`, `guitar`, `panda`, `book`, `scissors`, `shoe`, `trophy` are.
  Require a wordlist-constrained naming rule before launching a phrase search.
- ~1.77M phrase evaluations / 16.88M derivations across 9 Solana paths and 9
  image-hinted passphrases produced no pubkey match, so verification throughput is not the
  bottleneck. Record the exact searched families as "do not repeat" in `data/track-a-visual.md`
  and spend the next round on the unresolved visual mechanism (marker census, naming rule,
  meaning of `1+7=8`) instead of widening the same 20-word Cartesian product.
