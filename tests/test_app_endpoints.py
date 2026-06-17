"""Exercise app.py's endpoints against an already-computed job (the real
princess_real_run2 result), without re-running the ~40min SAM2+CLIP pipeline.
"""
import sys
import struct
import threading
import time
from pathlib import Path

import numpy as np
import trimesh
import uvicorn
import httpx

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.render import PREPARED_MESH_FILENAME
from app.project import build_face_adjacency_list
import app.app as appmod

RENDER_DIR = Path("output/renders/princess_real_run2")


def reconstruct_face_group_and_colors(mesh, obj_path, mtl_path):
    mtl_colors = {}
    name = None
    for line in open(mtl_path):
        if line.startswith("newmtl"):
            name = line.split()[1]
        elif line.startswith("Kd") and name:
            r, g, b = map(float, line.split()[1:4])
            mtl_colors[name] = (np.array([r, g, b]) * 255).astype(np.uint8)

    face_triple_to_index = {tuple(f): i for i, f in enumerate(mesh.faces)}
    face_group = np.zeros(len(mesh.faces), dtype=np.int64)
    group_colors = {}
    group_name_to_id = {}
    current = None
    for line in open(obj_path):
        if line.startswith("usemtl"):
            current = line.split()[1]
            if current not in group_name_to_id:
                gid = len(group_name_to_id)
                group_name_to_id[current] = gid
                group_colors[gid] = mtl_colors[current]
        elif line.startswith("f "):
            parts = line.split()[1:]
            triple = tuple(int(p.split("//")[0]) - 1 for p in parts)
            idx = face_triple_to_index[triple]
            face_group[idx] = group_name_to_id[current]
    return face_group, group_colors


def main():
    mesh = trimesh.load(RENDER_DIR / PREPARED_MESH_FILENAME, force='mesh')
    face_group, group_colors = reconstruct_face_group_and_colors(
        mesh, RENDER_DIR / "model.obj", RENDER_DIR / "model.mtl")
    print(f"mesh faces: {len(mesh.faces)}, groups: {list(group_colors.keys())}")

    job = appmod.Job("testjob")
    job.out_dir = RENDER_DIR
    job.mesh = mesh
    job.face_group = face_group
    job.group_colors = group_colors
    job.group_labels = {gid: [f"group{gid}"] for gid in group_colors}
    job.adj_list = build_face_adjacency_list(mesh)
    job.status = "done"
    job.message = "Ready."
    with appmod.JOBS_LOCK:
        appmod.JOBS["testjob"] = job

    config = uvicorn.Config(appmod.app, host="127.0.0.1", port=8123, log_level="warning")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    time.sleep(2)

    base = "http://127.0.0.1:8123"
    with httpx.Client() as client:
        r = client.get(f"{base}/")
        print("GET / ->", r.status_code, len(r.text), "bytes")
        assert r.status_code == 200

        r = client.get(f"{base}/api/jobs/testjob/status")
        print("status:", r.json())

        r = client.get(f"{base}/api/jobs/testjob/geometry")
        print("geometry bytes:", len(r.content))
        n_faces = struct.unpack("<I", r.content[:4])[0]
        expected = 4 + n_faces * 9 * 4 + n_faces * 3
        print(f"n_faces from header: {n_faces}, expected size: {expected}, actual: {len(r.content)}")
        assert len(r.content) == expected

        r = client.get(f"{base}/api/jobs/testjob/palette")
        palette = r.json()
        print("palette groups:", len(palette["groups"]))
        for g in palette["groups"][:3]:
            print(" ", g)

        # pick a face and test select -> relabel -> recolor -> export
        test_face = 12345
        r = client.post(f"{base}/api/jobs/testjob/select", json={"face_index": test_face})
        sel = r.json()
        print(f"select on face {test_face}: {len(sel['face_indices'])} faces, group {sel['group_id']}")
        assert test_face in sel["face_indices"]

        other_group = next(g for g in group_colors if g != sel["group_id"])
        r = client.post(f"{base}/api/jobs/testjob/relabel",
                         json={"face_indices": sel["face_indices"], "target_group_id": other_group})
        print("relabel ->", r.json())
        assert job.face_group[test_face] == other_group

        r = client.post(f"{base}/api/jobs/testjob/recolor",
                         json={"group_id": other_group, "color": [10, 20, 30]})
        print("recolor ->", r.status_code, r.json())
        assert list(job.group_colors[other_group]) == [10, 20, 30]

        r = client.get(f"{base}/api/jobs/testjob/export")
        print("export ->", r.status_code, len(r.content), "bytes, content-type:", r.headers.get("content-type"))
        assert r.status_code == 200
        assert len(r.content) > 1000

    print("ALL ENDPOINT CHECKS PASSED")
    server.should_exit = True


if __name__ == "__main__":
    main()
