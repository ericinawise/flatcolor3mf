# Band table for the short-stack check: scaled whp vs F (v3 +10) per band, plus selected speeds.
# usage (cwd = T29 study copy, for bt.csv): python -I short_bands.py <short_full_raw.csv> bt.csv <out.csv>
import sys, numpy as np, pandas as pd
f, btf, out = sys.argv[1:4]
bt = np.loadtxt(btf, delimiter=',', skiprows=1, usecols=(0, 1)); BW = lambda r: np.interp(r, bt[:, 0], bt[:, 1])
S = pd.read_csv(f)
T = S.pivot_table(index='rpm', columns='name', values='torque_nm').dropna(axis=1)
d = T.sub(T['F'], axis=0).div(T['V2'], axis=0).mul(BW(T.index), axis=0)
d.to_csv(out.replace('.csv', '_curves.csv'), float_format='%.3f')
def band(a, b): k = (d.index >= a) & (d.index <= b); return d[k]
R = pd.DataFrame({
  '6-9k': band(6000, 9000).mean(), '9-10k': band(9000, 10000).mean(),
  '10-12k': band(10000, 12000).mean(), 'worst10-12k': band(10000, 12000).min(),
  '11-12k': band(11000, 12000).mean(), 'max11.5-12k': band(11500, 12000).max()})
for r in (8250, 10000, 10500, 11000, 11500, 12000): R[f'@{r}'] = d.loc[r]
R.index.name = 'name'; R.to_csv(out, float_format='%.3f')
pd.set_option('display.width', 250)
print(R.round(2).sort_index().to_string())
