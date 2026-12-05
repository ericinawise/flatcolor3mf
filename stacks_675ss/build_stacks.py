#!/usr/bin/env python3
"""
CFMoto 675SS cut-line velocity stacks + captured boot-band keeper (parametric).

Builds, from stack_config.json:
  stl/TE1_stack_L.stl, _C.stl, _R.stl   new stacks, fitted at each runner's own green cut line
  stl/CTRL_stack_L/C/R.stl              printed copy of the stock top with the same joint (A/B control)
  stl/keeper_half.stl                   split keeper; print 6 (2 per runner), closed by one band each
  stl/cut_guide_half.stl                cutting guide that sits on the molded bead; print 2
  stl/fitcheck_base.stl                 15-minute print of just the stack base, to check the keeper fit first
  views/*.png, views/report.txt         sections, a 3-runner layout check and the numbers below

Coordinate frame per runner: origin = centre of the cut face, +z = runner axis at the cut (up, into the box),
+x = the direction the stock mouth leans (the bend), +y = along the row of cylinders.

  python build_stacks.py                 (uses stack_config.json next to this file)
  python build_stacks.py my_config.json

Needs: numpy, trimesh, manifold3d (and matplotlib for the views).  No simulation is run here.
"""
import json
import math
import os
import sys

import numpy as np
import manifold3d as mf
import trimesh

HERE = os.path.dirname(os.path.abspath(__file__))
RUNNERS = ("L", "C", "R")


# ----------------------------------------------------------------------------------------------------------- helpers
def to_manifold(V, F):
    m = mf.Manifold(mf.Mesh(vert_properties=np.asarray(V, np.float32), tri_verts=np.asarray(F, np.uint32)))
    if m.status() != mf.Error.NoError:
        raise RuntimeError(f"bad mesh: {m.status()}")
    return m


def to_trimesh(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=True)


def frame_matrix(p, e1, e2, et):
    return [[e1[0], e2[0], et[0], p[0]], [e1[1], e2[1], et[1], p[1]], [e1[2], e2[2], et[2], p[2]]]


def revolve(profile, n, M=None):
    """profile: CCW list of (r, z), r >= 0.  Revolved about local z, then placed by 3x4 matrix M."""
    m = mf.Manifold.revolve(mf.CrossSection([[(float(r), float(z)) for r, z in profile]]), n, 360.0)
    m = m.rotate([0.0, 0.0, 180.0 / n])       # half a facet off the swept rings: no edge-on-edge coincidences
    return m.transform(M) if M is not None else m


def box(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


# --------------------------------------------------------------------------------------------------------- centreline
class Centreline:
    """Straight s0, circular bend of radius R through theta toward +x, then straight T up to the lip crest."""

    def __init__(self, s0, R, theta_deg, T):
        self.s0, self.R, self.th, self.T = s0, R, math.radians(theta_deg), T
        self.Lb = R * self.th
        self.H = s0 + self.Lb + T

    def frame(self, s):
        if s <= self.s0 or self.Lb <= 0:
            phi = 0.0 if s <= self.s0 else self.th
            if s <= self.s0:
                p = np.array([0.0, 0.0, s])
            else:
                p = np.array([0.0, 0.0, self.s0]) + (s - self.s0) * np.array([math.sin(phi), 0, math.cos(phi)])
        elif s <= self.s0 + self.Lb:
            phi = (s - self.s0) / self.R
            p = np.array([self.R * (1 - math.cos(phi)), 0.0, self.s0 + self.R * math.sin(phi)])
        else:
            phi = self.th
            pe = np.array([self.R * (1 - math.cos(phi)), 0.0, self.s0 + self.R * math.sin(phi)])
            p = pe + (s - self.s0 - self.Lb) * np.array([math.sin(phi), 0, math.cos(phi)])
        et = np.array([math.sin(phi), 0.0, math.cos(phi)])
        e1 = np.array([math.cos(phi), 0.0, -math.sin(phi)])
        e2 = np.array([0.0, 1.0, 0.0])
        return p, et, e1, e2

    def stations(self, a, b, step):
        # rings are phase-shifted off round numbers so they never land exactly on a flange/lip intersection
        s = [a] + list(np.arange(a + 0.2371, b, step)) + [b]
        s += [x for x in (self.s0, self.s0 + self.Lb) if a < x < b]
        return sorted(set(round(x, 6) for x in s))


def rod(cl, s_list, rfun, n):
    """Solid swept along the centreline with radius rfun(s); closed by flat caps."""
    al = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ca, sa = np.cos(al), np.sin(al)
    rings = []
    for s in s_list:
        p, et, e1, e2 = cl.frame(s)
        rings.append(p[None, :] + rfun(s) * (ca[:, None] * e1[None, :] + sa[:, None] * e2[None, :]))
    N = len(s_list)
    V = np.vstack(rings + [cl.frame(s_list[0])[0][None, :], cl.frame(s_list[-1])[0][None, :]])
    k = np.arange(N - 1)[:, None] * n
    j = np.arange(n)[None, :]
    a, b = k + j, k + (j + 1) % n
    c, d = b + n, a + n
    F = [np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)]
    i0, i1 = N * n, N * n + 1
    jj = np.arange(n)
    F.append(np.stack([np.full(n, i0), (jj + 1) % n, jj], -1))
    F.append(np.stack([np.full(n, i1), (N - 1) * n + jj, (N - 1) * n + (jj + 1) % n], -1))
    return to_manifold(V, np.vstack(F))


