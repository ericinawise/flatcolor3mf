"""Independent linear-acoustics check (plane-wave transfer matrices, no CFD): resonances of each intake tract
from the solver's own area profile, mouth open to the box, valve end loaded by the cylinder volume.
usage: python -I acoustic.py ducts.json out.csv"""
import sys, json, csv, numpy as np
from scipy.optimize import brentq
D = json.load(open(sys.argv[1]))
T = 300.0; c = np.sqrt(1.4 * 287 * T); rho = 101325 / (287 * T)
B, S, ROD, CR = 0.072, 0.0552, 0.105, 11.5
Vd = np.pi / 4 * B ** 2 * S; Vc = Vd / (CR - 1)
def vol(th):
    a = np.radians(th); r = 2 * ROD / S
    return Vc + 0.5 * Vd * (r + 1 - np.cos(a) - np.sqrt(r * r - np.sin(a) ** 2))
AV = 0.62 * 0.5 * np.pi * (0.88 * 0.02775) ** 2      # solver's full-lift effective valve area (two valves)
def tract(d, extra_end):
    A = np.array(d["faces_m2"]); Ac = 0.5 * (A[1:] + A[:-1]); dx = d["dx"]
    segs = [(A[0], extra_end)] if extra_end > 0 else []
    return segs + [(a, dx) for a in Ac]            # mouth first, valve last
def z_at_valve(segs, w, closed=False):
    """impedance (p / volume velocity) looking from the valve toward the mouth; mouth p = 0"""
    k = w / c; Z = 0.0
    for A, L in segs:                                # propagate from the mouth toward the valve
        Zc = rho * c / A; t = np.tan(k * L)
        Z = Zc * (Z + 1j * Zc * t) / (Zc + 1j * Z * t)
    return Z
def resonances(segs, V, neck=0.012, fmax=1200):
    """series loop: duct + valve neck inertance + cylinder compliance; roots of Im(Z_total) = 0 (lowest two)"""
    def f(fr):
        w = 2 * np.pi * fr
        return (z_at_valve(segs, w) + 1j * w * rho * neck / AV + rho * c * c / (1j * w * V)).imag
    fs = np.linspace(5, fmax, 4000); v = [f(x) for x in fs]; out = []
    for a, b, va, vb in zip(fs[:-1], fs[1:], v[:-1], v[1:]):
        if va * vb < 0 and abs(va) < 1e7 and abs(vb) < 1e7:
            out.append(brentq(f, a, b))
    return out[:2]
def quarter(segs):
    """valve closed (rigid) and mouth open: first organ-pipe frequency"""
    g = lambda fr: (1.0 / z_at_valve(segs, 2 * np.pi * fr)).real if False else np.abs(z_at_valve(segs, 2 * np.pi * fr))
    fs = np.linspace(50, 700, 6000); a = [g(x) for x in fs]; i = int(np.argmax(a)); return fs[i]
rows = []
for ec_lab, ec in (("as_solver", 0.0), ("plus_0.6r", None)):
    for lab, d in D.items():
        e = (0.6 * d["mouth_d_mm"] / 2e3 - 0.010) if ec is None else ec   # top the solver's 10 mm up to 0.6 r
        segs = tract(d, max(e, 0.0))
        r = dict(end=ec_lab, design=lab, length_mm=d["length_m"] * 1e3 + max(e, 0) * 1e3)
        for th in (75, 90):
            fh = resonances(segs, vol(th))
            r[f"fH_{th}"] = fh[0] if fh else np.nan
        r["f_quarter"] = quarter(segs)
        rows.append(r)
for end in ("as_solver", "plus_0.6r"):
    ref = [r for r in rows if r["end"] == end and r["design"] == "F"][0]
    print(f"\nend correction: {end}")
    print(f"{'design':8s} {'L mm':>7s} {'fH(75) Hz':>10s} {'ratio':>7s} {'fH(90) Hz':>10s} {'ratio':>7s} {'f1/4 Hz':>8s} {'ratio':>7s}  F's 11,000 peak moved to")
    for r in [r for r in rows if r["end"] == end]:
        q75 = r["fH_75"] / ref["fH_75"]; q90 = r["fH_90"] / ref["fH_90"]; qq = r["f_quarter"] / ref["f_quarter"]
        r.update(ratio75=q75, ratio90=q90, ratioq=qq)
        print(f"{r['design']:8s} {r['length_mm']:7.1f} {r['fH_75']:10.1f} {q75:7.3f} {r['fH_90']:10.1f} {q90:7.3f} {r['f_quarter']:8.1f} {qq:7.3f}  {11000*q75:6.0f}-{11000*qq:6.0f} rpm")
with open(sys.argv[2], "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) + ["ratio75", "ratio90", "ratioq"]); w.writeheader(); w.writerows(rows)
