"""Wooden board houses, a fishing quay and a little arched branch line."""

from math import atan, cos, hypot, pi, sin

import numpy as np
from bank import vec
from miniatures import (
    BEAM,
    BERRY,
    BLUE,
    BRICK,
    CREAM,
    FROST,
    GLASS,
    GOLD,
    IRON,
    JADE,
    LAMP,
    MORTAR,
    OCHRE,
    PINE,
    POWDER,
    RAIL,
    RED,
    ROCK,
    RUBY,
    SHADOW,
    SLATE,
    SNOWCAP,
    STONE,
    TEAL,
    WATER,
    WOOD,
    Model,
)


def window(g, x, y, z, width=1.42, h=1.72, side=False, lit=True):
    def box(dx, dy, dz, w, height, d, m, tone=None):
        if side:
            g.box((x + dz, y + dy, z + dx), (d, height, w), m, tone=tone)
        else:
            g.box((x + dx, y + dy, z - dz), (w, height, d), m, tone=tone)

    box(0, 0, 0.06, width + 0.23, h + 0.28, 0.17, SHADOW)
    box(0, 0, 0.16, width, h, 0.1, GLASS if lit else BLUE, g.r.uniform(0.26, 1))
    for sign in [-1, 1]:
        box(sign * width / 2, 0, 0.23, 0.095, h + 0.19, 0.13, CREAM)
        box(0, h * 0.5 * sign, 0.22, width + 0.32, 0.105, 0.21, CREAM)
    # Deep wooden muntins and little sheer curtains in selected panes.
    box(0, 0, 0.267, 0.091, h, 0.1, SHADOW)
    for y1 in (-0.18, 0.19):
        box(0, y1 * h, 0.26, width, 0.072, 0.073, BEAM)
    box(0, -h * 0.5, 0.36, width + 0.35, 0.137, 0.34, SNOWCAP)
    if lit and h > 1.4:
        for s in (-1, 1):
            box(s * width * 0.44, 0, 0.223, 0.11, h, 0.019, OCHRE)
        if x > 1.1 and not side:
            box(-0.226, -h * 0.339, 0.247, 0.102, 0.33, 0.036, RED)
            box(-0.226, -h * 0.339 + 0.198, 0.25, 0.084, 0.119, 0.037, LAMP)


def star(g, p, r, m=GOLD):
    for j in range(8):
        a = pi / 4 * j
        d = r * (0.64 if j % 2 else 1)
        g.line(p, vec(*p) + vec(d * cos(a), d * sin(a), 0), r * 0.24, m, 0.008)


def wreath(g, x, y, z, r):
    for i in range(32):
        a = 2 * pi * i / 32
        point = vec(x + r * cos(a), y + r * sin(a), z)
        g.ball(point, r * g.r.uniform(0.2, 0.32), PINE)
        if i % 3 == 0:
            g.ball(point - vec(0, 0, 0.11), r * 0.13, BERRY)
    for s in (-1, 1):
        g.ball((x + 0.15 * s, y + r, z - 0.13), (0.18, 0.14, 0.08), BERRY)
        g.line(
            (x, y + r, z - 0.14),
            (x + 0.19 * s, y + r - 0.35, z - 0.16),
            0.055,
            BERRY,
            0.109,
        )


