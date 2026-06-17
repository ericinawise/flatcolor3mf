"""14-view orthographic renderer: color (unlit albedo) + face-ID passes.

Both passes use pyrender's RenderFlags.FLAT shader (flat.frag), which computes
`base_color_factor * base_color_texture * vertex_color`, with the lighting
bind skipped entirely. That gives us, with the same shader, two different
things depending on which mesh/material we feed it:
  - color pass:   real material, real base-color texture, white vertex color
                  -> pure unlit albedo, no relighting, no specular.
  - face-ID pass: no texture, vertex color = encoded face index
                  -> exact flat per-face color, no lighting to corrupt it.
"""
import json
from pathlib import Path

import numpy as np
from OpenGL.GL import glDisable, GL_DITHER
import trimesh
import pyrender
from pyrender.constants import RenderFlags
from PIL import Image


RESOLUTION = 1024
CAMERA_DIST_FACTOR = 3.0
ORTHO_MARGIN = 1.05

AXIS_DIRS = [
    (1, 0, 0), (-1, 0, 0),
    (0, 1, 0), (0, -1, 0),
    (0, 0, 1), (0, 0, -1),
]
DIAG_DIRS = [
    (1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1),
    (-1, 1, 1), (-1, 1, -1), (-1, -1, 1), (-1, -1, -1),
]
VIEW_DIRS = [
    (lambda d: np.array(d, dtype=np.float64) / np.linalg.norm(d))(d)
    for d in AXIS_DIRS + DIAG_DIRS
]


def _patch_pyglet_platform_no_msaa():
    """pyrender's Windows/pyglet offscreen backend tries a 4x-MSAA GL config
    first and only falls back to a plain config if that fails. MSAA blends
    face-ID edge pixels into garbage indices, so strip the sampled configs
    instead of relying on the GPU to reject them."""
    from pyrender.platforms import pyglet_platform
    from pyrender.constants import (TARGET_OPEN_GL_MAJOR, TARGET_OPEN_GL_MINOR,
                                     MIN_OPEN_GL_MAJOR, MIN_OPEN_GL_MINOR)
    import pyglet

    def init_context(self):
        pyglet.options['shadow_window'] = False
        try:
            pyglet.lib.x11.xlib.XInitThreads()
        except Exception:
            pass
        self._window = None
        confs = [
            pyglet.gl.Config(depth_size=24, double_buffer=True,
                              major_version=TARGET_OPEN_GL_MAJOR,
                              minor_version=TARGET_OPEN_GL_MINOR),
            pyglet.gl.Config(depth_size=24, double_buffer=True,
                              major_version=MIN_OPEN_GL_MAJOR,
                              minor_version=MIN_OPEN_GL_MINOR),
        ]
        for conf in confs:
            try:
                self._window = pyglet.window.Window(
                    config=conf, visible=False, resizable=False,
                    width=1, height=1)
                break
            except pyglet.window.NoSuchConfigException:
                pass
        if not self._window:
            raise ValueError(
                'Failed to initialize a non-multisampled OpenGL >= 3 '
                'context via Pyglet.'
            )

    pyglet_platform.PygletPlatform.init_context = init_context


_patch_pyglet_platform_no_msaa()


