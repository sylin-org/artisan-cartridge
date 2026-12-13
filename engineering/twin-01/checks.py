"""Inert TWIN I/O and service gauges in bay coordinates (millimetres)."""
from itertools import combinations
from math import isclose

from carrier import BACK, TOP, WALL_TOP, cylinder
from model import box, move
from verify import ensure, overlap, size, valid

EPSILON_MM3 = 1e-5


def inspect(boards, control, parts, shells):
    results = []
    tray = parts["caddy"]

    def measure(name, a, b, blocked=False):
        common = overlap(a,b)
        ok = (common > EPSILON_MM3) == blocked
        results.append(dict(name=name, expected="blocked" if blocked else "clear",
                            common_mm3=round(common,8), passed=ok))

    def dimension(name, actual, expected):
        results.append(dict(name=name, expected_mm=expected, actual_mm=round(actual,7),
                            passed=isclose(actual,expected,abs_tol=1e-5,rel_tol=0)))

    for (a,first),(b,second) in combinations(parts.items(),2):
        measure(f"seated {a} / {b}",first,second)

    # The unchanged control is wholly contained in the customized solid.
    # A separate pair of gauges protects the full grooves and grip from additions.
    ensure(abs(overlap(control,tray)-valid(control))<EPSILON_MM3,"lost deck material")
    for x in (-102,98):
        measure(f"free runner above X{x}",tray,box(x,0,TOP+.01,4,BACK,40))
    measure("clear grip",tray,box(-99,0,TOP+1.71,198,30,40))
    for i,expected in enumerate([-101,2,1.9,101,220,33.8]):
        dimension(f"caddy extent {i}",size(tray)[i],expected)

    for b in boards:
        label = b.station
        pcb = parts[label+"-board"]
        # Independent coordinates from the drawing, not the list that drilled them.
        for u in (3.5,52.5):
            for v in (3.5,61.5):
                x,y = b.x+u,b.y+v
                tag = f"{label} mount X{x:g} Y{y:g}"
                measure(tag+" pilot",tray,cylinder(x,y,TOP+.6,1.9,7))
                measure(tag+" bearing",tray,cylinder(x,y,b.z-.1,4,1),True)
                measure(tag+" PCB bore",pcb,cylinder(x,y,b.z-.1,2.6,2))
                measure(tag+" shifted",pcb,cylinder(x+.3,y,b.z-.1,2.6,2),True)

        for name,u in (("usb2",9),("usb3",27),("lan",45.75)):
            bounds = size(parts[label+"-"+name])
            dimension(label+" "+name+" X",(bounds[0]+bounds[3])/2-b.x,u)
            dimension(label+" "+name+" rear",bounds[4],220)
        bounds = size(parts[label+"-power"])
        dimension(label+" USB-C Y",(bounds[1]+bounds[4])/2-b.y,11.2)
        for port in b.ports:
            tag = f"{label} {port.name}"
            gauge = port.gauge()
            for axis in ("x","z"):
                for delta in (-1,-.6,.6,1):
                    measure(f"{tag} {axis} {delta:+g}",tray,
                            move(gauge,**{axis:delta}),abs(delta)>.8)
            # This solid represents a backplate mistakenly made without a window.
            measure(tag+" closed panel",gauge,box(-94,217.6,TOP,188,1.7,29.1),True)
        for first,second in zip(b.ports,b.ports[1:]):
            gap = second.x-first.x-(first.width+second.width)/2-1.6
            ensure(gap>2,"insufficient web between openings")
        # Approach the assembled caddy outside the shell. Cable ends follow the
        # corresponding board. This tests the prescribed path, not pliability.
        for name, part in parts.items():
            if not name.startswith(label+"-"):
                continue
            for y,z in [(-5,32),(-5,16),(-5,8),(-5,2),(-5,0),(-3,0),(-1,0)]:
                measure(f"install {name} Y{y} Z{z}",move(part,y=y,z=z),tray)
        measure(label+" vertical drop at final Y",move(parts[label+"-usb2"],z=8),tray,True)

    # The connector is on the right. A straight body reaching 34 mm beyond
    # the PCB illustrates the failure that a compact turn needs to avoid.
    a,b = boards
    big_plug = box(a.px+1.5,a.py-6,a.pz-3.6,32.5,12,7.2)
    measure("A straight plug to 34 mm / B",big_plug,parts["B-board"],True)

    for pitch,shell in shells.items():
        for distance in (0,1,5,22,50,100,132,175,198,216,220,232):
            for name,part in parts.items():
                measure(f"{pitch} withdraw {name} Y{-distance}",move(part,y=-distance),shell)
        for axis in ("x","z"):
            for delta in (-1,-.2,.2,1):
                measure(f"{pitch} guide {axis} {delta:+g}",
                        move(tray,**{axis:delta}),shell,abs(delta)>.3)
        measure(f"{pitch} trapped flange",box(-99,210,10,198,5,5),shell,True)
        measure(f"{pitch} too tall",box(-20,70,WALL_TOP,40,5,15),shell,True)
        for side in (-1,1):
            # Pressure reaches material on either end. No force or stiffness claim.
            finger = box(89*side-3,219.5,10,6,8,14)
            measure(f"{pitch} push contact {side}",finger,tray,True)
            measure(f"{pitch} push side {side}",finger,shell)
            for name,part in parts.items():
                if name != "caddy":
                    measure(f"{pitch} push {side} clear {name}",finger,part)
    return results
