import sys, json, numpy as np, trimesh
from shapely.geometry import Point
m = trimesh.load(sys.argv[1]); out = sys.argv[2]
print("watertight", m.is_watertight, "faces", len(m.faces), "vol", round(m.volume, 1))
def frame(n):
    n = n / np.linalg.norm(n)
    a = np.array([0, 1.0, 0]) if abs(n[1]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(a, n); u /= np.linalg.norm(u); v = np.cross(n, u)
    return u, v, n
def section(p, n):
    u, v, n = frame(n)
    T = np.eye(4); T[:3, 0] = u; T[:3, 1] = v; T[:3, 2] = n; T[:3, 3] = p
    s = m.section(plane_origin=p, plane_normal=n)
    if s is None: return None
    pl, M = s.to_2D(to_2D=np.linalg.inv(T))  # local coords: p at origin
    polys = pl.polygons_closed
    polys = [q for q in polys if q is not None and q.is_valid]
    inside = [q for q in polys if q.contains(Point(0, 0))]
    if not inside: return None
    inside.sort(key=lambda q: q.area)
    bore = inside[0]
    c = np.array(bore.centroid.coords[0])
    others = [q for q in polys if q is not bore]
    # wall: min distance from bore boundary to any other loop boundary
    wall = min([bore.exterior.distance(q.exterior) for q in others], default=np.nan)
    xy = np.array(bore.exterior.coords)
    r = np.hypot(xy[:, 0] - c[0], xy[:, 1] - c[1])
    return dict(A=bore.area, D=2 * np.sqrt(bore.area / np.pi), rmin=r.min(), rmax=r.max(), wall=wall,
                c3=p + u * c[0] + v * c[1], n=n, nloops=len(polys))
# pass 1: track
p = np.array([0, 0, 0.3]); n = np.array([0, 0, 1.0]); ds = 0.5
cs = []; rows = []
for k in range(600):
    r = section(p, n)
    if r is None: print("lost at", k, p); break
    c = r["c3"]; cs.append(c)
    if len(cs) > 4:
        t = cs[-1] - cs[-5]; t /= np.linalg.norm(t); n = 0.5 * n + 0.5 * t; n /= np.linalg.norm(n)
    rows.append(r)
    p = c + n * ds
    if r["D"] > 80: break
cs = np.array(cs)
# smooth centreline, arc length
from scipy.ndimage import gaussian_filter1d
csm = np.column_stack([gaussian_filter1d(cs[:, i], 4, mode="nearest") for i in range(3)])
seg = np.linalg.norm(np.diff(csm, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)])
tan = np.gradient(csm, s, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]
res = []
for i in range(len(csm)):
    r = section(csm[i], tan[i])
    if r is None: continue
    res.append(dict(s=float(s[i]), x=float(csm[i, 0]), y=float(csm[i, 1]), z=float(csm[i, 2]),
                    tx=float(tan[i, 0]), ty=float(tan[i, 1]), tz=float(tan[i, 2]),
                    D=float(r["D"]), rmin=float(r["rmin"]), rmax=float(r["rmax"]), wall=float(r["wall"]), nl=r["nloops"]))
json.dump(res, open(out, "w"))
for q in res[::6]:
    print(f"s={q['s']:6.1f} c=({q['x']:6.2f},{q['y']:5.2f},{q['z']:6.2f}) t=({q['tx']:.3f},{q['tz']:.3f}) D={q['D']:6.2f} r[{q['rmin']:.2f},{q['rmax']:.2f}] wall={q['wall']:.2f} nl={q['nl']}")
