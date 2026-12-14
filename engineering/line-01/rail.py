"""Flush F1 side joiner. X is mirrored, +Y rearward, Z up, units mm.

The scribed lines repeat the wall rake and meet alternate ribbon corners.
The separate catch is driven vertically. Its spring and transverse retention
are deliberately absent from this clearance experiment.
"""

STROKE = 2.0
HEIGHT = 9.6
WEB = 108.25
BED = 108.0
START = 24.0
REVEAL = .8
RAKE = 22/40
LOW = START - RAKE*(40-HEIGHT)  # lower corner of the next ribbon
HIGH = LOW + 22                 # upper corner of the previous ribbon
TIP = HIGH + RAKE*HEIGHT
END = 41.8


def section(a, side, points, x0, x1, z0=0):
    return a.prism([(y, z0+z) for y,z in points],
                   x0 if side>0 else -x1,x1-x0,yz=True)


def wall(a, body):
    """Rebate both edges of a 40 mm shell and re-cut its captive tracks."""
    p = a.P
    assert (p.width,p.depth,p.pitch,p.setback,p.track_inset)==(220,220,40,22,7)
    for side in (-1,1):
        for z in (7,33):
            # Fill the stock grooves only. The caddy guides, mating lands,
            # locators and any pockets at mid-height remain as supplied.
            body = a.combine(body, a.block(side,106.6,110,p.track_start,220,z-2.6,z+2.6))
            points = [(side*(BED+x), z+v) for x,v in (
                (1,-1.35),(-1,-1.35),(-3.3,-2.55),(-3.3,2.55),(-1,1.35),(1,1.35))]
            body = a.combine(body,a.prism(points,p.track_start,221-p.track_start),True)
        for seam in (0,40):
            rebate = [(HIGH-RAKE*10-REVEAL,-10),(HIGH+RAKE*10-REVEAL,10),
                      (221,10),(221,-10)]
            body = a.combine(body,section(a,side,rebate,BED,111,seam),True)
        notch = [(TIP-.30,HEIGHT),(HIGH+RAKE*12-.30,12),
                 (END+.30,12),(END+.30,HEIGHT)]
        body = a.combine(body,section(a,side,notch,BED,111),True)
        # First line ends at the low corner of the upper joiner. The second
        # starts on the high catch of the lower joiner, exactly 22 mm aft.
        for datum,z0,z1 in ((LOW,-1,30.4),(HIGH,HEIGHT,30.4)):
            stripe = [(datum+RAKE*z+d,z) for z,d in (
                (z0,-.50),(z0,.50),(z1,.50),(z1,-.50))]
            body = a.combine(body,section(a,side,stripe,109.3,111),True)
    return body


def parts(a, side):
    """Return web with two integral dovetails and the separate raised key."""
    seam = a.P.pitch
    def extrude(points, start):
        return a.prism([(side*x,seam+z) for x,z in points],start,220-start)
    web = extrude([(WEB,-HEIGHT),(109.4,-HEIGHT),(110,-9),(110,9),
                   (109.4,HEIGHT),(WEB,HEIGHT)],23)
    # Clip the web along the rake, then chamfer only its exposed leading edge.
    cut = [(0,-10),(HIGH-10*RAKE,-10),(HIGH+10*RAKE,10),(0,10)]
    web = a.combine(web,section(a,side,cut,104,112,seam),True)
    # A sheared prism gives a 0.6 mm lateral by 0.685 mm longitudinal bevel.
    from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
    from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace, BRepBuilderAPI_MakePolygon
    from OCP.gp import gp_Pnt, gp_Vec
    outline = BRepBuilderAPI_MakePolygon()
    for x,lead in ((109.4,0),(111,1.6*(1+RAKE**2)**.5),(111,-3),(109.4,-3)):
        outline.Add(gp_Pnt(side*x,HIGH-10*RAKE+lead,seam-10))
    outline.Close()
    bevel = BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(outline.Wire()).Face(),
                                 gp_Vec(0,20*RAKE,20)).Shape()
    web = a.combine(web,bevel,True)
    head = [(.5,-1),(-1.12,-1),(-2.95,-1.95),(-2.95,1.95),(-1.12,1),(.5,1)]
    for z,start in ((-7,27),(7,60)):
        web = a.combine(web,extrude([(BED+x,z+v) for x,v in head],start))
    # A small forward bridge transmits an attempted rear pull to the key.
    def relief(y0,y1,z0,z1,x0=107.9):
        return a.block(side,x0,111,y0,y1,seam+z0,seam+z1)
    web = a.combine(web,relief(TIP-.3,END+.3,3.5,12),True)
    web = a.combine(web,relief(20,TIP,7.6,12),True)
    for i in range(6):
        y = 205+2.2*i
        web = a.combine(web,relief(y,y+1,-6.9,6.9,109.5),True)
    key = section(a,side,[(TIP,5.8),(TIP,HEIGHT),(HIGH+RAKE*11.6,11.6),
                          (END,11.6),(END,5.8)],WEB,110,seam)
    for z in (7,8.5,10):
        key = a.combine(key,relief(36.3,40.5,z,z+.6,109.6),True)
    return web,key