def cottage(
    world,
    p,
    seed,
    yaw=0,
    scale=1.0,
    color=RED,
    floors=1,
    festive=False,
    smoke=True,
    pitch=0.73,
):
    """Anchor is the centre of the threshold on the outside of the front wall."""
    g = Model(p, seed, yaw, scale)
    u = g.r.uniform
    d = u(6.6, 8.4)
    w = 4.68
    eave = 4.1 + (floors - 1) * 3.07
    peak = eave + w * pitch
    g.box((0, -0.67, d / 2), (w * 2.04, 1.9, d + 0.22), ROCK)
    g.prism([(-w, 0), (w, 0), (w, eave), (0, peak), (-w, eave)], 0, d, color)
    # Each clapboard has its own painted face. Upright battens catch grazing light.
    for i in range(31):
        x = (i - 15) * 0.3
        h = peak - abs(x) * pitch - 0.09
        g.box((x, h * 0.5, -0.022), (0.283, h, 0.067), color)
        if i % 3 == 0:
            g.box((x, h * 0.5, -0.066), (0.057, h, 0.051), color)
    for s in (-1, 1):
        for z in [0, d]:
            g.box((s * w, eave * 0.5, z), (0.25, eave, 0.26), CREAM)
        for j in range(1, 25):
            g.box(
                (s * (w + 0.018), eave * 0.5, d * j / 25),
                (0.062, eave, d / 25 - 0.025),
                color,
            )
    for floor in range(floors):
        y = floor * 3.07 + 2.14
        for x in (-2.76, 2.76):
            window(g, x, y, -0.06, lit=floor == 0 or u(0, 1) > 0.26)
            if floor == 0:
                world.pool(g.at((x, 0.18, -1.04)), 2.26 * scale, 0.56)
                if festive:
                    for sign in (-1, 1):
                        g.box((x + sign * 1.12, y, -0.18), (0.46, 1.86, 0.14), TEAL)
                        for k in range(8):
                            g.box(
                                (x + sign * 1.12, y - 0.71 + k * 0.2, -0.261),
                                (0.406, 0.059, 0.052),
                                BEAM,
                            )
                    for k in range(12):
                        g.ball(
                            (x - 0.84 + k * 0.15, y - 0.73, -0.41),
                            (0.16, u(0.073, 0.149), 0.19),
                            SNOWCAP,
                        )
        for z in (1.94, d - 1.88):
            window(g, w + 0.05, y, z, 1.22, 1.64, True, u(0, 1) > 0.31)
        if floor:
            window(g, 0, y, -0.06)
    window(g, 0, eave + pitch * 1.26, -0.06, 1.27, 1.36)
    if festive:
        star(g, (0, eave + pitch * 1.26, -0.37), 0.49, LAMP)
    g.box((0, 1.53, -0.139), (1.84, 3.05, 0.34), CREAM)
    g.box((0, 1.5, -0.32), (1.52, 2.88, 0.14), TEAL if color != TEAL else RED)
    g.box((0, 2.18, -0.403), (1.15, 0.98, 0.08), GLASS)
    g.box((0, 2.2, -0.47), (0.061, 0.99, 0.04), BEAM)
    g.box((0, 2.22, -0.46), (1.15, 0.071, 0.04), BEAM)
    g.ball((0.48, 1.25, -0.475), 0.092, OCHRE)
    if festive:
        wreath(g, 0, 1.46, -0.59, 0.46)
        for s in (-1, 1):
            g.box((s * 1.21, 2.36, -0.241), (0.34, 0.49, 0.34), GLASS)
            g.line((s * 1.21, 2.6, -0.24), (s * 1.21, 2.86, -0.24), 0.36, IRON, 0.061)
        # A small pitched hood over the front door.
        for s in (-1, 1):
            g.box((s * 0.81, 3.39, -0.67), (1.79, 0.18, 1.56), WOOD, -s * 0.38)
            g.box((s * 0.81, 3.55, -0.67), (1.82, 0.19, 1.62), SNOWCAP, -s * 0.38)
    for j in range(3):
        g.box((0, 0.03 - 0.17 * j, -0.41 - 0.31 * j), (2.53, 0.27, 0.5), BEAM)
        g.box((0, 0.19 - 0.17 * j, -0.41 - 0.31 * j), (2.49, 0.076, 0.46), POWDER)
    if festive:
        # A pair of scarlet boots and a snow-covered log stack beside the step.
        for k in range(4):
            for j in range(5 - k):
                x = -4.24 + 0.262 * j + 0.131 * k
                g.line(
                    (x, 0.31 + 0.22 * k, -0.08),
                    (x, 0.31 + 0.22 * k, -0.96),
                    0.146,
                    WOOD,
                )
                g.ball((x, 0.31 + 0.22 * k, -0.971), (0.114, 0.114, 0.036), OCHRE, 0.28)
        g.ball((-3.67, 1.0, -0.51), (0.48, 0.23, 0.55), POWDER)
        for k in [-1, 1]:
            g.line(
                (1.17 + 0.13 * k, 0.14, -0.68),
                (1.17 + 0.13 * k, 0.56, -0.68),
                0.118,
                RED,
            )
            g.ball((1.17 + 0.13 * k, 0.21, -0.78), (0.12, 0.136, 0.23), RED)
            g.ball((1.17 + 0.13 * k, 0.56, -0.68), (0.126, 0.046, 0.13), CREAM)
    if floors == 2:
        g.box((0, -0.17, -1.27), (8.7, 0.21, 2.69), WOOD)
        g.box((0, -0.032, -1.27), (8.72, 0.12, 2.69), SNOWCAP)
        for s in (-1, 1):
            for k in range(5):
                x = (1.03 + k * 0.797) * s
                g.line((x, -2.43, -2.49), (x, 1.11, -2.49), 0.093, BEAM)
                g.ball((x, 1.17, -2.49), 0.142, POWDER)
            g.line((1.03 * s, 1.02, -2.49), (4.24 * s, 1.02, -2.49), 0.081, CREAM)
            g.line((1.03 * s, 1.11, -2.49), (4.24 * s, 1.11, -2.49), 0.072, POWDER)
    # Carved barge boards and dark trim to catch the silhouette of each floor.
    for side in (-1, 1):
        g.box((side * (w - 0.21), eave * 0.5, -0.132), (0.17, eave, 0.153), BEAM)
    g.box((0, 0.29, -0.073), (2 * w, 0.21, 0.21), BEAM)
    g.box((0, eave - 0.16, -0.134), (2 * w, 0.123, 0.19), BEAM)
    # Overhanging snow blanket, individual eave boards and icicles.
    for s in (-1, 1):
        r = w + 0.59
        length = r * hypot(1, pitch)
        for y, depth, t, m in [
            (0, d + 1.78, 0.27, SLATE),
            (0.29, d + 1.86, 0.39, SNOWCAP),
        ]:
            g.box(
                (s * r * 0.5, peak - r * 0.5 * pitch + y, d / 2),
                (length, t, depth),
                m,
                -s * atan(pitch),
            )
        g.box(
            (s * r * 0.5, peak - r * 0.5 * pitch - 0.08, -0.935),
            (length, 0.28, 0.18),
            CREAM,
            -s * atan(pitch),
        )
        for j in range(27):
            x = r * (j + u(0, 0.83)) / 27
            y = peak - x * pitch
            g.ball((x * s, y + 0.33, -0.87), (0.31, u(0.18, 0.31), 0.28), POWDER)
            if u(0, 1) < 0.40:
                g.line(
                    (x * s, y - 0.12, -0.954),
                    (x * s, y - u(0.19, 0.86), -0.957),
                    u(0.027, 0.07),
                    FROST,
                    0.001,
                )
        if festive:
            g.garland(
                (0, peak - 0.27, -1.1),
                (r * s, peak - pitch * r - 0.27, -1.1),
                13,
                0.11,
                0.077,
                (GOLD, GOLD, RUBY, GOLD, JADE),
            )
        g.box((s * r, peak - r * pitch, d / 2), (0.2, 0.35, d + 1.79), BEAM)
    # Add uneven snow at the ridge and a scalloped outer profile along both eaves.
    for j in range(24):
        z = d * (j + 0.33) / 24
        g.ball((0, peak + 0.43, z), (0.63, u(0.19, 0.32), 0.74), SNOWCAP)
        for sign in [-1, 1]:
            g.ball(
                (sign * (w + 0.58), eave - 0.59 * pitch + 0.32, z),
                (0.34, u(0.19, 0.29), 0.59),
                POWDER,
            )
    # Masonry chimney. Height is relative to the pitched roof.
    cx = 1.95 if seed % 2 else -2.26
    cy = peak - abs(cx) * pitch
    cz = d * 0.42
    g.box((cx, cy + 0.73, cz), (1.04, 3.42, 0.96), BRICK)
    g.box((cx, cy + 2.33, cz), (1.26, 0.31, 1.16), ROCK)
    g.ball((cx, cy + 2.52, cz), (0.74, 0.189, 0.68), SNOWCAP)
    g.box((cx, cy + 2.66, cz), (0.61, 0.22, 0.58), IRON)
    if world.edition == "B21":
        from joinery import house_details

        house_details(world, g, seed, w, d, peak, eave, pitch, festive, floors)
        if getattr(world, "through", False):
            # The passing train looks back at these walls from the
            # opposite bank. Use the original footprint and roof pitch.
            reverse = Model(g.at((0, 0, d)), seed + 309, yaw + pi, scale)
            for x in np.linspace(-w + 0.184, w - 0.184, 29):
                height = peak - abs(x) * pitch
                reverse.box((x, height * 0.5, -0.039), (0.297, height, 0.116), color)
            for floor in range(floors):
                y = 2.14 + floor * 3.07
                for i, z in enumerate((1.93, d - 1.94)):
                    lit = (seed + i + floor) % 3 != 0
                    window(reverse, w + 0.05, y, z, 1.25, 1.61, side=True, lit=lit)
                    if lit:
                        world.pool(reverse.at((w + 0.51, y, z)), 1.827 * scale, 0.361)
                for i, x in enumerate((-2.301, 2.301)):
                    window(reverse, x, y, -0.118, 1.48, 1.63, lit=bool((i + seed) % 2))
            window(reverse, 0, eave + 1.282 * pitch, -0.107, 1.317, 1.36)
            for k in (-1, 1):
                reverse.box(
                    (k * r * 0.5, peak - r * 0.5 * pitch - 0.08, -0.941),
                    (r * hypot(1, pitch), 0.289, 0.181),
                    CREAM,
                    -k * atan(pitch),
                )
            world.add(reverse)
    if smoke:
        world.smoke.append((*g.at((cx, cy + 2.78, cz)), scale, seed % 29))
    world.add(g)


