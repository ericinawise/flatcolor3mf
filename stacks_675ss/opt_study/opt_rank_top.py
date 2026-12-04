"""Rank stack sets for the 10,500-12,000 band from the single-runner top-end screen (R mirrors L).
usage: python opt_rank_top.py <bt csv> <screen csv> <min delta>"""
import csv, sys, itertools, json
from collections import defaultdict
import numpy as np
BT = {int(float(r["rpm"])): float(list(r.values())[1]) for r in csv.DictReader(open(sys.argv[1]))}
bk = np.array(sorted(BT)); bv = np.array([BT[k] for k in bk]); bt = lambda r: float(np.interp(r, bk, bv))
T = defaultdict(dict)
for r in csv.DictReader(open(sys.argv[2])):
    T[r["tag"]][int(r["rpm"])] = float(r["Nm"])
dmin = int(sys.argv[3])
rp = np.array(sorted(T["OEM"])); oem = np.array([T["OEM"][r] for r in rp]); btv = np.array([bt(r) for r in rp])
eff = {"L": {"factory": np.zeros(len(rp))}, "C": {"factory": np.zeros(len(rp))}}
for tag, v in T.items():
    if tag == "OEM" or len(v) < len(rp):
        continue
    p, d = tag.split("=")
    eff[p][d] = btv * (np.array([v[r] for r in rp]) / oem - 1)
tb = rp >= 10500
w = np.gradient(rp[tb].astype(float)); w /= w.sum()
dl = lambda k: 0 if k == "factory" else int(k[k.index("+") if "+" in k else k.index("-"):])
print("single runner (others stock), 10.5-12k mean, best 8 per position:")
for p in "LC":
    for k, d in sorted(eff[p].items(), key=lambda kv: -(kv[1][tb] @ w))[:8]:
        print(f"  {p} {k:9s} {d[tb] @ w:+.2f}  min {d[tb].min():+.2f}  10k {d[0]:+.2f}")
for lab, lim in (("buildable (shortest -%d)" % -dmin, dmin), ("unconstrained length", -99)):
    res = []
    for a, c, b in itertools.product(eff["L"], eff["C"], eff["L"]):
        if min(dl(a), dl(c), dl(b)) < lim:
            continue
        d = eff["L"][a] + eff["C"][c] + eff["L"][b]
        if d[tb].min() < 0:
            continue
        res.append((d[tb] @ w, a, c, b, d))
    res.sort(key=lambda r: -r[0])
    print(f"\n{lab}: best sets by 10.5-12k average, every point in 10.5-12k >= 0")
    seen = set(); n = 0
    for s, a, c, b, d in res:
        key = tuple(sorted((a, b))) + (c,)
        if key in seen:
            continue
        seen.add(key); n += 1
        print(f"  L {a:9s} C {c:9s} R {b:9s} 10.5-12k {s:+.2f} | " + " ".join(f"{r/1000:g}k{x:+.1f}" for r, x in zip(rp, d)))
        if n >= 10:
            break
