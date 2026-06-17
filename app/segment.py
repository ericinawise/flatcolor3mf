"""segment.py — SAM2-large automatic mask generation on each color render.

Blobs under 500px^2 area are discarded (handled by SAM2's own
min_mask_region_area). No manual prompts -- we don't know region locations
in advance, so every view is segmented in automatic ("segment everything")
mode.
"""
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from sam2.build_sam import build_sam2
from sam2.automatic_mask_generator import SAM2AutomaticMaskGenerator

DEFAULT_CONFIG = "configs/sam2.1/sam2.1_hiera_l.yaml"


def build_mask_generator(checkpoint_path, model_config=DEFAULT_CONFIG, device=None):
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    sam2_model = build_sam2(model_config, checkpoint_path, device=device)
    return SAM2AutomaticMaskGenerator(
        model=sam2_model,
        points_per_side=64,
        pred_iou_thresh=0.85,
        stability_score_thresh=0.90,
        min_mask_region_area=500,
    )


def segment_view(mask_generator, color_img):
    """color_img: (H,W,3) or (H,W,4) uint8. Returns list of (H,W) bool masks."""
    rgb = color_img[..., :3]
    masks = mask_generator.generate(rgb)
    return [m["segmentation"].astype(bool) for m in masks]


def segment_render_dir(mask_generator, render_dir, n_views=14):
    """Segment every view's saved color render. Returns list (len n_views)
    of lists of (H,W) bool masks."""
    render_dir = Path(render_dir)
    all_blobs = []
    for vi in range(n_views):
        img = np.array(Image.open(render_dir / f"view_{vi:02d}_color.png"))
        all_blobs.append(segment_view(mask_generator, img))
    return all_blobs
