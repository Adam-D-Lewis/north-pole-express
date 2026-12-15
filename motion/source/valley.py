"""A quiet stretch between the fox's clearing and the last river crossing."""

from math import cos, pi, sin

import fox
import numpy as np
from bank import vec
from harbour import star, window, wreath
from joinery import COPPER, VERDIGRIS
from miniatures import (
    BEAM,
    BLUE,
    BRICK,
    CREAM,
    IRON,
    MORTAR,
    OCHRE,
    POWDER,
    RED,
    ROCK,
    SHADOW,
    STONE,
    TEAL,
    WATER,
    WOOD,
    Model,
    ramp,
)
from snowscape import (
    Field,
    bell,
    birch,
    edge,
    fence,
    home,
    lamp_post,
    meadow,
    rear_trees,
    region,
    stand,
    tree,
)
from stations import gable


def observatory(w):
    """An old brass refractor through a slit in a ribbed, weathered copper dome."""
    p = w.stand(530, 94)
    yaw = w.facing(530, -0.273)
    g = Model(p, 63788, yaw)
    for i in range(16):
        a = pi * i / 8
        side = Model(g.at((6.84 * sin(a), 0, -6.84 * cos(a))), 6412 + i, yaw + a)
        side.box((0, 3.97, 0), (2.839, 8.58, 0.437), BRICK)
        for y, mat in [(1.129, STONE), (5.773, CREAM), (7.318, BEAM)]:
            side.box((0, y, -0.22), (2.869, 0.241, 0.37), mat)
        side.box((-1.324, 3.51, -0.271), (0.259, 7.507, 0.357), CREAM)
        if i % 2 or i not in (0, 4, 8, 12):
            window(side, 0, 3.561, -0.189, 1.376, 2.806, lit=i % 3 != 1)
        elif not i:
            side.box((0, 2.277, -0.351), (2.138, 4.686, 0.236), BEAM)
            side.box((0, 2.16, -0.473), (1.764, 4.37, 0.259), TEAL)
            wreath(side, 0, 2.85, -0.741, 0.623)
            side.ball((0.621, 1.701, -0.672), 0.111, COPPER)
            star(side, (0.0, 6.592, -0.497), 0.578)
        w.add(side)
    # A real gallery with spaced uprights. Two rings of cut stones carry the track.
    for h, y, r, m in [
        (-0.92, 1.04, 7.254, MORTAR),
        (7.791, 8.24, 8.44, IRON),
        (8.263, 8.527, 8.439, POWDER),
        (8.397, 8.97, 6.81, COPPER),
    ]:
        for i in range(48):
            a = 2 * pi * i / 48
            b = 2 * pi * (i + 1) / 48
            p1, p2 = [vec(r * cos(v), h, r * sin(v)) for v in (a, b)]
            inc = vec(0, y - h, 0)
            g.face((p1, p1 + inc, p2 + inc, p2), m)
            g.face((p1 + inc, vec(0, y, 0), p2 + inc), m)
            if y == 8.527:
                g.line(p1, p1 + vec(0, 1.718, 0), 0.062, IRON)
                g.line(p1 + vec(0, 1.609, 0), p2 + vec(0, 1.609, 0), 0.072, COPPER)
                g.ball(p1 + vec(0, 1.741, 0), 0.106, POWDER)
    # A meridian runs all the way from the track, over the pole and back.
    # The gap between the sliding panels is cut away, even on the far side.
    center = vec(0, 8.971, 0)

    def leaf(a, b, r=6.972):
        return center + vec(cos(a) * cos(b), sin(a) * cos(b), sin(b)) * r

    for s in (-1, 1):
        for i in range(24):
            a = pi * i / 24
            b = pi * (i + 1) / 24
            for j in range(13):
                u = (0.183 + j * (pi / 2 - 0.183) / 13) * s
                v = (0.183 + (j + 1) * (pi / 2 - 0.183) / 13) * s
                # Finish with triangles at the pole. A collapsed quad there
                # would interpolate a zero normal into the highlight pass.
                panel = [leaf(a, u), leaf(b, u), leaf(b, v)]
                if j < 12:
                    panel.append(leaf(a, v))
                g.face(panel, VERDIGRIS, reverse=s < 0)
                if i % 2 == 0:
                    g.line(leaf(a, u), leaf(a, v), 0.046, COPPER)
            g.line(leaf(a, 0.183 * s), leaf(b, 0.183 * s), 0.148, COPPER)
            g.line(leaf(a, 0.233 * s), leaf(b, 0.233 * s), 0.08, IRON)
            g.face(
                (
                    leaf(a, 0.183 * s),
                    leaf(b, 0.183 * s),
                    leaf(b, 0.183 * s, 6.51),
                    leaf(a, 0.183 * s, 6.51),
                ),
                IRON,
            )
        g.ball(leaf(0.0, 0.4 * s), (0.861, 0.111, 0.412), POWDER)
    # Keep the opening dark behind the tube.
    g.line(center - vec(0, 0.3, 0), center + vec(0, 0.138, 0), 6.874, SHADOW)
    g.line(center, center + vec(0, 1.14, 0), 1.14, BEAM)
    axis = vec(cos(0.646), sin(0.646), 0)
    for a, b, r, m in [
        (0, 7.61, 0.742, IRON),
        (5.62, 9.33, 0.863, COPPER),
        (8.44, 12.3, 0.779, BEAM),
        (9.642, 12.05, 0.919, COPPER),
        (12.0, 13.28, 1.149, BLUE),
    ]:
        g.line(center + axis * a, center + axis * b, r, m)
    for x, r in [
        (7.91, 1.03),
        (8.434, 0.991),
        (9.42, 1.064),
        (11.938, 1.211),
        (13.19, 1.234),
    ]:
        g.line(center + axis * x, center + axis * (x + 0.189), r, CREAM)
    for i in range(44):
        a = (i / 44 - 0.5) * pi
        g.ball((8.32 * sin(a), 8.406, -8.32 * cos(a)), (0.47, 0.212, 0.444), POWDER)
    g.ball(center + axis * 13.33, (0.586, 0.782, 1.022), BLUE)
    for j in range(4):
        g.box((0, 0.891 - j * 0.255, -7.411 - j * 0.548), (3.27, 0.3, 0.612), STONE)
        g.box((0, 1.044 - j * 0.255, -7.411 - j * 0.548), (3.27, 0.061, 0.613), POWDER)
    w.pool(g.at((0, 1.01, -8.517)), 5.678, 0.983)
    w.add(g)


