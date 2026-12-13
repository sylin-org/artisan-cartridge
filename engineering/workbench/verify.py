"""Solid, exchange, mesh and sampled movement tests for this workbench."""
from collections import Counter
from itertools import combinations
from math import isclose, isfinite
from pathlib import Path

from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.Bnd import Bnd_Box
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader, STEPControl_Writer, STEPControl_AsIs
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer

from model import box, move, prism
from viewer import _mesh


def ensure(test, message):
    if not test:
        raise ValueError(message)


def size(s):
    bounds = Bnd_Box()
    BRepBndLib.AddOptimal_s(s, bounds, False, False)
    return tuple(f() for pt in (bounds.CornerMin(),bounds.CornerMax())
                 for f in (pt.X,pt.Y,pt.Z))


def volume(shape):
    prop = GProp_GProps()
    error = BRepGProp.VolumePropertiesGK_s(shape, prop, 1e-9, True)
    ensure(error >= 0 and isfinite(prop.Mass()), "Volume integration failed")
    return prop.Mass()


def valid(shape, count=1):
    ensure(not shape.IsNull() and BRepCheck_Analyzer(shape).IsValid(), "Invalid BREP")
    it = TopExp_Explorer(shape, TopAbs_SOLID)
    total, n = 0, 0
    while it.More():
        v = volume(it.Current())
        ensure(v > 0, "Empty solid")
        n += 1
        total += v
        it.Next()
    ensure(n == count, f"Expected {count} solids, got {n}")
    return total


def read_step(path):
    reader = STEPControl_Reader()
    ensure(reader.ReadFile(str(path)) == IFSelect_RetDone, f"STEP read failed: {path.name}")
    ensure(reader.TransferRoots() > 0, "STEP transfer failed")
    return reader.OneShape()


def step(shapes, path):
    writer = STEPControl_Writer()
    for shape in shapes:
        ensure(writer.Transfer(shape, STEPControl_AsIs) == IFSelect_RetDone, "STEP transfer failed")
    ensure(writer.Write(str(path)) == IFSelect_RetDone, f"STEP write failed: {path.name}")
    return read_step(path)


def mesh_check(path, expected_bounds, expected_volume):
    import numpy as np
    data = _mesh(path)
    edges = Counter()
    for a,b,c in data["faces"]:
        edges.update(((a,b),(b,c),(c,a)))
    ensure(edges and all(n == 1 and edges[b,a] == 1 for (a,b),n in edges.items()),
           f"{path.name} has an open edge or inconsistent winding")
    vertices = np.array(data["vertices"])
    a,b,c = vertices[np.array(data["faces"])].transpose(1,0,2)
    areas = np.linalg.norm(np.cross(b-a,c-a), axis=1)
    ensure(float(areas.min()) > 1e-9, f"Collapsed triangle in {path.name}")
    vol = float(np.einsum("ij,ij->", a, np.cross(b,c))/6)
    bounds = np.concatenate([vertices.min(0),vertices.max(0)])
    ensure(np.allclose(bounds, expected_bounds, rtol=0, atol=.05), f"Wrong extent in {path.name}")
    ensure(isclose(vol, expected_volume, rel_tol=.001), f"Wrong volume in {path.name}")
    return {"triangles": len(a), "mesh_mm3": round(vol,6)}


def exchange(shapes, folder: Path, *, depth=220, ribbon_start=0):
    report = {}
    for name, shape in shapes.items():
        original = valid(shape)
        bounds = size(shape)
        front = {"floor":2, "left":ribbon_start, "right":ribbon_start}.get(name,0)
        ensure(abs(bounds[4]-depth) < 1e-5 and abs(bounds[1]-front) < 1e-5,
               f"{name} escapes the intended front or rear plane")
        restored = step([shape],folder/f"{name}.step")
        imported = valid(restored)
        ensure(isclose(original, imported, rel_tol=1e-5), f"{name} STEP volume changed")
        ensure(max(abs(a-b) for a,b in zip(bounds,size(restored))) < .0001, f"{name} STEP moved")
        mesh = BRepMesh_IncrementalMesh(shape, .05, False, .24, False)
        ensure(mesh.IsDone(), f"{name} tessellation failed")
        stl = StlAPI_Writer()
        stl.ASCIIMode = False
        path = folder/f"{name}.stl"
        ensure(stl.Write(shape,str(path)), f"STL write failed: {name}")
        report[name] = {"volume_mm3":original,"step_mm3":imported,"bounds_mm":bounds,
                        **mesh_check(path,bounds,original)}
    assembly = step(shapes.values(), folder/"ACS-stack.step")
    total = valid(assembly,len(shapes))
    ensure(isclose(total,sum(k["volume_mm3"] for k in report.values()),rel_tol=1e-5),
           "Assembly STEP volume changed")
    return {"parts": report, "assembly_solids": len(shapes), "assembly_mm3": total}


