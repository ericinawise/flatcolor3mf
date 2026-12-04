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


def profile(case, pos, design):
    """design = (shape, delta) or None for factory."""
    if design is None:
        return original(case, STOCK_H[pos])
    shape, d = design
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
        for s, v in itertools.product(SCREEN_SHAPES, DELTAS):
            if s == "F" and v == 0:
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
