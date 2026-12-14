"""Seam-centred release paddle for the line-01 joiner, in millimetres."""
from math import sqrt


def _outline(rail, play=0, stroke=0):
    """Sweep the two shoulders in opposite directions to clear the full stroke."""
    front, rear = 36.4-play, 46.9+play
    bottom = -4.2-play-stroke
    c = 1+(2-sqrt(2))*play
    # Rear flank is at 45 degrees. The forward flank rises toward the hook.
    # Offset the lines by play measured normal to each flank.
    rise = (sqrt(2)-1)*play
    rake = (36.4-rail.TIP)/(5.8-2)
    fall = stroke+(sqrt(1+rake*rake)-1)*play/rake
    return [(front, bottom+c), (front+c, bottom), (rear-c, bottom),
            (rear, bottom+c), (rear, 3.2+rise), (rail.END+play, 8.3+rise),
            (rail.END+play, 9), (rail.TIP-play, 9),
            (rail.TIP-play, 5.8-fall), (front, 2-fall)]


def parts(form, side):
    """Return the ribbon, one sliding key and flush inks at the upper seam.

    Arrow0 and Arrow1 travel with the key. The delta and LOCK stay on the web.
    As in line-01 a spring and transverse capture remain open design work.
    """
    a, rail = form.a, form.rail
    seam = a.P.pitch
    strip, tooth = rail.parts(a, side)
    pocket = rail.section(a, side, _outline(rail,.30,rail.STROKE), 108, 111, seam)
    # Retain the full lower dovetail up to its original outer face at X108.5.
    land = a.block(side, 107, 108.5, 35, 48, seam-8, seam-6)
    strip = a.combine(strip, a.combine(pocket, land, True), True)

    pad = rail.section(a, side, _outline(rail), rail.WEB, 110, seam)
    # Relieve only the underside of the pad so it clears that land at full press.
    heel = a.block(side, 108, 108.8, 35, 48, seam-5, seam-3.7)
    pad = a.combine(pad, heel, True)
    # Leave the original three grooves intact where the shoulders meet the tip.
    pad = a.combine(pad,a.block(side,rail.WEB-.1,111,rail.TIP-.1,rail.END,
                              seam+5.8,seam+10),True)
    key = a.combine(tooth, pad)

    ink = form.graphics(side)
    # Allow for the tilted capitals. Set the nearest ink edge to the same Y
    # on each side, preserving reading order, spacing and arrow positions.
    shift = 48.3-min(a.size(ink[name])[1] for name in form.LEGEND)
    for name, shape in ink.items():
        if name in form.LEGEND:
            ink[name] = shape = a.move(shape, y=shift)
        if name in ("Arrow0", "Arrow1"):
            key = a.combine(key, shape, True)
        else:
            strip = a.combine(strip, shape, True)
    return strip, key, ink
