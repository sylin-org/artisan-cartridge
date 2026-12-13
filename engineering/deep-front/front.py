"""Keep the seam and the sliding tray fixed. Grow the nose forwards."""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent/"long-floor"
sys.path.insert(0,str(PREVIOUS))
from study import Design, gauges, section, shell
from model import box, combine, move, prism
from verify import ensure, overlap, valid
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt, gp_Trsf
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeTorus

DEPTHS = (20,28,30,36,40)


def housing(p, depth):
    h = p.pitch
    slope = p.setback/h
    # Common shell interface, with 0.8 mm axial clearance at the side cheeks.
    def nose(z):
        return slope*z-depth
    def span(points, x=-98, width=196):
        return prism(points,x,width,yz=True)

    # The open back clears the grip. Both returns stay at the same rear datums.
    top = h-.4
    outline = [(nose(.4),.4),(0,.4),(0,1.2),(nose(1.2)+2.4,1.2),
               (nose(h-2.4)+2.4,h-2.4),(21.2,h-2.4),(21.2,top),(nose(top),top)]
    skin = span(outline)
    side = [(nose(.4),.4),(.4*slope-.8,.4),(top*slope-.8,top),(nose(top),top)]
    for x in (-109.5,98):
        skin = combine(skin,span(side,x,11.5))
    return skin


def route():
    def axis(x,y,dx,dy):
        return gp_Ax2(gp_Pnt(x,y,16),gp_Dir(dx,dy,0))
    transverse = BRepPrimAPI_MakeCylinder(axis(-60,-4,1,0),3,144).Shape()
    pivot = gp_Ax2(gp_Pnt(84,6,16),gp_Dir(0,0,1),gp_Dir(0,-1,0))
    bend = BRepPrimAPI_MakeTorus(pivot,10,3,math.pi/2).Shape()
    along = BRepPrimAPI_MakeCylinder(axis(94,6,0,1),3,38).Shape()
    return combine(combine(transverse,bend),along)


def model(p, depth, baseline, wire, bay):
    return dict(skin=housing(p,depth),pack=move(baseline["deep"],y=20-depth),
                board=baseline["board"],floor=baseline["floor"],shell=bay,
                wire=wire,plug=box(89,29,12,10,12,8))


def gaps(p, depth):
    slope = 22/p.pitch
    # The tube spans the active display width. Its quarter turn starts beyond it.
    board = 7-(-depth+12.4+slope*31.2)
    tube = (-4-(-depth+12.4+slope*16))/math.hypot(1,slope)-3
    return board,tube


def plan(shape):
    # Reuse the exact X=0 section with Z=16 moved into the cutting plane.
    t = gp_Trsf()
    t.SetValues(0,0,1,-16, 1,0,0,0, 0,1,0,0)
    return section(BRepBuilderAPI_Transform(shape,t,False).Shape())


def test(p, depth, shapes):
    tests = []
    def probe(name, a, b, hit=False):
        v = overlap(a,b)
        tests.append(dict(name=name,common_mm3=round(v,8),
                          expected="blocked" if hit else "clear",
                          passed=(v>1e-5)==hit))
    gap,cable = gaps(p,depth)
    for i,a in enumerate(shapes):
        for b in list(shapes)[:i]:
            if "plug" in (a,b):
                continue
            pair = frozenset((a,b))
            hit = ((pair=={"pack","board"} and gap<0) or
                   (pair=={"wire","pack"} and cable<0))
            probe(f"{a} / {b}",shapes[a],shapes[b],hit)
    for key in ("board","shell"):
        probe("10 mm plug / "+key,shapes["plug"],shapes[key],True)
    lower = move(shapes["skin"],z=-p.pitch)
    # The display is unplugged for this path. A cable may still be present
    # behind it, so compare the moving skin with a stationary gauge as well.
    for d in (0,1,3,8,16,32,55):
        for part in ("pack","skin"):
            for other in ("board","wire","shell","floor","lower"):
                hit = part=="pack" and ((other=="board" and gap+d<0) or
                    (other=="wire" and cable+d/math.hypot(1,22/p.pitch)<0))
                probe(f"{part} forward {d} / {other}",move(shapes[part],y=-d),
                      lower if other=="lower" else shapes[other],hit)
    # Deliberately violate the 1 mm margins on both sides of the run.
    for dx,other in ((-1.2,"board"),(1.2,"shell")):
        probe(f"wire X{dx:+} / {other}",move(shapes["wire"],x=dx),shapes[other],True)
    for d in (0,1,12,50,110,220,232):
        probe(f"grip forward {d} / lower",move(shapes["floor"],y=-d),lower)
    return tests
