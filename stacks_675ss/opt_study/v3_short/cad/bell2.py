import sys, json, numpy as np, trimesh
from shapely.geometry import Point
m = trimesh.load(sys.argv[1])
d = np.array([0.816, 0, 0.578]); d /= np.linalg.norm(d)
P0 = np.array([24.53, 0, 104.11]) + np.array(json.load(open(sys.argv[2]))["delta"]) if len(sys.argv) > 2 else np.array([24.53, 0, 104.11])   # bell axis location (cyl face 104)
u = np.array([0, 1.0, 0]); v = np.cross(d, u)
for a in np.arange(0, 22, 0.5):
    p = P0 + a * d
    T = np.eye(4); T[:3, 0] = u; T[:3, 1] = v; T[:3, 2] = d; T[:3, 3] = p
    s = m.section(plane_origin=p, plane_normal=d)
    if s is None: print(a, "none"); continue
    pl, _ = s.to_2D(to_2D=np.linalg.inv(T))
    polys = [q for q in pl.polygons_closed if q is not None and q.is_valid]
    ins = sorted([q for q in polys if q.contains(Point(0, 0))], key=lambda q: q.area)
    if not ins: print(f"a={a:5.1f} no loop; loops={len(polys)}"); continue
    b = ins[0]; c = np.array(b.centroid.coords[0]); xy = np.array(b.exterior.coords); r = np.hypot(*(xy - c).T)
    print(f"a={a:5.1f} D={2*np.sqrt(b.area/np.pi):6.2f} r[{r.min():.2f},{r.max():.2f}] off=({c[0]:.2f},{c[1]:.2f}) loops={len(polys)} contain={len(ins)}")
