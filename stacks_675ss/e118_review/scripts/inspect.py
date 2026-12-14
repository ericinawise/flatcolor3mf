# usage: python -I inspect.py <stl>
import sys, numpy as np, trimesh
m = trimesh.load(sys.argv[1], force='mesh')
print('faces', len(m.faces), 'verts', len(m.vertices))
print('bbox min', m.bounds[0].round(2), 'max', m.bounds[1].round(2), 'extent', m.extents.round(2))
print('watertight', m.is_watertight, 'winding', m.is_winding_consistent, 'volume_cm3', round(m.volume/1000, 2) if m.is_watertight else None)
b = m.split(only_watertight=False)
print('bodies', len(b))
for i, x in enumerate(sorted(b, key=lambda q: -len(q.faces))[:6]):
    print(i, len(x.faces), x.bounds[0].round(1), x.bounds[1].round(1), x.is_watertight, round(x.volume/1000, 2) if x.is_watertight else None)
