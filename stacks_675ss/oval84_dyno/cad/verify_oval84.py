"""Check the Oval84 part: mesh, STEP read-back, bore vs the tested ID, walls, and that the v3 base is untouched.
usage: python verify_oval84.py part.stl part.step v3.stl oval_id.csv out.json"""
import sys, json, numpy as np, pandas as pd, trimesh
from shapely.geometry import Point
fstl, fstep, fv3, fid, out = sys.argv[1:6]
m = trimesh.load(fstl); v3 = trimesh.load(fv3); ID = pd.read_csv(fid)
res = dict(watertight=bool(m.is_watertight), bodies=len(m.split(only_watertight=False)), stl_volume=float(m.volume),
           bounds=m.bounds.round(2).tolist())
# STEP read-back
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
r = STEPControl_Reader(); r.ReadFile(fstep); r.TransferRoots(); sh = r.OneShape()
n = 0; e = TopExp_Explorer(sh, TopAbs_SOLID)
while e.More(): n += 1; e.Next()
g = GProp_GProps(); BRepGProp.VolumeProperties_s(sh, g)
res.update(step_solids=n, step_valid=bool(BRepCheck_Analyzer(sh).IsValid()), step_volume=float(g.Mass()))
Y = np.array([0, 1.0, 0])
def frame(s):
    x, z, nx, nz = [np.interp(s, ID.s_mm, ID[c]) for c in ['x_mm', 'z_mm', 'nx', 'nz']]
    nn = np.array([nx, 0, nz]); nn /= np.linalg.norm(nn); return np.array([x, 0, z]), np.array([-nn[2], 0, nn[0]]), nn
rows = []
for s in np.r_[np.arange(16, 220, 2.0), 219.5]:
    c, t, nn = frame(s)
    sec = m.section(plane_origin=c, plane_normal=t)
    if sec is None: continue
    T = np.eye(4); T[:3, 0] = nn; T[:3, 1] = Y; T[:3, 2] = t; T[:3, 3] = c
    pl, _ = sec.to_2D(to_2D=np.linalg.inv(T))
    polys = [q for q in pl.polygons_closed if q is not None and q.is_valid]
    ins = sorted([q for q in polys if q.contains(Point(0, 0))], key=lambda q: q.area)
    if not ins: continue
    bore = ins[0]; xy = np.array(bore.exterior.coords)
    bend_w = xy[:, 0].max() - xy[:, 0].min(); lat_w = xy[:, 1].max() - xy[:, 1].min()
    others = [q for q in polys if q is not bore]
    wall = min([bore.exterior.distance(q.exterior) for q in others], default=np.nan)
    tl, tb, te = [np.interp(s, ID.s_mm, ID[k]) for k in ['lateral_id_mm', 'bend_id_mm', 'equivalent_d_mm']]
    rows.append(dict(s=float(s), lat=float(lat_w), bend=float(bend_w), lat_t=float(tl), bend_t=float(tb),
                     eqD=float(2 * np.sqrt(bore.area / np.pi)), eqD_t=float(te), wall=float(wall)))
B = pd.DataFrame(rows)
B['err'] = np.maximum(abs(B.lat - B.lat_t), abs(B.bend - B.bend_t))
res['bore_max_err_mm'] = float(B.err.max()); res['bore_max_err_s'] = float(B.s[B.err.idxmax()])
res['eqD_max_err_mm'] = float(abs(B.eqD - B.eqD_t).max())
res['min_wall_mm'] = float(B.wall.min()); res['min_wall_s'] = float(B.s[B.wall.idxmin()])
B.round(3).to_csv(out.replace('.json', '_bore.csv'), index=False)
# base untouched: v3 outer-surface samples below the s 72 cut must lie on the new part
c72, t72, _ = frame(72.0)
cl = np.array([frame(s)[0] for s in np.arange(0, 72.5, 0.25)]); cl[:58] = [[0, 0, z] for z in np.arange(0, 14.5, 0.25)]
pts, fi = trimesh.sample.sample_surface_even(v3, 40000)
below = (pts - c72) @ t72 < -0.3
d = np.min(np.linalg.norm(pts[below][:, None, :] - cl[None], axis=2), axis=1)
sv = np.array([np.interp(np.argmin(np.linalg.norm(p - cl, axis=1)) * 0.25, ID.s_mm, ID.equivalent_d_mm) for p in pts[below]])
outer = d > np.maximum(sv / 2, 22.4) + 1.6          # clear of the bore and the plug skin: socket, flanges, key, groove, ring
q = pts[below][outer]
_, dist, _ = trimesh.proximity.closest_point(m, q)
res.update(base_samples=int(len(q)), base_dev_max_mm=float(dist.max()), base_dev_p99_mm=float(np.percentile(dist, 99)),
           base_dev_over_0p05=int((dist > 0.05).sum()))
far = q[dist > 0.05]
res['base_dev_points'] = far[:10].round(2).tolist()
json.dump(res, open(out, 'w'), indent=1); print(json.dumps(res, indent=1))
print(B.iloc[::8].round(2).to_string(index=False))
