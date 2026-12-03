import json, csv, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
BG, FG, MUTED, GRID, ORANGE = "#12181f", "#e8edf2", "#9aa7b4", "#26313c", "#f2a65a"
COL = {"C60 cone 25deg": "#5ad1c1", "H60 horn 25": "#6fb7ff"}
J = json.load(open("out/convergence.json"))
R = np.array(J["rpm"])
BT = {int(float(r["rpm"])): float(list(r.values())[1]) for r in csv.DictReader(open(sys.argv[1]))}
bk = np.array(sorted(BT)); bv = np.array([BT[k] for k in bk]); bt = lambda r: np.interp(r, bk, bv)


def style(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(True, color=GRID, lw=0.6)


fig = plt.figure(figsize=(15, 9.5), facecolor=BG)
gs = fig.add_gridspec(2, 2, height_ratios=[1.1, 1], width_ratios=[1.6, 1])
a1 = fig.add_subplot(gs[0, :]); a2 = fig.add_subplot(gs[1, 0]); a3 = fig.add_subplot(gs[1, 1])
for a in (a1, a2, a3):
    style(a)
rr = np.arange(8500, 12001, 125)
a1.plot(rr, bt(rr), color=ORANGE, lw=2.6, label="BT Moto published (stock bells)")
for n, c in COL.items():
    d = np.array(J["curves"][n]["0.5"])
    a1.plot(R, bt(R) + d, color=c, lw=1.8, ls="--", label=f"{n}: finest grid (0.5 mm), on BT's scale")
a1.axvspan(9500, 10250, color="#ff8a80", alpha=0.07, lw=0)
a1.axvspan(10750, 11750, color="#5ad1c1", alpha=0.07, lw=0)
a1.axvline(11500, color=MUTED, lw=0.8, ls=":")
a1.text(11520, 88.3, "your shift", color=MUTED, fontsize=8)
a1.text(9520, 88.3, "where you land after a shift", color="#ff8a80", fontsize=8)
a1.set_xlim(8500, 12000); a1.set_ylim(86, 100)
a1.set_ylabel("rear-wheel hp", color=MUTED)
a1.legend(loc="upper left", facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=9)
a1.set_title("Bellmouth only, factory length kept: power moves from 9.5-10.25k to 10.75-11.75k; no net gain",
             color=FG, loc="left", fontsize=12)
for n, c in COL.items():
    for g, ls, lw in (("2.5", ":", 1.0), ("1.2", "--", 1.2), ("0.5", "-", 2.2)):
        a2.plot(R, J["curves"][n][g], color=c, ls=ls, lw=lw, label=f"{n.split()[0]} {g} mm" if n.startswith("C") or g == "0.5" else None)
a2.axhline(0, color=FG, lw=0.7)
a2.axhspan(-0.5, 0.5, color=MUTED, alpha=0.08, lw=0)
a2.set_xlabel("engine speed (rpm)", color=MUTED); a2.set_ylabel("change vs stock bell (whp)", color=MUTED)
a2.set_title("Same result on coarse (dotted) to fine (solid) grids", color=FG, loc="left", fontsize=11)
a2.legend(facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=8, ncol=2)
grids = [2.5, 1.6, 1.2, 0.9, 0.7, 0.5]
for n, c in COL.items():
    for lab, m, mk in (("10-12k average", R >= 10000, "o"), ("10.75-11.75k", (R >= 10750) & (R <= 11750), "^"),
                       ("9.5-10.25k", (R >= 9500) & (R <= 10250), "v")):
        y = [np.mean(np.array(J["curves"][n][str(g)])[m]) for g in grids]
        a3.plot(grids, y, marker=mk, color=c, lw=1.2, ms=5, label=f"{n.split()[0]} {lab}")
a3.axhline(0, color=FG, lw=0.7)
a3.set_xlim(2.7, 0)
a3.set_xlabel("grid cell size (mm)  ->  finer", color=MUTED); a3.set_ylabel("band average (whp)", color=MUTED)
a3.set_title("Coarse grids overstated the gain", color=FG, loc="left", fontsize=11)
a3.legend(facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=7, ncol=1, loc="upper left")
fig.text(0.01, 0.005, "1D gas-dynamics model from the handoff (engine fit A), matched stock control at every rpm and grid; not a dyno result. "
         "Entry loss and mouth angle were also swept: worth under 0.05 whp unless the mouth is badly crowded.", color=MUTED, fontsize=8.5)
fig.tight_layout(rect=(0, 0.02, 1, 1))
fig.savefig("out/bell_result_final.png", dpi=130, facecolor=BG)
print("ok")
