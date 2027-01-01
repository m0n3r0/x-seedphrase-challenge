# Independent Review — Hermes-native (Backlog item 3)

Target wallet: `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`
Status: **unsolved** — no candidate phrase matched the target pubkey deterministically.

## Method (Hermes itself, independent of prior backends)

This review was executed by Hermes using its own vision route (`tools.vision_tools.vision_analyze_tool`,
auxiliary vision model `google/gemini-3.6-flash` via Nous — distinct from the local `qwen2.5vl:3b`,
`gemma3:4b`, EasyOCR, and Tesseract backends used in `data/independent-review.md` and
`data/track-a-visual.md`). `data/track-a-visual.md` was treated as a hypothesis to challenge, not
ground truth; no prompt supplied its badge census or object mapping.

Inputs: `puzzle.jpg` (1280x1280) and `puzzle_1200.jpg` (1200x1200). All probes used constrained
<=320px crops (native 320x320 tiles, tight note crops upscaled to 320px, 60-240px marker contexts
resized to 300-320px), plus 90/180/270-degree rotations, grayscale/contrast variants, and
R/G/B channel splits. Single-question constrained prompts (verbatim transcription, single digit,
one object noun, BIP39-list multiple choice) were used because open-ended 320px overview prompts
produced misreads (see below). ~95 Hermes vision calls total; all crops and scratch probes kept outside git.

## Sticky notes (independent readings)

| Note | Center (1280) | `puzzle.jpg` tight crop | Rotations / channel splits | `puzzle_1200.jpg` |
|---|---|---|---|---|
| Pink | ~(112,530) | `start with the duck` | `start with the duck` (180°, gray) | `start with the duck` |
| Cabinet | ~(960,730) | `not the cat` | `not the cat` (180°, gray) | `not the cat` |
| Yellow | ~(1177,345) | `1 + 7 = 8` | `1 + 7 = 8` (gray); 180° inverted glyphs | `1+7=8` |

Constrained crops agree with `data/independent-review.md` on all three notes. Note that the 320px
overview prompts misread the cabinet note as `feed the cat` / `cut the cat` and the yellow note as
`1+1=3` — further evidence that only crop-constrained readings are usable on this image.

## Marker census (challenging the Track A badge census)

Hermes's 4x4 native-resolution tile sweep (every tile 320x320, no downsampling loss) plus tight
60px digit crops found **8 numbered markers in two distinct styles**, not 7 and not 12:

| Marker | Center (1280) | Style | Hermes tight-crop digit | Adjacent object (Hermes BIP39-constrained, RGB / gray) |
|---|---|---|---|---|
| 1 | (1162,448) | white circular badge, black digit | `1` | `parrot` / `parrot` (near parrot tail, cactus, framed art) |
| 2 | (675,933) | **gold/yellow coin with white `2`** | `2` | `coin` / `sock` (floor between feet/socks) |
| 3 | (282,593) | white circular badge | `3` | `guitar` / OTHER (plant leaves nearby) |
| 4 | (46,656) | white circular badge | `4` | `panda` / `panda` |
| 5 | (1224,769) | white circular badge | `5` | `book` / `book` (pineapple also in crop) |
| 6 | (517,686) | white circular badge | `6` | OTHER / `machine` (computer tower) |
| 9 | (1067,944) | white circular badge | `9` | `sock` / `sock` |
| 12 | (157,817) | white circular badge | `12` | `trophy` / `trophy` |

Cross-checks against `data/track-a-visual.md`:
- **Confirmed**: exactly 7 white circular badges (`1,3,4,5,6,9,12`) at the reported coordinates;
  `puzzle_1200.jpg` shows the same notes and badge set (`1`, `2`, `9` re-read on scaled crops), no additional content.
- **Resolved**: the disputed `2 @ (675,933)` is a distinct gold coin bearing a white `2`, not a white badge and not a
  printed numeral on a random object. Thus the total marker set is `{1,2,3,4,5,6,9,12}` (8 markers), resolving the
  `{1,3,4,5,6,9,12}` vs `{2,3,4,5,6,9,12}` disagreement between the two prior reviews: both were right about
  what they saw, but they were counting different marker styles.
- **Confirmed**: digits `7`, `8`, `10`, `11` are absent as markers (the only other `1`, `7`, `8` glyphs are inside the
  yellow equation and the monitor's `17.8K`). A complete 1..12 numbered-object mapping is **not** visually
  recoverable.
- **Disputed**: Track A H1's `1=duck` is contradicted by the pixels — marker `1` sits on abstract framed art
  next to a parrot/cactus, not a duck. Hermes's marker-9 reading is `sock` (prior backends split `shoe` /
  `sock` / `duck`), and marker 6 is a computer tower (`machine` in BIP39, not `scissors`).

## Duck, cat, and the 12-object scene

