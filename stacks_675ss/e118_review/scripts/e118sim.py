# E118 vs v3 +10 (F), stock approximation (V2) and Oval84 (Roll) in the T29 solver.
# usage (cwd = a copy of the T29 study/ with ./engine built):
#   python -I e118sim.py <centreline.csv> <out.csv> <workers> main|cases|grid|loss
import sys, csv, time, subprocess
sys.path.insert(0, '.')
from lipcheck import *            # run, long, np, cases, triple, withroll
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
C = pd.read_csv(sys.argv[1])
fs, fd = run.s, run.d                                          # v3 +10 (FS10 +1) bore from the study
k = C.s > 72.5
E_s = np.r_[fs[fs <= 72], C.s[k].values]; E_d = np.r_[fd[fs <= 72], C.eqD[k].values]
def prof(key):
    if key == 'E118': return E_s, E_d
    return withroll(key)
run.profile = long.extra = prof
LOST_E118 = 0.8733                                             # L, three units, from the mesh (volume_filter.json)
BEND = .15                                                     # study's extra bend loss at 47.288 mm
def fmult(f): return .15/(1-f) + .85/(1-f)**2
D0 = dict(key='E118', entry=.50, conf=0., outer=0., f=0., xadd=0., case='N')
def v(**kw): return {**D0, **kw}
V = {
 'F':          v(key='F'),
 'V2':         v(key='V2'),
 'Roll':       v(key='Roll'),
 'R_mid':      v(key='Roll', conf=.20, f=.15, xadd=18),         # Oval84 installed, mid case of the earlier study
 'E118_bell':  v(entry=.05),                                     # E118 runner with a proper bellmouth (hypothetical)
 'E118':       v(),                                              # as drawn: sharp 1 mm chamfered slot lip, open box
 'E118_filter':v(f=.06),
 'E118_end14': v(xadd=14),
 'E118_low':   v(entry=.35, conf=.05, outer=0.,  f=.02, xadd=8),
 'E118_mid':   v(entry=.50, conf=.10, outer=.05, f=.06, xadd=14),
 'E118_high':  v(entry=.70, conf=.20, outer=.15, f=.15, xadd=20),
}
def entryK(p, cyl):
    key = p['key']; Dm = run.profile(key)[1][-1]
    if key in ('F', 'V2'): base = .05
    elif key == 'Roll': base = .05 + BEND*(Dm/47.288)**4
    else: base = p['entry'] + BEND*(Dm/47.288)**4
    return base + p['conf'] + (p['outer'] if cyl != 1 else 0.)
def duct2(key, c, grid, kk, xadd=0.):
    ext, dep, tb, rn, *_ = cases[c]; ext = ext + xadd
    z, y = run.profile(key); ar, neck, pos = 0, 10, 84
    a = z >= 16.5
    x = np.r_[0, ext+z[-1]-z[a][::-1], ext+z[-1]-np.array([16.5, dep, dep-18, dep-45, dep-rn])]
    dia = np.r_[y[-1], y[a][::-1], np.interp(16.5, z, y), tb, 36, 36, 35]
    assert np.all(np.diff(x) >= 0)
    n = round(x[-1]/grid); areas = np.pi*.25e-6*np.interp(np.linspace(0, x[-1], n+1), x, dia)**2
    line = ' '.join(map(str, [n, x[-1]*.001/n, kk, .12, (x[-1]-rn+31.5)*.001, *areas]))
    return line, f'{ar*1e-6} {(ext+z[-1]-pos)*.001} 0.008 {neck*.001} 1.6', 0.
def solve(job):
    name, case, rpm, grid, cyc, eg = job
    p = V[name] if name in V else EXTRA[name]; key = p['key']
    *_, ivc, di, ex, vol, temp = cases[case]
    if key == 'Roll': vol -= 3*long.lostvol('Roll')
    if key == 'E118': vol -= LOST_E118
    filt = 250*fmult(p['f'])
    lines = [' '.join(map(str, [rpm, cyc, eg*.001, ivc, di*.001, ex*.001, temp, vol*.001, .002, .003037, .1146, 1.321, filt, 0]))]
    ks = [entryK(p, c) for c in range(3)]
    ducts, ports, ml = zip(*(duct2(key, case, grid, ks[c], p['xadd']) for c in range(3)))
    lines += [*ducts, '1', '1', *ports, '0 0', '1', ' '.join(map(str, ml)), '0']
    r = subprocess.run(['./engine'], input='\n'.join(lines), capture_output=True, text=True, check=True)
    out = np.fromstring(r.stdout, sep=' ')
    assert len(out) == 22 and np.isfinite(out).all() and out[0] > 0, (job, r.stderr)
    return [name, case, rpm, grid, cyc, eg, round(filt, 1), round(ks[1], 4), round(ks[0], 4), round(vol, 4), *out]
EXTRA = {'E118_K25': v(entry=.25), 'E118_K80': v(entry=.80), 'E118_bend05': v(), 'E118_bend30': v()}
if __name__ == '__main__':
    out, w, which = sys.argv[2], int(sys.argv[3]), sys.argv[4]
    R = range(3000, 12001, 250)
    if which == 'main':
        todo = [(n, 'N', r, 1.0, 16, 3) for n in V for r in R]
    elif which == 'cases':                       # the study's other engine assumption sets, 1.6 mm grid
        todo = [(n, c, r, 1.6, 13, 4.8) for c in ['S', 'L', 'P', 'Q', 'X', 'Y'] for n in ['F', 'V2', 'Roll', 'E118'] for r in R]
    elif which == 'grid':
        todo = [(n, 'N', r, g, 16, min(16, g*3)) for g in (0.7, 1.6) for n in ['F', 'V2', 'Roll', 'E118'] for r in (8000, 8250, 10000, 10500, 11000, 11500, 12000)]
    elif which == 'loss':
        todo = [(n, 'N', r, 1.0, 16, 3) for n in ['E118_K25', 'E118_K80'] for r in range(3000, 12001, 500)]
    todo.sort(key=lambda j: (-1/j[2]))
    import os
    fresh = not os.path.exists(out)
    if not fresh:                                # resume: skip jobs already written
        done = {(r[0], r[1], int(r[2]), float(r[3])) for r in csv.reader(open(out)) if r and r[0] != 'variant'}
        todo = [j for j in todo if (j[0], j[1], j[2], j[3]) not in done]
    with open(out, 'a', newline='') as fo, ThreadPoolExecutor(w) as pool:
        wr = csv.writer(fo)
        if fresh: wr.writerow(['variant', 'case', 'rpm', 'grid', 'cycles', 'ex_grid', 'filter_pa', 'k_centre', 'k_outer', 'clean_m3x1e3'] + run.fields)
        t = time.time()
        for i, row in enumerate(pool.map(solve, todo)):
            wr.writerow(row)
            if i % 50 == 0 or i+1 == len(todo): fo.flush(); print(i+1, len(todo), round(time.time()-t), flush=True)
