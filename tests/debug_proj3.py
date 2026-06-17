import sys
import numpy as np
import trimesh

glb_path = sys.argv[1]
mesh = trimesh.load(glb_path, force='mesh')
tri_areas = mesh.area_faces
edge = np.sqrt(np.median(tri_areas))
print(f"median triangle edge ~ {edge:.6f}")

pairs = [
    (593322, 595099), (709770, 713981), (367690, 368389), (82512, 83004),
    (191170, 190908), (1795979, 1796465), (1150167, 1151735),
    (1123247, 1125781), (1116516, 1114914), (1473886, 1478299),
    (625960, 625959), (1930564, 1930815), (1759324, 1759323),
    (1598069, 1603648), (1862490, 1862417), (810141, 806311),
    (497526, 496071), (293790, 329697), (884851, 883852), (1131668, 1115332),
]
for a, b in pairs:
    d = np.linalg.norm(mesh.triangles_center[a] - mesh.triangles_center[b])
    print(f"{a} vs {b}: dist={d:.6f}  ({d/edge:.1f}x median edge)")
