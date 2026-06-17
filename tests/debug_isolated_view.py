import sys
from pathlib import Path

import numpy as np
import pyrender
import trimesh
from pyrender.constants import RenderFlags

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import (load_and_prepare_mesh, build_face_id_scene,
                         compute_camera_for_view, VIEW_DIRS,
                         decode_face_id_image, RESOLUTION,
                         _point_in_triangle_2d)

glb_path = r"C:\Users\Eric Wise\Downloads\PrincessPeach_Charming_princess_figure_with_pink_details_Prism_31_368c2fe0.glb"
mesh = load_and_prepare_mesh(glb_path)
centroid = mesh.bounding_sphere.primitive.center
radius = mesh.bounding_sphere.primitive.radius

view_dir = VIEW_DIRS[6]
pose, xmag, ymag, znear, zfar = compute_camera_for_view(centroid, radius, view_dir)
cam = pyrender.OrthographicCamera(xmag=xmag, ymag=ymag, znear=znear, zfar=zfar)

# Fresh renderer, fresh scene, ONLY this one view -- nothing shared, nothing reused.
renderer = pyrender.OffscreenRenderer(RESOLUTION, RESOLUTION)
scene = build_face_id_scene(mesh)
scene.add(cam, pose=pose)
flags = RenderFlags.OFFSCREEN | RenderFlags.FLAT | RenderFlags.SKIP_CULL_FACES
fid_img, _ = renderer.render(scene, flags=flags)
decoded_img = decode_face_id_image(fid_img)
renderer.delete()

px, py = 451, 100
decoded = int(decoded_img[py, px])
print("isolated decode at (451,100):", decoded)

view_inv = np.linalg.inv(pose)
tri_world = mesh.vertices[mesh.faces[decoded]]
tri_h = np.hstack([tri_world, np.ones((3, 1))])
cam_pts = (view_inv @ tri_h.T).T
w = h = RESOLUTION
tri_px = np.stack([
    (cam_pts[:, 0] / xmag * 0.5 + 0.5) * w,
    (1.0 - (cam_pts[:, 1] / ymag * 0.5 + 0.5)) * h,
], axis=1)
print("projected pixel coords of decoded face:\n", tri_px)
inside, margin = _point_in_triangle_2d(np.array([px+0.5, py+0.5]), tri_px)
print("inside:", inside, "margin:", margin)
