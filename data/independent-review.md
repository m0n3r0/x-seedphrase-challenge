# Independent Review — Backlog item 2

Target wallet: `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`
Status: **unsolved** — no candidate phrase matched the target pubkey deterministically.

## Method (independent of `data/track-a-visual.md`)

`data/track-a-visual.md` was treated as a hypothesis to challenge, not ground truth. No VLM prompt
included its findings. Four distinct backends were run on `puzzle.jpg` (1280x1280) and
`puzzle_1200.jpg` (1200x1200):

| Backend | Views |
|---|---|
| `qwen2.5vl:3b` (Ollama) | full image, 4x4 and 8x8 tile grids (3x upscale), 180px digit crops (4x), tight note crops (8x), `puzzle_1200.jpg` 4x4 tiles |
| `gemma3:4b` (Ollama) | same views, independent temperature-0 runs |
| EasyOCR | 2x full image at rotations 0/90/180/270, 4x4 tiles at 2x, tight note crops at 8x, bounding-box pass |
| Tesseract (PSM 6/11, digit whitelist, adaptive threshold) | 2x full image at 4 rotations, 8x8 tiles at 4x, note crops at 8x |

Tile probes used single-question constrained prompts (digit-or-NONE, one object noun, verbatim text)
because open-ended full-image prompts produced severe hallucination on both VLMs.

## Agreements across backends

1. **Sticky notes (verbatim, all four backends)**:
   - pink ~ (81,509)-(136,540): `start with the duck`
   - cabinet ~ (933,710)-(985,748): `not the cat`
   - yellow ~ (1156,324)-(1196,363): `1 + 7 = 8`
   - EasyOCR on `puzzle.jpg` is the cleanest transcriber for all three; both VLMs agree on 8x note crops.
2. **Monitor overlay**: `It's going to be hard, but I'll be okay`, `@inno_sol`,
   `your solana quant 17.8K Followers`, `Follow`. Background only.