def belfry(world, p, yaw=-0.3, *, hands=(-pi / 6, -pi / 72)):
    """The village meeting house peeks out above the low harbour roofs."""
    cottage(world, p, 87, yaw, 1.25, CREAM, floors=1, smoke=False, pitch=0.92)
    g = Model(p, 33, yaw)
    g.box((0, 6, -0.42), (3.83, 14.2, 3.69), CREAM)
    window(g, 0, 3, -2.32, 1.61, 3.64)
    for s in (-1, 1):
        g.box((1.66 * s, 6.5, -2.33), (0.22, 13, 0.24), BEAM)
    for side in (True, False):
        window(g, 1.92 if side else 0, 10.97, -0.41 if side else -2.37, 1.9, 2.74, side)
    g.box((0, 13, -0.41), (4.71, 0.68, 4.63), SLATE)
    g.box((0, 13.33, -0.41), (4.88, 0.19, 4.81), SNOWCAP)
    # The brass clock defaults to five minutes to midnight. Use the
    # station dial as a reference if we can see both from the same seat.
    if world.edition == "B21":
        from joinery import clock_face

        clock_face(g)
    else:
        g.ball((0, 7.23, -2.41), (1.46, 1.46, 0.21), IRON)
        g.ball((0, 7.23, -2.51), (1.31, 1.31, 0.22), OCHRE)
        g.ball((0, 7.23, -2.62), (1.12, 1.12, 0.17), GLASS, 0.33)
    for i in range(12):
        a = pi * i / 6
        g.ball((0.92 * sin(a), 7.23 + 0.92 * cos(a), -2.81), 0.085, BEAM)
    for a, length in zip(hands, (0.92, 0.64), strict=True):
        g.line(
            (0, 7.23, -2.85),
            (length * sin(a), 7.23 + length * cos(a), -2.85),
            0.108,
            IRON,
            0.063,
        )
    top = vec(0, 19.95, -0.41)
    if world.edition == "B21":
        from joinery import spire

        spire(g, top)
    else:
        for j in range(4):
            a = pi / 2 * j + pi / 4
            q = vec(3.29 * cos(a), 13.34, 3.29 * sin(a) - 0.41)
            b = vec(-3.29 * sin(a), 13.34, 3.29 * cos(a) - 0.41)
            g.face([q, top, b], TEAL)
            g.line(q, top, 0.126, POWDER, 0.042)
    star(g, top + vec(0, 0.6, 0), 0.89)
    world.add(g)


