# Geometry of the long top-end upper: route in the study's box frame, oval sections that respect the lid/filter
# envelope, a rolled bellmouth, and the tables the CAD builder and the solver need.
# usage: python -I make_long_geom.py <bore.csv> <design.json> <out_dir>
#   design.json: dL, D1, w (body law as in upper.py), Rc, Hend, th_end (deg), r_v, r_l (lip radii), lip_len (axial),
#                wall, top_max, bot_min, filter_x, w_out_max, throat_len (contraction length before the lip)
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, layout_path as L
bore, fj, out = sys.argv[1:4]; P = json.load(open(fj)); os.makedirs(out, exist_ok=True)
s0, d0, x0, z0, nx0, nz0 = np.loadtxt(bore, delimiter=',', skiprows=1).T
F = L.base_frame(bore); R, CF = F['R'], F['CF']
S0 = 72.0; D0 = float(np.interp(S0, s0, d0)); SF = float(s0[-1])
s_end = SF + P['dL']; Lp = s_end - S0; t = P['wall']
def kn(n): return math.gamma(1 + 1/n)**2/math.gamma(1 + 2/n)    # superellipse area = 4 kn a b = kn W H
# --- target area: body law of upper.py (D0 -> D1 with bulge w), lip at the end
L_lip = P['lip_len']; s_t = s_end - L_lip; Lb = s_t - S0
def body_d(s):
    u = np.clip((s - S0)/Lb, 0, 1); return D0 + (P['D1'] - D0)*u + P['w']*4*u*(1 - u)
# --- route (box frame): straight a, arc Rc to th_end, straight b; ends at height Hend
th_e = math.radians(P['th_end'])
a, b, Larc = L.solve_ab(F['B0'], F['th0'], P['Rc'], th_e, Lp, P['Hend'])
assert a >= -1e-6 and b >= -1e-6, ('route does not close', a, b)
ss, Q, hh = L.path(F['B0'], F['th0'], max(a, 0), P['Rc'], th_e, max(b, 0), 0., ds=0.25)
ss = ss + S0
st = np.unique(np.r_[np.arange(S0, s_t, 0.5), s_t + L_lip*np.sin(np.linspace(0, np.pi/2, 31)), s_end])
st = st[st <= s_end + 1e-9]
X = np.interp(st, ss, Q[:, 0]); Y = np.interp(st, ss, Q[:, 1]); H = np.interp(st, ss, hh)
# outer-height limit from the envelope (bend-plane extent projected on the vertical)
c = np.abs(np.cos(H)) + 1e-9
over = X > P['filter_x'] - 8                          # over the filter: keep bot_min
near_mouth = st >= s_t - P['throat_len']             # behind the filter edge only the mouth is held above bot_well
bmin = np.where(over, P['bot_min'], np.where(near_mouth, P.get('bot_well', -1e9), -1e9))
Hout_top = 2*(P['top_max'] - Y)/c
Hout_bot = 2*np.maximum(Y - bmin, 0)/c
Hout_max = np.minimum(Hout_top, Hout_bot)
# no steeper than 0.6 mm of height per mm of length (both directions), so the outline flattens gradually
for _ in range(2):
    for i in range(1, len(st)): Hout_max[i] = min(Hout_max[i], Hout_max[i-1] + 0.6*(st[i] - st[i-1]))
    for i in range(len(st) - 2, -1, -1): Hout_max[i] = min(Hout_max[i], Hout_max[i+1] + 0.6*(st[i+1] - st[i]))
# throat: the lip adds 2(r + wall) outside the throat, so the throat height is set by the envelope at the rim
i_t = np.searchsorted(st, s_t)
H_t_max = float(Hout_max[-1]) - 2*(P['r_v'] + t); W_t_max = P['w_out_max'] - 2*(P['r_l'] + t)
rows = []
for s, x, y, h, hom in zip(st, X, Y, H, Hout_max):
    D = float(body_d(min(s, s_t))); A = math.pi/4*D*D
    Hin_cap = hom - 2*t; Win_cap = P['w_out_max'] - 2*t
    if s >= s_t - P['throat_len']:                    # contract smoothly to the throat the rim allows
        g = min(1., (s - (s_t - P['throat_len']))/P['throat_len']); g = g*g*(3 - 2*g)
        Hin_cap = min(Hin_cap, (1 - g)*Hin_cap + g*H_t_max)
        Win_cap = (1 - g)*Win_cap + g*W_t_max
    if D <= Hin_cap: Hb, n = D, 2.0
    else:
        Hb = Hin_cap; n = 2 + 2*min(1., (D - Hb)/8)
    Wb = min(A/(kn(n)*Hb), Win_cap)                   # width cap: neighbours at 77 mm pitch, then the rim; area follows
    if s > s_t:                                       # rolled lip: quarter-ellipse flare in both directions
        aa = math.asin(min(1., (s - s_t)/L_lip))
        Hs, Ws = Hb + 2*P['r_v']*(1 - math.cos(aa)), Wb + 2*P['r_l']*(1 - math.cos(aa))
    else: Hs, Ws = Hb, Wb
    A_act = kn(n)*Hs*Ws
    rows.append(dict(s_mm=s, box_fwd=x, box_h=y, heading_deg=math.degrees(h), bend_id_mm=Hs, lateral_id_mm=Ws, n=n,
                     area=A_act, equivalent_d_mm=math.sqrt(4*A_act/math.pi), hout_max=hom))
