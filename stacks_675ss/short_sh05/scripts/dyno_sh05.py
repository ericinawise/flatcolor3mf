# SH05 vs TE100 chart and curve table, all scaled to the BT run against the v3 +10 (F_cons).
# usage: python -I dyno_sh05.py <short_sh05 dir> <bt.csv>
# Top: change vs the v3 +10, case N, 1.0 mm grid, 6,000-12,000.
# Bottom: 9,000-12,000, the range over the seven engine sets (N on 1.0 mm; S/L/P/Q/X/Y on 1.6 mm), with case N drawn.
import os, sys, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
od, btf = sys.argv[1:3]; te = os.path.join(od, '..', 'topend_long', 'results')
bt = np.loadtxt(btf, delimiter=',', skiprows=1, usecols=(0, 1)); BW = lambda r: np.interp(r, bt[:, 0], bt[:, 1])
def delta(df, ref='F_cons'):
    T = df.pivot_table(index='rpm', columns='name', values='torque_nm')
    return T.sub(T[ref], axis=0).div(T['V2'], axis=0).mul(BW(T.index), axis=0), T
M = pd.concat([pd.read_csv(os.path.join(od, 'results', 'sh05_main_raw.csv')),
               pd.read_csv(os.path.join(te, 'confirm_main_raw.csv')).query("name == 'TE100'")])
dN, TN = delta(M)
C = pd.concat([pd.read_csv(os.path.join(od, 'results', 'sh05_cases_raw.csv')),
               pd.read_csv(os.path.join(te, 'confirm_cases_raw.csv')).query("name == 'TE100'")])
band = {}
for n in ('SH05', 'TE100'):
    cols = {'N': dN[n]}
    for c, g in C.groupby('case'): cols[c] = delta(g)[0][n]
    band[n] = pd.DataFrame(cols).loc[9000:12000]
# table
r = dN.index
out = pd.DataFrame({'rpm': r, 'bt_whp': BW(r), 'v3p10_whp': BW(r)*TN['F_cons']/TN['V2'],
                    'SH05_whp': BW(r)*TN['SH05']/TN['V2'], 'TE100_whp': BW(r)*TN['TE100']/TN['V2'],
                    'SH05_vs_v3p10': dN['SH05'].values, 'TE100_vs_v3p10': dN['TE100'].values})
out.round(3).to_csv(os.path.join(od, 'results', 'dyno_curves_scaled.csv'), index=False)
for n in band: band[n].round(3).to_csv(os.path.join(od, 'results', f'{n}_by_engine_set_9-12k.csv'))
# figure
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
BLUE, ORANGE = '#257de0', '#f47230'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.5, 'axes.edgecolor': GRID, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.labelcolor': INK2})
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.6, 7.0), dpi=220, gridspec_kw=dict(height_ratios=[1, 1.1]))
fig.subplots_adjust(left=.10, right=.80, top=.845, bottom=.10, hspace=.36)
S = [('SH05 short', BLUE, 'SH05'), ('TE100 long', ORANGE, 'TE100')]
for a in (a1, a2):
    for s in ('top', 'right'): a.spines[s].set_visible(False)
    a.axvspan(10, 12, color='#f4f4f4', lw=0, zorder=0); a.grid(axis='y', color=GRID, lw=.5); a.set_axisbelow(True)
    a.axhline(0, color='#9c9c9c', lw=.8); a.set_xlabel('rpm (thousands)'); a.set_ylabel('whp change vs the v3 +10')
k = r >= 6000
for lab, c, n in S: a1.plot(r[k]/1000, dN[n][k], color=c, lw=1.5, zorder=4)
a1.set_xlim(6, 12); a1.set_ylim(-3, 6)
a1.set_title('Case N (base engine set), 1.0 mm grid', loc='left', size=8, color=INK)
a1.text(11, .97, '10–12k target', transform=a1.get_xaxis_transform(), ha='center', va='top', size=6.5, color=INK2)
for lab, c, n in S:
    B = band[n]; x = B.index.values/1000
    a2.fill_between(x, B.min(axis=1), B.max(axis=1), color=c, alpha=.16, lw=0, zorder=2)
    a2.plot(x, B['N'], color=c, lw=1.5, zorder=4)
a2.set_xlim(9, 12); a2.set_ylim(-4, 6)
a2.set_title('9,000–12,000: shaded = range over the seven engine sets, line = case N', loc='left', size=8, color=INK)
def end_labels(ax, labs, gap):
    labs = sorted(labs, key=lambda t: t[2]); pos = []
    for _, _, y in labs: pos.append(max(y, pos[-1] + gap) if pos else y)
    for (l, c, y0), y in zip(labs, pos):
        ax.text(12.12, y, l, va='center', ha='left', size=6.6, color=INK, clip_on=False)
        ax.plot([12.02, 12.1], [y0, y], color=c, lw=1.4, clip_on=False)
end_labels(a1, [(l, c, dN[n][12000]) for l, c, n in S], .6)
end_labels(a2, [(l, c, band[n]['N'][12000]) for l, c, n in S], .6)
fig.text(.10, .955, 'SH05 (short) vs TE100 (long): what the dyno test should show', size=10, weight='bold', color=INK)
fig.text(.10, .928, 'Simulated whp change vs the v3 +10, scaled to the BT run. Case N is the most favourable set for SH05 at '
         '11,500–12,000;\nmost other sets show no gain there. Where one part gains, the other usually loses, so the A/B '
         'tells them apart.', size=6.6, color=INK2, va='top')
fig.text(.10, .015, 'Simulation, not dyno data. Neighbouring speeds scatter by about ±0.5 whp, more below 7,000.',
         size=6.2, color=INK2)
fig.savefig(os.path.join(od, 'sh05_dyno.png'), facecolor='white')
print('wrote', os.path.join(od, 'sh05_dyno.png'))
