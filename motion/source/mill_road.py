"""B33. The village behind the station, the river opening and the last firs.

All planting positions on this part of the line use metres from the starting
seat. B32 is left in its own coordinates so its clear patch behind Pip stays
where it was when the frost was animated.
"""

from math import cos, pi, sin
from random import Random

import numpy as np
import rana
from bank import vec
from departure import PLATFORM
from harbour import belfry, cottage
from miniatures import (
    BEAM,
    BERRY,
    BLUE,
    CREAM,
    IRON,
    OCHRE,
    POWDER,
    RED,
    ROCK,
    TEAL,
    WATER,
    WOOD,
    Model,
    berry_bush,
    crossing,
    ramp,
    site,
    spruce,
    tall_fir,
)
from window_seat import SPEED

CHURCH = (65.0, 86.0)
COTTAGES = (
    # Metres travelled, depth, yaw, size, colour and storeys.
    (-12.4, 58, -0.24, 0.96, OCHRE, 1),
    (7.8, 66, -0.51, 1.08, RED, 1),
    (32.6, 58, 0.36, 0.76, CREAM, 1),
    (47.7, 95, -0.17, 0.97, RED, 2),
    (39.8, 50, 0.43, 0.89, BLUE, 1),
    (51.5, 42, -0.38, 0.93, OCHRE, 1),
    (58.2, 70, -0.29, 0.75, TEAL, 1),
    (74.2, 46, 0.23, 1.05, RED, 1),
    (90.8, 56, -0.32, 0.92, CREAM, 1),
)
PLOTS = [(*CHURCH, 10.1), *((m, d, 7.2 * s) for m, d, _, s, _, _ in COTTAGES)]


def hillside(m, d):
    # A lane below the houses, with the church a little way up the hill.
    return -2.93 + ramp(d, 22, 102) * (4.7 + 0.76 * np.sin(0.097 * m))


def snow(x, z):
    t, d = crossing(x, z)
    m = (t - PLATFORM) * SPEED
    h = hillside(m, d)
    bumps = (
        0.46 * np.sin(m * 0.205 + 0.11 * z)
        + 0.41 * np.cos(z * 0.33 - 0.087 * m)
        + 0.138 * np.sin(m * 0.67 + 0.58 * z)
        + 0.051 * np.cos(x * 1.3 - 0.88 * z)
        + 0.028 * np.cos(x * 2.1 + 1.348 * z)
    )
    h += bumps * (0.23 + 0.51 * ramp(d, 9, 25) + 0.64 * ramp(d, 51, 79))
    h += 0.55 * np.exp(-(((d - 18.6) / 3.9) ** 2)) * (1 + 0.38 * np.sin(0.5 * m))
    bluff = lip(d)
    h -= 0.045 * np.maximum(m - bluff, 0) ** 2 + 0.023 * np.maximum(d - 111, 0) ** 2
    # Short rock shelves under the ice, with a thin cap on each step.
    rock = m + 0.311 * d + 0.61 * np.sin(0.37 * d)
    h += ramp(m - bluff, 2.5, 12.5) * (
        0.54 * np.tanh(2.4 * np.sin(1.42 * rock + 0.27 * np.cos(2.6 * d)))
        + 0.67 * np.sin(0.52 * m - 0.28 * d)
        + 0.43 * np.cos(0.914 * d + 0.27 * m)
        + 0.23 * np.sin(x * 1.1 + z * 1.59)
    )
    for a, b, r in PLOTS:
        edge = np.hypot(m - a, d - b - 3)
        h += (hillside(a, b) - h) * ramp(edge, r + 4.2, r)
    # The far end of the shot is another low, wooded point. Keep the
    # channel of open water between it and the landing across the river.
    tail = (
        -3.01
        - 0.225 * np.maximum(0, d - 17)
        - 0.014 * np.maximum(0, 45.8 - t) ** 2 * SPEED**2
        + (0.24 + 0.41 * ramp(d, 9, 26)) * bumps
    )
    land = np.maximum(rana.bank(x, z), np.maximum(h, tail))
    # Leave a continuous cut along the railway. At the very nearest row
    # the snow must reach below the sill even on the two high river bends.
    grade = -3.23 + 0.062 * np.sin(x * 0.44 + z * 0.39)
    return grade + ramp(d, 7, 18) * (land - grade)


