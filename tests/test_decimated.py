import sys
from pathlib import Path

import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import render_views, validate_face_id_projection

glb_path = r"C:\Users\Eric Wise\Downloads\PrincessPeach_Charming_princess_figure_with_pink_details_Prism_31_368c2fe0.glb"
mesh = trimesh.load(glb_path, force='mesh')
print(f"original faces: {len(mesh.faces)}")

target = 50_000
simplified = mesh.simplify_quadric_decimation(face_count=target)
print(f"simplified faces: {len(simplified.faces)}")

out_dir = Path("output/renders/princess_decimated2")
out_dir.mkdir(parents=True, exist_ok=True)
glb_path2 = out_dir / "decimated.glb"
simplified.export(glb_path2)

mesh2, views = render_views(str(glb_path2), str(out_dir))
print(f"rendered {len(views)} views, {len(mesh2.faces)} faces")
validate_face_id_projection(mesh2, str(out_dir), n_pixels_per_view=20, n_views_to_check=5)
print("PASSED")
