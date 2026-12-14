"""Sample the actual F1 service path and challenge the two catches independently.

Run with the workbench Python. All distances are in mm. An intersection is
positive common volume, so a clear pose may include touching faces. No loads,
continuous collision detection, or perspective visibility are implied.
"""
from functools import cache
from itertools import combinations
import json
from math import ceil, dist, isclose

import assembly as a
from verify import ensure, overlap, size, valid


EPS = 1e-5  # mm³, consistent with the workbench
SIDES = {"left": -1, "right": 1}


def samples():
    """Interpolate in distance, independent of the playback frame rate."""
    keys = a.poses()
    path = [k["offsets"] for k in keys]
    ensure(path[0] == path[-1] == a.offsets(), "Service must start and finish locked")
    for target in (a.offsets(0, 0), a.offsets(0, 0, a.FWD),
                   a.offsets(0, 0, a.FWD, a.PARK), a.offsets(0, 0, a.FWD, a.PARK, a.PULL)):
        ensure(target in path, f"Missing service pose {target}")
    yield keys[0]["label"], path[0]
    for start, end, key in zip(path, path[1:], keys[1:]):
        travel = max(dist(start[g], end[g]) for g in start)
        if not travel:
            continue
        step = 0.5 if start["nose"] == end["nose"] and start["tray"] == end["tray"] else (
            5 if start["nose"][1] != end["nose"][1] else 10)
        count = ceil(travel / step)
        for i in range(1, count + 1):
            yield key["label"], {
                g: [round(s + (e-s)*i/count, 9) for s, e in zip(start[g], end[g])]
                for g in start
            }