def lip(d):
    return 104 - 0.28 * (d - 30) + 2.3 * np.sin(0.22 * d) + 1.17 * np.cos(0.39 * d)


def foot(m, depth):
    p = site(PLATFORM + m / SPEED, depth)
    p[1] = snow(p[0], p[2])
    return p


def sledge(w):
    """A child's low wooden sledge left by the gate, one last parcel aboard."""
    g = Model(foot(71.65, 24.9), 10367, 0.37)
    for s in (-1, 1):
        z = s * 0.425
        p = vec(-1.11, 0.028, z)
        q = vec(0.92, 0.028, z)
        g.line(p, q, 0.071, RED)
        g.line(p - (0, 0.063, 0), q - (0, 0.063, 0), 0.024, IRON)
        for a in np.linspace(0, 0.85 * pi, 15)[1:]:
            tip = vec(0.92 + 0.31 * sin(a), 0.338 - 0.31 * cos(a), z)
            g.line(q, tip, 0.067, RED)
            q = tip
        g.ball(q, 0.08, BERRY)
        for x in (-0.78, 0.63):
            g.line((x, 0.041, z), (x - 0.067, 0.454, z), 0.075, RED)
            g.ball((x - 0.06, 0.4, z + s * 0.054), 0.036, OCHRE)
    for i in range(5):
        g.box((-0.092, 0.46, (i - 2) * 0.218), (1.962, 0.091, 0.203), BEAM)
    for x, h, width, box, ribbon in (
        (-0.445, 0.58, 0.87, OCHRE, BERRY),
        (0.34, 0.41, 0.64, RED, CREAM),
    ):
        y = 0.504 + h / 2
        g.box((x, y, 0), (width, h, 0.73), box)
        g.box((x, y, 0), (0.086, h + 0.017, 0.751), ribbon)
        g.box((x, y, 0), (width + 0.018, 0.071, 0.766), ribbon)
        top = vec(x, y + h / 2, -0.07)
        for s in (-1, 1):
            q = top
            for a in np.linspace(0, 2 * pi, 12)[1:]:
                tip = (
                    top
                    + vec(s * 0.1, 0.057, 0) * (1 - cos(a))
                    + vec(0, 0.048, 0) * sin(a)
                )
                g.line(q, tip, 0.026, ribbon)
                q = tip
    w.add(g)


def embankment(w):
    """Small outcrops of rock between the snowy folds of the bluff."""
    from snowscape import settle_stones

    u = Random(73951).uniform
    rocks = []
    for i in range(113):
        d = u(26, 87)
        m = lip(d) + u(6, 16)
        p = foot(m, d)
        if p[1] < WATER - 0.32 or p[1] > -2.88:
            continue
        if i % 6 == 0 and p[1] > WATER + 1:
            h = u(2.35, 5.32)
            spruce(w, p, h, h * u(0.16, 0.23), i + 6613, 0.92, 1)
        elif p[1] < WATER + 3.7:
            g = Model(p, i + 52)
            scale = u(0.58, 1.51)
            for j in range(4):
                x = u(-0.85, 0.85) * scale if j else 0
                r = scale * (u(0.32, 0.71) if j else 1)
                g.ball((x, -0.37 * r, 0), (r, 0.61 * r, 1.36 * r), ROCK)
                g.ball((x, 0.11 * r, 0), (0.93 * r, 0.29 * r, 1.34 * r), POWDER)
            w.add(g)
            rocks.append(w.tiles[-1])
    settle_stones(w, rocks)


