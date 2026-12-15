# usage: python -I dyno_chart.py <dyno_curves_scaled.csv> <e118 dyno_curves_scaled.csv> <bt.csv> <out.png>
import sys, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
C = pd.read_csv(sys.argv[1]); E = pd.read_csv(sys.argv[2]); bt = np.loadtxt(sys.argv[3], delimiter=',', skiprows=1, usecols=(0, 1))
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
BLUE, ORANGE, AQUA, VIOLET = '#257de0', '#f47230', '#00a888', '#6a4ce2'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.5, 'axes.edgecolor': GRID, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.labelcolor': INK2})
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.6, 7.0), dpi=220, sharex=True, gridspec_kw=dict(height_ratios=[1.2, 1]))
fig.subplots_adjust(left=.10, right=.78, top=.865, bottom=.175, hspace=.12)
r = C.rpm.values/1000; re_ = E.rpm.values/1000
k = (bt[:, 0] >= 3000) & (bt[:, 0] <= 12000)
for a in (a1, a2):
    a.axvspan(10, 12, color='#f4f4f4', lw=0, zorder=0); a.grid(axis='y', color=GRID, lw=.5); a.set_axisbelow(True)
    for sp in ('top', 'right'): a.spines[sp].set_visible(False)
S = [('R+04_D57_w-3.0_r8_b2.0', C, BLUE, '-', 'Fit A: steadiest shape that fits'),
     ('R+04_D51_w-3.0_r6_b2.0', C, VIOLET, '-', 'Fit B: best 10–12k average that fits'),
     ('L+100_D50', C, ORANGE, (0, (4, 2)), '+100 mm runner: does not fit'),
     ('E118', E, AQUA, (0, (1.5, 1.5)), 'E118 as drawn: does not close')]
a1.plot(bt[k, 0]/1000, bt[k, 1], color=INK, lw=2.0, zorder=5, label='BT Moto run, digitized (printed peak 98.4 whp)')
for n, D, col, ls, lab in S: a1.plot(D.rpm/1000, D[n + '_whp'], color=col, lw=1.2, ls=ls, zorder=3)
a1.set_ylabel('Wheel horsepower'); a1.set_ylim(20, 104)
a1.text(11, 1.0, '10–12k target', transform=a1.get_xaxis_transform(), ha='center', va='bottom', size=6.5, color=INK2)
a2.axhline(0, color='#9c9c9c', lw=.8)
for n, D, col, ls, lab in S: a2.plot(D.rpm/1000, D[n + '_whp'] - D['F_whp'], color=col, lw=1.3, ls=ls, label=lab)
a2.set_ylabel('Change vs v3 +10 (whp)'); a2.set_xlabel('Engine speed (×1000 rpm)')
a2.set_xlim(3, 12.06); a2.set_xticks(range(3, 13))
def endlabels(ax, items, gap):
    ys = sorted(items, key=lambda t: t[1]); pos = [y for _, y in ys]
    for _ in range(300):
        for i in range(1, len(pos)):
            if pos[i]-pos[i-1] < gap: m = (gap-(pos[i]-pos[i-1]))/2; pos[i] += m; pos[i-1] -= m
    for (lab, _), y in zip(ys, pos): ax.text(12.2, y, lab, va='center', ha='left', size=6.4, color=INK)
short = {S[0][0]: 'Fit A', S[1][0]: 'Fit B', S[2][0]: '+100 mm runner', S[3][0]: 'E118 as drawn'}
ends = [(short[n], D[n + '_whp'].values[-1]) for n, D, *_ in S] + [('BT run ≈ v3 +10 model', float(np.interp(12000, bt[:, 0], bt[:, 1])))]
endlabels(a1, ends, 3.3)
endlabels(a2, [(short[n], (D[n + '_whp'] - D['F_whp']).values[-1]) for n, D, *_ in S], .55)
h1, l1 = a1.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels()
fig.legend(h1 + h2, l1 + l2, loc='lower center', ncol=2, frameon=False, fontsize=6.5, bbox_to_anchor=(.45, .028))
fig.text(.10, .955, 'New upper on the E118 base: simulated wheel hp vs the BT Moto run', size=10, weight='bold', color=INK)
fig.text(.10, .905, 'Model curves = BT run × simulated torque ratio to the stock-stack model, case N, 1.0 mm grid, open box.\n'
         'The v3 +10 model sits on the BT line (within 0.4 whp), so it is the zero line below.', size=6.8, color=INK2)
fig.text(.10, .010, 'Simulation, not dyno data. Neighbouring speeds scatter by about ±0.5 whp in this model.', size=6.2, color=INK2)
fig.savefig(sys.argv[4], facecolor='white')
