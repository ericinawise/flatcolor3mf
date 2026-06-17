import json
import sys
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import load_and_prepare_mesh

glb_path = r"C:\Users\Eric Wise\Downloads\PrincessPeach_Charming_princess_figure_with_pink_details_Prism_31_368c2fe0.glb"
out_dir = Path("output/renders/princess_final2")
mesh = load_and_prepare_mesh(glb_path)
print("n faces:", len(mesh.faces), "n verts:", len(mesh.vertices))

with open(out_dir / "cameras.json") as f:
    cam_data = json.load(f)

vi, px, py, decoded = 6, 451, 100, 145968
view = cam_data["views"][vi]
pose = np.array(view["pose"])
xmag, ymag = view["xmag"], view["ymag"]
view_inv = np.linalg.inv(pose)

tri_idx = mesh.faces[decoded]
print("face vertex indices:", tri_idx)
tri_world = mesh.vertices[tri_idx]
print("triangle world coords:\n", tri_world)
tri_h = np.hstack([tri_world, np.ones((3,1))])
cam_pts = (view_inv @ tri_h.T).T
print("camera-space coords:\n", cam_pts)
print("xmag, ymag:", xmag, ymag)

w = h = cam_data["resolution"]
tri_px = np.stack([
    (cam_pts[:,0]/xmag*0.5+0.5)*w,
    (1.0-(cam_pts[:,1]/ymag*0.5+0.5))*h,
], axis=1)
print("projected pixel coords:\n", tri_px)
print("queried pixel:", px, py)

# area check
a,b,c = tri_world
area = 0.5*np.linalg.norm(np.cross(b-a, c-a))
print("triangle world area:", area)

fid_img = np.load(out_dir / f"view_{vi:02d}_faceid.npy")
print("re-decoded at pixel:", fid_img[py, px])
