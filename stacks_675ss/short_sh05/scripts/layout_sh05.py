# usage: python -I layout_sh05.py <sh05.stl> <te100.stl> <bore.csv> <sections_box.csv> <out.png>
# Left: side view of the centre unit in the study's reconstructed airbox frame: SH05 (section through the part),
#   TE100 for reference, the v3 +10 bore, filter top and the E118 top (lid level before sanding).
# Right: close-up of the SH05 rolled lip with the throat and outside sizes.
import sys, numpy as np, pandas as pd, trimesh, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
fn, ft, fb, fs, out = sys.argv[1:6]
s, d, x, z, nx, nz = np.loadtxt(fb, delimiter=',', skiprows=1).T
aF = np.arctan2(-nz[-1], nx[-1]); th = aF - np.deg2rad(20); CF = np.array([x[-1], z[-1]])
R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
def box(P): return (P - CF) @ R.T + [0, 4]
G = pd.read_csv(fs)
INK, INK2, GRID = '#191919', '#666666', '#d9d9d9'
BLUE, ORANGE = '#257de0', '#f47230'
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
    P = box(np.c_[x, z] + sg*np.c_[nx, nz]*d[:, None]/2); a1.plot(P[:, 0], P[:, 1], color=INK2, lw=.7, ls=(0, (3, 1.5)), zorder=5)
side(a1, ft, ORANGE, .8, 2)
side(a1, fn, BLUE, 1.0, 4, fill='#cfe1f7')
a1.axhline(46.9, color=INK2, lw=.7, ls=(0, (4, 2))); a1.text(-68, 48.3, 'E118 top (touched the lid before sanding)', color=INK2, size=5.8)
a1.plot([48, 140], [0, 0], color=INK, lw=1.6); a1.text(112, -6.5, 'filter top', color=INK2, size=6)
a1.set_xlim(-70, 140); a1.set_ylim(-62, 58); a1.set_aspect('equal')
a1.set_xlabel('Forward from the stock lip reference (mm)'); a1.set_ylabel('Height above filter (mm)')
for sp in ('top', 'right'): a1.spines[sp].set_visible(False)
a1.set_title('Side view, centre unit (section on the centre plane)', loc='left', size=7.5, color=INK)
a1.legend([Line2D([], [], color=BLUE), Line2D([], [], color=ORANGE), Line2D([], [], color=INK2, ls=(0, (3, 1.5)))],
          ['SH05 short runner', 'TE100 long runner', 'v3 +10 bore'], loc='lower right', frameon=False, fontsize=6)
# lip close-up
side(a2, fn, BLUE, 1.0, 4, fill='#cfe1f7')
for sg in (1, -1):
    P = box(np.c_[x, z] + sg*np.c_[nx, nz]*d[:, None]/2); a2.plot(P[:, 0], P[:, 1], color=INK2, lw=.7, ls=(0, (3, 1.5)), zorder=5)
rim = G.iloc[-1]; mx, yc = float(rim.box_fwd), float(rim.box_h)
a2.set_xlim(mx - 52, mx + 40); a2.set_ylim(yc - 46, yc + 30); a2.set_aspect('equal')
for sp in ('top', 'right'): a2.spines[sp].set_visible(False)
a2.set_xlabel('Forward (mm)'); a2.set_title('Mouth close-up: rolled lip (v3 +10 bore dashed)', loc='left', size=7.5, color=INK)
lip = G[G.lip_rim_extent > 0]; t0 = lip.iloc[0]
r_lip = float(lip.bend_id_mm.iloc[-1] - t0.bend_id_mm)/2
a2.text(mx - 50, yc + 26, f'throat {t0.bend_id_mm:.1f} mm round\nrolled lip: radius {r_lip:.1f} mm, wall {float(lip.wall.iloc[-1]):.1f} mm\n'
        f'mouth {rim.bend_id_mm:.1f} inside, {G.bend_od_mm[G.lip_rim_extent > 0].max():.1f} outside', ha='left', va='top', size=6, color=INK)
fig.text(.07, .95, 'SH05 short runner on the v3 +10 base: where it sits', size=10, weight='bold', color=INK)
fig.text(.07, .885, 'Study airbox frame (reconstructed, not measured). SH05 follows the v3 +10 centreline and ends 5 mm '
         'earlier, so it sits where your fitted stacks already sit.', size=6.6, color=INK2)
fig.savefig(out, facecolor='white')
print('wrote', out)
