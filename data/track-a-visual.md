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
