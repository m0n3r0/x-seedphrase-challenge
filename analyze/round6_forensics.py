#!/usr/bin/env python3
"""Round-6 Stage-0 OpenCV compositing forensics on puzzle.jpg.

Computes three complementary pixel-forensic maps to detect EVERY post-composited
region (sticky notes, coins, icons, text overlays, objects, patches) beyond the
7 white circular badges {1,3,4,5,6,9,12} and the monitor X profile card:

  1. Multi-quality ELA (Error Level Analysis at JPEG Q=95, Q=90, Q=85) with
     local-contrast normalization so high-frequency edges don't drown out
     flat/re-saved composited patches.
  2. Chroma-outlier map (RGB max-min, HSV saturation, CIELAB chroma, and local
     chroma deviation vs a 65x65 neighborhood) detecting grayscale/cold/pure-hue
     overlays composited onto the warm-toned AI room illustration.
  3. JPEG noise-residual & 8x8 block-grid anomaly map (median/Gaussian high-pass
     noise-variance ratio + 8x8 DCT boundary-vs-interior gradient discontinuity
     + horizontal/vertical block-phase shift detector) catching pasted regions
     that come from a different compression/resampling history.

Writes diagnostic visualizations and a JSON catalog under gitignored
analyze/out/r6_forensics/ and prints a concise ranked report to stdout.
"""
import argparse
import json
import os
import sys

try:
    import cv2
    import numpy as np
except ImportError as exc:
    sys.stderr.write(f"ERROR: missing required OpenCV/NumPy dependency: {exc}\n")
    sys.exit(2)

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_IMAGE = os.path.join(REPO_ROOT, "puzzle.jpg")
DEFAULT_OUT = os.path.join(REPO_ROOT, "analyze", "out", "r6_forensics")

# Known composited regions from Rounds 2-5 (in 1280x1280 coordinates)
KNOWN_BADGES = {
    "badge_1": (1161, 448, 22),
    "badge_3": (281, 593, 22),
    "badge_4": (46, 655, 22),
    "badge_5": (1223, 769, 22),
    "badge_6": (516, 686, 22),
    "badge_9": (1067, 943, 22),
    "badge_12": (156, 817, 22),
}
MONITOR_BBOX = (485, 410, 795, 570)  # (x0, y0, x1, y1)

# Named points of interest to audit explicitly (sticky notes, coins, icons, Hint-1 objects)
EXPLICIT_ROIS = {
    # Known overlays (reference baselines)
    "monitor_card": (493, 420, 787, 560),
    "badge_1": (1145, 432, 1177, 464),
    "badge_3": (265, 577, 297, 609),
    "badge_4": (30, 639, 62, 671),
    "badge_5": (1207, 753, 1239, 785),
    "badge_6": (500, 670, 532, 702),
    "badge_9": (1051, 927, 1083, 959),
    "badge_12": (140, 801, 172, 833),
    # Sticky notes (3 text + 2 blank yellow)
    "note_pink_duck": (75, 498, 150, 570),
    "note_green_cat": (925, 700, 995, 758),
    "note_yellow_1p7e8": (1138, 312, 1212, 376),
    "note_yellow_left_blank": (108, 425, 165, 485),
    "note_yellow_desk_blank": (515, 575, 570, 620),
    # Floor crypto coins/tokens (4)
    "coin_solana": (410, 795, 475, 860),
    "coin_zcash": (645, 903, 705, 963),
    "coin_bitcoin": (618, 1052, 680, 1114),
    "coin_cyan_inf": (662, 1205, 726, 1269),
    # Hint-1 confirmed objects & key scene objects
    "obj_army_soldiers": (10, 895, 180, 1045),
    "obj_menu": (210, 1055, 345, 1215),
    "obj_senior_man": (360, 890, 580, 1085),
    "obj_horn": (890, 1125, 1035, 1225),
    "obj_duck_A": (1090, 825, 1150, 885),
    "obj_duck_B": (815, 1065, 880, 1130),
    "obj_cat_pizza": (1085, 985, 1175, 1075),
    "obj_parrot": (1055, 375, 1165, 520),
    "obj_wall_clock": (1175, 200, 1245, 290),
    "obj_alarm_clock": (910, 550, 995, 635),
    "obj_disco_ball": (705, 1070, 785, 1150),
    "obj_panda_zzz": (210, 615, 280, 695),
    "obj_trophy": (55, 795, 165, 965),
    "obj_pineapple": (1120, 770, 1205, 860),
    "obj_skateboard": (1080, 1160, 1255, 1265),
    "obj_sombrero": (710, 800, 825, 890),
    "obj_cactus_floor": (935, 845, 1010, 945),
    "obj_cactus_wall": (1125, 515, 1205, 615),
    "obj_pc_tower": (460, 665, 550, 765),
    # Clean AI-art background references (walls/floor/sky)
    "bg_wall_tl": (20, 20, 120, 120),
    "bg_wall_tr": (1020, 20, 1120, 120),
    "bg_floor_br": (760, 1180, 860, 1265),
    "bg_sky_mid": (550, 190, 700, 270),
}


