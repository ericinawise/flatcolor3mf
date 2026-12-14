# usage: python -I march.py <part.stl> <out.csv>
# March the bore centreline from the throat: slice normal to the local tangent, take the
# smallest closed loop around the guess point, move to its centroid, update the tangent.
import sys, numpy as np, trimesh, pandas as pd
from shapely.geometry import Point
m = trimesh.load(sys.argv[1])
def frame(c, t):
    t = t/np.linalg.norm(t); y = np.array([0, 1., 0]); y -= t*(t @ y); y /= np.linalg.norm(y)
    u = np.cross(y, t); T = np.eye(4); T[:3, 0] = u; T[:3, 1] = y; T[:3, 2] = t; T[:3, 3] = c; return T
def cut(c, t):
    sec = m.section(plane_origin=c, plane_normal=t)
    if sec is None: return None
    T = frame(c, t); pl, _ = sec.to_2D(to_2D=np.linalg.inv(T))
    polys = [p for p in pl.polygons_closed if p is not None and p.is_valid]
    ins = sorted([p for p in polys if p.contains(Point(0, 0))], key=lambda p: p.area)
    if not ins: return None
    b = ins[0]; xy = np.array(b.exterior.coords)
    cen = np.array(b.centroid.coords[0]); c3 = T[:3, :3] @ np.r_[cen, 0] + c
    others = [p for p in polys if p is not b]
    wall = min([b.exterior.distance(p.exterior) for p in others], default=np.nan)
    outer = ins[1] if len(ins) > 1 else None
    return dict(c=c3, area=b.area, bend=np.ptp(xy[:, 0]), lat=np.ptp(xy[:, 1]), wall=wall,
                outer_bend=np.ptp(np.array(outer.exterior.coords)[:, 0]) if outer else np.nan,
                outer_lat=np.ptp(np.array(outer.exterior.coords)[:, 1]) if outer else np.nan)
rows = []; c = np.array([0, 0, 14.5]); t = np.array([0, 0, 1.]); s = 14.5; ds = 0.5
hist = [c.copy()]
def rec(s, c, t, r):
    rows.append(dict(s=s, x=c[0], y=c[1], z=c[2], tx=t[0], ty=t[1], tz=t[2], **{k: v for k, v in r.items() if k != 'c'}))
rec(s, c, t, cut(c, t))
why = 'max length'
while s < 450:
    r = None
    for tt in (t,):
        for step in (ds, ds/2, ds*2):
            g = c + step*tt; r = cut(g, tt)
            if r is not None: break
        if r is not None: break
    if r is None: why = f'no closed bore loop at s={s+ds:.1f}'; break
    if r['area'] > 2.5*rows[-1]['area']: why = f'area jump {rows[-1]["area"]:.0f}->{r["area"]:.0f} at s={s+step:.1f}'; break
    cn = r['c']; s += np.linalg.norm(cn - c); c = cn; hist.append(c.copy())
    H = np.array(hist[-13:])
    if len(H) >= 5:
        u, sv, vt = np.linalg.svd(H - H.mean(0)); d = vt[0]
        if d @ t < 0: d = -d
        t = 0.5*t + 0.5*d; t /= np.linalg.norm(t)
    rec(s, c, t, r)
print('stop:', why)
D = pd.DataFrame(rows); D['eqD'] = 2*np.sqrt(D.area/np.pi)
D.round(4).to_csv(sys.argv[2], index=False)
print(D.iloc[::10][['s', 'x', 'z', 'tx', 'tz', 'eqD', 'bend', 'lat', 'wall']].round(2).to_string(index=False))
print('last', D.iloc[-1].round(3).to_dict())
