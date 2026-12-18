"""Miniatures at the water's edge, built for the view from the right window."""

from math import cos, pi, sin

import numpy as np
from bank import vec
from harbour import beacon, boat, quay, star, window
from miniatures import (
    BEAM,
    CREAM,
    GOLD,
    IRON,
    JADE,
    LAMP,
    POWDER,
    RED,
    RUBY,
    SHADOW,
    SNOWCAP,
    TEAL,
    WATER,
    WOOD,
    Model,
    crossing,
    ramp,
)
from nervatnet import (
    coast,
    fishing_village,
    landing,
    point,
    site,
    skerries,
    walkway,
    woods,
)
from snowscape import Field, birch, edge, home, lamp_post, region, stand, tree
from stations import shelter


def ketch(w, *, anchor=None, yaw=None):
    """A varnished hull with two stepped masts, stowed sails and an anchor buoy."""
    p = w.site(104.1, 83, WATER) if anchor is None else anchor
    g = Model(p, 2481, w.facing(104.1, -0.229) if yaw is None else yaw)

    def hull(s, a, v):
        width = 2.69 * (1.0 - a**4) * (0.94 + 0.14 * a) * (0.7 + 0.3 * v)
        return vec(
            a * 10.51 * (0.89 + 0.11 * v),
            -1.04 + 3.36 * v + 0.63 * a**4 - 0.22 * a,
            s * width,
        )

    for side in (-1, 1):
        for a in np.arange(-1.0, 0.999, 0.05):
            b = a + 0.05
            for k in range(12):
                v = k / 12
                y = v + 1 / 12
                mat = RED if k < 5 else CREAM if k in [6, 11] else TEAL
                g.face(
                    [
                        hull(side, a, v),
                        hull(side, b, v),
                        hull(side, b, y),
                        hull(side, a, y),
                    ],
                    mat,
                    0.63 - 0.08 * (k % 2),
                    side < 0,
                )
                if k >= 4:
                    g.line(hull(side, a, v), hull(side, b, v), 0.018, WOOD)
            g.line(hull(side, a, 1), hull(side, b, 1), 0.117, BEAM)
            up = vec(0, 0.76, 0)
            if round(a * 20) % 2 == 0:
                g.line(hull(side, a, 1), hull(side, a, 1) + up, 0.041, IRON)
            g.line(hull(side, a, 1) + up, hull(side, b, 1) + up, 0.046, CREAM)
        for x in [-6.7, -5.25, -3.8, 2.0, 5.35]:
            a = hull(side, x / 10.51, 0.76)
            g.ball(a, (0.362, 0.362, 0.141), IRON)
            g.ball(a + vec(0, 0, side * 0.099), (0.257, 0.257, 0.093), GOLD)
    g.box((0, 2.06, 0), (16.7, 0.17, 4.01), BEAM)
    g.box((1.76, 3.12, 0), (5.4, 2.19, 3.31), RED)
    for x in [-0.182, 1.13, 2.44, 3.75]:
        window(g, x, 3.41, -1.67, 0.88, 1.12)
    g.box((1.76, 4.27, 0), (5.97, 0.24, 3.86), BEAM)
    g.box((1.76, 4.47, 0), (6, 0.21, 3.86), SNOWCAP)
    g.line((-13.02, 4.28, 0), (-8.23, 2.27, 0), 0.092, BEAM, 0.186)
    for x, h, reach in [(-3.03, 21.67, 8.2), (5.62, 14.41, 5.63)]:
        g.line((x, 1.93, 0), (x + 0.3, h, 0), 0.207, BEAM, 0.091)
        g.line((x - 2.34, h * 0.716, 0), (x + 2.57, h * 0.716, 0), 0.113, WOOD)
        for z in [-2.27, 2.27]:
            for dx in [1.32, 2.61]:
                g.line((x - dx * 0.62, 2.41, z), (x + 0.3, h - 0.21, 0), 0.028, IRON)
        g.line((x, 5.26, 0), (x + reach, 5.63, 0), 0.126, BEAM, 0.091)
        # The boom carries a loosely folded sail, bound in eight places.
        for k in range(8):
            xx = x + reach * (k + 0.5) / 8
            y = 5.57 + 0.39 * k / 8
            g.ball((xx, y, 0), (0.635 * reach / 8, 0.314, 0.46), CREAM)
            g.line(
                (xx - 0.38, y + 0.31, -0.11), (xx - 0.27, y - 0.27, -0.33), 0.054, WOOD
            )
        g.line((x + reach, 5.62, 0), (x + 0.3, h - 1.67, 0), 0.032, IRON)
        g.line((x + 0.3, h - 0.44, 0), (x + 2.74, h - 0.8, -0.42), 0.386, RED, 0.023)
        star(g, (x + 0.3, h + 0.51, 0), 1.04 if x < 0 else 0.67)
    for a, b, n in [
        ((-12.99, 4.28, 0), (-2.73, 21.04, 0), 21),
        ((-2.73, 21.04, 0), (5.92, 13.91, 0), 15),
        ((5.92, 13.91, 0), (10.39, 3.38, 0), 13),
    ]:
        g.garland(a, b, n, 0.92, 0.104, (GOLD, GOLD, RUBY, GOLD, JADE, GOLD))
    g.garland((-9.83, 3.53, -1.66), (9.64, 3.28, -2.38), 30, 0.687, 0.079)
    for k in range(20):
        a = 2 * pi * k / 20
        g.ball(
            (3.74 + 0.712 * cos(a), 2.71 + 0.712 * sin(a), -2.837),
            0.172,
            RED if k % 5 > 1 else CREAM,
        )
    g.line((-10.42, 3.21, 0), (-17.64, 0.21, 0.0), 0.041, IRON)
    g.ball((-17.64, 0.26, 0), (0.71, 0.84, 0.71), RED)
    g.line((-17.64, 0.65, 0), (-17.64, 2.18, 0), 0.082, SHADOW)
    g.ball((-17.64, 2.23, 0), 0.15, LAMP)
    w.add(g)


