"""B24. Winter Line continues around a wooded point to a small boat landing.

The mountains take their contours from the right-hand window at Nervatnet.
The village, animals, railway branch and boathouse are miniature inventions.
"""

import json
import random
from math import atan, cos, hypot, pi, sin

import numpy as np
from bank import vec
from harbour import cottage, lamp, star, window, wreath
from miniatures import (
    BEAM,
    BERRY,
    CREAM,
    GOLD,
    LAMP,
    OCHRE,
    POWDER,
    RED,
    ROCK,
    SHADOW,
    SNOWCAP,
    TEAL,
    WATER,
    WOOD,
    Model,
    Set,
    berry_bush,
    crossing,
    ramp,
    site,
    spruce,
    tall_fir,
)
from window_seat import SOURCE
from winter_line import fishing_village, shore, skerries, walkway, woods

PROFILE = SOURCE / "sets/nervatnet.json"
DURATION = 90
LANDING = site(77.8, 93, WATER)
TURN = -0.255


def ridges():
    """Fit the terrain to the same felt relief, allowing for the width of the set."""
    data = json.loads(PROFILE.read_text())
    begin, end, step = data["samples"]
    x = np.arange(begin, end + 1, step)
    shapes = []
    for i, band in enumerate(data["layers"]):
        # Lift the snowy ridges to read against the evening sky. Wind the
        # wooded shoreline down to the water, with a channel between the arms.
        height = np.array(band["crest"]) * (1.48, 1.52, 1.46, 1.14, 0.83)[i]
        height = np.maximum(height, [14, 14, 12, 9, 11][i])
        shapes.append((band["distance"], np.column_stack((x, 300.24 - height))))
    return shapes


def coast(x, z):
    """One continuous height field for both sides of the minute mark."""
    t, d = crossing(x, z)
    meadow = shore(x, z)
    # Wind-carved drifts descend to the new shore. The original animals
    # and every tree behind their clearing stay on the original ground.
    level = (
        -1.36
        - 0.469 * d
        + 0.42 * np.sin(t * 0.73 - 0.8)
        + 0.55 * np.cos(0.26 * d + 0.39 * t)
    )
    level += 0.28 * np.sin(
        0.44 * x - 0.67 * z + 0.7 * np.cos(x * 0.78)
    ) + 0.17 * np.cos(0.78 * x + z * 0.93)
    level += 0.065 * np.sin(x * 2.0 + z * 1.7)
    level += (
        7.2 * np.exp(-(((t - 67.4) / 1.9) ** 2))
        + 4.9 * np.exp(-(((t - 72.0) / 1.35) ** 2))
        + 5.25 * np.exp(-(((t - 83.3) / 1.58) ** 2))
    ) * np.exp(-(((d - 31) / 9.8) ** 2))
    bay = meadow + ramp(t, 63.7, 69.4) * (level - meadow)
    bay += ramp(t, 83.7, 90.7) * (meadow - bay)
    # Carry the near bank below the sill, even where a gully crosses the
    # first row of the mesh. Avoid a sliver of lake underneath floating snow.
    return bay + (1 - ramp(d, 7, 12)) * np.minimum(0, -0.49 * d - bay)


def stand(at, depth):
    x, _, z = site(at, depth)
    return vec(x, coast(x, z), z)


