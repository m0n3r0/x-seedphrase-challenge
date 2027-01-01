#!/usr/bin/env python3
"""
Image preprocessing pipeline for the challenge image.
Generates enhanced variants in analyze/out/ for manual inspection.
"""
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import numpy as np

IMG = Path(__file__).parent.parent / "puzzle.jpg"
OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)

def preprocess():
    img = Image.open(IMG)
    base = OUT / "preprocess"
    base.mkdir(exist_ok=True)

    # 1. Grayscale
    img.convert("L").save(base / "01_grayscale.jpg")

    # 2. High contrast
    enhancer = ImageEnhance.Contrast(img)
    enhancer.enhance(3.0).save(base / "02_contrast3x.jpg")

    # 3. Sharpen
    sharp = img.filter(ImageFilter.SHARPEN)
    sharp.filter(ImageFilter.SHARPEN).save(base / "03_sharp2x.jpg")

    # 4. Adaptive threshold
    gray = np.array(img.convert("L"), dtype=np.float32)
    # Simple local threshold with box blur
    from scipy.ndimage import uniform_filter
    local_mean = uniform_filter(gray, size=51)
    thresh = np.where(gray > local_mean - 8, 255, 0).astype(np.uint8)
    Image.fromarray(thresh).save(base / "04_adaptive_thresh.jpg")

    # 5. Inverted
    ImageOps.invert(img.convert("L")).save(base / "05_inverted.jpg")

    # 6. Edge detection
    img.convert("L").filter(ImageFilter.FIND_EDGES).save(base / "06_edges.jpg")

    # 7. Color quantization (16 colors)
    img.quantize(16).convert("RGB").save(base / "07_quantized16.jpg")

    # 8. Text regions - crop known text areas
    regions = {
        "center_sentence": (450, 415, 820, 480),
        "left_text": (60, 490, 200, 560),
        "right_text": (910, 690, 1010, 760),
    }
    for name, box in regions.items():
        crop = img.crop(box)
        enhancer = ImageEnhance.Contrast(crop)
        enhancer.enhance(4.0).save(base / f"08_{name}.jpg")

    print(f"Preprocessing done → {base}")
    print("Files:")
    for f in sorted(base.iterdir()):
        print(f"  {f.name}  ({f.stat().st_size//1024} KB)")

if __name__ == "__main__":
    preprocess()