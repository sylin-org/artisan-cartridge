"""Compare a square caddy with a longer one. All dimensions in bay coordinates."""
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(HERE.parent/"workbench"))

from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepTools import BRepTools_WireExplorer
from OCP.GeomAbs import GeomAbs_Line
from OCP.TopAbs import TopAbs_REVERSED, TopAbs_WIRE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Ax2, gp_Pln, gp_Pnt, gp_Dir
from model import Design, box, combine, floor, move, prism, shell
from verify import ensure, overlap, size


def carrier(p, length):
    # Extend the plain region at the rear after moving the whole stock grip.
    # Changing p.deck would also change both runners' X coordinates.
    advance = length-p.deck
    tray = move(floor(p),y=-advance,z=-p.pitch)
    if advance:
        tray = combine(tray,box(-p.deck/2,p.depth-advance-.1,1.9,
                                p.deck,advance+.1,p.tray_thickness))
    return tray


def gauges(p, length):
    start = p.depth-length
    # Parallel to the slope in elevation. X span deliberately omits the caps.
    def skin(z):
        return -20 + p.setback*z/p.pitch

    def slab(x, bottom, top, offset, thickness):
        a,b = skin(bottom)+offset,skin(top)+offset
        return prism([(a,bottom),(a+thickness,bottom),(b+thickness,top),
                      (b,top)],-x,2*x,yz=True)

    face = slab(94,.4,p.pitch-.4,0,2.4)
    face = combine(face,box(-94,skin(1.2)+1,.4,188,-skin(1.2)-1,.8))
    # An outside shelf on the next bay remains in place during service.
    grip_y = start-6.85
    circle = gp_Ax2(gp_Pnt(-10,grip_y,15.4),gp_Dir(1,0,0))
    return dict(floor=carrier(p,length), fascia=face, lower=move(face,z=-p.pitch),
                display=slab(75,10,p.pitch-4,2.4,6),
                deep=slab(75,10,p.pitch-4,2.4,10),
                board=box(-90,start+3,11.2,180,217-start-3,20),
                plate=box(-94,217.6,4.7,188,1.7,29.1),
                finger=BRepPrimAPI_MakeCylinder(circle,9,20).Shape())


def section(solid):
    """Intersect the exported solid with a bounded X=0 plane. SVG units are mm."""
    plane = gp_Pln(gp_Pnt(0,0,0),gp_Dir(1,0,0))
    face = BRepBuilderAPI_MakeFace(plane,-300,300,-300,300).Face()
    common = BRepAlgoAPI_Common(face,solid)
    ensure(common.IsDone(),"section failed")
    wires = TopExp_Explorer(common.Shape(),TopAbs_WIRE)
    paths = []
    while wires.More():
        edges = BRepTools_WireExplorer(TopoDS.Wire(wires.Current()))
        points = []
        while edges.More():
            edge = edges.Current()
            curve = BRepAdaptor_Curve(edge)
            a,b = curve.FirstParameter(),curve.LastParameter()
            if edge.Orientation()==TopAbs_REVERSED:
                a,b = b,a
            n = 1 if curve.GetType()==GeomAbs_Line else 144
            for i in range(n):
                pt = curve.Value(a+(b-a)*i/n)
                points.append(f"{pt.Y():.5f},{pt.Z():.5f}")
            edges.Next()
        ensure(len(points)>=3,"empty section")
        paths.append("M"+" L".join(points)+" Z")
        wires.Next()
    ensure(paths,"no closed section")
    return " ".join(paths)


def check(p, length, s):
    verdicts = []
    def probe(label, first, second, collision=False):
        v = overlap(first,second)
        verdicts.append(dict(name=label, expected="overlap" if collision else "clear",
                             common_mm3=round(v,8), passed=(v>1e-5)==collision))

    def dimension(label, actual, expected):
        verdicts.append(dict(name=label, expected_mm=expected, observed_mm=round(actual,7),
                             passed=abs(actual-expected)<1e-5))

    deck, hand, payload = s["floor"],s["finger"],s["board"]
    x,y,z,u,v,w = size(deck)
    start = p.depth-length
    dimension("width",u-x,202)
    dimension("fixed rear",v,220)
    dimension("nose",y,start-16)
    dimension("bottom",z,1.9)
    dimension("rib peaks",w,6.4)
    dimension("board depth",size(payload)[4]-size(payload)[1],length-6)
    # At Z=5.0 the sloping wall has receded farthest in the guide.
    edge = p.setback*(1.9+p.tray_thickness+p.floor_play)/p.pitch
    ensure(start-edge>1,"insufficient lead-in at guide ceiling")
    for side in (-1,1):
        for dy in (-.2,.2):
            probe(f"runner start {side} Y{dy:+g}",
                  box(side*99-.1,start+dy-.05,2.5,.2,.1,.5),deck,dy>0)
            probe(f"wall at guide ceiling {side} Y{dy:+g}",
                  box(side*100-.1,edge+dy-.05,5.01,.2,.1,.05),s["shell"],dy>0)
    basic = ["shell","floor","fascia","lower","display","board","plate"]
    for a,b in combinations(basic,2):
        probe(f"seated {a}/{b}",s[a],s[b])
    for thickness,key in ((6,"display"),(10,"deep")):
        gap = (start+3)-(-20+2.4+thickness+22*31.2/p.pitch)
        for depth in (0,1,3,12,35,60):
            for fixed in ("floor","board","lower","shell"):
                probe(f"remove {thickness} pack Y{-depth} / {fixed}",
                      move(s[key],y=-depth),s[fixed],fixed=="board" and gap+depth<0)
    for depth in (1,3,12,35,60):
        for fixed in ("floor","board","lower","shell"):
            probe(f"remove skin Y{-depth} / {fixed}",move(s["fascia"],y=-depth),s[fixed])
    probe("lower lip too high",box(-40,-16,1,80,25,1.5),deck,True)
    probe("skin 5 mm farther in",move(s["fascia"],y=5),deck,length==216)
    for delta in (-1,-.2,.2,1):
        for axis in ("x","z"):
            probe(f"runner {axis}{delta:+g}",move(deck,**{axis:delta}),s["shell"],abs(delta)>.3)
    for travel in (0,1,4,12,22,65,110,175,198,217,220,232):
        for name in ("floor","board","plate"):
            for fixed in ("shell","lower"):
                probe(f"pull {name} Y{-travel} / {fixed}",move(s[name],y=-travel),s[fixed])
    for departure in (0,3,8,16,32,50):
        for name in ("floor","board","lower","shell"):
            probe(f"reach Y{-departure} / {name}",move(hand,y=-departure),s[name])
    probe("contact middle rib",move(hand,z=-.15),deck,True)
    probe("1 mm farther back",move(hand,y=1),payload,True)
    # Check the lower bay's roof too. Its front edge is at Y=22.
    under = move(hand,z=-22.5)
    probe("under pad / lower nose",under,s["lower"],length==216)
    # At the original mid-rib station the gauge ends at Y=20.15, short of
    # the lower roof at Y=22. Its approach still crosses the lower fascia.
    roof = move(s["shell"],z=-p.pitch)
    probe("under pad / lower roof",under,roof)
    probe("under pad / lower roof 5 mm deeper",move(under,y=5),roof,length==202)
    probe("under pad / front approach",move(under,y=length-216),s["lower"],True)
    return verdicts
