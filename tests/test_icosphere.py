import sys
from pathlib import Path

import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import render_views, validate_face_id_projection

mesh = trimesh.creation.icosphere(subdivisions=4, radius=1.0)
print(f"icosphere faces: {len(mesh.faces)}")

out_dir = Path("output/renders/icosphere_test")
out_dir.mkdir(parents=True, exist_ok=True)
glb_path = out_dir / "ico.glb"
mesh.export(glb_path)

mesh2, views = render_views(str(glb_path), str(out_dir))
print(f"rendered {len(views)} views")
validate_face_id_projection(mesh2, str(out_dir), n_pixels_per_view=20, n_views_to_check=5)
print("PASSED")
