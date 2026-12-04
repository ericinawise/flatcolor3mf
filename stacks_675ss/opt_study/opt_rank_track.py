"""Track-band ranking: trade-off between 11-12k gain and the deepest dip in 10-11k, plus a 'linear + fast' pick.
Uses every 0.9 mm single-runner screen that covers 10,000-12,000 every 250 rpm.  R mirrors L.
usage: python opt_rank_track.py <bt csv> <screen csv> ..."""
import csv, sys, itertools, json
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
print({p: len(v) for p, v in eff.items()}, "designs per position")
top = rp >= 11000; hole = rp < 11000
wt = np.gradient(rp[top].astype(float)); wt /= wt.sum()
wa = np.gradient(rp.astype(float)); wa /= wa.sum()
L = list(eff["L"]); Cn = list(eff["C"])
EL = np.array([eff["L"][k] for k in L]); EC = np.array([eff["C"][k] for k in Cn])
best = {}
recs = []
for i in range(len(L)):
    for k in range(i, len(L)):                      # unordered outer pair
        D = EL[i][None, :] + EC + EL[k][None, :]     # all centres at once
        t11 = D[:, top] @ wt
        allm = D @ wa
        dip = D[:, hole].min(1)
        pw = btv[None, :] + D                        # power curve 10-12k on BT's scale
        A = np.vstack([np.ones(len(rp)), rp / 1000.0]).T
        coef, *_ = np.linalg.lstsq(A, pw.T, rcond=None)
        lin = np.sqrt(np.mean((pw - (A @ coef).T) ** 2, 1))
        for j in range(len(Cn)):
            recs.append((t11[j], allm[j], dip[j], lin[j], L[i], Cn[j], L[k], D[j]))
lin0 = float(np.sqrt(np.mean((btv - np.vstack([np.ones(len(rp)), rp / 1000]).T @ np.linalg.lstsq(np.vstack([np.ones(len(rp)), rp / 1000]).T, btv, rcond=None)[0]) ** 2)))
print(f"stock BT curve 10-12k: deviation from a straight line {lin0:.2f} whp\n")
print("TRADE-OFF: best 11-12k average for each allowed dip in 10-11k")
picks = []
for lim in (0.0, -0.5, -1.0, -1.5, -2.0, -9):
    c = [r for r in recs if r[2] >= lim]
    r = max(c, key=lambda r: r[0])
    picks.append(r)
    print(f"  dip >= {lim:+.1f}: 11-12k {r[0]:+.2f} | 10-12k {r[1]:+.2f} | dip {r[2]:+.2f} | line-dev {r[3]:.2f} | L {r[4]:9s} C {r[5]:9s} R {r[6]:9s} | "
          + " ".join(f"{x/1000:g}k{y:+.1f}" for x, y in zip(rp, r[7])))
print("\nTRACK PICK: best 10-12k average with dip >= -1.0 and 11-12k >= +1.0, then straightest pull:")
c = sorted([r for r in recs if r[2] >= -1.0 and r[0] >= 1.0], key=lambda r: -r[1])[:12]
for r in sorted(c, key=lambda r: r[3])[:8]:
    print(f"  10-12k {r[1]:+.2f} | 11-12k {r[0]:+.2f} | dip {r[2]:+.2f} | line-dev {r[3]:.2f} | L {r[4]:9s} C {r[5]:9s} R {r[6]:9s} | "
          + " ".join(f"{x/1000:g}k{y:+.1f}" for x, y in zip(rp, r[7])))
json.dump([{"t11": r[0], "all": r[1], "dip": r[2], "lin": r[3], "L": r[4], "C": r[5], "R": r[6]} for r in picks + c],
          open("track_picks.json", "w"), indent=0)
