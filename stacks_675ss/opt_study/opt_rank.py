"""Rank stack sets from the single-runner screen by adding the per-position effects (R mirrors L).
usage: python opt_rank.py <bt csv> <screen csv> [top]"""
import csv, sys, itertools, json
from collections import defaultdict
import numpy as np
BT = {int(float(r["rpm"])): float(list(r.values())[1]) for r in csv.DictReader(open(sys.argv[1]))}
bk = np.array(sorted(BT)); bv = np.array([BT[k] for k in bk]); bt = lambda r: float(np.interp(r, bk, bv))
T = defaultdict(dict)
for r in csv.DictReader(open(sys.argv[2])):
    T[r["tag"]][int(r["rpm"])] = float(r["Nm"])
rp = np.array(sorted(T["OEM"]))
oem = np.array([T["OEM"][r] for r in rp])
btv = np.array([bt(r) for r in rp])
eff = {"L": {}, "C": {}}
for tag, v in T.items():
    if tag == "OEM" or len(v) < len(rp):
        continue
    pos, d = tag.split("=")
    eff[pos][d] = btv * (np.array([v[r] for r in rp]) / oem - 1)
eff["L"]["factory"] = np.zeros(len(rp)); eff["C"]["factory"] = np.zeros(len(rp))
w = np.gradient(rp.astype(float)); w /= w.sum()          # trapezoid-like weights over 6,000-12,000


def score(d):
    return float(d @ w), float(d.min())


top = int(sys.argv[3]) if len(sys.argv) > 3 else 12
print("single-runner effects (others stock): mean 6-12k / worst point, best 6 per position")
for pos in "LC":
    rows = sorted(((score(d), k) for k, d in eff[pos].items()), reverse=True)[:6]
    for (m, mn), k in rows:
        print(f"  {pos}: {k:10s} mean {m:+.2f}  worst {mn:+.2f}")
res = []
Ls, Cs = list(eff["L"]), list(eff["C"])
for a, c, b in itertools.product(Ls, Cs, Ls):
    d = eff["L"][a] + eff["C"][c] + eff["L"][b]
    m, mn = score(d)
    res.append((m, mn, a, c, b, d))
ok = [r for r in res if r[1] >= -1.0]
ok.sort(key=lambda r: -r[0])
print(f"\n{len(res)} sets scored; {len(ok)} never worse than -1.0 whp at any screened rpm. Best by 6-12k average:")
seen = set(); out = []
for m, mn, a, c, b, d in ok:
    key = tuple(sorted((a, b))) + (c,)
    if key in seen:
        continue
    seen.add(key)
    out.append({"L": a, "C": c, "R": b, "mean": m, "worst": mn, "curve": d.tolist()})
    print(f"  L {a:10s} C {c:10s} R {b:10s}  mean {m:+.2f}  worst {mn:+.2f}  | " +
          " ".join(f"{r/1000:g}k{x:+.1f}" for r, x in zip(rp, d) if r % 1000 == 0 or r in (10500, 11500)))
    if len(out) >= top:
        break
for lab, filt in (("best with one factory runner", lambda r: "factory" in (r[2], r[3], r[4])),
                  ("best symmetric (L = R)", lambda r: r[2] == r[4]),
                  ("best all three different", lambda r: len({r[2], r[3], r[4]}) == 3)):
    cand = [r for r in ok if filt(r)]
    if cand:
        m, mn, a, c, b, d = cand[0]
        print(f"{lab}: L {a} C {c} R {b}  mean {m:+.2f} worst {mn:+.2f}")
        out.append({"L": a, "C": c, "R": b, "mean": m, "worst": mn, "curve": d.tolist(), "label": lab})
json.dump({"rpm": rp.tolist(), "sets": out}, open("opt_ranked.json", "w"), indent=0)
