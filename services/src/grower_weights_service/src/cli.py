import argparse
from pathlib import Path

from cfg import PipelineCfg


def parse_args() -> PipelineCfg:
    p = argparse.ArgumentParser(
        description="Crop production images, mask frass and predict larval weights")

    p.add_argument("--source-dir",   type=Path, default=Path("ProductionPictures"))
    p.add_argument("--output-dir",   type=Path, default=Path("ProductionProcessed"))
    p.add_argument("--yolo-weights", type=Path, default=Path("grower_counter.pt"))
    p.add_argument("--cnn-weights",  type=Path, default=Path("best_model.pth"))
    p.add_argument("--confidence",         type=float, default=0.5,   help="YOLO confidence threshold")
    p.add_argument("--iou_thr",          type=float, default=0.0001, help="IoU for overlap filter")
    p.add_argument("--max-dim",      type=int,   default=460,
                   help="Longest side of padded square crop before resize")
    p.add_argument("--mask_non_asc", action="store_true",
                   help="Apply simple (R>G>B) colour mask before CNN")
    return PipelineCfg(**vars(p.parse_args()))
