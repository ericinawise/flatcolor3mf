import json
import sys
from pathlib import Path

import numpy as np
import trimesh

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import look_at_pose, compute_camera_for_view, VIEW_DIRS

out_dir = Path(sys.argv[1])
with open(out_dir / "cameras.json") as f:
    cam_data = json.load(f)

centroid = np.array(cam_data["centroid"])
radius = cam_data["radius"]

for vi in [0, 6, 7, 8]:
    view = cam_data["views"][vi]
    pose = np.array(view["pose"])
    xmag, ymag = view["xmag"], view["ymag"]
    view_inv = np.linalg.inv(pose)

    cam_space = view_inv @ np.append(centroid, 1.0)
    ndc_x = cam_space[0] / xmag
    ndc_y = cam_space[1] / ymag
    w = h = cam_data["resolution"]
    px = int((ndc_x * 0.5 + 0.5) * w)
    py = int((1.0 - (ndc_y * 0.5 + 0.5)) * h)
    print(f"view {vi}: cam_space={cam_space[:3]}, ndc=({ndc_x:.3f},{ndc_y:.3f}), px,py=({px},{py})")

    fid_img = np.load(out_dir / f"view_{vi:02d}_faceid.npy")
    print(f"  faceid at exact center pixel (512,512): {fid_img[512,512]}")
    print(f"  faceid at predicted px,py: {fid_img[min(py,1023),min(px,1023)]}")
