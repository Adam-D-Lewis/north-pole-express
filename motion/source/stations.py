"""Platform miniatures, including cut brass letters and the Fauske station clock."""

import itertools
from math import atan, cos, hypot, pi, sin

import numpy as np
from bank import vec
from harbour import lamp, window, wreath
from joinery import COPPER, FASCIA, UNDER_EAVES, VERDIGRIS, clock_face
from miniatures import (
    BEAM,
    BERRY,
    BLUE,
    BRICK,
    CREAM,
    FROST,
    GOLD,
    IRON,
    LAMP,
    MORTAR,
    OCHRE,
    PINE,
    POWDER,
    RED,
    SNOWCAP,
    TEAL,
    WOOD,
    Model,
)

# Centre lines on a 6 x 8 sketch. Rounded stroke ends are individual tacks.
LETTERS = {
    "A": "003860 1353",
    "B": "00084867655404 5463615000",
    "D": "00084867614000",
    "E": "68080060 0454",
    "F": "000868 0454",
    "J": "18686150100102",
    "K": "0008 680460",
    "L": "080060",
    "N": "00086068",
    "O": "010718586761501001",
    "Ø": "010718586761501001 0068",
    "R": "00085867655404 3460",
    "S": "665818070514546361501001",
    "U": "080110506168",
    "V": "083068",
}


def sign(g, name, y, z, h=1.15, style=BLUE):
    """Raised pale letters mounted under a snow lip on a painted board."""
    pitch = 1.09 * h
    width = pitch * len(name) + 0.67 * h
    g.box((0, y, z), (width + 0.28, 1.77 * h, 0.29), COPPER)
    g.box((0, y, z - 0.15), (width, 1.589 * h, 0.147), style)
    for i, c in enumerate(name):
        left = (i - 0.5 * (len(name) - 1)) * pitch - 0.375 * h
        for path in LETTERS[c].split():
            points = [
                (left + int(x) * h / 8, y + (int(a) / 8 - 0.5) * h, z - 0.258)
                for x, a in zip(path[::2], path[1::2])
            ]
            for p, q in itertools.pairwise(points):
                g.line(p, q, 0.073 * h, FASCIA, tone=0.89)
            for p in points:
                g.ball(p, 0.073 * h, FASCIA, 0.89)
    for s in [-1, 1]:
        g.ball((s * (width / 2 - 0.17), y, z - 0.231), 0.066, COPPER)
    g.box((0, y + 0.92 * h, z), (width + 0.41, 0.14, 0.54), POWDER)
    for x in np.arange(-width / 2, width / 2, 0.196):
        g.ball((x, y + 0.996 * h, z), (0.242, g.r.uniform(0.068, 0.16), 0.284), SNOWCAP)


def garland(g, x0, x1, y, z, drop):
    """A spruce rope with small fruits, lit along the lower edge."""
    n = round((x1 - x0) * 7)
    for i in range(n + 1):
        u = i / n
        center = vec(x0 + (x1 - x0) * u, y - drop * 4 * u * (1 - u), z)
        g.ball(center, (0.191, 0.17, 0.196), PINE)
        for s in [-1, 1]:
            end = center + vec(-0.18, 0.32 * s * g.r.uniform(0.41, 1.1), -0.086)
            g.line(center, end, 0.099, PINE, 0.015)
        if i % 3 == 0:
            g.ball(center + vec(0.025, -0.017, -0.16), 0.082, BERRY if i % 2 else GOLD)


