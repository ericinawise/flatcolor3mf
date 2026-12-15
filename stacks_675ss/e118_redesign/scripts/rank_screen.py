# Rank the open-box screen. Scaled whp change vs the v3 +10 = BT(rpm) * (T - T_F) / T_V2.
# usage: python -I rank_screen.py <screen.csv> <bt.csv> <out_ranked.csv>
import sys, numpy as np, pandas as pd
f, btf, out = sys.argv[1:4]
bt = np.loadtxt(btf, delimiter=',', skiprows=1, usecols=(0, 1)); BW = lambda r: np.interp(r, bt[:, 0], bt[:, 1])
S = pd.read_csv(f)
T = S.pivot_table(index='rpm', columns='name', values='torque_nm')
d = T.sub(T['F'], axis=0).div(T['V2'], axis=0).mul(BW(T.index), axis=0)
info = S.groupby('name')[['K', 'lost3_L', 's_mouth', 'D_mouth']].first()
R = pd.DataFrame({'min': d.min(), 'mean': d.mean(), 'at10000': d.loc[10000], 'at11000': d.loc[11000], 'at11500': d.loc[11500],
                  'at12000': d.loc[12000], 'spread': d.max() - d.min()}).join(info)
R['n'] = T.count()
R = R[R.n == R.n.max()].drop(columns='n')
p = R.index.to_series().str.extract(r'U([+-]\d+)_D(\d+)_w([+-]\d+)_r(\d+)').astype(float)
R[['dL', 'D1', 'w', 'r']] = p.values
R = R.sort_values('min', ascending=False)
R.to_csv(out, float_format='%.3f')
pd.set_option('display.width', 200)
print('controls:'); print(R.loc[[i for i in ('P0', 'V2', 'F') if i in R.index]].round(2).to_string())
print('\nbest by worst point 10-12k:'); print(R.head(25).round(2).to_string())
print('\nbest by mean 10-12k:'); print(R.sort_values('mean', ascending=False).head(15).round(2).to_string())
print('\nbest min per length change:')
print(R.dropna(subset=['dL']).sort_values('min', ascending=False).groupby('dL').head(1).sort_values('dL').round(2).to_string())
