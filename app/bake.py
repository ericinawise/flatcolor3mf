"""bake.py — write OBJ + MTL: one usemtl group per label, flat Kd color.

NO mesh splitting. The source mesh is reused completely untouched (no
un-indexing needed here -- OBJ material/group assignment is a per-face
property of the file format, not interpolated per-vertex, so shared
vertices at a label seam are not a problem, unlike the face-ID render).
Splitting a continuous watertight shell into separate <object>s per label
(the original plan) was REJECTED: it leaves every resulting sub-mesh with
an open boundary along the cut line, which risks cracks/slicing failures
at exactly the seams that most need to be clean. Bambu Studio's own OBJ
importer reads per-group solid MTL colors and runs its own color-matching
dialog to bind each group to a physical AMS slot -- a native, already-
shipping feature, not something this app reverse-engineers.
"""
import zipfile
from pathlib import Path

import numpy as np


def write_obj_mtl(mesh, face_labels, group_colors, label_to_group, out_dir, basename="model"):
    """mesh: the ORIGINAL untouched trimesh.Trimesh (no splitting).
    face_labels: (n_faces,) int array of label indices (pre-merge).
    group_colors: dict group_id -> (3,) uint8 RGB.
    label_to_group: dict label_idx -> group_id.
    Writes out_dir/{basename}.obj and out_dir/{basename}.mtl."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    obj_path = out_dir / f"{basename}.obj"
    mtl_path = out_dir / f"{basename}.mtl"

    face_groups = np.array([label_to_group[int(l)] for l in face_labels])
    group_ids = sorted(group_colors.keys())

    with open(mtl_path, "w") as f:
        for gid in group_ids:
            r, g, b = (group_colors[gid].astype(np.float64) / 255.0)
            f.write(f"newmtl group_{gid}\n")
            f.write(f"Kd {r:.6f} {g:.6f} {b:.6f}\n")
            f.write("Ka 0.0 0.0 0.0\n")
            f.write("Ks 0.0 0.0 0.0\n\n")

    with open(obj_path, "w") as f:
        f.write(f"mtllib {basename}.mtl\n")
        for v in mesh.vertices:
            f.write(f"v {v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
        for n in mesh.vertex_normals:
            f.write(f"vn {n[0]:.6f} {n[1]:.6f} {n[2]:.6f}\n")
        for gid in group_ids:
            f.write(f"usemtl group_{gid}\n")
            for fi in np.where(face_groups == gid)[0]:
                a, b, c = mesh.faces[fi] + 1  # OBJ indices are 1-based
                f.write(f"f {a}//{a} {b}//{b} {c}//{c}\n")

    return obj_path, mtl_path


def zip_export(obj_path, mtl_path, out_zip_path):
    out_zip_path = Path(out_zip_path)
    with zipfile.ZipFile(out_zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(obj_path, arcname=Path(obj_path).name)
        zf.write(mtl_path, arcname=Path(mtl_path).name)
    return out_zip_path
