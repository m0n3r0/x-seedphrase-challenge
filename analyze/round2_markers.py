#!/usr/bin/env python3
"""Round 2: calibrate digit-glyph templates on the 7 confirmed white badges and scan
both JPEGs at native resolution for alternate-style / occluded / smaller markers.

Usage: python3 analyze/round2_markers.py [--out analyze/out]
"""
import argparse
import os
import cv2
import numpy as np

BADGES = {
    "1": (1162, 448),
    "3": (282, 593),
    "4": (46, 656),
    "5": (1224, 769),
    "6": (517, 686),
    "9": (1067, 944),
    "12": (157, 817),
}
DISPUTED_2 = (675, 933)
HW, HH = 9, 10  # half-size of normalized glyph patch (19x21)


def white_mask(bgr):
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    chroma = bgr.max(axis=2).astype(int) - bgr.min(axis=2).astype(int)
    return ((g > 185) & (chroma < 35)).astype(np.uint8)

def refine_center(bgr, x, y, search=4):
    """Maximize white annulus (r=9..14) + dark outer ring (r=16..18)."""
    h, w = bgr.shape[:2]
    wm = white_mask(bgr)
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    best = (-1, x, y)
    for dy in range(-search, search + 1):
        for dx in range(-search, search + 1):
            cx, cy = x + dx, y + dy
            if cx - 20 < 0 or cx + 20 >= w or cy - 20 < 0 or cy + 20 >= h:
                continue
            yy, xx = np.mgrid[cy - 20:cy + 21, cx - 20:cx + 21]
            r2 = (xx - cx) ** 2 + (yy - cy) ** 2
            ann = (r2 >= 81) & (r2 <= 196)
            ring = (r2 >= 256) & (r2 <= 324)
            score = wm[cy - 20:cy + 21, cx - 20:cx + 21][ann].mean() \
                + 0.35 * (g[cy - 20:cy + 21, cx - 20:cx + 21][ring] < 110).mean()
            if score > best[0]:
                best = (score, cx, cy)
    return int(best[1]), int(best[2]), float(best[0])

def extract_glyph(bgr, cx, cy, polarity="dark", split=None, radius=13, out_hw=HW, out_hh=HH):
    """Extract ink mask and auto-center its ink bounding box in a (2*out_hw+1)x(2*out_hh+1) patch."""
    R = 20
    patch = bgr[cy - R:cy + R + 1, cx - R:cx + R + 1]
    g = cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY).astype(np.float32)
    ink = (g < 115) if polarity == "dark" else white_mask(patch).astype(bool)
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    m = (xx ** 2 + yy ** 2 < radius ** 2)
    if split == "left":
        m &= xx < 0
    elif split == "right":
        m &= xx >= 0
    ink &= m
    ys, xs = np.where(ink)
    if len(xs) == 0:
        return np.zeros((2 * out_hh + 1, 2 * out_hw + 1), np.float32)
    sx = (xs.min() + xs.max()) / 2.0
    sy = (ys.min() + ys.max()) / 2.0
    dx = int(round(out_hw - sx))
    dy = int(round(out_hh - sy))
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(ink.astype(np.float32), M, (2 * out_hw + 1, 2 * out_hh + 1),
                          flags=cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT)

def ascii_mask(mask):
    return "\n".join("".join("#" if v > 0.5 else "." for v in row) for row in mask)

def iou(a, b):
    inter = np.minimum(a, b).sum()
    union = np.maximum(a, b).sum()
    return float(inter / union) if union else 0.0

def ncc(a, b):
    a = a - a.mean(); b = b - b.mean()
    den = np.linalg.norm(a) * np.linalg.norm(b)
    return float((a * b).sum() / den) if den else 0.0

