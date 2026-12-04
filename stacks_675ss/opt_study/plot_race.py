"""Race-band (9-12k) comparison of the track candidates on BT's best run, 0.5 mm grid every 125 rpm.
usage: python plot_track.py <bt csv>"""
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
for r in csv.DictReader(open("opt_track_05.csv")):
    T[r["tag"]][int(r["rpm"])] = float(r["Nm"])
import json, os
SETS = [tuple(x) for x in json.loads(os.environ["SETS"])] if os.environ.get("SETS") else [("C=XH64+4;L=XH64+4;R=XH64+4", "TR1: same 64 mm trumpet on all three, +4 mm", "#5ad1c1", 2.6),
        ("C=S52+16;L=XH64+0;R=XH64S-4", "TR0: no dip anywhere (trumpet / S52 +16 / short trumpet -4)", "#a5d6a7", 1.5),
        ("C=XH64M+8;L=XH64S-4;R=XH60+0", "TR2: up to -1 whp dip (short trumpet -4 / medium trumpet +8 / 60 mm trumpet)", "#6fb7ff", 1.5),
        ("C=XH64+0;L=XH64-8;R=XH64-8", "X1: maximum top end", "#c792ea", 1.5)]
o = T["OEM"]; rp = np.array(sorted(o))


def style(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(True, color=GRID, lw=0.6)


fig, (a1, a2) = plt.subplots(2, 1, figsize=(13, 10), facecolor=BG, sharex=True, gridspec_kw=dict(height_ratios=[1.2, 1]))
for a in (a1, a2):
    style(a)
a1.plot(rp, [bt(r) for r in rp], color=ORANGE, lw=2.8, label="BT Moto best run (stock stacks)")
rows = []
for tag, lab, col, lw in SETS:
    v = T[tag]
    d = np.array([bt(r) * (v[r] / o[r] - 1) for r in rp])
    a1.plot(rp, [bt(r) + x for r, x in zip(rp, d)], color=col, lw=lw, ls="--" if lw < 2 else "-", label=lab)
    a2.plot(rp, d, color=col, lw=lw, label=lab.split(":")[0])
    m = lambda a, b: np.trapezoid(d[(rp >= a) & (rp <= b)], rp[(rp >= a) & (rp <= b)]) / (b - a)
    rows.append((lab.split(":")[0], m(11000, 12000), m(10000, 12000), m(9500, 12000), d[(rp >= 9500) & (rp < 11000)].min(), d.max(), rp[d.argmax()]))
a2.axhline(0, color=FG, lw=0.8)
a2.axhspan(-0.5, 0.5, color=MUTED, alpha=0.08, lw=0)
a1.set_ylabel("rear-wheel hp", color=MUTED); a2.set_ylabel("change vs stock stacks (whp)", color=MUTED)
a2.set_xlabel("engine speed (rpm)", color=MUTED)
a1.set_ylim(86, 101.5)
a1.legend(loc="lower right", facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=8.5)
a2.legend(loc="lower left", facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=9, ncol=4)
fig.suptitle(os.environ.get("TITLE", "675SS race band 9,000-12,000") + " (1D model, 0.5 mm grid, every 125 rpm; not a dyno result)",
             color=FG, fontsize=13, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.96))
fig.savefig(os.environ.get("OUT", "out/track_band.png"), dpi=130, facecolor=BG)
print(f"{'set':6s} 11-12k  10-12k  9.5-12k  dip 9.5-11k  peak")
for r in rows:
    print(f"{r[0]:6s} {r[1]:+.2f}   {r[2]:+.2f}   {r[3]:+.2f}    {r[4]:+.2f}       {r[5]:+.2f}@{r[6]}")