def check(bodies):
    shapes = {n: body["shape"] for n, body in bodies.items()}
    groups = {n: body["group"] for n, body in bodies.items()}
    for side, sign in SIDES.items():
        ensure(groups[side+"Flag"] == "tray", "A flag must leave with its tray")
        # Counterfactual control. Cut only the portion below the shaft.
        tool = a.block(sign, 87, 91, 20, 24, 0, 17.6)
        control = a.combine(shapes[side+"Bolt"], tool, True)
        valid(control)
        shapes[side+"Control"] = control
        shapes[side+"Beam"] = a.box(sign*a.LOCK-.05, -45, 29.45, .1, 47, .1)
    bounds = {n: size(s) for n, s in shapes.items()}

    # Rigid groups need only one contact calculation at each relative offset,
    # even when carried across the scene together or retracing the same path.
    @cache
    def common(n, m, delta):
        b, c = bounds[n], bounds[m]
        if any(b[i+3] <= c[i]+dx or c[i+3]+dx <= b[i] for i, dx in enumerate(delta)):
            return 0.0
        return overlap(shapes[n], a.move(shapes[m], *delta))

    def pose(label, offsets, expected=(), *, absent=False, pinless=False):
        """Compare the complete contact set, including unexpected bystanders."""
        names = [n for n in bodies if not absent or groups[n] != "tray"]
        actual = {}
        delta = {}
        for n, m in combinations(names, 2):
            pair = (groups[n], groups[m])
            if pair not in delta:
                x, y = (offsets[g] for g in pair)
                delta[pair] = tuple(round(v-u, 9) for u, v in zip(x, y))
            original = tuple(sorted((n, m)))
            if pinless:
                n, m = (k.replace("Bolt", "Control") for k in (n, m))
            vol = common(n, m, delta[pair])
            if vol > EPS:
                actual[" / ".join(original)] = round(vol, 6)
        want = {" / ".join(sorted(pair)) for pair in expected}
        ensure(set(actual) == want, f"{label} {offsets} expected {want}, found {actual} mm³")
        return actual

    nominal = {}
    for label, positions in samples():
        ensure(positions["fixed"] == [0, 0, 0], "Neighbor moved")
        pose(label, positions)
        nominal[label] = nominal.get(label, 0) + 1

    # At the turn, every point on the nose clears the front of both neighbors.
    # Once parked it also clears the entire tray's lateral envelope.
    def extent(group, index, extreme):
        return extreme(bounds[n][index] for n in bodies if groups[n] in group)

    front = {"nose", "left", "right"}
    gaps = dict(park_y=extent({"fixed"}, 1, min) - (extent(front, 4, max)-a.FWD),
                tray_x=extent({"tray"}, 0, min) - (extent(front, 3, max)-a.PARK),
                extracted_y=bounds["housing"][1] - (extent({"tray"}, 4, max)-a.PULL))
    ensure(min(gaps.values()) > 0, f"Parking or extraction envelope {gaps}")

    def state(x=0, pull=0, **kw):
        params = dict(left=0, right=0, pull=pull)
        params.update(kw)
        p = a.offsets(**params)
        p["tray"][0] = x
        return p

    blocked = {}
    for side in SIDES:
        bolt = side+"Bolt"
        only = {side: 1}
        pose(side+" only", state(**only))
        blocked[side+"_nose_1"] = pose(side, state(forward=1, **only),
                                         [(bolt, "housing"), (bolt, "deck")])
        blocked[side+"_tray_1"] = pose(side, state(pull=1, **only), [(bolt, "deck")])
        # Isolate the wall tongue by removing all tray bodies, including flags.
        blocked[side+"_nose_1_empty"] = pose(side, state(forward=1, **only),
                                               [(bolt, "housing")], absent=True)
    pose("released front", state(forward=1))
    pose("empty wall locks", a.offsets(), absent=True)
    old_deck = a.carrier.backplate(a.long_floor(a.P, 216))
    old_overrun = overlap(a.shell(a.P), a.move(old_deck, y=1))
    ensure(old_overrun <= EPS, "Unexpected rear stop in open guide control")
    controls = {"open_guide_1_past_home": round(old_overrun, 6)}
    for side, sign in SIDES.items():
        old_tab = a.block(sign, 91, 103, 28, 33, 17.6, 22.4)
        old_tab = a.move(old_tab, x=-sign*a.THROW, y=-23)
        tab_hit = overlap(old_tab, shapes[side+"Flag"])
        cap_hit = overlap(a.move(old_deck, y=-a.SHORT), shapes[side+"Cap"])
        ensure(tab_hit > EPS and cap_hit > EPS, f"Failed to reproduce {side} control conflicts")
        controls[side+"_103_tongue_vs_post_at_23"] = round(tab_hit, 6)
        controls[side+"_untrimmed_runner_vs_cap_short"] = round(cap_hit, 6)
        pose("pass flag at guide limit", state(sign*a.P.floor_play, forward=23))
    blocked["tray_1_past_home"] = pose("rear stops", state(pull=-1), [("housing", "deck")])
    blocked["nose_1_past_home"] = pose("overtravel", state(forward=-1),
        [(n, "housing") for n in ("bridge", "leftCap", "rightCap")])
    blocked["tray_5_released"] = pose("nose still installed", state(pull=5),
        [(s+"Bolt", "deck") for s in SIDES])

    # The UI also offers an assisted recovery. Remove the face with the
    # caddy short, reseat on the open rails, then follow the nominal return.
    recovery = 0
    for label, positions in samples():
        if label not in ("Front clear", "Supported at left"):
            continue
        positions["tray"] = [0, -a.SHORT, 0]
        pose("recover "+label, positions)
        recovery += 1
    for i in range(a.SHORT):
        pose("push home", state(park=a.PARK, forward=a.FWD, pull=i))
        recovery += 1
    short = []
    stroke = ceil(a.THROW / .5)
    for x in (-a.P.floor_play, 0, a.P.floor_play):
        for i in range(stroke+1):
            t = i/stroke
            pose("seated float", state(x, left=t, right=t))
            if x == 0:
                pose("control without pins", state(x, a.SHORT, left=t, right=t), pinless=True)
        pose("short, retracted", state(x, a.SHORT))
        for side, sign in SIDES.items():
            # Slot minus pin is 1 mm. Bracket the moving boundary on both sides.
            limit = .5 + sign*x
            row = dict(side=side, tray_x=x, clear_mm=round(limit-.1, 2), blocked_mm3={})
            for travel in (row["clear_mm"], round(limit+.1, 2), a.THROW):
                p = state(x, a.SHORT, **{side: travel/a.THROW})
                want = [(side+"Bolt", "deck")] if travel > limit else []
                hits = pose("short", p, want)
                if hits:
                    row["blocked_mm3"][str(travel)] = next(iter(hits.values()))
            short.append(row)

    # A 0.1 x 0.1 mm horizontal probe along +Y. Report the thickness intercepted
    # inside this narrow center sample, not a viewing angle or a full-window test.
    sight = {}
    for side in SIDES:
        records = {}
        for label, travel, absent, shut in (
            ("released", 0, False, True), ("4.9", 4.9, False, True),
            ("5.1", 5.1, False, False), ("locked", a.THROW, False, False),
            ("locked_empty", a.THROW, True, False)):
            p = state(**{side: travel/a.THROW})
            pose("window "+label, p, absent=absent)
            thickness = []
            for name in ("bridge", side+"Bolt", side+"Flag"):
                g = groups[name]
                v = 0 if absent and g == "tray" else common(side+"Beam", name, tuple(p[g]))
                thickness.append(round(v / .01, 5))
            expected = (0, 2.6 if shut else 0, 0 if absent else 9)
            ensure(all(isclose(v, w, abs_tol=.0001) for v, w in zip(thickness, expected)),
                   f"{side} {label} sight {thickness}, expected {expected}")
            records[label] = thickness
        sight[side] = records

    return dict(common_limit_mm3=EPS, bodies=len(bodies), seated_pairs=len(bodies)*(len(bodies)-1)//2,
                clear_samples=sum(nominal.values()), samples_by_destination=nominal,
                envelope_gaps_mm={k: round(v, 4) for k, v in gaps.items()},
                blocked_mm3=blocked, short_by_mm=a.SHORT, short_tests=short,
                recovery_samples=recovery,
                seated_float_samples_per_x=stroke+1, pinless_short_clear_samples=stroke+1,
                empty_wall_lock_clear=True, controls_mm3=controls,
                beam_skin_shutter_flag_mm=sight)


if __name__ == "__main__":
    print(json.dumps(check(a.build()), indent=2))