def highland(t, d):
    hills = meadow(t, d)
    h = region(t, 441.0, 475.0, 14.0) * 0.857 + region(t, 476.0, 503.0, 6.0) * 0.67
    hills += h * ramp(d, 52.0, 147.0) * (18.31 + 4.12 * np.cos(0.236 * t + 0.139 * d))
    hills += region(t, 505.0, 517.0, 9.0) * 2.03 * np.sin(0.15 * d + 0.334 * t)
    hills += (
        region(t, 521, 541, 8)
        * bell((d - 98.0) / 31.0)
        * (5.67 + 0.618 * np.sin(0.52 * t - 0.2 * d))
    )
    return hills


class Drift(Field):
    def __init__(self, *args, depth=fox.DEPTH, **kwargs):
        super().__init__(*args, **kwargs)
        self.depth = depth

    def __call__(self, t, d):
        y = super().__call__(t, d)
        x = (t - fox.WHEN) * 5.81
        z = d - self.depth
        r = np.hypot(x - 0.287 * z, 1.48 * z) + 0.47 * np.sin(0.41 * x + 0.635 * z)
        # A hollow in a single soft, oblique drift, with a shallow edge
        # of pushed-up snow just above the curled tail.
        soft = 1.0 - ramp(r, 3.91, 19.88)
        drift = (
            fox.FLOOR
            + 0.073 * np.sin(x + 0.49 * z) * np.sin(0.626 * z)
            + 0.018 * np.sin(x * 2.3)
        )
        drift += 0.18 * bell((r - 4.37) / 1.3)
        return y + soft * (drift - y)


