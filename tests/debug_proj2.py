import sys
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

glb_path = sys.argv[1]
mesh = trimesh.load(glb_path, force='mesh')
print(f"faces: {len(mesh.faces)}  vertices: {len(mesh.vertices)}")
print(f"bounding sphere radius: {mesh.bounding_sphere.primitive.radius}")

# avg triangle area vs. expected screen pixel area at 1024 res, ortho frame
# covering ~2*radius*1.05 across the image
radius = mesh.bounding_sphere.primitive.radius
frame_span = 2 * radius * 1.05
px_area_world = (frame_span / 1024) ** 2
tri_areas = mesh.area_faces
print(f"pixel area in world units^2: {px_area_world:.8f}")
print(f"median triangle area: {np.median(tri_areas):.8f}")
print(f"fraction of faces smaller than 1 pixel area: {(tri_areas < px_area_world).mean():.3f}")
print(f"fraction of faces smaller than 4 pixel area: {(tri_areas < 4*px_area_world).mean():.3f}")

# specific failing pair from the run: expected 1922613 decoded 1883978 (view 8)
for a, b in [(1922613, 1883978), (150813, 121648), (79815, 58136)]:
    ca = mesh.triangles_center[a]
    cb = mesh.triangles_center[b]
    dist = np.linalg.norm(ca - cb)
    print(f"face {a} vs {b}: centroid distance = {dist:.6f} "
          f"(avg edge length ~ {np.sqrt(np.median(tri_areas)):.6f})")
