"""What length/bore should the v3 stack be for 10-12k? Size sweep + best sizes on BT Moto's best run."""
import csv, sys, os
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
SURF, INK, INK2, GRID = "#ffffff", "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
bt_csv, out_png = sys.argv[1], sys.argv[2]
B = np.loadtxt(bt_csv, delimiter=",", skiprows=1)
bt = lambda r: float(np.interp(r, B[:, 0], B[:, 1]))
T = defaultdict(dict)
for fn, ren in (("plus10_035.csv", {"C=F+10;L=F+10;R=F+10": "C=+10/b+0;L=+10/b+0;R=+10/b+0"}), ("v3_sweep_035.csv", {}), ("v3_conv.csv", {})):
    if os.path.exists(fn):
        for r in csv.DictReader(open(fn)):
            t = ren.get(r["tag"], r["tag"])
            T[(t, float(r["dx"]))].setdefault(int(r["rpm"]), float(r["Nm"]))
O = T[("OEM", 0.35)]
RB = np.arange(10000, 12001, 250)
R5 = np.array([10000, 10500, 11000, 11500, 12000])
all3 = lambda d, b=0: f"C={d:+d}/b{b:+d};L={d:+d}/b{b:+d};R={d:+d}/b{b:+d}"


def dl(tag, g, rr):
    return np.array([bt(r) * (T[(tag, g)][r] / T[("OEM", g)][r] - 1) for r in rr])


def avg(d, rr, a, b):
    m = (rr >= a) & (rr <= b)
    return np.trapezoid(d[m], rr[m]) / (b - a)


def settled(tag):
    """Finest grid (0.25 mm); the 0.5 / 0.35 / 0.25 mm results agree within about 0.15 whp for these sizes."""
    if all(r in T.get((tag, 0.25), {}) and r in T.get(("OEM", 0.25), {}) for r in R5):
        return dl(tag, 0.25, R5)
    return None


def style(ax):
    ax.set_facecolor(SURF)
    for k, s in ax.spines.items():
        s.set_visible(k in ("left", "bottom")); s.set_color("#bdbdbd")
    ax.tick_params(colors=INK2, labelsize=9.5)
    ax.grid(True, color=GRID, lw=0.7); ax.set_axisbelow(True)


fig = plt.figure(figsize=(13, 11), facecolor=SURF)
gsp = fig.add_gridspec(2, 2, height_ratios=[1, 1.05], width_ratios=[0.9, 1.1])
a0 = fig.add_subplot(gsp[0, 0]); a1 = fig.add_subplot(gsp[0, 1]); a2 = fig.add_subplot(gsp[1, :])
for a in (a0, a1, a2):
    style(a)
# size sweep (all three the same length, v3 bore)
L = [-15, -10, -5, 0, 5, 10]
s10 = [0.0 if d == 0 else avg(dl(all3(d), 0.35, RB), RB, 10000, 12000) for d in L]
s11 = [0.0 if d == 0 else avg(dl(all3(d), 0.35, RB), RB, 11000, 12000) for d in L]
lo = [0.0 if d == 0 else dl(all3(d), 0.35, RB).min() for d in L]
a0.axhline(0, color=INK2, lw=0.9)
a0.plot(L, s10, color=INK, lw=2.2, marker="o", ms=7, label="average over 10,000-12,000")
a0.plot(L, s11, color=INK2, lw=2, ls="--", marker="s", ms=6, label="average over 11,000-12,000")
a0.plot(L, lo, color="#bdbdbd", lw=1.6, ls=":", marker="v", ms=6, label="worst single point, 10-12k")
for x, y in zip(L, s10):
    a0.annotate(f"{y:+.2f}", (x, y), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5, color=INK)
a0.set_xticks(L); a0.set_xticklabels(["−15", "−10", "−5", "stock", "+5", "+10"])
a0.set_xlabel("v3 length change, all three runners (mm through the bend)", color=INK2)
a0.set_ylabel("change vs stock (whp)", color=INK2)
a0.set_title("Which length? (v3 bore, all three the same)", color=INK, fontsize=11, loc="left")
a0.legend(loc="lower center", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=8.5)
SETS = [(all3(-10), "All three −10 mm", BLUE), ("L=-10/b+0;R=-10/b+0", "Outers −10 mm, centre stock", AQUA),
        (all3(-5), "All three −5 mm", YELLOW)]
x = np.arange(9500, 12001, 50)
a1.plot(x, [bt(r) for r in x], color=ORANGE, lw=3.2, label="BT Moto best run, stock (98 hp)", zorder=3)
rp = np.array(sorted(r for r in O if all(r in T[(t, 0.35)] for t, _, _ in SETS)))
for tag, lab, col in SETS:
    d = dl(tag, 0.35, rp); zb = rp >= 9500
    a1.plot(rp[zb], np.array([bt(r) for r in rp[zb]]) + d[zb], color=col, lw=2, marker="o", ms=3.5, label=lab, zorder=4)
    s = settled(tag)
    extra = ""
    a2.plot(rp, d, color=col, lw=2, marker="o", ms=4,
            label=f"{lab}  (10-12k avg {avg(d, rp, 10000, 12000):+.2f}, 11-12k avg {avg(d, rp, 11000, 12000):+.2f}{extra})")
    if s is not None:
        a2.plot(R5, s, ls="none", marker="o", ms=9, mfc="none", mec=col, mew=2)
a1.set_ylim(88, 100.5); a1.set_xlim(9500, 12050); a1.set_xlabel("engine speed (rpm)", color=INK2)
a1.set_ylabel("rear-wheel hp (Dynojet, STD)", color=INK2)
a1.set_title("Race band on BT's run, 9,500-12,000", color=INK, fontsize=11, loc="left")
a1.legend(loc="lower right", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=9)
a2.axhline(0, color=INK2, lw=0.9)
a2.axhspan(-0.5, 0.5, color="#000000", alpha=0.05, lw=0)
a2.axvspan(10000, 12000, color=BLUE, alpha=0.04, lw=0)
a2.text(6050, 0.58, "±0.5 whp: smaller than dyno run-to-run spread", color=INK2, fontsize=8.5)
a2.text(11000, 2.6, "race band 10-12k", color=INK2, fontsize=8.5, ha="center")
a2.set_ylabel("change vs stock stacks (whp)", color=INK2); a2.set_xlabel("engine speed (rpm)", color=INK2)
a2.set_title("Change vs stock over the whole pull (circles: finest 0.25 mm grid, agrees within 0.15 whp)", color=INK, fontsize=11, loc="left")
a2.legend(loc="lower left", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=8.5)
fig.suptitle("675SS v3 stack: what size for 10,000-12,000? Length sweep and the best sizes on BT Moto's best run",
             color=INK, fontsize=13.5, x=0.01, y=0.975, ha="left", fontweight="bold")
fig.text(0.01, 0.938, "Handoff 1D engine model (fit A, 0.35 mm grid, every 250 rpm) applied to BT's orange run as a % change. "
         "v3 bore unless stated. Not a dyno result.", color=INK2, fontsize=9.5)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(out_png, dpi=150, facecolor=SURF)
for d, a, b, c in zip(L, s10, s11, lo):
    print(f"{d:+d}: 10-12k {a:+.2f}  11-12k {b:+.2f}  worst {c:+.2f}")
for tag, lab, col in SETS:
    s = settled(tag)
    if s is not None:
        print(lab, "0.25 mm", " ".join(f"{r}:{v:+.2f}" for r, v in zip(R5, s)), f"avg {np.trapezoid(s, R5)/2000:+.2f}")
