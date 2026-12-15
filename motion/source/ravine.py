"""Terrain and fixed track below the two right-hand turns."""

from math import atan2, cos, pi, sin
from random import Random

import numpy as np
from bank import vec
from bends import RAILHEAD, TRESTLE
from miniatures import (
    BEAM,
    CREAM,
    GLASS,
    GOLD,
    IRON,
    MORTAR,
    POWDER,
    RAIL,
    RED,
    ROCK,
    STONE,
    TEAL,
    WOOD,
    Model,
    ramp,
)
from rails import Landscape
from snowscape import bell, powder, region, tree
from snowsheds import beneath_spur, portal_frame


class Approach(Landscape):
    """Lay out the valley on the incoming tangent, then bend the line over it."""

    def __init__(self, bend):
        super().__init__(bend.approach())
        self.bend = bend
        self.sea = bend.name == "sound"
        self.through = hasattr(bend, "tunnels")

    def position(self, t, d):
        x, z, yaw = np.moveaxis(self.leg.path(t), -1, 0)
        x, z = x + d * np.sin(yaw), z + d * np.cos(yaw)
        return self.bend.ground_coordinates(x, z)

    def terrain(self, t, d):
        ground = self.slope(t, d)
        s, offset = self.position(t, d)
        a = abs(offset)
        snow = powder(t, d)
        rolls = np.cos(0.182 * t + 0.063 * d) + 0.638 * np.sin(0.152 * d - 0.534 * t)
        if self.sea:
            # Old quay and first islets on our right. Across the inlet the
            # track comes ashore on a rocky, wooded spur.
            mix = np.maximum(ramp(t, 430.8, 436.8), ramp(d, 149.0, 187.0))
            ledge = ramp(s, 280.0, 321.0) * ramp(92.0 + 6 * rolls - a, 0.0, 54.0)
            floor = -19.4 + (15.9 + 2.23 * rolls) * ledge + 0.67 * snow
            floor += ledge * ramp(a, 8.0, 33.0) * (5.6 + rolls)
            abutment = 1.0 - ramp(s, 89.0, 95.0) + ramp(s, 296.0, 302.0)
            if self.through:
                # The approach tangent runs across open sea behind the
                # lighthouse once we turn. End the fill at the actual bank.
                abutment *= ramp(s, -70.0, -15.0)
            shelf = -19.4 + 17.13 * abutment
        else:
            mix = np.maximum(
                ramp(t, 212.0, 223.0), ramp(d, 148.0, 183.0) * ramp(t, 192.0, 211.0)
            )
            # The creek in the shaded bottom and the long shoulder beyond
            # the train are both fixed in the same coordinates as the track.
            floor = -11.42 + 1.07 * rolls + snow
            floor -= 4.62 * bell((d - 88.0 - 12.3 * np.sin(0.26 * t)) / 9.3)
            floor += ramp(offset, 1.0, 49.0) * (16.73 + 5.23 * rolls)
            floor += 4.7 * bell((t - 219.0) / 5.87) * ramp(d, 32.0, 118.0)
            first, last, _ = self.bend.span
            abutment = 1.0 - region(s, first + 1, last - 1, 3.1)
            shelf = -14.9 + 12.04 * abutment
        # Shoulders fall below the sill quickly on the near side. Leave a
        # flat seat just under the sleepers, even at the ends of the spans.
        shelf = np.minimum(-3.17, shelf) - 0.476 * np.maximum(0.0, a - 2.32)
        floor = np.maximum(floor, shelf + 0.29 * snow)
        cut = -3.03 + np.maximum(0.0, a - 3.21) * 0.564
        floor = np.minimum(floor, cut - 0.11 + snow * 0.231)
        # The cutting disappears into a hill under a canopy of spruces.
        beyond = self.bend.span[1] - TRESTLE[1] if not self.sea else 0
        roof = -18.3 + ramp(s - beyond, 333.0, 374.0) * ramp(85.0 - a, 0.0, 47.0) * (
            25.4 + rolls
        )
        floor = np.maximum(floor, roof + snow)
        # Feather the far edge of the model below water.
        skirt = ramp(d, 309.0, 357.0) + ramp(t, self.leg.end + 5, self.leg.end + 14)
        if self.sea:
            skirt = np.maximum(skirt, 1.0 - ramp(t, 390.0, 397.0))
        floor += np.minimum(1.0, skirt) * (-19.0 - floor)
        y = ground + mix * (floor - ground)
        if not self.sea:
            # When the carriage turns back we see the other side of the
            # approach. Continue the hillside behind the old camera path.
            hill = -6.161 + snow + ramp(-d, 1.0, 48.0) * (8.5 + 3.73 * rolls)
            hill += ramp(-d, 48.0, 102.0) * (7.43 + 3.18 * rolls)
            hill -= ramp(-d, 102.0, 159.0) * 35.0
            y += (hill - y) * (1.0 - ramp(d, -2.0, 7.0))
        return y

    def field(self, fn, start, end, near=7, far=170, step=0.39):
        super().field(self.terrain, start, end, near, 362, step)
        if not self.sea:
            super().field(self.terrain, start, end, -164, near, 0.621)

    def stand(self, t, d):
        return self.site(t, d, self.terrain(t, d))

    def woods(self):
        u = Random(34420 if self.sea else 10593).uniform
        count = 610 if self.sea else 1340
        spur = portal_frame(self.bend) if self.through and self.sea else None
        for i in range(count):
            # Use the height of the animal and tree models to judge the
            # trains against the rocks. Keep a view through the middle.
            if self.sea:
                t, d = u(416.0, 459.0), u(164.0, 316.0)
            else:
                t, d = u(218.0, 284.0), u(22.0, 303.0)
            s, offset = self.position(t, d)
            if not self.sea and (
                (-24.5 < offset < 7.0 and s < self.bend.span[1] + 8.0)
                or (abs(offset) < 47.0 and s > self.bend.span[1] - 17.0)
            ):
                continue
            if abs(offset) < 6.3 and s < (
                352.0 if self.sea else self.bend.span[1] + 8.0
            ):
                continue
            if offset < 0.0:
                if self.sea:
                    if s < 320.0:
                        continue
                    h = u(5.1, 11.7)
                else:
                    h = u(2.6, 7.93)
                    if s > 138.0 and offset > -28.0:
                        h *= 0.57
                    # Let shafts of moonlight fall across the moving windows.
                    if (t < 239.0 and d < 55.0) or (i % 3 and d < 118.0):
                        continue
            else:
                h = u(5.13, 16.81)
            # At the coastal arch the track turns away from the hillside.
            # A clearance measured from the rails leaves trees visible inside
            # the tunnel. Draw the height first to keep the other trees fixed.
            if spur is not None and beneath_spur(spur, self.site(t, d)):
                continue
            tree(self, t, d, h, 91179 + i, int(d < 65.0))
        if not self.sea:
            for i in range(362):
                tree(self, u(137.0, 231.0), -u(6.0, 123.0), u(5.4, 14.2), 75393 + i)
            for i, (t, d, h) in enumerate(
                (
                    (221.14, 38.4, 8.72),
                    (222.02, 42.1, 7.06),
                    (222.24, 38.5, 10.22),
                    (230.31, 51.4, 5.4),
                    (234.8, 63.0, 6.41),
                    (235.5, 57.7, 4.26),
                    (233.7, 51.3, 6.29),
                    (235.12, 62.3, 8.19),
                    (237.0, 58.4, 5.26),
                )
            ):
                if self.position(t, d)[1] < -26.0:
                    tree(self, t, d, h, 81174 + i, 2)

    def crossing(self):
        self.woods()
        self.leg = self.bend
        viaduct(self, self.bend, self.sea)
        if not self.sea:
            from snowsheds import shelters

            shelters(self)
        elif self.through:
            from snowsheds import portal

            portal(self)


