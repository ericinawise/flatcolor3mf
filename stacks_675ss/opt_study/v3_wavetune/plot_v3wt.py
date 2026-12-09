"""Wave-tuned v3 (the uploaded STEP): bore profile, race band on BT's run, change vs stock over the pull.
usage: python plot_v3wt.py out.png TAG"""
import csv, sys, json
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
OUT, TAG = sys.argv[1], sys.argv[2]
sys.argv = sys.argv[:1] + ["../bellsim", "none"]
import v3_tune as t
SURF, INK, INK2, GRID, GREY = "#ffffff", "#191919", "#666666", "#e6e6e6", "#8a8a8a"
BLUE, ORANGE = "#257de0", "#f47230"
B = np.loadtxt("../digit/bt_98_run.csv", delimiter=",", skiprows=1)
bt = lambda r: float(np.interp(r, B[:, 0], B[:, 1]))
T = defaultdict(dict)
for fn in ("v3t1_035.csv", "v3t2_035.csv", "v3t3_035.csv", "v3wide_035.csv", "v3conf_025.csv"):
    try:
        for r in csv.DictReader(open(fn)):
            T[(r["tag"], float(r["dx"]))].setdefault(int(r["rpm"]), float(r["Nm"]))
    except FileNotFoundError:
        pass
def delta(tag, dx):
    rp = np.array(sorted(r for r in T[(tag, dx)] if r in T[("OEM", dx)]))
    return rp, np.array([bt(r) * (T[(tag, dx)][r] / T[("OEM", dx)][r] - 1) for r in rp])
def bavg(rp, d):
    m = (rp >= 10000) & (rp <= 12000); return np.trapezoid(d[m], rp[m]) / 2000
rv, dv = delta("V3", 0.35); rt, dt = delta(TAG, 0.35)
fv = delta("V3", 0.25); ft = delta(TAG, 0.25)
def style(ax):
    ax.set_facecolor(SURF)
    for k, s in ax.spines.items():
        s.set_visible(k in ("left", "bottom")); s.set_color("#bdbdbd")
    ax.tick_params(colors=INK2, labelsize=9.5); ax.grid(True, color=GRID, lw=0.7); ax.set_axisbelow(True)
fig = plt.figure(figsize=(13, 11), facecolor=SURF)
gsp = fig.add_gridspec(2, 2, height_ratios=[1, 1], width_ratios=[1, 1.1])
a0 = fig.add_subplot(gsp[0, 0]); a1 = fig.add_subplot(gsp[0, 1]); a2 = fig.add_subplot(gsp[1, :])
for a in (a0, a1, a2):
    style(a)
