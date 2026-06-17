"""Real end-to-end run: render -> segment (SAM2) -> classify (CLIP) ->
project (vote+BFS) -> palette (LAB median + merge) -> bake (OBJ+MTL).
No fake labels -- this is the actual MVP pipeline on the princess GLB.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import render_views, validate_face_id_projection, PREPARED_MESH_FILENAME
from app.segment import build_mask_generator, segment_view
from app.classify import Classifier
from app.project import project_labels
from app.palette import build_palette
from app.bake import write_obj_mtl, zip_export

GLB_PATH = r"C:\Users\Eric Wise\Downloads\PrincessPeach_Charming_princess_figure_with_pink_details_Prism_31_368c2fe0.glb"
OUT_DIR = Path("output/renders/princess_real_run2")
CHECKPOINT = "checkpoints/sam2.1_hiera_large.pt"


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def main():
    log("Rendering 14 views...")
    mesh, views = render_views(GLB_PATH, OUT_DIR)
    log(f"Rendered {len(views)} views, {len(mesh.faces)} faces.")
    validate_face_id_projection(mesh, OUT_DIR)
    log("Validation gate passed.")

    log("Loading SAM2...")
    mask_gen = build_mask_generator(CHECKPOINT)
    log("Loading CLIP classifier...")
    classifier = Classifier()

    n_views = len(views)
    view_blobs = []
    label_counts = {}
    deferred_total = 0
    for vi in range(n_views):
        color_img = np.array(Image.open(OUT_DIR / f"view_{vi:02d}_color.png"))[..., :3]
        masks = segment_view(mask_gen, color_img)
        blobs = []
        for mask in masks:
            if mask.sum() < 500:
                continue
            label, conf = classifier.classify_blob(color_img, mask)
            if label is None:
                deferred_total += 1
                continue
            blobs.append((mask, label, conf))
            label_counts[label] = label_counts.get(label, 0) + 1
        view_blobs.append(blobs)
        log(f"view {vi}: {len(masks)} masks -> {len(blobs)} classified blobs")

    log(f"Classification label counts: {label_counts}")
    log(f"Deferred (low confidence) blobs: {deferred_total}")

    face_labels, labels_seen, fully_labeled = project_labels(mesh, OUT_DIR, view_blobs)
    log(f"Projected labels: {labels_seen}, fully_labeled={fully_labeled}")
    counts = np.bincount(face_labels, minlength=len(labels_seen))
    for li, label in enumerate(labels_seen):
        log(f"  {label}: {counts[li]} faces ({100*counts[li]/len(face_labels):.1f}%)")

    label_to_group, group_colors = build_palette(OUT_DIR, face_labels, max_slots=5,
                                                   n_views=n_views)
    for gid, color in group_colors.items():
        merged = [labels_seen[l] for l, g in label_to_group.items() if g == gid]
        log(f"  slot {gid}: RGB {tuple(int(c) for c in color)} <- {merged}")

    obj_path, mtl_path = write_obj_mtl(mesh, face_labels, group_colors, label_to_group, OUT_DIR)
    zip_path = zip_export(obj_path, mtl_path, OUT_DIR / "model.zip")
    log(f"Wrote {zip_path}")
    log("PIPELINE COMPLETE")


if __name__ == "__main__":
    main()