def viaduct(w, leg, sea):
    """Curve a pair of rails and sweep each support below its own two ends."""
    start, end, width = leg.span
    # Sleepers and rails meet at each chord. Keep the top of both steel
    # heads exactly at RAILHEAD, where the wheels will roll.
    for left in range(-48, 360, 12):
        g = Model(vec(0, 0, 0), seed=851 + left)

        def at(d, y, side, left=left):
            return leg.at_rail(leg.start + left + d, y, side)

        for j in range(6):
            a, b = j * 2.0, j * 2.0 + 2.0
            for side in (-0.79, 0.79):
                g.line(at(a, -0.077, side), at(b, -0.077, side), 0.079, RAIL)
            for n in range(3):
                s = a + n * 2.0 / 3.0
                g.line(at(s, -0.228, -1.42), at(s, -0.228, 1.42), 0.127, BEAM)
            for k in (-1, 1):
                g.line(at(a, -0.28, 1.64 * k), at(b, -0.28, 1.64 * k), 0.192, POWDER)
        w.add(g)
    for i, first in enumerate(np.arange(start, end, width)):
        post = leg.chord(leg.start + first + width * 0.5, width * 0.5)
        g = Model(vec(post[0], RAILHEAD, post[1]), 97145 + i, atan2(post[3], post[2]))
        half = width * 0.5
        g.box((0, -0.584, 0), (width + 0.43, 0.681, 4.92), STONE if sea else WOOD)
        for k in (-1, 1):
            g.box((0, -0.427, k * 2.41), (width + 0.54, 0.295, 0.353), IRON)
            g.box((0, -0.234, k * 2.41), (width + 0.54, 0.127, 0.371), POWDER)
            # Thin railings below the windows, so the boiler and the
            # coaches can read clearly at one hundred and fifty metres.
            g.line(
                (-half - 0.31, 0.677, k * 2.42),
                (half + 0.31, 0.677, k * 2.42),
                0.045,
                IRON,
            )
            for x in np.linspace(-half, half, 8, endpoint=False):
                g.line((x, -0.27, k * 2.42), (x, 0.712, k * 2.42), 0.046, IRON)
        if sea:
            stone_span(g, half)
        else:
            trestle(g, half)
        w.add(g)
    if not sea:
        catwalk(w, leg, start, end)
    elif w.through:
        from timber import sea_walk

        sea_walk(w, leg)
    abutment(w, leg, end, sea)