G = pd.DataFrame(rows)
# lip: continue the last throat shape value of n through the flare
# part frame: route points and bend-plane normals
Ppart = (G[['box_fwd', 'box_h']].values - [0, 4]) @ R + CF
T = np.c_[np.cos(np.radians(G.heading_deg)), np.sin(np.radians(G.heading_deg))] @ R
G['x_mm'], G['z_mm'] = Ppart[:, 0], Ppart[:, 1]; G['nx'], G['nz'] = T[:, 1], -T[:, 0]
G['sq'] = 2 - 4/G.n
G['wall'] = t + 0.5*np.clip((84 - G.s_mm)/12, 0, 1)
G['lateral_od_mm'] = G.lateral_id_mm + 2*G.wall; G['bend_od_mm'] = G.bend_id_mm + 2*G.wall
# check the joint against the v3 +10 frame at s 72
j = np.argmin(abs(s0 - S0))
print('joint check: part xz', Ppart[0].round(3), 'vs', [round(x0[j], 3), round(z0[j], 3)], 'normal', (G.nx[0].round(4), G.nz[0].round(4)), 'vs', (round(nx0[j], 4), round(nz0[j], 4)))
lo = pd.DataFrame(dict(s_mm=s0, equivalent_d_mm=d0, x_mm=x0, z_mm=z0, nx=nx0, nz=nz0, lateral_id_mm=d0, bend_id_mm=d0, sq=0.))
lo = lo[(lo.s_mm >= 14.5) & (lo.s_mm < S0)]
ID = pd.concat([lo, G[['s_mm', 'equivalent_d_mm', 'x_mm', 'z_mm', 'nx', 'nz', 'lateral_id_mm', 'bend_id_mm', 'sq']]], ignore_index=True)
ID.to_csv(os.path.join(out, 'design_id.csv'), index=False, float_format='%.6f')
G[['s_mm', 'x_mm', 'z_mm', 'nx', 'nz', 'lateral_id_mm', 'bend_id_mm', 'lateral_od_mm', 'bend_od_mm', 'sq']].to_csv(os.path.join(out, 'design_upper.csv'), index=False, float_format='%.6f')
G.to_csv(os.path.join(out, 'sections_box.csv'), index=False, float_format='%.4f')
# envelope report
top = G.box_h + G.bend_od_mm/2*np.abs(np.cos(np.radians(G.heading_deg)))
bot = G.box_h - G.bend_od_mm/2*np.abs(np.cos(np.radians(G.heading_deg)))
rim = G.iloc[-1]
rep = dict(route=dict(a=a, Rc=P['Rc'], b=b, arc=Larc), s_end=s_end, mouth_centre_box=[rim.box_fwd, rim.box_h],
           throat=dict(H=G.bend_id_mm.iloc[i_t], W=G.lateral_id_mm.iloc[i_t], eqD=G.equivalent_d_mm.iloc[i_t]),
           mouth=dict(H=rim.bend_id_mm, W=rim.lateral_id_mm, eqD=rim.equivalent_d_mm, H_out=rim.bend_od_mm, W_out=rim.lateral_od_mm),
           max_top=float(top.max()), min_bottom_over_filter=float(bot[G.box_fwd > P['filter_x']].min()) if (G.box_fwd > P['filter_x']).any() else None,
           max_width_out=float(G.lateral_od_mm.max()), min_eqD_above_72=float(G.equivalent_d_mm[G.s_mm > 75].min()))
json.dump(rep, open(os.path.join(out, 'geom_report.json'), 'w'), indent=1, default=float)
print(json.dumps(rep, indent=1, default=lambda v: round(float(v), 2)))
