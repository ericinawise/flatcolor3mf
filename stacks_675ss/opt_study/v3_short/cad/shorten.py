"""Shorten the v3 through its upper bend, keeping the mouth direction.
Cut at planes square to the centreline at S1 (above the seal flanges) and S2 (below the bell), rebuild the bend
between them L mm shorter at constant curvature, re-create the two beads, and translate the bell piece onto it.
usage: python -I shorten.py in.brep v3_profile.json L out_prefix"""
import sys, json, time, numpy as np
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape
from OCP.gp import gp_Pnt, gp_Dir, gp_Ax2, gp_Circ, gp_Pln, gp_Trsf, gp_Vec
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_MakeFace, BRepBuilderAPI_Transform
from OCP.BRepPrimAPI import BRepPrimAPI_MakeHalfSpace, BRepPrimAPI_MakeTorus
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
T0 = time.time()
def log(*a): print(f"[{time.time()-T0:6.1f}s]", *a, flush=True)
def nsol(x):
    n = 0; e = TopExp_Explorer(x, TopAbs_SOLID)
    while e.More(): n += 1; e.Next()
    return n
def vol(x):
    from OCP.GProp import GProp_GProps as G; from OCP.BRepGProp import BRepGProp as B
    g = G(); B.VolumeProperties_s(x, g); return round(g.Mass(), 1)
src, fprof, L, pre = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
S1, S2 = 70.0, 108.0
BEADS = [(76.9, 26.59, 2.0), (93.0, 28.02, 2.0)]   # (s, major R, minor r) measured on the v3
shp = TopoDS_Shape(); BRepTools.Read_s(shp, src, BRep_Builder())
P = json.load(open(fprof))
S = np.array([q["s"] for q in P]); C = np.array([[q["x"], 0.0, q["z"]] for q in P])
TH = np.arctan2([q["tx"] for q in P], [q["tz"] for q in P])
RI = np.array([q["D"] / 2 for q in P])
# the measured wall includes the two bead bumps (up to 5.6 mm); the smooth wall is about 3.98, so cap it there
WS = np.minimum(np.array([q["wall"] if np.isfinite(q["wall"]) else 3.98 for q in P]), 4.0); RO = RI + WS
at = lambda s, arr: np.interp(s, S, arr)
pos = lambda s: np.array([at(s, C[:, 0]), 0.0, at(s, C[:, 2])])
th1, th2 = at(S1, TH), at(S2, TH)
LM = S2 - S1 + L
R = LM / (th2 - th1)
log(f"bend {np.degrees(th1):.1f} -> {np.degrees(th2):.1f} deg over {LM:.1f} mm: centreline R {R:.1f} (was about 51-76)")
def mid(sig):
    """new middle centreline: constant curvature from (pos(S1), th1)"""
    th = th1 + sig / R
    p0 = pos(S1)
    # integral of (sin th, cos th) dsig at constant curvature
    x = p0[0] + R * (np.cos(th1) - np.cos(th)); z = p0[2] + R * (np.sin(th) - np.sin(th1))
    return np.array([x, 0.0, z]), np.array([np.sin(th), 0.0, np.cos(th)])
pe, te = mid(LM)
t2 = np.array([np.sin(th2), 0, np.cos(th2)])
delta = pe - pos(S2)
log("mouth piece moves by", delta.round(2), "tangent check", np.round(te - t2, 6))
def half(s, keep_below):
    p, t = pos(s), np.array([np.sin(at(s, TH)), 0, np.cos(at(s, TH))])
    face = BRepBuilderAPI_MakeFace(gp_Pln(gp_Pnt(*p), gp_Dir(*t))).Face()
    ref = p - 50 * t if keep_below else p + 50 * t
    return BRepPrimAPI_MakeHalfSpace(face, gp_Pnt(*ref)).Solid()
def common(a, b):
    c = BRepAlgoAPI_Common(a, b); c.SetFuzzyValue(1e-5); c.Build(); assert c.IsDone(); return c.Shape()
lower = common(shp, half(S1, True)); log("lower cut", vol(lower), "solids", nsol(lower))
upper = common(shp, half(S2, False)); log("upper cut", vol(upper), "solids", nsol(upper))
tr = gp_Trsf(); tr.SetTranslation(gp_Vec(*delta)); upper = BRepBuilderAPI_Transform(upper, tr, True).Shape()
def loft(sigs, radii):
    ts = BRepOffsetAPI_ThruSections(True, False, 1e-6); ts.CheckCompatibility(False)
    for sg, r in zip(sigs, radii):
        p, t = cl(sg)
        ts.AddWire(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(gp_Circ(gp_Ax2(gp_Pnt(*p), gp_Dir(*t), gp_Dir(0, 1, 0)), float(r))).Edge()).Wire())
    ts.Build(); assert ts.IsDone(); return ts.Shape()
