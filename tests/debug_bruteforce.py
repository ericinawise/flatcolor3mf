import json
import sys
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import load_and_prepare_mesh

glb_path = r"C:\Users\Eric Wise\Downloads\PrincessPeach_Charming_princess_figure_with_pink_details_Prism_31_368c2fe0.glb"
out_dir = Path("output/renders/princess_final3")
mesh = load_and_prepare_mesh(glb_path)

with open(out_dir / "cameras.json") as f:
    cam_data = json.load(f)

vi = 6
target_px, target_py = 451, 100
view = cam_data["views"][vi]
pose = np.array(view["pose"])
xmag, ymag = view["xmag"], view["ymag"]
view_inv = np.linalg.inv(pose)

w = h = cam_data["resolution"]
verts_h = np.hstack([mesh.vertices, np.ones((len(mesh.vertices), 1))])
cam_pts = (view_inv @ verts_h.T).T  # (n_verts, 4)
px_all = (cam_pts[:, 0] / xmag * 0.5 + 0.5) * w
py_all = (1.0 - (cam_pts[:, 1] / ymag * 0.5 + 0.5)) * h
z_all = cam_pts[:, 2]

tri_px = px_all[mesh.faces]   # (n_faces, 3)
tri_py = py_all[mesh.faces]
tri_z = z_all[mesh.faces]

# bbox cull then precise point-in-triangle
target = np.array([target_px + 0.5, target_py + 0.5])
bbox_hit = np.where(
    (tri_px.min(axis=1) <= target[0]) & (tri_px.max(axis=1) >= target[0]) &
    (tri_py.min(axis=1) <= target[1]) & (tri_py.max(axis=1) >= target[1])
)[0]
print(f"faces with bbox covering pixel: {len(bbox_hit)}")

from app.render import _point_in_triangle_2d
covering = []
for fi in bbox_hit:
    tri2d = np.stack([tri_px[fi], tri_py[fi]], axis=1)
    inside, margin = _point_in_triangle_2d(target, tri2d, eps=1e-3)
    if inside:
        covering.append((int(fi), float(tri_z[fi].mean()), float(margin)))

print(f"faces that TRULY cover pixel ({target_px},{target_py}): {len(covering)}")
covering.sort(key=lambda x: -x[1])  # sort by z descending (closest to camera = least negative z)
for fi, zmean, margin in covering[:10]:
    print(f"  face {fi}: mean_cam_z={zmean:.6f} margin={margin:.4f}")

print("decoded face was: 145968")
print("145968 in covering list?", any(c[0] == 145968 for c in covering))