def gable(g, w, d, peak, pitch, z0=-0.61):
    """Boarded gable roof with soft irregular edges and hanging icicles."""
    half = w + 0.626
    for s in [-1, 1]:
        angle = -s * atan(pitch)
        y = peak - 0.5 * half * pitch
        length = half * hypot(1, pitch)
        for dy, mat, thick, extra in [
            (0, UNDER_EAVES, 0.391, 0),
            (0.142, VERDIGRIS, 0.163, 0.13),
            (0.363, SNOWCAP, 0.4, 0.17),
        ]:
            g.box(
                (s * half * 0.5, y + dy, (d + z0) / 2),
                (length + 0.21, thick, d - z0 + extra),
                mat,
                angle,
            )
        for k in range(round(half * 8) + 1):
            u = k / round(half * 8)
            x = s * u * half
            h = peak - abs(x) * pitch
            g.ball((x, h + 0.362, z0 - 0.01), (0.241, 0.254, 0.187), POWDER)
        for z in np.arange(z0, d, 0.278):
            x = s * (half + 0.061)
            h = peak - half * pitch
            g.ball((x, h + 0.282, z), (0.239, 0.23, 0.36), POWDER)
            if g.r.random() < 0.367:
                g.line(
                    (x, h + 0.25, z),
                    (x, h - g.r.uniform(0.27, 0.96), z),
                    0.073,
                    FROST,
                    0.008,
                )
        g.box(
            (s * half * 0.5, y - 0.08, z0 - 0.15),
            (length + 0.14, 0.266, 0.141),
            CREAM,
            angle,
        )
        g.box(
            (s * half * 0.5, y - 0.31, z0 - 0.14),
            (length + 0.14, 0.093, 0.121),
            BEAM,
            angle,
        )
    g.line((0, peak + 0.42, z0), (0, peak + 0.42, d), 0.264, POWDER)


def roof(g, half, depth, eave, pitch):
    """Roof with its ridge parallel to the platform."""
    h = depth * 0.5 * pitch
    top = eave + h
    for s in [-1, 1]:
        z0 = depth / 2
        z1 = z0 + (depth * 0.5 + 0.84) * s

        def face(x0, x1, t0, t1, offset, m, z0=z0, s=s):
            g.face(
                [
                    (x, top - abs(z - z0) * pitch + offset, z)
                    for x, z in [(x0, t0), (x0, t1), (x1, t1), (x1, t0)]
                ],
                m,
                reverse=s < 0,
            )

        face(-half, half, z0, z1, 0.29, POWDER)
        face(-half, half, z0, z1, -0.33, UNDER_EAVES)
        y = top - abs(z1 - z0) * pitch
        g.box((0, y - 0.069, z1), (2 * half, 0.524, 0.23), UNDER_EAVES)
        g.box((0, y - 0.01, z1 + s * 0.137), (2 * half, 0.238, 0.09), CREAM)
        for x in np.arange(-half, half, 0.28):
            g.ball((x, y + 0.27, z1), (0.35, 0.23, 0.227), SNOWCAP)
            if g.r.random() < 0.317:
                g.line(
                    (x, y + 0.26, z1 + 0.21 * s),
                    (x, y - g.r.uniform(0.27, 0.86), z1 + 0.23 * s),
                    0.062,
                    FROST,
                    0.003,
                )
        for x in [-half, half]:
            g.face(
                [
                    (x, top + 0.29, z0),
                    (x, y + 0.29, z1),
                    (x, y - 0.271, z1),
                    (x, top - 0.271, z0),
                ],
                BEAM,
            )
            g.line((x, top + 0.29, z0), (x, y + 0.29, z1), 0.209, SNOWCAP)
    g.line(
        (-half, top + 0.27, depth / 2), (half, top + 0.27, depth / 2), 0.316, SNOWCAP
    )


def canopy(g, half, height, posts):
    """Riveted awning supports, curved braces and lit pendants."""
    for x in posts:
        g.line((x, -0.16, -3.12), (x, height, -3.12), 0.117, TEAL, 0.093)
        for y, r in [
            (0, 0.235),
            (0.36, 0.21),
            (0.84, 0.139),
            (height - 0.91, 0.197),
            (height - 0.72, 0.134),
        ]:
            g.line((x, y, -3.12), (x, y + 0.11, -3.12), r, COPPER)
        for s in [-1, 1]:
            last = None
            for a in np.linspace(0, pi / 2, 10):
                p = (
                    x + s * 1.11 * (1.0 - cos(a)),
                    height - 1.28 + 0.99 * sin(a),
                    -3.12,
                )
                if last is not None:
                    g.line(last, p, 0.069, TEAL)
                last = p
    for a, b in itertools.pairwise(posts):
        x = 0.5 * (a + b)
        g.line((x, height, -2.07), (x, height - 0.78, -2.07), 0.035, IRON)
        g.ball((x, height - 0.82, -2.07), (0.241, 0.344, 0.241), LAMP)
        g.line(
            (x, height - 0.65, -2.07), (x, height - 0.43, -2.07), 0.396, COPPER, 0.065
        )
        garland(g, a, b, height - 0.1, -3.65, 0.552)
    g.box((0, height, -1.72), (2 * half, 0.32, 3.83), TEAL)
    g.box((0, height + 0.191, -1.72), (2 * half + 0.05, 0.19, 3.84), SNOWCAP)
    for x in np.arange(-half, half, 0.32):
        g.ball((x, height + 0.21, -3.592), (0.319, 0.162, 0.24), POWDER)


