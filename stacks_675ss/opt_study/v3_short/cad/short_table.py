"""Bore table for a shortened part: uploaded v3 bore (mapped onto the shorter centreline), target, measured, wall.
usage: python -I short_table.py verify.json short_bore.json target.json title out.txt"""
import sys, json, numpy as np
V = json.load(open(sys.argv[1])); O = json.load(open(sys.argv[2])); T = json.load(open(sys.argv[3])); title = sys.argv[4]
OX, OD = np.array(O["bore"]).T
rows = sorted(V["bell"] + V["rows"], key=lambda r: r["x"])
X = np.array([r["x"] for r in rows]); MD = np.array([r["D"] for r in rows]); MW = np.array([r["wall"] if r.get("wall") else np.nan for r in rows])
lines = [title, "x = mm from the lip crest along this part's own centreline; v3 = the uploaded part's bore at the same feature",
         f"(lip, x 0-6, unchanged; walls include the two beads where they sit)\n" + f"{'x':>6} {'v3 D':>7} {'new D':>7} {'meas D':>7} {'wall':>6}"]
for x in list(np.arange(5, 100.1, 5)) + [T["x"][-1]]:
    i = np.argmin(abs(X - x))
    if abs(X[i] - x) > 1.0: continue
    w = MW[i]
    lines.append(f"{x:6.1f} {np.interp(x, OX, OD):7.2f} {np.interp(x, T['x'], T['D']):7.2f} {MD[i]:7.2f} {'' if not np.isfinite(w) else f'{w:6.2f}':>6}")
lines.append(f"bore error vs target: bend mean {V['bend_err_mean']:+.3f}, max {V['bend_err_max']:.3f}; bell max {V['bell_err_max']:.3f} mm; min wall {V['min_wall']:.2f} mm")
open(sys.argv[5], "w").write("\n".join(lines) + "\n"); print("\n".join(lines))