# --------------------------------------------------------------------------------------------------------- profiles
def lip_profile(rm, rn, rr, un, t, n_arc=48, inner_fn=None):
    """Rolled lip in the mouth frame: crest at w=0, w negative down the runner.
    Clear mouth radius rm (narrowest point inside the roll, at depth rr), neck radius rn at depth un,
    full-radius roll rr over the crest and down the outside, then a 30 deg underside back to the wall."""
    ro_h = rn + t - 0.3                                       # hidden inside the swept wall
    rE = rm + 2 * rr
    u_c = rr + 1.0 + (rE - ro_h) / math.tan(math.radians(60))
    u_end = max(u_c + 0.5, un + 1.5)
    pts = [(rm, -rr)]
    m = 24
    for i in range(1, m + 1):                                 # S-curve, tangent at both ends, mouth -> neck
        u = rr + (un - rr) * i / m
        r = inner_fn(u) if inner_fn else rn + (rm - rn) * (1 + math.cos(math.pi * (u - rr) / (un - rr))) / 2
        pts.append((r, -u))
    pts += [(rn + 0.2, -un), (rn + 0.2, -u_end), (ro_h, -u_end), (ro_h, -u_c), (rE, -rr - 1.0), (rE, -rr)]
    cx, cz = rm + rr, -rr
    for i in range(1, n_arc):                                 # roll: outer side, over the crest, back to the mouth
        ph = math.pi * i / n_arc
        pts.append((cx + rr * math.cos(ph), cz + rr * math.sin(ph)))
    return pts, u_end


def base_profile(rc, t, R_fl, h_e):
    """Flat sealing face at z=0, flange with a 45 deg cone on top (the keeper hooks it)."""
    ro0 = rc + t
    z_top = h_e + (R_fl - ro0) + 0.3
    return [(rc + 0.2, z_top), (rc + 0.2, 0.0), (R_fl, 0.0), (R_fl, h_e), (ro0 - 0.3, z_top)], z_top - 0.3


def bead_geometry(c):
    rod_ = c["rubber_od"] / 2
    a = c["bead_od"] / 2 - rod_                               # radial protrusion
    b = c["bead_height"] / 2
    z_eq = -c["stub_above_bead"] - b
    h45 = math.sqrt((a * a + b * b) / 2)                     # ellipse support distance along a 45 deg normal
    return rod_, a, b, z_eq, h45