def point(world, stand=stand):
    rng = random.Random(146813)
    u = rng.uniform
    for j, (t, d, h, w) in enumerate(
        [
            (63.28, 32, 6.47, 1.5),
            (64.38, 28, 10.1, 2.48),
            (65.13, 33, 13.8, 3.35),
            (66.46, 31, 9.9, 2.68),
            (67.66, 29.9, 7.83, 1.65),
            (68.06, 32, 5.99, 1.34),
            (71.82, 30.25, 4.27, 1.15),
            (72.24, 32, 2.84, 0.73),
            (83.34, 30.62, 6.73, 1.71),
            (84.16, 32.4, 4.34, 0.98),
            (86.91, 27.4, 7.7, 1.98),
            (87.34, 31.2, 8.75, 1.93),
            (88.13, 34, 12.09, 3.14),
            (89.34, 27, 7.92, 1.62),
            (90.32, 32, 11.87, 2.62),
            (92.02, 30, 12.41, 2.86),
            (92.84, 31.7, 9.87, 2.09),
            (94.46, 28.76, 6.55, 1.52),
        ]
    ):
        root = stand(t, d)
        if root[1] > WATER:
            tall_fir(world, root, h, w, 15387 + j, u(0.78, 0.98))
    for j in range(100):
        at = u(64, 68) if j < 32 else u(86, 98)
        d = u(37, 78)
        root = stand(at, d)
        if root[1] > WATER + 0.16:
            h = u(4.2, 14.34)
            spruce(
                world, root, h, h * u(0.19, 0.32), 27810 + j, u(0.64, 0.93), int(d < 55)
            )
    for j, (t, d, h) in enumerate(
        [
            (63.88, 22.8, 1.61),
            (65.57, 24.13, 1.54),
            (67.27, 22.91, 2.71),
            (71.78, 24.1, 2.0),
            (80.4, 23.63, 1.3),
            (84.88, 24, 2.37),
            (87.2, 25, 2.49),
            (88.44, 23.65, 2.17),
            (90.65, 24, 1.86),
        ]
    ):
        root = stand(t, d)
        if root[1] > WATER:
            berry_bush(world, root, h, 18213 + j)
    # A short split-rail fence along the path down to the water.
    g = Model(vec(0, 0, 0), 28045)
    prev = None
    for j, t in enumerate(np.arange(62.92, 70.86, 0.51)):
        p = stand(t, 24.68 + 0.39 * sin(t * 0.96))
        g.line(p - vec(0, 0.37, 0), p + vec(0.064, 1.38, 0), 0.12, BEAM, 0.096)
        g.ball(p + vec(0.062, 1.39, 0), (0.174, 0.11, 0.167), POWDER)
        if prev is not None:
            for h in (0.46, 1.02):
                a, b = [pt + vec(0, h, -0.075) for pt in [prev, p]]
                g.line(a, b, 0.068, WOOD)
                g.line(a + vec(0, 0.08, 0), b + vec(0, 0.08, 0), 0.076, POWDER, 0.068)
        prev = p
    world.add(g)
    for t, d in [(66.12, 24.95), (86.49, 26.64)]:
        p = stand(t, d)
        g = Model(p, 3255)
        lamp(g, 0, 0, 0, 0.78)
        world.pool(p + vec(0, 0.84, 0), 4.55, 0.91)
        world.add(g)


def islet(x, z):
    # Distance in the local frame of the jetty. The threshold is at (0,0).
    dx, dz = x - LANDING[0], z - LANDING[2]
    u = dx * cos(TURN) + dz * sin(TURN)
    v = -dx * sin(TURN) + dz * cos(TURN)
    shape = 1.0 - ((u - 3.1) / 34.1) ** 2 - ((v - 15.3) / 17.1) ** 2
    ridge = (
        3.69 * shape
        + 0.117 * (v - 10.8)
        + 0.47 * np.sin(u * 0.51 + v * 0.32)
        + 0.3 * np.sin(v * 0.71)
    )
    ridge += 1.2 * np.exp(-(((u + 16) / 7.4) ** 2))
    h = WATER + ridge - 9.8 * np.maximum(0.14 - shape, 0.0)
    deck = np.maximum(np.maximum(-u - 5.7, u - 9.17), np.maximum(-v - 1.3, v - 8.8))
    home = np.hypot(u - 13.3, v - 16.8)
    h += (WATER + 1.51 - h) * (1 - ramp(deck, 0, 3.15))
    h += (WATER + 4.14 - h) * (1 - ramp(home, 5.2, 8.33))
    return h + 0.08 * np.sin(x * 1.6 - z * 2) + 0.067 * np.cos(x * 2.1 + z * 0.87)


