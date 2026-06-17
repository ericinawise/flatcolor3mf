"""app.py — FastAPI local server + single-page Three.js UI.

One process, one browser tab. Upload a GLB, the full pipeline (render ->
SAM2 segment -> CLIP classify -> multi-view vote -> LAB palette) runs in a
background thread, then the page shows the flat-colored model for
click-to-relabel correction and palette editing before export.

Plain HTTP POST is used for select/relabel/recolor instead of the
WebSocket the original plan specified -- both deliver the same sub-100ms
local round trip; WebSocket adds connection-lifecycle complexity (reconnect
handling, multi-tab state) the single-job-per-process design here doesn't
need.
"""
import io
import struct
import threading
import time
import traceback
import uuid
import zipfile
from pathlib import Path

import numpy as np
from fastapi import FastAPI, File, Form, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, Response, FileResponse
from PIL import Image

from app.render import render_views, validate_face_id_projection, PREPARED_MESH_FILENAME
from app.segment import build_mask_generator, segment_view
from app.classify import Classifier
from app.project import (project_labels, build_face_adjacency_list,
                          flood_select_same_label)
from app.palette import build_palette
from app.bake import write_obj_mtl, zip_export

CHECKPOINT_PATH = "checkpoints/sam2.1_hiera_large.pt"
DATA_ROOT = Path("output/app_jobs")
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"

app = FastAPI()

JOBS = {}
JOBS_LOCK = threading.Lock()

_mask_gen = None
_classifier = None
_model_lock = threading.Lock()


def _get_models():
    """Lazy singleton load -- SAM2 (~1GB) and CLIP ViT-H-14 (~4GB) only get
    loaded once per server process, on first job, not per upload."""
    global _mask_gen, _classifier
    with _model_lock:
        if _mask_gen is None:
            _mask_gen = build_mask_generator(CHECKPOINT_PATH)
        if _classifier is None:
            _classifier = Classifier()
    return _mask_gen, _classifier


class Job:
    def __init__(self, job_id):
        self.id = job_id
        self.status = "pending"
        self.message = ""
        self.error = None
        self.out_dir = DATA_ROOT / job_id
        self.mesh = None
        self.face_group = None          # (n_faces,) current group id per face
        self.group_colors = {}          # group_id -> (3,) uint8
        self.group_labels = {}          # group_id -> list[str] semantic labels merged in
        self.adj_list = None
        self.lock = threading.Lock()    # guards face_group/group_colors mutation


def _run_pipeline(job, glb_path, max_slots):
    try:
        job.status, job.message = "rendering", "Rendering 14 views..."
        mesh, views = render_views(str(glb_path), job.out_dir)
        validate_face_id_projection(mesh, job.out_dir)
        job.mesh = mesh
        job.adj_list = build_face_adjacency_list(mesh)

        mask_gen, classifier = _get_models()

        n_views = len(views)
        view_blobs = []
        for vi in range(n_views):
            job.status = "segmenting"
            job.message = f"Segmenting + classifying view {vi + 1}/{n_views}..."
            color_img = np.array(Image.open(job.out_dir / f"view_{vi:02d}_color.png"))[..., :3]
            masks = segment_view(mask_gen, color_img)
            blobs = []
            for mask in masks:
                if mask.sum() < 500:
                    continue
                label, conf = classifier.classify_blob(color_img, mask)
                if label is None:
                    continue
                blobs.append((mask, label, conf))
            view_blobs.append(blobs)

        job.status, job.message = "voting", "Resolving multi-view vote..."
        face_labels, labels_seen, _ = project_labels(job.mesh, job.out_dir, view_blobs)

        job.status, job.message = "palette", "Computing palette..."
        label_to_group, group_colors = build_palette(
            job.out_dir, face_labels, max_slots=max_slots, n_views=n_views)

        with job.lock:
            job.face_group = np.array([label_to_group[int(l)] for l in face_labels])
            job.group_colors = group_colors
            job.group_labels = {}
            for label_idx, gid in label_to_group.items():
                job.group_labels.setdefault(gid, []).append(labels_seen[label_idx])

        job.status, job.message = "done", "Ready."
    except Exception as e:
        job.status = "error"
        job.error = f"{e}\n{traceback.format_exc()}"
        job.message = str(e)


@app.post("/api/jobs")
async def create_job(file: UploadFile = File(...), max_slots: int = Form(5)):
    job_id = uuid.uuid4().hex[:12]
    job = Job(job_id)
    job.out_dir.mkdir(parents=True, exist_ok=True)
    glb_path = job.out_dir / "input.glb"
    with open(glb_path, "wb") as f:
        f.write(await file.read())

    with JOBS_LOCK:
        JOBS[job_id] = job

    thread = threading.Thread(target=_run_pipeline, args=(job, glb_path, max_slots), daemon=True)
    thread.start()
    return {"job_id": job_id}


