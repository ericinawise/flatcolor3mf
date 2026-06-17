"""project.py — multi-view weighted vote + BFS neighbor-fill.

Input: per view, a list of (pixel mask, label) blobs (segment.py + classify.py's
output). Output: exactly one label per mesh face.
"""
import json
from collections import deque
from pathlib import Path

import numpy as np

PERP_EXPONENT = 2


def compute_face_votes(mesh, render_dir, view_blobs):
    """view_blobs: list (len = n_views) of lists of (mask, label, confidence)
    tuples, mask is an (H,W) bool array aligned with that view's face-ID
    render, confidence is classify.py's cosine similarity in [0,1] (pass 1.0
    if not using a classifier that reports one, e.g. the fake-label tests).

    Returns (weights, labels_seen, best_single_view_label):
      weights: (n_faces, n_labels) accumulated weighted votes, weight =
        perpendicularity^PERP_EXPONENT * confidence. Confidence weighting
        was added after seeing real SAM2+CLIP output: SAM2 commonly
        over-segments a smooth surface into many small adjacent patches
        (subtle shading/pattern variation is enough to trigger a mask
        boundary), and CLIP's classification of small, texture-poor crops
        is the least reliable case for it -- weighting by confidence lets a
        few marginal small-patch misclassifications get outvoted by more
        confident votes covering the same faces from other views, rather
        than counting a confident vote and an unconfident one equally.
      labels_seen: list of label strings, index-aligned with weights' columns
      best_single_view_label: (n_faces,) the label from whichever single view
        gave that face its highest individual weight, used only to break
        ties in resolve_labels.
    """
    render_dir = Path(render_dir)
    with open(render_dir / "cameras.json") as f:
        cam_data = json.load(f)

    n_faces = len(mesh.faces)
    labels_seen = sorted({label for blobs in view_blobs for _, label, _ in blobs})
    label_idx = {label: i for i, label in enumerate(labels_seen)}
    weights = np.zeros((n_faces, len(labels_seen)), dtype=np.float64)

    best_single_view_perp = np.full(n_faces, -1.0)
    best_single_view_label = np.full(n_faces, -1, dtype=np.int64)

    for vi, blobs in enumerate(view_blobs):
        view = cam_data["views"][vi]
        view_dir = np.array(view["view_dir"])
        face_idx_img = np.load(render_dir / f"view_{vi:02d}_faceid.npy")

        perp = np.clip(mesh.face_normals @ (-view_dir), 0, None) ** PERP_EXPONENT

        for mask, label, confidence in blobs:
            li = label_idx[label]
            covered = np.unique(face_idx_img[mask])
            covered = covered[covered >= 0]
            if len(covered) == 0:
                continue
            w = perp[covered] * confidence
            weights[covered, li] += w

            better = w > best_single_view_perp[covered]
            idxs = covered[better]
            best_single_view_perp[idxs] = w[better]
            best_single_view_label[idxs] = li

    return weights, labels_seen, best_single_view_label


def resolve_labels(weights, best_single_view_label):
    """Per face: highest accumulated weight wins. Exact ties fall back to
    the single-view-highest-perpendicularity label. Faces with zero votes,
    or ties that single-view tie-breaking can't resolve, are left as -1 for
    bfs_fill to handle."""
    n_faces = weights.shape[0]
    result = np.full(n_faces, -1, dtype=np.int64)

    has_votes = weights.sum(axis=1) > 0
    max_w = weights.max(axis=1)
    is_tied = (np.isclose(weights, max_w[:, None]) & (weights > 0)).sum(axis=1) > 1

    clean = has_votes & ~is_tied
    result[clean] = weights[clean].argmax(axis=1)

    tied = np.where(has_votes & is_tied)[0]
    result[tied] = best_single_view_label[tied]
    return result


def build_face_adjacency_list(mesh):
    """Precompute once per loaded mesh and reuse -- both bfs_fill and the
    interactive click-to-relabel flood-select need it, and rebuilding it
    per click would blow the "sub-100ms" relabel budget on a 300k-face mesh."""
    n_faces = len(mesh.faces)
    adj_list = [[] for _ in range(n_faces)]
    for a, b in mesh.face_adjacency:
        adj_list[a].append(b)
        adj_list[b].append(a)
    return adj_list


def bfs_fill(mesh, face_labels, adj_list=None):
    """Flood unlabeled faces (-1) outward from labeled ones over the mesh's
    face-adjacency graph. NOT a KD-tree on centroids — Euclidean nearest
    can jump across a small gap between surfaces that are far apart on the
    mesh; BFS only ever crosses a real shared edge."""
    face_labels = face_labels.copy()
    if adj_list is None:
        adj_list = build_face_adjacency_list(mesh)

    visited = face_labels >= 0
    queue = deque(np.where(visited)[0].tolist())
    while queue:
        f = queue.popleft()
        for nb in adj_list[f]:
            if not visited[nb]:
                face_labels[nb] = face_labels[f]
                visited[nb] = True
                queue.append(nb)
    return face_labels, bool(visited.all())


def flood_select_same_label(adj_list, face_labels, start_face):
    """Click-to-relabel's selection step: starting from the clicked face,
    flood-select every face reachable through faces sharing its CURRENT
    label, without crossing into a differently-labeled face. One click
    selects a whole mislabeled region in 3D regardless of how many of the
    14 2D views it happened to appear in -- the reason this is click-once
    in 3D rather than fix-per-view."""
    target_label = face_labels[start_face]
    visited = {int(start_face)}
    queue = deque([int(start_face)])
    while queue:
        f = queue.popleft()
        for nb in adj_list[f]:
            if nb not in visited and face_labels[nb] == target_label:
                visited.add(nb)
                queue.append(nb)
    return visited


def project_labels(mesh, render_dir, view_blobs):
    """End to end: blobs-per-view -> one label index per face.
    Returns (face_labels, labels_seen, fully_labeled)."""
    weights, labels_seen, best_single = compute_face_votes(mesh, render_dir, view_blobs)
    result = resolve_labels(weights, best_single)
    result, fully_labeled = bfs_fill(mesh, result)

    if not fully_labeled:
        # Whole connected components that never got a single vote in any
        # view -- BFS has no seed to flood from, since it only ever
        # crosses a real shared edge. Confirmed on the real test asset:
        # non-watertight AI-generated meshes can have hundreds of tiny
        # disconnected fragments (debris from generation), some entirely
        # enclosed by other geometry and never visible in any of the 14
        # views. They're invisible from outside by definition, so their
        # color genuinely doesn't matter -- fall back to the overall most
        # common label so every face still gets a valid, exportable one.
        unlabeled = result == -1
        fallback = int(np.bincount(result[~unlabeled]).argmax())
        result[unlabeled] = fallback
        fully_labeled = True

    return result, labels_seen, fully_labeled