def platform(w, p, yaw, half, seed):
    g = Model(p, seed, yaw)
    g.box((0, -0.591, -0.4), (half * 2, 1.4, 13.0), MORTAR)
    for x in np.arange(-half + 0.23, half, 0.46):
        g.box((x, 0.191, -0.41), (0.44, 0.23, 13.321), BEAM)
    g.box((0, 0.143, -7.04), (2 * half, 0.38, 0.257), CREAM)
    g.box((0, 0.294, -6.72), (2 * half, 0.098, 0.476), SNOWCAP)
    g.box((0, 0.312, -5.84), (2 * half, 0.043, 0.144), OCHRE)
    for j in range(231):
        x = g.r.choice((-1, 1)) * g.r.uniform(half * 0.73, half - 0.19)
        z = g.r.uniform(-6.63, 5.0)
        g.ball(
            (x, 0.317, z),
            (g.r.uniform(0.26, 0.82), g.r.uniform(0.054, 0.19), 0.67),
            POWDER,
        )
    w.add(g)


def trolley(g, x, z):
    for i in range(4):
        xx = x + (-1 if i % 2 else 1) * 1.41
        zz = z - 0.69 if i < 2 else z + 0.69
        g.ball((xx, 0.664, zz), (0.41, 0.41, 0.119), IRON)
        g.ball((xx, 0.664, zz), (0.288, 0.288, 0.143), RED)
        g.ball((xx, 0.664, zz), (0.126, 0.126, 0.172), COPPER)
    g.box((x, 1.09, z), (3.81, 0.181, 1.706), TEAL)
    for s in [-1, 1]:
        g.line(
            (x - 1.89, 1.09, z + 0.76 * s), (x - 2.47, 2.22, z + 0.76 * s), 0.071, IRON
        )
    g.line((x - 2.47, 2.22, z + 0.76), (x - 2.47, 2.22, z - 0.76), 0.069, BEAM)
    for u, y, h, a, m in [
        (-0.76, 1.173, 0.74, 1.57, RED),
        (0.93, 1.173, 0.926, 1.43, OCHRE),
        (-0.63, 1.927, 0.522, 1.13, BEAM),
        (0.71, 2.11, 0.43, 1.21, TEAL),
    ]:
        g.box((x + u, y + h * 0.5, z), (a, h, 1.2), m)
        for s in [-1, 1]:
            g.box(
                (x + u + s * 0.31 * a, y + h * 0.5, z), (0.1, h + 0.017, 1.237), FASCIA
            )
        g.box((x + u, y + 0.611 * h, z - 0.64), (0.29, 0.111, 0.099), COPPER)


def entrance(g, x, z, color):
    g.box((x, 1.98, z), (2.85, 3.35, 0.22), CREAM)
    for s in [-1, 1]:
        u = x + 0.65 * s
        g.box((u, 1.93, z - 0.157), (1.235, 3.22, 0.15), color)
        window(g, u, 2.42, z - 0.261, 0.871, 1.40)
        g.box((u, 0.976, z - 0.227), (0.816, 0.74, 0.096), BEAM)
        g.ball((x + 0.233 * s, 1.43, z - 0.329), 0.088, COPPER)