def keeper_profile(cfg, rc):
    c, B = cfg["cut"], cfg["build"]
    t, R_fl, h_e = B["wall"], B["flange_od"] / 2, B["flange_edge_height"]
    ro0 = rc + t
    rod_, a, b, z_eq, h45 = bead_geometry(c)
    r_apex = rod_ + math.sqrt(2) * (h45 - B["bead_squeeze"])
    r_h = rod_ + B["keeper_stub_clearance"]
    z_uf = min(z_eq + (r_apex - r_h), -0.9)                  # upper V flank meets the stub hug
    z_bot = z_eq - b - c["gap_below_bead"]
    r_bot = max(r_apex - (z_eq - z_bot), c["rubber_od_below_bead"] / 2 - 0.3)
    cone_k = R_fl + h_e - B["keeper_preload"]                 # keeper cone r+z=const, preload below flange cone
    r_fc = R_fl + B["keeper_flange_clearance"]
    z_cone_lo = cone_k - r_fc
    r_hook = ro0 + 0.6                                         # clears the body even fully closed
    z_cone_hi = cone_k - r_hook
    z_top = z_cone_hi + 1.6
    r_out = max(r_apex, r_fc) + 2.4 + B["band_groove_depth"]
    gd, gw = B["band_groove_depth"], B["band_width"] + 1.0
    zc = (z_bot + z_top) / 2
    g0, g1 = max(zc - gw / 2, z_bot + 1.0), min(zc + gw / 2, z_top - 1.0)
    prof = [(r_hook, z_top), (r_hook, z_cone_hi), (r_fc, z_cone_lo), (r_fc, -0.8), (r_h, -0.8), (r_h, z_uf),
            (r_apex, z_eq), (r_bot, z_bot), (r_out - 0.4, z_bot), (r_out, z_bot + 0.4), (r_out, g0),
            (r_out - gd, g0 + gd), (r_out - gd, g1 - gd), (r_out, g1), (r_out, z_top)]
    info = dict(r_apex=r_apex, z_bot=z_bot, z_top=z_top, r_out=r_out, groove=(g0, g1), r_fc=r_fc, z_eq=z_eq)
    return prof, info


def cut_guide_profile(cfg):
    c = cfg["cut"]
    rod_, a, b, z_eq, h45 = bead_geometry(c)
    r_apex = rod_ + math.sqrt(2) * h45 + 0.2
    r_in = c["od_over_ribs_at_cut"] / 2 + 0.3
    z_uf = z_eq + (r_apex - r_in)
    if z_uf > -0.6:                                           # ribs wider than the bead: guide just sits on the bead
        z_uf = -0.6
    z_bot = z_eq - b - min(c["gap_below_bead"], 1.0)
    r_bot = max(r_apex - (z_eq - z_bot), c["rubber_od_below_bead"] / 2 + 0.2)
    r_out = r_apex + 9.0
    return [(r_in, 0.0), (r_in, z_uf), (r_apex, z_eq), (r_bot, z_bot), (r_out, z_bot),
            (r_out, z_bot / 2 - 2.0), (r_out - 1.2, z_bot / 2 - 0.8), (r_out - 1.2, z_bot / 2 + 0.8),
            (r_out, z_bot / 2 + 2.0), (r_out, 0.0)]


# ----------------------------------------------------------------------------------------------------------- stacks
SET_SHAPES = {"S48": (48.0, 46.0, 6.0), "S52": (52.0, 49.0, 10.0), "S56": (56.0, 50.0, 12.0), "S60": (60.0, 48.0, 12.0)}
MODEL_STOCK_H = {"L": 45.0, "C": 39.0, "R": 45.0}          # cut-to-lip of stock in the model frame
HORNS = {"H64": (64.0, 30.0), "H60": (60.0, 30.0)}                                # exponential trumpet: crest diameter, flare length (mm)


def horn_r(shape, u):
    """Bore radius of a trumpet at depth u below the crest (45 mm bore below the flare)."""
    Dc, L = HORNS[shape]
    return 22.5 * math.exp(math.log(Dc / 45.0) * (L - u) / L) if u <= L else 22.5


def set_runner(cfg, kind, rn):
    return cfg["sets"][kind[4:]][rn]