def catwalk(w, leg, start, end):
    """An outside walkway, seen first under the locomotive, then close by.

    The two little oil lights bracket the second wooden shed.
    """
    for i, s in enumerate(np.arange(start, end, 6.0)):
        g = Model(vec(0, 0, 0), 174 + i)

        def at(x, y, z=5.397, s=s):
            return leg.at_rail(leg.start + s + x, y, z)

        g.line(at(0, -3.51, 1.721), at(0, -0.497), 0.161, BEAM)
        g.line(at(0, -0.487, 1.743), at(0, -0.487), 0.19, BEAM)
        for h, r, mat in (
            (-0.48, 0.193, WOOD),
            (0.31, 0.041, RED),
            (1.198, 0.072, RED),
            (1.269, 0.04, POWDER),
        ):
            g.line(at(-0.054, h), at(6.054, h), r, mat)
        g.face(
            (at(0, -0.291, 1.63), at(0, -0.291), at(6, -0.291), at(6, -0.291, 1.63)),
            POWDER,
        )
        g.line(at(0, -0.479), at(0, 1.26), 0.096, IRON)
        if i in (3, 9):
            g.line(at(0, 1.196), at(0, 1.321), 0.131, IRON)
            g.line(at(0, 1.268), at(0, 1.332), 0.171, BEAM)
            g.line(at(0, 1.317), at(0, 1.562), 0.107, GLASS, tone=0.528)
            for k in range(4):
                x, z = 0.107 * cos(k * pi / 2), 5.397 + 0.107 * sin(k * pi / 2)
                g.line(at(x, 1.31, z), at(x, 1.58, z), 0.017, IRON)
            g.line(at(0, 1.561), at(0, 1.676), 0.181, TEAL, 0.023)
            g.ball(at(0, 1.669), (0.092, 0.044, 0.094), POWDER)
        else:
            g.ball(at(0, 1.312), (0.136, 0.057, 0.107), POWDER)
        w.add(g)


