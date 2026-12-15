# Long-runner design list for the top-end stack (the lid will be given more room).
# Entry loss of the rolled lip from its radius over the mouth's hydraulic diameter (rounded-inlet values,
# Idelchik / Crane): r/Dh 0 -> 0.50, 0.02 -> 0.28, 0.04 -> 0.24, 0.06 -> 0.15, 0.10 -> 0.09, 0.15 -> 0.04, >= 0.20 -> 0.03.
# The mouth is an oval, so Dh is taken as 0.85 x the equivalent round bore. Bend: 100 deg, 0.15 per 100 deg (upper.bendK).
# usage: python -I mk_long.py <out.json> [stage]
import json, itertools, sys
import numpy as np
RD = [0, .02, .04, .06, .10, .15, .20]; KK = [.50, .28, .24, .15, .09, .04, .03]
def lipK(r, D1): return float(np.interp(r/(0.85*D1), RD, KK))
D = {'F': {}, 'V2': {}}
stage = sys.argv[2] if len(sys.argv) > 2 else 'screen'
if stage == 'screen':
    grid = itertools.product(range(60, 151, 10), (44, 47, 50, 53, 56), (-3, 0, 3), (4, 7))
    for dL, D1, w, r in grid:
        D[f'T{dL:+04d}_D{D1}_w{w:+d}_r{r}'] = dict(dL=dL, D1=D1, w=w, r=r, ba=1.5, turn=100, dK=round(lipK(r, D1) - .05, 4))
json.dump(D, open(sys.argv[1], 'w'), indent=0)
print(len(D), 'designs; lip K examples:', {r: round(lipK(r, 50), 3) for r in (3, 4, 5, 6, 7, 8)})
