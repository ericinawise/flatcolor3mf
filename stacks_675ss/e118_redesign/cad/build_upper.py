"""New upper on the E118 / v3 +10 base.

Keeps the v3 solid below the plane square to the centreline at s = 72: socket, boot bands, both flanges,
anti-rotation key, the groove the airbox lip seals in and the ring above it. This is the same base the
E118 and the fitted v3 +10 (FS10 +1) use. Above s = 72 it lofts the new route (upper.csv: centreline,
ID and OD sections in the v3 part frame), bores the whole part to the design ID (id.csv) and closes the
rim with a half round.

usage: python build_upper.py v3.brep id.csv upper.csv v3_prof.json out_prefix
"""
import sys, json, time, os, numpy as np, pandas as pd
T0 = time.time()
def log(*a): print(f'[{time.time()-T0:6.1f}s]', *a, flush=True)
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape
from OCP.gp import gp_Pnt, gp_Dir, gp_Trsf, gp_Ax3
from OCP.OCP.collections import HArray1_gp_Pnt as TColgp_HArray1OfPnt
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_Transform
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_IN
from OCP.BRepClass3d import BRepClass3d_SolidClassifier

src, fid, fup, fprof, pre = sys.argv[1:6]
shp = TopoDS_Shape(); BRepTools.Read_s(shp, src, BRep_Builder())
ID = pd.read_csv(fid); UP = pd.read_csv(fup)
prof = json.load(open(fprof))
VS = np.array([q['s'] for q in prof]) + 1.3          # measured v3 stations -> study stations (socket face = 0)
VD = np.array([q['D'] for q in prof]); VW = np.array([q['wall'] for q in prof])
S_CUT, S_END = 72.0, float(UP.s_mm.iloc[-1])
Y = np.array([0.0, 1.0, 0.0])
def vol(sh):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(sh, g); return g.Mass()
def nsol(sh):
    n = 0; e = TopExp_Explorer(sh, TopAbs_SOLID)
    while e.More(): n += 1; e.Next()
    return n
def at(df, s, cols): return [float(np.interp(s, df.s_mm.values, df[c].values)) for c in cols]
def frame(df, s):
    x, z, nx, nz = at(df, s, ['x_mm', 'z_mm', 'nx', 'nz'])
    n = np.array([nx, 0, nz]); n /= np.linalg.norm(n)
    return np.array([x, 0, z]), np.array([-n[2], 0, n[0]]), n
def wire(c, n, lat, bend, sq=0., k=64):
    """closed superellipse-like section: bend along n, lat along y; sq 0 = ellipse, ->1 = squarer (stadium-like)"""
    ph = np.linspace(0, 2*np.pi, k, endpoint=False)
    e = 2/(2 - sq) if sq else 1.
    cu, su = np.cos(ph), np.sin(ph)
    cu = np.sign(cu)*np.abs(cu)**(1/e); su = np.sign(su)*np.abs(su)**(1/e)
    P = c[None] + 0.5*bend*cu[:, None]*n[None] + 0.5*lat*su[:, None]*Y[None]
    arr = TColgp_HArray1OfPnt(1, k)
    for i, p in enumerate(P): arr.SetValue(i + 1, gp_Pnt(*map(float, p)))
    it = GeomAPI_Interpolate(arr, True, 1e-7); it.Perform(); assert it.IsDone()
    return BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(it.Curve()).Edge()).Wire()
def loft(secs, name):
    ts = BRepOffsetAPI_ThruSections(True, True, 1e-6); ts.CheckCompatibility(False)
    for sec in secs: ts.AddWire(wire(*sec))
    ts.Build(); assert ts.IsDone(), name; sh = ts.Shape()
    log(f'{name}: {len(secs)} sections, valid {BRepCheck_Analyzer(sh).IsValid()}, vol {vol(sh):.0f}')
    return sh
def boolean(op, a, b, name):
    o = op(a, b); o.SetRunParallel(True); o.SetFuzzyValue(1e-5); o.Build(); assert o.IsDone(), name
    sh = o.Shape(); log(f'{name}: solids {nsol(sh)}, valid {BRepCheck_Analyzer(sh).IsValid()}, vol {vol(sh):.0f}')
    return sh
def inside(sh, p):
    c = BRepClass3d_SolidClassifier(sh, gp_Pnt(*map(float, p)), 1e-6); return c.State() == TopAbs_IN
SQ = 'sq' in UP.columns
def sqv(df, s): return at(df, s, ['sq'])[0] if 'sq' in df.columns else 0.

# 1. keep the v3 below the plane square to the centreline at s = 72
c72, t72, n72 = frame(ID, S_CUT)
box = BRepPrimAPI_MakeBox(gp_Pnt(-300, -300, 0), 600, 600, 400).Shape()
tr = gp_Trsf(); tr.SetTransformation(gp_Ax3(gp_Pnt(*c72), gp_Dir(*t72), gp_Dir(*n72)), gp_Ax3())
above = BRepBuilderAPI_Transform(box, tr, True).Shape()
assert inside(above, c72 + 10*t72) and not inside(above, c72 - 10*t72), 'cut box on the wrong side'
lower = boolean(BRepAlgoAPI_Cut, shp, above, 'v3 below s 72')