def compute_ela(bgr: np.ndarray, quality: int = 90):
    """Return RGB mean ELA, RGB max ELA, Y-only (luma) ELA, and CrCb (chroma) ELA."""
    ok, buf = cv2.imencode(".jpg", bgr, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    if not ok:
        raise RuntimeError(f"JPEG re-encode failed at Q={quality}")
    recomp = cv2.imdecode(buf, cv2.IMREAD_COLOR)
    diff = np.abs(bgr.astype(np.float32) - recomp.astype(np.float32))
    ycrcb1 = cv2.cvtColor(bgr, cv2.COLOR_BGR2YCrCb).astype(np.float32)
    ycrcb2 = cv2.cvtColor(recomp, cv2.COLOR_BGR2YCrCb).astype(np.float32)
    ela_y = np.abs(ycrcb1[:, :, 0] - ycrcb2[:, :, 0])
    ela_c = 0.5 * (
        np.abs(ycrcb1[:, :, 1] - ycrcb2[:, :, 1]) + np.abs(ycrcb1[:, :, 2] - ycrcb2[:, :, 2])
    )
    return diff.mean(axis=2), diff.max(axis=2), ela_y, ela_c


def compute_chroma_maps(bgr: np.ndarray):
    """Return rgb_chroma (max-min), lab_chroma, and local-deviation z-score."""
    b, g, r = bgr[:, :, 0].astype(np.float32), bgr[:, :, 1].astype(np.float32), bgr[:, :, 2].astype(np.float32)
    rgb_chroma = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)

    lab = cv2.cvtColor(bgr, cv2.COLOR_BGR2LAB).astype(np.float32)
    da = lab[:, :, 1] - 128.0
    db = lab[:, :, 2] - 128.0
    lab_chroma = np.sqrt(da * da + db * db)

    # Local chroma mean/std over 65x65 window
    k = (65, 65)
    loc_mean = cv2.boxFilter(lab_chroma, -1, k)
    loc_sq = cv2.boxFilter(lab_chroma * lab_chroma, -1, k)
    loc_std = np.sqrt(np.maximum(loc_sq - loc_mean * loc_mean, 1.0))
    chroma_z = (lab_chroma - loc_mean) / loc_std

    # Neutral/pure-grayscale mask: very low chroma AND either very bright or very dark or sharp text
    neutral_mask = (rgb_chroma <= 8.0).astype(np.float32)
    return rgb_chroma, lab_chroma, chroma_z, neutral_mask, lab[:, :, 0]