def overlap(a,b):
    op = BRepAlgoAPI_Common(a,b)
    ensure(op.IsDone(), "Intersection failed")
    # Disjoint or touching solids need no volume integration on empty compounds.
    common = op.Shape()
    if not TopExp_Explorer(common, TopAbs_SOLID).More():
        return 0.0
    return abs(volume(common))


def motion(p, shapes):
    results = []
    def probe(label, a, b, blocked=False):
        v = overlap(a,b)
        ok = (v > .00001) == blocked
        results.append(dict(name=label, common_mm3=round(v,8),
                            expected="blocked" if blocked else "clear", passed=ok))
        if not ok:
            print(f"FAIL {label}: {v:.8g} mm^3")
    for (x,a),(y,b) in combinations(shapes.items(),2):
        probe(f"seated {x} / {y}",a,b)
    for name in ("floor","left","right"):
        for distance in (1,10,50,100,150,200,p.depth,p.depth+10):
            dy = distance * (-1 if name == "floor" else 1)
            moved = move(shapes[name],y=dy)
            for key,other in shapes.items():
                if key != name:
                    probe(f"{name} Y{dy:+g} / {key}",moved,other)
    for name,dx in (("left",-2),("right",2)):
        shifted = move(shapes[name],x=dx)
        for shell in ("lower","upper"):
            probe(f"{name} outward 2 / {shell}",shifted,shapes[shell],True)
        probe(f"upper lift 1 with fixed {name}",move(shapes["upper"],z=1),shapes[name],True)
    probe("upper lift 2 without ribbons",move(shapes["upper"],z=2),shapes["lower"])
    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
        probe(f"lug shift X{dx:+} Y{dy:+}",move(shapes["upper"],x=dx,y=dy),shapes["lower"],True)
    for dz in (-1,1):
        probe(f"floor Z{dz:+}",move(shapes["floor"],z=dz),shapes["upper"],True)
    if p.front == "delta":
        check_front(p,shapes,probe)
    return results


def check_front(p, shapes, probe):
    """Check both walls. The trial gauge represents only the back of an endcap."""
    h = p.pitch
    def edge(z):
        return p.setback*z/h

    for name,sign in (("left",-1),("right",1)):
        x = sign*(p.width-p.wall)/2
        # Probe the middle of the material, clear of both sliding channels.
        for z in (1,h/2,h-1):
            for dy in (-.4,.4):
                sample = box(x-.1,edge(z)+dy-.1,z-.1,.2,.2,.2)
                probe(f"{name} Z{z:g} wall at Y{dy:+g} from rake",
                      sample,shapes["lower"],dy>0)
        for travel in (.6,1.0):
            key = move(shapes[name],y=-travel)
            for bay in ("lower","upper"):
                probe(f"{name} forward {travel:g} / {bay}",key,shapes[bay],travel>.8)
        contour = [(edge(z)-gap,z) for z,gap in
                   ((.5,.6),(h-.5,.6),(h-.5,8),(.5,8))]
        gauge = prism(contour,x-p.wall/2,p.wall,yz=True)
        valid(gauge)
        for travel in (0,2,26):
            for part in ("lower",name):
                probe(f"{name} fascia gauge Y{-travel:g} / {part}",
                      move(gauge,y=-travel),shapes[part])
        probe(f"{name} gauge overtravel +0.8",move(gauge,y=.8),shapes["lower"],True)
