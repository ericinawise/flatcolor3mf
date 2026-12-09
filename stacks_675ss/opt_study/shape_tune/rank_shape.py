import csv, sys
from collections import defaultdict
import numpy as np
B = np.loadtxt("../digit/bt_98_run.csv", delimiter=",", skiprows=1)
bt = lambda r: float(np.interp(r, B[:, 0], B[:, 1]))
fn = sys.argv[1] if len(sys.argv) > 1 else "shape_035.csv"
g = float(sys.argv[2]) if len(sys.argv) > 2 else 0.35
T = defaultdict(dict)
for f in fn.split(","):
    for r in csv.DictReader(open(f)):
        if float(r["dx"]) == g:
            T[r["tag"]][int(r["rpm"])] = float(r["Nm"])
rp = np.array(sorted(T["OEM"]))
avg = lambda v, a=10000, b=12000: np.trapezoid(v[(rp >= a) & (rp <= b)], rp[(rp >= a) & (rp <= b)]) / (b - a)
rows = []
for t in T:
    if t == "OEM" or not all(r in T[t] for r in rp):
        continue
    v = np.array([bt(r) * (T[t][r] / T["OEM"][r] - 1) for r in rp])
    rows.append((avg(v), t, v))
print("design".ljust(14), " ".join(f"{r:>6}" for r in rp), "  avg10-12  min")
for a, t, v in sorted(rows, key=lambda x: -x[0]):
    print(t.ljust(14), " ".join(f"{x:+6.2f}" for x in v), f"  {a:+.3f}  {v.min():+.2f}")
