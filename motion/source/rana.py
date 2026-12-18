"""The first glimpse of the river from Pip's window, 00:00:45–00:01:15.

We hold the bearing at the two taps. The miniature follows the near bank on
a tangent, looking across to a line of spruces and two groups of cottages.
"""

import json
from math import cos, sin
from random import Random

import numpy as np
from harbour import cottage, lamp
from miniatures import (
    BLUE,
    CREAM,
    OCHRE,
    POWDER,
    RED,
    ROCK,
    WATER,
    WOOD,
    Model,
    Set,
    crossing,
    ramp,
    site,
    spruce,
    tall_fir,
)
from window_seat import SOURCE, VX

PROFILE = SOURCE / "sets/rana.json"
HOUSES = (
    # Centre crossing in seconds, depth in metres, yaw, size, paint, storeys.
    (-10.7, 169, -0.46, 0.85, CREAM, 1),
    (-5.8, 144, -0.16, 0.91, OCHRE, 2),
    (-1.03, 125, -0.31, 1.14, RED, 1),
    (0.72, 162, 0.58, 1.04, BLUE, 2),
    (3.63, 136, 0.21, 0.96, CREAM, 1),
    # Give the antlers an uninterrupted patch of dark spruce as they grow.
    (2.28, 207, -0.50, 0.88, RED, 1),
    (34.9, 175, -0.54, 0.97, RED, 1),
    (37.46, 161, -0.25, 1.17, OCHRE, 2),
    (40.18, 171, 0.23, 1.07, CREAM, 1),
    (43.71, 183, 0.31, 1.08, RED, 1),
)


def ridges():
    data = json.loads(PROFILE.read_text())
    lo, hi, step = data["samples"]
    x = np.arange(lo, hi + 1, step)
    folds = []
    for scale, band in zip((1.85, 1.61, 1.36, 1.18, 0.71), data["layers"], strict=True):
        h = scale * np.asarray(band["crest"])
        folds.append((band["distance"], np.column_stack((x, 300.24 - h))))
    return folds


def waterline(t):
    return (
        179
        - 65 * np.exp(-(((t + 1) / 9.2) ** 2))
        - 32 * np.exp(-(((t - 37) / 7.1) ** 2))
        + 5.2 * np.sin(0.42 * t)
        + 1.8 * np.sin(1.1 * t + 1)
    )


def bank(x, z):
    t, depth = crossing(x, z)
    u = depth - waterline(t)
    ridge = 1.3 * np.cos(0.24 * t + z * 0.12) + 0.9 * np.sin(0.21 * x + z * 0.075)
    height = (
        0.49 * np.minimum(u, 5)
        + 0.103 * np.maximum(u - 5, 0)
        + ridge * (0.19 + 0.77 * ramp(u, 16, 38))
        + 0.17 * np.sin(x * 0.87 - z)
        + 0.11 * np.sin(z * 1.17 + x * 1.07)
        + 0.068 * np.cos(x * 2.3)
    )
    height += ramp(depth, 198, 238) * (
        6.4 + 3.1 * np.sin(t * 0.21) + 1.4 * np.cos(x * 0.27 + z * 0.12)
    )
    # Grade small plots for the cottages while preserving the shape of the bank.
    for a, d, _, scale, _, _ in HOUSES:
        dist = np.hypot((t - a) * VX, depth - d - 3.2 * scale)
        sill = 2.23 + 0.105 * (d - waterline(a))
        height += (sill - height) * ramp(dist, 11.3 * scale, 6.6 * scale)
    # Let the banks close in at the ends of the shot. Beyond the second
    # row of trees the far bank runs down the back of a rounded ridge.
    near = (
        0.31 * (19 - depth)
        + 0.31 * np.sin(x * 0.38 + z * 0.51)
        + 8.68 * np.exp(-(((t + 1.94) / 3.04) ** 2))
        + 9.3 * np.exp(-(((t - 32.2) / 3.57) ** 2))
    )
    return WATER + np.maximum(near, height - np.maximum(0, depth - 238) ** 2 * 0.094)


def foot(t, d):
    p = site(t, d)
    p[1] = bank(p[0], p[2])
    return p


def grove(world):
    rng = Random(50772)
    u = rng.uniform
    for i in range(701):
        t = u(-22, 53)
        d = waterline(t) + u(3.2, 73)
        if d > 238 or any(
            np.hypot((t - a) * VX, d - depth - 2) < 9 * scale
            or (abs(t - a) < 0.82 * scale and d < depth)
            for a, depth, _, scale, _, _ in HOUSES
        ):
            continue
        p = foot(t, d)
        if p[1] < WATER + 0.8:
            continue
        h = u(4.5, 14.7) * (0.85 + 0.19 * sin(t * 0.67) + 0.11 * cos(t * 1.8))
        spruce(world, p, h, u(0.158, 0.26) * h, i + 6100, u(0.4, 0.87), 0)
    for i, (t, d, h) in enumerate([(-2.98, 130, 7.7), (35.96, 158, 5.82)]):
        spruce(world, foot(t, d), h, 0.24 * h, 8118 + i, 0.81, 1, festive=True)
    for i, (t, d, h) in enumerate(
        [
            (-5.1, 33, 7.8),
            (-3.3, 35, 11.69),
            (-1.25, 35, 8.45),
            (-0.03, 37, 5.63),
            (29.8, 32, 4.28),
            (31.3, 34, 9.7),
            (32.89, 31, 12.18),
            (33.32, 37, 10.13),
            (34.81, 29, 5.34),
        ]
    ):
        p = foot(t, d)
        if p[1] > WATER + 0.52:
            tall_fir(world, p, h, h * u(0.16, 0.23), 7044 + i, 0.87)


def shelf(world):
    stone = Model(site(15, 0), 922)
    u = stone.r.uniform
    for _ in range(510):
        t = u(-16, 47)
        d = waterline(t) + u(-1.6, 0.85)
        p = site(t, d, WATER + u(-0.28, 0.17)) - stone.origin
        r = u(0.28, 1.46)
        stone.ball(p, (r, 0.67 * r, 0.84 * r), ROCK)
        stone.ball(p + (0, 0.44 * r, 0), (r * 0.87, 0.35 * r, r * 0.75), POWDER)
    world.add(stone)
    for t in (0, 36.24):
        pier = Model(site(t, waterline(t), WATER + 1.71), 8214)
        for i in range(42):
            z = 3.7 - i * 0.31
            pier.box((0, -0.08, z), (3.14, 0.28, 0.3), WOOD)
            pier.box((0, 0.067, z), (3.14, 0.081, 0.318), POWDER)
        for side in (-1.49, 1.49):
            for z in (-8.8, -5.7, -2.6, 0.5, 3.4):
                pier.line((side, -2.4, z), (side, 0.86, z), 0.129, WOOD)
                pier.ball((side, 0.91, z), (0.2, 0.13, 0.19), POWDER)
        lamp(pier, -1.36, 0.1, -8.43, 0.93)
        world.pool(pier.at((-1.36, 0.19, -8.43)), 3.2, 0.91)
        world.add(pier)


def design(*, surface=bank, limits=(-30, 62)):
    world = Set("B21")
    world.landscape(surface, *limits, 259, 0.59)
    for j, (t, d, yaw, scale, paint, floors) in enumerate(HOUSES):
        cottage(
            world,
            foot(t, d),
            4375 + j,
            yaw,
            scale,
            paint,
            floors,
            festive=j in (2, 7),
            smoke=j in (1, 2, 5, 7, 9),
        )
    grove(world)
    shelf(world)
    return world
