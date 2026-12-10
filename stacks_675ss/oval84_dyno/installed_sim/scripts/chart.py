# usage: python -I chart.py <installed_hp_vs_ref.csv> <out.png>
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
L = pd.read_csv(sys.argv[1])
def s(o, ref): g = L[(L.oval_variant == o) & (L.reference == ref)]; return g.rpm.values/1000, g.hp_scaled.values
INK, INK2, GRID, BLUE, ORANGE, AQUA = '#191919', '#666666', '#e6e6e6', '#257de0', '#f47230', '#00a888'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 6.5, 'axes.edgecolor': GRID, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.labelcolor': INK2})
fig, ax = plt.subplots(figsize=(4, 3.05), dpi=300)
fig.subplots_adjust(left=.13, right=.80, top=.80, bottom=.22)
ax.axvspan(10, 12, color='#f3f3f3', lw=0, zorder=0)
ax.text(11, 1.0, 'target band', ha='center', va='bottom', color=INK2, size=5.5, transform=ax.get_xaxis_transform())
ax.axhline(0, color='#9c9c9c', lw=.8, zorder=1)
x, lo = s('R_low', 'F'); _, hi = s('R_high', 'F')
ax.fill_between(x, np.minimum(lo, hi), np.maximum(lo, hi), color=ORANGE, alpha=.16, lw=0, zorder=2)
series = [(('Roll', 'F'), BLUE, 'Study\n(open box)'),
          (('R_mid', 'F'), ORANGE, 'Installed vs\nopen-box v3 +10'),
          (('R_mid', 'F_lid'), AQUA, 'Both installed')]
for (o, ref), c, lab in series:
    x, y = s(o, ref)
    ax.plot(x, y, color=c, lw=1.4, zorder=3, label=lab.replace('\n', ' '))
    ax.plot(x[-1], y[-1], 'o', ms=3, color=c, mec='white', mew=.6, zorder=4)
ends = {lab: s(o, ref)[1][-1] for (o, ref), c, lab in series}
ys = sorted(((v, lab) for lab, v in ends.items()))
pos = [v for v, _ in ys]
for _ in range(200):                      # spread labels to a 1.0 gap, staying near their line ends
    for i in range(1, len(pos)):
        gap = pos[i]-pos[i-1]
        if gap < 1.0: pos[i] += (1.0-gap)/2; pos[i-1] -= (1.0-gap)/2
for (v, lab), y in zip(ys, pos):
    ax.text(12.15, y, lab, va='center', ha='left', color=INK, size=5.6, linespacing=1.05)
ax.set_xlim(3, 12); ax.set_xticks(range(3, 13)); ax.grid(axis='y', color=GRID, lw=.5); ax.set_axisbelow(True)
ax.set_xlabel('Engine speed (×1000 rpm)'); ax.set_ylabel('Change vs v3 +10 (whp, scaled)')
for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
fig.text(.02, .955, 'Oval84 vs your v3 +10, with and without airbox installation effects', size=7.2, weight='bold', color=INK)
fig.text(.02, .905, 'Model torque change scaled to the BT 98 hp run. Orange band: low to high installation case.', size=5.6, color=INK2)
leg = ax.legend(loc='upper center', bbox_to_anchor=(.5, -.19), ncol=3, frameon=False, fontsize=5.4, handlelength=1.6, columnspacing=1.2)
fig.text(.02, .015, 'Simulation, not a dyno result. Lid height, filter coverage and lid gap are reconstructed, not measured.',
         size=5.0, color=INK2)
fig.savefig(sys.argv[2], facecolor='white')
