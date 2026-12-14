"""Two-handed, one-piece sliding joiner. Y increases rearward. Units in mm."""

HEIGHT = 9.6
WEB = 108.25
BED = 108.0
START = 24.0
REVEAL = .8
RAKE = 22/40
LOW = START - RAKE*(40-HEIGHT)  # lower corner of the next ribbon
HIGH = LOW + 22                 # upper corner of the previous ribbon
ROOT_Y, NOSE_Y = 200., 215.2
SPRING_HALF = 1.25
GROOVE_BOTTOM = BED-3.3
POCKET_Y = (215.40,217.60)
POCKET_FLOOR = 103.8
BUMP = 104.
LIFT = round(GROOVE_BOTTOM-BUMP,6)
# Cam footprint where its sloping flanks meet the bottom of the channel.
CAM = (216.25-LIFT,216.75+LIFT)


def lift(back):
    """Nominal transverse lift as the 45 degree flanks cross the two edges."""
    return max(0.,min(LIFT, back-(POCKET_Y[1]-CAM[1]), 220-CAM[0]-back))


def spring(a,side,rise):
    """Plan section of the tail. Guided smoothstep is a prescribed displacement,
    not an elastic solution. The head translates as a unit. Straight stock
    at rest. The first and last nodes of the bent section have zero slope
    in the parent cubic.
    """
    def edge(x):
        n = 12 if rise else 1
        return [(x+rise*u*u*(3-2*u), ROOT_Y+(NOSE_Y-ROOT_Y)*u)
                for u in (i/n for i in range(n+1))]
    path = edge(105.05)+[(x+rise,y) for x,y in (
        (BUMP,216.25),(BUMP,216.75),(105.05,217.8),(105.05,218.5),(106.65,218.5)
    )]+edge(106.65)[::-1]
    return a.prism([(side*x,y) for x,y in path],a.P.pitch-7-SPRING_HALF,
                   2*SPRING_HALF,xy=True)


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
        # The only new socket is at the back of the lower member.
        body = a.combine(body,a.block(side,POCKET_FLOOR,105.0,*POCKET_Y,31.4,34.6),True)
        # Keep both diagonal scribes through to the rebate.
        for datum,z0,z1 in ((LOW,-1,30.4),(HIGH,HEIGHT,30.4)):
            stripe = [(datum+RAKE*z+d,z) for z,d in (
                (z0,-.50),(z0,.50),(z1,.50),(z1,-.50))]
            body = a.combine(body,section(a,side,stripe,109.3,111),True)
    return body


def rigid(a, side):
    """Web and load-bearing shoes, excluding the compliant tail."""
    seam = a.P.pitch
    def extrude(points, start, end=220):
        return a.prism([(side*x,seam+z) for x,z in points],start,end-start)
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
    # Only the lower shoe sets depth. Let its front reach the existing
    # blind end. The other shoe starts just aft of the sloping front.
    for z,start,end in ((-7,a.P.track_start,ROOT_Y),(7,36,220)):
        web = a.combine(web,extrude([(BED+x,z+v) for x,v in head],start,end))
    for i in range(6):
        y = 205+2.2*i
        web = a.combine(web,a.block(side,109.5,111,y,y+1,seam-6.9,seam+6.9),True)
    return web


def marks(form,side):
    """Keep the original tip. Tuck 2.7 mm high block lettering beside it."""
    ink = {"Tip":form.pointers(side,True)}
    for j,(name,outline) in enumerate(form.LEGEND.items()):
        def glyph(points):
            return form.mark(side,[(43.5+side*.45*(-15.7+j*8.15+u+.2*(v-3)),
                                    -6.4+.45*(v-3)) for u,v in points],40)
        solid = glyph(outline)
        if name=="O":
            solid = form.a.combine(solid,glyph([(2,1.6),(5,1.6),(5,4.4),(2,4.4)]),True)
        ink[name] = solid
    return ink


def strip(form,side,rise=0):
    a = form.a
    solid = a.combine(rigid(a,side),spring(a,side,rise))
    ink = marks(form,side)
    for i in ink.values():
        solid = a.combine(solid,i,True)
    return solid,ink
