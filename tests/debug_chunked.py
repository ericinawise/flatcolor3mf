import sys
from pathlib import Path

import numpy as np
import pyrender
import trimesh
from pyrender.constants import RenderFlags
from OpenGL.GL import glDisable, GL_DITHER

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import (load_and_prepare_mesh, compute_camera_for_view,
                         VIEW_DIRS, RESOLUTION, encode_face_id_colors,
                         decode_face_id_image, _point_in_triangle_2d)

glb_path = r"C:\Users\Eric Wise\Downloads\PrincessPeach_Charming_princess_figure_with_pink_details_Prism_31_368c2fe0.glb"
mesh = load_and_prepare_mesh(glb_path)
centroid = mesh.bounding_sphere.primitive.center
radius = mesh.bounding_sphere.primitive.radius
n_faces = len(mesh.faces)
print("n_faces:", n_faces)

colors_all = encode_face_id_colors(n_faces)

CHUNK = 20000
scene = pyrender.Scene(bg_color=[0, 0, 0, 0], ambient_light=[0, 0, 0])
for start in range(0, n_faces, CHUNK):
    end = min(start + CHUNK, n_faces)
    sub_faces = mesh.faces[start:end]
    sub_verts = mesh.vertices[sub_faces].reshape(-1, 3)
    sub_normals = np.repeat(mesh.face_normals[start:end], 3, axis=0)
    sub_colors = np.repeat(colors_all[start:end], 3, axis=0)
    prim = pyrender.Primitive(
        positions=sub_verts, normals=sub_normals, color_0=sub_colors,
        indices=None, mode=pyrender.constants.GLTF.TRIANGLES,
    )
    scene.add(pyrender.Mesh(primitives=[prim]))
print("n chunks:", len(scene.mesh_nodes))

view_dir = VIEW_DIRS[6]
pose, xmag, ymag, znear, zfar = compute_camera_for_view(centroid, radius, view_dir)
cam = pyrender.OrthographicCamera(xmag=xmag, ymag=ymag, znear=znear, zfar=zfar)
scene.add(cam, pose=pose)

renderer = pyrender.OffscreenRenderer(RESOLUTION, RESOLUTION)
renderer._platform.make_current()
glDisable(GL_DITHER)
flags = RenderFlags.OFFSCREEN | RenderFlags.FLAT | RenderFlags.SKIP_CULL_FACES
fid_img, _ = renderer.render(scene, flags=flags)
renderer.delete()
decoded_img = decode_face_id_image(fid_img)

px, py = 451, 100
decoded = int(decoded_img[py, px])
print(f"chunked decode at ({px},{py}):", decoded)

view_inv = np.linalg.inv(pose)
w = h = RESOLUTION
verts_h = np.hstack([mesh.vertices, np.ones((len(mesh.vertices), 1))])
cam_pts = (view_inv @ verts_h.T).T
px_all = (cam_pts[:, 0] / xmag * 0.5 + 0.5) * w
py_all = (1.0 - (cam_pts[:, 1] / ymag * 0.5 + 0.5)) * h
tri_px = px_all[mesh.faces[decoded]]
tri_py = py_all[mesh.faces[decoded]]
tri2d = np.stack([tri_px, tri_py], axis=1)
inside, margin = _point_in_triangle_2d(np.array([px+0.5, py+0.5]), tri2d)
print("inside:", inside, "margin:", margin)

# full random sample check, same style as validate_face_id_projection
rng = np.random.default_rng(0)
fg_py, fg_px = np.where(decoded_img >= 0)
pick = rng.choice(len(fg_py), size=60, replace=False)
fails = 0
for k in pick:
    py_, px_ = int(fg_py[k]), int(fg_px[k])
    decoded_ = int(decoded_img[py_, px_])
    tri_px_ = px_all[mesh.faces[decoded_]]
    tri_py_ = py_all[mesh.faces[decoded_]]
    tri2d_ = np.stack([tri_px_, tri_py_], axis=1)
    inside_, margin_ = _point_in_triangle_2d(np.array([px_+0.5, py_+0.5]), tri2d_)
    if not inside_:
        fails += 1
        print(f"  FAIL ({px_},{py_}) decoded={decoded_} margin={margin_:.2f}")
print(f"{60-fails}/60 passed")
