# main.py  ── “pipeline entry-point”  -----------------------------------------
from pathlib import Path
from typing import List, Tuple

import cv2
import numpy as np
import pandas as pd
import torch
from cfg import PipelineCfg
from cli import parse_args
from const import DEVICE, TEST_TF, ker4
from PIL import Image
from ressnet_regressor import ResNetRegressor, load_checkpoint
from ultralytics import YOLO
from utils.file_utils import parse_filename
from utils.vision import keep_isolated, make_crop


# ─────────────────────────────────────────────────────────────────────────────
def run(cfg: PipelineCfg) -> None:
    """End-to-end pipeline: detect → crop + mask → CNN predict → write CSV"""
    # set-up ------------------------------------------------------------------
    cfg.output_dir.mkdir(parents=True, exist_ok=True)

    # yolo = YOLO(cfg.yolo_weights)
    cnn = ResNetRegressor().to(DEVICE)
    load_checkpoint(cfg.cnn_weights, cnn)
    cnn.eval()

    records: List[Tuple[str, str, int, list, float]] = []
    larva_counter: dict[str, int] = {}
    removed_total = 0

    # iterate production images ----------------------------------------------
    for img_path in sorted(cfg.source_dir.glob("*.JP*G")):
        date_part, img_name = parse_filename(img_path.stem)

        # 1) YOLO inference ---------------------------------------------------
        res = yolo(img_path, conf=cfg.confidence, iou=0.0)[0]
        boxes = [np.concatenate([b.xyxy[0].cpu().numpy(), [float(b.conf[0])]]) for b in res.boxes]
        if not boxes:
            continue

        boxes, removed = keep_isolated(boxes, cfg.iou_thr)
        removed_total += removed
        if not boxes:
            continue

        img_bgr = cv2.imread(str(img_path))
        if img_bgr is None:
            continue

        # 2) per-box  →  crop + mask → CNN prediction ------------------------
        for box in boxes:
            x1, y1, x2, y2, crop = make_crop(
                img_bgr,
                box,
                cfg.max_dim,
                max_iters=10,
                color_thrs=20.0,
                ker4=ker4,
                k_win=14,
                rgb_thr=120,
            )
            if crop is None:  # make_crop returned “skip”
                removed_total += 1
                continue

            # send through CNN
            croprgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
            tensor = TEST_TF(Image.fromarray(croprgb)).unsqueeze(0).to(DEVICE)
            with torch.no_grad():
                pred_weight = float(cnn(tensor).cpu().item())

            # bookkeeping
            larva_counter[img_name] = larva_counter.get(img_name, 0) + 1
            idx = larva_counter[img_name]
            records.append((date_part, img_name, idx, [int(x1), int(y1), int(x2), int(y2)], pred_weight))

    # 3) save -----------------------------------------------------------------
    print(f"Total boxes discarded / skipped: {removed_total}")
    if records:
        out_csv = cfg.output_dir / cfg.metadata_csv
        pd.DataFrame(records, columns=["date", "image_name", "larva_number", "bbox_xyxy", "pred_weight"]).to_csv(
            out_csv, index=False
        )
        print(f"✓  Saved {len(records)} rows → {out_csv}")
    else:
        print("⚠  No crops generated – check thresholds or image folder.")


# if __name__ == "__main__":
#     # grab CLI args → dataclass → run
#     cfg = parse_args()
#     # optional: put the CSV name inside cfg so it’s configurable too
#     cfg.metadata_csv = "processed_metadata.csv"  # type: ignore[attr-defined]
#     run(cfg)
