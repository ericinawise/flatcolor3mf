# Parametric upper section on the E118 / v3 +10 base, in the T29 study's quasi-1D solver.
# The base (socket, throat, seal ring) is the study's v3 +10 bore up to s = 72 mm, unchanged.
# Above s = 72 the runner is described by:
#   dL   total centreline length change vs the v3 +10 (mouth at s = 136.28 + dL)
#   D1   equivalent round bore at the end of the body, where the bell starts (mm)
#   w    mid-body bulge (+) or waist (-) on top of a straight taper (mm)
#   r    bell (rolled lip) radius: adds 2r to the diameter over ba*r axially (ba = 1: quarter round)
#   turn bend angle the layout needs (deg); bend loss 0.15 dynamic heads per 100 deg at the bend's own bore
# usage: imported by screen.py / confirm.py, cwd = a copy of the T29 study/ with ./engine built
import sys, subprocess, functools
sys.path.insert(0, '.')
import numpy as np
import run, long
fs, fd = run.s, run.d
S0 = 72.0; D0 = float(np.interp(S0, fs, fd)); SF = float(fs[-1])          # 47.29 mm at s 72; F mouth at 136.28
cases = run.cases
def fmult(f): return .15/(1-f) + .85/(1-f)**2
@functools.lru_cache(None)
def profile(dL, D1, w, r, ba=1.0):
    Lt = SF + dL - S0; Lb = Lt - ba*r
    assert Lb > 8, (dL, r)
    t = np.linspace(0, 1, max(12, int(Lb)) + 1)[1:]
    body = D0 + (D1 - D0)*t + w*4*t*(1 - t)
    a = np.linspace(0, np.pi/2, 31)[1:]
    zb = S0 + Lb + ba*r*np.sin(a); db = D1 + 2*r*(1 - np.cos(a))
    base = fs <= S0
    z = np.r_[fs[base], S0 + Lb*t, zb]; d = np.r_[fd[base], body, db]
    return z, d
def control():                                   # the v3 +10 itself
    return fs, fd
def lostvol(z, d):                               # L, one unit, outside volume above s 72 minus the v3 +10's (2.5 mm wall)
    a = z >= S0; c = fs >= S0
    return (np.trapezoid((d[a] + 5)**2, z[a]) - np.trapezoid((fd[c] + 5)**2, fs[c]))*np.pi/4/1e6
def bendK(z, d, turn):                           # quoted at mouth velocity, as the solver's entry K
    if turn <= 0: return 0.
    Db = float(np.interp(S0 + .5*(z[-1] - S0), z, d))
    k_local = .15*turn/100
    return k_local*(d[-1]/Db)**4
def duct(z, y, c, grid, kk, xadd=0.):
    ext, dep, tb, rn, *_ = cases[c]; ext = ext + xadd
    ar, neck, pos = 0, 10, 84
    a = z >= 16.5
    x = np.r_[0, ext+z[-1]-z[a][::-1], ext+z[-1]-np.array([16.5, dep, dep-18, dep-45, dep-rn])]
    dia = np.r_[y[-1], y[a][::-1], np.interp(16.5, z, y), tb, 36, 36, 35]
    assert np.all(np.diff(x) >= 0)
    n = round(x[-1]/grid); areas = np.pi*.25e-6*np.interp(np.linspace(0, x[-1], n+1), x, dia)**2
    line = ' '.join(map(str, [n, x[-1]*.001/n, kk, .12, (x[-1]-rn+31.5)*.001, *areas]))
    return line, f'{ar*1e-6} {(ext+z[-1]-pos)*.001} 0.008 {neck*.001} 1.6', 0.
fields = run.fields
def solve_geom(z, d, case, rpm, grid, cyc, eg, K, lost3=0., f=0., xadd=0., K_outer=None):
    """K: entry K at mouth velocity for the centre unit; K_outer for units 1 and 3 (default = K)."""
    *_, ivc, di, ex, vol, temp = cases[case]
    vol -= lost3
    filt = 250*fmult(f)
    lines = [' '.join(map(str, [rpm, cyc, eg*.001, ivc, di*.001, ex*.001, temp, vol*.001, .002, .003037, .1146, 1.321, filt, 0]))]
    ks = [K if K_outer is None else K_outer, K, K if K_outer is None else K_outer]
    ducts, ports, ml = zip(*(duct(z, d, case, grid, k, xadd) for k in ks))
    lines += [*ducts, '1', '1', *ports, '0 0', '1', ' '.join(map(str, ml)), '0']
    r = subprocess.run(['./engine'], input='\n'.join(lines), capture_output=True, text=True, check=True)
    out = np.fromstring(r.stdout, sep=' ')
    assert len(out) == 22 and np.isfinite(out).all() and out[0] > 0, r.stderr
    return out
def v2():
    return tuple(np.loadtxt('V2.csv', skiprows=1, delimiter=',', usecols=(0, 1)).T)
