# Designs for the envelope-limited refinement (length within +-8 mm of the v3 +10, which is what fits
# under the real lid), plus a coarse long-runner set kept only for context.
import json, itertools, sys
D = {'F': {}, 'V2': {}, 'P0': dict(dL=0, D1=52.7, w=0, r=6.7, ba=1.0), 'P15': dict(dL=0, D1=52.7, w=0, r=6.7, ba=1.5)}
for dL, D1, w, r, ba in itertools.product((-8, -4, 0, 4, 8), (51, 53, 55, 57), (-3, -1.5, 0), (6, 8, 10), (1.0, 1.5, 2.0)):
    D[f'R{dL:+03d}_D{D1}_w{w:+.1f}_r{r}_b{ba:.1f}'] = dict(dL=dL, D1=D1, w=w, r=r, ba=ba)
json.dump(D, open(sys.argv[1], 'w'), indent=0)
L = {'F': {}, 'V2': {}}
for dL, D1 in itertools.product((40, 60, 80, 100, 120), (50, 54)):
    L[f'L{dL:+04d}_D{D1}'] = dict(dL=dL, D1=D1, w=0, r=8, ba=1.5, turn=100)
json.dump(L, open(sys.argv[2], 'w'), indent=0)
print(len(D), len(L))
