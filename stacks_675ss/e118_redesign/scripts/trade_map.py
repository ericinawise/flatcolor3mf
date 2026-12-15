# Every screened design: low-band change (10,000-10,750) against high-band change (11,250-12,000), vs the v3 +10.
# usage: python -I trade_map.py <screen_raw.csv> <refine_raw.csv> <long_raw.csv> <bt.csv> <out.png> <out.csv>
import sys, re, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
fs, fr, fl, btf, out, outc = sys.argv[1:7]
bt = np.loadtxt(btf, delimiter=',', skiprows=1, usecols=(0, 1)); BW = lambda r: np.interp(r, bt[:, 0], bt[:, 1])
def delta(df):
    T = df.pivot_table(index='rpm', columns='name', values='torque_nm').dropna(axis=1)
    return T.sub(T['F'], axis=0).div(T['V2'], axis=0).mul(BW(T.index), axis=0)
rows = []
for f, tag in ((fs, 'screen'), (fr, 'refine'), (fl, 'long')):
    d = delta(pd.read_csv(f))
    lo = d.loc[(d.index >= 10000) & (d.index <= 10750)].mean(); hi = d.loc[(d.index >= 11250) & (d.index <= 12000)].mean()
    for n in d.columns:
        if n in ('F', 'V2', 'P0', 'P15'): continue
        m = re.match(r'[URL]([+-]\d+)', n); dL = int(m.group(1))
        rows.append(dict(name=n, set=tag, dL=dL, low=lo[n], high=hi[n], worst=d[n].min(), mean=d[n].mean()))
R = pd.DataFrame(rows); R['fits'] = R.dL <= 10
R.to_csv(outc, index=False, float_format='%.3f')
fit = R[R.fits]; nof = R[~R.fits]
c = np.polyfit(fit.low, fit.high, 1)
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'; BLUE, ORANGE = '#257de0', '#f47230'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 7.5, 'axes.edgecolor': GRID, 'xtick.color': INK2,
                     'ytick.color': INK2, 'axes.labelcolor': INK2})
fig, a = plt.subplots(figsize=(6.6, 5.0), dpi=220); fig.subplots_adjust(left=.11, right=.97, top=.83, bottom=.12)
a.axhline(0, color='#9c9c9c', lw=.8); a.axvline(0, color='#9c9c9c', lw=.8)
a.fill_between([0, 4], 0, 2, color='#f4f4f4', lw=0, zorder=0)
a.text(2.0, 1.25, 'gains in both halves\nof the 10–12k band', ha='center', va='center', size=7, color=INK2)
a.scatter(nof.low, nof.high, s=14, color=ORANGE, alpha=.55, lw=.4, edgecolor='white', label=f'Longer than +10 mm: needs room the box does not have ({len(nof)})', zorder=2)
a.scatter(fit.low, fit.high, s=14, color=BLUE, alpha=.55, lw=.4, edgecolor='white', label=f'Fits under the lid: within +10 mm of the v3 +10 ({len(fit)})', zorder=3)
x = np.linspace(fit.low.min(), fit.low.max(), 50); a.plot(x, np.polyval(c, x), color=INK, lw=1, ls=(0, (4, 2)), zorder=4)
a.text(-2.6, np.polyval(c, -2.6) + .45, f'fitting designs: high ≈ {c[1]:+.2f} {c[0]:+.2f} × low', size=6.6, color=INK)
a.scatter([0], [0], s=40, color=INK, zorder=5); a.annotate('v3 +10', (0, 0), (-8, 10), ha='right', textcoords='offset points', size=7, color=INK,
                                                            bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='none'))
for n, lab in (('L+100_D50', '+100 mm runner'), ('L+120_D54', '+120 mm (E118 length)')):
    q = R[R.name == n]
    if len(q): a.annotate(lab, (q.low.iloc[0], q.high.iloc[0]), (6, 4), textcoords='offset points', size=6.4, color=INK)
a.set_xlim(-3, 4); a.set_ylim(-3, 2)
a.set_xlabel('Change at 10,000–10,750 rpm (scaled whp, mean)'); a.set_ylabel('Change at 11,250–12,000 rpm (scaled whp, mean)')
for sp in ('top', 'right'): a.spines[sp].set_visible(False)
a.grid(color=GRID, lw=.5); a.set_axisbelow(True)
a.legend(loc='lower left', frameon=False, fontsize=6.6)
fig.text(.11, .95, 'Every shape that fits trades one half of the 10–12k band for the other', size=9.5, weight='bold', color=INK)
fig.text(.11, .875, f'{len(R)} designs on the E118 / v3 +10 base, case N, 1.6 mm grid, open box. Each dot is one design against your v3 +10.\n'
         'The shapes that fit fall along one line: what one half of the band gains, the other half loses.', size=6.8, color=INK2)
fig.savefig(out, facecolor='white')
print('fit line', c.round(3), 'fitting designs in the gain quadrant:', int(((fit.low > 0) & (fit.high > 0)).sum()),
      'best fitting worst-point', round(fit.worst.max(), 2), 'non-fitting in quadrant:', int(((nof.low > 0) & (nof.high > 0)).sum()))
print(R[(R.low > 0) & (R.high > 0)].sort_values('worst', ascending=False).head(10).round(2).to_string(index=False))
