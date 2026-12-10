"""Independent read of the archived final-cycle traces (first branch). usage: python -I pulse_check.py study_dir out.csv"""
import sys, csv, numpy as np
D, OUT = sys.argv[1], sys.argv[2]
IVO, IVC = -25.0, 255.0
rows = []
def load(tag, rpm):
    a = np.genfromtxt(f"{D}/pulse_{tag}_{rpm}.csv", delimiter=",", names=True)
    return a
for rpm in (8250, 10500, 11500):
    for tag in ("F", "Roll", "O084_+00", "T29_L-08_U+0", "T29_L+08_U+0"):
        try: a = load(tag, rpm)
        except OSError: continue
        th = a["crank_deg"]; m = a["instant_valve_kg_s"]; pp = a["port_pa"]; box = a["box_pa"]; lip = a["left_kg_s"]
        # spread of the three mouth pressures (one shared chamber)
        spread = np.max(np.abs(np.c_[a["left_mouth_pa"], a["center_mouth_pa"], a["right_mouth_pa"]] - box[:, None]))
        dps = 1.0 / (6.0 * rpm)           # seconds per crank degree
        # samples are ~1 deg apart and irregular: integrate with the trapezoid rule over the periodic cycle
        thc = np.r_[th, th[0] + 720]; mc = np.r_[m, m[0]]; lc = np.r_[lip, lip[0]]
        cyc_valve = np.trapezoid(mc, thc) * dps; cyc_lip = np.trapezoid(lc, thc) * dps
        # intake event, wrapping IVO (695 deg) into the previous part of the same periodic cycle
        sh = np.where(th >= 360, th - 720, th); o = np.argsort(sh); t2, m2, p2 = sh[o], m[o], pp[o]
        w = (t2 >= IVO) & (t2 <= IVC)
        fwd = np.trapezoid(np.clip(m2[w], 0, None), t2[w]) * dps; back = np.trapezoid(np.clip(-m2[w], 0, None), t2[w]) * dps
        late = (t2 >= 180) & (t2 <= 220); close = (t2 >= 220) & (t2 <= IVC)
        bk = (t2 >= 180) & (t2 <= IVC) & (m2 < 0)
        rows.append(dict(rpm=rpm, tag=tag, n=len(th), dtheta_max=float(np.max(np.diff(th))), mouth_spread_pa=float(spread),
                         net_intake_mg=1e6 * (fwd - back), forward_mg=1e6 * fwd, backflow_mg=1e6 * back,
                         backflow_after_BDC_mg=1e6 * np.trapezoid(np.clip(-m2[(t2 >= 180) & (t2 <= IVC)], 0, None), t2[(t2 >= 180) & (t2 <= IVC)]) * dps,
                         cycle_valve_mg=1e6 * cyc_valve, cycle_lip_mg=1e6 * cyc_lip, lip_minus_valve_pct=100 * (cyc_lip / cyc_valve - 1),
                         port_mean_180_220_kpa=float(np.mean(p2[late])) / 1e3, port_mean_220_ivc_kpa=float(np.mean(p2[close])) / 1e3,
                         box_mean_kpa=float(np.mean(box)) / 1e3, cyl_at_ivc_kpa=float(np.interp(IVC, t2, a["cyl_pa"][o])) / 1e3,
                         port_at_ivc_kpa=float(np.interp(IVC, t2, p2)) / 1e3,
                         port_peak_deg_120_260=float(t2[(t2 >= 120) & (t2 <= 260)][np.argmax(p2[(t2 >= 120) & (t2 <= 260)])]),
                         first_reversal_after_BDC_deg=float(t2[bk][0]) if bk.any() else float("nan")))
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
cols = ["rpm", "tag", "net_intake_mg", "backflow_after_BDC_mg", "port_mean_180_220_kpa", "port_mean_220_ivc_kpa", "port_at_ivc_kpa", "cyl_at_ivc_kpa", "port_peak_deg_120_260", "first_reversal_after_BDC_deg", "lip_minus_valve_pct", "mouth_spread_pa", "dtheta_max"]
print(" ".join(f"{c[:13]:>13}" for c in cols))
for r in rows:
    print(" ".join(f"{r[c]:>13.3f}" if isinstance(r[c], float) else f"{str(r[c])[:13]:>13}" for c in cols))