def lamp(g, x, y, z, scale=1):
    def pt(a):
        return vec(x, y + a * scale, z)

    g.line(pt(-0.48), pt(3.75), 0.114 * scale, IRON, 0.064 * scale)
    g.line(pt(-0.14), pt(0.49), 0.217 * scale, IRON, 0.163 * scale)
    g.ball(pt(3.52), 0.21 * scale, IRON)
    g.box(pt(4.05), vec(0.57, 0.78, 0.57) * scale, LAMP)
    for v in (-0.27, 0.27):
        g.line(
            pt(3.66) + vec(v, 0, -0.276) * scale,
            pt(4.44) + vec(v, 0, -0.276) * scale,
            0.033 * scale,
            IRON,
        )
    g.line(pt(4.42), pt(4.83), 0.66 * scale, IRON, 0.09 * scale)
    g.ball(pt(4.67), vec(0.46, 0.25, 0.46) * scale, SNOWCAP)


def quay(world, p, yaw, length):
    g = Model(p, 145, yaw)
    for i in range(int(length / 0.38) + 1):
        x = -length * 0.5 + i * 0.38
        g.box((x, 0.94, 0), (0.356, 0.22, 3.55), WOOD)
        g.box((x, 1.10, 0), (0.395, 0.115, 3.49), SNOWCAP)
    g.box((0, 0.7, -1.37), (length, 0.46, 0.42), BEAM)
    for x in range(-int(length / 2), int(length / 2) + 1, 3):
        g.line((x, -1, -1.55), (x, 1.85, -1.55), 0.231, WOOD)
        g.ball((x, 1.92, -1.55), (0.345, 0.155, 0.33), POWDER)
    # Two walks connect the landing to the island. A row of pots sits in
    # the lee of the larger boat.
    for x in (-8.8, 7.1):
        g.box((x, 1.0, 5.4), (2.1, 0.18, 8.34), WOOD)
        g.box((x, 1.16, 5.4), (2.17, 0.16, 8.34), SNOWCAP)
        for z in (2.21, 4.42, 6.63):
            for sign in (-1, 1):
                g.line((x + sign, -0.36, z), (x + sign, 2.06, z), 0.116, WOOD)
    for k in range(5):
        x = -5.53 + k * 0.92
        for sign in (-1, 1):
            g.line(
                (x - 0.392, 1.5, sign * 0.38),
                (x + 0.392, 1.5, sign * 0.38),
                0.389,
                BEAM,
            )
        g.box((x, 1.91, 0), (0.87, 0.093, 1.35), POWDER)
    for x in (-length * 0.38, 0.11 * length, 0.4 * length):
        lamp(g, x, 1.1, -0.7)
        world.pool(g.at((x, 1.24, -0.6)), 3.9, 1.1)
    world.add(g)