def _get_job(job_id):
    with JOBS_LOCK:
        job = JOBS.get(job_id)
    if job is None:
        raise HTTPException(404, "job not found")
    return job


@app.get("/api/jobs/{job_id}/status")
def job_status(job_id: str):
    job = _get_job(job_id)
    return {"status": job.status, "message": job.message, "error": job.error}


@app.get("/api/jobs/{job_id}/geometry")
def job_geometry(job_id: str):
    """Binary payload: [n_faces: uint32][positions: n_faces*9 float32]
    [colors: n_faces*3 uint8]. Un-indexed (3 private vertices per face,
    same technique as the face-ID render) so each face can hold its own
    flat color with no shared-vertex interpolation at label seams. THREE.js
    raycast hit.faceIndex on this non-indexed geometry equals this face
    index directly, since faces are sent in mesh.faces order (not grouped
    by label the way bake.py's OBJ output is)."""
    job = _get_job(job_id)
    if job.status != "done":
        raise HTTPException(409, f"job not ready: {job.status}")

    mesh = job.mesh
    positions = mesh.vertices[mesh.faces].astype(np.float32)  # (n_faces, 3, 3)
    with job.lock:
        face_colors = np.array([job.group_colors[g] for g in job.face_group], dtype=np.uint8)

    buf = io.BytesIO()
    buf.write(struct.pack("<I", len(mesh.faces)))
    buf.write(positions.tobytes())
    buf.write(face_colors.tobytes())
    return Response(content=buf.getvalue(), media_type="application/octet-stream")


@app.get("/api/jobs/{job_id}/palette")
def job_palette(job_id: str):
    job = _get_job(job_id)
    if job.status != "done":
        raise HTTPException(409, f"job not ready: {job.status}")
    with job.lock:
        return {
            "groups": [
                {
                    "group_id": gid,
                    "color": [int(c) for c in job.group_colors[gid]],
                    "labels": job.group_labels.get(gid, []),
                }
                for gid in sorted(job.group_colors)
            ]
        }


@app.post("/api/jobs/{job_id}/select")
def job_select(job_id: str, body: dict):
    """Click-to-relabel step 1: flood-select every face connected to the
    clicked face that shares its CURRENT group -- one click selects a whole
    mislabeled region in 3D, regardless of how many of the 14 views it
    appeared in."""
    job = _get_job(job_id)
    face_index = int(body["face_index"])
    with job.lock:
        selected = flood_select_same_label(job.adj_list, job.face_group, face_index)
        group_id = int(job.face_group[face_index])
    return {"face_indices": sorted(int(f) for f in selected), "group_id": group_id}


@app.post("/api/jobs/{job_id}/relabel")
def job_relabel(job_id: str, body: dict):
    """Click-to-relabel step 2: reassign the selected faces to a different
    existing group."""
    job = _get_job(job_id)
    face_indices = np.array(body["face_indices"], dtype=np.int64)
    target_group = int(body["target_group_id"])
    with job.lock:
        if target_group not in job.group_colors:
            raise HTTPException(400, "unknown target group")
        job.face_group[face_indices] = target_group
        color = [int(c) for c in job.group_colors[target_group]]
    return {"color": color}


@app.post("/api/jobs/{job_id}/recolor")
def job_recolor(job_id: str, body: dict):
    """Palette editor: override a group's flat color directly."""
    job = _get_job(job_id)
    group_id = int(body["group_id"])
    color = np.array(body["color"], dtype=np.uint8)
    with job.lock:
        if group_id not in job.group_colors:
            raise HTTPException(400, "unknown group")
        job.group_colors[group_id] = color
    return {"ok": True}


@app.get("/api/jobs/{job_id}/export")
def job_export(job_id: str):
    job = _get_job(job_id)
    if job.status != "done":
        raise HTTPException(409, f"job not ready: {job.status}")
    with job.lock:
        face_group = job.face_group.copy()
        group_colors = {gid: c.copy() for gid, c in job.group_colors.items()}
    label_to_group = {gid: gid for gid in group_colors}  # face_group already holds final group ids
    obj_path, mtl_path = write_obj_mtl(job.mesh, face_group, group_colors, label_to_group, job.out_dir)
    zip_path = zip_export(obj_path, mtl_path, job.out_dir / "export.zip")
    return FileResponse(zip_path, filename="model.zip", media_type="application/zip")


@app.get("/", response_class=HTMLResponse)
def index():
    return (STATIC_DIR / "index.html").read_text(encoding="utf-8")


if __name__ == "__main__":
    import uvicorn
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    uvicorn.run(app, host="127.0.0.1", port=8000)
