# usage: python -I layout.py <e118.stl> <oval84.stl> <bore.csv> <lip.csv> <out.png>
# Side and plan views in the study's reconstructed airbox frame (offset +8 registration).
import sys, numpy as np, trimesh, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
fe, fo, fb, fl, out = sys.argv[1:6]
s, d, x, z, nx, nz = np.loadtxt(fb, delimiter=',', skiprows=1).T
lip = np.loadtxt(fl, delimiter=',', skiprows=1)
aF = np.arctan2(-nz[-1], nx[-1]); th = aF - np.deg2rad(20); CF = np.array([x[-1], z[-1]])
R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
def box(P): return (P - CF) @ R.T + [0, 4]
INK, INK2, GRID = '#191919', '#666666', '#d9d9d9'
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00a888'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7, 'axes.edgecolor': GRID, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.labelcolor': INK2})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8, 3.6), dpi=250, gridspec_kw=dict(width_ratios=[1.25, 1]))
fig.subplots_adjust(left=.07, right=.98, top=.80, bottom=.14, wspace=.22)
def side(mesh, col, lab, z0=0):
    m = trimesh.load(mesh); sec = m.section(plane_origin=[0, 0, 0], plane_normal=[0, 1, 0])
    for e in sec.discrete:
        P = box(e[:, [0, 2]]); a1.plot(P[:, 0], P[:, 1], color=col, lw=.9, zorder=z0)
    return m
# v3 +10 bore walls (inner) from the study's centreline + lip
for sg in (1, -1):
    P = box(np.c_[x, z] + sg*np.c_[nx, nz]*d[:, None]/2); a1.plot(P[:, 0], P[:, 1], color=BLUE, lw=.9)
    L = box(lip[:, 2:4] + sg*lip[:, 4:6]*lip[:, 1:2]/2); a1.plot(L[:, 0], L[:, 1], color=BLUE, lw=.9)
mo = side(fo, ORANGE, 'Oval84'); me = side(fe, AQUA, 'E118', 3)
a1.axhline(52, color=INK2, lw=.8, ls=(0, (4, 2))); a1.text(-60, 53.5, 'lid (reconstructed, 52 mm)', color=INK2, size=6)
a1.plot([48, 205], [0, 0], color=INK, lw=1.6); a1.text(150, -7, 'filter top', color=INK2, size=6)
a1.set_xlim(-70, 205); a1.set_ylim(-60, 62); a1.set_aspect('equal')
a1.set_xlabel('Forward from the stock lip reference (mm)'); a1.set_ylabel('Height above filter (mm)')
for sp in ('top', 'right'): a1.spines[sp].set_visible(False)
a1.set_title('Side view, centre unit', loc='left', size=7.5, color=INK)
from matplotlib.lines import Line2D
a1.legend([Line2D([], [], color=c) for c in (BLUE, ORANGE, AQUA)], ['v3 +10 (bore)', 'Oval84', 'E118'], loc='upper right', bbox_to_anchor=(1.0, 0.86), frameon=False, fontsize=6)
# plan view: lid outline, filter, three E118 footprints above the filter
yy = np.array([[0, 127], [29.39, 134.94], [133.19, 114.18], [202.8, 65.44]])
a2.plot(yy[:, 0], yy[:, 1], color=INK2, lw=.8, ls=(0, (4, 2))); a2.plot(yy[:, 0], -yy[:, 1], color=INK2, lw=.8, ls=(0, (4, 2)))
xs = np.linspace(60, 202.8, 200); w = np.interp(xs, *yy.T)
a2.fill_between(xs, -w, w, color='#efe6cf', lw=0, zorder=0); a2.text(165, 0, 'filter\n(open part)', ha='center', va='center', color=INK2, size=6)
V = me.vertices; Q = box(V[:, [0, 2]]); Y = V[:, 1]; up = Q[:, 1] > 0
bins = np.arange(40, Q[:, 0].max() + 2, 2.0); lo = []; hi = []; cx = []
for b in bins:
    k = up & (Q[:, 0] >= b) & (Q[:, 0] < b + 2)
    if k.any(): cx.append(b + 1); lo.append(Y[k].min()); hi.append(Y[k].max())
cx, lo, hi = map(np.array, (cx, lo, hi))
for off in (-77, 0, 77):
    a2.fill_between(cx, lo + off, hi + off, color=AQUA, alpha=.55, lw=0, zorder=2)
a2.text(85, 0, 'E118 ×3', ha='center', va='center', color='white', size=6.5, weight='bold', zorder=3)
a2.set_xlim(-10, 210); a2.set_ylim(-140, 140); a2.set_aspect('equal')
a2.set_xlabel('Forward (mm)'); a2.set_ylabel('Across the bank (mm)')
for sp in ('top', 'right'): a2.spines[sp].set_visible(False)
a2.set_title('Plan view above the filter', loc='left', size=7.5, color=INK)
fig.text(.07, .94, 'Where the E118 sits in the airbox (study reconstruction, not measured)', size=9, weight='bold', color=INK)
fig.text(.07, .885, 'E118 body runs 6.4–7.6 mm above the filter and 5–6 mm under a 52 mm lid; its sharp slot mouth faces forward 110 mm ahead.', size=6.8, color=INK2)
fig.savefig(out, facecolor='white')
