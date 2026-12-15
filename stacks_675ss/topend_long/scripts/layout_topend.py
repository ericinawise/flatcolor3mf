# usage: python -I layout_topend.py <new.stl> <e118.stl> <bore.csv> <sections_box.csv> <out.png>
# Left: side view of the centre unit in the study's reconstructed airbox frame (offset +8 registration):
#   the new runner (section through the part), the E118 as drawn, the v3 +10 bore, filter top and lid levels.
# Right: close-up of the rolled lip (section through the part) with the throat and outside sizes.
import sys, numpy as np, pandas as pd, trimesh, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
fn, fe, fb, fs, out = sys.argv[1:6]
s, d, x, z, nx, nz = np.loadtxt(fb, delimiter=',', skiprows=1).T
aF = np.arctan2(-nz[-1], nx[-1]); th = aF - np.deg2rad(20); CF = np.array([x[-1], z[-1]])
R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
def box(P): return (P - CF) @ R.T + [0, 4]
G = pd.read_csv(fs)
INK, INK2, GRID = '#191919', '#666666', '#d9d9d9'
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00a888'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7, 'axes.edgecolor': GRID, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.labelcolor': INK2})
fig, (a1, a2) = plt.subplots(1, 2, figsize=(8, 3.7), dpi=250, gridspec_kw=dict(width_ratios=[1.55, 1]))
fig.subplots_adjust(left=.07, right=.98, top=.80, bottom=.14, wspace=.18)
def side(ax, mesh, col, lw=.9, z0=2, fill=None):
    m = trimesh.load(mesh); sec = m.section(plane_origin=[0, 0, 0], plane_normal=[0, 1, 0])
    for e in sec.discrete:
        P = box(e[:, [0, 2]])
        if fill: ax.fill(P[:, 0], P[:, 1], color=fill, lw=0, zorder=z0 - 1)
        ax.plot(P[:, 0], P[:, 1], color=col, lw=lw, zorder=z0)
for sg in (1, -1):
    P = box(np.c_[x, z] + sg*np.c_[nx, nz]*d[:, None]/2); a1.plot(P[:, 0], P[:, 1], color=BLUE, lw=.8, zorder=1)
side(a1, fe, AQUA, .8, 2)
side(a1, fn, ORANGE, 1.0, 4, fill='#fbd9c6')
a1.axhline(46.9, color=INK2, lw=.7, ls=(0, (4, 2))); a1.text(-68, 48.3, 'E118 top (touched the lid before sanding)', color=INK2, size=5.8)
a1.plot([48, 140], [0, 0], color=INK, lw=1.6); a1.text(112, -6.5, 'filter top', color=INK2, size=6)
a1.set_xlim(-70, 140); a1.set_ylim(-62, 58); a1.set_aspect('equal')
a1.set_xlabel('Forward from the stock lip reference (mm)'); a1.set_ylabel('Height above filter (mm)')
for sp in ('top', 'right'): a1.spines[sp].set_visible(False)
a1.set_title('Side view, centre unit (section on the centre plane)', loc='left', size=7.5, color=INK)
a1.legend([Line2D([], [], color=c) for c in (ORANGE, AQUA, BLUE)], ['new top-end runner', 'E118 as drawn', 'v3 +10 bore'],
          loc='lower right', frameon=False, fontsize=6)
# lip close-up
side(a2, fn, ORANGE, 1.0, 4, fill='#fbd9c6')
a2.plot([48, 140], [0, 0], color=INK, lw=1.6)
mx = float(G.box_fwd.iloc[-1]); yc = float(G.box_h.iloc[-1])
a2.set_xlim(mx - 34, mx + 6); a2.set_ylim(yc - 22, yc + 22); a2.set_aspect('equal')
for sp in ('top', 'right'): a2.spines[sp].set_visible(False)
a2.set_xlabel('Forward (mm)'); a2.set_title('Mouth close-up: rolled lip', loc='left', size=7.5, color=INK)
lip = G[G.lip_rim_extent > 0]; t0 = lip.iloc[0]; rim = G.iloc[-1]
a2.annotate('', xy=(t0.box_fwd, yc + t0.bend_id_mm/2), xytext=(t0.box_fwd, yc - t0.bend_id_mm/2), arrowprops=dict(arrowstyle='<->', color=INK2, lw=.6))
a2.text(t0.box_fwd - 1, yc, f'throat\n{t0.bend_id_mm:.1f} × {t0.lateral_id_mm:.1f}', ha='right', va='center', size=6, color=INK)
r_lip = float(lip.bend_id_mm.iloc[-1] - t0.bend_id_mm)/2
a2.text(mx - 32, yc + 9, f'rolled lip: radius {r_lip:.1f} mm, wall {float(lip.wall.iloc[-1]):.1f} mm\n'
        f'mouth outside {G.bend_od_mm[G.lip_rim_extent > 0].max():.1f} × {G.lateral_od_mm.max():.1f} mm', ha='left', va='bottom', size=6, color=INK)
fig.text(.07, .95, 'Top-end runner on the E118 base: where it sits', size=10, weight='bold', color=INK)
fig.text(.07, .885, 'Study airbox frame (reconstructed, not measured). The new part stays inside the E118 outline everywhere: '
         'lower on top, further from the filter, and shorter.', size=6.6, color=INK2)
fig.savefig(out, facecolor='white')
