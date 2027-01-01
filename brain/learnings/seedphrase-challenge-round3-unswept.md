# Learning: round-3 unswept mechanisms and bounded negative results

- `analyze/round3_verify.py` swept the three mechanisms left untested after phase 5:
  M5 letter constraints (`w1` starts with `d`, `w2` not `c`), new `1+7=8` interpretations
  (`idx(w8)=idx(w1)+idx(w7)`, `idx(w8)=idx(w1)+7`, literal BIP39 words at indices 1/7/8,
  8-word sequence from `duck`), and the exact round-2 canonical object mapping R
  (`1=parrot, 3=guitar, 4=panda, 5=book, 6=tower, 9=sock, 12=trophy`, plus `2=coin`).
  Total 1,219,050 phrase evaluations / 11,093,130 derivations over 9 paths: no exact match.
- Throughput (~22k derivations/s on 10 cores) is not the bottleneck; caching the BIP39 seed
  per passphrase and checking all 9 paths inside one worker makes bounded sweeps cheap.
  Record exact family definitions and counts in `data/track-a-visual.md` phase 7 so later
  rounds never repeat them.
- Rule R's fixed words disagree with M5's `w1` constraint (`parrot` vs `d*`), so the two
  mechanisms cannot both describe the same phrase; treat them as competing hypotheses, not
  additive constraints, when bounding a search space.
