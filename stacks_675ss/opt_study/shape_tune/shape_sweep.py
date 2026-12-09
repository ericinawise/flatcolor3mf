"""Factory-length stack, internal shape fine-tune: bellmouth (mouth D, flare length), bore taper along the stack,
and smooth local bulges/waists that reflect pressure waves.  Length stays stock.
Design dict: m (mouth D, stock 60), f (flare length, stock 7.5), top/bot (bore at the top and bottom of the
straight, stock 45/45), bumps [[u0, ampD, width_mm], ...] with u0 = 0 at the flare end, 1 at the throttle-body end.
usage: python shape_sweep.py <solver dir> <spec.json>"""
import sys, os, json, csv, itertools
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed
SIM = sys.argv[1]
sys.argv = sys.argv[:1] + [SIM, "none"] + sys.argv[2:]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opt_study as o
from engine_box import MultiEngine
from fast import fast
K = 0.05
STOCK = dict(m=60.0, f=7.5, top=45.0, bot=45.0, bumps=[])


def prof(pos, des):
    g = dict(STOCK, **(des or {}))
    base = np.array(o.original("A", o.STOCK_H[pos])) * 1000
    i = np.where((base[:, 1] < 44.99) & (base[:, 0] > 20))[0][0]
    x_tail = base[i - 1, 0]
    if not des:
        return (base / 1000).tolist()
    f, m = g["f"], g["m"]
    t = np.linspace(0, np.pi / 2, 40)
    bell = np.column_stack([f * (1 - np.cos(t)), g["top"] + (m - g["top"]) * (1 - np.sin(t))])
    xs = np.arange(f + 1.0, x_tail + 1e-9, 1.0)
    if xs[-1] < x_tail:
        xs = np.append(xs, x_tail)
    u = (xs - f) / (x_tail - f)
    d = g["top"] + (g["bot"] - g["top"]) * u
    for u0, amp, w in g["bumps"]:
        s = (xs - (f + u0 * (x_tail - f))) / (w / 2)
        d += np.where(abs(s) < 1, amp * 0.5 * (1 + np.cos(np.pi * s)), 0.0)
    tail = base[i:]
    pts = np.vstack([bell, np.column_stack([xs, d]), tail])
    keep = np.concatenate([[True], np.diff(pts[:, 0]) > 1e-6])
    return (pts[keep] / 1000).tolist()


def run(job):
    name, des, rpm, dx = job
    profs = [prof(p, (des or {}).get(p, des.get("all") if des else None)) for p in "LCR"]
    me = MultiEngine(profs, K, o.C["engine"]["A"], o.C["box"], dx_in=dx / 1000)
    return [name, "A", rpm, dx, *fast(me, rpm, 10, K)]


if __name__ == "__main__":
    spec = json.load(open(sys.argv[3]))
    seq = [(n, d, r, dx) for (n, d), dx, r in itertools.product(spec["designs"].items(), spec["grids"],
                                                              range(spec["rpm"][0], spec["rpm"][1] + 1, spec["rpm"][2]))]
    out = spec["out"]
    done = set()
    if os.path.exists(out):
        done = {(r["tag"], int(r["rpm"]), float(r["dx"])) for r in csv.DictReader(open(out))}
    seq = [j for j in seq if (j[0], j[2], j[3]) not in done]
    print(len(seq), "runs to do", flush=True)
    new = not os.path.exists(out)
    with ProcessPoolExecutor(4) as pool, open(out, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow("tag case rpm dx Nm settling VE_L VE_C VE_R".split())
        for fu in as_completed(pool.submit(run, j) for j in seq):
            w.writerow(fu.result()); fh.flush()
    print("DONE", flush=True)