def lake(w):
    """Keep the B24 meadow and cut a second opening in the bank."""

    def shore(x, z):
        t, d = crossing(x, z)
        original = coast(x, z)
        low = (
            -1.5
            - 0.478 * d
            + 0.52 * np.sin(t * 0.88 + 0.17 * d)
            + 0.38 * np.cos(x * 0.73 - z * 0.61)
        )
        low += 0.17 * np.cos(x * 1.23 + z * 0.73)
        k = ramp(t, 92.8, 98.4) * (1.0 - ramp(t, 109.2, 113.0))
        return original + k * (low - original)

    def bank(t, d):
        x, _, z = site(t, d)
        return vec(x, shore(x, z), z)

    w.landscape(shore, -10, 126, 168)
    point(w, bank)
    skerries(w)
    woods(w, bank)
    for build in (walkway, fishing_village, landing, ketch):
        build(w)


def shelf(t, d, x, z, rx, rz, top):
    """Irregular oval islets and shallows. The water cuts the lower slope."""
    a = (t - x) / rx
    b = (d - z) / rz
    r = (
        np.hypot(a, b)
        + 0.064 * np.sin(0.38 * d + 0.43 * t)
        + 0.037 * np.sin(0.22 * d - 1.08 * t)
    )
    return (top + 19) * (1.0 - ramp(r, 0.31, 1.36))


