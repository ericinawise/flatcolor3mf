import sys
from pathlib import Path

import numpy as np
import pyrender
import trimesh
from pyrender.constants import RenderFlags

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import (load_and_prepare_mesh, build_face_id_scene,
                         compute_camera_for_view, VIEW_DIRS, RESOLUTION,
                         encode_face_id_colors)

glb_path = r"C:\Users\Eric Wise\Downloads\PrincessPeach_Charming_princess_figure_with_pink_details_Prism_31_368c2fe0.glb"
mesh = load_and_prepare_mesh(glb_path)
centroid = mesh.bounding_sphere.primitive.center
radius = mesh.bounding_sphere.primitive.radius

view_dir = VIEW_DIRS[6]
pose, xmag, ymag, znear, zfar = compute_camera_for_view(centroid, radius, view_dir)
cam = pyrender.OrthographicCamera(xmag=xmag, ymag=ymag, znear=znear, zfar=zfar)

renderer = pyrender.OffscreenRenderer(RESOLUTION, RESOLUTION)
scene = build_face_id_scene(mesh)
scene.add(cam, pose=pose)
flags = RenderFlags.OFFSCREEN | RenderFlags.FLAT | RenderFlags.SKIP_CULL_FACES
fid_img, depth_img = renderer.render(scene, flags=flags)
renderer.delete()

py, px = 100, 451
raw_rgb = fid_img[py, px]
print("raw RGB at (py=100,px=451):", raw_rgb)
r, g, b = int(raw_rgb[0]), int(raw_rgb[1]), int(raw_rgb[2])
manual_decode = (r + g*256 + b*65536) - 1
print("manual decode:", manual_decode)
print("depth value at that pixel:", depth_img[py, px])

# now check what colors faces 145419, 183893, 145968 actually encode to
colors = encode_face_id_colors(len(mesh.faces))
for fi in [145419, 183893, 145968]:
    print(f"face {fi} encoded color: {colors[fi]}")

# also check depth at the two legit-covering faces' approx world position vs decoded depth
# convert depth (linear distance from camera per pyrender convention) sanity check
print("min/max depth in image (excluding 0):", depth_img[depth_img>0].min(), depth_img.max())
