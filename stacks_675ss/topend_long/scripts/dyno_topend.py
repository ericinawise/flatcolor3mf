# Scaled dyno curves for the top-end runner and the chart against the BT Moto run.
# usage: python -I dyno_topend.py <confirm_main_raw.csv> <e118 review dyno_curves_scaled.csv> <bt.csv> <out_dir>
# Scaling: whp = BT(rpm) * T / T_V2 (case N, 1.0 mm grid). Changes are against F_cons, the v3 +10 with its bell's
# entry loss worked out the same way as the new lip's (it sits 0.01-0.07 whp under the study's F).
import sys, os, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
fr, fe, fbt, od = sys.argv[1:5]
bt = np.loadtxt(fbt, delimiter=',', skiprows=1, usecols=(0, 1)); BW = lambda r: np.interp(r, bt[:, 0], bt[:, 1])
S = pd.read_csv(fr); S = S[S.case == 'N']
T = S.pivot_table(index='rpm', columns='name', values='torque_nm')
W = T.div(T['V2'], axis=0).mul(BW(T.index), axis=0)
C = pd.DataFrame({'rpm': T.index, 'bt_whp': BW(T.index)}); [C.__setitem__(n + '_whp', W[n].values) for n in W.columns]
E = pd.read_csv(fe).set_index('rpm')
for n in ('E118', 'E118_mid'): C[n + '_whp'] = E.loc[C.rpm, n + '_whp'].values + (C['F_whp'].values - E.loc[C.rpm, 'F_whp'].values)
C.round(3).to_csv(os.path.join(od, 'dyno_curves_scaled.csv'), index=False)
D = W.sub(W['F_cons'], axis=0)
D['E118'] = C.set_index('rpm')['E118_whp'] - C.set_index('rpm')['F_whp']; D['E118_mid'] = C.set_index('rpm')['E118_mid_whp'] - C.set_index('rpm')['F_whp']
bands = [('3-6k mean', 3000, 6000, 'mean'), ('6-9k mean', 6000, 9000, 'mean'), ('9-10k mean', 9000, 10000, 'mean'),
         ('10-12k mean', 10000, 12000, 'mean'), ('10-12k worst', 10000, 12000, 'min'), ('11-12k mean', 11000, 12000, 'mean')]
rows = []
for n in [c for c in D.columns if c not in ('V2',)]:
    r = {'name': n}
    for lab, a, b, f in bands: r[lab] = getattr(D.loc[a:b, n], f)()
    for q in (10000, 10500, 11000, 11500, 12000): r[str(q)] = D.loc[q, n]
    r['worst_rpm_10_12'] = D.loc[10000:12000, n].idxmin(); r['best_gain'] = D[n].max(); r['best_gain_rpm'] = D[n].idxmax()
    r['worst_loss_3_12'] = D[n].min(); r['worst_loss_rpm'] = D[n].idxmin()
    rows.append(r)
B = pd.DataFrame(rows); B.round(2).to_csv(os.path.join(od, 'bands_vs_v3p10.csv'), index=False)
print(B.round(2).to_string(index=False))
# chart
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'
BLUE, ORANGE, AQUA, VIOLET = '#257de0', '#f47230', '#00a888', '#6a4ce2'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.5, 'axes.edgecolor': GRID, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.labelcolor': INK2})
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.6, 7.0), dpi=220, sharex=True, gridspec_kw=dict(height_ratios=[1.2, 1]))
fig.subplots_adjust(left=.10, right=.78, top=.865, bottom=.175, hspace=.12)
r = C.rpm.values/1000; k = (bt[:, 0] >= 3000) & (bt[:, 0] <= 12000)
for a in (a1, a2):
    a.axvspan(10, 12, color='#f4f4f4', lw=0, zorder=0); a.grid(axis='y', color=GRID, lw=.5); a.set_axisbelow(True)
    for sp in ('top', 'right'): a.spines[sp].set_visible(False)