def boathouse(world):
    """Carved doors, a glowing loft star, a drifted roof and piled firewood."""
    p = LANDING + vec(0, 1.55, 0)
    g = Model(p, 7723, TURN)
    w, d, eave, pitch = 5.22, 8.6, 4.53, 0.73
    peak = eave + w * pitch
    g.prism([(-w, -0.42), (w, -0.42), (w, eave), (0, peak), (-w, eave)], 0, d, RED)
    for x in np.arange(-w + 0.13, w, 0.275):
        h = peak - abs(x) * pitch
        g.box((x, h / 2 - 0.14, -0.07), (0.254, h + 0.2, 0.134), RED)
        g.box((x - 0.11, h / 2, -0.145), (0.047, h, 0.07), RED)
    for sign in [-1, 1]:
        for v in np.arange(0.18, d, 0.34):
            g.box((sign * w, eave / 2 - 0.12, v), (0.12, eave + 0.18, 0.317), RED)
        g.box((sign * w, eave / 2, 0), (0.24, eave, 0.29), CREAM)
        # Two large sliding doors with white bracing, just below the loft.
        x = sign * 1.5
        g.box((x, 1.93, -0.16), (3.05, 4.03, 0.18), SHADOW)
        for a in range(13):
            g.box((x + 0.224 * (a - 6), 1.92, -0.29), (0.21, 3.78, 0.12), TEAL)
        for h in (0.34, 3.52):
            g.box((x, h, -0.36), (2.91, 0.184, 0.12), CREAM)
        g.box((x, 1.93, -0.37), (4.21, 0.154, 0.13), CREAM, sign * 0.84)
        g.box((3.11 * sign, 2.0, -0.32), (0.26, 4.35, 0.36), CREAM)
        g.box((0.14 * sign, 2.0, -0.42), (0.136, 3.93, 0.14), CREAM)
        g.ball((0.37 * sign, 1.71, -0.51), 0.089, OCHRE)
        window(g, sign * 4.16, 2.31, -0.18, 1.14, 1.61)
        world.pool(g.at((sign * 4.12, 0.48, -0.91)), 2.26, 0.82)
        if sign > 0:
            for z in (2.12, 6.48):
                window(g, w + 0.04, 2.41, z, 1.35, 1.57, True)
        # A layer of overlapping hand shingles below the snow overhang.
        reach = w + 0.64
        mid = reach * 0.5
        span = hypot(reach, reach * pitch)
        roll = -sign * atan(pitch)
        g.box(
            (mid * sign, peak - pitch * mid, d * 0.5),
            (span, 0.34, d + 1.53),
            BEAM,
            roll,
        )
        g.box(
            (mid * sign, peak - pitch * mid + 0.36, d * 0.5),
            (span + 0.13, 0.45, d + 1.57),
            SNOWCAP,
            roll,
        )
        for i in range(55):
            t = (i + 0.5) / 55
            u = reach * t
            h = peak - pitch * u
            g.ball(
                (sign * u, h + 0.48, -0.81),
                (0.22, g.r.uniform(0.16, 0.32), 0.24),
                POWDER,
            )
            if i % 4 == 1:
                g.line(
                    (sign * u, h + 0.14, -0.84),
                    (sign * u, h - g.r.uniform(0.23, 0.56), -0.84),
                    0.055,
                    POWDER,
                    0.013,
                )
        g.garland(
            (0, peak - 0.14, -0.91),
            (reach * sign, peak - reach * pitch - 0.14, -0.91),
            19,
            0.09,
            0.059,
        )
    g.box((0, 4.11, -0.38), (6.58, 0.29, 0.38), CREAM)
    g.box((0, 4.31, -0.41), (6.79, 0.156, 0.51), SNOWCAP)
    wreath(g, 0, 3.04, -0.68, 0.69)
    # The light sits inside a round loft window with a deep wooden lining.
    for j in range(32):
        a, b = j * pi / 16, (j + 1) * pi / 16
        for r, depth, thickness, m in [
            (1.18, -0.206, 0.14, CREAM),
            (1.03, -0.23, 0.08, WOOD),
        ]:
            g.line(
                (r * cos(a), 6.07 + r * sin(a), depth),
                (r * cos(b), 6.07 + r * sin(b), depth),
                thickness,
                m,
            )
        g.face(
            [
                (0, 6.07, -0.197),
                (1.06 * cos(b), 6.07 + 1.06 * sin(b), -0.197),
                (1.06 * cos(a), 6.07 + 1.06 * sin(a), -0.197),
            ],
            SHADOW,
        )
    star(g, (0, 6.07, -0.322), 0.932, LAMP)
    # Each log has a bark cylinder and two lighter cut faces.
    for z in (0.04, 0.94):
        g.box((7.22, 0, z), (3.34, 0.24, 0.22), BEAM)
    for level, n in enumerate([9, 8, 7, 6]):
        for i in range(n):
            x = 5.82 + 0.35 * i + 0.156 * level
            z = -0.32 + g.r.uniform(-0.09, 0.09)
            y = 0.28 + 0.293 * level
            g.line((x, y, z), (x, y, z + 1.6), 0.17, WOOD)
            g.ball((x, y, z - 0.01), (0.146, 0.146, 0.023), OCHRE)
        if level == 3:
            g.box((7.19, 1.4, 0.36), (2.49, 0.186, 1.64), SNOWCAP)
    world.add(g)


