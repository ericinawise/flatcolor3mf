# usage (cwd = fresh copy of study/): python -I gridrun.py <grid_mm> <out_name>
import sys; sys.path.insert(0,'.')
from lipcheck import *
g=float(sys.argv[1]); out=sys.argv[2]
run.profile=long.extra=withroll
keys=list(map(triple,['F','V2','Roll',flat['Trim8']]))
custom(out,keys,'N',[8250,11500],g,16,.15,4)