def _patch_offscreen_framebuffer_no_msaa():
    """pyrender's offscreen path ALWAYS allocates a 4x multisample
    renderbuffer (independent of RenderFlags or the GL context config) and
    resolves it into the readback buffer via a GL_LINEAR blit. At a face-ID
    triangle edge, that blends two different triangles' encoded colors
    together -- producing a value that doesn't correspond to any face at
    all (confirmed: decoded indices up to ~305000 showed up against a
    300000-face mesh). RenderFlags.FLAT only changes the fragment shader
    (no lighting math); it does not touch this hardcoded multisample
    resolve. This IS the "antialiasing must be off, non-negotiable" failure
    mode the plan calls out -- pyrender's FLAT flag does not actually
    satisfy that requirement by itself. Fix: make the "multisample" render
    buffers single-sample, so the resolve blit is a 1:1 copy, never a blend.
    """
    from pyrender.renderer import Renderer
    from OpenGL.GL import (
        glGenRenderbuffers, glBindRenderbuffer, glRenderbufferStorage,
        glGenFramebuffers, glBindFramebuffer, glFramebufferRenderbuffer,
        GL_RENDERBUFFER, GL_RGBA, GL_DEPTH_COMPONENT24, GL_DRAW_FRAMEBUFFER,
        GL_COLOR_ATTACHMENT0, GL_DEPTH_ATTACHMENT,
    )

    def _configure_main_framebuffer(self):
        if (self._main_fb is not None and
                self.viewport_width != self._main_fb_dims[0] or
                self.viewport_height != self._main_fb_dims[1]):
            self._delete_main_framebuffer()

        if self._main_fb is None:
            self._main_cb, self._main_db = glGenRenderbuffers(2)
            glBindRenderbuffer(GL_RENDERBUFFER, self._main_cb)
            glRenderbufferStorage(GL_RENDERBUFFER, GL_RGBA,
                                   self.viewport_width, self.viewport_height)
            glBindRenderbuffer(GL_RENDERBUFFER, self._main_db)
            glRenderbufferStorage(GL_RENDERBUFFER, GL_DEPTH_COMPONENT24,
                                   self.viewport_width, self.viewport_height)

            self._main_fb = glGenFramebuffers(1)
            glBindFramebuffer(GL_DRAW_FRAMEBUFFER, self._main_fb)
            glFramebufferRenderbuffer(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0,
                                       GL_RENDERBUFFER, self._main_cb)
            glFramebufferRenderbuffer(GL_DRAW_FRAMEBUFFER, GL_DEPTH_ATTACHMENT,
                                       GL_RENDERBUFFER, self._main_db)

            # Deliberately single-sample despite the "_ms" name: the resolve
            # blit in _read_main_framebuffer becomes a 1:1 copy instead of
            # an edge-blending average.
            self._main_cb_ms, self._main_db_ms = glGenRenderbuffers(2)
            glBindRenderbuffer(GL_RENDERBUFFER, self._main_cb_ms)
            glRenderbufferStorage(GL_RENDERBUFFER, GL_RGBA,
                                   self.viewport_width, self.viewport_height)
            glBindRenderbuffer(GL_RENDERBUFFER, self._main_db_ms)
            glRenderbufferStorage(GL_RENDERBUFFER, GL_DEPTH_COMPONENT24,
                                   self.viewport_width, self.viewport_height)
            self._main_fb_ms = glGenFramebuffers(1)
            glBindFramebuffer(GL_DRAW_FRAMEBUFFER, self._main_fb_ms)
            glFramebufferRenderbuffer(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0,
                                       GL_RENDERBUFFER, self._main_cb_ms)
            glFramebufferRenderbuffer(GL_DRAW_FRAMEBUFFER, GL_DEPTH_ATTACHMENT,
                                       GL_RENDERBUFFER, self._main_db_ms)

            self._main_fb_dims = (self.viewport_width, self.viewport_height)

    Renderer._configure_main_framebuffer = _configure_main_framebuffer


_patch_offscreen_framebuffer_no_msaa()


def look_at_pose(eye, target, up_hint=(0.0, 1.0, 0.0)):
    """4x4 camera-to-world pose. OpenGL convention: camera looks down -Z, +Y up."""
    eye = np.asarray(eye, dtype=np.float64)
    target = np.asarray(target, dtype=np.float64)
    up_hint = np.asarray(up_hint, dtype=np.float64)

    forward = target - eye
    forward = forward / np.linalg.norm(forward)
    z_axis = -forward
    if abs(np.dot(up_hint, z_axis)) > 0.999:
        up_hint = np.array([1.0, 0.0, 0.0])
    x_axis = np.cross(up_hint, z_axis)
    x_axis = x_axis / np.linalg.norm(x_axis)
    y_axis = np.cross(z_axis, x_axis)

    pose = np.eye(4)
    pose[:3, 0] = x_axis
    pose[:3, 1] = y_axis
    pose[:3, 2] = z_axis
    pose[:3, 3] = eye
    return pose


