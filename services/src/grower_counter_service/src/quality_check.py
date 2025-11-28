"""Quality check and plate detection utilities.

This module adapts the Single Image QC and plate-aware counting helpers from
the provided notebook scripts. Functions are intentionally kept identical in
logic to the originals so that thresholds and behaviour match 1:1.
"""

from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np

# --------------------
# Tunables / thresholds
# --------------------
TARGET_SHAPE = (4000, 6000, 3)  # (H, W, C)

# plate detection (robust near borders)
MAX_WORK_DIM = 1200
V_MAX = 90  # threshold for dark plate (tweak 70..120 if needed)
PAD_PIXELS = 32  # padding for morph/contours
BORDER_SHAVE = 6  # remove a thin band just inside real image to avoid leaks

# QC ranges
R1_R2_V_MEAN_MIN, R1_R2_V_MEAN_MAX = 217, 231
LAP_VAR_MIN = 560
R1_R2_V_STD_MAX = 14
RG_MIN, RG_MAX = 1.01, 1.045
BG_MIN, BG_MAX = 1.02, 1.06
ELLIPSE_RATIO_MIN = 0.99
DIAMETER_MIN, DIAMETER_MAX = 3580, 3590
CENTER_X_MIN, CENTER_X_MAX = 2770, 3160
CENTER_Y_MIN, CENTER_Y_MAX = 1870, 2100
GLARE_MAX = 0.001
SHADOW_MAX = 0.02
RECT_V_MEAN_DIFF_MAX_PCT = 0.05  # 6%


@dataclass
class QualityCheckResult:
    """Container for QC outputs."""

    passed: bool
    issues: list[str]
    center: tuple[float, float] | None
    radius: float | None
    rect1: tuple[int, int, int, int] | None
    rect2: tuple[int, int, int, int] | None
    metrics: dict[str, Any] | None


# --------------------
# Helpers
# --------------------
def read_image_bgr(path: Path | str):
    data = np.fromfile(str(path), dtype=np.uint8)
    img = cv2.imdecode(data, cv2.IMREAD_COLOR)
    if img is None:
        raise IOError(f"cv2.imdecode failed for {path}")
    return img


def resize_long_side(img, max_dim):
    h, w = img.shape[:2]
    scale = min(1.0, float(max_dim) / max(h, w))
    if scale == 1.0:
        return img, 1.0
    new_w, new_h = int(w * scale), int(h * scale)
    small = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)
    return small, scale


def dark_mask_hsv_v(bgr_small, v_max=80, ksize=5, open_k=5, close_k=11, close_iters=2):
    hsv = cv2.cvtColor(bgr_small, cv2.COLOR_BGR2HSV)
    V = hsv[:, :, 2]
    Vb = cv2.medianBlur(V, ksize)
    mask = (Vb <= v_max).astype(np.uint8) * 255
    if open_k > 0:
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((open_k, open_k), np.uint8), iterations=1)
    if close_k > 0:
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((close_k, close_k), np.uint8), iterations=close_iters)
    return mask


def largest_component(mask):
    num, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
    if num <= 1:
        return None
    best_id = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    keep = np.zeros_like(mask)
    keep[labels == best_id] = 255
    return keep


def pad_image_const_white(img, pad=32):
    return cv2.copyMakeBorder(
        img, pad, pad, pad, pad,
        borderType=cv2.BORDER_CONSTANT,
        value=(255, 255, 255)
    ), pad


