# Build the v3 bore profile in model coordinates: x = distance from the mouth crest along the centreline.
import json, sys, re, numpy as np
prof = json.load(open(sys.argv[1])); faces = sys.argv[2]; out = sys.argv[3]
d = np.array([0.816, 0, 0.578]); d /= np.linalg.norm(d); P0 = np.array([24.53, 0, 104.11])
inner = []
for line in open(faces):
    f = line.split()
    if f[1] not in ("cone",): continue
    md = re.search(r"dir=\(([-\d.]+),([-\d.]+),([-\d.]+)\)", line)
    if md is None: continue
    dd = np.array([float(x) for x in md.groups()])
    if abs(dd @ d - 1) > 1e-3: continue
    i = int(f[0])
    if i < 103 or i > 180 or i % 2: continue   # inner flare chain (even ids 103..180, plus 103)
    if i in (103,): pass
    L = np.array([float(x) for x in re.search(r"loc=\(([-\d.]+),([-\d.]+),([-\d.]+)\)", line).groups()])
    inner.append(((L - P0) @ d, float(re.search(r"R=([\d.]+)", line).group(1))))
inner.sort()
A_CREST = 17.15; A_JOIN = 3.43; S_JOIN = 113.2   # centreline s at which it meets the mouth axis
pts = [(0.0, 70.0)]
for a, R in reversed(inner):
    if a <= A_JOIN: continue
    pts.append((A_CREST - a, 2 * R))
walls = []
for q in prof:
    if q["s"] > S_JOIN or q["z"] < 16.5: continue
    x = (A_CREST - A_JOIN) + (S_JOIN - q["s"])
    pts.append((x, q["D"])); walls.append((x, q["wall"]))
pts.sort(); walls.sort()
json.dump(dict(bore=pts, wall=walls, note="x mm from mouth crest; D mm (equivalent-area); wall = min section wall mm"), open(out, "w"))
P = np.array(pts); W = np.array(walls)
print("n", len(P), "x range", P[0], P[-1])
for x in [0, 1, 2, 4, 6, 8, 10, 12, 14, 15, 16, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100, 104, 108, 110, 111]:
    j = np.argmin(abs(P[:, 0] - x)); k = np.argmin(abs(W[:, 0] - x)) if len(W) else 0
    print(f"x={P[j,0]:6.2f} D={P[j,1]:6.2f}  wall~{W[k,1]:.2f}")
