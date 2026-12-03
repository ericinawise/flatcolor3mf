"""Re-check the handoff's TE1 (38/55/38, 52 mm mouth, 49 neck, 10 mm blend) against its OEM control on finer grids.
Profiles rebuilt exactly as in the handoff's sweep_top.stations / sweep.original (engine A, joint 45, no shift)."""
import sys, os, json, csv, itertools
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
SIM = sys.argv[1]
sys.path.insert(0, SIM)
from engine_box import MultiEngine
from fast import fast
C = json.load(open(os.path.join(SIM, "Runner_inputs.json")))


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


def run(job):
    name, rpm, dx = job
    if name == "OEM":
        l, c, k = original("A", 45), original("A", 39), 0.05
    else:
        l, c, k = stack("A", 38, 52, 49, 10), stack("A", 55, 52, 49, 10), 0.075
    me = MultiEngine([l, c, l], k, C["engine"]["A"], C["box"], dx_in=dx / 1000)
    return [name, rpm, dx, *fast(me, rpm, 10, k)]


if __name__ == "__main__":
    seq = list(itertools.product(("OEM", "TE1"), range(10000, 12001, 250), (1.6, 1.2, 0.9, 0.7, 0.5)))
    with ProcessPoolExecutor(4) as pool, open("out_te1.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow("name rpm dx Nm settling VE_L VE_C VE_R".split())
        for fu in as_completed(pool.submit(run, j) for j in seq):
            w.writerow(fu.result()); f.flush()
    print("done", len(seq))
