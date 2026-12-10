# Installed-airbox sensitivity for the Oval84 (Roll) vs the fitted v3 +10 (F).
# usage (cwd = fresh copy of the T29 study/ with ./engine built):
#   python -I installed.py <out.csv> <workers> main|split
# Same solver, case N, 1.0 mm intake grid, 3 mm exhaust, 16 cycles, as the
# study's finest runs. Each variant changes only what is listed in V.
import sys, csv, time, subprocess
sys.path.insert(0, '.')
from lipcheck import *            # run, long, np, cases, triple, withroll
from concurrent.futures import ThreadPoolExecutor
run.profile = long.extra = withroll

SLAB_H, PITCH = 52.0, 77.0        # reconstructed lid-to-filter height, bank pitch
A_SLOT = SLAB_H*PITCH             # per-cylinder approach channel, mm^2
D_SLOT = np.sqrt(4*A_SLOT/np.pi)  # 71.4 mm equivalent

def fmult(f):                     # filter k1 ~ 1/A, k2 ~ 1/A^2, matched at 0.07 kg/s
    return .15/(1-f) + .85/(1-f)**2

# Each variant: design, filter shadow fraction f, extra mouth K (mouth velocity),
# approach channel ('slot' = constant 52 x 77 mm per cylinder, 'horn' = half-cylinder
# spreading in the 52 mm slab) and its length, extra end length at mouth diameter
# (inertance of a lid gap or slab, mm), extra clean-volume loss (L), and whether the
# approach channel's own volume is taken out of the 0-D clean box.
D0 = dict(key='Roll', f=0., dK=0., ch=None, Ls=0., xadd=0., dvol=0., chvol=True)
def v(**k): return {**D0, **k}
V = {
 'F':        v(key='F'),
 'V2':       v(key='V2'),
 'Roll':     v(),
 'R_filter': v(f=.15),
 'R_mouthK': v(dK=.20),
 'R_end18':  v(xadd=18),
 'R_low':    v(f=.08, dK=.10, xadd=10),
 'R_mid':    v(f=.15, dK=.20, xadd=18),
 'R_high':   v(f=.25, dK=.35, xadd=25),
 'R_step45': v(f=.25, dK=.35, ch='slot', Ls=45),   # abrupt 1.8:1 step, worst case
 'F_lid':    v(key='F', dK=.15, xadd=15),
 'F_lid_hi': v(key='F', dK=.30, xadd=25),
}
# decomposition-only variants (run at a few speeds)
VX = {
 'R_end20':        v(xadd=20),
 'R_slot45':       v(ch='slot', Ls=45),
 'R_horn45':       v(ch='horn', Ls=45),
 'R_slot45_novol': v(ch='slot', Ls=45, chvol=False),
 'R_vol054':       v(dvol=.54),
 'R_slot20':       v(ch='slot', Ls=20),
 'R_end10':        v(xadd=10),
}
LOSS = .15                        # study's extra loss for styled stacks (long.py runs)

def channel(kind, Ls):
    """stations from the box-side end (x=0) to the mouth plane, with equivalent diameters"""
    d = np.linspace(0, Ls, 46)
    if kind == 'slot': A = np.full_like(d, A_SLOT)
    else: A = np.maximum(A_SLOT, np.pi*SLAB_H*(A_SLOT/(np.pi*SLAB_H) + (Ls-d)))
    return d, np.sqrt(4*A/np.pi), np.trapezoid(A, d)*1e-9

def duct2(key, c, grid, k, kind=None, Ls=0., xadd=0.):
    ext, dep, tb, rn, *_ = cases[c]
    ext = ext + xadd
    z, y = run.profile(key); ar, neck, pos = 0, 10, 84
    a = z >= 16.5
    x = np.r_[0, ext+z[-1]-z[a][::-1], ext+z[-1]-np.array([16.5, dep, dep-18, dep-45, dep-rn])]
    dia = np.r_[y[-1], y[a][::-1], np.interp(16.5, z, y), tb, 36, 36, 35]
    if kind:
        cx, cd, _ = channel(kind, Ls)
        x = np.r_[cx, x+Ls+1e-3]; dia = np.r_[cd, dia]
    assert np.all(np.diff(x) >= 0)   # the study profile repeats s=16.5; np.interp accepts it
    n = round(x[-1]/grid); areas = np.pi*.25e-6*np.interp(np.linspace(0, x[-1], n+1), x, dia)**2
    line = ' '.join(map(str, [n, x[-1]*.001/n, k, .12, (x[-1]-rn+31.5)*.001, *areas]))
    return line, f'{ar*1e-6} {(Ls+ext+z[-1]-pos)*.001} 0.008 {neck*.001} 1.6', 0.

ALL = {**V, **VX}
def solve(job):
    name, rpm, grid, cyc, eg = job
    p = ALL[name]; key = p['key']
    *_, ivc, di, ex, vol, temp = cases['N']
    styled = key in long.styles
    if styled: vol -= 3*long.lostvol(key)
    vol -= p['dvol']
    Dm = run.profile(key)[1][-1]
    km = .05 + (LOSS*(Dm/47.288)**4 if styled else 0) + p['dK']
    if p['ch']:
        _, cd, cv = channel(p['ch'], p['Ls'])
        if p['chvol']: vol -= min(3*cv, 3*A_SLOT*p['Ls']*1e-9)*1e3   # slab union, not 3 overlapping horns
        km *= (cd[0]/Dm)**4                                            # same pressure loss, quoted at x=0
    filt = 250*fmult(p['f'])
    lines = [' '.join(map(str, [rpm, cyc, eg*.001, ivc, di*.001, ex*.001, temp, vol*.001,
                                .002, .003037, .1146, 1.321, filt, 0]))]
    ducts, ports, ml = zip(*(duct2(key, 'N', grid, km, p['ch'], p['Ls'], p['xadd']) for _ in range(3)))
    lines += [*ducts, '1', '1', *ports, '0 0', '1', ' '.join(map(str, ml)), '0']
    r = subprocess.run(['./engine'], input='\n'.join(lines), capture_output=True, text=True, check=True)
    out = np.fromstring(r.stdout, sep=' ')
    assert len(out) == 22 and np.isfinite(out).all() and out[0] > 0, (job, r.stderr)
    return [name, rpm, grid, cyc, eg, round(filt, 1), round(km, 4), round(vol, 4), *out]

if __name__ == '__main__':
    out, w, which = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    if which == 'main':
        todo = [(n, r, 1.0, 16, 3) for n in V for r in range(3000, 12001, 250)]
    else:                                   # decomposition at a few speeds
        rp = [5500, 8250, 10500, 11500, 12000]
        todo = [(n, r, 1.0, 16, 3) for n in ['F', 'V2', 'Roll', *VX] for r in rp]
    todo.sort(key=lambda j: -1/j[1])          # slow low-rpm jobs first
    with open(out, 'w', newline='') as fo, ThreadPoolExecutor(w) as pool:
        wr = csv.writer(fo)
        wr.writerow(['variant', 'rpm', 'grid', 'cycles', 'ex_grid', 'filter_pa', 'k_entry', 'clean_m3x1e3'] + run.fields)
        t = time.time()
        for i, row in enumerate(pool.map(solve, todo)):
            wr.writerow(row)
            if i % 25 == 0 or i+1 == len(todo): fo.flush(); print(i+1, len(todo), round(time.time()-t), flush=True)
