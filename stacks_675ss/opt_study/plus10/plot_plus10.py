"""+10 mm factory-shape stacks: all three vs outers only (vs centre only), on BT Moto's best (orange, 98 hp) run."""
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
for fn in ("plus10_035.csv", "plus10_conv.csv"):
    if os.path.exists(fn):
        for r in csv.DictReader(open(fn)):
            T[(r["tag"], float(r["dx"]))][int(r["rpm"])] = float(r["Nm"])
SETS = [("C=F+10;L=F+10;R=F+10", "All three +10 mm", BLUE),
        ("L=F+10;R=F+10", "Outers +10 mm, centre factory", AQUA),
        ("C=F+10", "Centre +10 mm only", YELLOW)]
o = T[("OEM", 0.35)]
rp = np.array(sorted(o))
band = (rp >= 10000) & (rp <= 12000)
R5 = np.array([10000, 10500, 11000, 11500, 12000])


def delta(tag, g, rr):
    return np.array([bt(r) * (T[(tag, g)][r] / T[("OEM", g)][r] - 1) for r in rr])


def settled(tag):
    gs = [g for g in (0.5, 0.35, 0.25) if all(r in T.get((tag, g), {}) and r in T.get(("OEM", g), {}) for r in R5)]
    if len(gs) < 3:
        return None
    h = np.array(gs); F = np.array([delta(tag, g, R5) for g in gs])
    fa = np.trapezoid(F, R5, axis=1) / 2000
    best = min((np.sum((np.column_stack([np.ones(3), h ** p]) @ np.linalg.lstsq(np.column_stack([np.ones(3), h ** p]), fa, rcond=None)[0] - fa) ** 2), p)
               for p in np.linspace(0.3, 4, 371))
    return np.linalg.lstsq(np.column_stack([np.ones(3), h ** best[1]]), F, rcond=None)[0][0]


def style(ax):
    ax.set_facecolor(SURF)
    for k, s in ax.spines.items():
        s.set_visible(k in ("left", "bottom")); s.set_color("#bdbdbd")
    ax.tick_params(colors=INK2, labelsize=9.5)
    ax.grid(True, color=GRID, lw=0.7); ax.set_axisbelow(True)


fig = plt.figure(figsize=(13, 11), facecolor=SURF)
gsp = fig.add_gridspec(2, 2, height_ratios=[1, 1.05], width_ratios=[1, 1.05])
a1 = fig.add_subplot(gsp[0, 0]); ins = fig.add_subplot(gsp[0, 1]); a2 = fig.add_subplot(gsp[1, :])
for a in (a1, ins, a2):
    style(a)
x = np.arange(6000, 12001, 50)
a1.plot(x, [bt(r) for r in x], color=ORANGE, lw=3.2, label="BT Moto best run, stock stacks (orange run, 98 hp)", zorder=3)
summary = []
for tag, lab, col in SETS:
    if (tag, 0.35) not in T:
        continue
    d = delta(tag, 0.35, rp)
    avg = np.trapezoid(d[band], rp[band]) / 2000
    s = settled(tag)
    savg = None if s is None else np.trapezoid(s, R5) / 2000
    summary.append((lab, d, avg, s, savg))
    if tag != "C=F+10":
        a1.plot(rp, [bt(r) for r in rp] + d, color=col, lw=2, label=lab, zorder=4)
    a2.plot(rp, d, color=col, lw=2, marker="o", ms=4, label=f"{lab}  (10-12k avg {avg:+.2f} whp)")
    if s is not None:
        a2.plot(R5, s, ls="none", marker="o", ms=9, mfc="none", mec=col, mew=2,
                label=f"{lab.split(',')[0]}: fully settled estimate (10-12k avg {savg:+.2f})")
pk = B[:, 1].argmax()
a1.set_ylim(45, 102); a1.set_ylabel("rear-wheel hp (Dynojet, STD)", color=INK2); a1.set_xlabel("engine speed (rpm)", color=INK2)
a1.set_title("Whole pull, 6,000-12,000", color=INK, fontsize=11, loc="left")
a1.legend(loc="lower right", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=9)
xi = x[x >= 9500]
ins.plot(xi, [bt(r) for r in xi], color=ORANGE, lw=2.6)
for (tag, lab, col), srow in zip([s for s in SETS if (s[0], 0.35) in T], summary):
    if tag != "C=F+10":
        zb = rp >= 9500
        ins.plot(rp[zb], [bt(r) for r in rp[zb]] + srow[1][zb], color=col, lw=2, marker='o', ms=3.5)
ins.set_title("Race band zoom, 9,500-12,000", color=INK, fontsize=11, loc="left"); ins.set_ylim(88, 100); ins.set_xlim(9500, 12050)
ins.set_xlabel("engine speed (rpm)", color=INK2)
ins.text(12030, 99.3, "Sheet's 98.40 peak is a spike at 12,060,\nright at the limiter (off this chart)", color=INK2, fontsize=8.5, ha="right", va="top")
a2.axhline(0, color=INK2, lw=0.9)
a2.axhspan(-0.5, 0.5, color="#000000", alpha=0.05, lw=0)
a2.axvspan(10000, 12000, color=BLUE, alpha=0.04, lw=0)
a2.text(6050, 0.58, "±0.5 whp: smaller than dyno run-to-run spread", color=INK2, fontsize=8.5)
a2.text(11000, 2.45, "race band 10-12k", color=INK2, fontsize=8.5, ha="center")
a2.set_ylabel("change vs stock stacks (whp)", color=INK2); a2.set_xlabel("engine speed (rpm)", color=INK2)
a2.legend(loc="lower left", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=8.5, ncol=1)
fig.suptitle("675SS +10 build (your v3 +10): all three vs outers only, on BT Moto's best run",
             color=INK, fontsize=13.5, x=0.01, y=0.975, ha="left", fontweight="bold")
fig.text(0.01, 0.938, "Simulated with the handoff 1D engine model (fit A, 0.35 mm grid, every 250 rpm), applied to BT's run as a % change. "
         "Not a dyno result.", color=INK2, fontsize=9.5)
fig.tight_layout(rect=(0, 0, 1, 0.93))
fig.savefig(out_png, dpi=150, facecolor=SURF)
for lab, d, avg, s, savg in summary:
    print(f"{lab:32s} 10-12k avg {avg:+.2f}  settled {savg if savg is None else round(savg, 2)}  min {d.min():+.2f}@{rp[d.argmin()]}  max {d.max():+.2f}@{rp[d.argmax()]}")
    print("   " + " ".join(f"{r}:{v:+.2f}" for r, v in zip(rp, d) if r >= 8000))
    if s is not None:
        print("   settled " + " ".join(f"{r}:{v:+.2f}" for r, v in zip(R5, s)))
