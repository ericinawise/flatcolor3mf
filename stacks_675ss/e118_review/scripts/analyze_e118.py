# usage: python -I analyze_e118.py <dir with main/cases/grid/loss.csv> <bt.csv>
# Scaled whp = BT whp(rpm) * T_design / T_V2 (V2 = stock approximation, taken to match the BT run).
import sys, os, numpy as np, pandas as pd
D, btf = sys.argv[1:3]
bt = np.loadtxt(btf, delimiter=',', skiprows=1, usecols=(0, 1))
BW = lambda r: np.interp(r, bt[:, 0], bt[:, 1])
BANDS = {'3-6k mean': (3000, 6000, 'mean'), '4-6k worst': (4000, 6000, 'min'), '7.5-9k mean': (7500, 9000, 'mean'),
         '8250': (8250, 8250, 'mean'), '9-10k mean': (9000, 10000, 'mean'), '10-11.5k mean': (10000, 11500, 'mean'),
         '11500': (11500, 11500, 'mean'), '12000': (12000, 12000, 'mean'), '10-12k mean': (10000, 12000, 'mean')}
def bands(g):
    r = {}
    for k, (a, b, how) in BANDS.items():
        s = g[(g.index >= a) & (g.index <= b)]; r[k] = getattr(s, how)() if len(s) else np.nan
    r['best_gain'] = g.max(); r['best_gain_rpm'] = int(g.idxmax()); r['worst_loss'] = g.min(); r['worst_loss_rpm'] = int(g.idxmin())
    return r
def table(df, ref='F', case=None):
    T = df.pivot(index='rpm', columns='variant', values='torque_nm')
    rows = []
    for v in T.columns:
        if v in ('V2',): continue
        g = BW(T.index)*(T[v]-T[ref])/T['V2']
        rows.append(dict(variant=v, case=case, **bands(pd.Series(g.values, index=T.index))))
    return pd.DataFrame(rows), T
out = {}
M = pd.read_csv(os.path.join(D, 'main.csv'))
B, T = table(M)
B.to_csv(os.path.join(D, 'e118_bands_vs_v3p10.csv'), index=False, float_format='%.2f')
curves = pd.DataFrame({'rpm': T.index, 'bt_whp': BW(T.index)})
for v in T.columns: curves[v + '_whp'] = BW(T.index)*T[v].values/T['V2'].values
curves.to_csv(os.path.join(D, 'dyno_curves_scaled.csv'), index=False, float_format='%.2f')
pd.set_option('display.width', 220)
print('== case N, 1.0 mm, vs v3 +10 (scaled whp) =='); print(B.round(2).to_string(index=False))
pk = curves.drop(columns='rpm').agg(['max', 'idxmax']).T; pk['rpm_at_max'] = curves.rpm.values[pk['idxmax'].astype(int)]
print('== peak scaled whp in 3-12k =='); print(pk[['max', 'rpm_at_max']].round(1).to_string())
if os.path.exists(os.path.join(D, 'cases.csv')):
    Cc = pd.read_csv(os.path.join(D, 'cases.csv')); rows = []
    for c, g in Cc.groupby('case'):
        b, _ = table(g, case=c); rows.append(b)
    CB = pd.concat(rows); CB.to_csv(os.path.join(D, 'e118_cases_bands.csv'), index=False, float_format='%.2f')
    print('== other engine-assumption cases, 1.6 mm =='); print(CB[CB.variant.isin(['E118', 'Roll'])].round(2).to_string(index=False))
if os.path.exists(os.path.join(D, 'grid.csv')):
    G = pd.read_csv(os.path.join(D, 'grid.csv'))
    G = pd.concat([G, M[M.rpm.isin(G.rpm.unique()) & M.variant.isin(G.variant.unique())]])
    P = G.pivot_table(index=['grid', 'rpm'], columns='variant', values='torque_nm')
    P['E118_vs_F_whp'] = BW(P.index.get_level_values(1))*(P.E118-P.F)/P.V2
    P['Roll_vs_F_whp'] = BW(P.index.get_level_values(1))*(P.Roll-P.F)/P.V2
    GT = P[['E118_vs_F_whp', 'Roll_vs_F_whp']].unstack(0); GT.to_csv(os.path.join(D, 'e118_grid_check.csv'), float_format='%.3f')
    print('== grid check (whp vs v3 +10) =='); print(GT.round(2).to_string())
if os.path.exists(os.path.join(D, 'loss.csv')):
    L = pd.read_csv(os.path.join(D, 'loss.csv'))
    L = pd.concat([L, M[M.variant.isin(['F', 'V2', 'E118', 'E118_bell']) & M.rpm.isin(L.rpm.unique())]])
    b, _ = table(L); b = b[b.variant.str.startswith('E118')]
    b.to_csv(os.path.join(D, 'e118_lip_loss_check.csv'), index=False, float_format='%.2f')
    print('== lip loss sensitivity (500 rpm steps) =='); print(b.round(2).to_string(index=False))