def parcels(g):
    """At the end of the landing someone has left presents on a wooden sled."""
    x, y, z = -7.12, 1.49, -9.32
    for sign in (-1, 1):
        rail = z + sign * 0.58
        for a, b, h, k in [
            (-1.61, 1.27, 0.09, 0.09),
            (1.27, 1.57, 0.09, 0.24),
            (1.57, 1.78, 0.24, 0.59),
        ]:
            g.line((x + a, y + h, rail), (x + b, y + k, rail), 0.079, BERRY)
        for a in (-1.14, 0.94):
            g.line((x + a, y + 0.04, rail), (x + a, y + 0.47, rail), 0.073, BERRY)
    for j in range(6):
        g.box((x, y + 0.48, z + 0.236 * (j - 2.5)), (3.15, 0.114, 0.217), OCHRE)
    for offset, size, h, box, ribbon in [
        (-0.61, 1.32, 1.27, RED, GOLD),
        (0.74, 0.97, 0.87, TEAL, CREAM),
    ]:
        root = x + offset
        top = y + 0.55 + h
        p = (root, top - 0.5 * h, z)
        g.box(p, (size, h, size), box)
        g.box((root, top - 0.112, z), (size + 0.07, 0.224, size + 0.07), box)
        g.box(p, (0.154, h + 0.05, size + 0.09), ribbon)
        g.box(p, (size + 0.09, h + 0.05, 0.154), ribbon)
        for sign in [-1, 1]:
            g.line(
                (root, top + 0.046, z),
                (root + sign * 0.29, top + 0.195, z),
                0.046,
                ribbon,
                0.094,
            )


