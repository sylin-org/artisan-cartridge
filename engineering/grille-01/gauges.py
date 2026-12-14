"""Probe both independent position cues and through paths in the seated stack."""
import sys
import form
from form import a
import pads
import motion
from verify import read_step
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

EPS = motion.EPS


def probe(bodies):
    """Use the new central crest for the 19 mm pressure tab."""
    report = {}
    for s,hand in pads.SIDES:
        g = pads.clearance(bodies[hand+"Cap"]["shape"],bodies[hand+"Hook"]["shape"],19,s)
        a.ensure(g["one_mm_vertical_clear"] and g["adjacent_ribs_clear"],hand+" grip")
        report[hand] = g
    return report


def openings(bodies,banks,pitch,width,sill,end):
    shapes = {n:p["shape"] for n,p in bodies.items()}
    limits = {n:a.size(s) for n,s in shapes.items()}
    control = a.move(shapes["lowerBlank"],z=40)

    def hits(tool):
        t = a.size(tool)
        return [n for n,b in limits.items()
                if all(b[i+3]>t[i] and t[i+3]>b[i] for i in range(3))
                and a.overlap(tool,shapes[n])>EPS]

    report = {}
    gauge_w, gauge_h = 3.2,5.4
    band = max(limits[h+"Band"][5] for h in ("left","right"))
    a.ensure(pitch-width>=4-1e-7 and sill-band>=2,"Web or sill too thin")
    for name,(z,indices) in banks.items():
        centers = [i*pitch for i in indices]
        a.ensure(98-max(map(abs,centers))-width/2>=12 and 21.2-end>=12,"End lands")
        detail = []
        for x in centers:
            bar = a.box(x-gauge_w/2,-38,30.2,gauge_w,78,gauge_h)
            a.ensure(not hits(a.move(bar,z=z)),f"Front path blocked at {name} {x}")
            a.ensure(a.overlap(bar,control)>EPS,"Closed control is open")
            # This box straddles the exterior corner on both sides of the bend.
            turn = a.box(x-gauge_w/2,-28,z+35,gauge_w,20,6)
            a.ensure(a.overlap(turn,shapes[name])<EPS,"Blind corner")
            # Slot width matters. A bar 0.2 mm wider than a cut must jam.
            large = a.box(x-width/2-.1,-38,z+30.2,width+.2,78,gauge_h)
            a.ensure(a.overlap(large,shapes[name])>EPS,"Oversize gauge passed")
            # Look straight up at a fixed point over the front lip.
            up = a.box(x-gauge_w/2,-9,z+34,gauge_w,2,10)
            blocked = hits(up)
            # The upper tray's 66 mm grip also crosses the six inner TWIN
            # probes behind the lip. The first trial expected only the lip.
            expected = set()
            if z==0:
                expected.add("upperBlank")
                if abs(x)<33:
                    expected.add("upperFloor")
            a.ensure(set(blocked)==expected,f"Top {x} {blocked}")
            detail.append(dict(x_mm=round(x,3),upward_obstruction=blocked))
        report[name] = dict(front_clear=len(detail),closed_control_blocked=len(detail),
                            oversized_blocked=len(detail),corners_open=len(detail),
                            direct_section_mm2=round(len(detail)*gauge_h*gauge_w,2),slots=detail)
    return dict(pitch_mm=pitch,width_mm=width,web_mm=round(pitch-width,3),
                sill_over_band_mm=round(sill-band,3),rear_land_mm=round(21.2-end,3),
                gauge_xz_mm=[gauge_w,gauge_h],gauge_y_mm=[-38,40],gauge_z_mm=[30.2,35.6],
                vertical_probe_y_mm=[-9,-7],bays=report)


def misalignment(bodies):
    def center(name,axis,position):
        p = bodies[name]
        b = a.size(p["shape"])
        return (b[axis]+b[axis+3])/2 + position[p["group"]][axis]
    for hand in ("right","left"):
        for joint in ("Top","Base"):
            prefix = hand+joint
            for item in ("Arrow0","Arrow1",*form.LEGEND):
                carrier = "Key" if item.startswith("Arrow") else "Ribbon"
                label = prefix+"Ink"+item
                a.ensure(bodies[label]["group"]==bodies[prefix+carrier]["group"],label)
                a.ensure(abs(center(label,2,form.offset())-center(prefix+"InkL",2,form.offset()))<1e-6,
                         "Unlevel lettering")
    result = {}
    cases = {1:(0,0),100:(0,-2),120:(5,-2),208:(0,-2),220:(0,0)}
    for pose in form.poses():
        frame = pose["frame"]
        if frame not in cases:
            continue
        p = pose["offsets"]
        dy = center("rightBaseInkTip",1,p)-center("rightLowerDatum",1,p)
        dz = [center("rightBaseInkArrow"+i,2,p)-center("rightBaseInkL",2,p) for i in "01"]
        y,z = cases[frame]
        a.ensure(abs(dy-y)<1e-6 and all(abs(v-z)<1e-6 for v in dz),"False indication")
        result[frame] = dict(triangle_offset_y_mm=round(dy,4),
                             chevron_offsets_z_mm=[round(v,4) for v in dz])
    a.ensure(len(result)==len(cases),"Missing pose")
    return result


def check(bodies,banks,pitch,width,sill,end):
    # Keep the full Line interference suite. Substitute only the fingertip
    # fixture, which would otherwise target the old 31 mm pad.
    previous = motion.access
    try:
        motion.access = sys.modules[__name__]
        result = motion.check(bodies)
    finally:
        motion.access = previous
    result["indicators"] = misalignment(bodies)
    result["passages"] = openings(bodies,banks,pitch,width,sill,end)
    print("PASS motion, cap reach, registration, chevrons and opening probes",flush=True)
    return result


def release_gaps(folder):
    """Measure both handed parts after STEP readback. Color fills are separate."""
    travel = [i/4 for i in range(9)]
    report = dict(stroke_samples_mm=travel)
    for hand in ("left","right"):
        prefix = hand+"Top"
        strip,key = [read_step(folder/(prefix+n+".step")) for n in ("Ribbon","Key")]
        gaps = []
        for d in travel:
            query = BRepExtrema_DistShapeShape(strip,a.move(key,z=-d))
            a.ensure(query.IsDone() and abs(query.Value()-.30)<1e-5,"Pocket gap "+hand)
            gaps.append(round(query.Value(),6))
        report[hand+"_mm"] = gaps
    return report
