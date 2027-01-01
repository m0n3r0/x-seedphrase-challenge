# Round 4 — @inno_sol 5-cipher tweet hint

Target wallet: `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`
Status: **not solved** — no candidate phrase matched the target pubkey deterministically.
Scope: apply the tweet's 5 interleaved cipher families to `puzzle.jpg` objects/badges/sticky
notes, re-evaluate the numbered objects and BIP39 candidates under rule R, and verify with
`analyze/verify.py` (empty passphrase first). No phase-5/round-2/round-3 families repeated;
`sweep.sh` not run; no secrets committed.

Tool: `analyze/round4_tweet_hint.py` (`selftest`, `tokens`, `visual`, `verify`); raw probe output
under gitignored `analyze/out/` (`round4_tokens.json`, `round4_visual.json`, `round4_verify.json`).

## 1. Attached tweet image (1428x628)

- Fetched `https://pbs.twimg.com/media/Ha5KsIAagAABKKg.jpg?name=orig` -> `analyze/out/tweet-image.jpg`
  (HTTP 200, 28,845 bytes, 1428x628 progressive JPEG, 0 trailing bytes after EOI).
- EasyOCR, Tesseract, and two VLMs (`qwen2.5vl:3b`, `gemma3:4b`) agree it is a dark wallet UI
  screenshot: `TOTAL VALUE $100.00`, `USD Coin $1.00`, `100 USDC` (blue USDC icon).
- **No badge/cipher mapping, no encoded text, no stego tail.** The image is balance proof for the
  author's 100-USDC giveaway, not a puzzle clue.

## 2. Decoder validation against the tweet's raw text

Implemented all 5 families and auto-classified every `/`-separated token:
8-bit binary ASCII, International Morse, Unicode Braille (U+2800 + dot mask), A1Z26 (1=a..26=z),
T9 multi-tap (2=abc..9=wxyz).

- `python3 analyze/round4_tweet_hint.py selftest`: **63 tokens** decoded unambiguously —
  13 binary, 13 Morse, 13 Braille, 12 A1Z26, 12 T9 — reproducing `data/tweet-hint.md`'s
  plaintext (`100 USDC`, with Morse `.---- ----- -----` = `100`) exactly after punctuation/emoji
  normalization (`norm(got) == norm(expected)`).
- So the cipher families themselves are confirmed; the question is whether `puzzle.jpg` contains
  any ciphertext in those families.

## 3. Targeted 5-family ciphertext sweep of puzzle.jpg

EasyOCR on 3x upscaled crops (full image, three sticky notes, monitor overlay) and two VLMs on
5 regions with an explicit 5-family prompt found **no binary/Morse/Braille/A1Z26/T9 text**:
only the three known sticky notes (`start with the duck`, `not the cat`, `1+7=8`), the monitor
tweet overlay (`It's going to be hard, but I'll be okay`, `@inno_sol`, `your solana quant 17.8K
Followers`), and the badge digits. VLM outputs on the full image were `None` (qwen) and a
hallucinated `8 5 1 4` (gemma, not present as a ciphertext token).

Applying the decoders to every visible numeric/token source (`tokens` command):

| Source | Token | Decode result |
|---|---|---|
| 7 white badges | `1 3 4 5 6 9 12` | A1Z26 only -> `ACDEFIL` |
| + former disputed coin-2 *(refuted in Round 5 as Zcash `Z` logo)* | `1 2 3 4 5 6 9 12` | A1Z26 only -> `ABCDEFIL` |
| badge digit streams | `13456912`, `123456912` | no family decodes; T9 (split on `1`) -> `dgjmw a`, `adgjmw a` (no BIP39 words) |
| yellow equation | `1 7 8` | A1Z26 -> `AGH`; T9 (split on `1`) -> `pt` (no BIP39 word) |
| monitor `17.8K` | `17.8K` | no family decodes |
| 8-bit padded badge numbers 1..9,12 | `00000001`..`00001100` | all control chars (0x01..0x0c), not printable ASCII |
| 33 rule-R/scene BIP39 words encoded into all 5 families | — | zero encodings equal any visible numeric token |

**A1Z26 badge -> word-initial check (0/7 on confirmed badges; 0/8 including refuted coin-2):**
1=A vs `parrot`, [2=B vs `coin` — `(675,933)` refuted in Round 5 as Zcash `Z` logo], 3=C vs
`guitar` (or Round 5 touching `leaf`), 4=D vs `panda`, 5=E vs `book`, 6=F vs `tower`, 9=I vs
`sock`, 12=L vs `trophy`.
Nor do the badge numbers match the rule-R words' lengths, last-letter A1Z26 values, or
BIP39-index mod 26. The badge digits therefore cannot be A1Z26/T9 letter keys for the
wordlist-constrained object names.

