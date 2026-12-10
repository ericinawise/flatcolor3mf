"""STEP that round-trips + watertight STL from a brep: split closed faces, write STEP, read it back,
tessellate the read-back shape at 0.01 mm / 0.2 rad.  usage: python -I finalize.py in.brep out_prefix"""
import sys, trimesh
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape
from OCP.ShapeUpgrade import ShapeUpgrade_ShapeDivideClosed
from OCP.ShapeFix import ShapeFix_Shape
from OCP.STEPControl import STEPControl_Writer, STEPControl_Reader, STEPControl_AsIs
from OCP.Interface import Interface_Static
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.StlAPI import StlAPI_Writer
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID
src, pre = sys.argv[1], sys.argv[2]
def info(s, tag):
    g = GProp_GProps(); BRepGProp.VolumeProperties_s(s, g)
    n = 0; e = TopExp_Explorer(s, TopAbs_SOLID)
    while e.More(): n += 1; e.Next()
    print(tag, "solids", n, "valid", BRepCheck_Analyzer(s).IsValid(), "vol", round(g.Mass(), 1), flush=True)
s = TopoDS_Shape(); BRepTools.Read_s(s, src, BRep_Builder()); info(s, "brep   ")
d = ShapeUpgrade_ShapeDivideClosed(s); d.SetNbSplitPoints(1); d.Perform(); s2 = d.Result()
f = ShapeFix_Shape(s2); f.Perform(); s2 = f.Shape(); info(s2, "split  ")
Interface_Static.SetCVal_s("write.step.schema", "AP214IS"); Interface_Static.SetCVal_s("write.step.unit", "MM")
w = STEPControl_Writer(); w.Transfer(s2, STEPControl_AsIs); w.Write(pre + ".step")
r = STEPControl_Reader(); r.ReadFile(pre + ".step"); r.TransferRoots(); s3 = r.OneShape(); info(s3, "reread ")
BRepTools.Write_s(s3, pre + "_fixed.brep")
BRepTools.Clean_s(s3); BRepMesh_IncrementalMesh(s3, 0.01, False, 0.2, True)
sw = StlAPI_Writer(); sw.ASCIIMode = False; sw.Write(s3, pre + ".stl")
m = trimesh.load(pre + ".stl"); m.merge_vertices()
print("stl     faces", len(m.faces), "watertight", m.is_watertight, "vol", round(m.volume, 1), flush=True)
