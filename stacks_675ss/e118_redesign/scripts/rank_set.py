# Rank a runset.py output per case. Scaled whp change vs a reference = BT(rpm) * (T - T_ref) / T_V2.
# usage: python -I rank_set.py <runs.csv> <bt.csv> <out.csv> [ref=F] [rpm_lo=10000] [rpm_hi=12000]
import sys, re, numpy as np, pandas as pd
f, btf, out = sys.argv[1:4]
ref = sys.argv[4] if len(sys.argv) > 4 else 'F'
lo = int(sys.argv[5]) if len(sys.argv) > 5 else 10000; hi = int(sys.argv[6]) if len(sys.argv) > 6 else 12000
bt = np.loadtxt(btf, delimiter=',', skiprows=1, usecols=(0, 1)); BW = lambda r: np.interp(r, bt[:, 0], bt[:, 1])
S = pd.read_csv(f); S = S[(S.rpm >= lo) & (S.rpm <= hi)]
rows = []
for c, g in S.groupby('case'):
    T = g.pivot_table(index='rpm', columns='name', values='torque_nm').dropna(axis=1)
    d = T.sub(T[ref], axis=0).div(T['V2'], axis=0).mul(BW(T.index), axis=0)
    R = pd.DataFrame({'case': c, 'min': d.min(), 'mean': d.mean(), 'max': d.max(), 'worst_rpm': d.idxmin()})
    for r in (10000, 10500, 11000, 11500, 12000):
        if r in d.index: R[f'at{r}'] = d.loc[r]
    rows.append(R)
R = pd.concat(rows)
R.index.name = 'name'
R.to_csv(out, float_format='%.3f')
pd.set_option('display.width', 220)
for c, g in R.groupby('case'):
    print(f'== case {c}: best 20 by the worst point {lo}-{hi} (vs {ref}) ==')
    print(g.sort_values('min', ascending=False).head(20).round(2).to_string())