## 4. Re-evaluation of numbered objects and BIP39 candidates under rule R

Rule R (`data/round2-markers.md`): literal BIP39 name iff listed, else BIP39 category hypernym.
The 5-cipher hint introduces no new marker and no ciphertext attached to any object, so R is
unchanged and still the only wordlist-constrained naming rule:

| Marker | Rule-R word | A1Z26(badge) | Initial match |
|---|---|---|---|
| 1 @ (1161,448) | `parrot` | A | no |
| *(former 2?)* @ (675,933) gold coin *(refuted in Round 5 as Zcash `Z` logo, not a marker; see `data/round5-visual-audit.md`)* | `coin` | B | no |
| 3 @ (281,593) | `guitar` *(Round 5: touches `leaf`)* | C | no |
| 4 @ (46,655) | `panda` (`not the cat`) | D | no |
| 5 @ (1223,769) | `book` | E | no |
| 6 @ (516,686) | `tower` | F | no |
| 9 @ (1067,943) | `sock` | I | no |
| 12 @ (156,817) | `trophy` | L | no |

Digits **2, 7, 8, 10, 11** remain absent as markers in both JPEGs: the calibrated census in
`data/round2-markers.md` left `7, 8, 10, 11` absent and Round 5's deep visual audit
(`data/round5-visual-audit.md`) definitively refuted `(675,933)` as the Zcash `Z` cryptocurrency
logo rather than marker `2`, confirming only the 7 composited badges `{1, 3, 4, 5, 6, 9, 12}`.
Under the 5-cipher hint there is no ciphertext that recovers those missing slots, so a complete
12-word object mapping is still not determined by the image.

## 5. Deterministic verification (negative result)

`analyze/round4_tweet_hint.py verify` generated **28 unique 12-word phrases** in two genuinely
new families (disjoint from phase-5/round-2/round-3 searches) and checked them with
`analyze/verify.py`'s `check()` against the target, empty passphrase first, then all 9 paths:

- **Family A (22 phrases):** 12-word consecutive windows (forward and reverse) of BIP39 words
  from the decoded 5-cipher tweet plaintext, plus 12-token windows at all 5 cipher phase offsets.
- **Family B (6 phrases):** A1Z26 1..12 -> a..l BIP39 initials (first word per letter, fwd/rev),
  and the rule-R anchored 7/8-word mapping with the missing slots filled by A1Z26-initial BIP39
  words (e.g. `parrot coin guitar panda book tower gadget habit sock jacket kangaroo trophy`
  -> `DFDLqyCsvnCQ18BNKQ6tNQAbUZPfXv8mRHCYAapUKJxv` MISMATCH;
  `abandon baby cabbage dad eager fabric gadget habit ice jacket kangaroo lab`
  -> `DSZB99vpyrNdKGtnNhjU1RcajZAiWaEucnFunsUpfPLG` MISMATCH).

Total: **28 phrases x 9 paths = 252 derivations, zero exact pubkey matches** (empty passphrase
checked first for every phrase). All derived pubkeys are logged in
`analyze/out/round4_verify.json` (gitignored). `analyze/verify.py` itself was previously
cross-checked against SLIP-0010 ed25519 test vector 1.

## 6. Findings and negative results

1. The tweet hint's attached image is a $100 USDC balance screenshot with no cipher mapping.
2. The author's 5 cipher families decode 63/63 tweet tokens correctly, but **no ciphertext in
   any of those families exists in `puzzle.jpg`** beyond the badge digits and equation, which
   decode only via A1Z26 to `ACDEFIL`/`ABCDEFIL` and `AGH` — all incompatible with rule R.
3. Rule R mapping is unchanged by the tweet hint; 5 of 12 numbered markers (`2, 7, 8, 10, 11`)
   remain absent once Round 5's Zcash refutation of `(675,933)` (`data/round5-visual-audit.md`) is
   applied (4 absent even if `(675,933)` were counted as `2`).
4. 28 new cipher-motivated candidate phrases / 252 derivations: no exact target pubkey match.

### Do not repeat
All prior families (`data/track-a-visual.md` phase 5/6) plus the round-4 families above:
tweet-plaintext BIP39 windows, A1Z26 badge-initial phrases, T9 badge-stream decodes,
8-bit padded badge numbers, and binary/Morse/Braille visual-cipher presence sweeps.

### Remaining gap
Without 5-family ciphertext in `puzzle.jpg`, this hint does not resolve the missing markers
(`2, 7, 8, 10, 11`, with `(675,933)` refuted as the Zcash `Z` logo in `data/round5-visual-audit.md`)
or the meaning of `1+7=8`. A future round needs a new mechanism that supplies those missing
words/positions (or an alternative reading of the image not based on visible numbers); exact
pubkey match remains the sole success criterion.
