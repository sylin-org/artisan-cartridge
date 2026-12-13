"""Derive both the payload and the features it needs from one board map, in mm."""
from dataclasses import dataclass
import json
from math import pi, sqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"workbench"))
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeTorus
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from model import Design, box, combine, floor, move, prism

# All coordinates are relative to one bay. Keep the control's grip and tongues.
BASE = Design(pitch=40)
TOP = 1.9 + BASE.tray_thickness
BACK = BASE.depth
INSIDE = BACK-2.4
FACE = BACK-.7
WALL_TOP = 33.8


def cylinder(x, y, z, diameter, length, axis=(0,0,1)):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(*axis)),
                                    diameter/2,length).Shape()


def rect(x, y, z, w, d, h):
    return box(x-w/2, y, z-h/2, w, d, h)


@dataclass(frozen=True)
class Opening:
    name: str
    x: float
    z: float
    width: float
    height: float

    def gauge(self, extra=0):
        return rect(self.x, INSIDE-0.5, self.z, self.width+2*extra, 4, self.height+2*extra)


class Board:
    def __init__(self, station, profile):
        self.station, self.profile = station, profile
        self.t = t = profile["trial"]
        self.w, self.d, self.r = profile["outline_mm"]
        self.x = t["positions_from_front"][station]
        self.y = BACK-t["rear_overhang"]-self.d
        self.z = TOP+t["support_height"]
        self.top = self.z+t["pcb_thickness"]
        self.mounts = [(self.x+dx,self.y+dy) for dx,dy in profile["holes_mm"]]
        self.ports = []
        for kind, spec in profile["rear"].items():
            w,h,_ = spec["trial_whd"]
            self.ports.append(Opening(kind,self.x+spec["x"],self.top+h/2,w,h))
        self.px = self.x+self.w
        self.py = self.y+profile["right_power_y_mm"]
        self.pz = self.top+t["power_housing_whd"][1]/2
        self.plug = self.px+t["power_plug_end_from_edge"]
        self.bend = t["bend_radius"]
        self.outlet = Opening("feed",self.plug+self.bend,self.pz,*t["panel_power_whd"][:2])
        self.ports.append(self.outlet)

    def populate(self, tray):
        for x,y in self.mounts:
            boss = cylinder(x,y,TOP-.1,self.t["support_diameter"],self.z-TOP+.1)
            tray = combine(tray,boss)
            # Blind pilots leave the underside of the control deck intact.
            hole = cylinder(x,y,TOP+.5,self.t["pilot_diameter"],self.z-TOP+.5)
            tray = combine(tray,hole,True)
        for port in self.ports:
            tray = combine(tray,port.gauge(self.t["panel_allowance_each_side"]),True)
        # Trace each power inlet back to its own bank of sockets. At the rear
        # the first computer's power inlet is close to the other's USB stack.
        first = self.ports[0].x - self.ports[0].width/2
        end = self.outlet.x + self.outlet.width/2
        line = [(first,9.8),(first,8.2),(first+2,6.2),(end-2,6.2),
                (end,8.2),(end,9.8),(end-1.6,9.8),(end-1.6,9),
                (end-2.8,7.8),(first+2.8,7.8),(first+1.6,9),(first+1.6,9.8)]
        tray = combine(tray,prism(line,FACE-.1,BACK-FACE+.1))
        # One tactile bar for A, two for B. Reversing the view swaps left/right.
        for i in range(1 if self.station == "A" else 2):
            x = self.outlet.x-15-3*i
            tray = combine(tray,box(x-.8,FACE-.1,17.5,1.6,BACK-FACE+.1,9))
        return tray

    def pcb(self):
        x,y,r,w,d = self.x,self.y,self.r,self.w,self.d
        k = r/sqrt(2)
        path = [(x+w/2,y), (x+w-r,y), (x+w-r+k,y+r-k,x+w,y+r),
                (x+w,y+d-r), (x+w-r+k,y+d-r+k,x+w-r,y+d),
                (x+r,y+d), (x+r-k,y+d-r+k,x,y+d-r),
                (x,y+r), (x+r-k,y+r-k,x+r,y)]
        pcb = prism(path,self.z,self.t["pcb_thickness"],xy=True)
        for mx,my in self.mounts:
            bore = cylinder(mx,my,self.z-1,self.profile["hole_diameter_mm"],
                            self.top-self.z+2)
            pcb = combine(pcb,bore,True)
        return pcb

    def link(self):
        """Single swept clearance proxy for plug, lead and rear socket."""
        a,b,z,r = self.plug,self.py,self.pz,self.bend
        start = self.px+self.t["power_overhang"]
        lead = box(start,b-5.7,z-3.2,a-start,11.4,6.4)
        pivot = gp_Ax2(gp_Pnt(a,b+r,z),gp_Dir(0,0,1),gp_Dir(0,-1,0))
        diameter = self.t["cable_diameter"]
        arc = BRepPrimAPI_MakeTorus(pivot,r,diameter/2,pi/2).Shape()
        lead = combine(lead,arc)
        end = BACK-self.t["panel_power_whd"][2]
        lead = combine(lead,cylinder(a+r,b+r,z,diameter,end-b-r+.1,(0,1,0)))
        feed = rect(a+r,end,z,self.outlet.width,BACK-end,self.outlet.height)
        feed = combine(feed,rect(a+r,BACK-5,z,8.8,6,3.4),True)
        return combine(lead,feed)

    def parts(self):
        # Recesses distinguish socket types. Their interiors are schematic.
        out = {"board":self.pcb()}
        for port in self.ports[:-1]:
            depth = self.profile["rear"][port.name]["trial_whd"][2]
            block = rect(port.x,BACK-depth,port.z,port.width,depth,port.height)
            if port.name.startswith("usb"):
                for dz in (-3.8,3.8):
                    block = combine(block,rect(port.x,BACK-9,port.z+dz,11.8,10,5.5),True)
            else:
                block = combine(block,rect(port.x,BACK-10,port.z-.7,12.5,11,8.2),True)
                block = combine(block,rect(port.x,BACK-10,port.z+4,6,11,2.8),True)
            out[port.name] = block
        w,h,d = self.t["power_housing_whd"]
        out["power"] = box(self.px+self.t["power_overhang"]-d,self.py-w/2,self.top,d,w,h)
        out["lead"] = self.link()
        return {self.station+"-"+name:part for name,part in out.items()}


def blank():
    return move(floor(BASE),z=-BASE.pitch)


def backplate(tray):
    tray = combine(tray,box(-94,INSIDE,TOP-.1,188,FACE-INSIDE,WALL_TOP-TOP+.1))
    for side in (-1,1):
        # Diagonal gussets land at the runners. Outer ridges are the push zones.
        x = -94 if side < 0 else 91
        brace = [(INSIDE-17,TOP-.05),(INSIDE+.1,TOP-.05),
                 (INSIDE+.1,WALL_TOP-2),(INSIDE-2,WALL_TOP-2)]
        tray = combine(tray,prism(brace,x,3,yz=True))
        for i in range(3):
            cx = side*(87.8+i*2.2)
            tray = combine(tray,box(cx-.6,FACE-.1,8,1.2,BACK-FACE+.1,21))
    return tray


def make(path=HERE/"pi4b.json"):
    profile = json.loads(path.read_text(encoding="utf-8"))
    boards = [Board(k,profile) for k in profile["trial"]["positions_from_front"]]
    control = blank()
    solid = backplate(control)
    parts = {}
    for board in boards:
        solid = board.populate(solid)
        parts.update(board.parts())
    return profile,boards,control,{"caddy":solid,**parts}
