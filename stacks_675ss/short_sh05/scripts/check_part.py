# Mesh checks for a new upper on the v3 +10 base.
# usage: python -I check_part.py <part.stl> <design_id.csv> <design_upper.csv> <v3 +10 stl> <out_bore_check.csv>
#   - watertight, volume, number of bodies
#   - bore: equivalent diameter of the STL's inner loop vs the design, every 2 mm along the centreline
#   - outside: section size vs the design (above s 72) and vs the v3 +10 part (below s 72, where it must match)
import sys, numpy as np, pandas as pd, trimesh, shapely.geometry as sg
fp, fid, fup, fv3, fo = sys.argv[1:6]
m = trimesh.load(fp); v3 = trimesh.load(fv3)
print('watertight', m.is_watertight, '| volume cm3 %.1f' % (m.volume/1000), '| bodies', len(m.split(only_watertight=False)))
ID = pd.read_csv(fid); UP = pd.read_csv(fup)
def frame(s):
    x, z, nx, nz = [np.interp(s, ID.s_mm, ID[c]) for c in ('x_mm', 'z_mm', 'nx', 'nz')]
    n = np.array([nx, 0, nz]); n /= np.linalg.norm(n); return np.array([x, 0, z]), np.array([-n[2], 0, n[0]])
def section(mesh, s):
    c, t = frame(s); sec = mesh.section(plane_origin=c, plane_normal=t)
    if sec is None: return np.nan, (np.nan, np.nan)
    P2, T = sec.to_2D(); cen = sg.Point(*trimesh.transform_points(c[None], np.linalg.inv(T))[0, :2])
    holes = [h for p in P2.polygons_full for h in p.interiors if sg.Polygon(h).contains(cen)]
    outer = [p for p in P2.polygons_full if any(sg.Polygon(h).contains(cen) for h in p.interiors)]
    eq = np.sqrt(4*sg.Polygon(holes[0]).area/np.pi) if holes else np.nan
    if outer: b = np.array(outer[0].exterior.coords); w = tuple(sorted(b.max(0) - b.min(0)))
    else: w = (np.nan, np.nan)
    return eq, w
s_t = float(UP.s_mm[UP.lip_rim_extent > 0].min())
rows = []
for s in np.r_[np.arange(16, s_t - 0.4, 2.0), s_t - 0.5]:
    eq, w = section(m, s); de = float(np.interp(s, ID.s_mm, ID.equivalent_d_mm))
    row = dict(s_mm=round(s, 2), design_eqD=round(de, 3), stl_eqD=round(eq, 3), err=round(eq - de, 3), stl_out_small=round(w[0], 2), stl_out_large=round(w[1], 2))
    if s >= 72:
        row['design_out_small'], row['design_out_large'] = sorted([float(np.interp(s, UP.s_mm, UP.bend_od_mm)), float(np.interp(s, UP.s_mm, UP.lateral_od_mm))])
    else:
        _, wv = section(v3, s); row['v3_out_small'], row['v3_out_large'] = round(wv[0], 2), round(wv[1], 2)
    rows.append(row)
B = pd.DataFrame(rows); B.to_csv(fo, index=False)
print('bore: %d stations, largest |error| %.3f mm eqD (at s %.1f)' % (len(B), B.err.abs().max(), B.s_mm[B.err.abs().idxmax()]))
lo = B[B.s_mm < 72].dropna(subset=['v3_out_small'])
print('base below s 72 vs v3 +10 part: largest outside difference %.2f mm over %d stations' %
      (np.nanmax(np.abs(np.r_[lo.stl_out_small - lo.v3_out_small, lo.stl_out_large - lo.v3_out_large])), len(lo)))
hi = B[B.s_mm >= 72]
print('upper outside vs design: largest difference %.2f mm' %
      np.nanmax(np.abs(np.r_[hi.stl_out_small - hi.design_out_small, hi.stl_out_large - hi.design_out_large])))
# mouth: largest outside size from the mesh, in the plane of the rim
ax = np.array([np.interp(ID.s_mm.iloc[-1], ID.s_mm, ID[c]) for c in ('nx', 'nz')]); tang = np.array([-ax[1], 0, ax[0]])
P = m.vertices; c, _ = frame(float(ID.s_mm.iloc[-1])); dist = (P - c) @ (tang/np.linalg.norm(tang))
k = dist > -6; Q = P[k] - c; Q = Q - np.outer(Q @ (tang/np.linalg.norm(tang)), tang/np.linalg.norm(tang))
print('mouth outside, largest across: %.2f mm' % (2*np.sqrt((Q**2).sum(1)).max()))
