"""Shortened wave-tuned v3: side view, bore, change vs stock over the pull, and the low-side / high-side trade.
usage: python plot_short.py out.png v3.stl short05.stl short10.stl"""
import csv, sys, json, re
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import trimesh
OUT, STL0, STL5, STL10 = sys.argv[1:5]
sys.argv = sys.argv[:1] + ["../bellsim", "none"]
__file__ = "v3_short.py"
exec(open("v3_short.py").read().split("if __name__")[0])
SURF, INK, INK2, GRID, GREY = "#ffffff", "#191919", "#666666", "#e6e6e6", "#8a8a8a"
BLUE, GREEN, PURPLE, ORANGE = "#257de0", "#1a9e77", "#8e5cc7", "#f47230"
B = np.loadtxt("../digit/bt_98_run.csv", delimiter=",", skiprows=1)
bt = lambda r: float(np.interp(r, B[:, 0], B[:, 1]))
T = defaultdict(dict)
for fn in ("short3_035.csv", "short5_low035.csv", "short4_025.csv", "v3conf_025.csv"):
    for r in csv.DictReader(open(fn)):
        T[(r["tag"], float(r["dx"]))][int(r["rpm"])] = float(r["Nm"])
ALIAS = {("V3", 0.25): ("L0", 0.25), ("T-2W-2@80x50", 0.25): ("L0 pick", 0.25)}
for a, b in ALIAS.items():
    T[b].update(T.get(a, {}))
def delta(tag, dx):
    rp = np.array(sorted(r for r in T[(tag, dx)] if r in T[("OEM", dx)]))
    return rp, np.array([bt(r) * (T[(tag, dx)][r] / T[("OEM", dx)][r] - 1) for r in rp])
def bavg(rp, d):
    m = (rp >= 10000) & (rp <= 12000); return np.trapezoid(d[m], rp[m]) / 2000
SPEC = json.load(open("short3_spec.json"))["designs"]
LINES = [("L0", "v3 as uploaded", GREY, (0, (5, 2))), ("L0 pick", "wave-tuned, stock length (earlier pick)", PURPLE, "-"),
         ("L-5 M-6", "5 mm shorter, M-6 bore", GREEN, "-"), ("L-10 S-7", "10 mm shorter, S-7 bore", BLUE, "-")]
def style(ax):
    ax.set_facecolor(SURF)
    for k, s in ax.spines.items():
        s.set_visible(k in ("left", "bottom")); s.set_color("#bdbdbd")
    ax.tick_params(colors=INK2, labelsize=9.5); ax.grid(True, color=GRID, lw=0.7); ax.set_axisbelow(True)
fig = plt.figure(figsize=(14, 11.5), facecolor=SURF)
gsp = fig.add_gridspec(2, 2, height_ratios=[1, 1], width_ratios=[1, 1.15])
a0 = fig.add_subplot(gsp[0, 0]); a1 = fig.add_subplot(gsp[0, 1]); a2 = fig.add_subplot(gsp[1, 0]); a3 = fig.add_subplot(gsp[1, 1])
for a in (a0, a1, a2, a3):
    style(a)
# (a) side view: symmetry-plane cut of the actual parts
for fn, lab, col, ls, lw in ((STL0, "v3 as uploaded", GREY, (0, (5, 2)), 1.6), (STL5, "5 mm shorter", GREEN, "-", 1.5), (STL10, "10 mm shorter", BLUE, "-", 1.9)):
    m = trimesh.load(fn); s = m.section(plane_origin=[0, 0, 0], plane_normal=[0, 1, 0])
    first = True
    for pl in s.discrete:
        a0.plot(pl[:, 0], pl[:, 2], color=col, ls=ls, lw=lw, label=lab if first else None); first = False
a0.set_aspect("equal"); a0.grid(False)
a0.set_xlabel("mm", color=INK2); a0.set_ylabel("mm (throttle-body end at 0)", color=INK2)
a0.set_title("Side view, cut on the centre plane", color=INK, fontsize=11, loc="left")
a0.legend(loc="lower right", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=9)
a0.set_xlim(-40, 100)
a0.annotate("seal flanges, groove\nand socket unchanged", (56, 52), xytext=(64, 24), color=INK2, fontsize=8.5,
            arrowprops=dict(arrowstyle="-", color="#bdbdbd"))
a0.annotate("length comes out of\nthe upper bend only;\nthe mouth keeps its angle", (37, 84), xytext=(56, 104), color=INK2, fontsize=8.5,
            arrowprops=dict(arrowstyle="-", color="#bdbdbd"))
# (b) bore along the centreline
for tag, lab, col, ls in LINES:
    des = SPEC[tag] if tag != "L0" else {}
    x, d, _ = v3_design(des)
    a1.plot(x, d, color=col, ls=ls, lw=2.2 if tag != "L0" else 1.8, label=lab)