def village(w):
    belfry(w, foot(*CHURCH), -0.28, hands=(-0.12, 2.085))
    for j, (m, d, angle, scale, paint, floors) in enumerate(COTTAGES):
        cottage(
            w,
            foot(m, d),
            6657 + j,
            angle,
            scale,
            paint,
            floors,
            festive=j in (1, 7),
            smoke=j in (3, 4, 7),
        )
    # The posts follow the changing height of the snow. Leave a gap on
    # the way up to the church, and a gate in front of the little red house.
    for a, b, n in ((40, 58, 7), (63, 71, 3), (75, 97, 8)):
        g = Model(foot(a, 27), 34079 + a)
        prev = None
        for m in np.linspace(a, b, n + 1):
            p = foot(m, 27 + 0.67 * cos(0.133 * m)) - g.origin
            h = g.r.uniform(1.26, 1.41)
            g.line(p - vec(0, 0.6, 0), p + vec(0, h, 0), 0.106, WOOD, 0.091)
            g.ball(p + vec(0, h, 0), (0.156, 0.124, 0.164), POWDER)
            if prev is not None:
                for level in (0.45, 1.08):
                    u = vec(0, level, -0.09)
                    g.line(prev + u, p + u, 0.09, WOOD)
                    g.line(
                        prev + u + (0, 0.085, 0), p + u + (0, 0.085, 0), 0.064, POWDER
                    )
            prev = p
        w.add(g)


def forest(w):
    rng = Random(75432)
    u = rng.uniform
    for i in range(280):
        m, d = u(-47, 99), u(31, 113)
        if m > 80 - 0.26 * (d - 71) and d > 75:
            continue
        if any(
            np.hypot(m - a, d - b - 3) < r + 1.95 or (abs(m - a) < 0.87 * r and d < b)
            for a, b, r in PLOTS
        ):
            continue
        h = u(5.1, 13.7) * (0.76 + 0.32 * sin(0.37 * m) ** 2)
        p = foot(m, d)
        # Leave a little evening sky around the station chimney.
        if abs(m + 0.067 * d) < 0.23 * d:
            h = min(h, 0.117 * d - p[1])
        if p[1] > WATER + 1:
            spruce(w, p, h, h * u(0.154, 0.217), 37009 + i, u(0.52, 0.93), 0)
    # Open the view between groups. No full-height tree is close to the glass.
    for i, (m, d, h) in enumerate(
        (
            (40.01, 33, 9.1),
            (43.08, 31, 6.35),
            (57.7, 35, 7.5),
            (81.33, 34.9, 8.03),
            (84.7, 36.6, 10.4),
            (97.9, 32.4, 9.3),
            (101.45, 34.68, 5.85),
            (106.2, 38.2, 10.77),
            (111.37, 31.9, 8.8),
            (416.6, 32.2, 6.87),
            (424.45, 33.9, 9.68),
            (428.1, 36, 7.2),
            (436.3, 31, 11.18),
            (442.9, 37.91, 8.3),
            (451.2, 35.8, 10.1),
        )
    ):
        tall_fir(w, foot(m, d), h, h * u(0.172, 0.225), 8013 + i, 0.83)
    for i, (m, d) in enumerate(
        ((45, 26), (63.8, 29.7), (79.8, 25), (94.5, 25.9), (104, 27))
    ):
        berry_bush(w, foot(m, d), u(1.02, 1.56), 1237 + i)
    spruce(w, foot(67.4, 44), 6.87, 1.7, 27651, 0.87, 2, festive=True)
    # Carry on the same distant woodland beyond both ends of the B32 set.
    for i in range(262):
        t = u(-48, -22) if i < 101 else u(53, 71)
        d = rana.waterline(t) + u(5, 52)
        p = rana.foot(t, d)
        h = u(5.64, 15.2)
        spruce(w, p, h, u(0.168, 0.25) * h, 8662 + i, u(0.49, 0.91), 0)


def design():
    w = rana.design(surface=snow, limits=(-58, 76))
    village(w)
    sledge(w)
    forest(w)
    embankment(w)
    return w
