# Confirmation runs: case N at 1.0 mm (full curve), the six other engine sets (9-12k, 1.6 mm), grid check.
# usage: python -I analyze_confirm.py <main.csv> <cases.csv> <grid.csv> <bt.csv> <out_dir>
import sys, os, numpy as np, pandas as pd
fm, fc, fg, btf, od = sys.argv[1:6]
bt = np.loadtxt(btf, delimiter=',', skiprows=1, usecols=(0, 1)); BW = lambda r: np.interp(r, bt[:, 0], bt[:, 1])
def delta(df):
    T = df.pivot_table(index='rpm', columns='name', values='torque_nm')
    return T, T.sub(T['F'], axis=0).div(T['V2'], axis=0).mul(BW(T.index), axis=0)
BANDS = [('4-6k worst', 4000, 6000, 'min'), ('7.5-9k mean', 7500, 9000, 'mean'), ('9-10k mean', 9000, 10000, 'mean'),
         ('10-12k worst', 10000, 12000, 'min'), ('10-12k mean', 10000, 12000, 'mean'), ('10000', 10000, 10000, 'mean'),
         ('10500', 10500, 10500, 'mean'), ('11000', 11000, 11000, 'mean'), ('11500', 11500, 11500, 'mean'), ('12000', 12000, 12000, 'mean')]
def bands(d, case):
    rows = []
    for n in d.columns:
        if n in ('F', 'V2'): continue
        r = dict(name=n, case=case)
        for lab, a, b, how in BANDS:
            s = d.loc[(d.index >= a) & (d.index <= b), n]; r[lab] = getattr(s, how)() if len(s) else np.nan
        rows.append(r)
    return pd.DataFrame(rows)
pd.set_option('display.width', 230)
M = pd.read_csv(fm); T, d = delta(M)
B = bands(d, 'N'); B.to_csv(os.path.join(od, 'confirm_bands_N_1mm.csv'), index=False, float_format='%.2f')
print('== case N, 1.0 mm, vs v3 +10 =='); print(B.round(2).to_string(index=False))
C = pd.DataFrame({'rpm': T.index, 'bt_whp': BW(T.index)})
for n in T.columns: C[n + '_whp'] = BW(T.index)*T[n].values/T['V2'].values
C.to_csv(os.path.join(od, 'dyno_curves_scaled.csv'), index=False, float_format='%.2f')
print('peaks:', {n: (round(C[n + '_whp'].max(), 1), int(C.rpm[C[n + '_whp'].idxmax()])) for n in T.columns})
if os.path.exists(fc):
    rows = [bands(delta(g)[1], c) for c, g in pd.read_csv(fc).groupby('case')]
    CB = pd.concat(rows); CB.to_csv(os.path.join(od, 'confirm_bands_cases.csv'), index=False, float_format='%.2f')
    print('== other engine sets, 1.6 mm, 10-12k vs v3 +10 ==')
    print(CB[['name', 'case', '10-12k worst', '10-12k mean', '10000', '11000', '11500', '12000']].round(2).to_string(index=False))
if os.path.exists(fg):
    G = pd.read_csv(fg); rows = []
    for g, h in G.groupby('grid'):
        dd = delta(h)[1]; dd['grid'] = g; rows.append(dd.reset_index())
    for g, h in M.groupby('grid'):
        dd = delta(h)[1]; dd = dd[dd.index.isin(G.rpm.unique())]; dd['grid'] = g; rows.append(dd.reset_index())
    GG = pd.concat(rows).set_index(['grid', 'rpm']).drop(columns=['F', 'V2']).sort_index()
    GG.to_csv(os.path.join(od, 'confirm_grid.csv'), float_format='%.2f')
    print('== grid check (change vs v3 +10) =='); print(GG.round(2).to_string())