def tide(t, d):
    # A crag frames the emergence from each end of the snow gallery.
    inlet = region(t, 327, 343, 3.9) * ramp(128.0 - d, -6, 55)
    # A snowy point carries the path, lamp and silver birch down from the
    # waiting room. Let the water curl round it on the side facing the boat.
    point = 3.54 * np.exp(-(((d - 41.2) / 15.0) ** 2))
    bank = region(t, 368.1 - point, 380.1, 5.45) * (1.0 - ramp(d, 57.0, 79.0))
    tail = region(t, 391, 410, 5.49) * (1.0 - ramp(d, 46.0, 139.0))
    y = -19.0 + np.maximum.reduce(
        np.broadcast_arrays(
            12.18 * inlet,
            9.23 * bank,
            13.0 * tail,
            shelf(t, d, 360.76, 114, 6.63, 38.4, -9.23),
            shelf(t, d, 356.16, 87, 1.5, 7.1, -10.61),
            shelf(t, d, 365.22, 112, 4.11, 18.17, -10.72),
            shelf(t, d, 383.42, 128, 5.741, 20.51, -9.3),
            shelf(t, d, 389.61, 91, 2.561, 15.71, -10.1),
        )
    )
    y += 0.33 * np.sin(0.224 * d + 0.641 * t) + 0.61 * np.sin(0.66 * t - 0.146 * d)
    return y


def inlet(w):
    pads = [
        (375, 54.2, 26.9, 11.0, -8.6),
        (359.16, 112.3, 9.0, 9.0, -10.19),
        (362.7, 105, 8.8, 8.54, -10.94),
        (383.2, 124.21, 9.25, 9.0, -10.53),
    ]
    Field(w, tide, pads).build(margin=14, step=0.344)
    home(w, 359.16, 108.61, 30311, -0.21, 1.33, RED, 2, True)
    home(w, 362.7, 101.16, 30312, 0.39, 1.16, CREAM, 1, False)
    home(w, 383.2, 120.21, 30314, 0.46, 1.26, TEAL, 1, False)
    shelter(w)
    lamp_post(w, 368.58, 40.7, 0.94, 1.066)
    for i, (t, d, h) in enumerate(
        [
            (342.39, 35.0, 9.47),
            (343.728, 33.0, 7.54),
            (344.13, 41.0, 10.77),
            (356.213, 87.0, 8.431),
            (357.123, 114.0, 12.01),
            (360.81, 107.0, 11.24),
            (361.213, 127, 14.21),
            (364.27, 112.0, 8.91),
            (364.82, 118, 10.4),
            (367.64, 46.0, 10.826),
            (369.212, 37.0, 7.48),
            (370.11, 59.41, 12.59),
            (379.5, 52.6, 8.9),
            (380.19, 46.0, 6.57),
            (381.22, 127.0, 11.517),
            (385.1, 125.0, 8.6),
            (390.57, 90.0, 9.47),
            (392.22, 45.0, 11.38),
            (393.61, 37.0, 10.411),
            (395.21, 34.0, 7.251),
            (396.09, 31.0, 11.472),
        ]
    ):
        tree(w, t, d, h, 5316 + i, 3 if d < 39 else 2 if d < 62 else 1)
    stand(w, 861, 334, 346, 38, 104, 37)
    stand(w, 862, 353, 366, 104, 132, 39)
    stand(w, 863, 380, 387, 123, 143, 17)
    stand(w, 864, 391, 403, 39, 96, 54)
    birch(w, 366.97, 42.0, 9.65, 8871)
    birch(w, 391.829, 52.0, 9.3, 8872)
    edge(w, 532, 333, 400, 28, 47, 88)
    # A smaller, bare fishing boat sits in the lee of the red house.
    x, _, z = w.site(360.61, 78.9, WATER)
    boat(w, x, z, w.facing(360.61, 0.284), 1.106, 73749, TEAL)
    # A narrow path to the waiting room follows the curve of the coast.
    g = Model(vec(0, 0, 0), 8412)
    last = None
    for i, t in enumerate(np.linspace(366.63, 379.913, 52)):
        p = w.stand(t, 35.49 + 0.694 * sin(t * 0.88))
        if p[1] < WATER + 0.81 or 374.32 < t < 375.51:
            last = None
            continue
        g.line(p - vec(0, 0.34, 0), p + vec(0, 0.897, 0), 0.122, BEAM)
        g.ball(p + vec(0, 0.91, 0), (0.162, 0.117, 0.154), POWDER)
        if i and last is not None:
            g.line(last + vec(0, 0.744, 0), p + vec(0, 0.744, 0), 0.064, WOOD)
        last = p
    w.add(g)


