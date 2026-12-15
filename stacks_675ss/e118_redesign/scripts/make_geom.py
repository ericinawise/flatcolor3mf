# Build the CAD input tables for a chosen upper: the design ID (s 14.5 to the mouth) and the upper OD (s 72 on),
# in the v3 part frame, on the v3 +10's own route (the study's fitted FS10 +1 centreline, bore.csv).
# The route is kept as is; a longer upper continues straight along the v3 +10's final (straight) bell axis.
# usage: python -I make_geom.py <scripts_dir> <bore.csv> <dL> <D1> <w> <r> <ba> <out_dir>
import sys, os
sys.path.insert(0, sys.argv[1])
import numpy as np, pandas as pd
bore = sys.argv[2]; dL, D1, w, r, ba = map(float, sys.argv[3:8]); out = sys.argv[8]
s, d, x, z, nx, nz = np.loadtxt(bore, delimiter=',', skiprows=1).T
# equivalent bore: the v3 +10 below s 72, then the design (same function the solver runs use)
fs, fd = s, d
S0 = 72.0; D0 = float(np.interp(S0, fs, fd)); SF = float(fs[-1])
Lt = SF + dL - S0; Lb = Lt - ba*r
def deq(q):
    q = np.asarray(q, float); o = np.interp(q, fs, fd)
    t = np.clip((q - S0)/Lb, 0, 1); body = D0 + (D1 - D0)*t + w*4*t*(1 - t)
    a = np.arcsin(np.clip((q - S0 - Lb)/(ba*r), 0, 1)); bell = D1 + 2*r*(1 - np.cos(a))
    return np.where(q <= S0, o, np.where(q <= S0 + Lb, body, bell))
S_END = SF + dL
st = np.unique(np.r_[np.arange(14.5, S_END, 0.25), S0 + Lb + ba*r*np.sin(np.linspace(0, np.pi/2, 41)), S_END])
st = st[(st >= 14.5) & (st <= S_END + 1e-9)]
# route: v3 +10 centreline, straight extension past its end along the final tangent
t_end = np.array([-nz[-1], nx[-1]]); t_end /= np.linalg.norm(t_end)
X = np.where(st <= SF, np.interp(st, s, x), x[-1] + (st - SF)*t_end[0])
Z = np.where(st <= SF, np.interp(st, s, z), z[-1] + (st - SF)*t_end[1])
NX = np.where(st <= SF, np.interp(st, s, nx), nx[-1]); NZ = np.where(st <= SF, np.interp(st, s, nz), nz[-1])
nn = np.hypot(NX, NZ); NX, NZ = NX/nn, NZ/nn
D = deq(st)
LAT_MAX = 66.0                                   # lateral ID cap: 77 mm pitch, 2.5 mm walls, 6 mm between rims
lat = np.minimum(D, LAT_MAX); bend = D**2/lat    # equal-area ellipse where the cap bites (bell only)
ID = pd.DataFrame(dict(s_mm=st, equivalent_d_mm=D, x_mm=X, z_mm=Z, nx=NX, nz=NZ, lateral_id_mm=lat, bend_id_mm=bend))
up = ID[ID.s_mm >= S0].copy()
wall = 2.5 + 0.5*np.clip((84 - up.s_mm)/12, 0, 1)                 # 3.0 at the s 72 joint (covers the v3 OD), 2.5 from s 84
up['lateral_od_mm'] = up.lateral_id_mm + 2*wall; up['bend_od_mm'] = up.bend_id_mm + 2*wall
os.makedirs(out, exist_ok=True)
ID.to_csv(os.path.join(out, 'design_id.csv'), index=False, float_format='%.6f')
up.drop(columns='equivalent_d_mm').to_csv(os.path.join(out, 'design_upper.csv'), index=False, float_format='%.6f')
print('s_end', round(S_END, 2), 'mouth ID', round(D[-1], 2), 'lat x bend', round(lat[-1], 2), round(bend[-1], 2),
      'rim OD lat x bend', round(lat[-1] + 5, 2), round(bend[-1] + 5, 2), 'n', len(ID))