def lip_params(cfg, kind, rn=None):
    """(clear-mouth radius, neck radius, roll radius, neck depth) for each variant."""
    if kind.startswith("set:"):
        sr = set_runner(cfg, kind, rn)
        if sr["shape"] in HORNS:
            Dc, _ = HORNS[sr["shape"]]
            rr = min((74.0 - Dc) / 4.0, 3.0)                   # thin rolled lip keeps the OD at or under 74 mm
            return horn_r(sr["shape"], rr), horn_r(sr["shape"], 6.0), rr, 6.0
        if sr["shape"] != "F":
            m, n, f = SET_SHAPES[sr["shape"]]
            rr = min((74.0 - m) / 4.0, max(2.5, f - 3.0))  # rolled lip, OD never above the stock 74 mm
            return m / 2, n / 2, rr, f
        kind = "ctrl"
    if kind == "cand":
        v = cfg["candidate"]
        return v["clear_mouth"] / 2, v["neck"] / 2, v["lip_roll_radius"], v["neck_depth"]
    if kind == "vent":
        v = cfg["venturi"]
        return v["clear_mouth"] / 2, v["neck"] / 2, v["lip_roll_radius"], v["neck_depth"]
    rc = cfg["cut"]["bore_id"] / 2
    rr = cfg["control"]["lip_roll_radius"]
    return rc, rc, rr, rr + 2.0


def runner_geometry(cfg, rn, kind):
    st, cand, B = cfg["stock_upper"], cfg["candidate"], cfg["build"]
    H0, th, T0 = st["length"][rn], st["bend_deg"][rn], st["top_straight"][rn]
    s0 = B["base_straight"]
    Lb = H0 - s0 - T0
    if Lb <= 0:
        raise ValueError(f"{rn}: stock length {H0} too short for base {s0} + top straight {T0}")
    R = Lb / math.radians(th) if th > 0 else 0.0
    if kind.startswith("set:"):
        d = set_runner(cfg, kind, rn)["delta"]
    else:
        d = cand["delta"][rn] if kind in ("cand", "vent") else 0.0  # the venturi set keeps TE1's lengths
    T = T0 + d
    _, _, rr, un = lip_params(cfg, kind, rn)
    warn = []
    if T < un + 1.0:                                          # not enough straight under the lip: take it from the bend
        short = un + 1.0 - T
        T = un + 1.0
        Lb2 = Lb - short
        warn.append(f"{rn}: top straight below the lip would be {T - short:.1f} mm; the bend was shortened by "
                    f"{short:.1f} mm instead, so this mouth also moves sideways a little")
        R = Lb2 / math.radians(th)
    return Centreline(s0, R, th, T), warn


def radius_fn(cfg, cl, rn, kind):
    c, cand = cfg["cut"], cfg["candidate"]
    rc = c["bore_id"] / 2
    H = cl.H
    if kind == "ctrl":
        return lambda s: rc
    if kind == "vent":
        return venturi_radius_fn(cfg, cl)
    if kind.startswith("set:"):
        sr = set_runner(cfg, kind, rn)
        if sr["shape"] == "F":
            return lambda s: rc
        if sr["shape"] in HORNS:
            def hfun(s, shape=sr["shape"]):
                r = horn_r(shape, H - s)
                if abs(rc - 22.5) > 1e-3 and s < 8.0:
                    r += (rc - 22.5) * (1 + math.cos(math.pi * max(s, 0.0) / 8.0)) / 2
                return r
            return hfun
        m, n, f = SET_SHAPES[sr["shape"]]
        a, b = f + 2.0, MODEL_STOCK_H[rn] + sr["delta"] - 3.0   # smoothstep neck -> 45 between these depths (model)
        rmc = 22.5

        def g(s):
            u = H - s
            if u <= a:
                r = n / 2
            elif u <= b:
                t = (u - a) / (b - a)
                r = n / 2 + (rmc - n / 2) * t * t * (3 - 2 * t)
            else:
                r = rmc
            if abs(rc - rmc) > 1e-3 and s < 8.0:
                r += (rc - rmc) * (1 + math.cos(math.pi * max(s, 0.0) / 8.0)) / 2
            return r
        return g
    rn_, un, fl = cand["neck"] / 2, cand["neck_depth"], cand["neck_flat"]
    Ut = cand["taper_end_from_crest"][rn]
    rmc = cand["model_cut_bore"] / 2
    Ut = min(Ut, H)

    def f(s):
        u = H - s
        if u <= un + fl:
            r = rn_
        elif u <= Ut:
            r = rmc + (rn_ - rmc) * (1 + math.cos(math.pi * (u - un - fl) / (Ut - un - fl))) / 2
        else:
            r = rmc
        if abs(rc - rmc) > 1e-3 and s < 8.0:                  # blend to the measured cut bore over the last 8 mm
            r += (rc - rmc) * (1 + math.cos(math.pi * max(s, 0.0) / 8.0)) / 2
        return r
    return f


