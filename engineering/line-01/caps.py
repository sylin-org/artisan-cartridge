"""Two cap-mounted pressure tabs. Only the shell catches the hooks."""

STROKE = 2.0  # mm inward per side


def apply(a, body, nose):
    """Use the 40 mm same-depth nose. Return shell, fixed bridge, paired parts.

    Dimensions are in bay coordinates. The last two arguments to face() are
    distances aft of the sloping front, parallel to Y. The narrow slot behind
    each pad opens to the cheek edge for lateral assembly of the rigid tab.
    A keeper and a return spring remain to be designed.
    """
    center, pairs = nose, {}
    for s in (-1, 1):
        def block(*dims):
            return a.block(s, *dims)

        def face(*dims):
            return a.face(s, *dims)

        # Retain the entire frontal surface, including the lower return.
        center = a.combine(center, block(98, 120, -100, 100, -2, 48), True)
        cap = a.combine(nose, a.box(-120 if s > 0 else -98, -100, -2, 218, 200, 50), True)
        cap = a.combine(cap, face(104.2, 111, 14.6, 27.4, 5.6, 37.4), True)
        cap = a.combine(cap, face(100.4, 111, 17.2, 22.8, 5.6, 42), True)

        # Axial socket in the wall thickness, above the deck and between rails.
        body = a.combine(body, block(100, 105.4, -1, 33.4, 17.2, 22.8), True)
        body = a.combine(body, block(105.2, 107.5, 27.6, 33.4, 17.2, 22.8), True)
        # Square withdrawal shoulder, sloped insertion lead. At full press
        # the tip reaches |X| = 105.0 and clears the 105.4 throat by 0.4.
        outline = [(102.8, -2), (105, -2), (105, 28), (107, 28),
                   (107, 29), (105, 33), (102.8, 33)]
        hook = a.prism([(s*x, y) for x, y in outline], 17.6, 4.8, xy=True)
        hook = a.combine(hook, face(102.8, 108.9, 17.6, 22.4, 6, 39))
        hook = a.combine(hook, face(106.6, 108.9, 15, 27, 6, 37))
        # Raised ribs follow the lozenge angle and stay inside |X| = 109.5.
        for y in range(9, 35, 3):
            hook = a.combine(hook, face(108.8, 109.45, 16.5, 25.5, y, y+1.1))
        pairs[s] = cap, hook
    return body, center, pairs