a1.axhline(40.1, color="#bdbdbd", lw=1, ls=":")
a1.text(42, 38.3, "floor 40.1: the v3's own narrowest point", color=INK2, fontsize=8.5)
a1.set_xlim(0, 112); a1.set_ylim(36, 72)
a1.set_xlabel("distance along the centreline from the lip crest (mm)", color=INK2); a1.set_ylabel("bore diameter (mm)", color=INK2)
a1.set_title("Bore: shorter stacks need a narrower bore to stay tuned", color=INK, fontsize=11, loc="left")
a1.legend(loc="upper right", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=9)
# (c) the trade across every screened length and bore (0.5 grid)
S = defaultdict(dict)
for fn in ("short1_05.csv", "short2_05.csv"):
    for r in csv.DictReader(open(fn)):
        S[r["tag"]][int(r["rpm"])] = float(r["Nm"])
pts = []
for tag, v in S.items():
    if tag == "OEM" or len(v) < 5:
        continue
    g = lambda r: bt(r) * (v[r] / S["OEM"][r] - 1)
    L = float(re.match(r"L(-?\d+)", tag).group(1))
    pts.append((L, (g(10000) + g(10500)) / 2, (g(11500) + g(12000)) / 2, tag))
cm = {0: "#c9c9c9", -5: "#9fc5ee", -10: "#5d9fe6", -15: "#2f6fba", -20: "#204e85", -25: "#142f52"}
for L in sorted(cm, reverse=True):
    q = [p for p in pts if p[0] == L]
    a2.scatter([p[1] for p in q], [p[2] for p in q], s=34, color=cm[L], edgecolor="white", lw=0.6, label=f"{int(L)} mm" if L else "stock length", zorder=3)
for tag, lab, col, _ in LINES:
    p = [p for p in pts if p[3] == tag]
    if p:
        a2.scatter([p[0][1]], [p[0][2]], s=150, facecolor="none", edgecolor=col, lw=2.2, zorder=4)
xx = np.array([p[1] for p in pts]); yy = np.array([p[2] for p in pts]); k = np.polyfit(xx, yy, 1)
xl = np.linspace(xx.min(), xx.max(), 10); a2.plot(xl, np.polyval(k, xl), color=INK2, lw=1, ls=":")
a2.axhline(0, color=INK, lw=0.8); a2.axvline(0, color=INK, lw=0.8)
a2.text(0.97, 0.97, f"every design sits near one line\n(slope {k[0]:.2f}): more at 11.5-12k\ncosts more at 10-10.5k.\nRings: the designs in the\nother charts", transform=a2.transAxes, color=INK2, fontsize=8.5, va="top", ha="right")
a2.set_xlabel("change at 10,000-10,500 rpm (whp)", color=INK2); a2.set_ylabel("change at 11,500-12,000 rpm (whp)", color=INK2)
a2.set_title(f"The trade: {len(pts)} length and bore designs screened", color=INK, fontsize=11, loc="left")
a2.legend(loc="lower left", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=8.5, title="shortened by", title_fontsize=8.5)
# (d) change vs stock over the pull
a3.axhline(0, color=INK, lw=1.2); a3.axhspan(-0.5, 0.5, color="#000000", alpha=0.05, lw=0)
a3.axvspan(10000, 12000, color=BLUE, alpha=0.04, lw=0)
for tag, lab, col, ls in LINES:
    r, d = delta(tag, 0.35)
    f = delta(tag, 0.25)
    a3.plot(r, d, color=col, ls=ls, lw=2.2 if tag != "L0" else 1.8, marker="o", ms=3.5, label=f"{lab} ({bavg(*f):+.2f})")
    if len(f[0]) >= 5:
        a3.plot(*f, ls="none", marker="o", ms=8.5, mfc="none", mec=col, mew=1.8)
a3.text(6050, 0.53, "±0.5 whp: smaller than dyno run-to-run spread", color=INK2, fontsize=8.5)
a3.text(10050, -1.45, "open circles: finest grid\n(legend: its 10-12k average)", color=INK2, fontsize=8.5)
a3.set_ylim(-1.6, 1.6); a3.set_xlabel("engine speed (rpm)", color=INK2); a3.set_ylabel("change vs stock stacks (whp)", color=INK2)
a3.set_title("Change vs stock over the pull, on BT's run", color=INK, fontsize=11, loc="left")
a3.legend(loc="lower left", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=8.5)
fig.suptitle("675SS performance stack v3, shortened and wave-tuned: same gain, shorter part", color=INK, fontsize=13.5,
             x=0.01, y=0.977, ha="left", fontweight="bold")
fig.text(0.01, 0.945, "Handoff 1D engine model (fit A) with your v3's measured bore, applied to BT Moto's orange run as a % change against the "
         "stock stacks. Bend loss is not in the model. Not a dyno result.", color=INK2, fontsize=9.5)
fig.tight_layout(rect=(0, 0, 1, 0.935))
fig.savefig(OUT, dpi=150, facecolor=SURF)
print("wrote", OUT)
