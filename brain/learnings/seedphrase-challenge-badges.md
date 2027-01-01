# Learning: white circular number badges vs VLM hallucination

- In `puzzle.jpg`, the numbered markers are ~30x30 white circular badges with dark digits
  (1,3,4,5,6,9,12), not handwritten circled numerals. Deterministic detection via
  near-white low-saturation connected components (min>185, max-min<28, area 350-900) plus a
  dark-ring-ratio >0.5 filter finds exactly 7 and rejects all clutter; cross-check with
  center-surround filtering, circular template matching, Hough circles, and multi-scale scans
  confirms no other badges exist (including in `puzzle_1200.jpg`).
- VLMs (qwen2.5vl:3b, gemma3:4b) and EasyOCR/Tesseract hallucinate many extra digits
  on the cluttered art; a constrained 45-peak VLM sweep returned "none" for every non-badge
  peak. Prefer deterministic color/geometry detection for synthetic overlays before asking VLMs.
- Long multiple-choice word lists (>30 tokens) make both local VLMs collapse to a single
  token ("dice"); use <=6 candidates per probe, and still cross-check two models.