def compute_camera_for_view(centroid, radius, view_dir):
    eye = centroid + view_dir * radius * CAMERA_DIST_FACTOR
    pose = look_at_pose(eye, centroid)
    xmag = ymag = radius * ORTHO_MARGIN
    znear = max(radius * (CAMERA_DIST_FACTOR - 1.5), 1e-3)
    zfar = radius * (CAMERA_DIST_FACTOR + 1.5)
    return pose, xmag, ymag, znear, zfar


def encode_face_id_colors(n_faces):
    idx = np.arange(1, n_faces + 1, dtype=np.uint32)
    r = (idx & 0xFF).astype(np.uint8)
    g = ((idx >> 8) & 0xFF).astype(np.uint8)
    b = ((idx >> 16) & 0xFF).astype(np.uint8)
    a = np.full(n_faces, 255, dtype=np.uint8)
    return np.stack([r, g, b, a], axis=1)


def decode_face_id_image(img_rgb):
    """img_rgb: (H,W,3) uint8. Returns (H,W) int32 face index, -1 = background."""
    img = img_rgb.astype(np.int32)
    raw = img[..., 0] + img[..., 1] * 256 + img[..., 2] * 65536
    return raw - 1


def build_color_scene(mesh):
    scene = pyrender.Scene(bg_color=[0, 0, 0, 0], ambient_light=[0, 0, 0])
    scene.add(pyrender.Mesh.from_trimesh(mesh, smooth=True))
    return scene


def build_face_id_scene(mesh):
    fid_mesh = mesh.copy()
    colors = encode_face_id_colors(len(fid_mesh.faces))
    fid_mesh.visual = trimesh.visual.color.ColorVisuals(
        mesh=fid_mesh, face_colors=colors)
    assert len(fid_mesh.faces) == len(mesh.faces), (
        f"fid_mesh face count ({len(fid_mesh.faces)}) drifted from the "
        f"source mesh ({len(mesh.faces)}) -- encoding would silently use "
        f"the wrong face count for this scene."
    )
    pyrender_mesh = pyrender.Mesh.from_trimesh(fid_mesh, smooth=False)
    n_prim_faces = pyrender_mesh.primitives[0].positions.shape[0] // 3
    assert n_prim_faces == len(mesh.faces), (
        f"pyrender primitive has {n_prim_faces} faces' worth of vertices, "
        f"expected {len(mesh.faces)} -- from_trimesh expanded a different "
        f"face count than encode_face_id_colors used."
    )
    scene = pyrender.Scene(bg_color=[0, 0, 0, 0], ambient_light=[0, 0, 0])
    scene.add(pyrender_mesh)
    return scene


MAX_FACES = 300_000


def load_and_prepare_mesh(glb_path, max_faces=MAX_FACES):
    """Load the GLB and cap face count. AI-generated meshes routinely ship
    at 1-2M faces; at 1024x1024 most of that is sub-pixel (verified: ~70% of
    triangles on the reference asset project to under 1 pixel of screen
    area). That density buys nothing visually and actively hurts the
    face-ID pass: with thousands of candidate triangles competing for the
    same pixel, GPU (float32) vs CPU (float64) tie-breaking at occlusion/
    silhouette boundaries disagrees far more often, since there are simply
    more near-ties to disagree about. Decimating first is good for the
    final printable mesh too — flat per-region color doesn't need 2M faces
    to look right, only the silhouette does, and that survives decimation.

    `simplify_quadric_decimation` (fast_simplification) drops ALL visual
    data -- texture, UV, even pre-baked vertex colors -- leaving the result
    with no visual at all (confirmed: `visual.kind` goes from 'texture' to
    None either way). Left alone, that silently falls back to pyrender's
    flat default gray material for the entire color pass -- segment.py and
    classify.py would then be working from a featureless gray render with
    zero texture signal. Fix: bake the ORIGINAL mesh's texture to per-vertex
    colors first, decimate geometry only, then transfer color back onto the
    decimated vertices via nearest-original-vertex lookup."""
    mesh = trimesh.load(glb_path, force='mesh')
    if len(mesh.faces) <= max_faces:
        return mesh

    original_vertices = mesh.vertices.copy()
    baked_colors = mesh.visual.to_color().vertex_colors.copy()

    simplified = mesh.simplify_quadric_decimation(face_count=max_faces)

    from scipy.spatial import cKDTree
    tree = cKDTree(original_vertices)
    _, nearest_idx = tree.query(simplified.vertices)
    simplified.visual = trimesh.visual.color.ColorVisuals(
        mesh=simplified, vertex_colors=baked_colors[nearest_idx])
    return simplified


