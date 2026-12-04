"""Rank sets purely by 11,000-12,000 average (no loss limits). usage: python opt_rank_x.py <bt csv> <screen csv>..."""
import csv, sys, itertools
from collections import defaultdict
import numpy as np
BT = {int(float(r["rpm"])): float(list(r.values())[1]) for r in csv.DictReader(open(sys.argv[1]))}
bk = np.array(sorted(BT)); bv = np.array([BT[k] for k in bk]); bt = lambda r: float(np.interp(r, bk, bv))
T = defaultdict(dict)
for fn in sys.argv[2:]:
    for r in csv.DictReader(open(fn)):
        if r["dx"] == "0.9" and 10000 <= int(r["rpm"]) <= 12000 and int(r["rpm"]) % 250 == 0:
            T[r["tag"]][int(r["rpm"])] = float(r["Nm"])
rp = np.array(sorted(T["OEM"])); oem = np.array([T["OEM"][x] for x in rp]); btv = np.array([bt(x) for x in rp])
eff = {"L": {"factory": np.zeros(len(rp))}, "C": {"factory": np.zeros(len(rp))}}
for tag, v in T.items():
    if tag == "OEM" or not all(x in v for x in rp):
        continue
    p, d = tag.split("=")
    eff[p][d] = btv * (np.array([v[x] for x in rp]) / oem - 1)
tb = rp >= 11000
w = np.gradient(rp[tb].astype(float)); w /= w.sum()
print("single runner (others stock), 11-12k mean, top 8 per position:")
for p in "LC":
    for k, d in sorted(eff[p].items(), key=lambda kv: -(kv[1][tb] @ w))[:8]:
        print(f"  {p} {k:10s} 11-12k {d[tb] @ w:+.2f}  peak {d.max():+.2f}@{rp[d.argmax()]}  10k {d[0]:+.2f}")
res = []
for a, c, b in itertools.product(eff["L"], eff["C"], eff["L"]):
    d = eff["L"][a] + eff["C"][c] + eff["L"][b]
    res.append((d[tb] @ w, a, c, b, d))
res.sort(key=lambda r: -r[0])
print("\nbest sets by 11,000-12,000 average (losses elsewhere ignored):")
seen = set(); n = 0
for s, a, c, b, d in res:
    key = tuple(sorted((a, b))) + (c,)
    if key in seen:
        continue
    seen.add(key); n += 1
    print(f"  L {a:10s} C {c:10s} R {b:10s} 11-12k {s:+.2f} | " + " ".join(f"{x/1000:g}k{y:+.1f}" for x, y in zip(rp, d)))
    if n >= 12:
        break
