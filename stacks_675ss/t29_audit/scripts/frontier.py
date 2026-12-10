"""Best modelled change at 11,500 in every paired batch (case N), and what each design gives elsewhere.
usage: python -I frontier.py study_dir"""
import sys, glob, os, pandas as pd, numpy as np
D = sys.argv[1]
hp = "change_vs_fitted_hp_scale"
out = []
for f in sorted(glob.glob(os.path.join(D, "*_paired.csv"))):
    b = os.path.basename(f)[:-11]
    p = pd.read_csv(f)
    p = p[p["case"] == "N"]
    if 11500 not in set(p["rpm"]): continue
    for (name, grid, K, cyc), g in p.groupby(["name", "grid", "K", "cycles"]):
        s = g.groupby("rpm")[hp].mean()
        if name == "F": continue
        r = dict(batch=b, name=name, grid=grid, K=K, n_rpm=len(s), at11500=s.get(11500, np.nan))
        for lo, hi, lab in ((4000, 6000, "min4_6k"), (8000, 8500, "min8_8.5k"), (10000, 10500, "min10_10.5k"), (10000, 12000, "mean10_12k")):
            v = s[(s.index >= lo) & (s.index <= hi)]
            r[lab] = (v.mean() if lab.startswith("mean") else v.min()) if len(v) else np.nan
        r["at12000"] = s.get(12000, np.nan)
        out.append(r)
o = pd.DataFrame(out)
print("rows", len(o), "batches", o.batch.nunique(), "designs", o.name.nunique())
print("\nTop 12 at 11,500 (any grid):")
print(o.sort_values("at11500", ascending=False).head(12).round(2).to_string(index=False))
print("\nShare of design rows reaching +3 at 11,500:", (o.at11500 >= 3).sum(), "of", len(o), "; +2:", (o.at11500 >= 2).sum())
q = o[o.at11500 >= 1.5]
print("\nEvery row with >= +1.5 at 11,500, its worst 10-10.5k:")
print(q.sort_values("at11500", ascending=False)[["batch", "name", "grid", "K", "at11500", "min10_10.5k", "mean10_12k", "at12000"]].round(2).to_string(index=False))
o.to_csv(sys.argv[2] if len(sys.argv) > 2 else "frontier.csv", index=False)