def pier(world):
    """A line of lamps mirrored in the little strip of open water."""
    g = Model(LANDING, 952, TURN)
    for j in range(31):
        z = -0.38 * j
        g.box((0, 1.30, z), (7.4, 0.23, 0.365), WOOD)
        g.box((0, 1.49, z), (7.45, 0.162, 0.383), SNOWCAP)
    for i in range(4):
        x = -3.49
        z = -10.94 + i * 3.38
        for sign in (-1, 1):
            g.line((sign * x, -0.73, z), (sign * x, 2.24, z), 0.218, WOOD)
            g.ball((sign * x, 2.25, z), (0.284, 0.18, 0.274), POWDER)
        g.box((0, 1.01, z), (7.89, 0.42, 0.49), BEAM)
    # A short float with lanterns to the left, a round red lifebuoy and a rope.
    for j in range(40):
        x = -3.88 - 0.38 * j
        g.box((x, 1.29, -9.48), (0.36, 0.21, 3.32), WOOD)
        g.box((x, 1.46, -9.48), (0.391, 0.154, 3.34), SNOWCAP)
    prev = None
    for x in (-18.58, -14.92, -11.26, -7.60, -3.94):
        g.line((x, -1, -10.89), (x, 2.34, -10.89), 0.19, BEAM)
        g.line((x, -1, -8.07), (x, 2.33, -8.07), 0.18, BEAM)
        g.ball((x, 2.35, -10.89), (0.247, 0.136, 0.253), POWDER)
        if prev is not None:
            g.garland((prev, 2.43, -10.89), (x, 2.43, -10.89), 9, 0.23, 0.051)
        prev = x
    g.box((-11.21, 1.1, -10.91), (15.18, 0.38, 0.37), BEAM)
    for x in (-18.49, -10.62, -3.57):
        lamp(g, x, 1.44, -9.87, 0.91)
        world.pool(g.at((x, 1.64, -9.87)), 3.56, 0.94)
    for i in range(38):
        a = 0.05263 * pi * i
        g.ball(
            (-13.4 + 0.59 * cos(a), 1.36 + 0.59 * sin(a), -11.37),
            0.166,
            CREAM if i % 10 < 3 else BERRY,
        )
    parcels(g)
    world.add(g)


def landing(world):
    world.landscape(islet, 69, 87, 148, 0.29)
    boathouse(world)
    pier(world)
    local = Model(LANDING, 19378, TURN)
    u = local.r.uniform

    def root(x, z):
        a, _, b = local.at((x, 0, z))
        return vec(a, islet(a, b), b)

    cottage(world, root(13.3, 13.95), 8724, 0.126, 1.05, OCHRE, 1, True, True, 0.96)
    for j, (x, z, h) in enumerate(
        [
            (-9, 3.22, 10.45),
            (-12.7, 6.98, 6.6),
            (-16.5, 4.68, 8.5),
            (-23.7, 10.76, 5.1),
            (7.67, 7.1, 7.3),
            (20.17, 10.62, 11.62),
            (22.41, 13.32, 9.83),
            (25.0, 9.11, 5.05),
            (29, 14.4, 6.8),
        ]
    ):
        p = root(x, z)
        if p[1] > WATER:
            spruce(world, p, h, h * u(0.19, 0.286), 16572 + j, 0.88, 2, j == 0)
    for j in range(46):
        x, z = u(-26, 31), u(15.0, 29.6)
        p = root(x, z)
        if p[1] < WATER + 0.2 or (5 < x < 20 and z < 24):
            continue
        h = u(5, 15)
        spruce(
            world, p, h, h * u(0.19, 0.267), 9900 + j, u(0.71, 0.95), int(j % 3 == 2)
        )
    for _ in range(390):
        x, z = u(-32, 36), u(-4, 29)
        p = root(x, z)
        if abs(p[1] - WATER) > 0.91 or abs(x) < 5:
            continue
        r = u(0.32, 1.33)
        local.ball((x, p[1] - WATER, z), (1.4 * r, 0.66 * r, r), ROCK)
        local.ball(
            (x, p[1] - WATER + 0.52 * r, z), (1.34 * r, 0.31 * r, 0.91 * r), POWDER
        )
    world.add(local)


def design():
    world = Set("B21")
    world.landscape(coast, -10, 104, 168)
    skerries(world)
    woods(world, stand)
    walkway(world)
    fishing_village(world)
    point(world)
    landing(world)
    return world
