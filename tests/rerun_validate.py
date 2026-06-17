import sys
from pathlib import Path

import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import validate_face_id_projection

glb_path = sys.argv[1]
out_dir = sys.argv[2]
mesh = trimesh.load(glb_path, force='mesh')
validate_face_id_projection(mesh, out_dir)
print("PASSED")
