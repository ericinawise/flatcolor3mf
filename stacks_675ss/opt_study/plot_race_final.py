import csv, sys
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
BG, FG, MUTED, GRID, ORANGE = "#12181f", "#e8edf2", "#9aa7b4", "#26313c", "#f2a65a"
BT = {int(float(r["rpm"])): float(list(r.values())[1]) for r in csv.DictReader(open(sys.argv[1]))}
bk = np.array(sorted(BT)); bv = np.array([BT[k] for k in bk]); bt = lambda r: float(np.interp(r, bk, bv))
T = defaultdict(dict)
for fn in ("opt_track_05.csv", "opt_race_035.csv", "opt_race_025.csv"):
    for r in csv.DictReader(open(fn)):
        T[(r["tag"], float(r["dx"]))][int(r["rpm"])] = float(r["Nm"])
SETS = [("C=XH64+8;L=XH64+8;R=XH60+8", "RS1: trumpets +8, right 60 mm (race pick)", "#c792ea", 2.8),
        ("C=XH64+12;L=XH64+8;R=XH64+8", "RS2: trumpets +8 / +12 / +8", "#6fb7ff", 1.4),
        ("C=XH64+4;L=XH64+4;R=XH64+4", "TR1: trumpets +4 (top-end shift)", "#5ad1c1", 1.4),
        ("C=S56+8;L=S52+0;R=S52+0", "TE2", "#ffcb6b", 1.2)]
R5 = np.array([10000, 10500, 11000, 11500, 12000])


def style(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(True, color=GRID, lw=0.6)


fig, (a1, a2) = plt.subplots(2, 1, figsize=(13, 10), facecolor=BG, sharex=True, gridspec_kw=dict(height_ratios=[1.15, 1]))
for a in (a1, a2):
    style(a)
o = T[("OEM", 0.5)]; rp = np.array(sorted(r for r in o if r >= 9500))
a1.plot(rp, [bt(r) for r in rp], color=ORANGE, lw=2.8, label="BT Moto best run (stock stacks)")
for tag, lab, col, lw in SETS:
    v = T[(tag, 0.5)]
    d = np.array([bt(r) * (v[r] / o[r] - 1) for r in rp])
    a1.plot(rp, [bt(r) + x for r, x in zip(rp, d)], color=col, lw=lw, ls="-" if lw > 2 else "--", label=lab + " (0.5 mm)")
    a2.plot(rp, d, color=col, lw=lw, label=lab.split(":")[0] + " 0.5 mm grid")
    gs = [g for g in (0.5, 0.35, 0.25) if all(r in T.get((tag, g), {}) and r in T.get(("OEM", g), {}) for r in R5)]
    if len(gs) == 3:
        h = np.array(gs)
        F = np.array([[bt(r) * (T[(tag, g)][r] / T[("OEM", g)][r] - 1) for r in R5] for g in gs])
        fa = np.trapezoid(F, R5, axis=1) / 2000
        best = min(((np.sum((np.column_stack([np.ones(3), h ** p]) @ np.linalg.lstsq(np.column_stack([np.ones(3), h ** p]), fa, rcond=None)[0] - fa) ** 2), p)
                    for p in np.linspace(0.3, 4, 371)))
        A = np.column_stack([np.ones(3), h ** best[1]])
        ext = np.linalg.lstsq(A, F, rcond=None)[0][0]
        a2.plot(R5, ext, ls="none", marker="o", ms=8, mfc="none", mec=col, mew=2,
                label=lab.split(":")[0] + f" fully settled (avg 10-12k {np.trapezoid(ext, R5) / 2000:+.2f})")
a2.axhline(0, color=FG, lw=0.8)
a2.axhspan(-0.5, 0.5, color=MUTED, alpha=0.08, lw=0)
a2.text(9520, 0.55, "±0.5 whp: below dyno repeatability", color=MUTED, fontsize=8)
a1.set_ylim(88, 100); a1.set_ylabel("rear-wheel hp", color=MUTED)
a2.set_ylabel("change vs stock stacks (whp)", color=MUTED); a2.set_xlabel("engine speed (rpm)", color=MUTED)
a1.legend(loc="lower right", facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=8.5)
a2.legend(loc="upper left", facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=7.5, ncol=2)
fig.suptitle("675SS full-throttle race band 10,000-12,000: best stack sets on BT Moto's best run (1D model, not a dyno result)",
             color=FG, fontsize=12.5, x=0.01, ha="left")
fig.text(0.01, 0.005, "Lines: 0.5 mm grid every 125 rpm. Circles: estimate from 0.5 / 0.35 / 0.25 mm grids extrapolated to a fully "
         "resolved grid. Engine fit A.", color=MUTED, fontsize=8.5)
fig.tight_layout(rect=(0, 0.02, 1, 0.96))
fig.savefig("out/race_band_final.png", dpi=130, facecolor=BG)
print("ok")