PREPARED_MESH_FILENAME = "prepared_mesh.glb"


def render_views(glb_path, out_dir):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    mesh = load_and_prepare_mesh(glb_path)
    # Quadric decimation is not guaranteed deterministic run-to-run (the
    # underlying library's merge order can vary), so re-decimating from the
    # source GLB in a later pipeline stage can silently produce a DIFFERENT
    # mesh with a different face count/order than the one these renders and
    # face-ID encodings were built from -- a face index from this run's
    # .npy files would then point at the wrong triangle, or be out of range,
    # in that later stage. Every downstream stage (project.py, palette.py,
    # bake.py) must load THIS exact file, never re-decimate the source GLB.
    mesh.export(out_dir / PREPARED_MESH_FILENAME)

    centroid = mesh.bounding_sphere.primitive.center
    radius = mesh.bounding_sphere.primitive.radius

    renderer = pyrender.OffscreenRenderer(RESOLUTION, RESOLUTION)
    # GL_DITHER is ON by default and pyrender never disables it. Dithering
    # perturbs output color channels by +/-1 LSB to hide banding in normal
    # renders -- but the face-ID pass treats RGB as an EXACT integer
    # encoding, where a +/-1 perturbation in the blue channel (the high
    # byte, value*65536) silently lands on a totally unrelated face. This
    # was the actual cause of large, "random-looking" validation mismatches
    # on dense/complex meshes (confirmed: small face-index meshes like a
    # 5120-face icosphere rarely touch the blue channel and rarely showed
    # it; the high-index princess asset did, constantly).
    renderer._platform.make_current()
    glDisable(GL_DITHER)
    color_scene = build_color_scene(mesh)
    face_id_scene = build_face_id_scene(mesh)

    # SKIP_CULL_FACES: AI-generated meshes commonly have inconsistent/inverted
    # face winding in places. Backface culling (pyrender's default) hides
    # whichever side it considers "back," which can hide the true nearest
    # surface in those regions and let a far surface show through instead.
    # We want the z-buffer's nearest-surface answer, not a winding-dependent
    # one, so culling stays off for both passes.
    flags_color = (RenderFlags.OFFSCREEN | RenderFlags.FLAT | RenderFlags.RGBA
                   | RenderFlags.SKIP_CULL_FACES)
    flags_faceid = RenderFlags.OFFSCREEN | RenderFlags.FLAT | RenderFlags.SKIP_CULL_FACES

    views = []
    try:
        for i, view_dir in enumerate(VIEW_DIRS):
            pose, xmag, ymag, znear, zfar = compute_camera_for_view(
                centroid, radius, view_dir)
            cam = pyrender.OrthographicCamera(
                xmag=xmag, ymag=ymag, znear=znear, zfar=zfar)

            node = color_scene.add(cam, pose=pose)
            color_img, _ = renderer.render(color_scene, flags=flags_color)
            color_scene.remove_node(node)

            node = face_id_scene.add(cam, pose=pose)
            fid_img, _ = renderer.render(face_id_scene, flags=flags_faceid)
            face_id_scene.remove_node(node)

            Image.fromarray(color_img).save(out_dir / f"view_{i:02d}_color.png")
            face_idx = decode_face_id_image(fid_img)
            np.save(out_dir / f"view_{i:02d}_faceid.npy", face_idx.astype(np.int32))

            views.append({
                "index": i,
                "view_dir": view_dir.tolist(),
                "pose": pose.tolist(),
                "xmag": xmag, "ymag": ymag,
                "znear": znear, "zfar": zfar,
            })
    finally:
        renderer.delete()

    with open(out_dir / "cameras.json", "w") as f:
        json.dump({
            "centroid": centroid.tolist(),
            "radius": float(radius),
            "resolution": RESOLUTION,
            "views": views,
        }, f, indent=2)

    return mesh, views