def nms(peaks, min_dist=12, limit=40):
    out = []
    for p in sorted(peaks, key=lambda z: -z[0]):
        if all((p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2 >= min_dist ** 2 for q in out):
            out.append(p)
        if len(out) >= limit:
            break
    return out

def circ_mean(arr, r_in, r_out):
    """Mean of arr over circular annulus r_in..r_out (inclusive), per pixel."""
    R = int(np.ceil(r_out))
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    k = (((xx ** 2 + yy ** 2) >= r_in ** 2) & ((xx ** 2 + yy ** 2) <= r_out ** 2)).astype(np.float32)
    k /= k.sum()
    return cv2.filter2D(arr.astype(np.float32), -1, k, borderType=cv2.BORDER_REFLECT)

def badge_candidates(bgr, min_ann=0.90, min_ring=0.40, min_core=0.30, min_wcore=0.10):
    """Calibrated circular white-badge detector: white disk, dark ring, dark glyph core."""
    wm = white_mask(bgr).astype(np.float32)
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    dark = (g < 110).astype(np.float32)
    ann = circ_mean(wm, 9, 14)
    ring = circ_mean(dark, 16, 18)
    core = circ_mean(dark, 0, 7)
    wcore = circ_mean(wm, 0, 7)
    score = 0.5 * ann + 0.3 * ring + 0.2 * core
    ys, xs = np.where((ann > min_ann) & (ring > min_ring) &
                      (core > min_core) & (wcore > min_wcore))
    peaks = nms([(float(score[y, x]), int(x), int(y)) for x, y in zip(xs, ys)],
                min_dist=16, limit=100)
    return peaks, (ann, ring, core, wcore)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="analyze/out")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)

    img = cv2.imread("puzzle.jpg")
    ref = {}
    print("=== Calibration: 7 confirmed badges (puzzle.jpg) ===")
    for digit, (x, y) in BADGES.items():
        cx, cy, score = refine_center(img, x, y)
        ref[digit] = (int(cx), int(cy))
        patch = extract_glyph(img, int(cx), int(cy))
        cv2.imwrite(f"{args.out}/r2_badge_{digit}.png",
                    cv2.resize(img[cy - 22:cy + 23, cx - 22:cx + 23], None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST))
        ys, xs = np.where(patch > 0.5)
        print(f"badge {digit:>2}: nominal ({x},{y}) -> refined ({cx},{cy}) score={score:.3f} "
              f"glyph_bbox=({xs.min()},{ys.min()})-({xs.max()},{ys.max()}) ink={int(patch.sum())}")

    tpl = {d: extract_glyph(img, *ref[d]) for d in ["1", "3", "4", "5", "6", "9"]}
    tpl["1_from12"] = extract_glyph(img, *ref["12"], split="left")
    tpl["2_from12"] = extract_glyph(img, *ref["12"], split="right")
    print("\n=== Template consistency ===")
    print("'1' badge vs '1' in badge 12: IoU=%.3f NCC=%.3f" %
          (iou(tpl["1"], tpl["1_from12"]), ncc(tpl["1"], tpl["1_from12"])))

    dx, dy = DISPUTED_2
    print("\n=== Disputed '2' @ (675,933) ===")
    dpatch = img[dy - 22:dy + 23, dx - 22:dx + 23]
    cv2.imwrite(f"{args.out}/r2_disputed_2.png",
                cv2.resize(dpatch, None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST))
    dg = cv2.cvtColor(dpatch, cv2.COLOR_BGR2GRAY)
    print("RGB center", img[dy, dx][::-1].tolist(), "gray min/max", int(dg.min()), int(dg.max()))
    d_light = extract_glyph(img, dx, dy, polarity="light", radius=14)
    d_dark = extract_glyph(img, dx, dy, polarity="dark", radius=14)
    print("disputed light-ink glyph (aligned):")
    print("\n".join("  " + r for r in ascii_mask(d_light).splitlines()))
    print("IoU('2' from badge12, disputed light-ink) = %.3f NCC=%.3f" %
          (iou(tpl["2_from12"], d_light), ncc(tpl["2_from12"], d_light)))
    best = (-1, 0, 0)
    for sy in range(-3, 4):
        for sx in range(-3, 4):
            M = np.float32([[1, 0, sx], [0, 1, sy]])
            shifted = cv2.warpAffine(d_light, M, (2 * HW + 1, 2 * HH + 1), flags=cv2.INTER_NEAREST)
            s = ncc(tpl["2_from12"], shifted)
            if s > best[0]: best = (s, sx, sy)
    print("best shifted NCC('2' from badge12, disputed light-ink) = %.3f at shift (%d,%d)" % best)

    for fname in ["puzzle.jpg", "puzzle_1200.jpg"]:
        im = cv2.imread(fname)
        scale = im.shape[1] / 1280.0
        print(f"\n=== Native-resolution scan: {fname} ({im.shape[1]}x{im.shape[0]}) ===")
        known = [(round(a * scale), round(b * scale)) for a, b in ref.values()]
        sel, maps = badge_candidates(im)
        print(f"  calibrated white-badge candidates: {len(sel)} (score,x,y,dist_to_known,ann,ring,core):")
        for s, x, y in sel:
            d = min((x - kx) ** 2 + (y - ky) ** 2 for kx, ky in known) ** 0.5
            gpatch = extract_glyph(im, x, y)
            best_ncc = max(ncc(gpatch, t) for t in tpl.values())
            print(f"    {s:.3f} ({x},{y}) dist={d:5.1f} ann={maps[0][y,x]:.2f} "
                  f"ring={maps[1][y,x]:.2f} core={maps[2][y,x]:.2f} best_glyph_ncc={best_ncc:.2f}")
            cv2.imwrite(f"{args.out}/r2_{fname.split('.')[0]}_cand_{x}_{y}.png",
                        cv2.resize(im[max(0, y - 22):y + 23, max(0, x - 22):x + 23], None,
                                   fx=6, fy=6, interpolation=cv2.INTER_NEAREST))

        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
        for label, t in tpl.items():
            signed = (1.5 * t - 0.5).astype(np.float32)
            for pol, channel in [("dark", 255.0 - g), ("light", g)]:
                res = cv2.matchTemplate(channel, signed, cv2.TM_CCOEFF_NORMED)
                dil = cv2.dilate(res, np.ones((9, 9), np.uint8))
                ys, xs = np.where((res == dil) & (res > 0.45))
                peaks = [(float(res[y, x]), int(x + HW), int(y + HH)) for x, y in zip(xs, ys)]
                sel = nms(peaks, min_dist=16, limit=8)
                if sel:
                    print(f"  glyph {label:>8} {pol:>5}: " +
                          ", ".join(f"{s:.2f}@({x},{y})" for s, x, y in sel[:6]))

if __name__ == "__main__":
    main()