def compute_noise_and_dct_maps(bgr: np.ndarray):
    """Compute high-pass noise residual variance + 8x8 JPEG block-grid mismatch."""
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)

    # 1. Median-filter high-pass residual (robust to sharp step edges vs Gaussian)
    med = cv2.medianBlur(bgr, 3).astype(np.float32)
    hp_bgr = np.abs(bgr.astype(np.float32) - med).mean(axis=2)

    # 2. SRM-like 2nd-order Laplacian noise residual on luminance
    lap = cv2.Laplacian(gray, cv2.CV_32F, ksize=3)
    lap_abs = np.abs(lap)

    # Local noise energy in 16x16 blocks, normalized by local gradient energy
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    grad = np.sqrt(gx * gx + gy * gy)

    noise_16 = cv2.boxFilter(hp_bgr, -1, (17, 17))
    grad_16 = cv2.boxFilter(grad, -1, (17, 17)) + 15.0
    noise_ratio = noise_16 / grad_16

    # 3. 8x8 JPEG block-boundary vs interior discontinuity map (per 16x16 tile)
    # In a native JPEG, pixel jumps across x%8==7->0 and y%8==7->0 differ slightly
    # from interior jumps; a pasted/resized/shifted overlay breaks the global 8x8 phase.
    dx = np.abs(gray[:, 1:] - gray[:, :-1])  # shape (H, W-1), col j is jump j -> j+1
    dy = np.abs(gray[1:, :] - gray[:-1, :])  # shape (H-1, W), row i is jump i -> i+1

    h, w = gray.shape
    blk_h, blk_w = h // 16, w // 16
    block_phase_err = np.zeros((blk_h, blk_w), dtype=np.float32)
    block_grid_strength = np.zeros((blk_h, blk_w), dtype=np.float32)

    # Measure global 8x8 phase (0..7)
    col_means = np.array([dx[:, p::8].mean() for p in range(8)])
    row_means = np.array([dy[p::8, :].mean() for p in range(8)])
    global_x_phase = int(np.argmax(col_means))
    global_y_phase = int(np.argmax(row_means))

    for bi in range(blk_h):
        for bj in range(blk_w):
            y0, y1 = bi * 16, min(h - 1, (bi + 1) * 16)
            x0, x1 = bj * 16, min(w - 1, (bj + 1) * 16)
            sub_dx = dx[y0:y1, x0:x1]
            sub_dy = dy[y0:y1, x0:x1]
            bx = np.array([sub_dx[:, p::8].mean() for p in range(8)])
            by = np.array([sub_dy[p::8, :].mean() for p in range(8)])
            # Ratio of global-phase jump to interior median
            int_x = np.median(np.delete(bx, global_x_phase)) + 0.5
            int_y = np.median(np.delete(by, global_y_phase)) + 0.5
            strength = 0.5 * ((bx[global_x_phase] / int_x) + (by[global_y_phase] / int_y))
            block_grid_strength[bi, bj] = strength
            # Phase error: max off-phase jump relative to global-phase jump
            off_x = np.max(np.delete(bx, global_x_phase)) / (bx[global_x_phase] + 0.5)
            off_y = np.max(np.delete(by, global_y_phase)) / (by[global_y_phase] + 0.5)
            block_phase_err[bi, bj] = max(off_x, off_y)

    # Upsample block maps to full res
    grid_full = cv2.resize(block_grid_strength, (w, h), interpolation=cv2.INTER_NEAREST)
    phase_full = cv2.resize(block_phase_err, (w, h), interpolation=cv2.INTER_NEAREST)

    return {
        "hp_bgr": hp_bgr,
        "lap_abs": lap_abs,
        "grad": grad,
        "noise_ratio": noise_ratio,
        "grid_full": grid_full,
        "phase_full": phase_full,
        "global_x_phase": global_x_phase,
        "global_y_phase": global_y_phase,
        "col_means": col_means.tolist(),
        "row_means": row_means.tolist(),
    }


def is_known_overlay(x: int, y: int, w: int, h: int) -> str:
    """Return known overlay label if bbox overlaps one of the 7 badges or monitor card."""
    cx, cy = x + w / 2.0, y + h / 2.0
    mx0, my0, mx1, my1 = MONITOR_BBOX
    if not (x + w < mx0 or x > mx1 or y + h < my0 or y > my1):
        return "monitor_card"
    for name, (bx, by, br) in KNOWN_BADGES.items():
        if abs(cx - bx) <= br + w / 2.0 and abs(cy - by) <= br + h / 2.0:
            return name
    return ""


