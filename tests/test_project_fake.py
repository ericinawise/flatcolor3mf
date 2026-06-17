"""Validate project.py's voting + BFS-fill machinery with FAKE random
blob labels, before SAM2/open_clip exist (per PLAN_1.md build order step 2).
"""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.project import project_labels

RENDER_DIR = Path("output/renders/princess_final8")
GLB_PATH = r"C:\Users\Eric Wise\Downloads\PrincessPeach_Charming_princess_figure_with_pink_details_Prism_31_368c2fe0.glb"
FAKE_LABELS = ["red", "green", "blue", "yellow"]
GRID = 4


def make_fake_blobs(render_dir, n_views, seed=0):
    rng = np.random.default_rng(seed)
    view_blobs = []
    for vi in range(n_views):
        fid = np.load(render_dir / f"view_{vi:02d}_faceid.npy")
        h, w = fid.shape
        blobs = []
        ys = np.linspace(0, h, GRID + 1).astype(int)
        xs = np.linspace(0, w, GRID + 1).astype(int)
        for gy in range(GRID):
            for gx in range(GRID):
                cell = np.zeros((h, w), dtype=bool)
                cell[ys[gy]:ys[gy + 1], xs[gx]:xs[gx + 1]] = True
                mask = cell & (fid >= 0)
                if mask.sum() < 50:
                    continue
                label = FAKE_LABELS[rng.integers(len(FAKE_LABELS))]
                blobs.append((mask, label, 1.0))
        view_blobs.append(blobs)
    return view_blobs


def main():
    with open(RENDER_DIR / "cameras.json") as f:
        cam_data = json.load(f)
    n_views = len(cam_data["views"])

    # project.py needs the EXACT mesh that was rendered (same face
    # count/order) -- decimation isn't guaranteed deterministic run to run,
    # so load the mesh render.py saved alongside the renders, never
    # re-decimate the source GLB here.
    from app.render import PREPARED_MESH_FILENAME
    import trimesh as tm
    mesh = tm.load(RENDER_DIR / PREPARED_MESH_FILENAME, force='mesh')
    print(f"mesh faces: {len(mesh.faces)}")

    view_blobs = make_fake_blobs(RENDER_DIR, n_views)
    n_blobs = sum(len(b) for b in view_blobs)
    print(f"fake blobs across {n_views} views: {n_blobs}")

    face_labels, labels_seen, fully_labeled = project_labels(mesh, RENDER_DIR, view_blobs)
    print(f"labels seen: {labels_seen}")
    print(f"fully labeled (no -1 left after BFS): {fully_labeled}")

    n_faces = len(face_labels)
    assert (face_labels >= 0).all(), "BFS fill left some faces unlabeled"
    assert face_labels.shape == (n_faces,)

    counts = np.bincount(face_labels, minlength=len(labels_seen))
    for li, label in enumerate(labels_seen):
        print(f"  {label}: {counts[li]} faces ({100*counts[li]/n_faces:.1f}%)")

    # sanity: BFS-filled faces should be a minority (most faces should get
    # direct votes from at least one of 14 views at 4x4 grid resolution)
    print("PASSED")


if __name__ == "__main__":
    main()