def detect_plate_circle(bgr, max_work_dim=1200, v_max=80):
    """
    Returns (center(x,y), R, status)
    Robust against plates near borders: pads with white, zeros pad + inner shave.
    """
    small, scale = resize_long_side(bgr, max_work_dim)
    small_padded, P = pad_image_const_white(small, pad=PAD_PIXELS)

    mask = dark_mask_hsv_v(small_padded, v_max=v_max, ksize=5, open_k=5, close_k=11, close_iters=2)

    # Forbid padding band
    mask[:P, :] = 0
    mask[-P:, :] = 0
    mask[:, :P] = 0
    mask[:, -P:] = 0
    # Optional inner shave to avoid edge leaks when plate hugs the frame
    if BORDER_SHAVE > 0:
        mask[P:P + BORDER_SHAVE, :] = 0
        mask[-(P + BORDER_SHAVE):-P, :] = 0
        mask[:, P:P + BORDER_SHAVE] = 0
        mask[:, -(P + BORDER_SHAVE):-P] = 0

    plate_mask = largest_component(mask)
    if plate_mask is None:
        return None, None, "NOT_FOUND"

    cnts, _ = cv2.findContours(plate_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cnts:
        return None, None, "NOT_FOUND"

    c = max(cnts, key=cv2.contourArea)
    (x_sp, y_sp), r_sp = cv2.minEnclosingCircle(c)

    # Map back: remove pad, then scale to original
    x_s = x_sp - P
    y_s = y_sp - P
    r_s = r_sp
    cx = x_s / scale
    cy = y_s / scale
    R = r_s / scale
    return (float(cx), float(cy)), float(R), "OK"


def circle_line_intersection_corner(cx, cy, R, x0, y0, dx, dy):
    A = dx * dx + dy * dy
    B = 2 * (dx * (x0 - cx) + dy * (y0 - cy))
    C = (x0 - cx) ** 2 + (y0 - cy) ** 2 - R * R
    disc = B * B - 4 * A * C
    if disc < 0:
        return None
    sdisc = math.sqrt(disc)
    t1 = (-B - sdisc) / (2 * A)
    t2 = (-B + sdisc) / (2 * A)
    ts = [t for t in (t1, t2) if t >= 0]
    return min(ts) if ts else None


def rects_from_corners(H, W, cx, cy, R):
    # BL -> TR (dx=+1, dy=-1)
    rect1 = None
    t_bl = circle_line_intersection_corner(cx, cy, R, x0=0.0, y0=H - 1.0, dx=+1.0, dy=-1.0)
    if t_bl is not None:
        x_tr = 0.0 + t_bl * 1.0
        y_tr = (H - 1.0) + t_bl * (-1.0)
        x1, y1 = 0, int(np.floor(y_tr))
        x2, y2 = int(np.floor(x_tr)), H - 1
        x1 = max(0, min(W - 1, x1))
        x2 = max(0, min(W - 1, x2))
        y1 = max(0, min(H - 1, y1))
        y2 = max(0, min(H - 1, y2))
        if x2 >= x1 and y2 >= y1:
            rect1 = (x1, y1, x2, y2)

    # BR -> TL (dx=-1, dy=-1)
    rect2 = None
    t_br = circle_line_intersection_corner(cx, cy, R, x0=W - 1.0, y0=H - 1.0, dx=-1.0, dy=-1.0)
    if t_br is not None:
        x_tl = (W - 1.0) + t_br * (-1.0)
        y_tl = (H - 1.0) + t_br * (-1.0)
        x1, y1 = int(np.floor(x_tl)), int(np.floor(y_tl))
        x2, y2 = W - 1, H - 1
        x1 = max(0, min(W - 1, x1))
        x2 = max(0, min(W - 1, x2))
        y1 = max(0, min(H - 1, y1))
        y2 = max(0, min(H - 1, y2))
        if x2 >= x1 and y2 >= y1:
            rect2 = (x1, y1, x2, y2)

    return rect1, rect2


def rect_stats(bgr, rect):
    H, W = bgr.shape[:2]
    x1, y1, x2, y2 = rect
    x1, x2 = sorted([max(0, min(W - 1, x1)), max(0, min(W - 1, x2))])
    y1, y2 = sorted([max(0, min(H - 1, y1)), max(0, min(H - 1, y2))])
    if x2 <= x1 or y2 <= y1:
        return {"V_mean": np.nan, "V_std": np.nan, "R_G": np.nan, "B_G": np.nan, "area_px": 0}
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    V = hsv[y1:y2 + 1, x1:x2 + 1, 2]
    R = bgr[y1:y2 + 1, x1:x2 + 1, 2]
    G = bgr[y1:y2 + 1, x1:x2 + 1, 1]
    B = bgr[y1:y2 + 1, x1:x2 + 1, 0]
    return {
        "V_mean": float(np.mean(V)),
        "V_std": float(np.std(V)),
        "R_G": float(np.mean(R) / (np.mean(G) + 1e-6)),
        "B_G": float(np.mean(B) / (np.mean(G) + 1e-6)),
        "area_px": int((x2 - x1 + 1) * (y2 - y1 + 1))
    }


def compute_metrics(bgr, plate_center, plate_radius, rect1, rect2):
    H, W = bgr.shape[:2]
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    cx, cy = plate_center

    r1_stats = rect_stats(bgr, rect1) if rect1 else {"V_mean": np.nan, "V_std": np.nan, "R_G": np.nan, "B_G": np.nan}
    r2_stats = rect_stats(bgr, rect2) if rect2 else {"V_mean": np.nan, "V_std": np.nan, "R_G": np.nan, "B_G": np.nan}

    # Ellipse ratio from rim edges near circle
    edges = cv2.Canny(gray, 60, 150)
    ring_mask = np.zeros((H, W), np.uint8)
    cv2.circle(ring_mask, (int(round(cx)), int(round(cy))), int(round(plate_radius)), 255, 3)
    rim = cv2.bitwise_and(edges, edges, mask=ring_mask)
    pts = np.column_stack(np.where(rim > 0))  # (y,x)
    ellipse_ratio = np.nan
    if len(pts) >= 20:
        pts_xy = pts[:, ::-1].astype(np.float32)
        ellipse = cv2.fitEllipse(pts_xy)
        (_, _), (MA, ma), _ = ellipse
        ellipse_ratio = float(min(MA, ma) / max(MA, ma))

    # Sharpness on plate interior
    plate_mask = np.zeros((H, W), np.uint8)
    cv2.circle(plate_mask, (int(round(cx)), int(round(cy))), int(round(plate_radius * 0.9)), 255, -1)
    lap = cv2.Laplacian(gray, cv2.CV_64F)
    lap_var = float(np.var(lap[plate_mask == 255])) if np.any(plate_mask == 255) else np.nan

    # Glare / shadows (% pixels by V)
    V = hsv[:, :, 2]
    plate_V = V[plate_mask == 255] if np.any(plate_mask == 255) else np.array([])
    glare_pct = float(np.mean(plate_V > 245)) if plate_V.size else np.nan
    shadow_pct = float(np.mean(plate_V < 30)) if plate_V.size else np.nan

    return {
        "rect1": r1_stats, "rect2": r2_stats,
        "ellipse_ratio": ellipse_ratio,
        "lap_var": lap_var,
        "diameter": float(2 * plate_radius),
        "center_x": float(cx), "center_y": float(cy),
        "glare_pct": glare_pct, "shadow_pct": shadow_pct
    }


# --------------------
# QC evaluation
# --------------------
# --- Add this helper: verbose QC with actual values & bounds ---
def _pct(a, b):
    return 100.0 * (a - b) / max(1e-6, b)


def evaluate_qc(img, metrics):
    """
    Sequential QC: stop at first failure and return a single, highly-specific message.
    """
    # ---------------- 1) Resolution ----------------
    if img.shape != TARGET_SHAPE:
        H, W, C = img.shape
        tH, tW, tC = TARGET_SHAPE
        return [(
            f"Resolution is {W}×{H}×{C}; expected exactly {tW}×{tH}×{tC}. "
            f"Re-shoot with the correct capture preset or export with those dimensions."
        )]

    # Pre-extract (we’ll reuse)
    r1 = metrics["rect1"]
    r2 = metrics["rect2"]
    r1V, r2V = r1["V_mean"], r2["V_mean"]
    r1Vs, r2Vs = r1["V_std"], r2["V_std"]
    r1RG, r2RG = r1["R_G"], r2["R_G"]
    r1BG, r2BG = r1["B_G"], r2["B_G"]
    lapv = metrics["lap_var"]
    er = metrics["ellipse_ratio"]
    diam = metrics["diameter"]
    cx, cy = metrics["center_x"], metrics["center_y"]
    gp, sp = metrics["glare_pct"], metrics["shadow_pct"]

    # ---------------- 2) Background brightness (V) range ----------------
    if not (R1_R2_V_MEAN_MIN <= r1V <= R1_R2_V_MEAN_MAX and R1_R2_V_MEAN_MIN <= r2V <= R1_R2_V_MEAN_MAX):
        # Direction: say whether to brighten/darken (per side if useful)
        def dir_for(v):
            if v < R1_R2_V_MEAN_MIN:
                return f"too dark by {R1_R2_V_MEAN_MIN - v:.1f}"
            if v > R1_R2_V_MEAN_MAX:
                return f"too bright by {v - R1_R2_V_MEAN_MAX:.1f}"
            return "OK"

        return [(
            "Background exposure out of range. "
            f"Rect1 is {dir_for(r1V)} (V={r1V:.1f}), Rect2 is {dir_for(r2V)} (V={r2V:.1f}). "
            "Adjust exposure/lighting so both backgrounds fall between "
            f"{R1_R2_V_MEAN_MIN} and {R1_R2_V_MEAN_MAX} on the V channel."
        )]

    # ---------------- 3) Sharpness (Laplacian variance) ----------------
    if not (lapv > LAP_VAR_MIN):
        return [(
            f"Image is soft (Laplacian variance {lapv:.1f} < {LAP_VAR_MIN}). "
            "Refocus, stabilize the camera, or increase shutter speed/aperture (smaller f-number)."
        )]

    # ---------------- 4) Background uniformity (V_std) ----------------
    if not (r1Vs < R1_R2_V_STD_MAX and r2Vs < R1_R2_V_STD_MAX):
        # Say which side is noisy
        noisy = []
        if r1Vs >= R1_R2_V_STD_MAX:
            noisy.append(f"Rect1 V_std={r1Vs:.1f}")
        if r2Vs >= R1_R2_V_STD_MAX:
            noisy.append(f"Rect2 V_std={r2Vs:.1f}")
        return [(
            "Background illumination is uneven/noisy. "
            f"Expected V_std < {R1_R2_V_STD_MAX}. Offending region(s): {', '.join(noisy)}. "
            "Flatten the lighting; remove shadows/hotspots (diffusers, more even angles)."
        )]

    # ---------------- 5) Color balance (R/G and B/G) ----------------
    rg_ok = (RG_MIN <= r1RG <= RG_MAX) and (RG_MIN <= r2RG <= RG_MAX)
    bg_ok = (BG_MIN <= r1BG <= BG_MAX) and (BG_MIN <= r2BG <= BG_MAX)
    if not (rg_ok and bg_ok):
        # Directional: if R/G high -> too warm; low -> too cool; if B/G high -> too blue; low -> too yellow/green.
        def rg_dir(v):
            if v < RG_MIN:
                return f"too cool (R/G={v:.3f} < {RG_MIN:.3f})"
            if v > RG_MAX:
                return f"too warm (R/G={v:.3f} > {RG_MAX:.3f})"
            return "OK"

        def bg_dir(v):
            if v < BG_MIN:
                return f"too yellow/green (B/G={v:.3f} < {BG_MIN:.3f})"
            if v > BG_MAX:
                return f"too blue (B/G={v:.3f} > {BG_MAX:.3f})"
            return "OK"

        return [(
            "White balance is off. "
            f"Rect1: {rg_dir(r1RG)}, {bg_dir(r1BG)}; Rect2: {rg_dir(r2RG)}, {bg_dir(r2BG)}. "
            "Correct WB toward neutral (use custom WB or gray card), or adjust light color temperature."
        )]

    # ---------------- 6) Ellipse ratio (tilt) ----------------
    if np.isnan(er) or er < ELLIPSE_RATIO_MIN:
        return [(
            f"Plate appears elliptical/tilted (ellipse ratio {('NaN' if np.isnan(er) else f'{er:.4f}')} < {ELLIPSE_RATIO_MIN}). "
            "Align camera perpendicular to the plate; avoid perspective tilt."
        )]

    # ---------------- 7) Plate diameter ----------------
    if not (DIAMETER_MIN <= diam <= DIAMETER_MAX):
        if diam < DIAMETER_MIN:
            advice = "Move the camera closer or zoom in (plate detected too small)."
        else:
            advice = "Move the camera farther or zoom out (plate detected too large)."
        return [(
            f"Detected plate diameter {diam:.1f} px outside {DIAMETER_MIN}–{DIAMETER_MAX} px. {advice}"
        )]

    # ---------------- 8) Plate centering ----------------
    if not (CENTER_X_MIN <= cx <= CENTER_X_MAX and CENTER_Y_MIN <= cy <= CENTER_Y_MAX):
        # Offsets needed to bring center back inside the box (pixel directions in image coords)
        dx = 0.0
        if cx < CENTER_X_MIN:
            dx = CENTER_X_MIN - cx  # +dx => move RIGHT
        elif cx > CENTER_X_MAX:
            dx = CENTER_X_MAX - cx  # -dx => move LEFT

        dy = 0.0
        if cy < CENTER_Y_MIN:
            dy = CENTER_Y_MIN - cy  # +dy => move DOWN  (y grows downward)
        elif cy > CENTER_Y_MAX:
            dy = CENTER_Y_MAX - cy  # -dy => move UP

        horiz = "right" if dx > 0 else ("left" if dx < 0 else "")
        vert = "down" if dy > 0 else ("up" if dy < 0 else "")

        if horiz and vert:
            dir_text = f"{vert}-{horiz}"  # e.g., down-right
        else:
            dir_text = horiz or vert or "toward center"

        return [(
            f"Plate center ({cx:.0f},{cy:.0f}) is outside the target box "
            f"[x: {CENTER_X_MIN}-{CENTER_X_MAX}, y: {CENTER_Y_MIN}-{CENTER_Y_MAX}]. "
            f"Reframe by moving {dir_text} (≈{abs(dx):.0f}px horizontally, {abs(dy):.0f}px vertically)."
        )]

    # ---------------- 9) Glare / shadow ----------------
    if not (gp < GLARE_MAX and sp < SHADOW_MAX):
        if gp >= GLARE_MAX and sp >= SHADOW_MAX:
            detail = (f"glare={gp:.3f} (>{GLARE_MAX:.3f}) and shadow={sp:.3f} (>{SHADOW_MAX:.2f}).")
            tip = "Diffuse the light (softboxes/diffusers), reduce intensity, and add fill light to lift shadows."
        elif gp >= GLARE_MAX:
            detail = (f"glare={gp:.3f} (>{GLARE_MAX:.3f}).")
            tip = "Soften or reposition lights; avoid specular reflections on the plate."
        else:
            detail = (f"shadow={sp:.3f} (>{SHADOW_MAX:.2f}).")
            tip = "Add fill light or reposition lights to reduce deep shadows on the plate."
        return [(
            f"Lighting artifacts detected: {detail} {tip}"
        )]

    # ---------------- 10) Left/right brightness balance ----------------
    mean_ref = 0.5 * (r1V + r2V)
    if mean_ref > 0:
        diff_pct = abs(r1V - r2V) / mean_ref
        if diff_pct > RECT_V_MEAN_DIFF_MAX_PCT:
            side = "right" if r2V > r1V else "left"
            return [(
                f"Background brightness unbalanced (difference {diff_pct * 100:.1f}% > {RECT_V_MEAN_DIFF_MAX_PCT * 100:.0f}%). "
                f"The {side} background is brighter. Lower that side’s light or raise the other to match."
            )]
    else:
        return [(
            "Background brightness couldn’t be assessed (invalid background regions). "
            "Ensure bottom corners are visible background (not plate or shadow)."
        )]

    # All good
    return []


def run_quality_check(img: np.ndarray) -> QualityCheckResult:
    """Run full QC and plate detection, returning issues and plate geometry."""

    (ctr, R, status) = detect_plate_circle(img, max_work_dim=MAX_WORK_DIM, v_max=V_MAX)
    if status != "OK" or ctr is None or R is None:
        return QualityCheckResult(
            passed=False,
            issues=[
                "Plate not detected reliably. Ensure the plate is fully visible, dark against background, and not touching the frame edges."
            ],
            center=None,
            radius=None,
            rect1=None,
            rect2=None,
            metrics=None,
        )

    H, W = img.shape[:2]
    rect1, rect2 = rects_from_corners(H, W, ctr[0], ctr[1], R)
    if rect1 is None or rect2 is None:
        return QualityCheckResult(
            passed=False,
            issues=[
                "Could not establish background rectangles. Reframe so the plate does not block the bottom corners and the background is visible."
            ],
            center=ctr,
            radius=R,
            rect1=rect1,
            rect2=rect2,
            metrics=None,
        )

    metrics = compute_metrics(img, ctr, R, rect1, rect2)
    issues = evaluate_qc(img, metrics)

    return QualityCheckResult(
        passed=len(issues) == 0,
        issues=issues,
        center=ctr,
        radius=R,
        rect1=rect1,
        rect2=rect2,
        metrics=metrics,
    )


def filter_boxes_inside_plate(
    boxes_xyxy: np.ndarray, center: tuple[float, float], radius: float
) -> np.ndarray:
    """
    Keep only boxes whose CENTRE lies inside the detected plate circle.
    boxes_xyxy: (N, 4) array [x1, y1, x2, y2]
    """
    if boxes_xyxy.size == 0:
        return boxes_xyxy

    cx_plate, cy_plate = center
    xs1, ys1, xs2, ys2 = boxes_xyxy.T
    mx = 0.5 * (xs1 + xs2)
    my = 0.5 * (ys1 + ys2)

    dist2 = (mx - cx_plate) ** 2 + (my - cy_plate) ** 2
    inside = dist2 <= (radius ** 2)
    return boxes_xyxy[inside]


def draw_plate_and_boxes(
    bgr: np.ndarray,
    center: tuple[float, float],
    radius: float,
    boxes_xyxy: np.ndarray,
) -> np.ndarray:
    """
    Draw the plate circle and larvae bounding boxes on a copy of the image.
    """
    overlay = bgr.copy()
    cx, cy = center

    # Plate circle + center point (green circle, red dot)
    cv2.circle(
        overlay,
        (int(round(cx)), int(round(cy))),
        int(round(radius)),
        (0, 255, 0),
        8,
    )
    cv2.circle(
        overlay,
        (int(round(cx)), int(round(cy))),
        6,
        (0, 0, 255),
        -1,
    )

    # Larvae boxes (blue rectangles)
    for (x1, y1, x2, y2) in boxes_xyxy:
        cv2.rectangle(
            overlay,
            (int(x1), int(y1)),
            (int(x2), int(y2)),
            (255, 128, 0),
            8,
        )

    return overlay


# --------------------
# Main (dev utility)
# --------------------
def main():  # pragma: no cover - dev utility preserved from notebook
    ap = argparse.ArgumentParser(description="Single Image Quality Check")
    ap.add_argument("--image", required=True, type=Path, help="Path to input image (JPG/PNG)")
    args = ap.parse_args()

    try:
        bgr = read_image_bgr(args.image)
    except Exception as e:  # noqa: BLE001
        print(f"[ERROR] Cannot read image: {e}")
        sys.exit(2)

    qc_result = run_quality_check(bgr)
    if not qc_result.passed:
        print("Plate not detected reliably. Ensure the plate is fully visible, dark against background, and not touching the frame edges." if qc_result.center is None else "❌ Image failed quality checks. Please address the following:")
        for i, msg in enumerate(qc_result.issues, 1):
            print(f"  {i}. {msg}")
        sys.exit(1)

    print("✅ Image passed all quality checks.")
    sys.exit(0)


if __name__ == "__main__":  # pragma: no cover - dev utility
    main()
