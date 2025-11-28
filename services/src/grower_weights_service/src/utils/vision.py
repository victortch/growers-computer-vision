import cv2
import numpy as np


def apply_larva_rules(mB: np.ndarray, g: np.ndarray, mR_G_diff: np.ndarray, mG_B_diff: np.ndarray) -> np.ndarray:
    """Decision-tree pixel mask for larva detection
    (three leaves: A, B, C). **Unchanged from the original script.**
    Returns a boolean array with True for pixels classified as larva.
    """
    # ---------- 3) decision-tree leaves (three “larva” rules) -------------
    larva = np.zeros_like(g, dtype=bool)
    larva |= (mB <= 83.33) & (mB > 71.32) & (mR_G_diff > 47.74) & (mG_B_diff <= 16.11)
    larva |= (mB > 83.33) & (mB <= 103.80) & (g <= 132.50) & (mG_B_diff <= 21.92)
    larva |= (mB > 103.80) & (mG_B_diff <= 32.73)
    return larva


def mask_non_larva(
    bgr: np.ndarray, max_iters: int, color_thrs: float, ker4: np.ndarray, k_win: int, rgb_thr: int = 120
) -> np.ndarray:
    """Remove background / frass, keep larva.

    • Fill interior holes.
    • Keep only the largest connected blob.
    • Grow soft edges back in, BUT only on pixels that are already ¬(R>G>B).
    """
    THRS2 = color_thrs**2

    b, g, r = cv2.split(bgr.astype(np.float32))

    # ---------- 1) quick background test ---------------------------------
    background = ~((r > g) & (g > b))  # ¬(R>G>B)

    # ---------- 2) 14×14 neighbourhood features ---------------------------
    mB = cv2.blur(b, (k_win, k_win))
    mG = cv2.blur(g, (k_win, k_win))
    mR = cv2.blur(r, (k_win, k_win))
    mR_G_diff = mR - mG
    mG_B_diff = mG - mB

    # ---------- 3) decision-tree leaves (three “larva” rules) -------------
    larva = apply_larva_rules(mB, g, mR_G_diff, mG_B_diff)

    # ---------- 4) initial mask + interior-hole fill ----------------------
    larva_mask = larva & ~background
    larva_mask[0, 0:230] = False  # Mask the first row of pixels to ensure that the the flood fill works properly
    inv = (~larva_mask).astype(np.uint8)  # 1 = background
    h, w = inv.shape
    flood = inv.copy()
    cv2.floodFill(flood, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 2)
    reachable = flood == 2  # background reachable from edge
    holes = (~reachable) & (inv == 1)
    larva_mask |= holes  # restore holes

    # ---------- 5) keep only the largest connected component -------------
    cc, labels, stats, _ = cv2.connectedComponentsWithStats(larva_mask.astype(np.uint8), connectivity=8)
    if cc > 1:  # label 0 = background
        H, W = larva_mask.shape  # image size once per call
        best_lbl = None
        best_area = 0

        # stats rows: [x, y, width, height, area]
        for lbl in range(1, cc):  # skip background = 0
            x, y, w_box, h_box, area = stats[lbl]
            touches_border = x == 0 or y == 0 or x + w_box >= W - 1 or y + h_box >= H - 1
            if not touches_border and area > best_area:
                best_lbl, best_area = lbl, area

        # fall back to global largest if **all** components touch the border
        if best_lbl is None:
            best_lbl = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])

        larva_mask = labels == best_lbl

    # ---------- 6) soft-edge regrowth (restricted) ------------------------
    rgb_order = r < rgb_thr
    for _ in range(max_iters):
        border = cv2.dilate(larva_mask.astype(np.uint8), ker4) & ~larva_mask
        border = border.astype(bool) & (~rgb_order)  # keep only ¬(R>G>B) pixels

        if not border.any():
            break

        # 4-neighbour colour-distance check (vectorised)
        new_pixels = np.zeros_like(larva_mask, dtype=bool)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            shifted = np.zeros_like(larva_mask)
            if dy < 0:
                shifted[-dy:, :] = larva_mask[:dy, :]
            elif dy > 0:
                shifted[:-dy, :] = larva_mask[dy:, :]
            elif dx < 0:
                shifted[:, -dx:] = larva_mask[:, :dx]
            else:
                shifted[:, :-dx] = larva_mask[:, dx:]

            cand = shifted & border
            if not cand.any():
                continue

            # squared Δ-distance to that neighbour
            dB = (b - np.roll(b, (dy, dx), (0, 1)))[cand]
            dG = (g - np.roll(g, (dy, dx), (0, 1)))[cand]
            dR = (r - np.roll(r, (dy, dx), (0, 1)))[cand]
            similar = (dB * dB + dG * dG + dR * dR) <= THRS2

            if similar.any():
                tmp = np.zeros_like(larva_mask)
                yx = np.where(cand)
                tmp[yx[0][similar], yx[1][similar]] = True
                new_pixels |= tmp

        if not new_pixels.any():
            break

        larva_mask |= new_pixels

    # ---------- 7) apply final mask ---------------------------------------
    inv2 = (~larva_mask).astype(np.uint8)
    flood2 = inv2.copy()
    cv2.floodFill(flood2, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 2)
    reachable2 = flood2 == 2
    holes2 = (~reachable2) & (inv2 == 1)
    larva_mask |= holes2

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    larva_mask = cv2.morphologyEx(larva_mask.astype(np.uint8), cv2.MORPH_CLOSE, kernel, iterations=1)

    larva_mask = cv2.morphologyEx(larva_mask, cv2.MORPH_OPEN, kernel, iterations=1)
    larva_mask = larva_mask.astype(bool)

    out = bgr.copy()
    out[~larva_mask] = (0, 0, 0)

    return out.astype(np.uint8)