def boat(world, x, z, yaw, scale, seed, hull=RED):
    """Fishing smack with curved hull strakes, navigation light and rigging."""
    g = Model(vec(x, WATER, z), seed, yaw, scale)

    def rail(s, t, y):
        return vec(
            6 * t * (0.94 + 0.06 * y),
            -0.68 + 2.03 * y + 0.64 * t**4,
            (1.02 - 0.98 * t**4) * (1.18 + 0.56 * y) * s,
        )

    for s in [-1, 1]:
        for j in range(20):
            u = j * 0.1 - 1
            for k, m in enumerate([IRON, hull, hull, CREAM]):
                a = k * 0.25
                g.face(
                    [
                        rail(s, u, a),
                        rail(s, u + 0.1, a),
                        rail(s, u + 0.1, a + 0.25),
                        rail(s, u, a + 0.25),
                    ],
                    m,
                    0.5,
                    s < 0,
                )
            g.line(rail(s, u, 1), rail(s, u + 0.1, 1), 0.104, BEAM)
        g.line((2.68, 1, 0.99 * s), (-1.11, 9.0, 0), 0.037, IRON)
    g.box((0, 1.13, 0), (9, 0.43, 2.63), BEAM)
    g.box((1.54, 2.25, 0), (3.6, 1.84, 2.42), CREAM)
    for x1 in (0.39, 1.52, 2.65):
        window(g, x1, 2.4, -1.24, 0.759, 0.799, lit=x1 != 2.65)
    g.box((1.54, 3.23, 0), (4.09, 0.25, 2.94), hull)
    g.box((1.54, 3.43, 0), (4.16, 0.17, 2.99), SNOWCAP)
    g.line((-0.99, 1, 0), (-1.12, 9.5, 0), 0.118, WOOD, 0.068)
    g.line((-5.75, 1.79, 0), (-1.11, 9, 0), 0.042, IRON)
    g.ball((-1.12, 9.52, 0), 0.139, RUBY)
    g.garland(
        (-1.12, 8.8, -0.08), (5.72, 1.86, -0.2), 12, 0.68, 0.064, (GOLD, RUBY, GOLD)
    )
    for j in range(16):
        a = pi * j / 8
        g.ball(
            (1.95 + 0.45 * cos(a), 1.31 + 0.45 * sin(a), -1.87),
            0.136,
            RED if j % 4 > 0 else CREAM,
        )
    world.add(g)


