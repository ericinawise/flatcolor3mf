"""End-to-end mechanical check of palette.py + bake.py using the fake-label
output from project.py (no SAM2/CLIP needed yet)."""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import PREPARED_MESH_FILENAME
from app.project import project_labels
from app.palette import build_palette
from app.bake import write_obj_mtl, zip_export

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_project_fake import make_fake_blobs, RENDER_DIR, FAKE_LABELS

OUT_DIR = Path("output/bake_test")


def main():
    mesh = trimesh.load(RENDER_DIR / PREPARED_MESH_FILENAME, force='mesh')
    with open(RENDER_DIR / "cameras.json") as f:
        cam_data = json.load(f)
    n_views = len(cam_data["views"])

    view_blobs = make_fake_blobs(RENDER_DIR, n_views)
    face_labels, labels_seen, fully_labeled = project_labels(mesh, RENDER_DIR, view_blobs)
    print(f"projected labels: {labels_seen}, fully_labeled={fully_labeled}")

    label_to_group, group_colors = build_palette(RENDER_DIR, face_labels, max_slots=5,
                                                   n_views=n_views)
    print(f"label_to_group: {label_to_group}")
    for gid, color in group_colors.items():
        print(f"  group {gid} ({labels_seen[gid]}): RGB {tuple(color)}")

    obj_path, mtl_path = write_obj_mtl(mesh, face_labels, group_colors, label_to_group, OUT_DIR)
    print(f"wrote {obj_path} ({obj_path.stat().st_size} bytes), {mtl_path}")

    zip_path = zip_export(obj_path, mtl_path, OUT_DIR / "model.zip")
    print(f"wrote {zip_path} ({zip_path.stat().st_size} bytes)")

    # sanity: re-load the OBJ and confirm face/vertex counts match the source mesh
    reloaded = trimesh.load(obj_path, force='mesh', process=False)
    print(f"reloaded OBJ: {len(reloaded.vertices)} verts (source had {len(mesh.vertices)}), "
          f"{len(reloaded.faces)} faces (source had {len(mesh.faces)})")
    assert len(reloaded.faces) == len(mesh.faces), "face count mismatch after OBJ round-trip"
    print("PASSED")


if __name__ == "__main__":
    main()