def venturi_throat(cfg, cl):
    v, rc = cfg["venturi"], cfg["cut"]["bore_id"] / 2
    s_t = v["throat_at_frac"] * cl.H
    r_t = (v["throat_d"] / 2) if v.get("throat_d") else rc
    return s_t, r_t


def venturi_radius_fn(cfg, cl):
    """Neck -> smooth funnel down to the throat (half way between cut and crest) -> gentle diffuser -> back to the cut
    bore before the keeper.  Every expansion in the flow direction stays under ~7 deg so the flow can stay attached."""
    v, rc = cfg["venturi"], cfg["cut"]["bore_id"] / 2
    H = cl.H
    rn_, un = v["neck"] / 2, v["neck_depth"]
    s_t, r_t = venturi_throat(cfg, cl)
    r_d, L_d, s_ret = v["diffuser_d"] / 2, v["diffuser_len"], v["return_by"]
    s_n = H - un                                              # neck station
    s_d = s_t - L_d                                           # end of diffuser
    if not (s_ret + 3.0 < s_d < s_t < s_n - 5.0):
        raise ValueError(f"venturi does not fit: return {s_ret}, diffuser end {s_d:.1f}, throat {s_t:.1f}, neck {s_n:.1f}")

    def cosb(x, a, b):                                        # 0 at a, 1 at b, zero slope at both ends
        return (1 - math.cos(math.pi * min(max((x - a) / (b - a), 0.0), 1.0))) / 2

    def f(s):
        if s >= s_n:
            return rn_
        if s >= s_t:
            return r_t + (rn_ - r_t) * cosb(s, s_t, s_n)        # funnel (contraction)
        if s >= s_d:
            return r_t + (r_d - r_t) * (1 - cosb(s, s_d, s_t))  # diffuser below the throat
        if s >= s_ret:
            return rc + (r_d - rc) * cosb(s, s_ret, s_d)        # gentle return to the cut bore
        return rc
    return f


def collar_profile(cfg, rc):
    """Slotted sleeve that slides over the cut rubber: flat seal ledge on the cut face (flush bore), 45 deg cone that
    seats on top of the molded bead, then clears the bead down to the floor flange.  A hose clamp in the outer groove
    squeezes the fingers onto the bead and the rubber.  Returns (profile, info)."""
    c, B = cfg["cut"], cfg["build"]
    t = B["wall"]
    ro0 = rc + t
    rod_, a, b, z_eq, h45 = bead_geometry(c)
    r1 = rod_ + 0.15                                          # over the stub (slip fit, the clamp closes it)
    r2 = rod_ + a + 0.3                                       # clears the bead OD
    k = rod_ + z_eq + math.sqrt(2) * h45 - 0.2 * math.sqrt(2)  # cone r+z=k sits on the bead's upper half, 0.2 mm squeeze
    z1, z2 = min(k - r1, -0.4), k - r2
    Hc = c["stub_above_bead"] + c["bead_height"] + max(c["gap_below_bead"], 0.0) - 0.3
    wall = B.get("collar_wall", 2.8)
    rco = r2 + wall                                           # band seat on the fingers
    lip = B.get("collar_lip", 1.0)                            # band-retaining lip at the bottom = breakaway tie ring
    tie = B.get("collar_tie_ring", 0.8)
    ztop = 1.0 + (rco - 0.6 - ro0) + 0.3
    # flat bottom (about 3 mm on the bed), small 0.3 mm lead-in inside, no outer chamfer
    prof = [(rc + 0.2, ztop), (rc + 0.2, 0.0), (r1, 0.0), (r1, z1), (r2, z2), (r2, -Hc + 0.3), (r2 + 0.3, -Hc),
            (rco + lip, -Hc), (rco + lip, -Hc + tie), (rco, -Hc + tie + lip),
            (rco, -0.6), (rco - 0.6, -0.6), (rco - 0.6, 1.0), (ro0 - 0.3, ztop)]
    info = dict(r1=r1, r2=r2, rco=rco, lip=lip, tie=tie, Hc=Hc, finger_len=Hc - 0.8, groove=(-Hc + tie + lip, -0.6),
                z_cone=(z1, z2), bed_width=rco + lip - r2 - 0.3)
    return prof, info


