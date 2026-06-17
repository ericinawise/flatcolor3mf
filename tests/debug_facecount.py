import sys
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import load_and_prepare_mesh, encode_face_id_colors

glb_path = r"C:\Users\Eric Wise\Downloads\PrincessPeach_Charming_princess_figure_with_pink_details_Prism_31_368c2fe0.glb"
mesh = load_and_prepare_mesh(glb_path)
print("mesh.faces count:", len(mesh.faces))

fid_mesh = mesh.copy()
print("fid_mesh.faces count right after copy:", len(fid_mesh.faces))
faces_before = fid_mesh.faces.copy()

colors = encode_face_id_colors(len(fid_mesh.faces))
print("colors array len:", len(colors))

fid_mesh.visual = trimesh.visual.color.ColorVisuals(mesh=fid_mesh, face_colors=colors)
print("fid_mesh.faces count after setting visual:", len(fid_mesh.faces))
print("fid_mesh.visual.face_colors count:", len(fid_mesh.visual.face_colors))
print("faces unchanged after visual set?", np.array_equal(faces_before, fid_mesh.faces))

# now access .vertices, .face_normals like from_trimesh does, check again
_ = fid_mesh.vertices
_ = fid_mesh.face_normals
print("fid_mesh.faces count after accessing vertices/face_normals:", len(fid_mesh.faces))
print("faces still unchanged?", np.array_equal(faces_before, fid_mesh.faces))
print("visual.face_colors still same length?", len(fid_mesh.visual.face_colors) == len(fid_mesh.faces))

# check specific entries
print("colors[145419]:", colors[145419])
print("colors[145968]:", colors[145968])
print("fid_mesh.visual.face_colors[145419]:", fid_mesh.visual.face_colors[145419])
print("fid_mesh.visual.face_colors[145968]:", fid_mesh.visual.face_colors[145968])
print("faces_before[145419]:", faces_before[145419])
print("fid_mesh.faces[145419] (after accesses):", fid_mesh.faces[145419])