def reach(t, d):
    rise = region(t, 391, 406, 4.7) * (1.0 - ramp(d, 64, 116))
    hill = region(t, 440.61, 460, 6.41) * ramp(167 - d, 16, 76)
    y = -19.0 + np.maximum.reduce(
        np.broadcast_arrays(
            12.52 * rise,
            13.68 * hill,
            shelf(t, d, 414.73, 134, 2.812, 27, -10.21),
            shelf(t, d, 420.21, 105.93, 5.09, 26.8, -10.6),
            shelf(t, d, 425.21, 110.91, 4.31, 29.49, -10.11),
            shelf(t, d, 430.72, 131.0, 2.61, 17.3, -11.22),
            shelf(t, d, 436.29, 75.13, 2.241, 13.3, -11.33),
        )
    )
    y += 0.27 * np.sin(0.173 * d + 0.77 * t) + 0.427 * np.sin(0.39 * t - 0.113 * d)
    return y


def headland(w):
    curve = hasattr(w, "bend")
    pads = [(421.0, 101.21, 5.69, 5.91, -10.137), (424.71, 107.38, 9.62, 9.146, -10.67)]
    Field(w, reach, pads).build(margin=15, step=0.321)
    beacon(w, w.stand(421, 101.21))
    home(w, 424.71, 102.61, 14419, 0.419, 1.33, RED, 1, True, True, 0.988)
    w.pool(w.stand(421.0, 99.0) + vec(0, 1.0, 0), 8.0, 0.656)
    p = w.site(421.81, 81.0, WATER)
    quay(w, p, w.facing(421.81, 0.03), 34.61)
    # A rope ladder from lantern gallery to door, the inside of a round rail.
    g = Model(w.stand(421, 101.21), 301)
    for i in range(20):
        y = 2.718 + i * 0.552
        r = 2.831 - (y - 2.8) * 0.076
        for s in [-1, 1]:
            a = vec(
                (r + 0.214) * cos(0.74) + s * 0.347 * sin(0.74),
                y,
                -(r + 0.214) * sin(0.74) + s * 0.347 * cos(0.74),
            )
            b = a - vec(0.042, 0.0, -0.042) + vec(0, 0.552, 0)
            g.line(a, b, 0.041, IRON)
            if s < 0:
                prev = a
        g.line(prev, a, 0.034, IRON)
    g.ball((0, 21.94, 0), 0.174, RUBY)
    w.add(g)
    stand(w, 930, 393, 409, 42, 103, 57)
    stand(w, 931, 410, 435, 109, 145, 58, 3.0, 10.3)
    if not curve:
        stand(w, 932, 437, 461, 39, 139, 83)
    for i, (t, d, h) in enumerate(
        [
            (405.17, 29.0, 10.35),
            (406.61, 35.0, 8.62),
            (407.48, 41.0, 6.41),
            (414.63, 136.0, 10.48),
            (415.37, 133.0, 8.77),
            (418.27, 111.0, 6.48),
            (422.72, 116.0, 9.13),
            (426.29, 111.0, 10.7),
            (427.0, 103.91, 7.63),
            (430.72, 131.0, 5.192),
            (436.58, 75.13, 5.46),
            (439.76, 46.0, 9.51),
            (441.18, 33.0, 7.82),
            (442.43, 41.0, 10.4),
            (445.11, 33.0, 8.1),
            (446.31, 37.0, 13.04),
        ]
    ):
        if not curve or t < 436:
            tree(w, t, d, h, 85116 + i, 3 if d < 39 else 2 if d < 62 else 1)
    if not curve:
        birch(w, 443.827, 48.76, 12.47, 35017)
    edge(w, 3602, 400, 432 if curve else 450, 27, 53, 54)
    edge(w, 3603, 416, 428, 91, 115, 46)
