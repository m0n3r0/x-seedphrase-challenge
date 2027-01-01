# Round 2 — Marker census & wordlist-constrained naming rule

Target wallet: `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`
Status: **unsolved** — no candidate phrase matched the target pubkey deterministically. This round conclusively resolves the marker census and establishes the object -> BIP39 naming rule; it does not claim a secret key.

## 1. Calibrated marker census (deterministic)

Tool: `analyze/round2_markers.py` (calibrates digit-glyph templates on the 7 confirmed white badges, then scans both JPEGs at native resolution).

### Calibration
- Badge geometry: white disk radius ~15 px (diameter ~31 px), dark outer ring r=16..18, dark glyph height 14 px (rows y-7..y+6), stroke ~3 px, centered in disk.
- Refined centers in `puzzle.jpg`: `1` (1161,448), `3` (281,593), `4` (46,655), `5` (1223,769), `6` (516,686), `9` (1067,943), `12` (156,817).
- Glyph templates auto-aligned by ink bbox. Calibration check: `'1'` from badge 1 vs `'1'` split from badge 12 gives IoU 0.662, NCC 0.762 (same font). Splitting badge 12 also yields an authentic 14x14 `'2'` template in the same font.
- Calibrated radial classifier (white annulus r=9..14, dark ring r=16..18, dark core r<=7, white core r<=7) reproduces all 7 known badges with score 0.834-0.937 and rejects every other region.

### Native-resolution scan (`puzzle.jpg` 1280x1280, `puzzle_1200.jpg` 1200x1200)
- **Exactly 7 white circular badges** in each JPEG, all within 1 px of the 0.9375-scaled known centers: `{1, 3, 4, 5, 6, 9, 12}`. No smaller, occluded, or alternate-style white badges exist. Relaxed thresholds admit only 4-5 much weaker non-badge regions (score 0.54-0.64 vs 0.68-0.94 for real badges) with no valid digit glyph.
- Dark-glyph template matching across the full image: all >=0.90 peaks coincide with the 7 badges; highest non-badge correlation 0.83 (clutter overlap). Light-glyph (white-on-dark) matching: max 0.64 (noise); no alternate-style digit marker matches the calibrated glyphs.
- Digits **7, 8, 10, 11 are absent as markers** in both JPEGs. A complete 1..12 numbered-object mapping is not visually recoverable, so the `1+7=8` step-7 permutation cannot be completed from the pixels.

### Adjudication of `2 @ (675,933)`
- Not a white circular badge: fails the calibrated radial classifier; its glyph is ~45-50 px tall (3.5x the 14 px badge digits), a large dark-outlined numeral on a light/gold surface rather than a 14 px dark digit inside a 31 px white disk.
- Best NCC against the authentic badge-12 `'2'` template (with shift search) is 0.224; IoU 0.073-0.207. On <=6-candidate VLM probes (`analyze/round2_vlm.py`), qwen2.5vl:3b chose `A) digit 2` and gemma3:4b chose `B) digit 12`; an open digit probe returned `7` from both models on a 120px crop. The readings disagree, confirming it is a distinct decorative element, not part of the 7-badge census.
- Conclusion: the marker set is `{1,3,4,5,6,9,12}` (7 markers), resolving the earlier `{1,3,4,5,6,9,12}` vs `{2,3,4,5,6,9,12}` conflict in favor of badge 1 and against counting the (675,933) glyph as a badge.

## 2. Wordlist-constrained object -> BIP39 naming rule

Two local VLMs (`qwen2.5vl:3b`, `gemma3:4b`) were cross-checked on <=6-candidate probes (160x160 marker crops upscaled to 320px, temperature 0; `analyze/round2_vlm.py`):

| Marker | qwen2.5vl:3b | gemma3:4b | Wordlist-constrained rule output |
|---|---|---|---|
| 1 @ (1161,448) | `cactus` (1_parrot), `parrot` (1_parrot2) | `parrot` (1_parrot), `parrot` (1_parrot2) | `parrot` (literal BIP39; agreeing refined probe) |
| 3 @ (281,593) | `guitar` | `guitar` | `guitar` (literal BIP39) |
| 4 @ (46,655) | `cat` (4_panda, 4_panda2) | `pillow` (4_panda), `cat` (4_panda2) | `panda` (literal BIP39; `cat` excluded by "not the cat") |
| 5 @ (1223,769) | `book` (5_bip39, 5_context) | `book` (5_bip39, 5_context) | **`book`** (literal BIP39; pineapple vs book conflict resolved) |
| 6 @ (516,686) | `tower` | `tower` | `tower` (literal BIP39 for computer tower; `machine` rejected) |
| 9 @ (1067,943) | `sock` | `sock` | `sock` (literal BIP39; `shoe`/`duck` rejected) |
| 12 @ (156,817) | `trophy` | `trophy` | `trophy` (literal BIP39) |
| 2? @ (675,933) | `coin` | `coin` | `coin` (literal BIP39, but marker itself not a badge) |

### The rule
**R (wordlist-constrained canonical naming):** the word assigned to a numbered object is the object's literal name iff it is in the 2048-word BIP39 English list; only when the literal name is absent from the list is a BIP39 category hypernym / synonym substituted (e.g. `pineapple` -> `fruit`, `computer` -> `tower`/`machine`, `sneaker` -> `shoe`, `feather` -> `wing`). No free association or arbitrary BIP39 substitution is allowed.

- The 5=pineapple vs book conflict is resolved: both VLMs choose `book` on the BIP39-constrained probe AND on the explicit "pineapple or book" probe. Open literal probes return `plant`/`airplane` (VLM context hallucination), so the pineapple reading is not reliable. Under R, `book` is the literal BIP39 name and requires no substitution; `pineapple` is non-BIP39 and would force `fruit`, which neither model selected for marker 5.
- Category-substitution probes for non-BIP39 objects were noisy (`pineapple`->`fruit` unanimous; `computer`->`box`, `sneaker`->`sock`/`shoe`, `feather`->`pen`/`wing`, `plant`->`leaf`/`tree`, `bottle`->`glass`/`tube`), confirming that substitution is not uniquely determined by the pixels. This reinforces R: prefer literal BIP39 words, and only fall back to category words when the literal name is absent.
- Under R, 7 of the 8 markers have two-VLM agreement on a literal BIP39 word; marker 4 is `panda` by elimination via `not the cat`. The resulting 7-marker mapping is `1=parrot, 3=guitar, 4=panda, 5=book, 6=tower, 9=sock, 12=trophy`; the 5 missing numbers (2,7,8,10,11) remain unrecoverable, so no 12-word phrase is determined by the image and no seed was derived.

No secrets, seed phrases, or keypair files were committed; `sweep.sh` was not executed.
