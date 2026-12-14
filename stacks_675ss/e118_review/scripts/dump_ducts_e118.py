# usage (cwd = study copy): python -I dump_ducts_e118.py <e118sim.py> <centreline.csv> <out.json>
import sys, json, numpy as np
sys.path.insert(0, '.'); drv, cl, out = sys.argv[1:4]; sys.argv = ['x', cl]
exec(open(drv).read().split('if __name__')[0])
res = {}
for lab, key in {'F': 'F', 'V2': 'V2', 'Oval84': 'Roll', 'E118': 'E118'}.items():
    line, port, ml = duct2(key, 'N', 1.0, 0.05)
    v = line.split(); n = int(v[0]); dx = float(v[1]); areas = np.array(v[5:], float)
    res[lab] = dict(key=key, n=n, dx=dx, faces_m2=areas.tolist(), length_m=n*dx,
                    mouth_d_mm=float(2e3*np.sqrt(areas[0]/np.pi)), min_d_mm=float(2e3*np.sqrt(areas.min()/np.pi)))
    print(lab, round(n*dx*1e3, 1), 'mm', round(res[lab]['mouth_d_mm'], 1))
json.dump(res, open(out, 'w'))
