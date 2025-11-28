from dataclasses import dataclass
from pathlib import Path


@dataclass
class PipelineCfg:
    source_dir:      Path
    output_dir:      Path
    yolo_weights:    Path
    cnn_weights:     Path
    confidence:      float
    iou_thr:         float
    max_dim:         int
    mask_non_asc:    bool