Hermes's tile-level object inventory confirms a cluttered room with many BIP39-namable objects:
`duck`, `cat`, `panda`, `parrot`, `cactus`, `guitar`, `book`, `machine` (computer tower), `sock`,
`shoe`, `coin`, `trophy`, `key`, `dice`, `cup`, `banana`, `lemon`, `trumpet`, `monitor`, `clock`,
`rug`, `paper`, `cash`, `hat`, `glove`, `lamp`, `scissors`, `box`, `desk`.

Locating the two clue animals independently:
- Rubber duck A at ~(1117,852) (tile_2_3), ~100px from marker `9` (1067,944) and ~140px from marker `5`.
- Rubber duck B at ~(851,1095) (tile_3_2), near the coin `2` (675,933).
- Cat at ~(1126,1023) (tile_3_3), ~90px from marker `9` and ~180px from duck A.

The duck and cat named by the two sticky notes are therefore clustered around marker `9` on the right/floor
side, not near the pink note on the left wall. This is new spatial evidence that `start with the duck` and
`not the cat` jointly disambiguate the marker-9 cluster (duck, not cat), rather than providing a
global word-1 label for marker `1`.

## Independent 12-word ordering and mechanism proposal

**M_H (stride-7 from the duck/cat cluster)**:
1. `start with the duck` + `not the cat` select the duck at marker `9` as the starting slot and word 1 (`duck`),
   excluding the adjacent cat (`cat` is a BIP39 word and an explicit decoy).
2. `1+7=8` supplies the step size `+7` across the 12 numbered slots (mod 12).
3. Starting from slot 9, the slot order is `9,4,11,6,1,8,3,10,5,12,7,2`.
4. Reading the nearest BIP39-named object at each slot gives the anchored phrase:
   `duck (9), panda (4), ? (11), machine (6), parrot (1), ? (8), guitar (3), ? (10), book (5), trophy (12), ? (7), coin (2)`.

Four slots (`7,8,10,11`) have no visible marker, so their objects are not pixel-recoverable. As a
concrete testable phrase, filling those four positions with prominent unmarked BIP39-named scene
objects in reading order (`cactus`, `trumpet`, `key`, `dice`) yields:

`duck panda cactus machine parrot trumpet guitar key book trophy dice coin`

A competing mechanism **M_H-asc** (literal ascending 1..12 with `1=duck` from the pink note overriding
marker 1, `2=coin`, `3=guitar`, `4=panda`, `5=book`, `6=machine`, `9=sock`, `12=trophy`) yields the
representative phrase `duck coin guitar panda book machine cactus trumpet sock key dice trophy`.
Both are tested below.

## Deterministic verification

`analyze/verify.py` (BIP39 -> SLIP-0010 -> Ed25519 Solana pubkey) run against the target:

```
duck panda cactus machine parrot trumpet guitar key book trophy dice coin
-> derived: 4fgpph77xhSCKEXYkWNoGEx1cerdhxYNTSvi9xfMkXQ7  MISMATCH

duck coin guitar panda book machine cactus trumpet sock key dice trophy
-> derived: vtmLACobE2oRQWpdjUy9SUGTnxVxJgYxc3nFq632aDV  MISMATCH

duck coin guitar panda book machine parrot cactus sock trumpet key dice
-> derived: B3GguTKeg6xW8cMAVvdy3wz9jmD6BjJhPK3wpu3A7F7V  MISMATCH
```

`analyze/search.py` (which imports `verify.py`) swept the 4 unmarked positions over 20 prominent
BIP39-named scene objects (`cactus, trumpet, key, dice, sock, shoe, cup, banana, lemon, monitor,
clock, rug, paper, cash, hat, glove, lamp, scissors, box, desk`) with the 8 anchored words fixed:
- M_H stride-7-from-9: 160,000 phrases x 4 derivation paths -> **no match**
- M_H-asc (ascending 1..12): 160,000 phrases x 4 paths -> **no match**
- M_H stride-7-from-1 (`1,8,3,10,5,12,7,2,9,4,11,6`): 160,000 phrases x 4 paths -> **no match**

Total 480,000 candidate phrases x 4 paths, no exact pubkey match. Exact match is the only
success criterion; this review makes no success claim. No secrets committed, no funds transferred.

## Summary of independent conclusions

1. Three sticky notes and the 8 numbered markers (`1,2,3,4,5,6,9,12`) are confirmed by Hermes's own
   vision on constrained crops; the disputed `2` is a gold coin with a white `2`, not a white badge.
2. Digits `7,8,10,11` do not exist as markers in either JPEG, so the "12 numbered objects 1..12"
   hypothesis remains unestablished.
3. The duck/cat cue pair localizes to the marker-9 cluster, favoring a stride-7 reading order
   (`1+7=8`) starting at marker 9 over Track A's `1=duck` override of marker 1.
4. Object-to-BIP39 naming still has unresolved ambiguity (`3` guitar/plant, `5` book/pineapple,
   `6` machine/computer, `9` sock/shoe/duck), and 4 slots are unrecoverable; no deterministic
   phrase match was obtained.
