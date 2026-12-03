"""Turn the bell-study CSVs into BT-scale whp curves, band averages and charts.
usage: python analyze_bell.py <bt csv> <outdir>"""
import csv, sys, os, json
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BT = {}
for r in csv.DictReader(open(sys.argv[1])):
    BT[int(float(r["rpm"]))] = float(list(r.values())[1])
bk = np.array(sorted(BT)); bv = np.array([BT[k] for k in bk])
bt = lambda r: float(np.interp(r, bk, bv))
OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)


def load(fn):
    T = defaultdict(dict)
    S = []
    if not os.path.exists(fn):
        return T, S
    for r in csv.DictReader(open(fn)):
        T[(r["name"], r["case"], float(r["dx"]), round(float(r["K"]), 5))][int(r["rpm"])] = float(r["Nm"])
        S.append(float(r["settling"]))
    return T, S


BANDS = [("3-6k", 3000, 6000), ("6-9k", 6000, 9000), ("9-11.5k", 9000, 11500), ("10-12k", 10000, 12000)]


def band(rp, d, a, b):
    m = (rp >= a) & (rp <= b)
    return float(np.trapezoid(d[m], rp[m]) / (rp[m][-1] - rp[m][0]))


def deltas(T, name, case, dx, k_var, k_oem):
    v, o = T.get((name, case, dx, k_var)), T.get(("OEM", case, dx, k_oem))
    if not v or not o:
        return None, None
    rp = np.array(sorted(set(v) & set(o)))
    d = np.array([bt(r) * (v[r] / o[r] - 1.0) for r in rp])
    return rp, d


T, S = load("out_shapes.csv")
names = sorted({k[0] for k in T})
kof = {k[0]: k[3] for k in T}
koem = kof.get("OEM")
rows = []
curves = {}
for n in names:
    if n == "OEM":
        continue
    rec = {"name": n, "K": kof[n]}
    for case in "ABCD":
        for dx in (2.5, 1.6):
            rp, d = deltas(T, n, case, dx, kof[n], koem)
            if rp is None:
                continue
            curves[(n, case, dx)] = (rp, d)
            for lab, a, b in BANDS:
                rec[f"{case}{dx}_{lab}"] = band(rp, d, a, b)
            rec[f"{case}{dx}_min"] = float(d.min()); rec[f"{case}{dx}_max"] = float(d.max())
    rows.append(rec)

lines = [f"settling (last-cycle VE change): max {max(S):.2e}" if S else "no data",
         "whp change vs OEM on BT's curve; nominal = engine A, 1.6 mm grid; spread = min..max over engines A-D and both grids", ""]
hdr = f"{'bell':32s} {'K':>5s} | " + " | ".join(f"{lab:>16s}" for lab, _, _ in BANDS) + " | worst rpm  | best rpm"
lines.append(hdr)
summ = []
for rec in rows:
    n = rec["name"]
    cells = []
    for lab, _, _ in BANDS:
        nom = rec.get(f"A1.6_{lab}", float("nan"))
        vals = [rec[k] for k in rec if k.endswith("_" + lab)]
        cells.append(f"{nom:+5.2f} [{min(vals):+.2f},{max(vals):+.2f}]")
    mins = [rec[k] for k in rec if k.endswith("_min")]
    maxs = [rec[k] for k in rec if k.endswith("_max")]
    lines.append(f"{n:32s} {rec['K']:.3f} | " + " | ".join(f"{c:>16s}" for c in cells) +
                 f" | {rec.get('A1.6_min', 0):+.2f} ({min(mins):+.2f}) | {rec.get('A1.6_max', 0):+.2f} ({max(maxs):+.2f})")
    summ.append(rec)
txt = "\n".join(lines)
open(os.path.join(OUT, "bell_summary.txt"), "w").write(txt + "\n")
json.dump({"rows": rows}, open(os.path.join(OUT, "bell_summary.json"), "w"), indent=1)
print(txt)

# ---- extra runs
Tk, _ = load("out_ksens.csv")
Tf, _ = load("out_kfixed.csv")
Tfine, _ = load("out_fine.csv")
if Tk:
    print("\nENTRY LOSS (stock shape, engine A): whp change vs nominal stock loss, band averages")
    ks = sorted({k[3] for k in Tk})
    for dx in (2.5, 1.6):
        base = Tk.get(("OEM", "A", dx, round(0.04 * (60 / 45) ** 4, 5)))
        if not base:
            continue
        for kk in ks:
            v = Tk[("OEM", "A", dx, kk)]
            rp = np.array(sorted(set(v) & set(base)))
            d = np.array([bt(r) * (v[r] / base[r] - 1) for r in rp])
            print(f"  dx {dx} K_pipe {kk / (60 / 45) ** 4:.2f}: " + "  ".join(f"{lab} {band(rp, d, a, b):+.2f}" for lab, a, b in BANDS))
if Tf:
    print("\nSAME ENTRY LOSS FOR ALL (wave effect only, engine A, 1.6 mm):")
    kk = round(koem, 5)
    for n in names:
        if n == "OEM":
            continue
        rp, d = deltas(Tf, n, "A", 1.6, kk, kk)
        if rp is not None:
            print(f"  {n:32s} " + "  ".join(f"{lab} {band(rp, d, a, b):+.2f}" for lab, a, b in BANDS))
if Tfine:
    print("\nFINE GRID 1.2 mm (engine A):")
    for n in sorted({k[0] for k in Tfine}):
        if n == "OEM":
            continue
        rp, d = deltas(Tfine, n, "A", 1.2, kof[n], koem)
        if rp is not None:
            print(f"  {n:32s} " + "  ".join(f"{lab} {band(rp, d, a, b):+.2f}" for lab, a, b in BANDS) + f"  worst {d.min():+.2f} best {d.max():+.2f}")