def clearing(w, depth=fox.DEPTH):
    pads = [(530, 94, 10.91, 12.0, -0.93), (534.89, 99.84, 8.1, 8.86, -1.15)]
    Drift(w, highland, pads, depth=depth).build(step=0.371)
    rear_trees(w, 7262, 440, 497, 147, 457)
    rear_trees(w, 7263, 518, 562, 149, 347)
    stand(w, 881, 439, 479, 51, 129, 142, 8.1, 15.7)
    stand(w, 882, 477, 502, 62.0, 137.0, 119, 5.2, 15.9)
    stand(w, 883, 498, 520, 68.0, 139.0, 56, 4.1, 9.4, lambda t, d: 504 < t < 517)
    stand(
        w,
        884,
        518,
        565,
        52.0,
        141.0,
        156,
        6.3,
        13.71,
        lambda t, d: 524 < t < 538 and d < 109,
    )
    edge(w, 7616, 447, 485, 25.0, 48.0, 87)
    edge(w, 7617, 495, 554, 22.0, 45.0, 53)
    edge(w, 7618, 447, 493 if depth == fox.DEPTH else 485, 42.0, 96.0, 58)
    for i, (t, d, h) in enumerate(
        [
            (449.49, 36.0, 9.7),
            (451.12, 43.0, 11.83),
            (453.56, 34.0, 11.33),
            (455.21, 32.0, 6.6),
            (457.91, 49.0, 13.11),
            (459.53, 32.0, 10.4),
            (463.81, 42.0, 8.91),
            (465.42, 45.0, 11.62),
            (470.79, 39.0, 9.08),
            (471.82, 33.0, 7.3),
            (475.61, 42.0, 11.56),
            (479.15, 31.0, 8.67),
            (480.08, 36.0, 9.63),
            (483.62, 44.0, 13.42),
            (484.67, 48.0, 10.71),
            (486.6, 47.0, 11.63),
            (487.79, 47.0, 9.93),
            (488.47, 49.0, 6.33),
            (491.612, 52.0, 9.39),
            (492.49, 54.0, 7.23),
            (494.64, 42.0, 12.39),
            (495.84, 33.0, 8.72),
            (497.55, 42.0, 10.75),
            (502.13, 37.0, 7.69),
            (505.72, 67.0, 8.61),
            (516.53, 66.0, 9.61),
            (519.65, 43.0, 11.44),
            (521.62, 38.0, 8.31),
            (523.61, 54.0, 10.98),
            (525.26, 58.0, 6.23),
            (527.41, 85.0, 9.87),
            (531.86, 72.0, 5.61),
            (537.4, 61.0, 10.78),
            (540.06, 37.0, 11.69),
            (543.75, 34.0, 9.24),
            (545.21, 44.0, 12.71),
            (549.0, 36.0, 7.88),
        ]
    ):
        tree(w, t, d, h, 71567 + i, 3 if d < 38 else 2)
    for i, t in enumerate(
        [
            452.221,
            459.31,
            460.92,
            462.58,
            463.219,
            467.614,
            468.01,
            468.74,
            469.38,
            474.17,
            477.06,
            482.536,
            487.41,
            493.71,
            500.4,
            503.3,
            518.77,
            524.41,
            536.419,
            538.778,
            547.71,
            548.21,
        ]
    ):
        birch(
            w, t, 41.37 + 3.31 * sin(t * 6.0), 10.51 + 2.63 * sin(t * 1.119), 18069 + i
        )
    if depth == fox.DEPTH:
        edge(w, 17622, 488.0, 491.0, 50.0, 56.0, 8)
    fence(w, 458.0, 471.69, 48.0, 52.0, 6614)
    fence(w, 522.0, 528.56, 36.0, 56.0, 6615)
    observatory(w)
    home(w, 534.89, 96.81, 63451, 0.23, 1.13, RED, 1, False, True, 1.176)
    for i, (t, d) in enumerate(
        [(520.3, 42.0), (524.2, 53.0), (527.63, 67.0), (533.11, 79.0), (536.21, 73.0)]
    ):
        lamp_post(w, t, d, 0.89, 0.726, seed=4681 + i)