def fauske_station(w):
    """Clock gable, copper eaves and parcels waiting for the last mail train."""
    base = w.stand(150, 65)
    yaw = w.facing(150, -0.118)
    platform(w, base, yaw, 25, 7401)
    g = Model(base, 330552, yaw)
    g.box((0, 4.0, 4.5), (29.4, 8.0, 9.0), OCHRE)
    # Two side wings, tall windows set slightly back from the clock gable.
    for s in [-1, 1]:
        for j in range(37):
            y = 0.41 + j * 0.211
            g.box((9.62 * s, y, -0.056), (10.21, 0.198, 0.129), OCHRE)
            g.box((14.75 * s, y, 4.5), (0.116, 0.196, 9.0), OCHRE)
        for x in (4.91, 9.53, 14.62):
            g.box((x * s, 4.0, -0.16), (0.211, 7.82, 0.27), CREAM)
        for z in (-0.13, 8.91):
            g.box((s * 14.68, 4.0, z), (0.343, 8.01, 0.37), CREAM)
        for y in (0.51, 4.11, 7.48):
            g.box((s * 9.51, y, -0.215), (10.48, 0.18, 0.21), CREAM)
            g.box((s * 14.81, y, 4.5), (0.19, 0.171, 9.53), CREAM)
        for j, x in enumerate([6.04, 8.32, 10.85, 13.11]):
            for k, y in enumerate((2.19, 5.997)):
                window(
                    g,
                    s * x,
                    y,
                    -0.16,
                    1.496,
                    2.066,
                    lit=(k == 0 or j * 2 + s not in [1, 5]),
                )
                if k:
                    g.box((s * x, y + 1.23, -0.456), (1.97, 0.194, 0.424), CREAM)
        if s == 1:
            for z in [2.0, 4.51, 7.1]:
                for y in (2.2, 6.0):
                    window(g, 14.89, y, z, 1.529, 1.973, side=True, lit=z < 6.0)
        chimney = (10.3 * s, 12.7, 5.03)
        g.box((10.3 * s, 10.5, 5.03), (1.36, 4.4, 1.06), BRICK)
        g.box(chimney, (1.71, 0.51, 1.43), BEAM)
        g.box((10.3 * s, 12.99, 5.03), (1.78, 0.134, 1.51), SNOWCAP)
        if s < 0:
            w.smoke.append((*g.at(chimney), 1.44, 3.27))
    roof(g, 15.42, 9.0, 8.11, 0.679)
    g.prism(
        [(-4.77, 0), (4.77, 0), (4.77, 8.841), (0, 13.231), (-4.77, 8.841)],
        -1.37,
        5.0,
        RED,
    )
    for x in np.linspace(-4.68, 4.68, 33):
        h = 13.23 - abs(x) * 0.92
        g.box((x, h / 2, -1.392), (0.251, h, 0.149), RED)
    for s in [-1, 1]:
        g.box((s * 4.68, 4.51, -1.497), (0.323, 8.81, 0.3), CREAM)
        window(g, s * 3.03, 2.24, -1.46, 1.63, 2.201)
        g.box((s * 1.94, 9.34, -1.51), (0.129, 3.66, 0.164), CREAM)
        wreath(g, s * 2.919, 8.63, -1.59, 0.564)
        g.box((s * 2.338, 7.44, -1.49), (4.656, 0.124, 0.19), CREAM)
    entrance(g, 0, -1.51, TEAL)
    gable(g, 4.77, 5.0, 13.23, 0.92, -2.073)
    clock = Model(g.at((0, 2.07, 1.087)), 961, yaw)
    clock_face(clock)
    for i in range(12):
        a = i * pi / 6
        pt = vec(0, 7.23, -2.81)
        v = vec(sin(a), cos(a), 0)
        clock.line(pt + 0.83 * v, pt + 1.058 * v, 0.062 if i % 3 == 0 else 0.042, IRON)
    for a, length in [(-0.1, 0.61), (-0.314, 0.937)]:
        clock.line(
            (0, 7.23, -2.852),
            (length * sin(a), 7.23 + length * cos(a), -2.852),
            0.089,
            IRON,
            0.044,
        )
    clock.ball((0, 7.23, -2.91), 0.136, COPPER)
    w.add(clock)
    sign(g, "FAUSKE", 6.132, -1.789, 1.286)
    canopy(g, 15.88, 4.41, [-15.21, -9.66, -4.71, 0.0, 4.71, 9.66, 15.21])
    trolley(g, 9.03, -4.001)
    for x in (-18.89, 18.89):
        lamp(g, x, 0.31, -4.82, 1.368)
        w.pool(g.at((x, 1.0, -4.46)), 6.7, 1.268)
        g.box((x, 0.86, 0.44), (3.925, 0.236, 1.302), BEAM)
        for y in (1.489, 1.826):
            g.box((x, y, 0.977), (3.925, 0.243, 0.132), TEAL)
        for s in [-1, 1]:
            g.line(
                (x + s * 1.607, 0.1, 0.706), (x + s * 1.607, 1.925, 1.038), 0.094, IRON
            )
            g.line(
                (x + s * 1.607, 0.1, -0.01), (x + s * 1.607, 0.887, 0.0), 0.094, IRON
            )
        g.box((x, 2.013, 1.015), (4.13, 0.141, 0.26), SNOWCAP)
    for x in np.arange(-13.0, 14.0, 4.33):
        w.pool(g.at((x, 1.38, -3.53)), 4.3, 0.54)
    w.pool(g.at((0.0, 6.0, -2.98)), 3.143, 0.578)
    w.add(g)


