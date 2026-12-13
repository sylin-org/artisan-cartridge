"""Experimental ACS open-bottom chassis. Open CASCADE solids in millimetres."""
from dataclasses import dataclass
from math import sqrt
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeFace,
                                BRepBuilderAPI_MakeWire, BRepBuilderAPI_Transform)
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakePrism
from OCP.GC import GC_MakeArcOfCircle
from OCP.gp import gp_Pnt, gp_Trsf, gp_Vec


@dataclass(frozen=True)
class Design:
    pitch: float = 50
    front: str = "delta"
    width: float = 220
    depth: float = 220
    wall: float = 12
    roof: float = 4
    setback: float = 22
    lug: float = 1.2
    pocket_depth: float = 1.65
    pocket_play: float = .35
    floor_play: float = .30
    track_inset: float = 7
    tray_thickness: float = 2.8

    @property
    def deck(self):
        # The square includes the two integral sliding tongues.
        return self.width - 2*self.wall + 6

    @property
    def wall_edge(self):
        """The full-depth foot meets the receding roof in one straight rake."""
        return [(0,0), (self.setback if self.front == "delta" else 0,self.pitch)]

    @property
    def track_start(self):
        return self.setback+1.2 if self.front == "delta" else -1

    @property
    def ribbon_start(self):
        return self.setback+2 if self.front == "delta" else 0

    def validate(self):
        if self.front not in {"delta","square"}:
            raise ValueError("Unknown side profile")
        if not (36 <= self.pitch <= 60 and 210 <= self.width <= 235 and
                12 <= self.depth-self.deck <= self.setback and self.wall >= 11 and
                self.pocket_depth > self.lug > 0 and 0 < self.floor_play < .8):
            raise ValueError("Outside the range of this construction study")


def move(shape, x=0, y=0, z=0):
    transform = gp_Trsf()
    transform.SetTranslation(gp_Vec(x, y, z))
    return BRepBuilderAPI_Transform(shape, transform, False).Shape()


def box(x, y, z, w, d, h):
    return BRepPrimAPI_MakeBox(gp_Pnt(x, y, z), w, d, h).Shape()


def combine(a, b, cut=False):
    op = (BRepAlgoAPI_Cut if cut else BRepAlgoAPI_Fuse)(a, b)
    if not op.IsDone():
        raise ValueError("Open CASCADE Boolean failed")
    op.SimplifyResult()
    return op.Shape()


def prism(points, origin, length, *, xy=False, yz=False):
    """Trace in XZ, XY or YZ. Four-number destinations specify an arc via a midpoint."""
    def point(x, v):
        if yz:
            return gp_Pnt(origin, x, v)
        return gp_Pnt(x, v, origin) if xy else gp_Pnt(x, origin, v)

    wire = BRepBuilderAPI_MakeWire()
    last = point(*points[0])
    for item in points[1:] + points[:1]:
        end = point(*item[-2:])
        if len(item) == 4:
            arc = GC_MakeArcOfCircle(last, point(*item[:2]), end)
            edge = BRepBuilderAPI_MakeEdge(arc.Value())
        else:
            edge = BRepBuilderAPI_MakeEdge(last, end)
        wire.Add(edge.Edge())
        last = end
    direction = gp_Vec(0, 0, length) if xy else gp_Vec(0, length, 0)
    if yz:
        direction = gp_Vec(length, 0, 0)
    return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(wire.Wire()).Face(), direction).Shape()