def viaduct(world, mid, angle, spans=5, pitch=12.6):
    """Continuous voussoirs, arch soffits and deck. The branch line runs on the far bank."""
    g = Model(vec(mid[0], WATER, mid[1]), 290, angle)
    length = spans * pitch
    deck = 10.48
    radius = pitch * 0.411
    spring = 3.01
    for i in range(spans):
        x0 = pitch * (i + 0.5) - length * 0.5

        def edge(a, r, x0=x0):
            return x0 + r * cos(a), spring + r * sin(a)

        for j in range(19):
            a = pi * j / 19
            b = pi * (j + 1) / 19
            v = edge(a, radius)
            w = edge(b, radius)
            g.prism([v, (v[0], deck), (w[0], deck), w], -2.96, 2.96, MORTAR, 0.64)
            # Large, lighter capstone at the crown of each arch.
            outer = radius + (0.98 if j == 9 else 0.73)
            g.prism(
                [
                    edge(a + 0.004, radius - 0.046),
                    edge(a + 0.004, outer),
                    edge(b - 0.004, outer),
                    edge(b - 0.004, radius - 0.046),
                ],
                -3.162,
                -2.91,
                STONE,
            )
        for s in (-1, 1):
            u = radius * s
            v = pitch * 0.5 * s
            g.box(
                (x0 + (u + v) / 2, (deck - 1) * 0.5, 0),
                (abs(u - v), deck + 1.01, 5.92),
                MORTAR,
            )
    for i in range(spans + 1):
        x = pitch * i - length * 0.5
        for k in range(7):
            g.box(
                (x, 0.26 + 0.43 * k, 0),
                (2.24, 0.428, 6.27),
                STONE,
                tone=0.24 + 0.26 * g.r.random(),
            )
        g.box((x, 3.05, 0), (2.69, 0.34, 6.77), STONE)
        g.box((x, 0.25, 0), (2.78, 0.87, 6.91), ROCK)
        # Break the current at the foot of each pier.
        g.line((x, 0.42, -3.13), (x, 2.63, -3.13), 1.28, STONE, 0.58)
        g.ball((x, 2.63, -3.13), (0.61, 0.182, 0.75), POWDER)
        g.ball((x, 0.68, -3.4), (1.55, 0.23, 0.41), POWDER)
        if i in (0, spans):
            g.box((x, (deck - 1) * 0.5, 0), (3.3, deck + 1, 6), MORTAR)
        lamp(g, x, deck + 0.42, -2.69, 0.85)
        world.pool(g.at((x, deck + 0.58, -2.85)), 3.25, 0.92)
        if 0 < i < spans:
            wreath(g, x, deck - 1.61, -3.244, 0.84)
            for k in range(10):
                a = k * pi / 5
                g.ball(
                    (x + 0.84 * cos(a), deck - 1.61 + 0.84 * sin(a), -3.461),
                    0.072,
                    GOLD,
                )
            # A hanging lantern and a worn projecting corbel under the wreath.
            g.box((x, deck - 2.85, -3.33), (1.2, 0.25, 0.84), STONE)
            g.line((x, deck - 2.91, -3.59), (x, deck - 3.21, -3.59), 0.039, IRON)
            g.line((x, deck - 3.56, -3.59), (x, deck - 3.21, -3.59), 0.47, IRON, 0.049)
            g.box((x, deck - 3.96, -3.59), (0.54, 0.82, 0.58), LAMP)
            g.line((x, deck - 4.42, -3.59), (x, deck - 4.26, -3.59), 0.087, IRON, 0.43)
            world.pool(g.at((x, deck - 4.1, -3.05)), 3.46, 1.01)
            world.pool(g.at((x, deck - 3.8, -1.27)), 2.54, 0.53)
        if i < spans:
            g.garland(
                (x, deck + 3.18, -2.7),
                (x + pitch, deck + 3.18, -2.7),
                17,
                0.95,
                0.072,
                (GOLD, GOLD, GOLD, RUBY),
            )
    for j in range(154):
        x = g.r.uniform(-length * 0.5, length * 0.5)
        g.ball(
            (x, deck + 0.648, -2.98),
            (g.r.uniform(0.17, 0.61), g.r.uniform(0.115, 0.189), 0.379),
            POWDER,
        )
        if g.r.random() < 0.59:
            g.line(
                (x, deck + 0.48, -3.269),
                (x, deck + g.r.uniform(-0.41, 0.23), -3.29),
                0.055,
                FROST,
                0.003,
            )
    for s in [-1, 1]:
        g.box((0, deck - 0.38, 3.01 * s), (length + 2, 0.47, 0.65), STONE)
        g.box((0, deck + 0.17, 2.95 * s), (length + 2.45, 0.76, 0.51), STONE)
        g.box((0, deck + 0.615, 2.96 * s), (length + 2.52, 0.221, 0.62), SNOWCAP)
        g.box((0, deck + 0.19, 0.86 * s), (length + 5, 0.174, 0.112), RAIL)
        for j in range(15):
            x = (j / 14 - 0.5) * length
            g.box((x, deck + 1.06, 2.92 * s), (0.083, 1.18, 0.093), IRON)
        g.line(
            (-length / 2, deck + 1.59, 2.92 * s),
            (length / 2, deck + 1.59, 2.92 * s),
            0.063,
            IRON,
        )
        g.line(
            (-length / 2, deck + 1.67, 2.92 * s),
            (length / 2, deck + 1.67, 2.92 * s),
            0.054,
            POWDER,
        )
    g.box((0, deck - 0.051, 0), (length, 0.159, 5.96), POWDER)
    for j in range(82):
        g.box(((j / 81 - 0.5) * length, deck + 0.064, 0), (0.31, 0.102, 2.52), WOOD)
    world.add(g)


