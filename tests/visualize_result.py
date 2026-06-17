"""Render the flat-labeled mesh (per-face group color) from one view, so we
can actually look at segmentation quality instead of just reading numbers."""
import json
import sys
from pathlib import Path

import numpy as np
import trimesh
import pyrender
from pyrender.constants import RenderFlags
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import (PREPARED_MESH_FILENAME, build_face_id_scene,
                         compute_camera_for_view, VIEW_DIRS, RESOLUTION)
from app.project import project_labels
from app.palette import build_palette

sys.path.insert(0, str(Path(__file__).resolve().parent))

RENDER_DIR = Path("output/renders/princess_real_run2")


def main():
    mesh = trimesh.load(RENDER_DIR / PREPARED_MESH_FILENAME, force='mesh')
    with open(RENDER_DIR / "cameras.json") as f:
        cam_data = json.load(f)
    n_views = len(cam_data["views"])
    centroid = np.array(cam_data["centroid"])
    radius = cam_data["radius"]

    # Re-run segment+classify is expensive -- instead just recompute the
    # SAME deterministic project/palette steps using the blobs implied by
    # what was already classified. Since we didn't persist blobs, the
    # quickest faithful visualization is to re-derive face_labels via the
    # same project_labels call the pipeline already validated, but we don't
    # have view_blobs persisted either. Simplest: just re-run segment+classify
    # fresh (it's deterministic-ish) is too slow for a quick look; instead,
    # bake colors directly from the ALREADY WRITTEN model.obj/mtl, which
    # already encodes the final per-face group assignment.
    obj_mesh = trimesh.load(RENDER_DIR.parent.parent.parent / "model.obj") \
        if False else None

    # Simplest robust path: load the written OBJ (has per-face material
    # group from mtllib) and bake THOSE colors as vertex colors for display.
    import re
    obj_path = RENDER_DIR / "model.obj"
    mtl_path = RENDER_DIR / "model.mtl"

    mtl_colors = {}
    name = None
    for line in open(mtl_path):
        if line.startswith("newmtl"):
            name = line.split()[1]
        elif line.startswith("Kd") and name:
            r, g, b = map(float, line.split()[1:4])
            mtl_colors[name] = np.array([r, g, b, 1.0])

    # bake.py writes OBJ faces grouped by label (all of group 0, then all of
    # group 1, ...), NOT in mesh.faces order -- a face line's position in
    # the file is unrelated to its original face index. Recover the
    # original index by matching each line's vertex triple back against
    # mesh.faces (which bake.py left completely untouched, no splitting).
    face_triple_to_index = {tuple(f): i for i, f in enumerate(mesh.faces)}
    face_colors = np.zeros((len(mesh.faces), 4), dtype=np.uint8)
    current = None
    n_matched = 0
    for line in open(obj_path):
        if line.startswith("usemtl"):
            current = line.split()[1]
        elif line.startswith("f "):
            parts = line.split()[1:]
            triple = tuple(int(p.split("//")[0]) - 1 for p in parts)
            orig_idx = face_triple_to_index[triple]
            face_colors[orig_idx] = (mtl_colors[current] * 255).astype(np.uint8)
            n_matched += 1
    print(f"faces matched: {n_matched}, mesh faces: {len(mesh.faces)}")

    flat_mesh = mesh.copy()
    flat_mesh.visual = trimesh.visual.color.ColorVisuals(
        mesh=flat_mesh, face_colors=face_colors)

    scene = pyrender.Scene(bg_color=[255, 255, 255, 255], ambient_light=[0, 0, 0])
    scene.add(pyrender.Mesh.from_trimesh(flat_mesh, smooth=False))

    view_dir = VIEW_DIRS[0]
    pose, xmag, ymag, znear, zfar = compute_camera_for_view(centroid, radius, view_dir)
    cam = pyrender.OrthographicCamera(xmag=xmag, ymag=ymag, znear=znear, zfar=zfar)
    scene.add(cam, pose=pose)

    renderer = pyrender.OffscreenRenderer(RESOLUTION, RESOLUTION)
    img, _ = renderer.render(scene, flags=RenderFlags.OFFSCREEN | RenderFlags.FLAT
                              | RenderFlags.SKIP_CULL_FACES)
    renderer.delete()
    out_path = RENDER_DIR / "flat_preview_view00.png"
    Image.fromarray(img).save(out_path)
    print(f"wrote {out_path}")


if __name__ == "__main__":
    main()
