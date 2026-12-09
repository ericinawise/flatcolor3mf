"""Fixed v3 fine-tune: outer-pair x centre length map (10-12k average) and the best options vs stock, on BT's run."""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
exec(open("rank_fine.py").read().split('print("single position')[0])
SURF, INK, INK2, GRID = "#ffffff", "#191919", "#666666", "#e6e6e6"
BLUE, AQUA = "#257de0", "#00b894"
cmap = LinearSegmentedColormap.from_list("div", ["#ec4647", "#f6b3b3", "#efefef", "#a9cdf6", "#257de0"])
M = np.array([[avg(O[do] + C[dc]) for do in D] for dc in D])


def style(ax):
    ax.set_facecolor(SURF)
    for k, s in ax.spines.items():
        s.set_visible(k in ("left", "bottom")); s.set_color("#bdbdbd")
    ax.tick_params(colors=INK2, labelsize=9.5)


fig, (a0, a1) = plt.subplots(1, 2, figsize=(14, 6.4), facecolor=SURF, gridspec_kw=dict(width_ratios=[1, 1.25]))
style(a0); style(a1); a1.grid(True, color=GRID, lw=0.7); a1.set_axisbelow(True)
lim = 0.4
im = a0.imshow(M, origin="lower", cmap=cmap, norm=TwoSlopeNorm(0, -lim, lim), aspect="auto")
for i, dc in enumerate(D):
    for j, do in enumerate(D):
        v = M[i, j]
        a0.text(j, i, f"{v:+.2f}", ha="center", va="center", fontsize=8.5,
                color="#ffffff" if abs(v) > 0.25 else INK, fontweight="bold" if (do, dc) in ((0, 0), (0, 4)) else "normal")
a0.add_patch(plt.Rectangle((D.index(0) - 0.5, D.index(0) - 0.5), 1, 1, fill=False, ec=INK, lw=1.6))
a0.add_patch(plt.Rectangle((D.index(0) - 0.5, D.index(4) - 0.5), 1, 1, fill=False, ec=BLUE, lw=2.2))
a0.set_xticks(range(len(D))); a0.set_xticklabels([f"{d:+d}" if d else "stock" for d in D])
a0.set_yticks(range(len(D))); a0.set_yticklabels([f"{d:+d}" if d else "stock" for d in D])
a0.set_xlabel("outer pair length change (mm)", color=INK2); a0.set_ylabel("centre length change (mm)", color=INK2)
a0.set_title("10,000-12,000 average change vs stock (whp)", color=INK, fontsize=11, loc="left")
cb = fig.colorbar(im, ax=a0, fraction=0.046, pad=0.03); cb.ax.tick_params(colors=INK2, labelsize=8.5); cb.outline.set_edgecolor("#bdbdbd")
picks = [((0, 4), "Centre +4 mm, outers stock", BLUE), ((-2, 6), "Centre +6 mm, outers −2 mm", AQUA)]
a1.axhline(0, color=INK, lw=1.6, label="Stock-length v3 (= BT's run)")
a1.axhspan(-0.5, 0.5, color="#000000", alpha=0.05, lw=0)
for (do, dc), lab, col in picks:
    v = O[do] + C[dc]
    a1.plot(rp, v, color=col, lw=2.2, marker="o", ms=5, label=f"{lab}  (avg {avg(v):+.2f})")
a1.text(10020, 0.53, "±0.5 whp: smaller than dyno run-to-run spread", color=INK2, fontsize=8.5)
a1.set_ylim(-1.0, 1.0); a1.set_xlabel("engine speed (rpm)", color=INK2); a1.set_ylabel("change vs stock (whp)", color=INK2)
a1.set_title("Best fixed fine-tunes vs stock, 10,000-12,000", color=INK, fontsize=11, loc="left")
a1.legend(loc="lower left", facecolor=SURF, edgecolor=GRID, labelcolor=INK, fontsize=9)
fig.suptitle("675SS fixed v3 stacks: fine-tuning outer and centre length for 10,000-12,000", color=INK, fontsize=13.5,
             x=0.01, y=0.975, ha="left", fontweight="bold")
fig.text(0.01, 0.915, "Handoff 1D engine model, fit A, 0.35 mm grid, every 250 rpm, applied to BT's orange run. Outer and centre effects "
         "measured separately and added (checked against full ±10 sets: within about 0.15 whp). Not a dyno result.", color=INK2, fontsize=9.5)
fig.tight_layout(rect=(0, 0, 1, 0.9))
fig.savefig(sys.argv[1], dpi=150, facecolor=SURF)
print("ok")
