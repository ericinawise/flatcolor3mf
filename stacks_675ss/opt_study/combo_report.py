"""Full-set results vs OEM on BT's scale; compares with the additive prediction where available.
usage: python combo_report.py <bt csv> <combo csv> [case] [dx]"""
import csv, sys, json
from collections import defaultdict
import numpy as np
BT = {int(float(r["rpm"])): float(list(r.values())[1]) for r in csv.DictReader(open(sys.argv[1]))}
bk = np.array(sorted(BT)); bv = np.array([BT[k] for k in bk]); bt = lambda r: float(np.interp(r, bk, bv))
T = defaultdict(dict)
for r in csv.DictReader(open(sys.argv[2])):
    T[(r["tag"], r["case"], float(r["dx"]))][int(r["rpm"])] = float(r["Nm"])
keys = sorted({(k[1], k[2]) for k in T})
out = {}
for case, dx in keys:
    o = T[("OEM", case, dx)]
    rp = np.array(sorted(o))
    print(f"\nengine {case}, grid {dx} mm  (whp vs stock on BT's curve)")
    for tag in sorted({k[0] for k in T if k[1] == case and k[2] == dx and k[0] != "OEM"}):
        v = T[(tag, case, dx)]
        r = np.array([x for x in rp if x in v])
        d = np.array([bt(x) * (v[x] / o[x] - 1) for x in r])
        def band(a, b):
            m = (r >= a) & (r <= b)
            return np.trapezoid(d[m], r[m]) / (r[m][-1] - r[m][0]) if m.sum() > 1 else float("nan")
        print(f"  {tag:34s} 6-12k {band(6000, 12000):+.2f} | 6-9k {band(6000, 9000):+.2f} | 9-12k {band(9000, 12000):+.2f}"
              f" | 9.5-10.5k {band(9500, 10500):+.2f} | 11-12k {band(11000, 12000):+.2f} | worst {d.min():+.2f} @ {r[d.argmin()]}"
              f" | best {d.max():+.2f} @ {r[d.argmax()]}")
        out[f"{tag}|{case}|{dx}"] = {"rpm": r.tolist(), "d": d.tolist()}
json.dump(out, open(sys.argv[2].replace(".csv", "_deltas.json"), "w"))
