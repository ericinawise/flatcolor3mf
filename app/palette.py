"""palette.py — per-label flat color (LAB median) + auto-merge over slot budget.

Color = per-channel median in CIE LAB space, not hue. Hue is circular (0
and 360 degrees are both red); a region whose pixel hues straddle that seam
can median to the OPPOSITE hue. LAB's L/a/b axes are Cartesian, so that
wraparound bug can't happen, and the median still rejects shadow/highlight
outliers the same way a hue-median was meant to.
"""
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

_M_RGB_TO_XYZ = np.array([
    [0.4124564, 0.3575761, 0.1804375],
    [0.2126729, 0.7151522, 0.0721750],
    [0.0193339, 0.1191920, 0.9503041],
])
_M_XYZ_TO_RGB = np.array([
    [3.2404542, -1.5371385, -0.4985314],
    [-0.9692660, 1.8760108, 0.0415560],
    [0.0556434, -0.2040259, 1.0572252],
])
_WHITE = np.array([0.95047, 1.0, 1.08883])
_EPS = 216 / 24389
_KAPPA = 24389 / 27


def rgb_to_lab(rgb):
    rgb = np.asarray(rgb, dtype=np.float64) / 255.0
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    xyz = lin @ _M_RGB_TO_XYZ.T
    xyz_n = xyz / _WHITE
    f = np.where(xyz_n > _EPS, np.cbrt(xyz_n), (_KAPPA * xyz_n + 16) / 116)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return np.stack([L, a, b], axis=-1)


def lab_to_rgb(lab):
    lab = np.asarray(lab, dtype=np.float64)
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    fy = (L + 16) / 116
    fx = fy + a / 500
    fz = fy - b / 200

    def finv(t):
        return np.where(t ** 3 > _EPS, t ** 3, (116 * t - 16) / _KAPPA)

    xyz = np.stack([finv(fx), finv(fy), finv(fz)], axis=-1) * _WHITE
    lin = xyz @ _M_XYZ_TO_RGB.T
    lin = np.clip(lin, 0, 1)
    srgb = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)
    return np.clip(srgb * 255, 0, 255).astype(np.uint8)


def collect_label_pixel_colors(render_dir, face_labels, n_views=14):
    """For each label index present in face_labels, gather every pixel's
    RGB (across all views) whose face-ID pixel maps to a face with that
    label. Returns dict: label_idx -> (n_pixels, 3) uint8 array."""
    render_dir = Path(render_dir)
    pixel_colors = defaultdict(list)
    for vi in range(n_views):
        color_img = np.array(Image.open(render_dir / f"view_{vi:02d}_color.png"))[..., :3]
        fid_img = np.load(render_dir / f"view_{vi:02d}_faceid.npy")
        fg = fid_img >= 0
        if not fg.any():
            continue
        faces = fid_img[fg]
        labels_per_pixel = face_labels[faces]
        colors_per_pixel = color_img[fg]
        for li in np.unique(labels_per_pixel):
            pixel_colors[int(li)].append(colors_per_pixel[labels_per_pixel == li])
    return {li: np.concatenate(v, axis=0) for li, v in pixel_colors.items()}


def lab_median_color(pixels_rgb):
    lab = rgb_to_lab(pixels_rgb)
    median_lab = np.median(lab, axis=0)
    return lab_to_rgb(median_lab[None, :])[0]


def auto_merge_to_slot_budget(pixel_colors_by_label, max_slots):
    """pixel_colors_by_label: dict label_idx -> (n,3) uint8 pixel array.
    Repeatedly merges the two groups whose LAB-median colors are closest
    until at most max_slots groups remain. Each merge recomputes the LAB
    median from the POOLED pixels of both merged groups, not by averaging
    the two groups' pre-computed medians -- averaging two medians is a
    biased approximation (skews toward whichever group has more spread)
    and throws away information the pooled recompute keeps for free.

    Returns: (label_to_group: dict label_idx -> group_id,
              group_colors: dict group_id -> (3,) uint8 RGB)
    """
    groups = {li: {li} for li in pixel_colors_by_label}
    pools = {li: pixels for li, pixels in pixel_colors_by_label.items()}
    colors = {li: lab_median_color(pixels) for li, pixels in pools.items()}

    while len(groups) > max_slots:
        ids = list(groups.keys())
        best_pair, best_dist = None, np.inf
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a, b = ids[i], ids[j]
                dist = np.linalg.norm(
                    rgb_to_lab(colors[a].reshape(1, 3))[0]
                    - rgb_to_lab(colors[b].reshape(1, 3))[0]
                )
                if dist < best_dist:
                    best_dist, best_pair = dist, (a, b)

        a, b = best_pair
        groups[a] |= groups[b]
        pools[a] = np.concatenate([pools[a], pools[b]], axis=0)
        colors[a] = lab_median_color(pools[a])
        del groups[b], pools[b], colors[b]

    label_to_group = {}
    for group_id, members in groups.items():
        for label_idx in members:
            label_to_group[label_idx] = group_id
    return label_to_group, colors


def build_palette(render_dir, face_labels, max_slots=5, n_views=14):
    """End to end: face_labels (n_faces,) int array -> palette assignment.
    Returns (label_to_group, group_colors) -- group_colors maps group_id
    (one of the original label indices, chosen as the merge survivor) to
    its flat (3,) uint8 RGB color."""
    pixel_colors = collect_label_pixel_colors(render_dir, face_labels, n_views)
    return auto_merge_to_slot_budget(pixel_colors, max_slots)