a1.plot(bt[k, 0]/1000, bt[k, 1], color=INK, lw=2.0, zorder=5, label='BT Moto run, digitized (printed peak 98.4 whp)')
a1.fill_between(r, C['TE100_low_whp'], C['TE100_high_whp'], color=ORANGE, alpha=.14, lw=0)
a1.plot(r, C['TE100_whp'], color=ORANGE, lw=1.3, zorder=4)
a1.plot(r, C['TE100_mid_whp'], color=ORANGE, lw=1.0, ls=(0, (4, 2)), zorder=4)
a1.plot(r, C['E118_whp'], color=AQUA, lw=1.1, ls=(0, (1.5, 1.5)), zorder=3)
a1.set_ylabel('Wheel horsepower'); a1.set_ylim(20, 104)
a1.text(11, 1.0, '10–12k target', transform=a1.get_xaxis_transform(), ha='center', va='bottom', size=6.5, color=INK2)
a2.axhline(0, color='#9c9c9c', lw=.8)
a2.fill_between(r, D['TE100_low'], D['TE100_high'], color=ORANGE, alpha=.14, lw=0, label='TE100 installed, low–high airbox effects')
a2.plot(r, D['TE100'], color=ORANGE, lw=1.4, label='TE100: new top-end runner, open box')
a2.plot(r, D['TE100_mid'], color=ORANGE, lw=1.0, ls=(0, (4, 2)), label='TE100 installed, mid airbox effects')
a2.plot(r, D['E118'], color=AQUA, lw=1.1, ls=(0, (1.5, 1.5)), label='E118 as drawn, open box')
a2.set_ylabel('Change vs v3 +10 (whp)'); a2.set_xlabel('Engine speed (×1000 rpm)')
a2.set_xlim(3, 12.06); a2.set_xticks(range(3, 13)); a2.set_ylim(-4, 6)
def endlabels(ax, items, gap):
    ys = sorted(items, key=lambda t: t[1]); pos = [y for _, y in ys]
    for _ in range(300):
        for i in range(1, len(pos)):
            if pos[i]-pos[i-1] < gap: m = (gap-(pos[i]-pos[i-1]))/2; pos[i] += m; pos[i-1] -= m
    for (lab, _), y in zip(ys, pos): ax.text(12.2, y, lab, va='center', ha='left', size=6.4, color=INK)
endlabels(a1, [('TE100 open box', C['TE100_whp'].iloc[-1]), ('TE100 installed (mid)', C['TE100_mid_whp'].iloc[-1]),
               ('E118 as drawn', C['E118_whp'].iloc[-1]), ('BT run ≈ v3 +10 model', float(BW(12000)))], 3.3)
endlabels(a2, [('TE100 open box', D['TE100'].iloc[-1]), ('TE100 installed (mid)', D['TE100_mid'].iloc[-1]), ('E118 as drawn', D['E118'].iloc[-1])], .55)
h2, l2 = a2.get_legend_handles_labels(); h1, l1 = a1.get_legend_handles_labels()
fig.legend(h1 + h2, l1 + l2, loc='lower center', ncol=2, frameon=False, fontsize=6.5, bbox_to_anchor=(.45, .028))
fig.text(.10, .955, 'Top-end runner (TE100): simulated wheel hp vs the BT Moto run', size=10, weight='bold', color=INK)
fig.text(.10, .905, 'Model curves = BT run × simulated torque ratio to the stock-stack model, case N, 1.0 mm grid.\n'
         'The v3 +10 model sits on the BT line (within 0.4 whp), so it is the zero line below.', size=6.8, color=INK2)
fig.text(.10, .010, 'Simulation, not dyno data. Neighbouring speeds scatter by about ±0.5 whp in this model.', size=6.2, color=INK2)
fig.savefig(os.path.join(od, 'topend_dyno.png'), facecolor='white')
