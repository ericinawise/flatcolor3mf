# usage (cwd = study copy): python -I gridtab.py out.csv csv1 csv2 ...
import sys; sys.path.insert(0,'.')
from analyze import *
import pandas as pd
rows=[]
for f in sys.argv[2:]:
    k=f[:-4]; paired(k); d=pd.read_csv(k+'_paired.csv'); rows.append(d)
d=pd.concat(rows)
d=d[['name','rpm','grid','ex_grid','cycles','torque_nm','trapped_pct','torque_pct','change_vs_fitted_hp_scale','mass_error_pct']]
d.to_csv(sys.argv[1],index=False); print(d[d.name.isin(['Roll','T29_L-08_U+0'])].round(3).to_string(index=False))
