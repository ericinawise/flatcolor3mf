"""Wave-tune the user's real v3 stack.  Baseline bore = measured v3 (v3_bore.json, x from the mouth crest along
the centreline, ring at x=111.2).  Rim and lip, ring and socket stay as they are.  Design dict (all in v3 x mm):
  tA  bore change at the flare/bore join (x=15.2), faded to 0 at x=6 (lip and outer flare untouched)
  tB  bore change at x=100, linear between the two, faded to 0 by x=106 (ring region untouched)
  bumps [[x0, ampD, width], ...] raised-cosine bulges (+) or waists (-)
Every design is clipped to the printable envelope: D >= 40.1 (the v3's own narrowest point) and
D <= v3 D + 2*(wall - 2.5) (keeps >= 2.5 mm wall).  usage: python v3_tune.py <solver dir> <spec.json>"""
import sys, os, json, csv, itertools
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed
SIM = sys.argv[1]
sys.argv = sys.argv[:1] + [SIM, "none"] + sys.argv[2:]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import opt_study as o
from engine_box import MultiEngine
from fast import fast
K = 0.05
V = json.load(open(os.path.join(HERE, "v3_bore.json")))
BX, BD = np.array(V["bore"]).T
WX, WW = np.array([w for w in V["wall"] if np.isfinite(w[1])]).T
XJ, XB, XF, XRING = 15.2, 100.0, 106.0, BX[-1]
X0 = 6.0   # the lip and outer flare (x < 6) stay as drawn
DMIN = 40.1


def smooth(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def v3_design(des):
    """(x, D) of the modified v3 bore in v3 coordinates, plus the change dD."""
    x = np.unique(np.concatenate([BX, np.arange(0, XRING, 0.5)]))
    d0 = np.interp(x, BX, BD)
    if not des:
        return x, d0, np.zeros_like(x)
    tA, tB = des.get("tA", 0.0), des.get("tB", 0.0)
    dd = np.where(x < XJ, tA * smooth((x - X0) / (XJ - X0)), tA + (tB - tA) * (x - XJ) / (XB - XJ))
    dd = np.where(x > XB, tB * (1 - smooth((x - XB) / (XF - XB))), dd)
    for x0, amp, w in des.get("bumps", []):
        s = (x - x0) / (w / 2)
        dd += np.where(abs(s) < 1, amp * 0.5 * (1 + np.cos(np.pi * s)), 0.0)
    dd = np.where(x >= XF, 0.0, dd)
    dd = np.where(x < X0, 0.0, dd)  # lip untouched
    d = d0 + dd
    wall = np.interp(x, WX, WW, left=4.0, right=4.0)
    hi = d0 + 2 * (wall - 2.5)
    inb = (x > XJ) & (x < XF)
    d = np.where(inb, np.clip(d, np.minimum(DMIN, d0), hi), np.minimum(d, hi))
    return x, d, d - d0


def prof(pos, des):
    base = np.array(o.original("A", o.STOCK_H[pos])) * 1000
    if des == "OEM":
        return (base / 1000).tolist()
    x, d, _ = v3_design(des)
    h = o.STOCK_H[pos]
    xm = x + (h - 45) * np.clip((x - 12) / 28, 0, 1)      # same length rule the model uses for each position
    xr = xm[-1] + 0.5
    dr = np.interp(xr, base[:, 0], base[:, 1])
    tail = base[base[:, 0] > xr + 0.5]
    pts = np.vstack([np.column_stack([xm, d]), [[xr, dr]], tail])
    keep = np.concatenate([[True], np.diff(pts[:, 0]) > 1e-6])
    return (pts[keep] / 1000).tolist()


def run(job):
    name, des, rpm, dx = job
    profs = [prof(p, des) for p in "LCR"]
    me = MultiEngine(profs, K, o.C["engine"]["A"], o.C["box"], dx_in=dx / 1000)
    return [name, "A", rpm, dx, *fast(me, rpm, 10, K)]


if __name__ == "__main__":
    spec = json.load(open(sys.argv[3]))
    des = {n: ("OEM" if d == "OEM" else d) for n, d in spec["designs"].items()}
    seq = [(n, d, r, dx) for (n, d), dx, r in itertools.product(des.items(), spec["grids"],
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
