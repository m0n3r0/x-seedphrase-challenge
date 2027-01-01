# Plan: solve-seedphrase-challenge

Target: derive the 12 BIP39 English words hidden in `puzzle.jpg` / `puzzle_1200.jpg` that unlock
Solana wallet `6tCQWcfZFJhp1SYhLrZMGQCeLHyJ975zMdYivahjNHmV`.

Verification criterion (only success definition): BIP39 seed -> Ed25519 Solana keypair yields
pubkey exactly equal to the target address. No partial/visual match counts as solved.
Never commit raw seed phrases, private keys, or keypair files; never execute fund transfers.

## Phases (priority order)

1. **File-level triage** — hash/dimension/metadata comparison of both JPEGs, appended-data and
   JPEG segment checks, LSB/color-channel stego screen. (Done: distinct images, 1280x1280 vs
   1200x1200, no EXIF, LSB ~0.5 uniform.)
2. **Direct visual inspection (Track A)** — use local VLM (`qwen2.5vl:3b`) on full image and
   upscaled/cropped regions; describe scene, text, symbols, and any encoding hint. Generate
   preprocessing variants (contrast, channels, edges, rotations, inversions) and re-inspect.
3. **OCR sweep (Track A)** — EasyOCR + Tesseract across variants, character whitelists and
   PSM modes; filter outputs against the 2048-word BIP39 wordlist; log all candidates.
4. **Encoding/cipher hypotheses (Track A/B)** — test whether the visible text is a cipher
   (Caesar/Atbash/Vigenere, word-search, rebus, leetspeak, anagram, index/grid mapping,
   color-channel or rotation-ordered words), and whether `puzzle_1200.jpg` differs in content
   (cropped/recompressed vs alternate rendition revealing different details).
5. **Deterministic verification** — derive Ed25519 pubkey from candidate phrase via BIP39 +
   SLIP-0010 (`m/44'/501'/0'/0'`, and Phantom's non-hardened `m/44'/501'/0'/0'` variants)
   and compare to target. Only emit success on exact match.
6. **Record & review** — write candidates/observations to `data/track-a-visual.md`, write
   learnings to `brain/`, commit, and emit `stage_yield`.

## Concrete attack hypotheses
- H1: plain or stylized word list printed in the artwork (OCR + VLM crops).
- H2: microtext / low-contrast / rotated / color-separated text (preprocessing + channel splits).
- H3: visual cipher or rebus where the image supplies a key or reading order (VLM scene read +
  systematic cipher sweep).
- H4: hidden data in JPEG segments, appended bytes, or LSB planes (file triage).
- H5: `puzzle_1200.jpg` is a second view/resolution serving as a clue or cleaner source.

## Round 7 — Stage 0 design (done) -> Stage 1 verify (next)

- **Stage 0 (this order):** repo path `data/round7-paradigm-shift.md` — premise gates G1–G6, five disjoint families (`R7-A` canonical
  vectors/passphrase expansion, `R7-B` 5-cipher tweet as route/Vigenere/Quagmire/numeric index
  stream, `R7-C` final-hint audio + every-frame OCR, `R7-D` corkboard physical 2x7 grid/red-string
  graph/full 11!, `R7-E` Round-1 wallet funding/derivation index lattice), plus an optional `R7-F`
  language/passphrase premise. Includes a disjointness audit and the Stage 1 combined R6+R7
  entropy-manifest plan. Round 6 Stage 1 is `ab3a392` (4,924,128 derivations, 0 matches) and is
  not re-run.
- **Stage 1 (next sequential stage):** implement/execute `R7-A..E` with the 42-mode checksum engine,
  stop on the first exact pubkey match, log raw/valid/unique/derivations/time per family, and append
  results to `data/round7-paradigm-shift.md`. No review stage; the verifier is self-tested across
  42 modes. Do not start R8 until Stage 1 completes.
- **Scheduling rule:** one plan at a time. This plan's remaining work is a single sequential
  2-stage order (design, then verify). Backlog `#1` stays `[ ]` until an exact match is verified.
