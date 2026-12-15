"""B20, The quiet minute, and B21, Lamplight. A strip of shore, tidal inlet and clearing.

Run with the B19 environment from the repository root:
    python motion/source/winter_line.py --output motion/B20-the-quiet-minute.mp4
    python motion/source/winter_line.py --view B21 --width 1920 --duration 36 --output B21-review.mp4
The timetable is in seconds. Only the train moves from one stop to the next.
"""

import random
import subprocess
from math import cos, sin
from time import monotonic

import numpy as np
from bank import vec
from harbour import beacon, belfry, boat, cottage, lamp, quay, viaduct
from miniatures import (
    CREAM,
    OCHRE,
    POWDER,
    RED,
    ROCK,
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
from window_seat import FPS, VX

SECONDS = 60
SPAN_CENTER = (-213, 110)
SPAN_ANGLE = 0.531


def shore(x, z):
    """Shared surface for the snow, planted trees, buildings and animal marks."""
    t, d = crossing(x, z)

    def squash(a):
        return np.exp(-a * a)

    # A tree-lined downhill approach, descending into a pair of small gullies.
    wood = -0.224 * d - 1.1 - 0.014 * np.maximum(d - 45.0, 0) ** 2
    wood -= 2.55 * squash((t - 4.5) / 1.12) + 1.35 * squash((t - 10.2) / 0.95)
    # The snow edge at the inlet stays beyond the fast strip by the wheels.
    # Two low spits break up the open water and give a depth cue.
    low = -0.414 * d - 0.97 + 0.58 * np.cos(0.42 * t)
    low += (
        3.63 * squash((t - 19.7) / 2.56)
        + 3.47 * squash((t - 28.5) / 2.06)
        + 2.9 * squash((t - 38.6) / 1.52)
    ) * squash((d - 21.4) / 6.8)
    wood += ramp(t, 11.0, 15.4) * (low - wood)
    # The train passes behind the outcrop and follows a level meadow across it.
    meadow = -7.54 + 0.145 * np.maximum(28.0 - d, 0) + 0.11 * np.maximum(d - 46, 0)
    meadow += (
        1.74 * np.sin(0.34 * t + 0.13 * d) * ramp(d, 46, 67)
        - 0.017 * np.maximum(d - 72.0, 0) ** 2
    )
    meadow += 1.13 * np.sin(2.2 * t - 0.331 * d) * ramp(33.0 - d, 5, 23)
    bank = wood + ramp(t, 42.6, 48.1) * (meadow - wood)
    # One broad island with higher stone shelves behind the quay.
    land = (
        1 - ((x + 142.0) / 55.0) ** 2 - ((z - 138.0 - 0.10 * (x + 141.0)) / 28.0) ** 2
    )
    hill = -12.61 + 0.122 * (z - 114) + 1.14 * np.sin(0.112 * x - 0.43)
    hill -= 27.0 * np.maximum(0.17 - land, 0)
    hill -= 0.05 * np.maximum(117 - z, 0) ** 2
    # The two granite abutments leave room for every arch. Bury the approach
    # rails in spruce at each end of the branch.
    dx = x - SPAN_CENTER[0]
    dz = z - SPAN_CENTER[1]
    along = dx * cos(SPAN_ANGLE) + dz * sin(SPAN_ANGLE)
    across = dz * cos(SPAN_ANGLE) - dx * sin(SPAN_ANGLE)
    rock = -3.57 - 0.16 * np.maximum(abs(along) - 34.0, 0) - 0.031 * across**2
    rock -= (
        2.24 * np.maximum(31 - abs(along), 0)
        + 0.039 * np.maximum(abs(along) - 42, 0) ** 2
    )
    point = -7.2 + 0.045 * (z - 84.0) + 0.24 * np.cos(0.39 * x)
    point -= 0.021 * (np.maximum(abs(x + 256.0) - 7.0, 0) ** 2 + 0.32 * (z - 87) ** 2)
    point -= 0.081 * np.maximum(74.0 - z + 0.19 * (x + 258.0), 0) ** 2
    height = np.maximum(np.maximum(bank, point), np.maximum(hill, rock))
    # The inlet narrows under the outer spans. Cut the water channel before
    # meshing, so neither snow nor boulders accidentally fill an arch.
    channel = (
        WATER
        - 3.43
        + 3.17 * np.maximum(abs(along) - 26.92, 0)
        + 0.064 * np.maximum(abs(across) - 6.4, 0) ** 2
    )
    height = np.minimum(height, channel)
    # Real geometry on three scales. Quiet the surface where the hooves land.
    pasture = (
        ramp(t, 48.7, 50.4)
        * (1 - ramp(t, 54.7, 56.7))
        * ramp(d, 25, 31)
        * (1 - ramp(d, 44, 50))
    )
    # Bend one band of noise by a second, slower one to avoid long furrows.
    u = x + 1.43 * np.sin(0.66 * z + 0.41 * x) + 0.62 * np.sin(0.76 * x - 0.38 * z)
    v = z + 1.19 * np.cos(0.41 * x - 0.72 * z) + 0.48 * np.cos(0.53 * z + 0.69 * x)
    drifts = (
        0.23 * np.sin(0.54 * u - 0.31 * v)
        + 0.15 * np.sin(0.91 * u + 0.42 * v)
        + 0.14 * np.cos(v * 0.74)
    )
    flecks = (
        0.046 * np.sin(1.04 * u + 2.1 * z)
        + 0.037 * np.sin(2.98 * x - 1.77 * v)
        + 0.027 * np.cos(3.18 * u + 2.7 * v)
    )
    height += (drifts + flecks) * (1.0 - 0.98 * pasture)
    # A level terrace in front of the door, cut into the headland.
    for cx, cz, r, h in [
        (-257.3, 83.5, 7.8, -7.16),
        (-248, 88, 4.1, -5.21),
        (-273.4, 93, 5.0, -9.51),
    ]:
        radius = (x - cx) ** 2 + (z - cz) ** 2
        flat = 1.0 - ramp(radius, r * r, (r + 3.0) ** 2)
        height += flat * (h + drifts * 0.18 - height)
    return height


def planted(x, z):
    return vec(x, float(shore(x, z)), z)


def ground(t, d):
    x, _, z = site(t, d)
    return planted(x, z)


def woods(world, stand=ground):
    """Plant the established woodland layout on this cut of the bank."""
    rng = random.Random(71836)
    u = rng.uniform
    # Tallest leaders punctuate the beginning and end. In between them, leave
    # gaps long enough to see the light on the fjord. Closest trunks are 23 m out.
    for j, (t, z, h, r) in enumerate(
        [
            (-2.75, 28, 10.1, 2.52),
            (-1.86, 33.9, 13.61, 2.62),
            (-0.64, 25.9, 11.82, 2.4),
            (0.13, 29.9, 8.25, 2.2),
            (0.88, 27.1, 5.4, 1.29),
            (2.32, 34.4, 12.96, 3.43),
            (2.89, 31, 9.6, 2.15),
            (3.63, 30, 6.8, 1.78),
            (5.57, 27, 7.42, 1.54),
            (6.35, 30, 12.55, 2.82),
            (7.16, 25.6, 11.74, 2.63),
            (7.86, 29.7, 9.15, 2.11),
            (8.67, 28, 6.46, 2.31),
            (9.57, 32, 8.12, 2.21),
            (11.1, 30, 8.4, 2.29),
            (12.03, 26.5, 11.25, 2.77),
            (12.96, 29, 8.45, 2.1),
            (13.8, 24.6, 6.93, 1.64),
            (14.48, 24, 4.47, 1.25),
            (44.57, 32, 6.81, 1.99),
            (45.6, 30.86, 11.23, 2.09),
            (46.7, 34.26, 13.09, 3.11),
            (47.35, 30.68, 9.71, 2.58),
            (48.16, 31.21, 7.08, 1.9),
            (48.83, 34.69, 4.46, 1.07),
            (56.67, 37.44, 4.51, 1.64),
            (57.46, 34.77, 7.54, 2.03),
            (58.3, 27.45, 11.64, 2.39),
            (59.09, 31.11, 10.3, 2.11),
            (60.02, 29.04, 13.93, 2.58),
            (61.32, 25.11, 6.64, 1.6),
            (61.91, 32.2, 8.24, 2.29),
            (62.64, 29.6, 10.93, 1.89),
        ]
    ):
        p = stand(t, z)
        if p[1] < WATER - 0.25:
            continue
        if j % 4 != 2 or h < 7:
            tall_fir(world, p, h, r, 1015 + j, u(0.79, 0.97))
        else:
            spruce(world, p, h, r, 2006 + j, u(0.72, 0.94), 2)
    for i, (at, h) in enumerate([(27.63, 3.14), (28.36, 4.01), (28.87, 2.47)]):
        p = stand(at, 26.3)
        tall_fir(world, p, h, 0.27 * h, 1453 + i)
    # Two old brass lights on the way to the village.
    for at, d in ((4.29, 29.4), (12.52, 24.84)):
        base = stand(at, d)
        lantern = Model(base, 1458)
        lamp(lantern, 0, 0, 0, 0.92)
        world.pool(base + vec(0, 0.67, 0), 4.7, 0.86)
        world.add(lantern)
    # Secondary stands. Plant by distance and vary crown shape with age.
    for start, end, z0, z1, n in [
        (-6, 14, 36, 49, 29),
        (43.2, 48.2, 36, 48, 9),
        (57.6, 66, 39, 48, 13),
        (43.2, 66, 54, 62, 32),
        (42, 67, 65, 83, 69),
    ]:
        for _ in range(n):
            t, d = u(start, end), u(z0, z1)
            # Sample the original meadow first. A tree lost to a later
            # inlet must still consume its draws or the whole grove changes.
            if ground(t, d)[1] < WATER + 0.1 or (3.7 < t < 5.5 or 9.66 < t < 11.5):
                continue
            h = u(4.46, 14.17)
            if 51.0 < t < 54.8:
                h *= 0.67
            width = h * u(0.17, 0.35)
            seed, snow = rng.randrange(20000), u(0.54, 0.95)
            p = stand(t, d)
            if p[1] >= WATER + 0.1:
                spruce(world, p, h, width, seed, snow, int(d < 67))
    for j, (at, d, h) in enumerate(
        [
            (-0.79, 19.51, 1.84),
            (1.01, 22.6, 2.55),
            (4.06, 20.7, 2.35),
            (5.34, 22.0, 2.96),
            (8.77, 20.6, 2.33),
            (12.92, 22.54, 2.97),
            (16.95, 23.01, 2.88),
            (20.41, 23.3, 1.3),
            (29.28, 23.84, 1.57),
            (37.13, 21.54, 1.34),
            (43.2, 24.5, 2.95),
            (46.56, 20.81, 2.62),
            (49.32, 23.79, 1.95),
            (55.47, 19.8, 2.24),
            (57.77, 21.2, 2.01),
            (59.61, 23.19, 2.28),
        ]
    ):
        p = stand(at, d)
        if p[1] > WATER:
            berry_bush(world, p, h, 7886 + j)
    # Bent, frost-tipped grasses. Arrange the tallest clumps beside the animals
    # and on the two approaches, leaving the silhouettes easy to read.
    for k, (at, z, h) in enumerate(
        [
            (-1.45, 21, 0.74),
            (1.72, 24, 1.24),
            (3.28, 23, 0.77),
            (5.91, 22, 1.03),
            (9.1, 24, 0.85),
            (10.62, 24, 1.1),
            (12.12, 23, 0.55),
            (18.99, 22, 0.6),
            (19.32, 23, 0.77),
            (28.45, 22, 0.56),
            (38.38, 22, 0.84),
            (47.86, 24, 0.83),
            (49.43, 29.9, 0.61),
            (50.64, 40.96, 0.42),
            (51.42, 29.03, 0.64),
            (53.79, 40.41, 0.39),
            (54.7, 29.3, 0.84),
            (55.4, 31.54, 0.75),
            (57.86, 25, 0.84),
            (59.12, 23, 0.95),
            (61.41, 24, 0.62),
        ]
    ):
        p = stand(at, z)
        g = Model(p, 1534 + k)
        r = g.r.uniform
        for j in range(18):
            a = r(0.0, 6.28)
            direction = vec(cos(a), 0, sin(a))
            length = h * r(0.45, 1.25)
            start = direction * r(0.02, 0.31) * h
            last = start - vec(0, 0.41, 0)
            for n in range(1, 7):
                u0 = n / 6
                q = start + length * (
                    direction * 0.92 * u0 + vec(0, 1.69 * u0 - 1.17 * u0 * u0, 0)
                )
                g.line(last, q, 0.023, WOOD, 0.014)
                if n >= 3 and g.r.random() < 0.81:
                    g.line(
                        last + vec(0, 0.027, 0),
                        q + vec(0, 0.028, 0),
                        0.036,
                        POWDER,
                        0.028,
                    )
                    g.ball(q + vec(0, 0.031, 0), r(0.021, 0.074), POWDER)
                last = q
        world.add(g)
    # Frosted fence following the bank beyond the grazing patch.
    fence = Model(vec(0, 0, 0), 128)
    last = None
    for at in np.arange(47.8, 57.94, 0.59):
        p = stand(at, 51.6 + 1.76 * sin(0.9 * at))
        fence.line(p - vec(0, 0.23, 0), p + vec(0.03, 1.31, 0), 0.114, WOOD, 0.099)
        fence.ball(p + vec(0.03, 1.34, 0), (0.177, 0.09, 0.171), POWDER)
        if last is not None:
            for y in (0.46, 0.94):
                a, b = [q + vec(0, y, -0.07) for q in (p, last)]
                fence.line(a, b, 0.087, WOOD)
                fence.line(a + vec(0, 0.093, 0), b + vec(0, 0.093, 0), 0.072, POWDER)
        last = p
    world.add(fence)


def fishing_village(world):
    rng = random.Random(886)
    u = rng.uniform
    # Three distinct rows. Vary the ridge angles so the amber side windows
    # become visible as we draw level with each house.
    for j, (x, z, yaw, k, m, f, festive) in enumerate(
        [
            (-103, 133, 0.32, 0.83, TEAL, 1, False),
            (-115, 129, 0.37, 1.01, RED, 2, True),
            (-128, 122, -0.07, 0.84, CREAM, 1, False),
            (-138, 118, 0.23, 0.97, RED, 1, True),
            (-152, 122, -0.28, 1.19, OCHRE, 2, True),
            (-167, 126, -0.49, 0.84, RED, 1, False),
            (-122, 142, -0.26, 1.05, OCHRE, 1, False),
            (-158, 140, 0.48, 0.89, CREAM, 1, False),
            (-173, 144, 0.23, 0.94, TEAL, 2, False),
            (-106, 147, 0.23, 1.11, RED, 1, False),
            (-248, 88, -0.4, 0.69, TEAL, 1, False),
            (-257.3, 83.5, 0.26, 1.11, RED, 1, True),
            (-273.4, 93, -0.62, 0.87, OCHRE, 2, True),
        ]
    ):
        cottage(
            world,
            planted(x, z),
            119 + j,
            yaw,
            k,
            m,
            f,
            festive,
            smoke=j in (1, 3, 4, 8, 11, 12),
            pitch=u(0.63, 0.89),
        )
    belfry(world, planted(-141, 143), -0.16)
    quay(world, vec(-138, WATER, 110.4), 0.034, 34)
    boat(world, -136, 103.1, -0.22, 0.93, 154)
    boat(world, -113, 112.7, 0.77, 0.63, 156, TEAL)
    viaduct(world, SPAN_CENTER, SPAN_ANGLE)
    # A simple decorated spruce beside the big front porch.
    for j, (x, z, h, w) in enumerate(
        [(-265.0, 79.0, 8.17, 2.72), (-145, 118, 6.52, 2.21), (-109, 135, 7.6, 2.29)]
    ):
        spruce(world, planted(x, z), h, w, 601 + j, 0.73, 2, True)
    for j, (x, z, h) in enumerate(
        [
            (-181, 121, 8),
            (-184, 124, 9),
            (-178, 130, 11),
            (-173, 117, 7),
            (-168, 137, 10),
            (-155, 137, 8),
            (-134, 139, 9),
            (-129, 134, 10),
            (-109, 143, 10),
            (-101, 128, 7),
            (-243, 95, 8),
            (-246, 93, 9),
            (-241, 97, 7),
            (-252, 86, 9),
            (-254, 94, 12),
            (-265, 96, 9),
            (-268, 90, 13),
            (-270, 81, 7),
            (-259, 93, 10),
            (-240, 99, 10),
        ]
    ):
        p = planted(x, z)
        if p[1] >= WATER:
            spruce(world, p, h, h * u(0.19, 0.3), 1800 + j, 0.8, 1 if z > 112 else 2)
    for i in range(48):
        p = planted(u(-193, -90), u(151.0, 162.0))
        if p[1] > WATER:
            h = u(6.3, 14.3)
            spruce(world, p, h, h * u(0.15, 0.26), 27915 + i, 0.74, 0)
    # Drifts under the porch and small shore trees between the dwellings.
    for j, (x, z, h) in enumerate(
        [
            (-244, 80, 3.45),
            (-245, 75, 5.14),
            (-242.4, 77.3, 6.71),
            (-243.1, 79, 2.8),
            (-236, 86, 4.91),
            (-239, 83, 5.93),
            (-266.9, 75, 4.2),
            (-269, 77, 5.38),
            (-154, 118, 3.41),
            (-161, 120, 5.23),
            (-127, 119, 4.26),
            (-177, 121, 6.36),
            (-182, 116, 5.72),
            (-177, 117, 3.9),
            (-106, 123, 6.64),
            (-102, 127, 5.3),
            (-144, 135, 9.62),
            (-164, 126, 4.74),
        ]
    ):
        p = planted(x, z)
        if p[1] > WATER + 0.24:
            tall_fir(world, p, h, h * 0.264, 883 + j, 0.91)
    for j, (x, z, h) in enumerate(
        [
            (-250, 77, 1.65),
            (-264, 77, 2.31),
            (-243, 73, 1.8),
            (-252, 73, 1.45),
            (-270, 77, 2.89),
            (-261, 75, 1.7),
        ]
    ):
        berry_bush(world, planted(x, z), h, 8813 + j)
    # Individual granite boulders break up the waterline at the two landfalls.
    for x0, x1, z0, z1 in [(-287, -232, 63, 119), (-190, -86, 98, 155)]:
        blocks = Model(vec(0, 0, 0), 840)
        for _ in range(1900):
            x, z = u(x0, x1), u(z0, z1)
            y = shore(x, z)
            if abs(y - WATER) > 1.46 or (-158 < x < -120 and 104 < z < 112):
                continue
            r = u(0.27, 1.47)
            blocks.ball((x, y - 0.2, z), (r * 1.42, r * 0.78, r * 1.1), ROCK)
            for j in range(5):
                k = u(0.41, 1.01)
                blocks.ball(
                    (
                        x + u(-0.62, 0.62) * r,
                        y + r * u(0.19, 0.52),
                        z + u(-0.5, 0.5) * r,
                    ),
                    (r * k * 1.25, r * k * 0.57, r * k),
                    POWDER,
                )
        world.add(blocks)


def walkway(world):
    # Lanterns by the cottage path and a small split-rail fence on the snow shelf.
    path = Model(vec(0, 0, 0), 12480)
    for x, z in [(-262.5, 77.4), (-249.2, 80.7)]:
        p = planted(x, z)
        lamp(path, x, p[1] - 0.1, z, 0.93)
        world.pool(p + vec(0, 0.6, 0), 5.19, 0.83)
    for x0, x1 in ((-266, -253), (-251, -244)):
        last = None
        for x in np.linspace(x0, x1, 1 + round((x1 - x0) / 2.1)):
            foot = planted(x, 76.5 + 0.18 * (x + 257) + 0.34 * sin(x * 0.81))
            path.line(foot - vec(0, 0.43, 0), foot + vec(0, 1.16, 0), 0.114, WOOD)
            path.ball(foot + vec(0, 1.17, 0), (0.221, 0.151, 0.236), POWDER)
            if last is not None:
                for h in [0.45, 0.89]:
                    a, b = (v + vec(0, h, -0.07) for v in [last, foot])
                    path.line(a, b, 0.096, WOOD)
                    path.line(a + vec(0, 0.111, 0), b + vec(0, 0.111, 0), 0.082, POWDER)
            last = foot
    world.add(path)


def skerries(world):
    # The first island disappears behind the right jamb; the far promontory
    # beyond the viaduct is seen again through a gap in the trees.
    for i, (cx, cz, rx, rz) in enumerate(
        [(103.0, 226.0, 62.0, 28.0), (-356.0, 267.0, 90.0, 36.0)]
    ):

        def land(x, z, cx=cx, cz=cz, rx=rx, rz=rz):
            hill = 1.0 - ((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2
            base = (
                WATER
                + 0.39
                + 4.84 * hill
                + 0.63 * np.cos(0.21 * x - 0.16 * z)
                + 0.31 * np.sin(0.38 * x + 0.73 * z)
            )
            return base - 7.71 * np.maximum(0.0, 0.062 - hill)

        world.landscape(land, (-cx - rx - 8.0) / VX, (-cx + rx + 8.0) / VX, 271, 0.62)
        rng = random.Random(61109 + i)
        rnd = rng.uniform
        if i == 0:
            beacon(world, vec(66, land(66, 221), 221))
        for j, (u, v) in enumerate([(-0.29, -0.43), (0.07, -0.5), (0.39, -0.28)]):
            x, z = cx + rx * u, cz + rz * v
            cottage(
                world,
                vec(x, land(x, z), z),
                301 + j,
                rnd(-0.5, 0.5),
                1.13,
                [RED, OCHRE, RED][j],
                1,
                True,
                False,
            )
        for j in range(76):
            x = cx + rnd(-rx, rx)
            z = cz + rnd(-0.07, 0.98) * rz
            y = land(x, z)
            if y < WATER + 0.19:
                continue
            h = rnd(6.3, 15.7)
            spruce(
                world, vec(x, y, z), h, h * rnd(0.19, 0.3), 4116 + i * 76 + j, 0.87, 0
            )


def design(edition="B20"):
    world = Set(edition)
    world.landscape(shore, -10, 73, 168)
    skerries(world)
    woods(world)
    walkway(world)
    fishing_village(world)
    return world


def encode_section(ff, ride, file, frames, start):
    """Cache only complete, lossless sections. Keep absolute frame indices."""
    partial = file.with_suffix(".part.mkv")
    cmd = [
        ff,
        "-nostdin",
        "-y",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-video_size",
        f"{ride.w}x{ride.h}",
        "-framerate",
        str(FPS),
        "-i",
        "-",
        "-c:v",
        "libx264rgb",
        "-crf",
        "0",
        "-preset",
        "ultrafast",
        "-g",
        "96",
        "-threads",
        "6",
        str(partial),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        try:
            for n in frames:
                proc.stdin.write(ride.render(n))
                if (n + 1) % 96 == 0:
                    print(
                        f"{(n + 1) / FPS:.0f}s of picture at {monotonic() - start:.1f}s elapsed",
                        flush=True,
                    )
        finally:
            proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Section encode failed")
    partial.replace(file)


def render():
    import argparse
    import hashlib
    import os
    import shutil
    from pathlib import Path
    from runpy import run_path
    from tempfile import TemporaryDirectory

    from herd import TAKE, Herd
    from journey import Ride
    from window_seat import ROOT, SOURCE, VIEWS

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--view", choices=["B20", "B21"], default="B20")
    parser.add_argument(
        "--duration",
        choices=range(6, SECONDS + 1, 6),
        type=int,
        default=SECONDS,
        help="End the review on a six-second section boundary",
    )
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--samples", type=int, default=56)
    parser.add_argument(
        "--inspect",
        nargs="+",
        type=float,
        help="Silent pose check at the requested times in seconds",
    )
    parser.add_argument(
        "--cache",
        type=Path,
        help="Keep lossless six-second sections here to resume or remix the shot",
    )
    parser.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    args = parser.parse_args()
    ff = shutil.which(args.ffmpeg)
    if not ff:
        parser.error("Provide FFmpeg with --ffmpeg")
    dst = args.output.resolve()
    if dst.exists():
        raise FileExistsError(dst)
    if args.width < 320 or args.width % 32 or args.samples < 1:
        parser.error(
            "Use a width divisible by 32 (at least 320), and a positive sample count."
        )
    if args.inspect and any(
        not 0 <= round(t * FPS) < SECONDS * FPS for t in args.inspect
    ):
        parser.error("Inspection times must be in the minute.")
    dst.parent.mkdir(exist_ok=True, parents=True)
    start = monotonic()
    ride = None

    def encode(file, frames):
        nonlocal ride
        if ride is None:
            ride = Ride(
                design(args.view), args.width, args.samples, SECONDS, Herd, args.view
            )
        encode_section(ff, ride, file, frames, start)

    with TemporaryDirectory(prefix=".quiet-", dir=dst.parent) as temp:
        scratch = Path(temp)
        if args.inspect:
            encode(scratch / "poses.mkv", [round(t * FPS) for t in args.inspect])
            inputs = ["-i", str(scratch / "poses.mkv")]
        else:
            # Cache only completed sections. Use a new directory if the look,
            # action, or exposure changes. Sound revisions can reuse all frames.
            key = hashlib.sha256(str((args.view, args.width, args.samples)).encode())
            if args.view == "B21":
                from moonrise import CLOTH, PILOT

                for path in [
                    CLOTH,
                    PILOT,
                    *(
                        SOURCE / name
                        for name in [
                            "moonrise.py",
                            "joinery.py",
                            "aurora.vert",
                            "aurora.frag",
                            "ridges.vert",
                            "ridges.frag",
                            "woodland.vert",
                            "woodland.frag",
                            "evening.glsl",
                        ]
                    ),
                ]:
                    key.update(path.read_bytes())
            for path in [
                ROOT / "mockups" / VIEWS["B19"],
                TAKE,
                *(
                    SOURCE / name
                    for name in [
                        "winter_line.py",
                        "miniatures.py",
                        "harbour.py",
                        "journey.py",
                        "herd.py",
                        "firs.py",
                        "bank.py",
                        "window_seat.py",
                        "weather.py",
                        "miniatures.vert",
                        "miniatures.frag",
                        "fjord.frag",
                        "cocoa.glsl",
                        "shoreline.vert",
                        "shoreline.frag",
                    ]
                ),
            ]:
                key.update(path.read_bytes())
            folder = (args.cache or scratch).resolve() / key.hexdigest()[:20]
            folder.mkdir(parents=True, exist_ok=True)
            parts = []
            for second in range(0, args.duration, 6):
                file = folder / f"{second:04}.mkv"
                if not file.exists():
                    encode(file, range(second * FPS, min(second + 6, SECONDS) * FPS))
                parts.append(f"file '{file.name}'\n")
            listing = folder / f"reel-{args.duration}.ffconcat"
            listing.write_text("ffconcat version 1.0\n" + "".join(parts))
            track = scratch / "inside.wav"
            run_path(str(ROOT / "sound/source/quiet.py"))["render"](track)
            inputs = [
                "-f",
                "concat",
                "-i",
                str(listing),
                "-i",
                str(track),
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c:a",
                "aac",
                "-b:a",
                "256k",
            ]
            if args.duration < SECONDS:
                inputs += [
                    "-af",
                    f"atrim=duration={args.duration},afade=t=out:st={args.duration - 0.8}:d=0.8",
                ]
        final = scratch / "output.mp4"
        subprocess.run(
            [
                ff,
                "-nostdin",
                "-v",
                "error",
                *inputs,
                "-vf",
                # Tag the filtered frames as well as the stream. Otherwise
                # untagged RGB sources can leave the H.264 transfer unspecified.
                (
                    f"setpts=N/({FPS}*TB),"
                    "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,"
                    "format=yuv420p,setsar=1,"
                    "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
                ),
                "-r",
                str(FPS),
                "-colorspace",
                "bt709",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-color_range",
                "tv",
                "-c:v",
                "libx264",
                "-profile:v",
                "high",
                "-g",
                "96",
                "-crf",
                "13",
                "-x264-params",
                "aq-mode=3:aq-strength=0.86:ipratio=1.16:pbratio=1.17",
                "-preset",
                "medium",
                "-movflags",
                "+faststart",
                "-metadata",
                "title=North Pole Express | Lamplight"
                if args.view == "B21"
                else "title=North Pole Express | The Quiet Minute",
                "-metadata",
                "comment=Train wheels recorded by Ural-66, CC0. Edited and mixed for North Pole Express.",
                str(final),
            ],
            check=True,
        )
        final.replace(dst)
    print(dst, round(monotonic() - start, 2), "s", flush=True)


if __name__ == "__main__":
    render()
