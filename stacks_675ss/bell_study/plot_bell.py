"""Charts for the bell study.  usage: python plot_bell.py <solver dir> <outdir> <name1|name2|...>"""
import sys, os, csv, math
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.argv, ARGS = sys.argv[:1] + [sys.argv[1], "none"], sys.argv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bell_study as B

SIM, OUT, PICK = ARGS[1], ARGS[2], ARGS[3].split("|")
BG, FG, MUTED, GRID = "#12181f", "#e8edf2", "#9aa7b4", "#26313c"
ORANGE = "#f2a65a"
PAL = ["#5ad1c1", "#6fb7ff", "#c792ea", "#ffcb6b", "#ff8a80", "#a5d6a7"]
BT = {int(float(r["rpm"])): float(list(r.values())[1]) for r in csv.DictReader(open(os.path.join(SIM, "BT_Moto_93_reference.csv")))}
bk = np.array(sorted(BT)); bv = np.array([BT[k] for k in bk])
bt = lambda r: float(np.interp(r, bk, bv))


def load(fn):
    T = defaultdict(dict)
    if os.path.exists(fn):
        for r in csv.DictReader(open(fn)):
            T[(r["name"], r["case"], float(r["dx"]), round(float(r["K"]), 5))][int(r["rpm"])] = float(r["Nm"])
    return T


def style(ax):
    ax.set_facecolor(BG)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(True, color=GRID, lw=0.6)


T = load("out_shapes.csv")
kof = {k[0]: k[3] for k in T}
ko = kof["OEM"]


def delta(name, case, dx):
    v, o = T[(name, case, dx, kof[name])], T[("OEM", case, dx, ko)]
    rp = np.array(sorted(set(v) & set(o)))
    return rp, np.array([bt(r) * (v[r] / o[r] - 1) for r in rp])


# 1) BT curve with the picked bells + spread band, and the delta panel
fig, (a1, a2) = plt.subplots(2, 1, figsize=(13, 9.5), facecolor=BG, gridspec_kw=dict(height_ratios=[1.25, 1]), sharex=True)
for a in (a1, a2):
    style(a)
rr = np.arange(3000, 12001, 125)
a1.plot(rr, [bt(r) for r in rr], color=ORANGE, lw=2.4, label="BT Moto published (stock bells)")
for i, n in enumerate(PICK):
    rp, d = delta(n, "A", 1.6)
    col = PAL[i % len(PAL)]
    a1.plot(rp, [bt(r) + x for r, x in zip(rp, d)], color=col, lw=1.6, ls="--", label=f"{n} (modelled on BT's scale)")
    allv = np.array([delta(n, c, g)[1] for c in "ABCD" for g in (2.5, 1.6)])
    a2.fill_between(rp, allv.min(0), allv.max(0), color=col, alpha=0.15, lw=0)
    a2.plot(rp, d, color=col, lw=2, label=n)
a2.axhline(0, color=FG, lw=0.8)
a2.axhspan(-0.5, 0.5, color=MUTED, alpha=0.08, lw=0)
a2.text(3050, 0.55, "±0.5 whp: below dyno repeatability", color=MUTED, fontsize=8)
a1.set_ylabel("rear-wheel hp", color=MUTED)
a2.set_ylabel("change vs stock bell (whp)", color=MUTED)
a2.set_xlabel("engine speed (rpm)", color=MUTED)
a1.legend(loc="upper left", facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=9)
a2.legend(loc="lower left", facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=8, ncol=2)
fig.suptitle("675SS bellmouth-only change (factory length kept) against BT Moto's curve: 1D model, not a dyno run",
             color=FG, fontsize=13, x=0.01, ha="left")
fig.text(0.01, 0.01, "Lines: engine fit A, 1.6 mm grid. Shaded: range over engine fits A-D and 2.5/1.6 mm grids (tested assumptions, not confidence limits).",
         color=MUTED, fontsize=8.5)
fig.tight_layout(rect=(0, 0.02, 1, 0.96))
fig.savefig(os.path.join(OUT, "bell_vs_bt.png"), dpi=130, facecolor=BG)
plt.close(fig)

# 2) every bell, delta curves small multiples
names = [n for n in B.VAR if n != "OEM"]
fig, axs = plt.subplots(3, 4, figsize=(16, 10), facecolor=BG, sharex=True, sharey=True)
for a, n in zip(axs.flat, names):
    style(a)
    for c in "ABCD":
        for g, ls in ((2.5, ":"), (1.6, "-")):
            rp, d = delta(n, c, g)
            a.plot(rp, d, color="#5ad1c1" if c == "A" else MUTED, lw=1.6 if c == "A" and g == 1.6 else 0.7, ls=ls)
    a.axhline(0, color=FG, lw=0.6)
    a.set_title(n, color=FG, fontsize=10)
    a.set_ylim(-3, 3)
for a in axs.flat[len(names):]:
    a.set_visible(False)
fig.suptitle("Every bell vs the stock bell (whp on BT's scale). Teal solid: engine A, 1.6 mm; grey: engines B-D; dotted: 2.5 mm grid",
             color=FG, fontsize=12, x=0.01, ha="left")
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(os.path.join(OUT, "bell_all_deltas.png"), dpi=110, facecolor=BG)
plt.close(fig)

# 3) bell shapes (first 40 mm of bore)
fig, ax = plt.subplots(figsize=(10, 5.5), facecolor=BG)
style(ax)
for i, n in enumerate(B.VAR):
    s = np.array(B.stations("A", n)) * 1000
    m = s[:, 0] <= 40
    ax.plot(s[m, 0], s[m, 1] / 2, lw=2.2 if n == "OEM" else 1.2, color=ORANGE if n == "OEM" else PAL[i % len(PAL)],
            label=n)
ax.set_xlabel("mm down the runner from the lip", color=MUTED)
ax.set_ylabel("bore radius (mm)", color=MUTED)
ax.set_title("Bell shapes tested (lip at the factory position; everything below the bell is stock)", color=FG, loc="left")
ax.legend(facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=7.5, ncol=2)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "bell_shapes.png"), dpi=120, facecolor=BG)
plt.close(fig)

# 4) entry loss (mouth crowding / angle) sweep
Tk = load("out_ksens.csv")
if Tk:
    fig, ax = plt.subplots(figsize=(11, 5.5), facecolor=BG)
    style(ax)
    base = Tk[("OEM", "A", 1.6, round(0.04 * (60 / 45) ** 4, 5))]
    for i, kp in enumerate((0.02, 0.08, 0.15, 0.25)):
        v = Tk[("OEM", "A", 1.6, round(kp * (60 / 45) ** 4, 5))]
        rp = np.array(sorted(set(v) & set(base)))
        ax.plot(rp, [bt(r) * (v[r] / base[r] - 1) for r in rp], lw=2, color=PAL[i],
                label=f"entry loss {kp:.2f} (stock-shape lip is about 0.04)")
    ax.axhline(0, color=FG, lw=0.8)
    ax.set_xlabel("engine speed (rpm)", color=MUTED)
    ax.set_ylabel("change vs stock (whp)", color=MUTED)
    ax.set_title("What the mouth's surroundings are worth: same bell, entry loss from ideal (0.02) to badly crowded (0.25)",
                 color=FG, loc="left", fontsize=11)
    ax.legend(facecolor=BG, edgecolor=GRID, labelcolor=FG, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "entry_loss.png"), dpi=120, facecolor=BG)
    plt.close(fig)
print("charts in", OUT)
