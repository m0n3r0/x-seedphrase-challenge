#!/usr/bin/env python3
"""
OCR-based text extraction from the challenge image.
Tries multiple engines (EasyOCR, Tesseract) with preprocessing variants.
"""
import sys
import os
from pathlib import Path

IMG = Path(__file__).parent.parent / "puzzle.jpg"
OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)

def try_easyocr():
    try:
        import easyocr
        reader = easyocr.Reader(["en"], gpu=False)
        result = reader.readtext(str(IMG), detail=1, paragraph=False,
                                 min_size=5, text_threshold=0.3, low_text=0.2)
        print(f"EasyOCR: {len(result)} text regions")
        for bbox, text, conf in result:
            xs = [p[0] for p in bbox]
            ys = [p[1] for p in bbox]
            print(f"  [{conf:.2f}] ({min(xs):.0f},{min(ys):.0f})-({max(xs):.0f},{max(ys):.0f}) {text}")
        return result
    except ImportError:
        print("EasyOCR not installed (pip install easyocr)")
        return []

def try_tesseract():
    try:
        import pytesseract
        from PIL import Image
        img = Image.open(IMG)
        text = pytesseract.image_to_string(img, config="--psm 6")
        print(f"Tesseract PSM6:\n{text}")
        return text
    except ImportError:
        print("pytesseract not installed")
        return ""

if __name__ == "__main__":
    print(f"Analyzing: {IMG}")
    print(f"Image size: {os.path.getsize(IMG)} bytes")
    print()
    try_easyocr()
    print()
    try_tesseract()