"""Symmetry-plane cut of the original and re-bored parts, overlaid.  usage: section_compare.py old.brep new.brep out.png"""
import sys, numpy as np
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape, TopoDS
from OCP.BRepAlgoAPI import BRepAlgoAPI_Section
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GCPnts import GCPnts_QuasiUniformAbscissa
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
def cut(fn):
    s = TopoDS_Shape(); BRepTools.Read_s(s, fn, BRep_Builder())
    sec = BRepAlgoAPI_Section(s, gp_Pln(gp_Pnt(0, 0, 0), gp_Dir(0, 1, 0))); sec.Build()
    e = TopExp_Explorer(sec.Shape(), TopAbs_EDGE); out = []
    while e.More():
        c = BRepAdaptor_Curve(TopoDS.Edge(e.Current())); a = GCPnts_QuasiUniformAbscissa(c, 80)
        out.append(np.array([(c.Value(a.Parameter(i)).X(), c.Value(a.Parameter(i)).Z()) for i in range(1, a.NbPoints() + 1)]))
        e.Next()
    return out
old, new = cut(sys.argv[1]), cut(sys.argv[2])
SURF, INK, INK2, GREY, BLUE = "#ffffff", "#191919", "#666666", "#9a9a9a", "#257de0"
fig, ax = plt.subplots(figsize=(7.2, 9.6), facecolor=SURF)
for q in old: ax.plot(q[:, 0], q[:, 1], color=GREY, lw=1.6, ls=(0, (4, 2)))
for q in new: ax.plot(q[:, 0], q[:, 1], color=BLUE, lw=1.4)
ax.plot([], [], color=GREY, lw=1.6, ls=(0, (4, 2)), label="v3 as uploaded")
ax.plot([], [], color=BLUE, lw=1.4, label="wave-tuned")
ax.set_aspect("equal"); ax.set_facecolor(SURF)
for k, s in ax.spines.items(): s.set_visible(False)
ax.tick_params(colors=INK2, labelsize=9); ax.grid(True, color="#ececec", lw=0.6)
ax.set_xlabel("mm", color=INK2); ax.set_ylabel("height above the throttle-body end face (mm)", color=INK2)
ax.legend(loc="lower right", frameon=False, labelcolor=INK, fontsize=10)
ax.set_title("Cut through the bend plane", color=INK, fontsize=12, loc="left")
fig.tight_layout(); fig.savefig(sys.argv[3], dpi=150, facecolor=SURF)
