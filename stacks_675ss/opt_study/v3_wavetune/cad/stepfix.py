"""Split closed (seamed) faces so the STEP round-trips, write STEP, read it back and compare.  usage: stepfix.py in.brep out.step"""
import sys
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape
from OCP.ShapeUpgrade import ShapeUpgrade_ShapeDivideClosed
from OCP.ShapeFix import ShapeFix_Shape
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.STEPControl import STEPControl_Writer, STEPControl_Reader, STEPControl_AsIs
from OCP.Interface import Interface_Static
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
def info(s, tag):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g)
    n = {t: 0 for t in (TopAbs_FACE, TopAbs_SOLID)}
    for t in n:
        e = TopExp_Explorer(s, t)
        while e.More(): n[t] += 1; e.Next()
    print(tag, "solids", n[TopAbs_SOLID], "faces", n[TopAbs_FACE], "valid", BRepCheck_Analyzer(s).IsValid(), "vol", round(g.Mass(), 1), flush=True)
s = TopoDS_Shape(); BRepTools.Read_s(s, sys.argv[1], BRep_Builder()); info(s, "brep  ")
d = ShapeUpgrade_ShapeDivideClosed(s); d.SetNbSplitPoints(1); d.Perform(); s2 = d.Result()
f = ShapeFix_Shape(s2); f.Perform(); s2 = f.Shape(); info(s2, "split ")
Interface_Static.SetCVal_s("write.step.schema", "AP214IS"); Interface_Static.SetCVal_s("write.step.unit", "MM")
w = STEPControl_Writer(); w.Transfer(s2, STEPControl_AsIs); w.Write(sys.argv[2])
r = STEPControl_Reader(); r.ReadFile(sys.argv[2]); r.TransferRoots(); info(r.OneShape(), "reread")