def extract_anomaly_regions(score_map: np.ndarray, thresh: float, min_area: int, close_k: int = 11):
    """Extract connected anomaly bboxes from a continuous score map."""
    mask = (score_map >= thresh).astype(np.uint8) * 255
    if close_k > 1:
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (close_k, close_k))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask)
    regions = []
    for i in range(1, n):
        x, y, w, h, area = (int(v) for v in stats[i])
        if area < min_area:
            continue
        sub = score_map[y : y + h, x : x + w]
        regions.append({
            "bbox": [x, y, w, h],
            "center": [x + w // 2, y + h // 2],
            "area": area,
            "mean": round(float(sub.mean()), 3),
            "p95": round(float(np.percentile(sub, 95)), 3),
            "max": round(float(sub.max()), 3),
            "known": is_known_overlay(x, y, w, h),
        })
    regions.sort(key=lambda r: (r["known"] != "", -r["p95"], -r["area"]))
    return regions


def audit_rois(bgr, ela90, ela95, ela85, ela90_y, ela90_c, rgb_chroma, lab_chroma, neutral_mask, noise_dict):
    """Compute exact forensic signature for every named ROI."""
    rows = []
    for name, (x0, y0, x1, y1) in EXPLICIT_ROIS.items():
        sub_ela90 = ela90[y0:y1, x0:x1]
        sub_ela95 = ela95[y0:y1, x0:x1]
        sub_ela85 = ela85[y0:y1, x0:x1]
        sub_ey = ela90_y[y0:y1, x0:x1]
        sub_ec = ela90_c[y0:y1, x0:x1]
        sub_rc = rgb_chroma[y0:y1, x0:x1]
        sub_lc = lab_chroma[y0:y1, x0:x1]
        sub_nm = neutral_mask[y0:y1, x0:x1]
        sub_hp = noise_dict["hp_bgr"][y0:y1, x0:x1]
        sub_nr = noise_dict["noise_ratio"][y0:y1, x0:x1]
        sub_gr = noise_dict["grid_full"][y0:y1, x0:x1]
        sub_ph = noise_dict["phase_full"][y0:y1, x0:x1]
        sub_bgr = bgr[y0:y1, x0:x1]
        # Pure-black ink ratio (RGB<=45) and pure-white ratio (RGB>=220 & chroma<=12)
        pure_black = float((sub_bgr.max(axis=2) <= 45).mean())
        pure_white = float(((sub_bgr.min(axis=2) >= 220) & (sub_rc <= 12)).mean())
        ey_m = float(sub_ey.mean())
        ec_m = float(sub_ec.mean())
        rows.append({
            "roi": name,
            "bbox": [x0, y0, x1 - x0, y1 - y0],
            "ela90_mean": round(float(sub_ela90.mean()), 2),
            "ela90_p95": round(float(np.percentile(sub_ela90, 95)), 2),
            "ela95_mean": round(float(sub_ela95.mean()), 2),
            "ela85_mean": round(float(sub_ela85.mean()), 2),
            "ela90_y_mean": round(ey_m, 2),
            "ela90_c_mean": round(ec_m, 2),
            "ela_yc_ratio": round(ey_m / (ec_m + 0.05), 2),
            "rgb_chroma_med": round(float(np.median(sub_rc)), 1),
            "lab_chroma_med": round(float(np.median(sub_lc)), 1),
            "neutral_frac": round(float(sub_nm.mean()), 3),
            "pure_black_frac": round(pure_black, 3),
            "pure_white_frac": round(pure_white, 3),
            "hp_noise_mean": round(float(sub_hp.mean()), 2),
            "noise_grad_ratio": round(float(sub_nr.mean()), 3),
            "dct_grid_str": round(float(sub_gr.mean()), 3),
            "dct_phase_err": round(float(sub_ph.mean()), 3),
        })
    return rows


def main():
    parser = argparse.ArgumentParser(description="OpenCV compositing forensics on puzzle.jpg")
    parser.add_argument("--image", default=DEFAULT_IMAGE)
    parser.add_argument("--out", default=DEFAULT_OUT)
    args = parser.parse_args()

    if not os.path.exists(args.image):
        sys.stderr.write(f"ERROR: image not found: {args.image}\n")
        sys.exit(1)

    os.makedirs(args.out, exist_ok=True)
    bgr = cv2.imread(args.image, cv2.IMREAD_COLOR)
    if bgr is None:
        sys.stderr.write(f"ERROR: failed to decode image: {args.image}\n")
        sys.exit(1)

    h, w = bgr.shape[:2]
    ela95_mean, _, _, _ = compute_ela(bgr, 95)
    ela90_mean, ela90_max, ela90_y, ela90_c = compute_ela(bgr, 90)
    ela85_mean, _, _, _ = compute_ela(bgr, 85)

    rgb_chroma, lab_chroma, chroma_z, neutral_mask, lab_L = compute_chroma_maps(bgr)
    noise = compute_noise_and_dct_maps(bgr)

    # Smooth maps for region detection
    ela90_s = cv2.GaussianBlur(ela90_mean, (15, 15), 0)
    ela90_ys = cv2.GaussianBlur(ela90_y, (15, 15), 0)
    # Local ELA excess over local gradient (separates genuine ELA anomalies from normal line art)
    ela_over_grad = ela90_s / (cv2.GaussianBlur(noise["grad"], (15, 15), 0) * 0.05 + 2.5)
    neutral_density = cv2.boxFilter(neutral_mask, -1, (21, 21))
    hp_s = cv2.GaussianBlur(noise["hp_bgr"], (15, 15), 0)
    nr_s = cv2.GaussianBlur(noise["noise_ratio"], (15, 15), 0)

    # Save diagnostic visualizations under gitignored out dir
    def save_heat(mat, fname, vmax=None):
        vmax = float(np.percentile(mat, 99.5)) if vmax is None else vmax
        norm = np.clip(mat / max(vmax, 1e-6) * 255.0, 0, 255).astype(np.uint8)
        color = cv2.applyColorMap(norm, cv2.COLORMAP_INFERNO)
        cv2.imwrite(os.path.join(args.out, fname), color)

    save_heat(ela90_mean, "ela_q90.png")
    save_heat(ela90_y, "ela_q90_luma_y.png")
    save_heat(ela_over_grad, "ela_over_grad.png")
    save_heat(neutral_density, "chroma_neutral_density.png", vmax=0.8)
    save_heat(np.abs(chroma_z), "chroma_zscore.png", vmax=4.0)
    save_heat(hp_s, "noise_hp_residual.png")
    save_heat(nr_s, "noise_grad_ratio.png")
    save_heat(noise["phase_full"], "dct_phase_err.png")

    # Region extraction on each channel
    ela_regions = extract_anomaly_regions(ela90_s, float(np.percentile(ela90_s, 97.5)), min_area=200, close_k=11)
    ela_y_regions = extract_anomaly_regions(ela90_ys, float(np.percentile(ela90_ys, 98.5)), min_area=180, close_k=9)
    ela_norm_regions = extract_anomaly_regions(ela_over_grad, float(np.percentile(ela_over_grad, 97.5)), min_area=200, close_k=11)
    neutral_regions = extract_anomaly_regions(neutral_density, 0.30, min_area=180, close_k=9)
    chroma_hi_regions = extract_anomaly_regions(lab_chroma, float(np.percentile(lab_chroma, 98.5)), min_area=180, close_k=9)
    noise_regions = extract_anomaly_regions(hp_s, float(np.percentile(hp_s, 97.5)), min_area=200, close_k=11)
    nratio_regions = extract_anomaly_regions(nr_s, float(np.percentile(nr_s, 98.0)), min_area=200, close_k=11)

    roi_table = audit_rois(
        bgr, ela90_mean, ela95_mean, ela85_mean, ela90_y, ela90_c,
        rgb_chroma, lab_chroma, neutral_mask, noise,
    )

    # Save crops of top NOVEL (non-badge, non-monitor) neutral-chroma & ELA anomalies for inspection
    crop_dir = os.path.join(args.out, "novel_crops")
    os.makedirs(crop_dir, exist_ok=True)
    for tag, regs in [("neutral", neutral_regions), ("elay", ela_y_regions), ("elanorm", ela_norm_regions), ("nratio", nratio_regions)]:
        novel = [r for r in regs if not r["known"]][:15]
        for idx, r in enumerate(novel):
            x, y, rw, rh = r["bbox"]
            pad = 24
            x0, y0 = max(0, x - pad), max(0, y - pad)
            x1, y1 = min(w, x + rw + pad), min(h, y + rh + pad)
            cv2.imwrite(os.path.join(crop_dir, f"{tag}_{idx:02d}_{x}_{y}.png"), bgr[y0:y1, x0:x1])

    report = {
        "image": args.image,
        "shape": [h, w],
        "global_stats": {
            "ela95_mean": round(float(ela95_mean.mean()), 3),
            "ela90_mean": round(float(ela90_mean.mean()), 3),
            "ela90_y_mean": round(float(ela90_y.mean()), 3),
            "ela90_c_mean": round(float(ela90_c.mean()), 3),
            "ela85_mean": round(float(ela85_mean.mean()), 3),
            "ela90_p975": round(float(np.percentile(ela90_s, 97.5)), 3),
            "rgb_chroma_median": round(float(np.median(rgb_chroma)), 2),
            "lab_chroma_median": round(float(np.median(lab_chroma)), 2),
            "neutral_global_frac": round(float(neutral_mask.mean()), 4),
            "hp_noise_mean": round(float(noise["hp_bgr"].mean()), 3),
            "dct_global_x_phase": noise["global_x_phase"],
            "dct_global_y_phase": noise["global_y_phase"],
            "dct_col_means": [round(v, 3) for v in noise["col_means"]],
            "dct_row_means": [round(v, 3) for v in noise["row_means"]],
        },
        "roi_audit": roi_table,
        "regions": {
            "neutral_chroma_ge_0.30": neutral_regions,
            "ela_q90_top2.5pct": ela_regions,
            "ela_q90_luma_y_top1.5pct": ela_y_regions,
            "ela_over_grad_top2.5pct": ela_norm_regions,
            "high_chroma_top1.5pct": chroma_hi_regions,
            "hp_noise_top2.5pct": noise_regions,
            "noise_grad_ratio_top2pct": nratio_regions,
        },
    }

    report_path = os.path.join(args.out, "forensics_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(f"Image: {args.image} ({w}x{h})")
    print("Global stats:", json.dumps(report["global_stats"]))
    print("\n=== EXPLICIT ROI FORENSIC AUDIT ===")
    print(f"{'ROI':<24} {'ELA90':>5} {'ELAy':>5} {'ELAc':>5} {'Y/C':>5} {'ChRGB':>5} {'Neut%':>6} {'HP':>5} {'N/G':>5} {'PhEr':>5}")
    for r in roi_table:
        print(
            f"{r['roi']:<24} {r['ela90_mean']:5.2f} {r['ela90_y_mean']:5.2f} {r['ela90_c_mean']:5.2f} "
            f"{r['ela_yc_ratio']:5.2f} {r['rgb_chroma_med']:5.1f} {r['neutral_frac']*100:5.1f}% "
            f"{r['hp_noise_mean']:5.2f} {r['noise_grad_ratio']:5.3f} {r['dct_phase_err']:5.2f}"
        )

    for label, regs in [
        ("NEUTRAL-CHROMA OVERLAYS (density >= 0.30)", neutral_regions),
        ("Y-ONLY (LUMA) ELA Q90 TOP 1.5% REGIONS", ela_y_regions),
        ("ELA Q90 TOP 2.5% REGIONS", ela_regions),
        ("ELA/GRADIENT NORMALIZED TOP 2.5% REGIONS", ela_norm_regions),
        ("HIGH-PASS NOISE TOP 2.5% REGIONS", noise_regions),
        ("NOISE/GRADIENT RATIO TOP 2.0% REGIONS", nratio_regions),
        ("HIGH-CHROMA OUTLIERS TOP 1.5%", chroma_hi_regions),
    ]:
        novel = [r for r in regs if not r["known"]]
        known = [r for r in regs if r["known"]]
        print(f"\n=== {label}: {len(known)} known + {len(novel)} novel ===")
        for r in novel[:18]:
            print(f"  NOVEL bbox={r['bbox']} ctr={r['center']} area={r['area']} mean={r['mean']} p95={r['p95']} max={r['max']}")

    print(f"\nSaved JSON report + heatmaps to {args.out}")


if __name__ == "__main__":
    main()
