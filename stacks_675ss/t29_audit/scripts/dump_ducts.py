"""Dump the exact intake-duct area profiles the T29 solver builds (case N), mouth (x=0) to valve.
Run with cwd = a working copy of study/.  usage: python dump_ducts.py out.json"""
import sys, json, os
sys.path.insert(0, os.getcwd())
import numpy as np
from lipcheck import *          # brings run, long, withroll, flat, xtra, triple
run.profile = long.extra = withroll
keys = {"F": "F", "V2": "V2", "Oval84": "Roll", "M8": flat["Trim8"], "M12": flat["Short"], "P8": flat["Long"], "P0": flat["Zero"], "Round90": xtra["round90"]}
out = {}
for lab, key in keys.items():
    line, port, ml = run.duct(key, "N", 1.0, 0.05)
    v = line.split(); n = int(v[0]); dx = float(v[1]); kp, xp = float(v[3]), float(v[4]); areas = np.array(v[5:], float)
    out[lab] = dict(key=key, n=n, dx=dx, throttle_K=kp, throttle_x=xp, faces_m2=areas.tolist(), length_m=n * dx,
                    mouth_d_mm=float(2e3 * np.sqrt(areas[0] / np.pi)), min_d_mm=float(2e3 * np.sqrt(areas.min() / np.pi)))
    print(f"{lab:8s} {key:22s} length {n*dx*1e3:7.1f} mm  mouth D {out[lab]['mouth_d_mm']:5.1f}  min D {out[lab]['min_d_mm']:5.1f}  vol {np.sum(0.5*(areas[1:]+areas[:-1]))*dx*1e6:6.1f} cc")
json.dump(out, open(sys.argv[1], "w"))