def collar_slots(cfg, info):
    """Slots through the finger wall.  They stop 0.8 mm below the cut line (nothing opens into the bore) and leave the
    thin outer lip ring at the bed uncut: it ties the fingers together while printing; snip it at each slot after."""
    n = cfg["build"].get("collar_slots", 6)
    w = cfg["build"].get("collar_slot_width", 1.4)
    cuts = []
    for i in range(n):
        ang = 360.0 * (i + 0.5) / n
        cuts.append(box(info["r1"] - 0.4, info["rco"] + 0.1, -w / 2, w / 2, -info["Hc"] - 1.0, -0.8).rotate([0, 0, ang]))
        cuts.append(box(info["rco"] - 0.05, info["rco"] + info["lip"] + 1.0, -w / 2, w / 2,
                        -info["Hc"] + info["tie"] + 0.07, -0.8).rotate([0, 0, ang]))   # offsets avoid coincident faces
    return cuts


def build_stack(cfg, rn, kind):
    B, c, cand = cfg["build"], cfg["cut"], cfg["candidate"]
    n, step, t = B["segments"], B["station_step"], B["wall"]
    rc = c["bore_id"] / 2
    cl, warn = runner_geometry(cfg, rn, kind)
    rf = radius_fn(cfg, cl, rn, kind)
    H = cl.H
    rm, rnk, rr, un = lip_params(cfg, kind, rn)
    sr = set_runner(cfg, kind, rn) if kind.startswith("set:") else {}
    hfn = (lambda u, sh=sr["shape"]: horn_r(sh, u)) if sr.get("shape") in HORNS else None
    lip, u_end = lip_profile(rm, rnk, rr, un, t, inner_fn=hfn)
    if u_end > cl.T + 2.5:
        warn.append(f"{rn}: lip underside reaches {u_end - cl.T:.1f} mm into the bend (fine below ~2.5 mm)")
    outer = rod(cl, cl.stations(0.0, H - un + (0.3 if hfn else 0.02), step), lambda s: rf(s) + t, n)
    rtop = rnk + (0.25 if hfn else 0.0)                      # trumpets: cross the lip curve cleanly, not tangentially
    inner = rod(cl, cl.stations(-1.0, H + 1.0, step), lambda s: rf(min(max(s, 0.0), H)) if s <= H - un else rtop, n)
    p, et, e1, e2 = cl.frame(H)
    lipm = revolve(lip, n, frame_matrix(p, e1, e2, et))
    ro0 = rc + t
    rib = box(ro0 - 0.6, ro0 + 0.8, -0.7, 0.7, B["base_straight"] + 0.3, B["base_straight"] + 3.5)
    if sr.get("base") == "collar":                            # slotted hose-clamp collar instead of the keeper flange
        cprof, cinfo = collar_profile(cfg, rc)
        base = revolve(cprof, n)
        cuts = collar_slots(cfg, cinfo)
    else:
        bprof, cone_top = base_profile(rc, t, B["flange_od"] / 2, B["flange_edge_height"])
        base = revolve(bprof, n)
        R_fl = B["flange_od"] / 2
        cuts = [box(-2.0, 2.0, R_fl - 1.5, R_fl + 1.0, -0.1, cone_top + 0.1),
                box(-2.0, 2.0, -R_fl - 1.0, -R_fl + 1.5, -0.1, cone_top + 0.1)]
    solid = mf.Manifold.batch_boolean([outer, lipm, base, rib], mf.OpType.Add)
    solid = mf.Manifold.batch_boolean([solid, inner] + cuts, mf.OpType.Subtract)
    return solid, cl, rf, warn, dict(rm=rm, rn=rnk, rr=rr, un=un, lip_od=2 * (rm + 2 * rr), crest_d=2 * (rm + rr))