def abutment(w, leg, end, sea):
    p = leg.chord(leg.start + end, 4.0)
    g = Model(vec(p[0], RAILHEAD, p[1]), 2307, atan2(p[3], p[2]))
    # A dressed wing wall retains the fill beneath the line. The distant
    # bank should have neither an unsupported span nor a triangular notch.
    g.box((0.8, -6.734, 0), (3.1, 12.095, 6.781), MORTAR)
    g.box((0.759, -0.683, 0), (3.263, 0.68, 7.204), STONE)
    for side in (-1, 1):
        for i in range(5):
            y = -2.1 - i * 1.69
            g.box((6.37, y, 3.27 * side), (13.831, 1.714, 0.737), MORTAR)
        g.box((6.11, -1.02, 3.27 * side), (14.74, 0.51, 0.99), STONE)
        g.box((6.14, -0.72, 3.27 * side), (14.71, 0.193, 1.001), POWDER)
        for x in (0.74, 6.67, 12.41):
            g.box((x, -5.941, 3.761 * side), (1.27, 10.463, 0.98), MORTAR)
            g.box((x, -0.661, 3.761 * side), (1.434, 0.62, 1.216), STONE)
            g.box((x, -0.272, 3.761 * side), (1.489, 0.211, 1.24), POWDER)
    # The B27 arch carries its own lamps. The B26 ramp light would pass
    # less than three metres from the glass, flaring in the doorway.
    if sea and not w.through:
        g.line((0.6, -0.167, -3.742), (0.6, 2.716, -3.742), 0.13, IRON)
        g.ball((0.6, 2.963, -3.742), (0.183, 0.321, 0.185), GOLD)
        g.line((0.6, 3.28, -3.742), (0.6, 3.63, -3.742), 0.378, TEAL, 0.01)
        w.pool(g.at((0.6, -0.454, -3.742)), 4.12, 0.928)
    w.add(g)


def stone_span(g, half):
    r = half - 1.42
    # Parabolic shoulders over a frost-grey stone arch. A lighter course
    # of individual voussoirs turns into the reveals underneath.
    for k in (-1, 1):
        g.box((k * (half - 0.623), -9.3, 0), (1.771, 8.73, 4.51), MORTAR)
        g.box((k * (half - 0.713), -5.947, 0), (2.256, 0.717, 4.738), STONE)
        g.box((k * (half - 0.795), -10.65, 0), (2.35, 1.83, 5.21), ROCK)
        g.box((k * (half - 0.873), -9.817, 0), (2.411, 0.26, 5.36), POWDER)

    def edge(a, extra):
        return (r + extra) * cos(a), -5.81 + (3.81 + extra) * sin(a)

    for j in range(19):
        a, b = pi * j / 19, pi * (j + 1) / 19
        x, y = edge(a, 0.0)
        u, v = edge(b, 0.0)
        X, Y = edge(a, 0.677)
        U, V = edge(b, 0.677)
        g.face(((x, y, -2.1), (x, y, 2.1), (u, v, 2.1), (u, v, -2.1)), ROCK)
        for k in (-1, 1):
            z = k * 2.10
            g.face(
                ((x, y, z), (x, -0.83, z), (u, -0.83, z), (u, v, z)),
                MORTAR,
                reverse=k < 0,
            )
            z = k * 2.17
            g.face(
                ((x, y, z), (X, Y, z), (U, V, z), (u, v, z)),
                STONE,
                0.19 + 0.76 * g.r.random(),
                reverse=k < 0,
            )
    # Copper drain spouts and a line of tiny amber running lights.
    g.box((half, -1.59, -2.26), (0.292, 1.73, 0.295), TEAL)
    g.ball((half, -2.24, -2.48), 0.136, GOLD)


def trestle(g, half):
    g.box((0, -1.281, 0), (2 * half + 0.52, 0.923, 4.336), BEAM)
    for k in (-1, 1):
        g.box((0, -1.476, k * 2.163), (2 * half + 0.464, 0.202, 0.291), WOOD)
        for s in (-1, 1):
            g.line(
                (-half, -1.16, k * 1.58),
                (-half + s * 0.883, -11.55, k * 2.51),
                0.262,
                BEAM,
            )
            g.line(
                (-s * (half - 0.329), -2.14, k * 1.19),
                (s * (half - 0.741), -9.26, k * 2.22),
                0.213,
                BEAM,
            )
        for level in (-2.239, -6.924):
            g.box(
                (0, level, k * (1.79 - 0.086 * level)),
                (2 * half + 0.46, 0.346, 0.403),
                WOOD,
            )
            g.box(
                (0, level + 0.216, k * (1.79 - 0.086 * level)),
                (2 * half + 0.46, 0.11, 0.41),
                POWDER,
            )
        g.box((-half, -9.2, k * 2.26), (2.83, 4.59, 2.832), MORTAR)
    g.line((-half, -1.86, 2.32), (-half, -1.86, -2.32), 0.31, WOOD)
    g.box((-half, -1.58, -2.35), (0.66, 0.54, 0.141), CREAM)
