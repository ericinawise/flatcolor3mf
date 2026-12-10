# usage: python -I summarize.py <main.csv> <bt.csv> <outdir>
# Pairs every variant against F (open-box v3 +10), F_lid and F_lid_hi (v3 +10 with its
# own lid penalty), in the study's scaled-hp convention: BT(rpm) * dT / T_V2.
import sys, os, numpy as np, pandas as pd
raw, btf, od = sys.argv[1:4]
df = pd.read_csv(raw)
bt = np.loadtxt(btf, delimiter=',', skiprows=1, usecols=(0, 1))
T = df.pivot(index='rpm', columns='variant', values='torque_nm')
bw = pd.Series(np.interp(T.index, bt[:, 0], bt[:, 1]), index=T.index)
def hp(a, b): return bw*(T[a]-T[b])/T['V2']
oval = ['Roll', 'R_filter', 'R_mouthK', 'R_end18', 'R_low', 'R_mid', 'R_high', 'R_step45']
long = []
for ref in ['F', 'F_lid', 'F_lid_hi']:
    for o in oval:
        long.append(pd.DataFrame({'rpm': T.index, 'oval_variant': o, 'reference': ref, 'hp_scaled': hp(o, ref).values}))
long.append(pd.DataFrame({'rpm': T.index, 'oval_variant': 'F_lid', 'reference': 'F', 'hp_scaled': hp('F_lid', 'F').values}))
long.append(pd.DataFrame({'rpm': T.index, 'oval_variant': 'F_lid_hi', 'reference': 'F', 'hp_scaled': hp('F_lid_hi', 'F').values}))
L = pd.concat(long); L.to_csv(os.path.join(od, 'installed_hp_vs_ref.csv'), index=False, float_format='%.3f')
bands = {'3-4k worst': (3000, 4000, 'min'), '4-6k worst': (4000, 6000, 'min'), '4-6k mean': (4000, 6000, 'mean'),
         '7.5-9k mean': (7500, 9000, 'mean'), '8250': (8250, 8250, 'mean'), '10-11.5k mean': (10000, 11500, 'mean'),
         '11500': (11500, 11500, 'mean'), '12000': (12000, 12000, 'mean')}
rows = []
for (o, ref), g in L.groupby(['oval_variant', 'reference'], sort=False):
    g = g.set_index('rpm').hp_scaled
    r = {'variant': o, 'vs': ref}
    for k, (a, b, how) in bands.items():
        s = g[(g.index >= a) & (g.index <= b)]
        r[k] = getattr(s, how)()
    r['peak_gain_rpm'] = int(g.idxmax()); r['peak_gain'] = g.max()
    rows.append(r)
B = pd.DataFrame(rows); B.to_csv(os.path.join(od, 'installed_bands.csv'), index=False, float_format='%.2f')
pd.set_option('display.width', 200)
print(B.round(2).to_string(index=False))
