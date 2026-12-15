"""Snow galleries at the trestle and the service walk on the coastal bridge.

Cut every piece against the surveyed rail of the model. The closer wall
belongs to the same roof the train goes under on the far side of the bend.
"""

from itertools import pairwise
from math import atan2, cos, pi, sin

import numpy as np
from bank import vec
from bends import SHEDS
from engine import BRASS
from joinery import COPPER, VERDIGRIS
from miniatures import (
    BEAM,
    FROST,
    IRON,
    MORTAR,
    POWDER,
    SLATE,
    SNOWCAP,
    STONE,
    Model,
)

# Long grain, end grain, oil-blackened ties, an old red stain, lamp glass.
FIR, END, STRAP, OXBLOOD, OIL = range(40, 45)
WALL = 8.68


def timber(g, start, finish, width, height, material=FIR, bevel=0.036):
    """A squared timber with eased arrises. U follows the saw regardless of yaw."""
    p, q = np.array(start), np.array(finish)
    direction = q - p
    across = np.array([-direction[2], 0.0, direction[0]])
    if np.linalg.norm(across) < 1e-8:
        across = vec(0, 0, 1)
    across /= np.linalg.norm(across)
    up = np.cross(across, direction)
    up /= np.linalg.norm(up)
    a, b = width * 0.5, height * 0.5
    r = min(a * 0.55, b * 0.55, bevel)
    outline = [
        (-a + r, -b),
        (a - r, -b),
        (a, -b + r),
        (a, b - r),
        (a - r, b),
        (-a + r, b),
        (-a, b - r),
        (-a, -b + r),
    ]
    ring = [x * across + y * up for x, y in outline]
    # For sawn faces the whole part of the tone is the length in tenths
    # of a metre. The fractional part selects the stain and growth rings.
    tint = g.r.uniform(0.06, 0.88)
    tone = round(10 * np.linalg.norm(direction)) + tint
    for i, u in enumerate(ring):
        v = ring[(i + 1) % len(ring)]
        g.face((p + u, q + u, q + v, p + v), material, tone + (i % 2) * 0.09)
    for c, reverse in ((p, False), (q, True)):
        # All faces are quads, including the three pieces of the sawn end.
        for ids in ((0, 1, 2, 7), (7, 2, 3, 6), (6, 3, 4, 5)):
            g.face([c + ring[i] for i in ids], END, tint, reverse)


def frame(w, s, left, right, seed):
    """One bent shared by neighbouring bays. Bolts seat in iron washers."""
    rail = w.bend.at_rail
    _, _, u, v = w.bend.chord(s, 0.56)
    g = Model(rail(s), seed, atan2(v, u))
    timber(g, (0, -0.507, -9.56), (0, -0.507, 9.56), 0.69, 0.76)
    for side in (-1, 1):
        z = -side * WALL
        timber(g, (0, 0.22, z), (0, 6.91, z), 0.68, 0.697, bevel=0.058)
        # A foot clear of the snow and a corbel under the wall plate.
        g.box((0, 0.16, z), (1.115, 1.467, 1.02), MORTAR)
        g.box((0, 0.85, z), (1.163, 0.23, 1.108), STONE)
        for h, half, height, reach, ink in (
            (1.013, 0.491, 0.139, 0.94, OXBLOOD),
            (1.134, 0.412, 0.116, 0.803, FIR),
            (4.036, 0.438, 0.156, 0.806, FIR),
            (4.183, 0.55, 0.166, 0.891, OXBLOOD),
            (4.308, 0.686, 0.131, 1.014, FIR),
        ):
            timber(g, (-half, h, z), (half, h, z), reach, height, ink, 0.023)
        for y, h in [(1.313, 0.207), (3.431, 0.217), (3.793, 0.118)]:
            g.box((0, y, z), (0.752, h, 0.732), STRAP)
            for face in (-1, 1):
                for x in (-0.182, 0.182):

                    def at(r, x=x, y=y, z=z, face=face):
                        return (x, y, z + r * face)

                    g.line(at(0.351), at(0.384), 0.065, IRON)
                    g.line(at(0.381), at(0.415), 0.048, COPPER, 0.04)
                    g.ball(at(0.416), (0.038, 0.038, 0.01), BRASS)
                g.box(
                    (0, y + h * 0.5 - 0.016, z + 0.367 * face),
                    (0.715, 0.019, 0.014),
                    IRON,
                )
        # Shoulders let the brace into the post. The second, shallower
        # timber fits under the diagonal to leave a line of shadow.
        for k in (-1, 1):
            if (k < 0 and left) or (k > 0 and right):
                continue
            timber(g, (k * 0.21, 3.108, z), (k * 1.865, 4.536, z), 0.47, 0.432)
            timber(
                g,
                (k * 0.34, 2.908, z),
                (k * 2.12, 4.407, z),
                0.346,
                0.102,
                OXBLOOD,
                0.015,
            )
            for x, y in ((0.535, 3.398), (1.521, 4.243)):
                g.line((x * k, y, z - 0.258), (x * k, y, z + 0.258), 0.057, BEAM)
        # A pair of oak pegs and a narrow recessed moulding in the post.
        for k in (-1, 1):
            g.box((k * 0.225, 2.308, z + side * 0.338), (0.031, 1.554, 0.019), BEAM)
            g.ball((0, 2.306 + k * 0.823, z + side * 0.342), (0.058, 0.055, 0.021), END)
        # A strut below the cantilever and a tie high over the locomotives.
        timber(g, (0, -2.87, -side * 1.83), (0, -0.471, z), 0.421, 0.58)
        timber(g, (0, 6.95, -side * 0.04), (0, 6.95, z), 0.571, 0.451)
        timber(g, (0, 6.71, z), (0, 8.888, 0.0), 0.462, 0.485)
    w.add(g)