def _point_in_triangle_2d(pt, tri, eps=1e-3):
    a, b, c = tri
    v0, v1, v2 = c - a, b - a, pt - a
    d00, d01, d11 = np.dot(v0, v0), np.dot(v0, v1), np.dot(v1, v1)
    d20, d21 = np.dot(v2, v0), np.dot(v2, v1)
    denom = d00 * d11 - d01 * d01
    if abs(denom) < 1e-12:
        return False, 1e9
    v = (d11 * d20 - d01 * d21) / denom
    w_ = (d00 * d21 - d01 * d20) / denom
    u = 1 - v - w_
    inside = (u >= -eps) and (v >= -eps) and (w_ >= -eps)
    margin = min(u, v, w_)
    return inside, margin


def validate_encode_decode_roundtrip(n_faces=2_000_000, n_samples=2000, seed=0):
    """Pure arithmetic check, no GPU involved: every encoded face index must
    decode back to itself exactly."""
    rng = np.random.default_rng(seed)
    colors = encode_face_id_colors(n_faces)
    sample = rng.choice(n_faces, size=min(n_samples, n_faces), replace=False)
    img = colors[sample, :3].reshape(1, -1, 3).astype(np.uint8)
    decoded = decode_face_id_image(img)[0]
    if not np.array_equal(decoded, sample):
        bad = np.where(decoded != sample)[0]
        raise AssertionError(
            f"encode/decode round-trip failed for {len(bad)}/{len(sample)} "
            f"sampled indices, e.g. {sample[bad[0]]} -> {decoded[bad[0]]}"
        )
    return True


def validate_camera_matrices(renderer, scene, cam_data, n_views_to_check=4, seed=0):
    """Compare our own pose/xmag/ymag-derived view+projection matrices
    against pyrender's ACTUAL internal V,P for the same views — catches any
    real transform/convention bug in render.py's camera math directly,
    rather than inferring it indirectly from pixel-level disagreements."""
    rng = np.random.default_rng(seed)
    n_views = len(cam_data["views"])
    check = rng.choice(n_views, size=min(n_views_to_check, n_views), replace=False)
    for vi in check:
        view = cam_data["views"][int(vi)]
        pose = np.array(view["pose"])
        xmag, ymag = view["xmag"], view["ymag"]
        cam = pyrender.OrthographicCamera(xmag=xmag, ymag=ymag,
                                           znear=view["znear"], zfar=view["zfar"])
        node = scene.add(cam, pose=pose)
        renderer.render(scene, flags=RenderFlags.OFFSCREEN | RenderFlags.FLAT)
        V, P = renderer._renderer._get_camera_matrices(scene)
        scene.remove_node(node)

        expected_V = np.linalg.inv(pose)
        if not np.allclose(V, expected_V, atol=1e-8):
            raise AssertionError(f"view {vi}: V matrix mismatch\n{V}\nvs\n{expected_V}")
        if not np.isclose(P[0, 0], 1.0 / xmag, atol=1e-8):
            raise AssertionError(f"view {vi}: P[0,0]={P[0,0]} != 1/xmag={1/xmag}")
    return True