def watermill(w):
    """A timber mill, axle, two iron-bound rims and 24 hand-cut paddles."""
    w.axle = w.site(571.0, 78.0, WATER + 3.85)
    p = w.axle + vec(0, -2.681, 3.45)
    g = Model(p, 11071)
    g.box((0, -0.58, 5.86), (15.336, 3.84, 12.8), MORTAR)
    for x in np.linspace(-7.32, 7.32, 29):
        g.box((x, 0.364, -0.518), (0.469, 2.792, 0.34), ROCK)
    g.prism(
        [(-7.32, 0.612), (7.32, 0.612), (7.32, 10.1), (0, 17.12), (-7.32, 10.1)],
        0,
        12.73,
        BEAM,
    )
    for x in np.arange(-7.14, 7.27, 0.33):
        h = 17.12 - abs(x) * 0.96
        g.box((x, (h + 0.72) / 2, -0.041), (0.309, h - 0.72, 0.151), OCHRE)
    for s in [-1, 1]:
        for z in (0.0, 12.61):
            g.box((s * 7.32, 5.36, z), (0.367, 9.48, 0.367), SHADOW)
        for j, z in enumerate(np.linspace(0.22, 12.38, 37)):
            g.box((s * 7.341, 5.39, z), (0.132, 9.27, 0.31), OCHRE)
        for x in (2.933, 6.912):
            g.box((s * x, 5.36, -0.196), (0.198, 9.611, 0.185), BEAM)
        for y in (4.37, 8.22):
            window(g, s * 5.31, y, -0.184, 1.926, 2.116)
            for z in (2.43, 6.21, 10.1):
                if s > 0:
                    window(g, 7.39, y, z, 1.977, 2.002, side=True)
        for y in (1.55, 6.02, 9.619):
            g.box((s * 7.419, y, 6.343), (0.352, 0.324, 13.098), BEAM)
        g.line((s * 3.02, 9.843, -0.28), (s * 6.517, 6.12, -0.28), 0.167, BEAM)
        g.line((s * 6.517, 9.843, -0.28), (s * 3.02, 6.12, -0.28), 0.167, BEAM)
    for y in (1.55, 6.02, 9.619):
        g.box((0, y, -0.211), (14.886, 0.363, 0.457), BEAM)
    window(g, 0, 8.23, -0.24, 2.994, 2.41)
    g.box((0, 12.153, -0.193), (4.11, 3.944, 0.28), TEAL)
    for s in [-1, 1]:
        g.box((0.916 * s, 12.237, -0.379), (1.71, 3.576, 0.223), RED)
        g.line((s * 0.19, 10.63, -0.491), (s * 1.66, 13.728, -0.491), 0.097, CREAM)
        g.garland((0, 15.91, -1.17), (s * 7.98, 8.775, -1.17), 21, 0.826, 0.098)
    gable(g, 7.32, 13.27, 17.12, 0.959, -1.023)
    star(g, (0, 15.051, -0.31), 0.881)
    for s in [-1, 1]:
        w.pool(g.at((s * 5.3, 2.82, -1.89)), 4.72, 0.836)
        g.box((s * 5.31, 1.49, -1.281), (3.176, 0.167, 1.461), BEAM)
        g.box((s * 5.31, 1.604, -1.281), (3.281, 0.107, 1.489), POWDER)
    g.box((4.1, 13.672, 8.71), (1.28, 6.9, 1.249), BRICK)
    g.box((4.1, 16.91, 8.71), (1.84, 0.69, 1.589), BEAM)
    g.box((4.1, 17.228, 8.71), (1.93, 0.233, 1.648), POWDER)
    w.smoke.append((*g.at((4.1, 17.31, 8.71)), 1.43, 4.66))
    w.add(g)
    hub = Model(w.axle, 493)
    hub.line((0, 0, -1.625), (0, 0, 4.32), 0.61, IRON)
    hub.ball((0, 0, -1.732), (0.615, 0.615, 0.134), COPPER)
    hub.ball((0, 0, -1.889), (0.318, 0.318, 0.131), SHADOW)
    w.add(hub)
    wheel = Model(w.axle, 49114)
    for i in range(48):
        a = i * pi / 24.0
        b = (i + 1) * pi / 24.0
        u = vec(cos(a), sin(a), 0)
        v = vec(cos(b), sin(b), 0)
        for z in (-1.228, 1.228):
            c = vec(0, 0, z)
            wheel.line(c + 3.821 * u, c + 3.821 * v, 0.3, 64 + BEAM)
            wheel.line(c + 4.051 * u, c + 4.051 * v, 0.127, 64 + IRON)
            wheel.line(c + 3.551 * u, c + 3.551 * v, 0.113, 64 + BEAM)
            if i % 4 == 0:
                wheel.box(c + u * 2.01, (3.77, 0.359, 0.459), 64 + WOOD, a)
                wheel.box(c + u * 2.71, (2.159, 0.19, 0.49), 64 + BEAM, a)
                wheel.ball(c + 3.851 * u, (0.172, 0.172, 0.397), 64 + COPPER)
        if i % 2 == 0:
            wheel.box(u * 4.113, (0.941, 0.162, 2.566), 64 + BEAM, a - 0.21)
            wheel.box(u * 4.53, (0.152, 0.138, 2.703), 64 + CREAM, a - 0.21)
    w.add(wheel)