3. **No BIP39 words are printed as text** anywhere in either JPEG (consistent with Track A).
4. **Reproducible circled/handwritten digits** (both VLM tile/digit probes + EasyOCR; agrees with Track A's locations):
   - `2` ~ (675,933), `3` ~ (269,581), `4` ~ (41,655), `5` ~ (1213,755),
     `6` ~ (512,681), `9` ~ (1054,929), `12` ~ (144,819)
   - `puzzle_1200.jpg` shows the same note/digit set; no additional text appears.
5. **Clue-phrase consensus**: `start with the duck` points to the duck as the first word/starting object;
   `not the cat` excludes the cat (notably `cat` *is* a BIP39 word); `1+7=8` is an arithmetic/index
   clue, not a printed word.

## Disagreements and unique candidates

### Digit-to-object readings (digit -> object)

| Digit | qwen2.5vl:3b | gemma3:4b | Track A (hypothesis) | BIP39 status of candidate |
|---|---|---|---|---|
| 2 | coin | bottle / coin (spot probe) | coin | coin yes, bottle no |
| 3 | guitar / plant | guitar | guitar / plant / headphones | guitar yes, plant no |
| 4 | earphones / puzzle piece | panda / pillow | panda / cat / pillow | panda yes, puzzle yes |
| 5 | pineapple | pineapple | book | pineapple **no**, book yes |
| 6 | computer tower / cables | computer / cables | computer case / scissors | tower/cable/scissors yes |
| 9 | sock / feather | sock / shoe / ball | cactus / sneakers / duck | sock/shoe yes, feather no |
| 12 | trophy | trophy / cup | trophy | trophy yes, cup yes |

Key conflict: both VLMs read digit `5` next to a **pineapple**, while Track A guessed `book`.
`pineapple` is not in the BIP39 English wordlist, which directly challenges the assumption that
the adjacent object's literal name is the mnemonic word. Several other digit-adjacent objects
(`plant`, `feather`, `cables`) are also non-BIP39. A naming rule (synonym, category word, or BIP39
wordlist constraint) is still unestablished.

### Full-image mechanism probes

Both VLMs chose "(1) objects labeled with numbers 1-12 giving the word order" when forced to pick
a mechanism, but their supporting evidence was fabricated: `qwen2.5vl:3b` returned twelve identical
`(1280,1280)` coordinates and claimed the three sticky notes were "not directly visible";
`gemma3:4b` returned grid-like coordinates and a speculative 12-word list containing non-BIP39
strings (`MECHANISM`, `CRYPTOGRAPHY`, `START WITH THE DUCK`, etc.). Treat full-image VLM mechanism
answers as noise; only crop-constrained readings are usable.

### Clue-phrase interpretations (unique readings)

- `start with the duck`: all agree the first word or starting point is the duck. Unique qwen full-image
  reading: "the duck is near the panda, suggesting the first word is duck". Gemma spot probe placed a
  duck in the pink-note crop; qwen full-image located yellow ducks at (1095,828) and (1155,886).
  Duck position remains uncertain.
- `not the cat`: qwen full-image read "cat is near the cactus, suggesting the second word is cat"
  (contradicts the note); gemma full-image read "indicates the last word in the sequence";
  Track A and the literal reading treat it as excluding a cat decoy.
- `1+7=8`: readings diverge — qwen full-image claimed a clock shows `1+7=8` and made the third word
  `eight`; gemma full-image read "suggests the 8th word"; gemma spot probe read the yellow note as
  `7` and named a clock; both VLMs on tight crops confirmed the literal equation `1 + 7 = 8` on the
  yellow note. No backend produced a defensible decoding of this equation.

### Challenge to Track A H1 ("12 objects numbered 1..12")

Only **7** circled digits (2,3,4,5,6,9,12) are reproducibly visible. The digits `1`, `7`, `8` occur
only inside the yellow `1+7=8` note, and `10`, `11` were not found by any backend, including
Tesseract digit-whitelist sweeps and 8x8 tile probes. Therefore "12 objects numbered 1..12" is
**not established** by the pixels. Distinct alternative mechanisms to test:

- **M1 (Track A H1)**: 12 numbered objects read 1..12; missing numbers are hidden or stylized.
- **M2 (stride-7 order)**: start at the duck, step +7 per word (`1+7=8` defines the stride); `not the cat`
  excludes a decoy from the count.
- **M3 (index arithmetic)**: BIP39 word index of word 8 equals index(word 1) + index(word 7).
- **M4 (checksum / red herring)**: `1+7=8` is a true statement confirming a counting rule rather than
  adding new information.
- **M5 (word search)**: pick BIP39-named objects from the clutter in an order set by the notes, with
  the cat as an explicit decoy.

## Deterministic verification

`analyze/verify.py` (BIP39 -> SLIP-0010 `m/44'/501'/0'/0'` -> Ed25519 Solana pubkey) was exercised on
representative consensus-backed phrases, e.g.:

```
duck coin guitar panda book scissors cactus cup shoe cactus cup trophy
-> derived: BTSuqXz3wm48mCUv4ivrQrbhDqdqgSqx3f3wt28y5ZLB  MISMATCH
```

`analyze/search.py` (which imports `verify.py`) swept 124,416 consensus-backed combinations over
2 Solana paths (`m/44'/501'/0'/0'`, `m/44'/501'/0'`): **no match**.
No exact-match solution was found; this review makes no success claim. No secrets committed, no funds
transferred.

## Cross-check against the later badge census on `main`

After this review was run, a concurrent session updated `data/track-a-visual.md` with an exact
white-circular-badge census reporting **7** badges: `1, 3, 4, 5, 6, 9, 12` (badge `1` at
(1162,448) on framed art; `2 @ (675,933)` classified as a digit-like coin, not a badge).
Our independent probes found `{2, 3, 4, 5, 6, 9, 12}` and missed badge `1`. Intersection is
`{3, 4, 5, 6, 9, 12}`; the single disagreement (`1` vs `2`) is a concrete item for a
follow-up check. Both reviews independently converge on the core challenge: only **7** marker
numbers exist, so a 1..12 mapping is not visually recoverable.

## Recommendations

1. Prove or disprove the existence of digits `1`, `7`, `8`, `10`, `11` (especially near the duck/cat)
   before investing in a 1..12 word-order search; M2/M3 change the required order completely.
2. Establish how an adjacent object maps to a BIP39 word — the `5`=pineapple disagreement shows the
   literal object name cannot be assumed.
3. Do not rely on open-ended full-image VLM descriptions; both local models fabricated objects,
   coordinates, and even a 12-word phrase on this image.