def iou(a: np.ndarray, b: np.ndarray) -> float:
    xA, yA = max(a[0], b[0]), max(a[1], b[1])
    xB, yB = min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, xB - xA) * max(0, yB - yA)
    if inter == 0:
        return 0.0
    areaA = (a[2] - a[0]) * (a[3] - a[1])
    areaB = (b[2] - b[0]) * (b[3] - b[1])
    return inter / (areaA + areaB - inter)


def keep_isolated(boxes: list[np.ndarray], thr: float) -> tuple[list[np.ndarray], int]:
    """Return (kept_boxes, num_removed) where num_removed counts boxes discarded due to IoU ≥ thr."""
    keep = [True] * len(boxes)
    removed = 0
    for i in range(len(boxes)):
        if not keep[i]:
            continue
        for j in range(i + 1, len(boxes)):
            if keep[j] and iou(boxes[i], boxes[j]) >= thr:
                keep[i] = keep[j] = False
                removed += 2 if i != j else 1
    kept_boxes = [b for b, k in zip(boxes, keep) if k]
    return kept_boxes, removed


def transform_to_square(box, dimension):
    x1, y1, x2, y2 = map(int, box[:4])
    w, h = x2 - x1, y2 - y1

    # Determine how much to pad to get max_dimension
    width = x2 - x1
    height = y2 - y1
    dw = dimension - width
    dh = dimension - height
    pad_left = dw // 2
    pad_right = dw - pad_left
    pad_top = dh // 2
    pad_bottom = dh - pad_top

    # Expand bounding box
    x1_padded = x1 - pad_left
    y1_padded = y1 - pad_top
    x2_padded = x2 + pad_right
    y2_padded = y2 + pad_bottom
    return x1_padded, y1_padded, x2_padded, y2_padded, w, h


def make_crop(
    img_bgr: np.ndarray, box, max_dimension, max_iters: int, color_thrs: float, ker4: np.ndarray, k_win: int, rgb_thr
):
    """Return a 224×224 crop (masked) or None if the crop is invalid."""
    x1, y1, x2, y2 = map(int, box[:4])
    w, h = x2 - x1, y2 - y1
    dw = max_dimension - w
    dh = max_dimension - h
    pad_left = dw // 2
    pad_right = dw - pad_left
    pad_top = dh // 2
    pad_bottom = dh - pad_top

    # Expand bounding box
    x1p = x1 - pad_left
    y1p = y1 - pad_top
    x2p = x2 + pad_right
    y2p = y2 + pad_bottom

    # **skip** if the padded box goes outside the image
    if (
        (x1p < 0)
        or (y1p < 0)
        or (x2p > img_bgr.shape[1])
        or (y2p > img_bgr.shape[0])
        or (dw < 0)
        or (dh < 0)
        or (w >= max_dimension)
        or (h >= max_dimension)
    ):
        return None

    # Crop
    crop = img_bgr[y1p:y2p, x1p:x2p]
    # Resize to 224x224
    crop = cv2.resize(crop, (224, 224), interpolation=cv2.INTER_AREA)

    crop = mask_non_larva(crop, max_iters, color_thrs, ker4, k_win, rgb_thr)
    return x1, y1, x2, y2, crop
