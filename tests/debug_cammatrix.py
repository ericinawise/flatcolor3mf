import sys
from pathlib import Path

import numpy as np
import trimesh
import pyrender
from pyrender.constants import RenderFlags

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import (VIEW_DIRS, compute_camera_for_view, build_color_scene,
                         build_face_id_scene, RESOLUTION)

glb_path = r"C:\Users\Eric Wise\Downloads\PrincessPeach_Charming_princess_figure_with_pink_details_Prism_31_368c2fe0.glb"
mesh = trimesh.load(glb_path, force='mesh')
centroid = mesh.bounding_sphere.primitive.center
radius = mesh.bounding_sphere.primitive.radius

renderer = pyrender.OffscreenRenderer(RESOLUTION, RESOLUTION)
face_id_scene = build_face_id_scene(mesh)

flags_faceid = RenderFlags.OFFSCREEN | RenderFlags.FLAT | RenderFlags.SKIP_CULL_FACES

# Replicate render_views' loop, exactly, up to view 8, checking main_camera_node each time.
for i, view_dir in enumerate(VIEW_DIRS):
    pose, xmag, ymag, znear, zfar = compute_camera_for_view(centroid, radius, view_dir)
    cam = pyrender.OrthographicCamera(xmag=xmag, ymag=ymag, znear=znear, zfar=zfar)
    node = face_id_scene.add(cam, pose=pose)
    print(f"view {i}: main_camera_node is node? {face_id_scene.main_camera_node is node}")
    if i == 8:
        fid_img, _ = renderer.render(face_id_scene, flags=flags_faceid)
        V, P = renderer._renderer._get_camera_matrices(face_id_scene)
        print("expected pose:\n", pose)
        print("expected inv(pose) [V]:\n", np.linalg.inv(pose))
        print("actual V from renderer:\n", V)
        print("V matches expected inv(pose)?", np.allclose(V, np.linalg.inv(pose)))
        print("xmag,ymag used:", xmag, ymag)
        print("actual P from renderer:\n", P)
        from app.render import decode_face_id_image
        decoded_img = decode_face_id_image(fid_img)
        print("decoded at (543,159):", decoded_img[159, 543])
    face_id_scene.remove_node(node)

renderer.delete()
