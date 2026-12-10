"""Close small boundary loops left by the mesher (a planar sliver face that did not triangulate) with a
fan from the loop centroid, then check the mesh is watertight.  usage: python -I patch_hole.py in.stl out.stl"""
import sys, numpy as np, trimesh
from collections import defaultdict
m = trimesh.load(sys.argv[1]); m.merge_vertices()
e = m.edges_sorted; u, c = np.unique(e, axis=0, return_counts=True); bad = u[c == 1]
adj = defaultdict(list)
for a, b in bad:
    adj[a].append(b); adj[b].append(a)
assert all(len(v) == 2 for v in adj.values()), "boundary is not a set of simple loops"
seen, loops = set(), []
for s in adj:
    if s in seen: continue
    loop = [s]; seen.add(s); prev, cur = None, s
    while True:
        nx = [q for q in adj[cur] if q != prev][0]
        if nx == s: break
        loop.append(nx); seen.add(nx); prev, cur = cur, nx
    loops.append(loop)
V = list(m.vertices); F = list(m.faces)
for loop in loops:
    P = m.vertices[loop]; span = np.max(np.linalg.norm(P[:, None] - P[None], axis=2))
    assert span < 10, f"loop too big to patch blindly: {span:.1f} mm"
    # orient the fan opposite to the existing directed boundary edges so winding stays consistent
    directed = {(int(f[i]), int(f[(i + 1) % 3])) for f in m.faces for i in range(3) if (min(f[i], f[(i + 1) % 3]), max(f[i], f[(i + 1) % 3])) in {(min(a, b), max(a, b)) for a, b in zip(loop, loop[1:] + loop[:1])}}
    fwd = sum((a, b) in directed for a, b in zip(loop, loop[1:] + loop[:1]))
    seq = loop if fwd == 0 else loop[::-1]
    ci = len(V); V.append(P.mean(0))
    for a, b in zip(seq, seq[1:] + seq[:1]):
        F.append([a, b, ci])
    print(f"patched loop of {len(loop)} edges, span {span:.2f} mm, planarity {np.linalg.svd(P - P.mean(0))[1][-1]:.4f}")
out = trimesh.Trimesh(np.array(V), np.array(F), process=True)
print("watertight", out.is_watertight, "winding", out.is_winding_consistent, "volume", round(out.volume, 1), "bodies", len(out.split(only_watertight=False)))
assert out.is_watertight and out.is_winding_consistent and out.volume > 0
out.export(sys.argv[2])