des = json.load(open("v3t3_spec.json"))["designs"].get(TAG) or json.load(open("v3conf_spec.json"))["designs"][TAG]
x0, d0, _ = t.v3_design({}); x1, d1, _ = t.v3_design(des)
a0.plot(x0, d0, color=GREY, lw=2, ls=(0, (5, 2)), label="v3 as uploaded")
a0.plot(x1, d1, color=BLUE, lw=2.4, label="wave-tuned")
a0.axhline(40.1, color="#bdbdbd", lw=1, ls=":")
a0.text(2, 40.35, "40.1: v3's own narrowest point (floor)", color=INK2, fontsize=8.5)
a0.annotate("lip and outer flare\nunchanged", (4, 57), xytext=(18, 62), color=INK2, fontsize=8.5, arrowprops=dict(arrowstyle="-", color="#bdbdbd"))
a0.annotate("2 mm narrower at the\ntop of the bore", (20, 48.0), xytext=(30, 52.5), color=INK2, fontsize=8.5, arrowprops=dict(arrowstyle="-", color="#bdbdbd"))
a0.annotate("waist held at 40.1\nfor about 20 mm", (85, 40.1), xytext=(62, 37.6), color=INK2, fontsize=8.5, arrowprops=dict(arrowstyle="-", color="#bdbdbd"))
a0.annotate("ring and socket\nunchanged", (108, 40.4), xytext=(92, 46), color=INK2, fontsize=8.5, arrowprops=dict(arrowstyle="-", color="#bdbdbd"))
a0.set_xlim(0, 112); a0.set_ylim(36, 72)
a0.set_xlabel("distance along the centreline from the lip crest (mm)", color=INK2)
a0.set_ylabel("bore diameter (mm)", color=INK2)
a0.set_title("Bore, v3 as uploaded vs wave-tuned (same length)", color=INK, fontsize=11, loc="left")
a0.legend(loc="upper right", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=9)
xx = np.arange(9500, 12001, 50)
a1.plot(xx, [bt(r) for r in xx], color=ORANGE, lw=3.2, label="BT Moto best run, stock stacks (98 hp)")
z = rv >= 9500
a1.plot(rv[z], np.array([bt(r) for r in rv[z]]) + dv[z], color=GREY, lw=2, ls=(0, (5, 2)), marker="o", ms=3, label="v3 as uploaded")
z = rt >= 9500
a1.plot(rt[z], np.array([bt(r) for r in rt[z]]) + dt[z], color=BLUE, lw=2.2, marker="o", ms=3.5, label="wave-tuned v3")
a1.set_xlim(9500, 12050); a1.set_ylim(88, 100); a1.set_xlabel("engine speed (rpm)", color=INK2)
a1.set_ylabel("rear-wheel hp (Dynojet, STD)", color=INK2)
a1.set_title("Race band on BT's run, 9,500-12,000", color=INK, fontsize=11, loc="left")
a1.legend(loc="lower right", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=9)
a2.axhline(0, color=INK, lw=1.2); a2.axhspan(-0.5, 0.5, color="#000000", alpha=0.05, lw=0)
a2.axvspan(10000, 12000, color=BLUE, alpha=0.04, lw=0)
a2.plot(rv, dv, color=GREY, lw=2, ls=(0, (5, 2)), marker="o", ms=3.5, label=f"v3 as uploaded (10-12k avg {bavg(rv, dv):+.2f} whp)")
a2.plot(rt, dt, color=BLUE, lw=2.2, marker="o", ms=4, label=f"wave-tuned v3 (10-12k avg {bavg(rt, dt):+.2f} whp)")
if len(ft[0]) >= 5 and len(fv[0]) >= 5:
    a2.plot(*fv, ls="none", marker="o", ms=9, mfc="none", mec=GREY, mew=2, label=f"finest grid, as uploaded (avg {bavg(*fv):+.2f})")
    a2.plot(*ft, ls="none", marker="o", ms=9, mfc="none", mec=BLUE, mew=2, label=f"finest grid, wave-tuned (avg {bavg(*ft):+.2f})")
a2.text(rv.min() + 50, 0.53, "±0.5 whp: smaller than dyno run-to-run spread", color=INK2, fontsize=8.5)
a2.set_ylim(-1.6, 1.6); a2.set_xlabel("engine speed (rpm)", color=INK2); a2.set_ylabel("change vs stock stacks (whp)", color=INK2)
a2.set_title("Change vs stock over the pull", color=INK, fontsize=11, loc="left")
a2.legend(loc="lower left", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=9, ncol=2)
fig.suptitle("675SS stock-length performance stack v3: wave-tuned bore, on BT Moto's best run", color=INK, fontsize=13.5,
             x=0.01, y=0.975, ha="left", fontweight="bold")
fig.text(0.01, 0.938, "Handoff 1D engine model (fit A) with your v3's measured bore, applied to BT's orange run as a % change "
         "against the stock stacks. Not a dyno result.", color=INK2, fontsize=9.5)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(OUT, dpi=150, facecolor=SURF)
print("0.35 avg v3", round(bavg(rv, dv), 3), "tuned", round(bavg(rt, dt), 3))
if len(ft[0]): print("0.25", dict(zip(fv[0].tolist(), fv[1].round(2).tolist())), dict(zip(ft[0].tolist(), ft[1].round(2).tolist())))