def drift(g, rail, a, b, side):
    """A shallow, uneven duvet of snow over the slate and the bargeboards."""

    def roof(s, d, extra=0.0):
        return rail(s, 9.023 - 0.211 * d + extra, side * d)

    def snow(s, d):
        furrow = 0.073 * sin(1.58 * s + 0.54 * d) + 0.066 * cos(1.13 * d - 0.48 * s)
        return roof(s, d, 0.358 + furrow + 0.021 * sin(4.29 * s - d * 2.86))

    stations = np.linspace(a, b, 21)
    for p, q in pairwise(stations):
        g.face(
            (roof(p, 0), roof(q, 0), roof(q, 10.17), roof(p, 10.17)),
            SLATE,
            reverse=side < 0,
        )
        for u, v in pairwise(np.linspace(0.0, 10.17, 12)):
            g.face(
                (snow(p, u), snow(q, u), snow(q, v), snow(p, v)),
                SNOWCAP,
                0.53,
                side > 0,
            )
        g.face((roof(p, 10.17), roof(q, 10.17), snow(q, 10.17), snow(p, 10.17)), POWDER)
        g.ball(
            snow(p, 10.14) - vec(0, 0.142, 0),
            (0.43, g.r.uniform(0.178, 0.29), 0.461),
            POWDER,
        )
        if g.r.random() < 0.39:
            g.line(
                roof(p, 10.176),
                roof(p, 10.176, -g.r.uniform(0.266, 0.86)),
                0.082,
                FROST,
                0.008,
            )
    for edge in (a, b):
        for u, v in pairwise(np.linspace(0, 10.17, 18)):
            g.face((roof(edge, u), roof(edge, v), snow(edge, v), snow(edge, u)), POWDER)


def roof(w, a, b, seed):
    g = Model(vec(0, 0, 0), seed)
    rail = w.bend.at_rail
    for side in (-1, 1):

        def at(s, h, d=0.0, side=side):
            return rail(s, h, side * (WALL + d))

        # Split the sill at the mortar joints so it follows the curve.
        for k, (u, v) in enumerate(pairwise(np.linspace(a, b, 7))):
            for h, wide, deep, mat in (
                (0.029, 0.751, 1.48, MORTAR),
                (0.648, 0.804, 0.163, STONE),
                (0.799, 0.942, 0.192, SLATE),
                (0.93, 0.956, 0.089, SNOWCAP),
            ):
                p, q = at(u - 0.005, h), at(v + 0.005, h)
                pos = (p + q) / 2
                block = Model(pos, seed + 7 * k, atan2(q[2] - p[2], q[0] - p[0]))
                block.box((0, 0, 0), (np.linalg.norm(q - p), deep, wide), mat)
                w.add(block)
            # Thin scallops left by a draught along the open sill.
            for s in np.linspace(u, v, 8, endpoint=False):
                g.ball(
                    at(s, 0.962, 0.201),
                    (0.33, 0.065 + g.r.random() * 0.073, 0.377),
                    POWDER,
                )
        for h, wide, deep, mat, shift in (
            (-0.68, 0.922, 0.72, FIR, 0),
            (4.382, 0.875, 0.139, OXBLOOD, 0),
            (4.628, 0.732, 0.395, FIR, 0),
            (4.826, 0.817, 0.088, FIR, 0),
            (6.37, 1.08, 0.549, FIR, 0),
            (6.68, 0.446, 0.348, OXBLOOD, 1.172),
        ):
            timber(g, at(a - 0.067, h, shift), at(b + 0.067, h, shift), wide, deep, mat)
        for k in range(6):
            h = 4.973 + k * 0.229
            timber(g, at(a, h), at(b, h), 0.36, 0.226, FIR, 0.013)
        # Joist pockets, copper pins and exposed, sloping rafter ends.
        for s in np.linspace(a + 0.872, b - 0.872, 7):
            timber(g, at(s, 4.614, -0.509), at(s, 4.614, 0.511), 0.23, 0.314)
            timber(g, at(s, 6.751, -0.29), at(s, 6.588, 1.484), 0.237, 0.378)
            g.line(at(s, 4.633, -0.523), at(s, 4.633, -0.501), 0.047, COPPER)
        drift(g, rail, a, b, side)
    w.add(g)


