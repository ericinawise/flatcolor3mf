# Outer outline (bend plane) of a design vs the E118 as drawn, both in the study's box frame.
# Box frame: X forward, H height above the filter top. Reports, at each forward position, the top and bottom of
# each outline, so "no taller than the E118 and no closer to the filter" can be checked point by point.
# usage: python -I outline_compare.py <bore.csv> <e118_centreline.csv> <sections_box.csv> [out.csv]
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from layout_path import base_frame
bore, fe, fd = sys.argv[1:4]
B = base_frame(bore); box = B['box']; R = B['R']
def outline(x, z, tx, tz, hb):
    P = box(np.c_[x, z]); T = np.c_[tx, tz] @ R.T; N = np.c_[-T[:, 1], T[:, 0]]
    N *= np.sign(N[:, 1])[:, None]                       # normal pointing up in the box
    return P + hb[:, None]*N, P - hb[:, None]*N, P
E = pd.read_csv(fe); E = E[E.s >= 72]
et, eb, ec = outline(E.x.values, E.z.values, E.tx.values, E.tz.values, E.outer_bend.values/2)
G = pd.read_csv(fd); G = G[G.s_mm >= 72]
gt, gb, gc = outline(G.x_mm.values, G.z_mm.values, -G.nz.values, G.nx.values, G.bend_od_mm.values/2)
print('E118 at s 72 (box):', np.round(ec[0], 2), ' design at s 72:', np.round(gc[0], 2))
def env(P, X, top):
    # upper (or lower) envelope of a polyline sampled at forward positions X
    o = np.full(len(X), np.nan)
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]
        lo, hi = sorted([a[0], b[0]]); k = (X >= lo) & (X <= hi)
        if not k.any(): continue
        h = np.interp(X[k], [a[0], b[0]] if a[0] < b[0] else [b[0], a[0]], [a[1], b[1]] if a[0] < b[0] else [b[1], a[1]])
        o[k] = np.fmax(o[k], h) if top else np.fmin(o[k], h)
    return o
X = np.arange(-30, 131, 1.0)
rows = pd.DataFrame(dict(fwd=X, e118_top=env(et, X, True), e118_bot=env(eb, X, False), new_top=env(gt, X, True), new_bot=env(gb, X, False)))
rows['top_margin'] = rows.e118_top - rows.new_top                 # + = new part is lower than the E118 here
rows['filter_margin'] = rows.new_bot - rows.e118_bot              # + = new part is further from the filter
over = rows[(X >= 48) & rows.new_bot.notna()]
print('E118 outline: max top %.1f, top over the filter (fwd >= 48) %.1f..%.1f, min bottom over the filter %.1f, reaches fwd %.1f'
      % (np.nanmax(rows.e118_top), np.nanmin(rows.e118_top[X >= 48]), np.nanmax(rows.e118_top[X >= 48]), np.nanmin(rows.e118_bot[X >= 48]), np.nanmax(np.r_[et[:, 0], eb[:, 0]])))
print('new outline : max top %.1f, top over the filter %.1f..%.1f, min bottom over the filter %.1f, reaches fwd %.1f'
      % (np.nanmax(rows.new_top), np.nanmin(rows.new_top[X >= 48]), np.nanmax(rows.new_top[X >= 48]), np.nanmin(over.new_bot), np.nanmax(np.r_[gt[:, 0], gb[:, 0]])))
both = rows.dropna(); hi = both[(both.new_top > 25) | (both.e118_top > 25)]; fl = both[both.fwd >= 48]
print('lid side (tops above 25): worst top margin %.2f at fwd %.0f ; over the filter: worst filter margin %.2f at fwd %.0f'
      % (hi.top_margin.min(), hi.fwd[hi.top_margin.idxmin()], fl.filter_margin.min(), fl.fwd[fl.filter_margin.idxmin()]))
past = rows[rows.e118_top.isna() & rows.new_top.notna() & (rows.fwd > 0)]
if len(past): print('new part extends past the E118 tip from fwd %.0f to %.0f' % (past.fwd.min(), past.fwd.max()))
if len(sys.argv) > 4: rows.round(2).to_csv(sys.argv[4], index=False)
