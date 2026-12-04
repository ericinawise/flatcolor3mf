"""675SS stack-set optimisation from the cut line, on the handoff 1D solver (native).
Stage 'screen': change ONE runner (L or C) at a time, others stock, fine grid -> per-position effect tables.
Stage 'combo': run chosen full sets (all three runners changed together) to check the additive prediction.
Model frame (as the handoff): stock cut-to-lip 45 mm outers / 39 mm centre; designs are given as a change from stock.
Same entry-loss coefficient (0.05) for every runner so only the geometry differs.
usage: python opt_study.py <solver dir> screen|combo [args]"""
import sys, os, json, csv, itertools
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
SIM = sys.argv[1]
sys.path.insert(0, SIM)
from engine_box import MultiEngine
from fast import fast
C = json.load(open(os.path.join(SIM, "Runner_inputs.json")))
STOCK_H = {"L": 45, "C": 39, "R": 45}
K = 0.05
SHAPES = {"F": None, "S52": (52, 49, 10), "S56": (56, 50, 12), "S60": (60, 48, 12), "S48": (48, 46, 6), "S64": (64, 50, 14)}
DELTAS = tuple(int(x) for x in os.environ.get("SCREEN_DELTAS", "-20,-14,-8,-4,0,4,8,12,16,20").split(","))
SCREEN_SHAPES = os.environ.get("SCREEN_SHAPES", "F,S52,S56,S60,S48").split(",")


def stack(case, h, m, n, f):
    x, d = np.array(C["stations_m"][case]["Stock"]).T
    a, b = f + 2, h - 3
    t = np.linspace(0, np.pi / 2, 48); u = np.linspace(0, 1, 60)
    ret = list(zip(f * (1 - np.cos(t)), n + (m - n) * (1 - np.sin(t))))
    ret += list(zip(a + (b - a) * u, n + (45 - n) * (u * u * (3 - 2 * u))))
    ret += [(h, 45)]
    ret += [(xx * 1000 + h - 45, dd * 1000) for xx, dd in zip(x, d) if xx > .045 + 1e-10]
    return (np.array(ret) / 1000).tolist()


def original(case, h):
    x, d = np.array(C["stations_m"][case]["Stock"]).T
    t = np.clip((x - .012) / .028, 0, 1)
    return np.column_stack((x + (h - 45) * t / 1000, d)).tolist()


def _upper(shape):
    """Upper (above-cut) section from the lip down, (x_mm, d_mm), ending on 45 mm.  Extreme-study shapes."""
    t = np.linspace(0, np.pi / 2, 40)
    def ell(m, n, f):                      # quarter ellipse m -> n over f (radial tangent at the lip)
        return list(zip(f * (1 - np.cos(t)), n + (m - n) * (1 - np.sin(t))))
    def taper(x0, n, L):                   # smoothstep n -> 45 over L
        u = np.linspace(0, 1, 30)[1:]
        return list(zip(x0 + L * u, n + (45 - n) * u * u * (3 - 2 * u)))
    if shape == "XS48":
        p = ell(48, 46, 6); p += taper(8, 46, 4)
    elif shape == "XS52":
        p = ell(52, 49, 10); p += taper(12, 49, 12)
    elif shape == "XS56":
        p = ell(56, 50, 12); p += taper(14, 50, 14)
    elif shape == "XS64":
        p = ell(64, 50, 14); p += taper(16, 50, 14)
    elif shape in ("XH64", "XH64L", "XH64S", "XH64M", "XH60"):
        L = {"XH64": 30, "XH64L": 50, "XH64S": 20, "XH64M": 40, "XH60": 30}[shape]
        Dc = 60 if shape == "XH60" else 64
        x = np.linspace(0, L, 60); p = list(zip(x, 45 * np.exp(np.log(Dc / 45) * (L - x) / L)))
    elif shape == "XC25":
        L = 7.5 / np.tan(np.radians(25)); x = np.linspace(0, L, 30); p = list(zip(x, 45 + 2 * (L - x) * np.tan(np.radians(25))))
    elif shape == "XBB50":                 # big-bore runner: 64 -> 50 bell, 50 mm bore, then back to 45 at the cut
        p = ell(64, 50, 14); p += [(16 + 30 * u, 50) for u in np.linspace(0, 1, 12)[1:]]; p += taper(46, 50, 10)
    elif shape == "XBB55":
        p = ell(66, 55, 12); p += [(14 + 30 * u, 55) for u in np.linspace(0, 1, 12)[1:]]; p += taper(44, 55, 15)
    else:
        raise ValueError(shape)
    p = np.array(p)
    p = p[np.argsort(p[:, 0], kind="stable")]
    keep = np.concatenate([[True], np.diff(p[:, 0]) > 1e-6])
    return p[keep]


