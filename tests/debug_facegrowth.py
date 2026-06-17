import sys
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import load_and_prepare_mesh, encode_face_id_colors

glb_path = r"C:\Users\Eric Wise\Downloads\PrincessPeach_Charming_princess_figure_with_pink_details_Prism_31_368c2fe0.glb"
mesh = load_and_prepare_mesh(glb_path)
print("1. after load_and_prepare_mesh:", len(mesh.faces))

out_path = Path("output/renders/_facegrowth_test.glb")
out_path.parent.mkdir(parents=True, exist_ok=True)
mesh.export(out_path)
print("2. after export, mesh.faces still:", len(mesh.faces))

fid_mesh = mesh.copy()
print("3. fid_mesh right after copy:", len(fid_mesh.faces))

colors = encode_face_id_colors(len(fid_mesh.faces))
print("4. colors len:", len(colors))

fid_mesh.visual = trimesh.visual.color.ColorVisuals(mesh=fid_mesh, face_colors=colors)
print("5. fid_mesh.faces after visual set:", len(fid_mesh.faces))

import pyrender
pm = pyrender.Mesh.from_trimesh(fid_mesh, smooth=False)
print("6. pyrender primitive position count:", pm.primitives[0].positions.shape[0],
      "implied face count:", pm.primitives[0].positions.shape[0] // 3)
print("7. pyrender primitive color count:", pm.primitives[0].color_0.shape[0])

# reload exported file fresh
reloaded = trimesh.load(out_path, force='mesh')
print("8. reloaded from exported glb:", len(reloaded.faces))
print("9. mesh is reloaded is same object?", mesh is reloaded)
print("10. vertices equal?", np.array_equal(mesh.vertices, reloaded.vertices) if len(mesh.vertices)==len(reloaded.vertices) else f"different vertex counts {len(mesh.vertices)} vs {len(reloaded.vertices)}")
print("11. faces equal?", np.array_equal(mesh.faces, reloaded.faces) if len(mesh.faces)==len(reloaded.faces) else f"different face counts {len(mesh.faces)} vs {len(reloaded.faces)}")
