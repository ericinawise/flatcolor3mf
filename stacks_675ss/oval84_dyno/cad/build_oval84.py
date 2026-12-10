"""Oval84 dyno stack, as tested in the T29 study ('Roll'), on the v3 base.

Keeps the v3 solid below the plane square to the centreline at s = 72 (socket, boot bands, both flanges,
anti-rotation key, airbox-lip groove and ring), which is the same base frame as the fitted v3 +10 (FS10 +1).
Above s = 72 it adds the study's +84 folded oval route (oval_plus84_upper.csv: centreline, ID and OD sections),
then bores the whole part to the tested ID (rings/oval_id.csv: 40.5 held to s 29, taper to 47.29 at s 70,
flattening to 55.9 x 40, 18 mm flare to 64 x 40) and closes the rim with a full round, the 'rolled lip' of the
tested profile (1.5 mm past the 64 x 40 section, opening to mid-wall).

usage: python build_oval84.py v3.brep oval_id.csv oval_plus84_upper.csv v3_prof.json out_prefix
"""
import sys, json, time, numpy as np, pandas as pd
T0 = time.time()
def log(*a): print(f'[{time.time()-T0:6.1f}s]', *a, flush=True)
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape, TopoDS
from OCP.gp import gp_Pnt, gp_Dir, gp_Ax2, gp_Vec, gp_Trsf, gp_Ax3, gp_Pln
from OCP.OCP.collections import HArray1_gp_Pnt as TColgp_HArray1OfPnt
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire, BRepBuilderAPI_Transform
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse, BRepAlgoAPI_Cut
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.ShapeUpgrade import ShapeUpgrade_UnifySameDomain
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane
from OCP.TopExp import TopExp_Explorer, TopExp
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE, TopAbs_EDGE

src, fid, fup, fprof, pre = sys.argv[1:6]
shp = TopoDS_Shape(); BRepTools.Read_s(shp, src, BRep_Builder())
ID = pd.read_csv(fid); UP = pd.read_csv(fup)
prof = json.load(open(fprof))
VS = np.array([q['s'] for q in prof]) + 1.3          # measured v3 stations -> study stations (socket face = 0)
VD = np.array([q['D'] for q in prof]); VW = np.array([q['wall'] for q in prof])
S_CUT, S_END = 72.0, float(UP.s_mm.iloc[-1])
ROLL = 1.5                                            # rolled lip: 1.5 mm past the last section
Y = np.array([0.0, 1.0, 0.0])

def vol(sh):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(sh, g); return g.Mass()
def nsol(sh):
    n = 0; e = TopExp_Explorer(sh, TopAbs_SOLID)
    while e.More(): n += 1; e.Next()
    return n
def at(df, s, cols):
    return [float(np.interp(s, df.s_mm.values, df[c].values)) for c in cols]
def frame(df, s):
    x, z, nx, nz = at(df, s, ['x_mm', 'z_mm', 'nx', 'nz'])
    n = np.array([nx, 0, nz]); n /= np.linalg.norm(n)
    t = np.array([-n[2], 0, n[0]])                    # tangent towards the mouth
    return np.array([x, 0, z]), t, n
def wire(c, n, lat, bend, k=48):
    """closed section: c + bend/2 cos(phi) n + lat/2 sin(phi) y, same start point on every section"""
    ph = np.linspace(0, 2 * np.pi, k, endpoint=False)
    P = c[None] + 0.5 * bend * np.cos(ph)[:, None] * n[None] + 0.5 * lat * np.sin(ph)[:, None] * Y[None]
    arr = TColgp_HArray1OfPnt(1, k)
    for i, p in enumerate(P): arr.SetValue(i + 1, gp_Pnt(*map(float, p)))
    it = GeomAPI_Interpolate(arr, True, 1e-7); it.Perform(); assert it.IsDone()
    return BRepBuilderAPI_MakeWire(BRepBuilderAPI_MakeEdge(it.Curve()).Edge()).Wire()
def loft(secs, name):
    ts = BRepOffsetAPI_ThruSections(True, True, 1e-6); ts.CheckCompatibility(False)   # ruled: exact sections, straight between them
    for c, n, lat, bend in secs: ts.AddWire(wire(c, n, lat, bend))
    ts.Build(); assert ts.IsDone(), name; sh = ts.Shape()
    log(f'{name}: {len(secs)} sections, valid {BRepCheck_Analyzer(sh).IsValid()}, vol {vol(sh):.0f}')
    return sh
def boolean(op, a, b, name):
    o = op(a, b); o.SetRunParallel(True); o.SetFuzzyValue(1e-5); o.Build(); assert o.IsDone(), name
    sh = o.Shape(); log(f'{name}: solids {nsol(sh)}, valid {BRepCheck_Analyzer(sh).IsValid()}, vol {vol(sh):.0f}')
    return sh

