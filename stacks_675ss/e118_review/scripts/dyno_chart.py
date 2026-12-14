# usage: python -I dyno_chart.py <dyno_curves_scaled.csv> <bt.csv> <out.png>
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
C = pd.read_csv(sys.argv[1]); bt = np.loadtxt(sys.argv[2], delimiter=',', skiprows=1, usecols=(0, 1))
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
BLUE, ORANGE, AQUA, VIOLET = '#257de0', '#f47230', '#00a888', '#6a4ce2'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.5, 'axes.edgecolor': GRID, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.labelcolor': INK2})
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.6, 7.0), dpi=220, sharex=True, gridspec_kw=dict(height_ratios=[1.35, 1]))
fig.subplots_adjust(left=.10, right=.80, top=.865, bottom=.13, hspace=.12)
r = C.rpm.values/1000
k = (bt[:, 0] >= 3000) & (bt[:, 0] <= 12000)
for a in (a1, a2):
    a.axvspan(10, 12, color='#f4f4f4', lw=0, zorder=0); a.grid(axis='y', color=GRID, lw=.5); a.set_axisbelow(True)
    for sp in ('top', 'right'): a.spines[sp].set_visible(False)
# top: absolute
a1.plot(bt[k, 0]/1000, bt[k, 1], color=INK, lw=2.0, zorder=5, label='BT Moto run, digitized (printed peak 98.4 whp)')
lo, hi = C['E118_low_whp'], C['E118_high_whp']
a1.fill_between(r, np.minimum(lo, hi), np.maximum(lo, hi), color=AQUA, alpha=.18, lw=0, zorder=1)
top = [('R_mid_whp', ORANGE, '-', 'Oval84 installed (model)'),
       ('E118_mid_whp', AQUA, '-', 'E118 installed (model)')]
for c, col, ls, lab in top: a1.plot(r, C[c], color=col, lw=1.3, ls=ls, zorder=3, label=lab)
a1.set_ylabel('Wheel horsepower'); a1.set_ylim(20, 104)
a1.text(11, 1.0, '10–12k target', transform=a1.get_xaxis_transform(), ha='center', va='bottom', size=6.5, color=INK2)
ends = {lab: C[c].values[-1] for c, col, ls, lab in top}; ends['BT run ≈ v3 +10 model'] = np.interp(12000, bt[:, 0], bt[:, 1])
# bottom: change vs v3 +10
a2.axhline(0, color='#9c9c9c', lw=.8)
d = lambda c: C[c] - C['F_whp']
a2.fill_between(r, np.minimum(d('E118_low_whp'), d('E118_high_whp')), np.maximum(d('E118_low_whp'), d('E118_high_whp')),
                color=AQUA, alpha=.18, lw=0)
bot = [('R_mid_whp', ORANGE, '-', 'Oval84 installed'), ('E118_mid_whp', AQUA, '-', 'E118 installed'),
       ('E118_whp', AQUA, (0, (4, 2)), 'E118 as drawn, open box'), ('E118_bell_whp', VIOLET, (0, (1.5, 1.5)), 'E118 runner + bellmouth')]
for c, col, ls, lab in bot: a2.plot(r, d(c), color=col, lw=1.3, ls=ls, label=lab)
a2.set_ylabel('Change vs v3 +10 (whp)'); a2.set_xlabel('Engine speed (×1000 rpm)')
a2.set_xlim(3, 12.06); a2.set_xticks(range(3, 13))
def endlabels(ax, items, gap):
    ys = sorted(items, key=lambda t: t[1]); pos = [y for _, y in ys]
    for _ in range(300):
        for i in range(1, len(pos)):
            if pos[i]-pos[i-1] < gap: m = (gap-(pos[i]-pos[i-1]))/2; pos[i] += m; pos[i-1] -= m
    for (lab, _), y in zip(ys, pos): ax.text(12.2, y, lab, va='center', ha='left', size=6.6, color=INK)
endlabels(a1, list(ends.items()), 2.6)
endlabels(a2, [(lab, d(c).values[-1]) for c, col, ls, lab in bot], .85)
h1, l1 = a1.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels()
fig.legend(h1 + h2[2:], l1 + l2[2:], loc='lower center', ncol=3, frameon=False, fontsize=6.5, bbox_to_anchor=(.47, .035))
fig.text(.10, .955, 'CFMoto 675SS: simulated wheel hp vs the BT Moto 98 whp run', size=10, weight='bold', color=INK)
fig.text(.10, .905, 'Model curves = BT run × simulated torque ratio to the stock-stack model. The v3 +10 model sits on the BT line\n(within 0.4 whp), so it is the zero line below. Shaded: E118 low–high installation case.',
         size=6.8, color=INK2)
fig.text(.10, .012, 'Simulation, not dyno data. Airbox lid height, filter position and lip losses are reconstructed or estimated, not measured.',
         size=6.2, color=INK2)
fig.savefig(sys.argv[3], facecolor='white')