def shelter(w):
    """Small open-sided waiting room on the water at Valnesfjord."""
    p = w.stand(375, 54.2)
    yaw = w.facing(375, 0.141)
    platform(w, p, yaw, 17.11, 1654)
    g = Model(p, 14977, yaw)
    g.box((0, 3.611, 2.67), (16.39, 7.224, 5.4), TEAL)
    for j in range(60):
        g.box(((j - 29.5) * 0.273, 3.611, -0.07), (0.236, 7.207, 0.102), TEAL)
    roof(g, 8.84, 5.4, 7.38, 1.08)
    for x in (-8.0, 8.0):
        g.box((x, 3.611, -0.15), (0.293, 7.19, 0.221), CREAM)
    for i in [-1, 1]:
        for x in [3.118, 6.11]:
            window(g, i * x, 2.21, -0.17, 2.19, 2.29)
        wreath(g, i * 4.57, 2.51, -0.561, 0.492)
        lamp(g, i * 13.71, 0.34, -4.72, 1.201)
        w.pool(g.at((i * 13.71, 1.01, -4.72)), 5.7, 0.98)
    entrance(g, 0.0, -0.174, RED)
    for y in [0.604, 3.78, 6.13]:
        g.box((0, y, -0.17), (16.62, 0.192, 0.25), CREAM)
    sign(g, "VALNESFJORD", 5.00, -0.69, 1.112)
    g.garland((-8.69, 6.56, -0.968), (-4.21, 6.56, -0.968), 10, 0.388, 0.063)
    g.garland((4.21, 6.56, -0.968), (8.69, 6.56, -0.968), 10, 0.388, 0.063)
    for s in [-1, 1]:
        for z in np.arange(-6.88, 6.31, 2.33):
            g.line((s * 16.862, -6.0, z), (s * 16.862, 0.051, z), 0.342, WOOD)
            g.line((s * 16.862, -1.136, z), (s * 16.862, -0.921, z), 0.39, IRON)
    g.box((0, -1.611, -6.577), (34.08, 2.738, 0.661), MORTAR)
    for x in np.arange(-16.42, 17.0, 3.27):
        g.line((x, -4.612, -7.081), (x, 0.112, -7.081), 0.197, WOOD)
        g.ball((x, 0.169, -7.081), (0.311, 0.21, 0.28), POWDER)
    for j in range(6):
        g.box((0, 0.072 - 0.191 * j, -7.22 - 0.477 * j), (4.02, 0.33, 0.552), BEAM)
        g.box((0, 0.226 - 0.191 * j, -7.22 - 0.477 * j), (3.971, 0.126, 0.546), POWDER)
    # A pair of old skis propped on the lamp post and two leather bags.
    for x in [13.06, 13.37]:
        g.box((x, 1.97, -4.87), (0.179, 3.48, 0.177), BERRY, -0.356)
        g.ball((x + 0.59, 3.59, -4.86), (0.117, 0.241, 0.096), BERRY)
        g.box((x, 1.738, -4.94), (0.241, 0.427, 0.182), BEAM, -0.356)
    for x, h, m in [(10.42, 0.911, OCHRE), (11.89, 0.731, RED)]:
        g.box((x, 0.31 + h / 2, -4.75), (1.22, h, 0.79), m)
        for s in (-1, 1):
            g.box((x + 0.427 * s, 0.31 + h / 2, -4.75), (0.09, h + 0.04, 0.823), BEAM)
        g.box((x, 0.31 + h + 0.046, -4.75), (0.396, 0.16, 0.134), COPPER)
    for x in (-5.74, -1.93, 1.93, 5.74):
        w.pool(g.at((x, 1.08, -1.88)), 4.12, 0.707)
    w.add(g)


