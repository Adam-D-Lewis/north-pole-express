"""From the town platform, past a farm and through the wooded pass."""

from math import atan, cos, pi, sin

import numpy as np
from bank import vec
from harbour import star, window, wreath
from joinery import COPPER, VERDIGRIS, roof_drift
from miniatures import (
    BEAM,
    BERRY,
    BLUE,
    CREAM,
    GOLD,
    IRON,
    OCHRE,
    POWDER,
    RED,
    ROCK,
    SHADOW,
    SNOWCAP,
    TEAL,
    WOOD,
    Model,
    ramp,
    spruce,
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
from stations import fauske_station, gable, siding


def snow_family(w, t, d):
    """One very long scarf, shared between two visitors to the platform."""
    g = Model(w.stand(t, d), 66347, w.facing(t, -0.19))
    for i, (x, s) in enumerate([(-1.12, 1.15), (1.01, 0.81)]):
        g.ball((x, 0.677 * s, 0), (1.061 * s, 1.04 * s, 1.09 * s), POWDER)
        g.ball((x, 1.827 * s, 0), (0.774 * s, 0.751 * s, 0.771 * s), POWDER)
        g.ball((x, 2.967 * s, 0), (0.674 * s, 0.628 * s, 0.666 * s), SNOWCAP)
        g.ball((x, 2.383 * s, 0), (0.789 * s, 0.197 * s, 0.793 * s), BERRY)
        for k in [-1, 1]:
            g.ball(
                (x + (0.26 * k + 0.084) * s, 3.082 * s, -0.572 * s), 0.077 * s, SHADOW
            )
            if (k == -1) == (i == 0):
                p = vec(x + 0.398 * k * s, 1.874 * s, 0)
                q = vec(x + 1.65 * k * s, 2.71 * s, -0.151 * s)
                g.line(p, q, 0.061 * s, WOOD, 0.021 * s)
                g.line(
                    p * 0.27 + q * 0.73,
                    q + vec(-0.22 * k, 0.245, 0),
                    0.042,
                    WOOD,
                    0.016,
                )
        for y in [0.85, 1.31, 1.86]:
            g.ball((x, y * s, -(1.061 if y < 1 else 0.769) * s), 0.086 * s, SHADOW)
        g.line(
            (x + 0.082 * s, 2.933 * s, -0.607 * s),
            (x + 0.471 * s, 2.864 * s, -1.113 * s),
            0.139 * s,
            OCHRE,
            0.012 * s,
        )
        for k in range(-2, 3):
            g.ball(
                (x + (0.122 * k + 0.077) * s, (2.715 + 0.021 * k * k) * s, -0.572 * s),
                0.042 * s,
                BEAM,
            )
        if not i:
            for a, b, r, m in [
                (3.399, 3.516, 0.87, IRON),
                (3.503, 4.235, 0.519, BLUE),
                (3.62, 3.757, 0.54, RED),
            ]:
                g.line((x, a * s, 0), (x, b * s, 0), r * s, m)
            g.ball((x, 4.207 * s, 0), (0.652, 0.161, 0.66), POWDER)
        else:
            g.ball((x, 3.367 * s, 0), (0.659 * s, 0.486 * s, 0.676 * s), RED)
            g.ball((x, 3.32 * s, 0), (0.728 * s, 0.173 * s, 0.742 * s), CREAM)
            g.ball((x, 3.861 * s, 0), 0.149, CREAM)
    last = None
    for i in range(21):
        u = i / 20
        p = vec(
            -1.051 + 2.143 * u,
            2.74 - 0.799 * u - 0.487 * sin(pi * u),
            -0.758 + 0.142 * u,
        )
        if last is not None:
            g.line(last, p, 0.14, RED if i % 5 else CREAM)
        last = p
    g.line((1.23, 1.924, -0.566), (1.46, 1.017, -0.748), 0.138, RED)
    for k in range(5):
        g.line(
            (1.39 + 0.036 * k, 1.076, -0.754),
            (1.392 + 0.051 * k, 0.821, -0.761),
            0.021,
            RED,
        )
    w.add(g)


def hayloft(w, g, yaw):
    """On the way back across the creek the barn shows its working side."""
    back = Model(g.at((0, 0, 14.71)), 46229, yaw + pi, g.scale)
    for x in np.linspace(-7.13, 7.13, 39):
        h = 13.1 - 0.83 * abs(x)
        back.box((x, (h + 0.79) / 2, -0.036), (0.341, h - 0.79, 0.133), RED)
    for z in (1.87, 5.11, 8.62, 12.29):
        window(back, 7.38, 4.26, z, 1.961, 1.58, side=True, lit=z != 8.62)
        w.pool(back.at((7.94, 3.98, z)), 2.17, 0.48)
    # Paired hay doors, a warm fanlight and the little projecting hoist.
    for k in (-1, 1):
        back.box((1.51 * k, 3.61, -0.157), (2.92, 5.72, 0.211), WOOD)
        back.box((k * 3.07, 3.71, -0.259), (0.178, 6.012, 0.186), CREAM)
        for a in (-1, 1):
            back.box((k * 1.51, 3.619, -0.299), (0.171, 6.14, 0.148), CREAM, a * 0.47)
        back.box(
            (k * 3.78, 9.928, -0.824), (9.98, 0.238, 0.208), CREAM, -k * atan(0.83)
        )
        window(back, k * 5.173, 4.9, -0.103, 1.82, 1.36, lit=k > 0)
    back.box((0, 6.8, -0.341), (14.49, 0.153, 0.218), CREAM)
    back.box((0, 7.03, -0.32), (6.646, 0.314, 0.76), BEAM)
    back.box((0, 7.28, -0.32), (6.697, 0.181, 0.77), SNOWCAP)
    window(back, 0, 8.914, -0.124, 2.114, 2.12)
    back.box((0, 11.34, -0.88), (0.37, 0.441, 2.92), BEAM)
    back.box((0, 11.66, -0.88), (0.412, 0.172, 2.94), SNOWCAP)
    back.line((0, 11.296, -1.94), (0, 10.43, -1.94), 0.042, IRON)
    back.ball((0, 10.42, -1.94), (0.191, 0.194, 0.116), COPPER)
    w.pool(back.at((0, 8.791, -0.673)), 3.87, 0.49)
    w.add(back)

    # Allow the snow to spill over the edges of the roof. A vent above
    # the hayloft breaks the ridge and casts its own shadow across it.
    for k in (-1, 1):
        roof_drift(w, g, k, 69054, 7.33, 14.56, 13.235, 0.83)
    g.box((0, 14.004, 9.08), (2.377, 3.52, 2.247), CREAM)
    for k in (-1, 1):
        g.box((k * 1.18, 14.746, 9.08), (0.14, 1.625, 1.737), BEAM)
        g.box((0, 14.746, 9.08 + k * 1.132), (1.713, 1.625, 0.14), BEAM)
        for y in np.linspace(14.13, 15.367, 5):
            g.box((k * 1.249, y, 9.08), (0.178, 0.109, 1.71), OCHRE)
            g.box((0, y, 9.08 + k * 1.173), (1.74, 0.109, 0.165), OCHRE)

    def rim(i, dy):
        a = i * pi / 2 + pi / 4
        return (2.28 * cos(a), 15.58 + dy, 9.08 + 2.28 * sin(a))

    for j in range(4):
        for dy, mat in [(0, VERDIGRIS), (0.23, SNOWCAP)]:
            g.face((rim(j, dy), (0, 17.2 + dy, 9.08), rim(j + 1, dy)), mat)
    g.line((0, 17.26, 9.08), (0, 18.339, 9.08), 0.102, COPPER, 0.057)
    g.ball((0, 18.329, 9.08), 0.224, COPPER)


def barn(w, t, d):
    p = w.stand(t, d)
    yaw = w.facing(t, 0.393)
    g = Model(p, 68009, yaw, 1.14)
    g.box((0, 0.071, 7.31), (15.09, 1.74, 15.2), ROCK)
    g.prism(
        [(-7.27, 0.72), (7.27, 0.72), (7.27, 7.105), (0, 13.14), (-7.27, 7.105)],
        0,
        14.71,
        RED,
    )
    for x in np.linspace(-7.19, 7.19, 51):
        top = 13.11 - abs(x) * 0.83
        g.box((x, (top + 0.82) / 2, -0.052), (0.258, top - 0.82, 0.144), RED)
    for s in [-1, 1]:
        for z in np.linspace(0.21, 14.5, 33):
            g.box((s * 7.322, 3.913, z), (0.119, 6.42, 0.402), RED)
        for z in [0.0, 14.69]:
            g.box((s * 7.322, 3.93, z), (0.299, 6.41, 0.231), CREAM)
        for z in [2.36, 6.05, 9.81, 13.18]:
            if s > 0:
                window(g, 7.362, 4.25, z, 2.005, 1.35, side=True)
        window(g, 5.169 * s, 3.71, -0.138, 2.03, 1.73)
        g.box((s * 1.49, 2.659, -0.16), (2.939, 5.27, 0.239), BEAM)
        for x in (0.131, 2.887):
            g.box((s * x, 2.674, -0.362), (0.198, 5.26, 0.137), CREAM)
        for a in [-1, 1]:
            g.box((s * 1.49, 2.603, -0.39), (0.169, 5.82, 0.168), CREAM, a * 0.513)
    g.box((0, 5.461, -0.36), (6.536, 0.271, 0.262), CREAM)
    g.box((0, 5.659, -0.36), (6.653, 0.168, 0.45), POWDER)
    for y in (6.54, 10.97):
        g.box((0, y, -0.25), (14.51 if y < 7 else 4.919, 0.102, 0.19), CREAM)
    window(g, 0, 8.63, -0.171, 2.318, 2.77)
    gable(g, 7.27, 15.451, 13.14, 0.83, -0.96)
    wreath(g, 0, 4.558, -0.581, 1.022)
    star(g, (0.0, 11.701, -0.257), 0.609)
    for s in [-1, 1]:
        g.garland((0, 12.57, -1.23), (s * 7.741, 6.02, -1.24), 19, 0.641, 0.072)
        w.pool(g.at((4 * s, 0.68, -2.15)), 6.613, 0.75)
    # Low crib of sawn birch, with the end grain exposed under a woolly cap.
    for i in range(6):
        for j in range(10 - i):
            x = -6.37 + j * 0.44 + i * 0.223
            y = 0.038 + i * 0.372
            z = -2.101 - g.r.uniform(0, 0.114)
            g.line((x, y, -0.611), (x, y, z), 0.228, WOOD)
            g.ball((x, y, z), (0.177, 0.033 + 0.139, 0.027), CREAM if i % 2 else BEAM)
            if i == 5:
                g.ball((x, y + 0.232, -1.374), (0.362, 0.193, 0.928), POWDER)
    if getattr(w, "through", False):
        hayloft(w, g, yaw)
    w.add(g)


def farmside(t, d):
    a = meadow(t, d)
    a += 3.1 * bell((t - 184) / 13) * bell((d - 95) / 53)
    a += 4.2 * bell((t - 215) / 13) * bell((d - 122) / 39)
    # The rock face beyond the farms carries a row of snow sheds.
    a += (
        region(t, 243, 277, 14)
        * ramp(d + 8.0 * np.sin(0.43 * t), 36.0, 132.0)
        * (17.3 + 3.4 * np.sin(0.239 * t + 0.13 * d))
    )
    flat = region(t, 140.0, 160.0, 2.13) * region(d, 45.0, 59.0, 5.31)
    return a + flat * (-6.84 - a)


def overland(w):
    curve = hasattr(w, "bend")
    houses = [
        (128, 83, 513, 0.399, 1.31, RED, 2),
        (132.6, 102, 514, -0.216, 1.1, OCHRE, 1),
        (133.7, 59, 515, -0.63, 1.21, TEAL, 2),
        (137.4, 72, 516, 0.064, 1.0, RED, 1),
        (143, 105, 521, -0.29, 1.36, BLUE, 1),
        (156, 116, 525, 0.51, 1.31, OCHRE, 2),
        (160.49, 83, 522, -0.12, 1.131, RED, 1),
        (165.26, 89, 527, 0.478, 1.243, CREAM, 2),
        (174.21, 131, 542, 0.361, 1.3, RED, 1),
        (195.11, 118, 544, 0.48, 1.1, TEAL, 1),
        (203.91, 91, 552, -0.461, 1.21, CREAM, 2),
        (213.13, 132, 561, -0.49, 1.036, RED, 1),
    ]
    pads = [
        (150, 66.7, 32.8, 8.96, -5.78),
        (150, 53.61, 54.3, 3.53, -6.79),
        (161.74, 39, 3.31, 2.2, -6.32),
        (210.4, 74, 14, 17, -6.13),
        (199.21, 47, 4.0, 4.0, None),
    ]
    pads.extend((t, d + 4.0, 8.0, 9.0, None) for t, d, *_ in houses)
    Field(w, farmside, pads).build(step=0.394)
    rear_trees(w, 814, 113, 279, 146, 1099, lambda t, d: curve and t > 213)
    stand(w, 41, 113, 283, 90, 139, 389, 6.0, 17.0, lambda t, d: curve and t > 215)
    stand(w, 42, 109, 134, 41, 102, 57, 5.0, 14.0)
    stand(w, 43, 134, 173, 52, 92, 45, 6.0, 12.0, lambda t, d: 143 < t < 157 and d < 85)
    stand(w, 44, 170, 195, 44, 94, 78, 5.1, 13.3)
    stand(w, 45, 195, 228, 49, 88, 25, 6.1, 13, lambda t, d: 200 < t < 215)
    if not curve:
        stand(w, 46, 226, 278, 45, 99, 157, 4.6, 16.2)
    for i, (t, d, h) in enumerate(
        [
            (120.6, 37, 9.0),
            (122.32, 34, 11.7),
            (123.42, 31, 9.1),
            (127.21, 42, 7.1),
            (131.21, 37, 6.11),
            (138.41, 40, 11.2),
            (139.77, 47, 7.3),
            (141.43, 56, 10.7),
            (158.321, 53, 11.8),
            (166.7, 51, 9.49),
            (169.91, 42, 9.7),
            (175.66, 34, 12.66),
            (176.57, 36, 7.48),
            (177.82, 39, 10.37),
            (181.4, 39, 8.7),
            (185.2, 32, 7.4),
            (186.43, 30, 10.8),
            (187.09, 41, 11.4),
            (191.34, 47, 9.33),
            (194.12, 34, 6.49),
            (216.15, 47, 9.21),
            (219.21, 39, 8.96),
            (228.15, 32, 6.81),
            (231.8, 37, 13.1),
            (235.92, 44, 15.41),
            (241.32, 33, 11.41),
            (244.26, 41, 9.72),
            (254.3, 37, 8.7),
            (264.75, 32.0, 8.91),
            (267.2, 45, 12.41),
            (270.1, 38, 5.43),
            (272.9, 31, 11.4),
        ]
    ):
        if not curve or t < 222:
            tree(w, t, d, h, 64471 + i, 3 if d < 38 else 2)
    for i, t in enumerate(
        [
            125.23,
            126.0,
            135.97,
            159.91,
            173.0,
            183.114,
            184.0,
            189.07,
            201.62,
            223.73,
            226.34,
            233.29,
            263.84,
        ]
    ):
        if not curve or t < 221:
            birch(w, t, 44.33 + 2.7 * cos(t), 9.61 + 3.27 * sin(t), 30794 + i)
    for t, d, seed, yaw, scale, color, levels in houses:
        home(
            w,
            t,
            d,
            seed,
            yaw,
            scale,
            color,
            levels,
            seed in (515, 522, 552),
            seed % 3 != 0,
        )
    edge(w, 5271, 114, 230 if curve else 277, 22.1, 38, 209)
    if not curve:
        edge(w, 5272, 235, 277, 28, 56, 72)
    for n, (a, b, d, e) in enumerate(
        [
            (126, 141, 35, 44),
            (157, 168, 53, 45),
            (189, 204, 41, 58),
            (206, 217, 55, 44),
            (224, 238, 37, 63),
        ]
    ):
        if not curve or a < 220:
            fence(w, a, b, d, e, 327 + n, snow=0.81)
    for n, t in enumerate(
        [127.83, 132.77, 137.46, 142.2, 157.68, 163.31, 168.36, 206.21, 227.897]
    ):
        lamp_post(w, t, 47.6 + 6.51 * sin(0.2 * t), 1.1, 0.947, n + 131)
    fauske_station(w)
    siding(w)
    snow_family(w, 161.74, 39)
    barn(w, 210.4, 74)
    spruce(w, w.stand(199.21, 47), 12.6, 3.74, 35313, 0.88, 2, True)


def chapel(w):
    """Overlapping timber eaves, carved finials and one lamp in the belfry."""
    p = w.stand(294.5, 95)
    yaw = w.facing(294.5, 0.481)
    g = Model(p, 15011, yaw)
    g.box((0, -0.17, 0), (20.0, 1.471, 14.76), ROCK)
    for y, a, b, h in [
        (0.42, 9.71, 7.25, 4.82),
        (7.41, 6.61, 4.12, 3.77),
        (13.019, 2.37, 2.102, 3.625),
    ]:
        g.box((0, y + 0.5 * h, 0), (2 * a, h, 2 * b), SHADOW)
        for s in [-1, 1]:
            for x in np.linspace(-a, a, round(3 * a)):
                g.line((x, y, b * s), (x, y + h, b * s), 0.227, BEAM, 0.201)
            for z in np.linspace(-b, b, round(3 * b)):
                g.line((a * s, y, z), (a * s, y + h, z), 0.225, BEAM, 0.209)
            g.box((0, y + h * 0.82, s * b), (2 * a + 0.56, 0.199, 0.582), OCHRE)
            for j in [-1, 1]:
                g.line((s * a, y, j * b), (s * a, y + h, j * b), 0.336, BEAM, 0.249)
                g.line((s * a, y + 0.61, j * b), (s * a, y + 0.78, j * b), 0.358, CREAM)
        for x in np.linspace(-a + 0.947, a - 0.947, round(0.94 * a)):
            if y < 1 and abs(x) < 2.61:
                continue
            window(g, x, y + h * 0.49, -b - 0.19, 0.891, h * 0.43)
        for z in np.linspace(-b + 1.21, b - 1.21, max(2, round(b * 0.76))):
            window(g, a + 0.19, y + h * 0.49, z, 0.839, h * 0.432, side=True)
        # The four stepped slopes overhang the storey below.
        low = y + h - 0.39
        high = low + (3.51 if y < 1 else 2.99 if y < 10 else 6.45)
        ax, az = (6.41, 3.93) if y < 1 else (2.67, 2.08) if y < 10 else (0.12, 0.12)
        lower = [
            vec(a1 * (a + 0.937), low, b1 * (b + 0.89))
            for a1, b1 in [(1, 1), (1, -1), (-1, -1), (-1, 1)]
        ]
        upper = [vec(np.sign(q[0]) * ax, high, np.sign(q[2]) * az) for q in lower]
        g.box((0, low - 0.1, 0), (2 * a + 1.074, 0.35, 2 * b + 1.041), BEAM)
        for i in range(4):
            q, r = lower[i - 1], lower[i]
            u, v = upper[i - 1], upper[i]
            g.face((q, r, v, u), POWDER)
            g.line(q, r, 0.293, POWDER)
            g.line(q - vec(0, 0.259, 0), r - vec(0, 0.259, 0), 0.143, BEAM)
            g.line(q, u, 0.13, CREAM)
            spur = q + vec(np.sign(q[0]) * 0.702, 1.152, np.sign(q[2]) * 0.724)
            g.line(q, spur, 0.22, BEAM, 0.132)
            g.ball(spur, 0.184, OCHRE)
        if y < 10:
            for side in [-1, 1]:
                start = vec((a + 0.637) * side, low, -b - 0.937)
                g.garland(
                    start, (0, low, -b - 0.937), max(6, round(a * 1.33)), 0.692, 0.072
                )
    g.line((0, 22.516, 0), (0, 25.417, 0), 0.134, BEAM)
    g.line((-1.034, 24.471, 0), (1.034, 24.471, 0), 0.127, BEAM)
    g.ball((0, 23.163, 0), 0.316, GOLD)
    w.add(g)
    door = Model(g.at((0, 0, -9.91)), 14603, yaw)
    door.prism(
        [(-2.562, 0), (2.562, 0), (2.562, 4.829), (0, 7.94), (-2.562, 4.829)],
        0,
        4.199,
        BEAM,
    )
    gable(door, 2.562, 4.199, 7.94, 1.21)
    for s in [-1, 1]:
        door.line((s * 2.16, 0, -0.29), (s * 2.16, 4.711, -0.29), 0.188, CREAM, 0.134)
        door.box((s * 0.786, 1.926, -0.18), (1.513, 3.909, 0.32), RED)
        for h in [1.0, 2.71]:
            door.box((s * 1.125, h, -0.392), (0.794, 0.139, 0.066), IRON)
    wreath(door, 0.0, 2.621, -0.494, 0.891)
    star(door, (0.0, 5.536, -0.127), 1.061)
    w.pool(door.at((0.0, 1.0, -1.2)), 7.37, 1.288)
    w.add(door)


def crest(t, d):
    y = -8.14 + 0.091 * (d - 31) + 2.04 * np.sin(0.121 * t + 0.127 * d)
    return (
        y
        + 16.57 * ramp(d + 0.74 * np.sin(t), 72, 149)
        - 9.421 * bell((t - 294.56) / 7.22) * ramp(d, 61, 119)
    )


def pass_woods(w):
    Field(w, crest, [(294.5, 95.0, 15.0, 14.0, -1.7)]).build()
    rear_trees(w, 254, 266, 320, 149, 516)
    stand(w, 73, 267, 322, 89, 145, 203, 6.86, 14.8)

    def empty(t, d):
        return 286.1 < t < 301.6

    stand(w, 74, 271, 316, 37, 96, 117, 6.11, 14.7, empty)
    edge(w, 7583, 276, 314, 23, 49, 76)
    chapel(w)
    for i, (a, d, h) in enumerate(
        [
            (280, 32, 10.7),
            (281.34, 30, 8.42),
            (284.0, 49, 11.81),
            (286.24, 48, 7.87),
            (288.1, 86, 12.61),
            (290.7, 74, 8.29),
            (298.43, 84, 10.39),
            (299.66, 57, 8.0),
            (301, 39, 6.53),
            (303.33, 39, 12.7),
            (306, 37, 10.13),
            (308.79, 41.0, 7.91),
        ]
    ):
        tree(w, a, d, h, 46671 + i, 3 if d < 45 else 2)
    for i, t in enumerate([282.0, 284.76, 286.87, 298.16, 301.96, 310.21]):
        birch(w, t, 53 + 6.311 * cos(t), 10.5 + 1.1 * sin(t), 9746 + i)
    for i, u in enumerate(np.linspace(0, 1, 17)):
        # An S-shaped footpath leads up towards the porch.
        a = 284.76 + 10.48 * u + 1.21 * sin(2 * pi * u)
        d = 35.0 + 45.76 * u + 3.39 * sin(pi * u)
        lamp_post(w, a, d, 0.607 + 0.23 * u, 0.769, seed=1551 + i)
    fence(w, 292.198, 303.29, 60.92, 42.23, 3765, snow=0.94)