def build_keeper(cfg):
    B, c = cfg["build"], cfg["cut"]
    rc = c["bore_id"] / 2
    prof, info = keeper_profile(cfg, rc)
    k = revolve(prof, B["segments"])
    R_fl = B["flange_od"] / 2
    r_fc = R_fl + B["keeper_flange_clearance"]
    keys = [box(-1.6, 1.6, R_fl - 0.6, r_fc + 0.6, -0.5, 1.0), box(-1.6, 1.6, -r_fc - 0.6, -R_fl + 0.6, -0.5, 1.0)]
    k = mf.Manifold.batch_boolean([k] + keys, mf.OpType.Add)
    g = B["keeper_split_gap"] / 2
    k = k - box(-60, 60, -g, g, -40, 40)
    halves = sorted(k.decompose(), key=lambda m: -m.bounding_box()[4])   # +y half first
    return halves, info


def build_cut_guide(cfg):
    g = revolve(cut_guide_profile(cfg), cfg["build"]["segments"])
    g = g - box(-60, 60, -0.6, 0.6, -40, 40)
    return sorted(g.decompose(), key=lambda m: -m.bounding_box()[4])


def build_fitcheck(cfg):
    B, c = cfg["build"], cfg["cut"]
    rc, t = c["bore_id"] / 2, B["wall"]
    bprof, cone_top = base_profile(rc, t, B["flange_od"] / 2, B["flange_edge_height"])
    tube = [(rc, 0.0), (rc + t, 0.0), (rc + t, cone_top + 8.0), (rc, cone_top + 8.0)]
    R_fl = B["flange_od"] / 2
    m = revolve(bprof, B["segments"]) + revolve(tube, B["segments"])
    for sgn in (1, -1):
        m = m - box(-2.0, 2.0, min(sgn * (R_fl - 1.5), sgn * (R_fl + 1.0)),
                    max(sgn * (R_fl - 1.5), sgn * (R_fl + 1.0)), -0.1, cone_top + 0.1)
    return m


# ------------------------------------------------------------------------------------------------------------ output
def inner_overhang(tm, cl, rf, un):
    """Steepest down-facing angle (deg from vertical) of the bore surface below the lip, printed upright.
    Above ~50 deg the inside of the bore would need supports."""
    ss = np.linspace(0.0, cl.H - un, 400)
    P = np.array([cl.frame(x)[0] for x in ss])
    R = np.array([rf(x) for x in ss])
    c = tm.triangles_center
    d2 = ((c[:, None, :] - P[None, :, :]) ** 2).sum(-1)
    k = d2.argmin(1)
    inner = np.sqrt(d2[np.arange(len(c)), k]) < R[k] + 0.6
    inner &= (k > 2) & (k < len(ss) - 3)
    nz = tm.face_normals[inner, 2]
    ang = np.degrees(np.arcsin(np.clip(-nz, 0.0, 1.0)))
    return float(np.percentile(ang, 99.8)) if len(ang) else 0.0


def export(m, path, place_on_bed=True):
    tm = to_trimesh(m)
    if place_on_bed:
        tm.apply_translation([0, 0, -tm.bounds[0][2]])
    if not (tm.is_watertight and tm.is_winding_consistent and tm.volume > 0):
        raise RuntimeError(f"not a clean closed solid: {path}")
    tm.export(path)
    return tm


