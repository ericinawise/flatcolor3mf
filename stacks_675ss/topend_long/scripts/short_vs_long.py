# Short vs long chart: absolute whp near the top (vs the BT run) and the change vs the v3 +10 from 6,000 rpm.
# usage: python -I short_vs_long.py <topend_long dir>
import os, sys, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
od = sys.argv[1]
A = pd.read_csv(os.path.join(od, 'results/dyno_curves_scaled.csv'), index_col=0)
D = pd.read_csv(os.path.join(od, 'results/short_vs_long/short_curves_vs_v3p10.csv'), index_col=0)
r = A.index.values/1000
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
BLUE, ORANGE, AQUA, YELLOW = '#257de0', '#f47230', '#00b894', '#f2a600'
S = [('TE100 long (+100 mm), built', ORANGE, A.TE100_whp - A.F_whp, 1.5),
     ('10 mm shorter', BLUE, D['S-10_w+0_r6.7'], 1.3),
     ('10 mm shorter + 6 mm mid bulge', AQUA, D['S-10_w+6_r6.7'], 1.3),
     ('20 mm shorter', YELLOW, D['S-20_w+0_r6.7'], 1.3)]
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.5, 'axes.edgecolor': GRID, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.labelcolor': INK2})
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.6, 7.0), dpi=220, gridspec_kw=dict(height_ratios=[1, 1.1]))
fig.subplots_adjust(left=.10, right=.73, top=.89, bottom=.11, hspace=.34)
for a in (a1, a2):
    for s in ('top', 'right'): a.spines[s].set_visible(False)
    a.axvspan(10, 12, color='#f4f4f4', lw=0, zorder=0); a.grid(axis='y', color=GRID, lw=.5); a.set_axisbelow(True)
    a.set_xlabel('rpm (thousands)')
# top: absolute whp, 9,000-12,000
k = A.index >= 9000
a1.plot(r[k], A.bt_whp[k], color=INK, lw=2.0, zorder=5)
for lab, c, d, lw in S: a1.plot(r[k], (A.F_whp + d)[k], color=c, lw=lw, zorder=4)
a1.set_xlim(9, 12); a1.set_ylim(86, 99.5); a1.set_ylabel('wheel hp (scaled to the BT run)')
a1.annotate('BT run peaks at 11,000', xy=(11, 98.0), xytext=(10.15, 98.9), size=6.6, color=INK,
            arrowprops=dict(arrowstyle='-', color=INK2, lw=.6))
a1.set_title('Power near the top: shorter stacks move the peak to about 12,000 at about the same height', loc='left', size=8, color=INK)
lab1 = [('BT Moto run', INK, A.bt_whp[12000])] + [(l, c, (A.F_whp + d)[12000]) for l, c, d, _ in S]
# bottom: change vs v3 +10, 6,000-12,000
k2 = A.index >= 6000
a2.axhline(0, color='#9c9c9c', lw=.8)
for lab, c, d, lw in S: a2.plot(r[k2], d[k2], color=c, lw=lw, zorder=4)
a2.set_xlim(6, 12); a2.set_ylim(-4.5, 6); a2.set_ylabel('whp change vs the v3 +10')
a2.text(11, .97, '10–12k target', transform=a2.get_xaxis_transform(), ha='center', va='top', size=6.5, color=INK2)
a2.set_title('Change vs the v3 +10: shortening slides the whole pattern up the rev range', loc='left', size=8, color=INK)
lab2 = [(l, c, d[12000]) for l, c, d, _ in S]
def end_labels(ax, labs, gap):
    labs = sorted(labs, key=lambda t: t[2]); pos = []
    for _, _, y in labs: pos.append(max(y, pos[-1] + gap) if pos else y)
    for (l, c, y0), y in zip(labs, pos):
        ax.text(12.12, y, l, va='center', ha='left', size=6.4, color=INK, clip_on=False)
        ax.plot([12.02, 12.1], [y0, y], color=c, lw=1.2, clip_on=False)
end_labels(a1, lab1, .62); end_labels(a2, lab2, .5)
fig.text(.10, .955, 'Shorter stacks: gains above 11,500, losses at 10,250–11,250', size=10, weight='bold', color=INK)
fig.text(.10, .925, 'Same T29 model as TE100, open box, case N. The shorter stacks use the v3 +10 bore and bell, cut down.',
         size=6.8, color=INK2)
fig.text(.10, .020, 'Simulation, not dyno data. Neighbouring speeds scatter by about ±0.5 whp, more below 7,000.',
         size=6.2, color=INK2)
fig.savefig(os.path.join(od, 'short_vs_long.png'), facecolor='white')
print('wrote', os.path.join(od, 'short_vs_long.png'))
