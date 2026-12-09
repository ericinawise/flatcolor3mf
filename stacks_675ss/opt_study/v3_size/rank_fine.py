"""Combine per-position length effects (outer pair, centre) additively and rank fixed v3 sets for 10-12k."""
import csv, itertools, sys
from collections import defaultdict
import numpy as np
B = np.loadtxt("../digit/bt_98_run.csv", delimiter=",", skiprows=1)
bt = lambda r: float(np.interp(r, B[:, 0], B[:, 1]))
T = defaultdict(dict)
ren = {"L=F+10;R=F+10": "L=+10/b+0;R=+10/b+0", "C=F+10": "C=+10/b+0", "C=F+10;L=F+10;R=F+10": "C=+10/b+0;L=+10/b+0;R=+10/b+0"}
for fn in ("plus10_035.csv", "v3_sweep_035.csv", "v3_fine_035.csv"):
    for r in csv.DictReader(open(fn)):
        if float(r["dx"]) == 0.35:
            T[ren.get(r["tag"], r["tag"])][int(r["rpm"])] = float(r["Nm"])
rp = np.arange(10000, 12001, 250)
dl = lambda t: np.array([bt(r) * (T[t][r] / T["OEM"][r] - 1) for r in rp])
avg = lambda v: np.trapezoid(v, rp) / 2000
D = (-10, -6, -4, -2, 0, 2, 4, 6, 10)
O = {d: (np.zeros(len(rp)) if d == 0 else dl(f"L={d:+d}/b+0;R={d:+d}/b+0")) for d in D}
C = {d: (np.zeros(len(rp)) if d == 0 else dl(f"C={d:+d}/b+0")) for d in D}
print("single position, 10-12k avg / min:")
print("  outers: " + "  ".join(f"{d:+d}:{avg(O[d]):+.2f}/{O[d].min():+.2f}" for d in D))
print("  centre: " + "  ".join(f"{d:+d}:{avg(C[d]):+.2f}/{C[d].min():+.2f}" for d in D))
rows = []
for do, dc in itertools.product(D, D):
    v = O[do] + C[dc]
    rows.append((avg(v), v.min(), do, dc, v))
print("\nbest by 10-12k average (additive):")
for a, m, do, dc, v in sorted(rows, key=lambda x: -x[0])[:8]:
    print(f"  outers {do:+d} centre {dc:+d}: avg {a:+.3f} min {m:+.2f}  " + " ".join(f"{x:+.2f}" for x in v))
print("\nbest with no point below -0.5:")
for a, m, do, dc, v in sorted([r for r in rows if r[1] >= -0.5], key=lambda x: -x[0])[:8]:
    print(f"  outers {do:+d} centre {dc:+d}: avg {a:+.3f} min {m:+.2f}  " + " ".join(f"{x:+.2f}" for x in v))
print("\nbore + length, all three (measured):")
for t in sorted(T):
    if "/b+1" in t or "/b+2" in t:
        if all(r in T[t] for r in rp):
            v = dl(t); print(f"  {t}: avg {avg(v):+.3f} min {v.min():+.2f}  " + " ".join(f"{x:+.2f}" for x in v))