def shelters(w):
    seed = 10093
    for extent, bays in zip(SHEDS, (2, 1)):
        stations = np.linspace(*extent, bays + 1)
        for i, s in enumerate(stations):
            frame(w, s, i == 0, i == bays, seed)
            seed += 1
        for a, b in pairwise(stations):
            roof(w, a, b, seed)
            seed += 1
        # A shielded lantern behind the fascia throws raking light
        # along the grain, keeping the wick above a seated passenger.
        s = stations[0] + 2.13
        u, v = w.bend.line(s, 1)
        g = Model(w.bend.at_rail(s, 4.91, WALL - 0.721), seed, atan2(v, u))
        g.line((0, 0.312, 0), (0, 0.516, 0), 0.039, STRAP)
        g.line((0, 0.52, -0.65), (0, 0.52, 0.091), 0.041, STRAP)
        g.line((0, 0.52, -0.19), (0, 0.309, -0.65), 0.032, STRAP)
        lantern(w, g, 0.647)
        w.add(g)


def lantern(w, g, energy):
    """Oil lamp in a copper cage with a shallow verdigris cap."""
    g.line((0, -0.256, 0), (0, -0.189, 0), 0.177, STRAP, 0.203)
    g.line((0, -0.191, 0), (0, 0.132, 0), 0.122, OIL, 0.148)
    for j in range(6):
        a = j * pi / 3
        x, z = 0.153 * cos(a), 0.153 * sin(a)
        g.line((x * 0.881, -0.207, z * 0.881), (x, 0.157, z), 0.018, IRON)
    g.line((0, -0.071, 0), (0, -0.039, 0), 0.16, COPPER)
    g.line((0, 0.127, 0), (0, 0.172, 0), 0.208, STRAP)
    g.line((0, 0.149, 0), (0, 0.302, 0), 0.252, VERDIGRIS, 0.064)
    g.ball((0, 0.311, 0), (0.077, 0.08, 0.077), COPPER)
    w.pool(g.origin, 3.89, energy)


def sea_walk(w, leg):
    """A narrow inspection path, with a green handrail just above the sill.

    A pair of lamps are visible across the inlet and again on our right
    as we pass their piers. The rail continues around the entire bend.
    """
    start, end, spacing = leg.span
    outer = 5.58
    for i, d in enumerate(np.arange(start, end, spacing)):
        s = leg.start + d
        g = Model(vec(0, 0, 0), 28127 + i)

        def at(x, h, side=outer, s=s):
            return leg.at_rail(s + x, h, side)

        # Each balcony is supported from its stone pier by an iron bracket.
        for x in np.arange(0, spacing, 4.0):
            g.line(at(x, -0.576, 2.17), at(x, -0.576), 0.142, IRON)
            g.line(at(x, -1.728, 2.13), at(x, -0.524), 0.126, STRAP)
            # A short metal post with a cast collar, clear of the scenery.
            g.line(at(x, -0.556), at(x, 1.14), 0.047, STRAP)
            g.line(at(x, 0.914), at(x, 1.156), 0.067, VERDIGRIS)
            g.ball(at(x, 1.172), (0.079, 0.054, 0.079), VERDIGRIS)
            g.ball(at(x, 1.224), (0.092, 0.048, 0.092), POWDER)
            for u, v in pairwise(np.linspace(x, x + 4, 3)):
                g.face(
                    (
                        at(u, -0.337, 2.05),
                        at(v, -0.337, 2.05),
                        at(v, -0.337),
                        at(u, -0.337),
                    ),
                    POWDER,
                    0.38,
                    True,
                )
                for h, radius, mat in (
                    (-0.484, 0.159, IRON),
                    (0.428, 0.041, STRAP),
                    (1.116, 0.061, VERDIGRIS),
                ):
                    g.line(at(u - 0.03, h), at(v + 0.03, h), radius, mat)
                # Vary the thickness of windblown snow along the top rail.
                g.line(
                    at(u - 0.028, 1.167),
                    at(v + 0.028, 1.167),
                    0.042 + 0.011 * sin((s + u) * 1.01),
                    POWDER,
                    0.042 + 0.011 * sin((s + v) * 1.01),
                )
        if i in (1, 11):
            # A small marker low on the rail, below the distant island.
            x = 0.0
            g.line(at(x, -0.558), at(x, -0.558, outer + 0.67), 0.149, STRAP)
            g.line(
                at(x, -0.553, outer + 0.49), at(x, 1.434, outer + 0.49), 0.074, STRAP
            )
            g.line(at(x, 1.146), at(x, 1.30, outer + 0.49), 0.056, VERDIGRIS)
            g.line(
                at(x, 1.359, outer + 0.49),
                at(x, 1.452, outer + 0.49),
                0.108,
                COPPER,
                0.142,
            )
            lamp = Model(at(x, 1.62, outer + 0.49), 389 + i, scale=0.70)
            lantern(w, lamp, 0.22)
            lamp.ball((0, 0.265, 0), (0.176, 0.086, 0.174), POWDER)
            w.add(lamp)
        w.add(g)
