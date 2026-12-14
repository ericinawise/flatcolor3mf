# usage: python -I place.py <part.stl> <centreline.csv> <bore.csv> <out.json>
# Mouth details and placement in the study's reconstructed airbox frame
# (forward from the earlier lip reference, height above the filter top), offset +8 registration.
import sys, json, numpy as np, pandas as pd, trimesh
from shapely.geometry import Point, MultiPoint
m = trimesh.load(sys.argv[1]); C = pd.read_csv(sys.argv[2])
s, d, x, z, nx, nz = np.loadtxt(sys.argv[3], delimiter=',', skiprows=1).T
aF = np.arctan2(-nz[-1], nx[-1]); th = aF - np.deg2rad(20); CF = np.array([x[-1], z[-1]])
R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
def box(P, offset=8.0): return (P - CF) @ R.T + [0, -4 + offset]
V = m.vertices; Q = box(V[:, [0, 2]]); Y = V[:, 1]
res = {}
last = C.iloc[-1]; c = last[['x', 'y', 'z']].values.astype(float); t = last[['tx', 'ty', 'tz']].values.astype(float)
proj = (V - c) @ t
res['tip_beyond_last_closed_section_mm'] = float(proj.max())
# sections every 1 mm from 30 mm before the last closed section to the tip, perpendicular to t
rows = []
for o in np.arange(-30, proj.max() + 0.01, 1.0):
    sec = m.section(plane_origin=c + o*t, plane_normal=t)
    if sec is None: continue
    y = np.array([0, 1., 0]); u = np.cross(y, t); T = np.eye(4); T[:3, 0] = u; T[:3, 1] = y; T[:3, 2] = t; T[:3, 3] = c + o*t
    pl, _ = sec.to_2D(to_2D=np.linalg.inv(T))
    pts = np.vstack([e for e in pl.discrete])
    polys = sorted([p for p in pl.polygons_closed if p is not None and p.is_valid], key=lambda p: p.area)
    ins = [p for p in polys if p.contains(Point(0, 0))]
    rows.append(dict(o=float(o), n_loops=len(polys), bore_area=float(ins[0].area) if ins else np.nan,
                     bore_h=float(np.ptp(np.array(ins[0].exterior.coords)[:, 0])) if ins else np.nan,
                     bore_w=float(np.ptp(np.array(ins[0].exterior.coords)[:, 1])) if ins else np.nan,
                     span_h=float(np.ptp(pts[:, 0])), span_w=float(np.ptp(pts[:, 1]))))
M = pd.DataFrame(rows); print(M.round(2).to_string(index=False))
res['mouth_sections'] = M.round(3).to_dict('list')
# placement
cq = box(c[[0, 2]]); tq = t[[0, 2]] @ R.T
res['last_section_centre_box'] = cq.round(2).tolist(); res['axis_box_deg_from_forward'] = float(np.degrees(np.arctan2(tq[1], tq[0])))
over = Q[:, 0] >= 48
res['max_forward'] = float(Q[:, 0].max()); res['max_height'] = float(Q[:, 1].max()); res['min_height_over_filter'] = float(Q[over, 1].min())
res['lowest_point_over_filter'] = [float(Q[over][np.argmin(Q[over, 1]), 0]), float(Q[over, 1].min())]
res['highest_point'] = [float(Q[np.argmax(Q[:, 1]), 0]), float(Q[:, 1].max())]
res['half_width_max'] = float(np.abs(Y).max())
# gap under the part, by forward station, over the filter (centre unit, lateral |y|<=w)
g = []
for f0 in np.arange(40, Q[:, 0].max() + 1, 4):
    k = (Q[:, 0] >= f0) & (Q[:, 0] < f0 + 4)
    if k.sum() == 0: continue
    g.append(dict(fwd=f0 + 2, low=float(Q[k, 1].min()), high=float(Q[k, 1].max()), half_w=float(np.abs(Y[k]).max())))
G = pd.DataFrame(g); print(G.round(1).to_string(index=False)); res['profile_over_filter'] = G.round(2).to_dict('list')
# plan-view footprint over the filter for the centre unit
pp = np.c_[Q[:, 0], Y][over & (Q[:, 1] < 52)]
hull = MultiPoint(pp[::7]).convex_hull
res['footprint_over_filter_mm2_one_unit_hull'] = float(hull.area)
json.dump(res, open(sys.argv[4], 'w'), indent=1)
print({k: v for k, v in res.items() if k not in ('mouth_sections', 'profile_over_filter')})
