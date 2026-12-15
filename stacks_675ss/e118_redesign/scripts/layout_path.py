# Centreline and cross-sections of a forward-swept upper in the study's reconstructed airbox frame.
# Box frame: X forward of the stock lip reference, H height above the filter top (lid at 52, filter from X 48).
# The base is the v3 +10 up to s = 72 (box point B0, heading 105.8 deg from forward).
# Path above s 72: straight a along the base heading -> arc radius Rc turning to heading th_e -> straight b -> bell.
import numpy as np
def base_frame(bore_csv):
    s, d, x, z, nx, nz = np.loadtxt(bore_csv, delimiter=',', skiprows=1).T
    aF = np.arctan2(-nz[-1], nx[-1]); th = aF - np.deg2rad(20); CF = np.array([x[-1], z[-1]])
    R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
    box = lambda P: (np.asarray(P) - CF) @ R.T + [0, 4]
    unbox = lambda Q: (np.asarray(Q) - [0, 4]) @ R + CF               # inverse (R orthonormal)
    i = np.argmin(abs(s - 72)); B0 = box([x[i], z[i]]); T0 = np.array([-nz[i], nx[i]]) @ R.T
    return dict(box=box, unbox=unbox, B0=B0, th0=np.arctan2(T0[1], T0[0]), R=R, CF=CF)
def path(B0, th0, a, Rc, th_e, b, bell, ds=0.5):
    """returns s (from 72), points (N,2), headings (N,) ; th in rad, turning clockwise from th0 to th_e"""
    pts = [np.array(B0, float)]; hs = [th0]; ss = [0.]
    def step(p, h, L):
        n = max(1, int(np.ceil(L/ds)))
        for _ in range(n):
            p = p + (L/n)*np.array([np.cos(h), np.sin(h)]); pts.append(p); hs.append(h); ss.append(ss[-1] + L/n)
        return p
    p = step(pts[0], th0, a)
    dth = th0 - th_e; n = max(2, int(np.ceil(Rc*abs(dth)/ds)))
    c = p + Rc*np.array([np.cos(th0 - np.pi/2), np.sin(th0 - np.pi/2)])    # centre to the right (clockwise turn)
    for k in range(1, n + 1):
        h = th0 - dth*k/n; q = c + Rc*np.array([np.cos(h + np.pi/2), np.sin(h + np.pi/2)])
        pts.append(q); hs.append(h); ss.append(ss[-1] + Rc*abs(dth)/n)
    p = pts[-1]
    p = step(p, th_e, b + bell)
    return np.array(ss), np.array(pts), np.array(hs)
def solve_ab(B0, th0, Rc, th_e, Lpath, Hend):
    """Pick a and b so the path (excluding nothing; Lpath includes the bell) ends at height Hend."""
    dth = th0 - th_e
    # arc rise for clockwise turn from th0 to th_e: Rc*(cos(th_e) - cos(th0))... computed numerically
    s, P, h = path(B0, th0, 0., Rc, th_e, 0., 0., ds=.2)
    rise_arc = P[-1, 1] - B0[1]; Larc = s[-1]
    # straight b at th_e also rises b*sin(th_e); straight a rises a*sin(th0)
    # unknowns a,b: a*sin(th0) + b*sin(th_e) = Hend - B0y - rise_arc ; a + b = Lpath - Larc
    A = np.array([[np.sin(th0), np.sin(th_e)], [1., 1.]]); rhs = np.array([Hend - B0[1] - rise_arc, Lpath - Larc])
    a, b = np.linalg.solve(A, rhs)
    return a, b, Larc
def outline_env(bore_csv, centreline_csv, s_from=72.):
    """Top and bottom of the E118's outer outline (bend plane) in the box frame, as functions of forward position.
    centreline_csv: the E118 review's geometry/centreline.csv (s, x, z, tx, tz, outer_bend)."""
    import pandas as pd
    F = base_frame(bore_csv); E = pd.read_csv(centreline_csv); E = E[E.s >= s_from]
    C = F['box'](np.c_[E.x, E.z]); T = np.c_[E.tx, E.tz] @ F['R'].T; N = np.c_[-T[:, 1], T[:, 0]]
    N *= np.sign(N[:, 1])[:, None]; hb = E.outer_bend.values[:, None]/2
    Pt, Pb = C + hb*N, C - hb*N
    X = np.arange(-40., 140., 0.25)
    def env(P, top):
        o = np.full(len(X), np.nan)
        for a, b in zip(P[:-1], P[1:]):
            if a[0] > b[0]: a, b = b, a
            k = (X >= a[0]) & (X <= b[0])
            if k.any():
                h = np.interp(X[k], [a[0], b[0] + 1e-9], [a[1], b[1]]); o[k] = np.fmax(o[k], h) if top else np.fmin(o[k], h)
        return o
    et, eb = env(Pt, True), env(Pb, False)
    return (lambda x: np.interp(x, X, et, left=np.nan, right=np.nan)), (lambda x: np.interp(x, X, eb, left=np.nan, right=np.nan)), X, et, eb
