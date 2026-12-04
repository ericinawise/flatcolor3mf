"""MX1 on BT Moto's best published run (93 octane, flash + full exhaust).  usage: python plot_mx.py <bt csv>"""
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
for fn in ("opt_combo_07.csv", "opt_confirm_low.csv", "opt_confirm_bcd.csv", "opt_confirm_05.csv"):
    for r in csv.DictReader(open(fn)):
        T[(r["tag"], r["case"], float(r["dx"]))][int(r["rpm"])] = float(r["Nm"])
import os
MX1 = os.environ.get("MAIN", "C=S52+8;L=S48+12;R=S52+4")
NAME = os.environ.get("NAME", "MX1")
OTHER = os.environ.get("OTHER", "C=S52+8;L=S48+12;R=S52+4")
OTHER_LAB = os.environ.get("OTHER_LAB", "MX1 (10-10.5k set)")
MX2 = "C=S52+8;L=S52+12;R=S48+20"
TE1 = "C=S52+16;L=S52-7;R=S52-7"


def delta(tag, case, dx):
    v, o = T[(tag, case, dx)], T[("OEM", case, dx)]
    rp = np.array(sorted(set(v) & set(o)))
    return rp, np.array([bt(r) * (v[r] / o[r] - 1) for r in rp])


def style(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(True, color=GRID, lw=0.6)


fig, (a1, a2) = plt.subplots(2, 1, figsize=(13, 10), facecolor=BG, sharex=True, gridspec_kw=dict(height_ratios=[1.3, 1]))
for a in (a1, a2):
    style(a)
rr = np.arange(3000, 12001, 125)
a1.plot(rr, [bt(r) for r in rr], color=ORANGE, lw=2.6, label="BT Moto best published run (93, flash + full exhaust, stock stacks)")
rp, d = delta(MX1, "A", 0.7)
a1.plot(rp, [bt(r) + x for r, x in zip(rp, d)], color="#c792ea", lw=2.2, ls="--", label=f"{NAME} stacks on the same bike (model, 0.7 mm grid)")
a2.plot(rp, d, color="#c792ea", lw=2.4, label=f"{NAME} ({os.environ.get('DESC', '')})")
if (MX1, "A", 0.5) in T:
    r5, d5 = delta(MX1, "A", 0.5)
    a2.plot(r5, d5, color="#e8d5ff", lw=1.2, ls="-", label=f"{NAME}, finer 0.5 mm grid")
spread = [delta(MX1, c, 0.7)[1] for c in "BCD" if (MX1, c, 0.7) in T]
if spread:
    rb = delta(MX1, "B", 0.7)[0]
    allv = np.array(spread + [np.interp(rb, rp, d)])
    a2.fill_between(rb, allv.min(0), allv.max(0), color="#c792ea", alpha=0.18, lw=0, label=f"{NAME} across engine fits A-D")
r2, d2 = delta(OTHER, "A", 0.7)
a2.plot(r2, d2, color="#ff8a80", lw=1.1, ls=":", label=OTHER_LAB)
r3, d3 = delta(TE1, "A", 0.7)
a2.plot(r3, d3, color="#5ad1c1", lw=1.1, ls=":", label="TE1 for reference")
a2.axhline(0, color=FG, lw=0.8)
a2.axhspan(-0.5, 0.5, color=MUTED, alpha=0.08, lw=0)
a2.axvline(11500, color=MUTED, lw=0.8, ls=":"); a2.text(11520, -1.7, "your shift", color=MUTED, fontsize=8)
a2.axvspan(*[float(x) for x in os.environ.get("BAND", "9500,10250").split(",")], color="#c792ea", alpha=0.08, lw=0); a2.text(float(os.environ.get("BAND", "9500,10250").split(",")[0]) + 20, 2.5, os.environ.get("BAND_LAB", "where you land after a shift"), color=MUTED, fontsize=8)
a1.set_ylabel("rear-wheel hp", color=MUTED); a2.set_ylabel("change vs stock stacks (whp)", color=MUTED)
a2.set_xlabel("engine speed (rpm)", color=MUTED); a2.set_ylim(min(-2, d.min() - 0.4), max(3, d.max() + 0.6))
a1.legend(loc="upper left", facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=9)
a2.legend(loc="lower left", facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=8, ncol=2)
fig.suptitle(f"675SS {NAME} cut-line stack set on BT Moto's best run (1D model, not a dyno result)", color=FG, fontsize=14, x=0.01, ha="left")
fig.text(0.01, 0.005, "Change applied to BT's curve as the model's torque ratio to a stock-stack control at the same rpm. "
         "Grey band: under 0.5 whp, inside dyno repeatability.", color=MUTED, fontsize=8.5)
fig.tight_layout(rect=(0, 0.02, 1, 0.96))
fig.savefig(f"out/{NAME.lower()}_on_bt.png", dpi=130, facecolor=BG)
print("ok")
