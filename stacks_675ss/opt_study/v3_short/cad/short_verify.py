"""Bore and wall of a shortened, re-bored part vs its target, along the tracked centreline and the moved bell axis.
usage: python -I short_verify.py prof.json centreline.json target.json part.stl out.json"""
import sys, json, numpy as np, trimesh
from shapely.geometry import Point
P = json.load(open(sys.argv[1])); C = json.load(open(sys.argv[2])); T = json.load(open(sys.argv[3])); m = trimesh.load(sys.argv[4])
L = C["L"]; X0 = 126.92 + L
S = np.array([q["s"] for q in P]); D = np.array([q["D"] for q in P]); W = np.array([q["wall"] for q in P], float)
x = X0 - S; tD = np.interp(x, T["x"], T["D"], left=np.nan, right=np.nan)
ok = (x > 16) & (x < 100) & np.isfinite(tD)
rows = [dict(x=float(a), D=float(b), target=float(c), wall=None if not np.isfinite(w) else float(w)) for a, b, c, w in zip(x[ok], D[ok], tD[ok], W[ok])]
d = np.array([0.816, 0, 0.578]); d /= np.linalg.norm(d); P0 = np.array([24.53, 0, 104.11]) + np.array(C["delta"])
u = np.array([0, 1.0, 0]); v = np.cross(d, u); bell = []
for a in np.arange(0, 17, 0.5):
    p = P0 + a * d; Tm = np.eye(4); Tm[:3, 0] = u; Tm[:3, 1] = v; Tm[:3, 2] = d; Tm[:3, 3] = p
    s = m.section(plane_origin=p, plane_normal=d)
    pl, _ = s.to_2D(to_2D=np.linalg.inv(Tm))
    ins = sorted([q for q in pl.polygons_closed if q is not None and q.is_valid and q.contains(Point(0, 0))], key=lambda q: q.area)
    if ins:
        bell.append(dict(x=float(17.15 - a), D=float(2 * np.sqrt(ins[0].area / np.pi)), target=float(np.interp(17.15 - a, T["x"], T["D"]))))
eb = np.array([r["D"] - r["target"] for r in rows]); ee = np.array([r["D"] - r["target"] for r in bell])
wv = np.array([r["wall"] for r in rows if r["wall"] is not None])
res = dict(bend_err_mean=float(eb.mean()), bend_err_max=float(abs(eb).max()), bell_err_max=float(abs(ee).max()), min_wall=float(wv.min()), n=len(rows), rows=rows, bell=bell)
json.dump(res, open(sys.argv[5], "w"), indent=0)
print(f"bore vs target, x 16-100: mean {eb.mean():+.3f}, max |err| {abs(eb).max():.3f} ({len(rows)} sections); bell x 0.6-17: max |err| {abs(ee).max():.3f}; min wall {wv.min():.2f}")