def shell(p):
    a, b, h, d = p.width/2, p.width/2-p.wall, p.pitch, p.depth
    r, q = 3.0, 2.5
    k, t = 1/sqrt(2), h-p.roof
    # One continuous U section, rolled shoulders and inside fillets.
    shape = prism([
        (-a, 0), (-a, h-r), (-a+r-r*k, h-r+r*k, -a+r, h),
        (a-r, h), (a-r+r*k, h-r+r*k, a, h-r), (a, 0),
        (b, 0), (b, t-q), (b-q+q*k, t-q+q*k, b-q, t),
        (-b+q, t), (-b+q-q*k, t-q+q*k, -b, t-q), (-b, 0)
    ], 0, d)
    opening = b if p.front == "delta" else b + .2
    shape = combine(shape, box(-opening, -1, t-q-1, 2*opening, p.setback+1, p.roof+q+2), True)
    if p.front == "delta":
        # One transverse cut keeps the two ends coplanar, including at the feet.
        tool = [(-1,-1), (0,-1), *p.wall_edge,
                (p.setback,h+1), (-1,h+1)]
        shape = combine(shape, prism(tool,-a-1,p.width+2,yz=True), True)
    for side in (-1, 1):
        # Exterior sockets stay a fixed distance from the stack seam.
        for z in (p.track_inset, h-p.track_inset):
            slot = [(side*(a+x), z+v) for x, v in
                    [(1,-1.35),(-1,-1.35),(-3.3,-2.55),(-3.3,2.55),(-1,1.35),(1,1.35)]]
            shape = combine(shape, prism(slot, p.track_start, d+1-p.track_start), True)
        c = p.floor_play
        slot = box(b-1 if side > 0 else -b-3-c, -1, 1.9-c, 4+c, d+2, p.tray_thickness+2*c)
        shape = combine(shape, slot, True)
        # Broad flats meet first. Small keys locate both sides, clear of the slide.
        cx = side*(b+6.2)
        for y in (40, d-44):
            shape = combine(shape, box(cx-1.5, y, -p.lug, 3, 11, p.lug+.1))
            g = p.pocket_play
            shape = combine(shape, box(cx-1.5-g, y-g, h-p.pocket_depth,
                                       3+2*g, 11+2*g, p.pocket_depth+1), True)
    # Short chamfer-ended slots preserve uninterrupted outside ribbon travel.
    for i in range(-11, 12):
        x = i*7.6
        y = d-56
        slot = [(x+u,y+v) for u,v in
                [(-2,1),(-1,0),(1,0),(2,1),(2,42),(1,43),(-1,43),(-2,42)]]
        shape = combine(shape, prism(slot, t-1, p.roof+2, xy=True), True)
    return shape


def ribbon(p, sign):
    a, h = p.width/2, p.pitch
    def profile(points, start=p.ribbon_start, end=None):
        return prism([(sign*(a+x),h+z) for x,z in points], start, (end or p.depth)-start)
    strip = profile([(.25,-9.6),(2.1,-9.6),(2.8,-8.9),(2.8,8.9),(2.1,9.6),(.25,9.6)])
    for z in (-p.track_inset,p.track_inset):
        head = [(.5,-1),(-1.12,-1),(-2.95,-1.95),(-2.95,1.95),(-1.12,1),(.5,1)]
        strip = combine(strip, profile([(x,z+v) for x,v in head]))
    for i in range(6):
        y = p.depth-15+2.2*i
        strip = combine(strip, profile([(2.7,-7.2),(3.25,-6.65),(3.25,6.65),(2.7,7.2)],y,y+1))
    return strip


def floor(p):
    z = p.pitch+1.9
    y = p.depth-p.deck
    half = p.deck/2
    plate = box(-half, y, z, p.deck, p.deck, p.tray_thickness)
    # Grip is integral. Its front projects into the future fascia footprint.
    pad = [(-33,y+7),(-33,5),(-30,2),(30,2),(33,5),(33,y+7)]
    plate = combine(plate, prism(pad, z, p.tray_thickness+1, xy=True))
    for i in range(5):
        plate = combine(plate, box(-27,5+2.8*i,z+p.tray_thickness+.8,54,1.1,.9))
    return plate


def build(p):
    p.validate()
    lower = shell(p)
    return {"lower": lower, "upper": move(lower,z=p.pitch),
            "left": ribbon(p,-1), "right": ribbon(p,1), "floor": floor(p)}
