import sys
from OCP.BRepTools import BRepTools
from OCP.BRep import BRep_Builder
from OCP.TopoDS import TopoDS_Shape, TopoDS
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_FACE
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder, GeomAbs_Cone, GeomAbs_Torus, GeomAbs_BSplineSurface, GeomAbs_SurfaceOfRevolution, GeomAbs_SurfaceOfExtrusion, GeomAbs_Sphere
from OCP.GProp import GProp_GProps
from OCP.BRepGProp import BRepGProp
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
s = TopoDS_Shape(); BRepTools.Read_s(s, sys.argv[1], BRep_Builder())
names = {GeomAbs_Plane:"plane", GeomAbs_Cylinder:"cyl", GeomAbs_Cone:"cone", GeomAbs_Torus:"torus", GeomAbs_BSplineSurface:"bspl", GeomAbs_SurfaceOfRevolution:"rev", GeomAbs_SurfaceOfExtrusion:"extr", GeomAbs_Sphere:"sph"}
e = TopExp_Explorer(s, TopAbs_FACE); i = 0
while e.More():
    f = TopoDS.Face(e.Current()); a = BRepAdaptor_Surface(f); t = a.GetType()
    p = GProp_GProps(); BRepGProp.SurfaceProperties_s(f, p)
    b = Bnd_Box(); BRepBndLib.Add_s(f, b)
    bb = [round(v,1) for v in (b.CornerMin().X(), b.CornerMin().Y(), b.CornerMin().Z(), b.CornerMax().X(), b.CornerMax().Y(), b.CornerMax().Z())]
    extra = ""
    if t == GeomAbs_Cylinder:
        c = a.Cylinder(); ax = c.Axis(); extra = f"R={c.Radius():.3f} loc=({ax.Location().X():.2f},{ax.Location().Y():.2f},{ax.Location().Z():.2f}) dir=({ax.Direction().X():.3f},{ax.Direction().Y():.3f},{ax.Direction().Z():.3f})"
    elif t == GeomAbs_Cone:
        c = a.Cone(); ax = c.Axis(); extra = f"R={c.RefRadius():.3f} ang={c.SemiAngle()*57.2958:.2f} loc=({ax.Location().X():.2f},{ax.Location().Y():.2f},{ax.Location().Z():.2f}) dir=({ax.Direction().X():.3f},{ax.Direction().Y():.3f},{ax.Direction().Z():.3f})"
    elif t == GeomAbs_Torus:
        c = a.Torus(); ax = c.Axis(); extra = f"Rmaj={c.MajorRadius():.3f} rmin={c.MinorRadius():.3f} loc=({ax.Location().X():.2f},{ax.Location().Y():.2f},{ax.Location().Z():.2f}) dir=({ax.Direction().X():.3f},{ax.Direction().Y():.3f},{ax.Direction().Z():.3f})"
    elif t == GeomAbs_Plane:
        c = a.Plane(); ax = c.Axis(); extra = f"loc=({ax.Location().X():.2f},{ax.Location().Y():.2f},{ax.Location().Z():.2f}) n=({ax.Direction().X():.3f},{ax.Direction().Y():.3f},{ax.Direction().Z():.3f})"
    elif t == GeomAbs_BSplineSurface:
        bs = a.BSpline(); extra = f"deg={bs.UDegree()}x{bs.VDegree()} poles={bs.NbUPoles()}x{bs.NbVPoles()}"
    print(i, names.get(t, str(t)), f"A={p.Mass():.1f}", bb, extra)
    i += 1; e.Next()