# 1. keep the v3 below the plane square to the centreline at s = 72
c72, t72, n72 = frame(ID, S_CUT)
box = BRepPrimAPI_MakeBox(gp_Pnt(-300, -300, 0), 600, 600, 400).Shape()     # z >= 0 half of a big box
tr = gp_Trsf(); tr.SetTransformation(gp_Ax3(gp_Pnt(*c72), gp_Dir(*t72), gp_Dir(*n72)), gp_Ax3())
above = BRepBuilderAPI_Transform(box, tr, True).Shape()
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.TopAbs import TopAbs_IN
def inside(sh, p):
    c = BRepClass3d_SolidClassifier(sh, gp_Pnt(*map(float, p)), 1e-6); return c.State() == TopAbs_IN
assert inside(above, c72 + 10 * t72) and not inside(above, c72 - 10 * t72), 'cut box on the wrong side'
lower = boolean(BRepAlgoAPI_Cut, shp, above, 'v3 below s 72')

# 2. plug the v3 bore from s 15.5 to 73 (the tested bore is narrower than the v3 in places), skin mid-wall
ss = np.arange(15.5, 73.01, 2.5)
plug = loft([(frame(ID, s)[0], frame(ID, s)[2], *(2 * (np.interp(s, VS, VD) / 2 + np.clip(np.interp(s, VS, VW) / 2 - 0.45, 0.5, 1.4)),) * 2)
             for s in ss], 'plug')

# 3. outer of the +84 oval route, from 1 mm below s 72 to the rim, plus the rolled-lip length
cE, tE, nE = frame(UP, S_END)
secs = []
la, be = at(UP, S_CUT, ['lateral_od_mm', 'bend_od_mm'])
secs.append((c72 - 1.0 * t72, n72, la, be))
for s in np.r_[np.arange(S_CUT, S_END, 2.0), S_END]:
    c, t, n = frame(UP, s); la, be = at(UP, s, ['lateral_od_mm', 'bend_od_mm']); secs.append((c, n, la, be))
la, be = at(UP, S_END, ['lateral_od_mm', 'bend_od_mm'])
for a in np.radians(np.arange(10, 81, 10)):           # rolled lip, outside: closes in towards mid-wall
    dr = 3 * (1 - np.cos(a)); secs.append((cE + ROLL * np.sin(a) * tE, nE, la - dr, be - dr))
outer = loft(secs, 'oval outer')

import os
if os.path.exists(pre + '_body.brep'):
    body = TopoDS_Shape(); BRepTools.Read_s(body, pre + '_body.brep', BRep_Builder()); log('loaded cached body')
else:
    body = boolean(BRepAlgoAPI_Fuse, lower, plug, 'v3 + plug')
    body = boolean(BRepAlgoAPI_Fuse, body, outer, '+ oval outer')
    BRepTools.Write_s(body, pre + '_body.brep')

# 4. tested bore, s 13.5 (inside the socket, cuts nothing there) to 3 mm past the rim
secs = []
c, t, n = frame(ID, 14.5); secs.append((c - 1.0 * t, n, 40.4, 40.4)); secs.append((c, n, 40.4, 40.4))
for s in np.r_[np.arange(16.5, S_END, 2.0), S_END]:
    c, t, n = frame(ID, s); la, be = at(ID, s, ['lateral_id_mm', 'bend_id_mm']); secs.append((c, n, la, be))
la, be = at(ID, S_END, ['lateral_id_mm', 'bend_id_mm'])
for a in np.radians(np.arange(10, 91, 10)):          # rolled lip, inside: the tested 'Roll' opening
    dr = 3 * (1 - np.cos(a)); secs.append((cE + ROLL * np.sin(a) * tE, nE, la + dr, be + dr))
secs.append((cE + (ROLL + 3.0) * tE, nE, la + 3, be + 3))
bore = loft(secs, 'tested bore')
body = boolean(BRepAlgoAPI_Cut, body, bore, 'bored')
if not BRepCheck_Analyzer(body).IsValid():
    from OCP.ShapeFix import ShapeFix_Shape
    fx = ShapeFix_Shape(body); fx.Perform(); body = fx.Shape(); log('shapefix: valid', BRepCheck_Analyzer(body).IsValid(), 'solids', nsol(body))
u = ShapeUpgrade_UnifySameDomain(body, True, True, True); u.Build(); body = u.Shape()

R_RIM = 'rolled into the lofts'; out = body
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
json.dump(dict(rim_fillet=R_RIM, vol=vol(out), v3_vol=vol(shp), s_cut=S_CUT, s_end=S_END, roll=ROLL,
               mouth_centre=(cE + ROLL * np.sin(np.radians(80)) * tE).tolist(), mouth_axis=tE.tolist()), open(pre + '_build.json', 'w'), indent=1)
log('wrote', pre)
