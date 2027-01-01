# Learning: independent VLM/OCR review of puzzle.jpg

- Two local VLMs (`qwen2.5vl:3b`, `gemma3:4b`) plus EasyOCR/Tesseract agree on all three sticky notes
  (`start with the duck`, `not the cat`, `1+7=8`) and on exactly **7** circled digits (2,3,4,5,6,9,12).
  Digits 1,7,8 appear only inside the yellow equation; 10 and 11 are not reproducibly visible, so the
  "12 objects numbered 1..12" hypothesis is not established by the pixels.
- `gemma3:4b` hallucinates digits (0/7 everywhere) and fabricated coordinates/12-word guesses on
  full-image prompts; `qwen2.5vl:3b` is more reliable only with small (<=180px) magnified crops and
  constrained single-answer prompts. Both read digit `5` next to a pineapple (non-BIP39), conflicting
  with Track A's `book`, so adjacent-object-name -> BIP39-word needs an explicit naming rule.
- See `data/independent-review.md` for full backend comparison and deterministic verification results.
