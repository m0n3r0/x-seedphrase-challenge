# Track A — Visual & OCR observations

Target wallet: `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`

Status: **not solved** — no candidate phrase matched the target pubkey deterministically.

## File triage
- `puzzle.jpg`: 1280x1280, progressive JPEG, 350547 bytes, SHA256 `b71f625c3b247d7bab46b252e2b991e5ff472360b909e4bde3dbb5c878e78eb2`
- `puzzle_1200.jpg`: 1200x1200, progressive JPEG, 377690 bytes, SHA256 `15538e957b47bc6be43e05c0b4cd2003ed934da9516f23f0ade0ef2c2eeda725`
- Resized to common 600x600: mean abs pixel diff 1.34/255, max 24 -> same image, downscaled/recompressed. No alternate content.
- JPEG segments: JFIF APP0 + DQT + SOF2 + DHT + SOS only. No EXIF, XMP, COM, or appended bytes after EOI (0 trailing bytes in both).
- Pixel LSB ratios ~0.49-0.50 for R/G/B; no LSB text (`analyze/stego.py`). DCT AC-coefficient LSB stream has 0.10 ones ratio and 0.087 printable ratio -> no JPEG stego text.

## Scene
Chaotic, cluttered AI-generated-looking room/desk/window with city sunset, string lights, confetti,
many scattered objects (panda, cat, dog, rubber duck, trophy, dice, book, key, scissors, guitar/ukulele,
plant, cactus, pineapple, piggy bank, parrot, headphones, toaster, mug, coin, money, skateboard,
banana, paper plane, lemon, disco ball, bottle, trumpet, etc.).

## Legible text (EasyOCR + VLM consensus)
- Tweet overlay on monitor: "It's going to be hard, but I'll be okay" / "@inno_sol" / "your solana quant 17.8K Followers" / "Follow" (matches README X post; background, not the seed).
- Pink sticky note ~ (77,503)-(144,565): **"start with the duck"**
- Note on filing cabinet ~ (930,704)-(990,752): **"not the cat"**
- Yellow sticky note ~ (1142,317)-(1209,372): **"1+7=8"** (glyphs at 1159,328 '1'; 1170,332 '+'; 1184,329 '7'; 1178,349 '8')
- No other reliably legible text. EasyOCR (default, 2x, 3x, 4x, rotations 90/180/270, RGB channels, 7 preprocessing variants, Tesseract PSM 6/10/11 with digit whitelist) found no BIP39 words printed anywhere.

## Numbered-object hypothesis (partial)
Small circled/handwritten digits appear near objects; VLM readings are inconsistent on this cluttered art, but constrained probes agree on:
- `3` @ (269,581) — guitar / plant / headphones context
- `4` @ (41,655) — panda / cat / pillow context (EasyOCR also reads `0` here)
- `6` @ (512,681) — computer case / scissors / desk context
- `5` @ (1213,755) — pineapple / books / bottom shelf context
- `12` @ (144,819) — trophy cup
- `2` @ (675,933) — coin / bottle / sombrero context
- `9` @ (1054,929) — cactus / sneakers / duck / feathers context
- `1+7=8` on yellow sticky note
Missing/conflicting: 1, 7, 8, 10, 11. Multiple-choice BIP39-word labeling (gemma3:4b) gave
3=guitar, 5=book, 12=trophy, 2=coin, 9=shoe, 4=unknown, 6=unknown.
Template matching the '1'/'7'/'8' glyphs from the yellow note against the image found no additional
matching glyphs, so the circled digits use a different font/size.

## Candidate words / hypotheses
- H1 (numbered objects): 12 objects numbered 1..12 map to BIP39 words; "start with the duck" = #1 duck,
  "not the cat" = exclude cat decoy. Best partial mapping: 1=duck, 2=coin, 3=guitar, 4=panda?, 5=book,
  6=scissors?, 9=shoe, 12=trophy. Unconfirmed: 7, 8, 10, 11.
- H2 (arithmetic/index clue): "1+7=8" may encode BIP39 word-index arithmetic or a reading order over numbered objects.
- H3 (text stego / appended data / LSB / DCT stego): ruled out at the file level.

