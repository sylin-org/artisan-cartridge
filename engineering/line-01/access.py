"""Clearance of one rigid, spherical fingertip gauge at the pressure ribs."""
import form
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.gp import gp_Pnt


def probe(bodies):
    """Minimum distance from sphere center to each relevant solid, minus radius.

    Check the contact pose and lateral press, not the approach or hand posture.
    A center inside a solid gives zero distance and a clipped margin of -9 mm.
    """
    a = form.a
    travel = [form.caps.STROKE*i/4 for i in range(5)]
    report = dict(radius_mm=9, center_at_contact_abs_x_y_z_mm=[118.45, -7.3, 21],
                  inward_travel_mm=travel, signed_margin_mm={})

    def margin(x, name):
        v = BRepBuilderAPI_MakeVertex(gp_Pnt(x, -7.3, 21)).Vertex()
        # Unwrap the single solid from Boolean compounds for interior points.
        solids = TopExp_Explorer(bodies[name]["shape"], TopAbs_SOLID)
        query = BRepExtrema_DistShapeShape(v, solids.Current())
        a.ensure(query.IsDone(), "No distance to "+name)
        return round(query.Value()-9, 5) or 0.0

    for s, key, other in ((1, "right", "left"), (-1, "left", "right")):
        # The sphere stays tangent to the moving rib. The other surfaces stay put.
        x = s*118.45
        fixed = ("housing", key+"Cap", "upperBlank", "lowerBlank")
        own = [min(margin(x, key+"Hook"), *(margin(x-s*t, n) for n in fixed))
               for t in travel]
        a.ensure(all(abs(m)<1e-4 for m in own), "Lost contact or struck own case")
        adjacent = {}
        for pitch in (220, 226.5, 232, 237):
            # Translate into the neighboring bay's frame before the squeeze.
            gap = min(margin(x-s*pitch, name) for name in
                      (other+"Cap", other+"Hook", "housing"))
            a.ensure((gap < 0) == (pitch < 237), "Unexpected side access")
            adjacent[str(pitch)] = gap
        report["signed_margin_mm"][key] = dict(exposed_press=own,
                                                neighbor_at_contact_by_pitch_mm=adjacent)
    return report