def xprofile(case, pos, shape, d):
    """Runner = extreme upper section + straight 45 mm + the stock tail (TB, port), total length = stock + d."""
    base = np.array(original(case, STOCK_H[pos])) * 1000
    i = np.where(base[:, 1] < 44.99)[0]
    i = i[base[i, 0] > 20][0]                # start of the 45 -> 42 contraction before the throttle body
    x_tail = base[i - 1, 0]
    up = _upper(shape)
    Lu = up[-1, 0]
    if Lu > x_tail + d - 1:
        return None
    tail = base[i - 1:].copy(); tail[:, 0] += d
    pts = np.vstack([up, [[x_tail + d - 0.5, 45.0]] if x_tail + d - 0.5 > Lu + 0.5 else np.empty((0, 2)), tail])
    keep = np.concatenate([[True], np.diff(pts[:, 0]) > 1e-6])
    return (pts[keep] / 1000).tolist()


def profile(case, pos, design):
    """design = (shape, delta) or None for factory."""
    if design is None:
        return original(case, STOCK_H[pos])
    shape, d = design
    if shape.startswith("X"):
        return xprofile(case, pos, shape, d)
    h = STOCK_H[pos] + d
    return original(case, h) if shape == "F" else stack(case, h, *SHAPES[shape])


def run(job):
    tag, designs, case, rpm, dx = job
    profs = [profile(case, p, designs.get(p)) for p in "LCR"]
    me = MultiEngine(profs, K, C["engine"][case], C["box"], dx_in=dx / 1000)
    return [tag, case, rpm, dx, *fast(me, rpm, 10, K)]


def dtag(d):
    return "OEM" if not d else ";".join(f"{p}={s}{v:+d}" for p, (s, v) in sorted(d.items()))


def screen_jobs(dx, rpms):
    yield "OEM", {}, "A", None, dx
    for pos in ("L", "C"):
        pairs = list(itertools.product(SCREEN_SHAPES, DELTAS))
        if os.environ.get("SCREEN_PAIRS"):
            pairs = [(a, int(b)) for a, b in (x.split(":") for x in os.environ["SCREEN_PAIRS"].split(","))]
        for s, v in pairs:
            if s == "F" and v == 0:
                continue
            if s.startswith("X") and profile("A", pos, (s, v)) is None:
                continue
            yield None, {pos: (s, v)}, "A", None, dx


if __name__ == "__main__":
    mode = sys.argv[2]
    seq = []
    if mode == "screen":
        dx = float(os.environ.get("DX", "0.9"))
        a, b, st = (int(x) for x in os.environ.get("SCREEN_RPM", "6000,12000,500").split(","))
        rpms = list(range(a, b + 1, st))
        for _, d, case, _, _ in screen_jobs(dx, rpms):
            for r in rpms:
                seq.append((dtag(d), d, case, r, dx))
        out = os.environ.get("SCREEN_OUT", f"opt_screen_{dx}.csv")
    else:                                  # combo: json list of {"L":[shape,delta],...}, cases, grids, rpm range
        spec = json.load(open(sys.argv[3]))
        for d, case, dx, r in itertools.product(spec["sets"] + [{}], spec["cases"], spec["grids"],
                                                range(spec["rpm"][0], spec["rpm"][1] + 1, spec["rpm"][2])):
            d = {k: tuple(v) for k, v in d.items()}
            seq.append((dtag(d), d, case, r, dx))
        out = spec["out"]
    done = set()
    if os.path.exists(out):
        for r in csv.DictReader(open(out)):
            done.add((r["tag"], r["case"], int(r["rpm"]), float(r["dx"])))
    seq = [j for j in seq if (j[0], j[2], j[3], j[4]) not in done]
    print(mode, len(seq), "runs to do", flush=True)
    new = not os.path.exists(out)
    with ProcessPoolExecutor(4) as pool, open(out, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow("tag case rpm dx Nm settling VE_L VE_C VE_R".split())
        for i, fu in enumerate(as_completed(pool.submit(run, j) for j in seq), 1):
            w.writerow(fu.result()); f.flush()
            if i % 100 == 0:
                print(i, flush=True)
    print("DONE", flush=True)
