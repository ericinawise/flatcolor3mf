"""Re-bore the v3 solid: fuse a plug (old bore + delta) over the changed span, then cut the new bore.
Sections are circles perpendicular to the measured centreline.  usage:
python -I modify.py in.brep v3_profile.json v3_bore.json newbore.json out_prefix"""
import sys, json, time, numpy as np
T0 = time.time()
def log(*a): print(f'[{time.time()-T0:6.1f}s]', *a, flush=True)
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape
from OCP.gp import gp_Pnt, gp_Dir, gp_Ax2, gp_Circ
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.Interface import Interface_Static
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
src, fprof, fbore, fnew, pre = sys.argv[1:6]
shp = TopoDS_Shape(); BRepTools.Read_s(shp, src, BRep_Builder())
prof = json.load(open(fprof)); bore = json.load(open(fbore)); new = json.load(open(fnew))
A_CREST, A_JOIN, S_JOIN = 17.15, 3.43, 113.2
dvec = np.array([0.816, 0, 0.578]); dvec /= np.linalg.norm(dvec); P0 = np.array([24.53, 0, 104.11])
if isinstance(prof, dict):   # a shortened part from shorten.py: its centreline, with the mouth piece moved by delta
    P0 = P0 + np.array(prof["delta"]); S_JOIN += prof["L"]; prof = prof["profile"]
    log("shortened part: L", S_JOIN - 113.2, "mouth axis at", P0.round(2))
S = np.array([q["s"] for q in prof]); CP = np.array([[q["x"], q["y"], q["z"]] for q in prof]); CT = np.array([[q["tx"], q["ty"], q["tz"]] for q in prof])
def frame_at(x):
    """centre point and unit tangent (towards the mouth) at v3 x (mm from the mouth crest)"""
    if x <= A_CREST - A_JOIN:
        a = A_CREST - x
        return P0 + a * dvec, dvec
    s = (A_CREST - A_JOIN) + S_JOIN - x
    p = np.array([np.interp(s, S, CP[:, i]) for i in range(3)])
    t = np.array([np.interp(s, S, CT[:, i]) for i in range(3)])
    return p, t / np.linalg.norm(t)
BX, BD = np.array(bore["bore"]).T
NX, ND = np.array(new["x"]), np.array(new["D"])
chg = np.where(abs(ND - np.interp(NX, BX, BD)) > 0.02)[0]
x1, x2 = NX[chg[0]] - 1.0, NX[chg[-1]] + 1.0
log(f"changed span x {x1:.1f} .. {x2:.1f}")
WX, WW = np.array([w for w in bore['wall'] if np.isfinite(w[1])]).T
STEP = float(sys.argv[6]) if len(sys.argv) > 6 else 4.0
def loft(xs, radii):
    ts = BRepOffsetAPI_ThruSections(True, False, 1e-6)
    ts.CheckCompatibility(False)
    for x, r in zip(xs, radii):
        p, t = frame_at(x)
        t = t - np.array([0, t[1], 0]); t /= np.linalg.norm(t)   # centreline lies in the y=0 plane
        c = gp_Circ(gp_Ax2(gp_Pnt(*p), gp_Dir(*t), gp_Dir(0, 1, 0)), float(r))
        ts.AddWire(BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(c).Edge()).Wire())
    ts.Build(); assert ts.IsDone(); sh = ts.Shape()
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(sh, g)
    log('loft valid', BRepCheck_Analyzer(sh).IsValid(), 'vol', round(g.Mass(), 1))
    return sh
xs = np.unique(np.concatenate([np.arange(x1, x2, STEP), [x2]]))
rold = np.interp(xs, BX, BD) / 2
wl = np.interp(xs, WX, WW)
plug = loft(xs, rold + np.clip(wl / 2 - 0.2, 0.6, 1.6))  # plug skin sits mid-wall
log('plug lofted', len(xs), 'sections')
xc = np.unique(np.concatenate([[x1 - 2.0], np.arange(x1, x2, STEP), [x2, x2 + 2.0]]))
rc = np.interp(xc, NX, ND, left=np.nan, right=np.nan) / 2
rc = np.where(np.isnan(rc), np.interp(xc, BX, BD) / 2, rc)
rc[0] = np.interp(xc[0], BX, BD) / 2 - 0.15; rc[-1] = np.interp(xc[-1], BX, BD) / 2 - 0.15
rc[1] = min(rc[1], np.interp(xc[1], BX, BD) / 2 - 0.05); rc[-2] = min(rc[-2], np.interp(xc[-2], BX, BD) / 2 - 0.05)
cut = loft(xc, rc)
log('cutter lofted')
f = BRepAlgoAPI_Fuse(shp, plug); f.SetRunParallel(True); f.SetFuzzyValue(1e-5); f.Build(); assert f.IsDone(); g = GProp_GProps(); BRepGProp.VolumeProperties_s(f.Shape(), g); log('fused valid', BRepCheck_Analyzer(f.Shape()).IsValid(), 'vol', round(g.Mass(), 1))
c = BRepAlgoAPI_Cut(f.Shape(), cut); c.SetRunParallel(True); c.SetFuzzyValue(1e-5); c.Build(); assert c.IsDone(); log('cut')
u = ShapeUpgrade_UnifySameDomain(c.Shape(), True, True, True); u.Build(); out = u.Shape()
n = 0; e = TopExp_Explorer(out, TopAbs_SOLID)
while e.More(): n += 1; e.Next()
p = GProp_GProps(); BRepGProp.VolumeProperties_s(out, p)
p0 = GProp_GProps(); BRepGProp.VolumeProperties_s(shp, p0)
log("solids", n, "valid", BRepCheck_Analyzer(out).IsValid(), "vol", round(p.Mass(), 1), "was", round(p0.Mass(), 1))
BRepTools.Write_s(out, pre + ".brep")
Interface_Static.SetCVal_s("write.step.schema", "AP214IS"); Interface_Static.SetCVal_s("write.step.unit", "MM")
w = STEPControl_Writer(); w.Transfer(out, STEPControl_AsIs); w.Write(pre + ".step")
BRepMesh_IncrementalMesh(out, 0.02, False, 0.1, True)
sw = StlAPI_Writer(); sw.ASCIIMode = False; sw.Write(out, pre + ".stl")
log("wrote", pre)
