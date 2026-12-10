"""Bore and wall of a shortened v3 in its own x (mm from the mouth crest): the old v3_bore.json squeezed through
the bend span exactly as shorten.py rebuilds it (s 70..108, i.e. x 18.92..56.92).
usage: python -I short_bore.py v3_bore.json L out.json"""
import sys, json, numpy as np
src, L, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
XA, XC = 18.92, 56.92
k = (XC - XA + L) / (XC - XA)
sq = lambda x: x if x <= XA else (XA + (x - XA) * k if x <= XC else x + L)
V = json.load(open(src))
json.dump({"bore": [[sq(x), d] for x, d in V["bore"]], "wall": [[sq(x), w] for x, w in V["wall"]], "L": L}, open(out, "w"))
print("wrote", out)
