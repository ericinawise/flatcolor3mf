# usage: python -I pair.py <raw.csv> <bt.csv> <out_paired.csv>
import sys, numpy as np, pandas as pd
raw, btf, out = sys.argv[1:4]
df = pd.read_csv(raw)
bt = np.loadtxt(btf, delimiter=',', skiprows=1, usecols=(0, 1))
f = df[df.variant == 'F'].set_index('rpm').torque_nm
v = df[df.variant == 'V2'].set_index('rpm').torque_nm
df['bt_whp'] = np.interp(df.rpm, bt[:, 0], bt[:, 1])
df['dT_vs_F_nm'] = df.torque_nm - df.rpm.map(f)
df['hp_vs_F_scaled'] = df.bt_whp*df.dT_vs_F_nm/df.rpm.map(v)
df['hp_vs_V2_scaled'] = df.bt_whp*(df.torque_nm/df.rpm.map(v) - 1)
df.to_csv(out, index=False)
print(df.pivot(index='rpm', columns='variant', values='hp_vs_F_scaled').round(2).to_string())
