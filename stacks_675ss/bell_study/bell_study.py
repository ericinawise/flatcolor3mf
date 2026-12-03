"""675SS bellmouth-only study: factory runner length kept (lip stays at the stock position), only the bell
(crest diameter, curve, flare angle) and the entry loss change.  1D gas dynamics from the handoff solver
(native port), three cylinders on one airbox, matched OEM control at every rpm / engine case / grid.
usage: python bell_study.py <solver dir> <mode> [workers]"""
import sys, os, json, math, csv, itertools
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np

SIM = sys.argv[1]
sys.path.insert(0, SIM)
from engine_box import MultiEngine       # noqa: E402
from fast import fast                    # noqa: E402

C = json.load(open(os.path.join(SIM, "Runner_inputs.json")))
D45 = 45.0


def k_pipe(r_over_d):
    """Rounded-entry loss, referenced to the 45 mm duct velocity (sharp ~0.5, r/D>=0.15 ~0.03-0.04)."""
    return 0.03 + 0.47 * math.exp(-r_over_d / 0.04)


def bell(kind, **p):
    """(x_mm from lip, d_mm) for the bell only, ending on 45 mm with zero slope."""
    t = np.linspace(0, np.pi / 2, 60)
    if kind == "circle":
        r = p["r"]
        return np.column_stack((r - r * np.sin(t), D45 + 2 * (r - r * np.cos(t))))
    if kind == "ellipse":
        a, b = p["a"], p["b"]
        return np.column_stack((a - a * np.sin(t), D45 + 2 * (b - b * np.cos(t))))
    if kind == "horn":                     # exponential horn 45 -> Dc over L
        L, Dc = p["L"], p["Dc"]
        x = np.linspace(0, L, 60)
        return np.column_stack((x, D45 * np.exp(np.log(Dc / D45) * (L - x) / L)))
    if kind == "cone":                     # straight cone at half-angle th from 45 up to Dc
        th, Dc = math.radians(p["deg"]), p["Dc"]
        L = (Dc - D45) / 2 / math.tan(th)
        x = np.linspace(0, L, 30)
        return np.column_stack((x, D45 + 2 * (L - x) * math.tan(th)))
    raise ValueError(kind)


# name: (bell spec or None for stock stations, K_model at the lip face)
def variants():
    V = {"OEM": (None, k_pipe(7.5 / D45) * (60 / D45) ** 4)}
    for name, kind, p, r_eff in [
        ("Q60 circle r7.5 (=stock check)", "circle", dict(r=7.5), 7.5),
        ("Q53 circle r4", "circle", dict(r=4.0), 4.5),
        ("Q64 circle r9.5", "circle", dict(r=9.5), 9.5),
        ("E55 ellipse 12x5", "ellipse", dict(a=12, b=5), 5.0),
        ("E60 ellipse 15x7.5", "ellipse", dict(a=15, b=7.5), 7.5),
        ("E64 ellipse 20x9.5", "ellipse", dict(a=20, b=9.5), 9.5),
        ("E64 ellipse 30x9.5", "ellipse", dict(a=30, b=9.5), 9.5),
    ]:
        pr = bell(kind, **p)
        Dc = pr[:, 1].max()
        V[name] = (pr, k_pipe(r_eff / D45) * (Dc / D45) ** 4)
    for name, kind, p in [
        ("H60 horn 25", "horn", dict(L=25, Dc=60)),
        ("H64 horn 35", "horn", dict(L=35, Dc=64)),
        ("C58 cone 15deg", "cone", dict(deg=15, Dc=58)),
        ("C60 cone 25deg", "cone", dict(deg=25, Dc=60)),
        ("C62 cone 35deg", "cone", dict(deg=35, Dc=62)),
    ]:
        pr = bell(kind, **p)
        Dc = pr[:, 1].max()
        V[name] = (pr, k_pipe(4.5 / Dc))      # 4.5 mm rolled lip at the crest, local loss at the crest velocity
    return V


VAR = variants()


def stations(case, name):
    st = np.array(C["stations_m"][case]["Stock"])
    spec = VAR[name][0]
    if spec is None:
        return st.tolist()
    b = spec / 1000.0
    L = b[:, 0].max()
    rest = st[st[:, 0] > L + 1e-9]
    out = np.vstack([b[np.argsort(b[:, 0])], rest])
    keep = np.concatenate([[True], np.diff(out[:, 0]) > 1e-9])
    return out[keep].tolist()


def run(job):
    name, case, rpm, dx, cy, k = job
    st = stations(case, name)
    me = MultiEngine([st, st, st], k, C["engine"][case], C["box"], dx_in=dx / 1000)
    o = fast(me, rpm, cy, k)
    return [name, case, rpm, dx, cy, round(k, 5), *o]


RPMS = list(range(3000, 12001, 250))


def jobs(mode):
    if mode == "shapes":
        for n, case, dx, r in itertools.product(VAR, "ABCD", (2.5, 1.6), RPMS):
            yield n, case, r, dx, 9, VAR[n][1]
    elif mode == "fine":
        for n, r in itertools.product(sys.argv[4].split("|"), RPMS):
            yield n, "A", r, 1.2, 10, VAR[n][1]
    elif mode == "conv":                     # grid convergence of the finalists, top end only
        for n, dx, r in itertools.product(sys.argv[4].split("|"), tuple(float(x) for x in os.environ.get("GRIDS", "0.9,0.7").split(",")), range(9000, 12001, 250)):
            yield n, "A", r, dx, 10, VAR[n][1]
    elif mode == "ksens":                    # same stock shape, entry loss from ideal to crowded (pipe-referenced)
        for kp, dx, r in itertools.product((0.02, 0.04, 0.08, 0.15, 0.25), (1.6,), RPMS):
            yield "OEM", "A", r, dx, 9, kp * (60 / D45) ** 4
    elif mode == "kfixed":                   # every shape at the OEM loss: isolates the acoustic (wave) effect
        for n, dx, r in itertools.product(sys.argv[4].split("|"), (1.6,), RPMS):
            yield n, "A", r, dx, 9, VAR["OEM"][1]


if __name__ == "__main__":
    mode = sys.argv[2]
    W = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    seq = list(jobs(mode))
    print(mode, len(seq), "runs", flush=True)
    with ProcessPoolExecutor(W) as pool, open(f"out_{mode}.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("name case rpm dx cycles K Nm settling VE_L VE_C VE_R".split())
        for i, fu in enumerate(as_completed(pool.submit(run, j) for j in seq), 1):
            w.writerow(fu.result()); f.flush()
            if i % 200 == 0:
                print(i, flush=True)