def main(cfg_path):
    cfg = json.load(open(cfg_path))
    out = os.path.join(HERE, "stl")
    views = os.path.join(HERE, "views")
    os.makedirs(out, exist_ok=True)
    os.makedirs(views, exist_ok=True)
    name = cfg["candidate"]["name"]
    rep, warns, parts = [], [], {}
    rep.append(f"675SS cut-line stacks - build report ({name})\n")
    vname = cfg["venturi"]["name"]
    kinds = (("cand", name), ("vent", vname), ("ctrl", "CTRL")) + tuple((f"set:{k}", k) for k in cfg.get("sets", {}))
    for kind, tag in kinds:
        for rn in RUNNERS:
            m, cl, rf, w, lip = build_stack(cfg, rn, kind)
            warns += w
            tm = export(m, os.path.join(out, f"{tag}_stack_{rn}.stl"))
            parts[(kind, rn)] = (m, cl, rf, lip)
            dmin = 2 * min(rf(s) for s in np.linspace(0, cl.H - lip["un"], 200))
            rep.append(f"{tag} {rn}: length cut->crest {cl.H:5.1f} mm | bend {math.degrees(cl.th):4.1f} deg, "
                       f"R {cl.R:4.1f} (R/D {cl.R / max(2 * rf(cl.s0 + cl.Lb / 2), 1):.2f}) | top straight {cl.T:4.1f} | "
                       f"mouth {2 * lip['rm']:.1f} clear, crest {lip['crest_d']:.1f}, lip OD {lip['lip_od']:.1f} | "
                       f"smallest bore {dmin:.1f} | {tm.volume / 1000:.1f} cm3")
            if kind == "vent":
                v = cfg["venturi"]
                s_t, r_t = venturi_throat(cfg, cl)
                rep.append(f"      venturi: neck {v['neck']:.0f} -> throat {2 * r_t:.1f} mm at {s_t:.1f} mm above the cut "
                           f"(area ratio {(v['neck'] / (2 * r_t)) ** 2:.2f}) -> {v['diffuser_d']:.0f} mm over "
                           f"{v['diffuser_len']:.0f} mm -> {2 * cfg['cut']['bore_id'] / 2:.0f} mm by {v['return_by']:.0f} mm")
            rep.append(f"      steepest overhang inside the bore, printed upright: "
                       f"{inner_overhang(tm, cl, rf, lip['un']):.0f} deg from vertical")
    halves, kinfo = build_keeper(cfg)
    export(halves[0], os.path.join(out, "keeper_half.stl"))
    gh = build_cut_guide(cfg)
    export(gh[0].rotate([180.0, 0.0, 0.0]), os.path.join(out, "cut_guide_half.stl"))   # blade face on the bed
    export(build_fitcheck(cfg), os.path.join(out, "fitcheck_base.stl"))
    rep.append(f"\nkeeper: OD {2 * kinfo['r_out']:.1f} mm, height {kinfo['z_top'] - kinfo['z_bot']:.1f} mm, "
               f"band groove {kinfo['groove'][1] - kinfo['groove'][0]:.1f} mm wide; print 6 halves")
    # three-runner layout check (all runners assumed parallel, lean +x, pitch along y)
    P = cfg["build"]["pitch"]
    for kind, tag in kinds:
        placed = {rn: parts[(kind, rn)][0].translate([0, (i - 1) * P, 0]) for i, rn in enumerate(RUNNERS)}
        g1 = placed["L"].min_gap(placed["C"], 30.0)
        g2 = placed["C"].min_gap(placed["R"], 30.0)
        rep.append(f"{tag}: closest gap between neighbouring stacks (parallel-runner assumption) "
                   f"L-C {g1:.1f} mm, C-R {g2:.1f} mm")
    rep.append("")
    for rn in RUNNERS:
        d = cfg["candidate"]["delta"][rn]
        rep.append(f"{rn}: {name} mouth sits {abs(d):.0f} mm {'further from' if d < 0 else 'closer to'} the lid "
                   f"than stock, measured along its own axis (axial clearance to the lid changes by {-d:+.0f} mm)")
    if warns:
        rep.append("\nWARNINGS:\n  " + "\n  ".join(warns))
    txt = "\n".join(rep)
    open(os.path.join(views, "report.txt"), "w").write(txt + "\n")
    print(txt)
    try:
        import render_views
        render_views.render(cfg, parts, halves, gh, kinfo, views)
    except ImportError as e:
        print("views skipped:", e)


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "stack_config.json"))
