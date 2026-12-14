# usage: python -I volume_filter.py <part.stl> <centreline.csv> <bore.csv> <out.json>
# 1) clean-box volume the E118 displaces relative to the v3 +10 (study's lostvol convention, beyond s 72)
# 2) effective filter shadow for three E118s lying ~7 mm over the filter (lumped gap-flow model)
import sys, json, numpy as np, pandas as pd, trimesh
from scipy.optimize import brentq
m = trimesh.load(sys.argv[1]); C = pd.read_csv(sys.argv[2])
s, d, x, z, nx, nz = np.loadtxt(sys.argv[3], delimiter=',', skiprows=1).T
i72 = np.argmin(abs(C.s - 72)); c72 = C.loc[i72, ['x', 'y', 'z']].values.astype(float); t72 = C.loc[i72, ['tx', 'ty', 'tz']].values.astype(float)
up = m.slice_plane(c72, t72, cap=True)
solid_above = up.volume*1e-9                                  # m^3
bore_above = np.trapezoid(C.area[C.s >= 72], C.s[C.s >= 72])*1e-9
F_env = np.pi/4*np.trapezoid((d[s >= 72] + 5)**2, s[s >= 72])*1e-9
lost_L = (solid_above + bore_above - F_env)*1e3
res = dict(solid_above_s72_cm3=solid_above*1e6, bore_above_s72_cm3=bore_above*1e6, F_envelope_above_s72_cm3=F_env*1e6,
           lostvol_per_unit_L=lost_L, lostvol_three_L=3*lost_L)
# --- filter footprint from the study's lid outline (forward, half-width), clipped to start where the stacks clear it
yy = np.array([[0, 127], [29.39, 134.94], [133.19, 114.18], [202.8, 65.44]])
def area(a, b): xs = np.linspace(a, b, 2001); return np.trapezoid(2*np.interp(xs, *yy.T), xs)
rho, m_ref, dp_ref = 1.18, 0.07, 250.0
k1, k2 = .15*dp_ref/m_ref, .85*dp_ref/m_ref**2                 # whole-filter law: dp = k1 m + k2 m^2
def shadow(A_tot, frac_cov, h, W, L, back, gap_w, Ke=1.0):
    A_s = A_tot*frac_cov; A_o = A_tot - A_s
    A_e = (W*h*(1 + back) + 2*gap_w*L)*1e-6                     # exits: front, back (fraction), two gaps between units
    def dp_part(mm, A): r = A_tot/A; return k1*r*mm + k2*r*r*mm*mm
    def split(mt):
        def g(ms): return dp_part(mt - ms, A_o) - dp_part(ms, A_s) - Ke*.5*rho*(ms/(rho*A_e))**2
        ms = brentq(g, 0, mt); return ms, dp_part(mt - ms, A_o)
    ms, dp = split(m_ref)
    f = brentq(lambda f: (.15/(1-f) + .85/(1-f)**2)*dp_ref - dp, 0, .95)
    return dict(A_tot_mm2=A_tot, covered_frac=frac_cov, strip_flow_share=ms/m_ref, open_share_if_uniform=1-frac_cov,
                filter_dp_at_0p07=dp, f_equiv=f)
L = 110 - 60; W = 3*73.5
cases = {
 'low':  shadow(A_tot=1.15*area(60, 202.8), frac_cov=L*W/(1.15*area(60, 202.8)), h=7.5, W=W, L=L, back=.5, gap_w=6.5),
 'mid':  shadow(A_tot=0.92*area(60, 202.8), frac_cov=L*W/(0.92*area(60, 202.8)), h=7.0, W=W, L=L, back=.25, gap_w=5.0),
 'high': shadow(A_tot=0.85*area(60, 202.8), frac_cov=L*W/(0.85*area(60, 202.8)), h=6.4, W=W, L=L, back=0., gap_w=3.5),
}
# the Oval84 for reference: 3 mm gap, strip fwd 60..76
Lo = 76 - 60; Wo = 3*70
cases['oval84_mid'] = shadow(A_tot=0.92*area(60, 202.8), frac_cov=Lo*Wo/(0.92*area(60, 202.8)), h=3.0, W=Wo, L=Lo, back=.25, gap_w=7)
res['footprint_60_202_mm2'] = area(60, 202.8); res['filter_shadow'] = cases
json.dump(res, open(sys.argv[4], 'w'), indent=1); print(json.dumps(res, indent=1))
