import sys
from OCP.STEPControl import STEPControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE, TopAbs_SHELL
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepTools import BRepTools
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.StlAPI import StlAPI_Writer
src, outbrep, outstl = sys.argv[1:4]
r = STEPControl_Reader()
assert r.ReadFile(src) == IFSelect_RetDone
r.TransferRoots()
shp = r.OneShape()
def count(t):
    e = TopExp_Explorer(shp, t); n = 0
    while e.More(): n += 1; e.Next()
    return n
print("solids", count(TopAbs_SOLID), "shells", count(TopAbs_SHELL), "faces", count(TopAbs_FACE))
p = GProp_GProps(); BRepGProp.VolumeProperties_s(shp, p)
print("volume mm3", round(p.Mass(), 1), "com", [round(v, 2) for v in (p.CentreOfMass().X(), p.CentreOfMass().Y(), p.CentreOfMass().Z())])
b = Bnd_Box(); BRepBndLib.Add_s(shp, b); print("bbox", [round(v, 2) for v in (b.CornerMin().X(), b.CornerMin().Y(), b.CornerMin().Z(), b.CornerMax().X(), b.CornerMax().Y(), b.CornerMax().Z())])
print("valid", BRepCheck_Analyzer(shp).IsValid())
BRepTools.Write_s(shp, outbrep)
BRepMesh_IncrementalMesh(shp, 0.02, False, 0.1, True)
w = StlAPI_Writer(); w.ASCIIMode = False; w.Write(shp, outstl)