def cl(sg):
    """middle centreline extended 1.5 mm straight past each end, so the tube overlaps into the kept pieces"""
    if sg < 0:
        p, t = mid(0.0); return p + sg * t, t
    if sg > LM:
        p, t = mid(LM); return p + (sg - LM) * t, t
    return mid(sg)
EXT, EPS = 1.5, 0.06
sig = np.concatenate([[-EXT], np.linspace(0, LM, max(6, int(LM / 2.0) + 1)), [LM + EXT]])
so = S1 + np.clip(sig, 0, LM) * (S2 - S1) / LM     # matching point on the old bend
edge = np.clip(1 - np.minimum(sig, LM - sig) / 3.0, 0, 1)   # 1 at and past the joins, 0 from 3 mm inside
outer = loft(sig, at(so, RO) - EPS * edge); inner = loft(sig, at(so, RI) + EPS * edge)
c = BRepAlgoAPI_Cut(outer, inner); c.Build(); tube = c.Shape(); log("middle tube lofted", vol(outer), vol(inner), vol(tube), "solids", nsol(tube))
from OCP.BRepPrimAPI import BRepPrimAPI_MakeRevol
from OCP.gp import gp_Ax1
from OCP.GC import GC_MakeArcOfCircle
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon
def bead(sg, rmaj, rmin):
    """half-round bead: a semicircle of radius rmin standing on the tube surface, closed 0.6 mm inside the wall, revolved"""
    p, t = mid(sg); n = np.array([np.cos(np.arctan2(t[0], t[2])), 0.0, -np.sin(np.arctan2(t[0], t[2]))])  # radial, in the bend plane
    c = p + rmaj * n
    a = c - rmin * t - 0.6 * n; b = c + rmin * t - 0.6 * n
    e1 = BRepBuilderAPI_MakeEdge(GC_MakeArcOfCircle(gp_Pnt(*(c - rmin * t)), gp_Pnt(*(c + rmin * n)), gp_Pnt(*(c + rmin * t))).Value()).Edge()
    e2 = BRepBuilderAPI_MakeEdge(gp_Pnt(*(c + rmin * t)), gp_Pnt(*b)).Edge()
    e3 = BRepBuilderAPI_MakeEdge(gp_Pnt(*b), gp_Pnt(*a)).Edge()
    e4 = BRepBuilderAPI_MakeEdge(gp_Pnt(*a), gp_Pnt(*(c - rmin * t))).Edge()
    w = BRepBuilderAPI_MakeWire(e1, e2, e3, e4).Wire()
    f = BRepBuilderAPI_MakeFace(w).Face()
    return BRepPrimAPI_MakeRevol(f, gp_Ax1(gp_Pnt(*p), gp_Dir(*t)), 2 * np.pi).Shape()
for sb, Rm, rm in BEADS:
    sg = (sb - S1) * LM / (S2 - S1)
    fb = BRepAlgoAPI_Fuse(tube, bead(sg, Rm, rm)); fb.Build(); assert fb.IsDone(); tube = fb.Shape()
    log("bead on tube", vol(tube), BRepCheck_Analyzer(tube).IsValid(), "solids", nsol(tube))
parts = [lower, tube, upper]
acc = parts[0]
for q in parts[1:]:
    f = BRepAlgoAPI_Fuse(acc, q); f.SetRunParallel(True); f.Build(); assert f.IsDone(); acc = f.Shape()
    log("fused a piece", vol(acc), "solids", nsol(acc))
u = ShapeUpgrade_UnifySameDomain(acc, True, True, True); u.Build(); out = u.Shape(); log("fused")
n = 0; e = TopExp_Explorer(out, TopAbs_SOLID)
while e.More(): n += 1; e.Next()
g = GProp_GProps(); BRepGProp.VolumeProperties_s(out, g)
log("solids", n, "valid", BRepCheck_Analyzer(out).IsValid(), "vol", round(g.Mass(), 1))
BRepTools.Write_s(out, pre + ".brep")
# new centreline in the same format as v3_profile.json, plus the moved mouth axis
newp = []
for q in P:
    if q["s"] <= S1:
        newp.append(q)
for sg in np.arange(0.5, LM, 0.5):
    p, t = mid(sg); so_ = S1 + sg * (S2 - S1) / LM
    newp.append(dict(s=S1 + sg, x=p[0], y=0.0, z=p[2], tx=t[0], ty=0.0, tz=t[2], D=float(2 * at(so_, RI)), wall=float(at(so_, WS))))
for q in P:
    if q["s"] >= S2:
        r = dict(q); r["s"] = q["s"] + L; r["x"] = q["x"] + delta[0]; r["z"] = q["z"] + delta[2]; newp.append(r)
json.dump(dict(profile=newp, delta=delta.tolist(), L=L, S1=S1, S2=S2, R=R), open(pre + "_centreline.json", "w"))
log("wrote", pre)