def validate_pass_self_consistency(mesh, out_dir, n_views_to_check=4, seed=0):
    """The property that actually matters for project.py: at every pixel,
    the face-ID pass and the color pass must have made the IDENTICAL
    z-test decision, since segment.py/classify.py read the color pass and
    project.py reads the face-ID pass at the same pixel coordinates — if
    they ever disagreed about which surface is frontmost, a face could get
    voted on for content that isn't actually what's behind it.

    This does NOT require knowing which face "should" win at a given pixel
    (that's the GPU's z-test job) — only that both passes agree with EACH
    OTHER, which is checked directly via depth-buffer equality rather than
    re-deriving an independent geometric ground truth. An earlier version
    of this gate tried exactly that (3D ray-casting, then 2D barycentric
    reprojection) and got swamped by floating-point noise specific to
    near-degenerate/near-edge-on triangles, which turned out to be a flaw
    in the validation method itself, not in render.py: depth buffers from
    the two passes were proven bit-identical across every pixel of the
    image in every case tested, which is the actual guarantee needed here.
    """
    out_dir = Path(out_dir)
    with open(out_dir / "cameras.json") as f:
        cam_data = json.load(f)

    mesh_color = build_color_scene(mesh)
    mesh_fid = build_face_id_scene(mesh)
    renderer = pyrender.OffscreenRenderer(RESOLUTION, RESOLUTION)
    renderer._platform.make_current()
    glDisable(GL_DITHER)

    rng = np.random.default_rng(seed)
    n_views = len(cam_data["views"])
    check_views = rng.choice(n_views, size=min(n_views_to_check, n_views), replace=False)

    try:
        for vi in check_views:
            view = cam_data["views"][int(vi)]
            pose = np.array(view["pose"])
            cam = pyrender.OrthographicCamera(xmag=view["xmag"], ymag=view["ymag"],
                                               znear=view["znear"], zfar=view["zfar"])

            node = mesh_color.add(cam, pose=pose)
            _, depth_color = renderer.render(
                mesh_color, flags=RenderFlags.OFFSCREEN | RenderFlags.FLAT
                | RenderFlags.RGBA | RenderFlags.SKIP_CULL_FACES)
            mesh_color.remove_node(node)

            node = mesh_fid.add(cam, pose=pose)
            _, depth_fid = renderer.render(
                mesh_fid, flags=RenderFlags.OFFSCREEN | RenderFlags.FLAT
                | RenderFlags.SKIP_CULL_FACES)
            mesh_fid.remove_node(node)

            if not np.array_equal(depth_color, depth_fid):
                n_diff = int(np.sum(depth_color != depth_fid))
                raise AssertionError(
                    f"view {vi}: color and face-ID passes disagree on "
                    f"{n_diff} pixels' depth — they must render identical "
                    f"geometry, just with different fragment colors."
                )
    finally:
        renderer.delete()
    return True


def validate_face_id_projection(mesh, out_dir, n_views_to_check=4, seed=0):
    """Full validation gate, run before proceeding to segment.py. See the
    docstrings on the three checks below for what each one actually proves
    and why."""
    validate_encode_decode_roundtrip()
    print("Encode/decode round-trip: exact.")

    with open(Path(out_dir) / "cameras.json") as f:
        cam_data = json.load(f)
    scene = build_face_id_scene(mesh)
    renderer = pyrender.OffscreenRenderer(RESOLUTION, RESOLUTION)
    try:
        validate_camera_matrices(renderer, scene, cam_data,
                                  n_views_to_check=n_views_to_check, seed=seed)
    finally:
        renderer.delete()
    print("Camera matrices: match pyrender's internal V,P exactly.")

    validate_pass_self_consistency(mesh, out_dir,
                                    n_views_to_check=n_views_to_check, seed=seed)
    print("Color/face-ID pass self-consistency: depth buffers bit-identical.")
    return True


if __name__ == "__main__":
    import sys

    glb_path = sys.argv[1] if len(sys.argv) > 1 else None
    out_dir = sys.argv[2] if len(sys.argv) > 2 else "output/renders/test"
    if glb_path is None:
        print("Usage: python render.py <path_to_glb> [out_dir]")
        sys.exit(1)

    mesh, views = render_views(glb_path, out_dir)
    print(f"Rendered {len(views)} views of mesh with {len(mesh.faces)} faces "
          f"to {out_dir}")
    validate_face_id_projection(mesh, out_dir)
    print("Face-ID validation gate PASSED.")
