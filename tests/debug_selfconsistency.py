import sys
from pathlib import Path

import numpy as np
import pyrender
import trimesh
from pyrender.constants import RenderFlags

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import (load_and_prepare_mesh, build_color_scene,
                         build_face_id_scene, compute_camera_for_view,
                         VIEW_DIRS, RESOLUTION, decode_face_id_image)

glb_path = r"C:\Users\Eric Wise\Downloads\PrincessPeach_Charming_princess_figure_with_pink_details_Prism_31_368c2fe0.glb"
mesh = load_and_prepare_mesh(glb_path)
centroid = mesh.bounding_sphere.primitive.center
radius = mesh.bounding_sphere.primitive.radius

view_dir = VIEW_DIRS[6]
pose, xmag, ymag, znear, zfar = compute_camera_for_view(centroid, radius, view_dir)
cam = pyrender.OrthographicCamera(xmag=xmag, ymag=ymag, znear=znear, zfar=zfar)

renderer = pyrender.OffscreenRenderer(RESOLUTION, RESOLUTION)
color_scene = build_color_scene(mesh)
fid_scene = build_face_id_scene(mesh)

flags_color = RenderFlags.OFFSCREEN | RenderFlags.FLAT | RenderFlags.RGBA | RenderFlags.SKIP_CULL_FACES
flags_fid = RenderFlags.OFFSCREEN | RenderFlags.FLAT | RenderFlags.SKIP_CULL_FACES

node = color_scene.add(cam, pose=pose)
color_img, depth_color = renderer.render(color_scene, flags=flags_color)
color_scene.remove_node(node)

node = fid_scene.add(cam, pose=pose)
fid_img, depth_fid = renderer.render(fid_scene, flags=flags_fid)
fid_scene.remove_node(node)
renderer.delete()

decoded_img = decode_face_id_image(fid_img)
px, py = 451, 100
print("color pixel RGBA at (451,100):", color_img[py, px])
print("face-id decoded at (451,100):", decoded_img[py, px])
print("raw depth_color buffer value:", depth_color[py, px])
print("raw depth_fid buffer value:", depth_fid[py, px])
print("depth values equal between passes?", depth_color[py, px] == depth_fid[py, px])

# also compare a neighborhood to see if depth maps agree generally
diff = np.abs(depth_color.astype(np.float64) - depth_fid.astype(np.float64))
print("max abs depth diff over whole image:", diff.max())
print("num pixels with depth mismatch > 1e-5:", (diff > 1e-5).sum(), "out of", diff.size)
