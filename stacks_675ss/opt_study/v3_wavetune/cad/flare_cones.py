import re, sys, numpy as np
d = np.array([0.816, 0, 0.578]); d /= np.linalg.norm(d); P0 = np.array([24.53, 0, 104.11])
rows = []
for line in open(sys.argv[1]):
    f = line.split()
    if f[1] not in ("cone", "cyl"): continue
    mR = re.search(r"R=([\d.]+)", line); ml = re.search(r"loc=\(([-\d.]+),([-\d.]+),([-\d.]+)\)", line); md = re.search(r"dir=\(([-\d.]+),([-\d.]+),([-\d.]+)\)", line)
    ma = re.search(r"ang=([\d.]+)", line)
    dd = np.array([float(x) for x in md.groups()])
    if abs(abs(dd @ d) - 1) > 1e-3: continue
    L = np.array([float(x) for x in ml.groups()]); a = (L - P0) @ d
    rows.append((int(f[0]), round(a, 3), float(mR.group(1)), float(ma.group(1)) if ma else 0.0, int(np.sign(dd @ d))))
for r in sorted(rows, key=lambda r: (r[4], r[2])): print(r)
