#!/usr/bin/env python3
"""
Steganography / hidden data analysis of the challenge image.
Checks LSB encoding, metadata, color channel anomalies, etc.
"""
from pathlib import Path
from PIL import Image
import numpy as np

IMG = Path(__file__).parent.parent / "puzzle.jpg"
OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)

def check_lsb():
    """Check LSB for hidden data"""
    img = Image.open(IMG)
    arr = np.array(img)

    # Extract LSB plane for each channel
    lsb_r = arr[:,:,0] & 1
    lsb_g = arr[:,:,1] & 1
    lsb_b = arr[:,:,2] & 1

    # Check if LSBs look random (potential stego) vs uniform
    for name, plane in [("R", lsb_r), ("G", lsb_g), ("B", lsb_b)]:
        ones = plane.sum()
        total = plane.size
        ratio = ones / total
        print(f"  LSB {name}: {ratio:.4f} ones ({ones}/{total})")

    # Try to extract text from LSB
    bits = lsb_r.flatten()[:80000]  # First 10K bytes
    chars = []
    for i in range(0, len(bits)-7, 8):
        byte = 0
        for j in range(8):
            byte = (byte << 1) | int(bits[i+j])
        if 32 <= byte <= 126:
            chars.append(chr(byte))
        else:
            if len(chars) > 4:
                break
            chars = []

    if len(chars) > 4:
        print(f"  LSB text: {''.join(chars)}")

def check_metadata():
    """Check image metadata for hidden data"""
    img = Image.open(IMG)
    print(f"  Format: {img.format}")
    print(f"  Mode: {img.mode}")
    print(f"  Size: {img.size}")
    for k, v in img.info.items():
        if k == "exif":
            print(f"  EXIF: {len(v)} bytes")
        elif k == "icc_profile":
            print(f"  ICC: {len(v)} bytes")
        else:
            print(f"  {k}: {v}")

def check_color_anomalies():
    """Check for data hidden in color channels"""
    img = Image.open(IMG)
    arr = np.array(img)

    # Check for unusual pixel values
    for i, name in enumerate(["R", "G", "B"]):
        channel = arr[:,:,i]
        # Check if values are constrained to specific ranges
        unique = len(np.unique(channel))
        print(f"  {name}: {unique} unique values, range [{channel.min()}-{channel.max()}]")

    # Check if there are pixels with unusual combinations
    # (e.g., very different R vs G vs B values in a muted image)
    diff_rg = np.abs(arr[:,:,0].astype(int) - arr[:,:,1].astype(int))
    diff_rb = np.abs(arr[:,:,0].astype(int) - arr[:,:,2].astype(int))
    diff_gb = np.abs(arr[:,:,1].astype(int) - arr[:,:,2].astype(int))

    print(f"  Max channel diff R-G: {diff_rg.max()}")
    print(f"  Max channel diff R-B: {diff_rb.max()}")
    print(f"  Max channel diff G-B: {diff_gb.max()}")

if __name__ == "__main__":
    print("=== Steganography Check ===")
    print()
    print("Metadata:")
    check_metadata()
    print()
    print("LSB analysis:")
    check_lsb()
    print()
    print("Color anomalies:")
    check_color_anomalies()
    print()
    print("Done. If no hidden data found, the 12 words are likely visual.")