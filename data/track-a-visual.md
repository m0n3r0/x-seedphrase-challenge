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
