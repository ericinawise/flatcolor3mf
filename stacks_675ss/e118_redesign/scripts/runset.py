# Run a set of upper designs (open box or installed) over chosen cases, grids and speeds.
# usage (cwd = T29 study copy): python -I runset.py <scripts_dir> <designs.json> <out.csv> <workers> <mode>
#   designs.json: {name: {dL, D1, w, r, turn, dK (extra entry K, all units), dK_outer (extra on units 1 and 3),
#                         f (filter shadow), xadd (end length, mm)}}; 'F' and 'V2' are the controls.
#   mode: main  = case N, 1.0 mm, 16 cycles, 3,000-12,000 every 250
#         refine = case N, 1.6 mm, 13 cycles, 10,000-12,000 every 250
#         band  = case N, 1.6 mm, 13 cycles, 9,000-12,000 every 250
#         cases = S/L/P/Q/X/Y, 1.6 mm, 13 cycles, 3,000-12,000 every 250
#         casesband = S/L/P/Q/X/Y, 1.6 mm, 13 cycles, 9,000-12,000 every 250
#         grid  = case N at 0.7 and 1.6 mm, seven speeds
#         full  = case N, 1.6 mm, 13 cycles, 3,000-12,000 every 250 (quick full curve)
import sys, os, csv, json, time
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, '.')
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import upper as U
DS = json.load(open(sys.argv[2])); out, W, mode = sys.argv[3], int(sys.argv[4]), sys.argv[5]
DS.setdefault('F', {}); DS.setdefault('V2', {})
def geom(name):
    p = DS[name]
    if name == 'F' or p.get('key') == 'F': return U.control() + (0.,)
    if name == 'V2': return U.v2() + (0.,)
    if 'profile_csv' in p:                       # as-built profile: v3 +10 bore to s 72, then (s, eqD) from the CAD sections
        import pandas as pd
        C = pd.read_csv(p['profile_csv']); k = C.s_mm.values > U.S0 + 0.5
        z = np.r_[U.fs[U.fs <= U.S0], C.s_mm.values[k]]; d = np.r_[U.fd[U.fs <= U.S0], C.equivalent_d_mm.values[k]]
        return z, d, U.bendK(z, d, p.get('turn', 0))
    z, d = U.profile(p['dL'], p['D1'], p.get('w', 0), p['r'], p.get('ba', 1.0))
    return z, d, U.bendK(z, d, p.get('turn', 0))
def job(j):
    name, case, rpm, grid, cyc, eg = j
    p = DS[name]; z, d, kb = geom(name)
    lost3 = 0. if name in ('F', 'V2') or p.get('key') == 'F' else 3*U.lostvol(z, d)
    lost3 += p.get('lost_extra', 0.)
    if 'lost3' in p: lost3 = p['lost3']                   # displaced clean-box volume from the CAD outline, L for three
    K = .05 + kb + p.get('dK', 0.); Ko = K + p.get('dK_outer', 0.)
    o = U.solve_geom(z, d, case, rpm, grid, cyc, eg, K, lost3, p.get('f', 0.), p.get('xadd', 0.), Ko)
    return [name, case, rpm, grid, cyc, eg, round(K, 4), round(Ko, 4), round(lost3, 4), round(float(z[-1]), 2), round(float(d[-1]), 2), *o]
names = list(DS)
if mode == 'main':
    todo = [(n, 'N', r, 1.0, 16, 3) for n in names for r in range(3000, 12001, 250)]
elif mode == 'refine':
    todo = [(n, 'N', r, 1.6, 13, 4.8) for n in names for r in range(10000, 12001, 250)]
elif mode == 'band':
    todo = [(n, 'N', r, 1.6, 13, 4.8) for n in names for r in range(9000, 12001, 250)]
elif mode == 'cases':
    todo = [(n, c, r, 1.6, 13, 4.8) for c in 'SLPQXY' for n in names for r in range(3000, 12001, 250)]
elif mode == 'casesband':
    todo = [(n, c, r, 1.6, 13, 4.8) for c in 'SLPQXY' for n in names for r in range(9000, 12001, 250)]
elif mode == 'full':
    todo = [(n, 'N', r, 1.6, 13, 4.8) for n in names for r in range(3000, 12001, 250)]
elif mode == 'grid':
    todo = [(n, 'N', r, g, 16, min(16, g*3)) for g in (0.7, 1.6) for n in names for r in (6000, 8250, 10000, 10500, 11000, 11500, 12000)]
todo.sort(key=lambda j: -1/j[2])
fresh = not os.path.exists(out)
if not fresh:
    done = {(r[0], r[1], int(r[2]), float(r[3])) for r in csv.reader(open(out)) if r and r[0] != 'name'}
    todo = [j for j in todo if (j[0], j[1], j[2], j[3]) not in done]
print('todo', len(todo), flush=True)
with open(out, 'a', newline='') as fo, ThreadPoolExecutor(W) as pool:
    wr = csv.writer(fo)
    if fresh: wr.writerow(['name', 'case', 'rpm', 'grid', 'cycles', 'ex_grid', 'K', 'K_outer', 'lost3_L', 's_mouth', 'D_mouth'] + U.fields)
    t = time.time()
    for i, row in enumerate(pool.map(job, todo)):
        wr.writerow(row)
        if i % 100 == 0 or i + 1 == len(todo): fo.flush(); print(i + 1, len(todo), round(time.time() - t), flush=True)
