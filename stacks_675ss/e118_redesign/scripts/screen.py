# Open-box screen of the parametric upper (case N, 1.6 mm grid, 13 cycles) over 10,000-12,000 rpm.
# usage (cwd = T29 study copy): python -I screen.py <scripts_dir> <out.csv> <workers> [grid] [cycles]
import sys, os, csv, time, itertools
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, '.')
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import upper as U
out, W = sys.argv[2], int(sys.argv[3])
G = float(sys.argv[4]) if len(sys.argv) > 4 else 1.6
CY = int(sys.argv[5]) if len(sys.argv) > 5 else 13
EG = min(16, G*3)
RPM = list(range(10000, 12001, 250))
def turn_for(dL): return 0 if dL <= 10 else (60 if dL <= 30 else 100)
designs = {}
for dL, D1, w, r in itertools.product(range(-20, 121, 10), (46, 49, 52, 55, 58), (-3, 0, 3), (6, 10)):
    designs[f'U{dL:+04d}_D{D1}_w{w:+d}_r{r}'] = (dL, D1, w, r, turn_for(dL))
designs['P0'] = (0, 52.7, 0, 6.7, 0)             # parametric copy of the v3 +10 upper
def geom(name):
    if name == 'F': return U.control() + (0.,)
    if name == 'V2': return U.v2() + (0.,)
    dL, D1, w, r, turn = designs[name]
    z, d = U.profile(dL, D1, w, r)
    return z, d, U.bendK(z, d, turn)
def job(j):
    name, rpm = j
    z, d, kb = geom(name)
    lost3 = 0. if name in ('F', 'V2') else 3*U.lostvol(z, d)
    o = U.solve_geom(z, d, 'N', rpm, G, CY, EG, .05 + kb, lost3*1e3/1e3)
    return [name, rpm, G, CY, round(.05 + kb, 4), round(lost3, 4), round(float(z[-1]), 2), round(float(d[-1]), 2), *o]
todo = [(n, r) for n in ['F', 'V2', 'P0'] + [k for k in designs if k != 'P0'] for r in RPM]
fresh = not os.path.exists(out)
if not fresh:
    done = {(row[0], int(row[1])) for row in csv.reader(open(out)) if row and row[0] != 'name'}
    todo = [j for j in todo if j not in done]
print('todo', len(todo), flush=True)
with open(out, 'a', newline='') as fo, ThreadPoolExecutor(W) as pool:
    wr = csv.writer(fo)
    if fresh: wr.writerow(['name', 'rpm', 'grid', 'cycles', 'K', 'lost3_L', 's_mouth', 'D_mouth'] + U.fields)
    t = time.time()
    for i, row in enumerate(pool.map(job, todo)):
        wr.writerow(row)
        if i % 100 == 0 or i + 1 == len(todo): fo.flush(); print(i + 1, len(todo), round(time.time() - t), flush=True)
