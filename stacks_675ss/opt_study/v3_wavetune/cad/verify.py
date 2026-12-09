"""Compare a re-bored part's measured bore and wall with the target.  usage: verify.py prof_new.json v3_profile.json target.json"""
import sys, json, numpy as np
new = json.load(open(sys.argv[1])); old = json.load(open(sys.argv[2])); tg = json.load(open(sys.argv[3]))
OP = np.array([[q["x"], q["z"]] for q in old]); OS = np.array([q["s"] for q in old])
tx, tD = np.array(tg["x"]), np.array(tg["D"])
rows = []
for q in new:
    if q["z"] < 16.5: continue
    j = np.argmin(np.hypot(OP[:, 0] - q["x"], OP[:, 1] - q["z"]))
    s = OS[j]
    if s > 113.2: continue
    x = (17.15 - 3.43) + (113.2 - s)
    rows.append((x, q["D"], float(np.interp(x, tx, tD)), q["wall"], q["rmax"] - q["rmin"]))
R = np.array(rows)
err = R[:, 1] - R[:, 2]
print(f"points {len(R)}  D error vs target: mean {err.mean():+.3f}  max |err| {abs(err).max():.3f} at x={R[np.argmax(abs(err)),0]:.1f}")
w = R[:, 3][np.isfinite(R[:, 3])]
print(f"min section wall {w.min():.2f} mm at x={R[np.nanargmin(R[:,3]),0]:.1f};  max out-of-round {R[:,4].max():.3f}")
for x in [16, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100, 104, 108]:
    k = np.argmin(abs(R[:, 0] - x)); print(f"x={R[k,0]:6.1f} D={R[k,1]:6.2f} target={R[k,2]:6.2f} wall={R[k,3]:.2f}")
