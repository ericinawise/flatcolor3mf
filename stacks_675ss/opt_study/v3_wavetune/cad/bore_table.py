"""Bore table: old vs wave-tuned D along the centreline, with the measured wall of the new part."""
import sys, json, numpy as np
bore = json.load(open(sys.argv[1])); tg = json.load(open(sys.argv[2])); newp = json.load(open(sys.argv[3])); oldp = json.load(open(sys.argv[4]))
BX, BD = np.array(bore["bore"]).T; tx, tD = np.array(tg["x"]), np.array(tg["D"])
OP = np.array([[q["x"], q["z"]] for q in oldp]); OS = np.array([q["s"] for q in oldp])
nx, nw = [], []
for q in newp:
    if q["z"] < 16.5 or not np.isfinite(q["wall"]): continue
    j = np.argmin(np.hypot(OP[:, 0] - q["x"], OP[:, 1] - q["z"]))
    if OS[j] > 113.2: continue
    nx.append(126.92 - OS[j]); nw.append(q["wall"])
nx, nw = np.array(nx), np.array(nw); o = np.argsort(nx); nx, nw = nx[o], nw[o]
rows = []
for x in [6, 8, 10, 12, 15] + list(range(20, 111, 5)) + [111]:
    d0 = float(np.interp(x, BX, BD)); d1 = float(np.interp(x, tx, tD))
    w = float(nw[(nx > x - 2.5) & (nx < x + 2.5)].min()) if ((nx > x - 2.5) & (nx < x + 2.5)).any() else float("nan")
    rows.append(dict(from_lip=x, from_tb_face=round(128.0 - x, 1), v3=round(d0, 2), tuned=round(d1, 2), change=round(d1 - d0, 2), wall=round(w, 2)))
json.dump(rows, open(sys.argv[5], "w"), indent=0)
lines = ["mm from lip crest | mm from TB end face | v3 bore | wave-tuned bore | change | wall (new part)"]
for r in rows:
    lines.append(f"{r['from_lip']:>5} | {r['from_tb_face']:>6} | {r['v3']:6.2f} | {r['tuned']:6.2f} | {r['change']:+5.2f} | {r['wall']:.1f}")
open(sys.argv[6], "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
