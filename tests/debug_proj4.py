import json
import sys
from pathlib import Path

import numpy as np
import trimesh

glb_path = sys.argv[1]
out_dir = Path(sys.argv[2])
mesh = trimesh.load(glb_path, force='mesh')

with open(out_dir / "cameras.json") as f:
    cam_data = json.load(f)

vi, px, py, decoded = 8, 543, 159, 593322
view = cam_data["views"][vi]
pose = np.array(view["pose"])
xmag, ymag = view["xmag"], view["ymag"]
right, up, back, eye = pose[:3, 0], pose[:3, 1], pose[:3, 2], pose[:3, 3]
forward = -back

fid_img = np.load(out_dir / f"view_{vi:02d}_faceid.npy")
h, w = fid_img.shape
ndc_x = (px + 0.5) / w * 2 - 1
ndc_y = 1 - (py + 0.5) / h * 2
origin = eye + right * (ndc_x * xmag) + up * (ndc_y * ymag)

print("origin:", origin, "forward:", forward)
print("decoded at pixel (re-check):", fid_img[py, px])

locations, index_ray, index_tri = mesh.ray.intersects_location([origin], [forward])
dists = np.linalg.norm(locations - origin, axis=1)
order = np.argsort(dists)
print(f"num intersections: {len(index_tri)}")
for o in order[:10]:
    print(f"  tri={index_tri[o]} dist={dists[o]:.6f} loc={locations[o]}")

# where IS the decoded face relative to this ray?
tri_pts = mesh.vertices[mesh.faces[decoded]]
tri_centroid = tri_pts.mean(axis=0)
to_centroid = tri_centroid - origin
proj_len = np.dot(to_centroid, forward)
perp = to_centroid - proj_len * forward
print(f"decoded face {decoded} centroid: {tri_centroid}")
print(f"  distance along ray (proj): {proj_len:.6f}, perpendicular offset from ray: {np.linalg.norm(perp):.6f}")
print(f"  triangle vertices:\n{tri_pts}")

# bounding sphere check
print("bounding sphere radius:", mesh.bounding_sphere.primitive.radius)
print("mesh.is_watertight:", mesh.is_watertight)
print("body_count via split:", len(mesh.split(only_watertight=False)))
