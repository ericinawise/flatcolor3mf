"""Wave-tuned factory-length stack: bore profile, race band on BT's run, change over the whole pull."""
import csv, sys, json
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.argv, OUT, TAG, DES = sys.argv[:1] + ["../bellsim", "x"], sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
exec(open("shape_sweep.py").read().split("if __name__")[0])
SURF, INK, INK2, GRID = "#ffffff", "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE = "#257de0", "#f47230"
B = np.loadtxt("../digit/bt_98_run.csv", delimiter=",", skiprows=1)
bt = lambda r: float(np.interp(r, B[:, 0], B[:, 1]))
T = defaultdict(dict)
for fn in ("shape_final.csv", "shape4_035.csv", "shape3_035.csv", "shape2_035.csv", "shape_conv.csv", "plus10_035.csv"):
    try:
        for r in csv.DictReader(open(fn)):
            T[(r["tag"], float(r["dx"]))].setdefault(int(r["rpm"]), float(r["Nm"]))
    except FileNotFoundError:
        pass
rp = np.array(sorted(r for r in T[(TAG, 0.35)] if r in T[("OEM", 0.35)]))
d = np.array([bt(r) * (T[(TAG, 0.35)][r] / T[("OEM", 0.35)][r] - 1) for r in rp])
R5 = np.array([10000, 10500, 11000, 11500, 12000])
fine = [bt(r) * (T[(TAG, 0.25)][r] / T[("OEM", 0.25)][r] - 1) for r in R5] if all(r in T.get((TAG, 0.25), {}) for r in R5) else None
band = (rp >= 10000) & (rp <= 12000)
avg = np.trapezoid(d[band], rp[band]) / 2000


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
ps = np.array(prof("L", None)) * 1000; pt = np.array(prof("L", DES["all"])) * 1000
m = ps[:, 0] <= 125; mt = pt[:, 0] <= 125
a0.plot(ps[m, 0], ps[m, 1], color=INK2, lw=2, label="stock bore (model)")
a0.plot(pt[mt, 0], pt[mt, 1], color=BLUE, lw=2.4, label="wave-tuned bore")
a0.axvline(100, color="#bdbdbd", lw=1, ls="--"); a0.text(99, 56, "throttle-body\nneck starts", color=INK2, fontsize=8.5, va="top", ha="right")
for xx, lab in ((14, "flare 14 mm\n(stock 7.5)"), (15, ""), ):
    pass
a0.annotate("+2 mm under the flare", (16, 47), xytext=(22, 52), color=INK2, fontsize=8.5, arrowprops=dict(arrowstyle="-", color="#bdbdbd"))
a0.annotate("taper to −2 mm with a\n2.5 mm, 60 mm-long waist", (88, 41.2), xytext=(40, 39.2), color=INK2, fontsize=8.5,
            arrowprops=dict(arrowstyle="-", color="#bdbdbd"))
a0.set_xlabel("distance down the runner from the lip (mm, outer runner)", color=INK2)
a0.set_ylabel("bore diameter (mm)", color=INK2); a0.set_ylim(38, 62)
a0.set_title("Bore shape, stock vs wave-tuned (same length)", color=INK, fontsize=11, loc="left")
a0.legend(loc="upper right", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=9)
x = np.arange(9500, 12001, 50); z = rp >= 9500
a1.plot(x, [bt(r) for r in x], color=ORANGE, lw=3.2, label="BT Moto best run, stock (98 hp)")
a1.plot(rp[z], np.array([bt(r) for r in rp[z]]) + d[z], color=BLUE, lw=2.2, marker="o", ms=3.5, label="Wave-tuned stock-length stacks")
a1.set_xlim(9500, 12050); a1.set_ylim(88, 100); a1.set_xlabel("engine speed (rpm)", color=INK2)
a1.set_ylabel("rear-wheel hp (Dynojet, STD)", color=INK2)
a1.set_title("Race band on BT's run, 9,500-12,000", color=INK, fontsize=11, loc="left")
a1.legend(loc="lower right", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=9)
a2.axhline(0, color=INK, lw=1.2); a2.axhspan(-0.5, 0.5, color="#000000", alpha=0.05, lw=0)
a2.axvspan(10000, 12000, color=BLUE, alpha=0.04, lw=0)
a2.plot(rp, d, color=BLUE, lw=2.2, marker="o", ms=4, label=f"Wave-tuned, 0.35 mm grid (10-12k avg {avg:+.2f} whp)")
if fine:
    a2.plot(R5, fine, ls="none", marker="o", ms=9, mfc="none", mec=BLUE, mew=2,
            label=f"finest 0.25 mm grid (10-12k avg {np.trapezoid(fine, R5) / 2000:+.2f})")
a2.text(6050, 0.53, "±0.5 whp: smaller than dyno run-to-run spread", color=INK2, fontsize=8.5)
a2.set_ylim(-1.2, 1.2); a2.set_xlabel("engine speed (rpm)", color=INK2); a2.set_ylabel("change vs stock (whp)", color=INK2)
a2.set_title("Change vs stock over the whole pull", color=INK, fontsize=11, loc="left")
a2.legend(loc="lower left", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=9)
fig.suptitle("675SS stock-length stack, wave-tuned bore and bellmouth, on BT Moto's best run", color=INK, fontsize=13.5,
             x=0.01, y=0.975, ha="left", fontweight="bold")
fig.text(0.01, 0.938, "Handoff 1D engine model (fit A) applied to BT's orange run as a % change. Model frame: stock bore 45 mm; "
         "build the changes relative to your v3 bore. Not a dyno result.", color=INK2, fontsize=9.5)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(OUT, dpi=150, facecolor=SURF)
print(f"avg {avg:+.3f}", "fine", None if not fine else [round(v, 2) for v in fine])