## Verification tooling
- `analyze/verify.py`: BIP39 -> SLIP-0010 `m/44'/501'/0'/0'` -> Ed25519 pubkey; master key and child
  derivation checked against SLIP-0010 ed25519 test vector 1 (m and m/0'). Supports optional passphrase/path.
- `analyze/search.py`: multiprocessing candidate-phrase search over per-position word lists against TARGET
  (~3900 derivations/s on 10 cores, 1 path).
- Note: `sweep.sh` uses `solana-keygen recover --prompt-phrase`, which is not a valid flag in the
  installed solana CLI; `analyze/verify.py` is the working deterministic verifier.
- No candidate phrase has matched the target pubkey yet.

## Phase 4 — encoding/cipher hypotheses (confirmed / refuted)

### Exact badge census (confirmed)
The numbered markers are **white circular badges (~30x30 px) with dark digits**, not handwritten
circled numerals. Detector: near-white low-saturation connected components (min>185, max-min<28,
area 350-900, dark-ring ratio >0.5), cross-checked by center-surround filtering, circular
template matching, Hough circles (r=12..18), multi-scale scans (r=8..28), and red-blob search.
Exactly **7** badges exist in `puzzle.jpg`:

| digit | center (1280) | center (1200) | VLM object probes (qwen / gemma) |
|---|---|---|---|
| 1 | (1162,448) | (1089,420) | parrot / parrot (on abstract framed art) |
| 3 | (282,593) | (264,556) | guitar / guitar |
| 4 | (46,656) | (43,615) | panda vs cat (see "not the cat") |
| 5 | (1224,769) | (1148,721) | pineapple / pineapple (also book, airplane) |
| 6 | (517,686) | (485,643) | computer / computer (also scissors, cable) |
| 9 | (1067,944) | (1000,885) | shoe / sock (also rubber duck, cactus, feathers) |
| 12 | (157,817) | (147,766) | trophy / cup (also tea) |

Digits 2, 7, 8, 10, 11 are **absent as badges** in this style. A VLM sweep of the 45 strongest
center-surround peaks (80x80 tiles, 5x upscale, constrained token answer) returned "none" for all
non-badge peaks. EasyOCR/Tesseract digit sweeps and red-pixel blob analysis found no
additional marker numbers. Earlier "2 @ (675,933)" was a white digit-like coin/object, not a
badge (template correlation 0.18 vs 0.62-0.83 for real badges); VLMs disagree on it (2 vs 12).

### `puzzle_1200.jpg` (refuted as alternate source)
Same 7 badges at 0.9375-scaled coordinates, no extra badges, no alternate content — consistent with
the earlier 600x600 diff (mean abs 1.34/255). It adds no new digits or details.

### Reading-order / cipher tests (refuted against target)
- `1+7=8` as a +7 mod-12 step over numbered objects gives order
  `1,8,3,10,5,12,7,2,9,4,11,6`; starting from the rubber duck at badge 9 gives
  `9,4,11,6,1,8,3,10,5,12,7,2`. Both are complete permutations of 1..12, so the
  arithmetic clue is plausibly a step-size hint, but the 5 missing badge numbers prevent a
  complete object mapping.
- Deterministic `analyze/verify.py` checks against `TARGET`: consecutive BIP39 words from
  `duck` (up/down), BIP39 indices 1..12 and 12..1, `step7_1_12`, `duck + 7*k`
  (k=0..11, step sizes 1..29 in both directions), and `duck + 7` — **all MISMATCH**.
- Bounded search over 160,000 scene-object phrases using the best partial mapping
  (1=duck, 2=coin, 3=guitar, 4=panda, 5=book, 6=scissors, 9=shoe, 12=trophy;
  20 BIP39 object words at positions 7,8,10,11, 4 derivation paths) — **no match**.
- "start with the duck" cannot be badge 1's object: badge 1 sits on abstract framed art next to a
  parrot; the duck near the pink note is unnumbered, while a rubber duck sits near badge 9.
  "not the cat" disambiguates badge 4 (panda/cat/pillow context) toward panda.
- VLM object labeling on 80x80 5x crops with small-list multiple-choice remains inconsistent
  between `qwen2.5vl:3b` and `gemma3:4b` (long word lists collapse to a single token), so no
  reliable full 12-word mapping is obtainable from the visible clues alone.

### Open gap for phases 5-6
The 5 missing badge numbers (2,7,8,10,11) and their objects are not visually recoverable with
the available detectors/VLMs; a complete 12-word candidate phrase has not been produced.

## Phase 5 — deterministic verification (negative result)

Status: **not solved**. No candidate phrase produced an exact pubkey match to
`6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`.

Verifier checks: `analyze/verify.py` matches SLIP-0010 ed25519 vector 1 (master key
`2b4be7f1...` and `m/0'` key `68e0fe46...`); `analyze/phase5_verify.py` was cross-checked
against `pubkey_from_words` on all 9 derivation paths below.

Paths tested (9): `m/44'/501'/0'/0'`, `m/44'/501'/0'`, `m/44'/501'/0'/0`,
`m/44'/501'`, `m/44'/501'/0'/1'`, `m/44'/501'/0'/1`, `m/44'/501'/1'/0'`,
`m/44'/501'/0'/0'/0'`, `m/44'/501'/0'/0'/0`.

| Family | Phrases | Passphrases | Paths | Derivations | Result |
|---|---|---|---|---|---|
| `index_arithmetic` (all 12-word consecutive BIP39 windows fwd/rev; ±1..±2047 arithmetic progressions from `duck`; small-start ±1..±29) | 6,915 | 9 (`""`, `1+7=8`, `duck`, `start with the duck`, `not the cat`, `inno_sol`, `your solana quant`, `solana quant`, `It's going to be hard, but I'll be okay`) | 9 | 560,115 | no match |
| `phase4_object_160k_x4orders` (phase-4 partial mapping, 8 fixed positions + 20^4 unknown words, 4 orders: asc, desc, step7 from 1, step7 from duck@9) | 640,000 | 1 (`""`) | 9 | 5,760,000 | no match |
| `census_object` (3 corrected-badge-census mapping variants × 2 step-7 orders × 20^4 unknown words) | 960,000 | 1 (`""`) | 9 | 8,640,000 | no match |
| `analyze/search.py` on phase-4 160k candidate JSON | 160,000 × 3 passphrases (`1+7=8`, `duck`, `start with the duck`) | 3 | 4 (defaults) | 1,920,000 | no match |

`analyze/verify.py` CLI was also exercised on 6 canonical index/step-7 candidates
(`bip39_1_to_12`, `bip39_12_to_1`, `step7_1_12`, `duck_desc`, `duck_asc`, `duck_step7`): all MISMATCH.

Total: **16,880,115 new derivations over ~1.77M phrase evaluations**, no exact match.
An intermediate unbounded census variant (54 known-slot choices × 20^5 unknown slots × 2 orders)
was aborted at 600s after >1.2M phrases with no match; use the bounded `CENSUS_VARIANTS`
family in `analyze/phase5_verify.py` instead of repeating it.

### Remaining gap
The searched space covered BIP39 index/arithmetic orderings and object-word phrase families
under the phase-4 partial mapping and exact badge census. A solution requires either the 5
missing badge numbers/objects or a different encoding not yet identified; do not repeat the
families above in the next round.

## Phase 6 — consolidated record & review

**Result: NOT SOLVED.** The target pubkey
`6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV` was **not matched** by any candidate phrase.
No secret key, seed phrase, or keypair file was recovered or committed; no funds were transferred.
The only success criterion is an exact BIP39 -> SLIP-0010 Ed25519 pubkey match, and none occurred.

### Verified observations (consensus across Track A and independent reviews)
Sources: this file, `data/independent-review.md` (4 backends: qwen2.5vl:3b, gemma3:4b,
EasyOCR, Tesseract), `data/independent-review-opencode.md` (opencode-driven VLM probes).
- Both JPEGs are the same scene (1280x1280 vs 1200x1200, mean abs pixel diff 1.34/255);
 _file-level stego is ruled out_ (no EXIF/XMP/COM/trailing bytes, pixel LSB ~0.50,
  DCT AC LSB printable ratio 0.087). No BIP39 words are printed as text anywhere.
- Sticky notes (verbatim, all backends): `start with the duck` (pink), `not the cat` (cabinet),
  `1 + 7 = 8` (yellow). Monitor tweet overlay is background (`@inno_sol`, `your solana quant`,
  `It's going to be hard, but I'll be okay`).
- Exactly **7** white circular number badges exist by deterministic detection: `1, 3, 4, 5, 6, 9, 12`.
 Digits 2, 7, 8, 10, 11 are absent in that style. Independent review's digit probes instead found
  `{2, 3, 4, 5, 6, 9, 12}` (missed badge 1, treated `2 @ (675,933)` as a digit-like coin);
  intersection `{3, 4, 5, 6, 9, 12}`, with `1` vs `2` as the one unresolved marker conflict.
- Adjacent-object readings disagree between models and with Track A (e.g. `5`: pineapple vs book;
  `4`: panda vs cat/pillow/earphones; `9`: shoe/sock vs cactus/feather; `6`: computer case vs
  scissors). Several adjacent objects (`pineapple`, `plant`, `computer`, `feather`, `sneaker`,
  `bottle`) are **not** in the BIP39 English wordlist, so literal object naming cannot be assumed.
- README states "No passphrase", so empty passphrase is primary; `analyze/verify.py` remains the
  authoritative deterministic verifier (SLIP-0010 ed25519 test vector 1 cross-checked).

### Consolidated negative results (exact-match only)
| Source | Space checked | Result |
|---|---|---|
| `analyze/verify.py` CLI | 6 canonical index/step-7 phrases | MISMATCH |
| `data/independent-review.md` | 124,416 consensus-backed combinations x 2 paths + representative phrases | MISMATCH |
| `data/independent-review-opencode.md` | 4 gemma3:4b / partial-mapping 12-word phrases (derived pubkeys logged there) | MISMATCH |
| `analyze/phase5_verify.py` | 16,880,115 derivations over ~1.77M phrases, 9 paths, 9 image-hinted passphrases on the small family | MISMATCH |
| `analyze/search.py` | 160,000 phase-4 candidates x 3 passphrases x 4 paths | MISMATCH |
| Aborted unbounded census variant | >1.2M phrases (345M-space, 600s timeout) | aborted, no match |

Searched and ruled out: all 12-word consecutive BIP39 windows fwd/rev; arithmetic progressions
from `duck` (step ±1..±2047) and small-start ±1..±29; BIP39 indices 1..12 and 12..1;
step-7 permutations from 1 and from duck@9; 640k phase-4 partial-mapping object phrases x 4
orders; 960k exact-census object phrases x 3 variants x 2 step-7 orders. Do **not** repeat
these families in the next round.

### Remaining unknowns
1. The 5 missing badge numbers (2, 7, 8, 10, 11) and whether `2 @ (675,933)` is a badge or
   a coin-like object; the badge-1 vs badge-2 conflict between reviews.
2. A reliable object -> BIP39 word naming rule (synonym/category/wordlist substitution) for
   non-BIP39 objects such as pineapple, computer, plant, feather, sneaker.
3. The meaning of `1 + 7 = 8`: step-7 permutation, BIP39 word-index arithmetic, an
   8-word sequence, or a true statement confirming a counting rule.
4. Which duck `start with the duck` refers to (pink note has an unnumbered duck; a rubber duck
   sits near badge 9; badge 1 sits on framed art by a parrot), and whether `not the cat` only
   excludes a decoy.

### Highest-value next hypotheses (ordered)
1. **Resolve the marker census conclusively.** Calibrate a digit-glyph template/classifier on the
   7 confirmed badges and scan the full image at native resolution (including `puzzle_1200.jpg`
   unscaled) for alternate-style / occluded / smaller markers, specifically adjudicating
   `2 @ (675,933)` and the absence of 7, 8, 10, 11. Without the 1..12 mapping, word-order
   search remains underdetermined.
2. **Establish the object -> BIP39 naming rule before searching.** Use a wordlist-constrained
   canonical mapping (synonym/category/substring) for every numbered object, cross-checked by
   two VLMs on <=6-candidate probes; then search only that mapping rather than 20-word pools.
   The `5`=pineapple vs book conflict is the sharpest single discriminator.
3. **New `1+7=8` interpretations not yet covered by phase 5:** (a) BIP39 word-index relation
   `index(word8) = index(word1) + index(word7)` as a filter over scene-object phrases;
   (b) reading 1, 7, 8 as BIP39 word indices (`ability`, `abstract`, `absurd`, 0-based) or
   1-based (`abandon`, `balance`, `banana`) as literal clue words; (c) an 8-word sequence
   starting with duck rather than a 12-word step-7 permutation.
4. **Letter/constraint-based word search (M5).** qwen's alternative reading — `start with the duck`
   = first word starts with `d`, `not the cat` = second word does not start with `c` — combined
   with BIP39 scene-object vocabulary and independent `analyze/verify.py` checking. This is a
   distinct mechanism from the object-number mapping and has not been swept.
5. **Path/passphrase check on any new candidate family.** README says no passphrase, so test
   `""` first, then the 9 paths in `analyze/phase5_verify.py` plus image-hinted passphrases
   only for small bounded families.

## Phase 7 — round-3 unswept mechanisms (negative result)

Status: **NOT SOLVED**. Exact pubkey match to `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV` did not occur.
Tool: `analyze/round3_verify.py` (imports `analyze/verify.py` primitives; fast derivation loop
cross-checked against `pubkey_from_words` / `derive_path` on `["abandon"]*12`, and `analyze/verify.py`
CLI exercised on a representative canonical candidate). No phase-5 families or unbounded 345M
search were repeated; no 20-word Cartesian pools were used.

Inputs (round-2 canonical naming rule R):
- `R7 = {1:parrot, 3:guitar, 4:panda, 5:book, 6:tower, 9:sock, 12:trophy}` (7 white badges).
- `R8 = R7 + {2:coin}` (adds the distinct gold coin bearing a white `2` from the Hermes review).
- Small canonical pools of prominent unmarked scene objects (BIP39 only):
  `V8 = {duck, coin, cactus, key, dice, cup, banana, lemon}`,
  `V10 = V8 + {trumpet, scissors}`, `V_CORE = V10 + {shoe, machine, paper, cash, hat, glove, lamp, box, desk, cat}`.
- `D_WORDS` = all 11 BIP39 d-words in the canonical scene vocabulary (`desk, diamond, dice, dog, doll, dolphin, donkey, door, dress, drum, duck`);
  `NON_C_WORDS = V8 \ {c...}` = `{duck, key, dice, cup, banana, lemon}`.
- Reading orders: ascending `1..12`, descending `12..1`, `+7` from 1, `+7` from 9 (duck cluster),
  and new `-7` from 1 (`1,6,11,4,9,2,7,12,5,10,3,8`).

| Family | Mechanism | Phrases | Passphrases | Paths | Derivations | Result |
|---|---|---|---|---|---|
| `canonical_R7` | R7 fixed, 5 unknown slots from V8, 5 orders | 163,840 | 1 (`""`) | 9 | 1,474,560 | no match |
| `canonical_R8` | R8 fixed, 4 unknown slots from V10, 5 orders | 50,000 | 1 (`""`) | 9 | 450,000 | no match |
| `m5_letter` | M5: w1 starts with `d` (11 D_WORDS), w2 does not start with `c` (6 NON_C_WORDS), R7 elsewhere, 4 unknown slots from V8, asc + step7-from-1 | 450,560 | 1 (`""`) | 9 | 4,055,040 | no match |
| `idx_arithmetic` | `1+7=8` as `idx(w8)=idx(w1)+idx(w7)` (0-based, 1-based, mod 2048), w1 in D_WORDS, w7 in V_CORE, w2 in NON_C_WORDS, R7 elsewhere, 2 orders | 384,000 | 1 (`""`) | 9 | 3,456,000 | no match |
| `idx_plus7` | `1+7=8` as `idx(w8)=idx(w1)+7` (0-based, 1-based, mod 2048), w1 in D_WORDS, w2 in NON_C_WORDS, R7 elsewhere, 2 orders | 168,960 | 1 (`""`) | 9 | 1,520,640 | no match |
| `literal_indices` | `1+7=8` as literal BIP39 words at indices 1,7,8 (0-based `ability, abstract, absurd`; 1-based `abandon, balance, banana`), R7 elsewhere, 2 orders | 1,280 | 9 (image-hinted) | 9 | 103,680 | no match |
| `eight_word_duck` | 8-word sequence starting with `duck`, w2 in NON_C_WORDS, w3..w6 from R7, w7 in V_CORE, w8 by idx relation (or V8 if sum >= 2048); tested as 8-word phrase and as first 8 of a 12-word phrase with canonical tail `sock trophy coin key` | 410 | 9 (image-hinted) | 9 | 33,210 | no match |

Total: **1,219,050 phrase evaluations / 11,093,130 derivations**, no exact match. Empty passphrase
was tested first on every family; the 9 image-hinted passphrases were applied only to the two small
families (`literal_indices`, `eight_word_duck`). All 9 derivation paths from phase 5 were used.

Do not repeat these seven families in a subsequent round. The 5 missing badge numbers (2,7,8,10,11)
and the exact `1+7=8` mechanism remain unresolved; a solution requires a new visual/encoding
hypothesis rather than a wider version of the same canonical-object Cartesian product.