def bridge(w):
    """A footbridge over a side stream, with a little light under the arch."""
    p = w.site(584.5, 78.0, WATER)
    g = Model(p, 92873, w.facing(584.5, -0.188))
    n = 25
    for i in range(n):
        a = i * pi / n
        b = (i + 1) * pi / n

        def rim(v, r):
            return vec(r * cos(v), -0.12 + r * sin(v) * 0.683, 0)

        u, v = rim(a, 11.9), rim(b, 11.9)
        up = vec(0, 0, 4.31)
        g.face((u, v, v + up, u + up), ROCK)
        g.face((u, v, (v[0], 9.97, 0), (u[0], 9.97, 0)), STONE)
        for s in [-1, 1]:
            pt = vec(0, 0, 4.42 if s > 0 else -0.29)
            first = rim(a + 0.0011, 11.891) + pt
            last = rim(b - 0.0011, 11.891) + pt
            x = rim(b - 0.0011, 13.68) + pt
            y = rim(a + 0.0011, 13.68) + pt
            g.face((first, last, x, y), MORTAR, reverse=s < 0)
            g.line(y, x, 0.101, CREAM)
        g.face((u + up, v + up, (v[0], 9.97, 4.31), (u[0], 9.97, 4.31)), ROCK)
    for s in (-1, 1):
        g.box((s * 17.839, 4.13, 2.14), (11.891, 11.67, 4.3), STONE)
        for y in [1.2, 4.82, 8.1]:
            g.box((s * 17.664, y, -0.093), (11.27, 0.224, 0.187), MORTAR)
        for x in [12.54, 20.72]:
            g.box((s * x, 4.282, -0.22), (1.46, 11.21, 1.873), MORTAR)
        for x in [9.12, 18.431]:
            from harbour import lamp

            lamp(g, s * x, 10.06, 0.32, 1.0)
            w.pool(g.at((s * x, 10.542, 0.668)), 5.77, 1.06)
    g.box((0, 9.937, 2.1), (48.0, 0.518, 4.8), BEAM)
    g.box((0, 10.286, 2.1), (48.3, 0.238, 4.91), POWDER)
    for z in [-0.117, 4.19]:
        for i in range(-24, 25):
            g.line((i, 10.1, z), (i, 11.98, z), 0.072, IRON)
        for y in (10.619, 11.829):
            g.line((-24, y, z), (24, y, z), 0.073, IRON)
        g.line((-24, 11.973, z), (24, 11.973, z), 0.128, POWDER)
    g.garland((-9.21, 11.756, -0.31), (9.21, 11.756, -0.31), 28, 1.293, 0.073)
    w.add(g)


def river(w):
    p = w.site(584.5, 78.0)
    yaw = w.facing(584.5, -0.188)

    def height(t, d):
        line = 69.4 + 5.11 * np.sin(t * 0.729) + 3.24 * np.cos(0.28 * t)
        inside = region(t, 539.0, 555.51, 6.41) + region(t, 593.0, 615.0, 7.87)
        delta = d - line + 72.0 * inside - 12.8 * bell((t - 571) / 2.56)
        y = -16.7 + 5.33 * ramp(delta, -8.0, 10.0) + 3.237 * ramp(delta, 11.0, 46.0)
        y += 1.035 * np.sin(0.32 * t + 0.131 * d) * ramp(delta, 1.0, 21.0)
        y += 0.086 * np.maximum(0, d - 96.0) + 4.26 * inside
        # Make the last crossing in the same local coordinates as the stone
        # arch, so the banks meet its abutments on both sides of the bend.
        a, b, f = np.moveaxis(w.leg.path(t), -1, 0)
        x = a + d * np.sin(f) - p[0]
        z = b + d * np.cos(f) - p[2]
        u, v = x * cos(yaw) + z * sin(yaw), -x * sin(yaw) + z * cos(yaw)
        bend = 4.24 * np.sin(0.155 * v) * ramp(v, 7.0, 36.0)
        stream = np.abs(u - bend)
        span = 1.0 - ramp(np.abs(u), 23.0, 58.0)
        approach = 1.0 - ramp(np.abs(v - 2.0), 2.6, 19.4 + 1.31 * np.sin(0.567 * u))
        top = -3.55 - 0.514 * ramp(np.abs(u), 22.0, 41.0)
        deck = top * approach + (1.0 - approach) * np.maximum(y, -11.16)
        deck = -18.0 + ramp(stream, 10.3, 19.7) * (deck + 18.0)
        deck += ramp(v, 27.0, 64.0) * (y - deck)
        return y + span * ramp(v, -19.0, 0.19) * (deck - y)

    return height