def siding(w):
    """A little red baggage van at the buffer stop. The running line is nearer us."""
    yaw = w.facing(150, -0.118)
    g = Model(w.stand(150, 65), 75483, yaw)
    z = -10.874
    # Sleepers between banks of drifted snow. Only the heads of the rails shine.
    for j in range(-55, 56):
        x = j * 0.78
        g.box((x, -1.056, z), (0.316, 0.201, 3.703), WOOD)
        if g.r.random() < 0.6:
            g.ball((x, -0.997, z), (0.852, 0.18, 0.794), POWDER)
    for s in [-1, 1]:
        q = z + 1.247 * s
        g.box((0, -0.912, q), (86, 0.187, 0.124), IRON)
        g.box((0, -0.816, q), (86.33, 0.072, 0.158), FROST)
        for x in [-43, 43]:
            g.line((x, -1.369, q), (x, 0.42, q), 0.211, BEAM)
            g.line((x * 0.963, -1.197, q), (x, 0.261, q), 0.153, BEAM)
        g.box((43 * s, 0.351, z), (0.372, 0.411, 4.117), RED)
        g.box((43 * s, 0.597, z), (0.402, 0.138, 4.21), POWDER)
    x = 35.47
    for s in [-1, 1]:
        for u in [x + 3.49, x - 3.49]:
            for radius, offset, mat in [
                (0.744, 0, IRON),
                (0.613, 0.108, RED),
                (0.232, 0.231, BEAM),
            ]:
                hub = vec(u, -0.06, z + s * (1.247 + offset))
                rim = [
                    hub + vec(radius * cos(a), radius * sin(a), 0)
                    for a in np.arange(24) * pi / 12
                ]
                g.face(rim, mat, reverse=s < 0)
                for v1, v2 in zip(rim, rim[1:] + rim[:1]):
                    end = vec(0, 0, s * 0.147)
                    g.face((v1, v2, v2 - end, v1 - end), mat, 0.371)
            for j in range(9):
                a = j * 2 * pi / 9
                v = vec(u, -0.06, z + s * 1.461)
                g.line(v, v + 0.626 * vec(cos(a), sin(a), 0), 0.046, IRON)
    g.box((x, 0.672, z), (10.58, 0.415, 4.09), IRON)
    g.box((x, 2.563, z), (10.01, 3.361, 3.577), RED)
    for a in np.arange(-4.94, 5, 0.252):
        g.box((x + a, 2.563, z - 1.84), (0.234, 3.36, 0.131), RED)
    for s in [-1, 1]:
        for a in [4.87, 1.73]:
            g.box((x + a * s, 2.566, z - 1.978), (0.164, 3.373, 0.152), BEAM)
        window(g, x + 3.383 * s, 3.04, z - 1.929, 1.577, 1.399, lit=s == 1)
        g.box((x + 0.757 * s, 2.491, z - 1.921), (1.459, 3.242, 0.171), TEAL)
        g.box(
            (x + 0.757 * s, 2.491, z - 2.086),
            (0.159, 3.379, 0.114),
            BEAM,
            roll=-0.396 * s,
        )
    g.box((x, 4.284, z), (10.545, 0.211, 4.128), BLUE)
    g.box((x, 4.466, z), (10.558, 0.197, 4.16), POWDER)
    g.box((x, 4.581, z), (10.517, 0.161, 3.566), POWDER)
    wreath(g, x, 2.547, z - 2.167, 1.056)
    w.add(g)
