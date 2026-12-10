"""Bend-plane (y = 0) section of the Oval84 part over the v3 it is built on. usage: python section_plot.py part.stl v3.stl out.png"""
import sys, numpy as np, trimesh, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
part, v3 = trimesh.load(sys.argv[1]), trimesh.load(sys.argv[2])
fig, ax = plt.subplots(figsize=(9, 7.2), dpi=150)
for mesh, col, lw, lab in [(v3, '#9a9a9a', 1.0, 'v3 (same base as the fitted +10)'), (part, '#1f5fbf', 1.4, 'Oval84 as tested, on the v3 base')]:
    sec = mesh.section(plane_origin=[0, 0, 0], plane_normal=[0, 1, 0])
    first = True
    for e in sec.discrete:
        ax.plot(e[:, 0], e[:, 2], color=col, lw=lw, label=lab if first else None); first = False
t = np.array([0.324, 0.946]); t /= np.linalg.norm(t); c = np.array([5.008, 71.433]); nrm = np.array([t[1], -t[0]])
a, b = c + 36 * nrm, c - 36 * nrm
ax.plot([a[0], b[0]], [a[1], b[1]], ls='--', color='#c0392b', lw=1)
ax.annotate('s 72 joint: everything below is the v3 base\n(socket, boot bands, flanges, key, groove, ring)', xy=(b[0], b[1]), xytext=(-125, 100),
            fontsize=8.5, color='#c0392b', arrowprops=dict(arrowstyle='-', color='#c0392b', lw=0.8))
ax.annotate('rim 70 x 46 OD, bore 64 x 40,\nopening to 67 x 43 at the rolled lip', xy=(104.5, 79), xytext=(62, 45), fontsize=8.5, color='#1f5fbf',
            arrowprops=dict(arrowstyle='-', color='#1f5fbf', lw=0.8))
ax.annotate('bore held 40.5 to s 29, then\ntapers to 47.3 at s 70', xy=(-20, 40), xytext=(-125, 38), fontsize=8.5, color='#1f5fbf',
            arrowprops=dict(arrowstyle='-', color='#1f5fbf', lw=0.8))
ax.set_aspect('equal'); ax.grid(alpha=0.25); ax.set_xlabel('x, mm (part frame, toward the filter)'); ax.set_ylabel('z, mm (from the socket face)')
ax.set_xlim(-130, 140); ax.legend(loc='upper left', fontsize=8.5, frameon=False)
ax.set_title('Oval84 dyno stack: v3 +10 base kept, tested +84 oval route above s 72', fontsize=11)
plt.tight_layout(); plt.savefig(sys.argv[3])
