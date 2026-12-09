"""v3 full-replacement stack: length change (through the bend) and bore change, on the fine grid.
Profile = factory runner (handoff model) with length d added in the upper section and the stack bore (lip to the
start of the throttle-body contraction) opened by `bore` mm.  Same entry loss for every runner.
usage: python v3_sweep.py <solver dir> <spec.json>"""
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


def prof(pos, d, bore):
    p = np.array(o.original("A", o.STOCK_H[pos] + d)) * 1000
    if bore:
        i = np.where((p[:, 1] < 44.99) & (p[:, 0] > 20))[0][0]
        p[:i, 1] += bore
    return (p / 1000).tolist()


def tag(s):
    return "OEM" if not s else ";".join(f"{k}={v[0]:+g}/b{v[1]:+g}" for k, v in sorted(s.items()))


def run(job):
    t, s, rpm, dx = job
    profs = [prof(p, *s.get(p, (0, 0))) for p in "LCR"]
    me = MultiEngine(profs, K, o.C["engine"]["A"], o.C["box"], dx_in=dx / 1000)
    return [t, "A", rpm, dx, *fast(me, rpm, 10, K)]


if __name__ == "__main__":
    spec = json.load(open(sys.argv[3]))
    seq = []
    for s, dx, r in itertools.product(spec["sets"], spec["grids"], range(spec["rpm"][0], spec["rpm"][1] + 1, spec["rpm"][2])):
        s = {k: tuple(v) for k, v in s.items()}
        seq.append((tag(s), s, r, dx))
    out = spec["out"]
    done = set()
    if os.path.exists(out):
        done = {(r["tag"], int(r["rpm"]), float(r["dx"])) for r in csv.DictReader(open(out))}
    seq = [j for j in seq if (j[0], j[2], j[3]) not in done]
    print(len(seq), "runs to do", flush=True)
    new = not os.path.exists(out)
    with ProcessPoolExecutor(4) as pool, open(out, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow("tag case rpm dx Nm settling VE_L VE_C VE_R".split())
        for fu in as_completed(pool.submit(run, j) for j in seq):
            w.writerow(fu.result()); f.flush()
    print("DONE", flush=True)