def beacon(world, base, scale=1.0):
    """Timber keeper's cottage and a fixed harbour light on a low skerry."""
    g = Model(base, 702, scale=scale)
    g.line((0, -1.94, 0), (0, 2.8, 0), 3.14, STONE, 2.84)
    g.line((0, 2.79, 0), (0, 7.9, 0), 2.84, CREAM, 2.48)
    g.line((0, 7.89, 0), (0, 10.91, 0), 2.48, RED, 2.27)
    g.line((0, 10.9, 0), (0, 13.42, 0), 2.27, CREAM, 2.0)
    window(g, 0, 5.1, -2.74, 1.09, 1.71)
    window(g, 0, 11.67, -2.27, 0.78, 1.06)
    g.line((0, 13.36, 0), (0, 14.13, 0), 2.25, IRON, 3.34)
    g.line((0, 14.13, 0), (0, 14.38, 0), 3.34, SNOWCAP)
    g.line((0, 14.31, 0), (0, 17.41, 0), 1.78, LAMP)
    for j in range(14):
        a = j * pi / 7
        b = (j + 1) * pi / 7
        for r, h in [(1.86, 17.45), (3.13, 15.61)]:
            pt = (cos(a) * r, h, sin(a) * r)
            g.line((r * cos(a), 14, r * sin(a)), pt, 0.065, IRON)
            g.line(pt, (r * cos(b), h, r * sin(b)), 0.06, IRON)
    g.line((0, 17.37, 0), (0, 19.73, 0), 2.52, RED, 0.18)
    g.line((0, 19.73, 0), (0, 21.83, 0), 0.114, IRON)
    world.add(g)
