# usage: python -I basecheck.py <part.stl> <v3.stl>
# Compare the part with the v3 below given heights, both ways, and print horizontal bore sections.
import sys, numpy as np, trimesh
from shapely.geometry import Point
m = trimesh.load(sys.argv[1]); v3 = trimesh.load(sys.argv[2])
print('v3 bounds', v3.bounds.round(2).tolist(), 'vol', round(v3.volume/1000, 2))
nf = np.array([0.14409, 0, 0.98956])
pts, _ = trimesh.sample.sample_surface_even(v3, 60000)
for top in (40, 55, 62, 64, 66, 70):
    q = pts[(pts @ nf) < top]
    _, d, _ = trimesh.proximity.closest_point(m, q)
    print(f'v3 surface below flange-normal {top}: n={len(q)} max dev {d.max():.3f} p99 {np.percentile(d,99):.3f} over0.1 {(d>0.1).sum()}')
p2, _ = trimesh.sample.sample_surface_even(m, 60000)
for top in (40, 55, 62):
    q = p2[(p2 @ nf) < top]
    _, d, _ = trimesh.proximity.closest_point(v3, q)
    print(f'part surface below {top}: n={len(q)} max dev {d.max():.3f} p99 {np.percentile(d,99):.3f} over0.1 {(d>0.1).sum()}')
for z in (5, 15, 30, 45, 60, 70, 80):
    for name, mesh in (('part', m), ('v3', v3)):
        sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if sec is None: print(z, name, 'none'); continue
        pl, T = sec.to_2D(to_2D=np.eye(4))
        polys = sorted([p for p in pl.polygons_closed if p is not None], key=lambda p: p.area)
        print(z, name, [(round(p.area), np.round(p.centroid.coords[0], 2).tolist(), np.round(np.ptp(np.array(p.exterior.coords), 0), 2).tolist()) for p in polys[:3]])