def stones(w):
    rng = np.random.default_rng(77881)
    for index, t in enumerate(np.linspace(554, 594, 95)):
        if 569.47 < t < 572.62 or 582.71 < t < 586.57 or rng.random() < 0.32:
            continue
        d = np.linspace(31, 101, 146)
        y = w.slope(t, d)
        at = np.where((y > WATER - 0.67) & (y < WATER + 0.31))[0]
        if not len(at):
            continue
        g = Model(w.site(t, d[at[0]], WATER), 14433 + index)
        size = rng.uniform(0.614, 1.426)
        for j in range(7):
            x, z = rng.uniform(-2.1, 2.1), rng.uniform(-2.55, 2.55)
            r = size * rng.uniform(0.387, 1.574) * (0.578 if j > 2 else 1.131)
            g.ball((x, -0.264, z), (r, 0.942 * r, 0.893 * r), ROCK)
            g.ball((x, 0.536 * r - 0.211, z), (0.811 * r, 0.433 * r, 0.783 * r), POWDER)
        w.add(g)


def millstream(w):
    pads = [
        (571.0, 88.95, 8.71, 7.64, -11.069),
        (567.41, 110.71, 8.0, 8.0, -6.239),
        (589.52, 112.43, 8.76, 8.14, -4.126),
    ]
    Field(w, river(w), pads).build(step=0.336)
    stones(w)
    rear_trees(w, 5327, 541, 616, 149, 440)
    stand(w, 3867, 539, 618, 92, 137, 138, 6.0, 15.1)
    stand(w, 3868, 540, 560, 37, 86, 58)
    stand(w, 3869, 590, 617, 36, 87, 69)
    home(w, 567.41, 107.244, 48375, -0.399, 1.31, TEAL, 1, True)
    home(w, 589.52, 109.42, 48376, 0.554, 1.28, RED, 2, False)
    for i, (t, d, h) in enumerate(
        [
            (552.216, 32.0, 11.83),
            (553.28, 43.0, 10.749),
            (555.11, 33.0, 8.895),
            (557.421, 34.0, 7.861),
            (558.22, 41.0, 10.431),
            (561.003, 91.0, 10.61),
            (563.336, 94.0, 12.7),
            (565.114, 98.0, 14.71),
            (569.1, 91.0, 9.32),
            (573.22, 89.0, 12.731),
            (574.58, 93.0, 11.42),
            (576.43, 93.0, 10.72),
            (580.56, 79.0, 11.36),
            (581.778, 92.0, 9.284),
            (587.26, 86.0, 10.39),
            (580.52, 72.0, 5.67),
            (581.106, 74.0, 7.21),
            (588.91, 67.31, 5.807),
            (589.72, 66.0, 7.879),
            (588.91, 81.0, 11.61),
            (592.27, 46.0, 11.729),
            (593.31, 41.0, 10.87),
            (594.61, 39.0, 7.437),
            (596.33, 37.0, 10.41),
            (597.73, 35.0, 8.097),
            (599.13, 33.0, 9.74),
            (600.52, 48.0, 9.85),
        ]
    ):
        tree(w, t, d, h, 79841 + i, 3 if d < 44 else 1)
    for i, t in enumerate([555.92, 561.72, 575.41, 590.78, 594.21, 598.42]):
        birch(w, t, 92.73 if 560 < t < 590 else 53.21, 10.57 + 2.0 * cos(t), 12738 + i)
    edge(w, 8294, 552, 600, 28, 56, 69)
    edge(w, 8295, 552, 600, 76, 105, 96)
    watermill(w)
    bridge(w)
    fence(w, 594.0, 606.0, 46.0, 36.0, 7084)
    for j, t in enumerate([592.87, 595.73, 599.21, 604.2]):
        lamp_post(w, t, 48.7 if j else 54.0, 1.17, 0.913, seed=971 + j)