# 2. plug the v3 bore from s 15.5 to 73, skin mid-wall (the design bore is re-cut in step 4)
ss = np.arange(15.5, 73.01, 2.5)
plug = loft([(frame(ID, s)[0], frame(ID, s)[2], *(2*(np.interp(s, VS, VD)/2 + np.clip(np.interp(s, VS, VW)/2 - 0.45, 0.5, 1.4)),)*2)
             for s in ss], 'plug')

# 3. outer of the new route, from 1 mm below s 72 to the rim, closed with a half round of the wall
LIP = 'lip_rim_extent' in UP.columns                  # rolled-lip tables carry the curl and its rounded top in the OD
cE, tE, nE = frame(UP, S_END)
la, be = at(UP, S_CUT, ['lateral_od_mm', 'bend_od_mm'])
secs = [(c72 - 1.0*t72, n72, la, be, sqv(UP, S_CUT))]
if LIP:
    s_lip = float(UP.s_mm[UP.lip_rim_extent > 0].min())
    stations = np.r_[np.arange(S_CUT, s_lip - 3, 1.5), UP.s_mm.values[UP.s_mm.values >= s_lip - 3][:-1], S_END - 0.05]
else:
    stations = np.r_[np.arange(S_CUT, S_END, 1.5), S_END]
for s in stations:
    c, t, n = frame(UP, s); la, be = at(UP, s, ['lateral_od_mm', 'bend_od_mm']); secs.append((c, n, la, be, sqv(UP, s)))
la, be = at(UP, S_END, ['lateral_od_mm', 'bend_od_mm']); li, bi = at(UP, S_END, ['lateral_id_mm', 'bend_id_mm'])
wr = 0.25*((la - li) + (be - bi))/2                    # half the wall: radius of the rim round
if not LIP:
    for a in np.radians(np.arange(15, 76, 15)):
        dr = 2*wr*(1 - np.cos(a)); secs.append((cE + wr*np.sin(a)*tE, nE, la - dr, be - dr, sqv(UP, S_END)))
outer = loft(secs, 'upper outer')
if os.path.exists(pre + '_body.brep'):
    body = TopoDS_Shape(); BRepTools.Read_s(body, pre + '_body.brep', BRep_Builder()); log('loaded cached body')
else:
    body = boolean(BRepAlgoAPI_Fuse, lower, plug, 'v3 + plug')
    body = boolean(BRepAlgoAPI_Fuse, body, outer, '+ upper outer')
    BRepTools.Write_s(body, pre + '_body.brep')

# 4. design bore, s 13.5 (inside the socket, cuts nothing there) to past the rim; the rim's inner half round
secs = []
c, t, n = frame(ID, 14.5); secs.append((c - 1.0*t, n, 40.4, 40.4, 0.)); secs.append((c, n, 40.4, 40.4, 0.))
bst = np.r_[np.arange(16.5, s_lip - 3, 1.5), ID.s_mm.values[ID.s_mm.values >= s_lip - 3]] if LIP else np.r_[np.arange(16.5, S_END, 1.5), S_END]
for s in bst:
    c, t, n = frame(ID, s); la_, be_ = at(ID, s, ['lateral_id_mm', 'bend_id_mm']); secs.append((c, n, la_, be_, sqv(ID, s)))
if LIP:                                                # past the mouth plane: open out so the cut leaves the curl's tip clean
    secs.append((cE + 0.5*tE, nE, li + 4, bi + 4, sqv(ID, S_END))); secs.append((cE + 3.0*tE, nE, li + 12, bi + 12, sqv(ID, S_END)))
else:
    for a in np.radians(np.arange(15, 91, 15)):
        dr = 2*wr*(1 - np.cos(a)); secs.append((cE + wr*np.sin(a)*tE, nE, li + dr, bi + dr, sqv(ID, S_END)))
    secs.append((cE + (wr + 3.0)*tE, nE, li + 2*wr + 3, bi + 2*wr + 3, sqv(ID, S_END)))
bore = loft(secs, 'design bore')
body = boolean(BRepAlgoAPI_Cut, body, bore, 'bored')
if not BRepCheck_Analyzer(body).IsValid():
    from OCP.ShapeFix import ShapeFix_Shape
    fx = ShapeFix_Shape(body); fx.Perform(); body = fx.Shape(); log('shapefix: valid', BRepCheck_Analyzer(body).IsValid(), 'solids', nsol(body))
u = ShapeUpgrade_UnifySameDomain(body, True, True, True); u.Build(); out = u.Shape()
log(f'final: solids {nsol(out)}, valid {BRepCheck_Analyzer(out).IsValid()}, vol {vol(out):.0f}')
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs
from OCP.Interface import Interface_Static
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
BRepTools.Write_s(out, pre + '.brep')
Interface_Static.SetCVal_s('write.step.schema', 'AP214IS'); Interface_Static.SetCVal_s('write.step.unit', 'MM')
w = STEPControl_Writer(); w.Transfer(out, STEPControl_AsIs); w.Write(pre + '.step')
BRepMesh_IncrementalMesh(out, 0.01, False, 0.2, True)
sw = StlAPI_Writer(); sw.ASCIIMode = False; sw.Write(out, pre + '.stl')
json.dump(dict(vol=vol(out), v3_vol=vol(shp), s_cut=S_CUT, s_end=S_END, rim_round=None if LIP else wr, rolled_lip=LIP,
               mouth_centre=(cE if LIP else cE + wr*tE).tolist(), mouth_axis=tE.tolist()), open(pre + '_build.json', 'w'), indent=1)
log('wrote', pre)
