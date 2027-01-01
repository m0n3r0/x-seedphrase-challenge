# Learning: VLM limits on cluttered AI-generated puzzle art

- Local `qwen2.5vl:3b` and `gemma3:4b` both hallucinate repetitive object lists and fabricated
  coordinates on the 1280x1280 cluttered room in `puzzle.jpg`. Open-ended descriptions are
  unusable; constrained prompts (single-digit token classification, multiple-choice from a fixed
  BIP39 word list) are far more reliable but still inconsistent.
- What worked: cropping to 160x160 / 80x80 tiles, 5x upscaling, constrained token answers, and
  cross-checking two VLMs plus EasyOCR/Tesseract.
- File-level stego triage (JPEG segments, trailing bytes, pixel LSB, DCT AC LSB) is quick and
  definitively rules out byte-hidden data before spending time on visual decoding.
- `analyze/verify.py` implements BIP39 -> SLIP-0010 ed25519 `m/44'/501'/0'/0'` -> Solana pubkey
  and was checked against SLIP-0010 test vector 1. `sweep.sh`'s `solana-keygen recover --prompt-phrase`
  flag is invalid on the installed CLI version; use the Python verifier instead.
