"""Bodø in December. Three sets of moorings and one last length of lumber."""

from functools import partial
from math import atan2, ceil, cos, pi, sin
from random import Random

import numpy as np
from bank import vec
from bends import RAILHEAD
from bodo import KINDLE, QUAY, START, crossing
from coastal import ketch
from engine import Locomotive, aboard
from harbour import beacon, boat, cottage, lamp, quay, window
from journey import CLIMBS, Ride
from miniatures import (
    BEAM,
    BLUE,
    CREAM,
    GOLD,
    GROUND,
    IRON,
    LAMP,
    MORTAR,
    OCHRE,
    POWDER,
    RAIL,
    RED,
    ROCK,
    SNOWCAP,
    TEAL,
    WATER,
    WOOD,
    Model,
    Tile,
    spruce,
)
from night import Passage
from rails import ODOMETER, Landscape
from stations import garland, sign

SILVER, SPARK, TIP = 45, 46, 47
WEB, SLEEPER, CAP, LIP, RIME, SEED = 48, 49, 50, 51, 52, 53
FLURRY = 54
SPACING = 1.55
LEAD = 75.0
BERTHS = ((105.6, 49.7, 0.19), (135, 53.4, -0.26), (162, 219, 0.21))
OFFSHORE = (*BERTHS, (245, 155, -2.54))


def mooring(w, i):
    """Group every piece of a boat around the same waterline pivot."""
    start = len(w.tiles)
    x, z, yaw = OFFSHORE[i]
    if i == 0:
        ketch(w, anchor=vec(x, WATER, z), yaw=yaw)
    elif i == 1:
        boat(w, x, z, yaw, 1.21, 3423, TEAL)
    elif i == 2:
        boat(w, x, z, yaw, 1.09, 329, RED)
    else:
        boat(w, x, z, yaw, 1.39, 470, TEAL)
        g = Model(vec(x, WATER, z), 327, yaw, 1.39)
        g.ball((-1.12, 8.83, 0), 0.224, LAMP)
        g.garland((-5.75, 1.79, 0), (-1.11, 8.8, 0), 9, 0.38, 0.095, (GOLD, LAMP))
        w.add(g)
    for tile in w.tiles[start:]:
        tile.data[:, -2] += 8192 + 64 * i


def skerry(w, x, z, rx, rz, height, seed):
    """A single cut-out of snow. Sample the same surface under each prop."""

    def surface(u, v):
        a, b = (u - x) / rx, (v - z) / rz
        r = np.hypot(a, b)
        rim = r * (
            1 + 0.066 * np.sin(u * 0.32 + seed) + 0.038 * np.cos(v * 0.82 - u * 0.46)
        )
        drift = 0.155 * np.sin(0.84 * u + 0.64 * v) + 0.09 * np.cos(v * 1.61 - u * 0.77)
        return WATER + height * (1 - 0.395 * r * r - 1.16 * rim**5) + drift

    step = min(0.69, min(rx, rz) * 0.036)
    u, v = np.meshgrid(
        np.arange(x - rx * 1.2, x + rx * 1.2, step),
        np.arange(z - rz * 1.2, z + rz * 1.2, step),
    )
    coords = np.stack((u, surface(u, v), v), -1)
    normals = np.cross(np.gradient(coords, axis=0), np.gradient(coords, axis=1))
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    data = np.empty((*u.shape, 8), dtype="f4")
    data[:, :, :3] = coords
    data[:, :, 3:6] = normals
    data[:, :, 6:] = GROUND, 0.65
    ix = np.arange(u.size, dtype="i4").reshape(u.shape)[:-1, :-1, None]
    n = u.shape[1]
    indices = ix + np.array([0, n, 1, 1, n, n + 1], "i4")
    w.tiles.append(Tile(2, data.reshape(-1, 8), indices.reshape(-1)))

    def foot(a, b):
        return vec(a, surface(a, b), b)

    g = Model(vec(0, 0, 0), seed)
    u = g.r.uniform
    for a in np.linspace(0, pi * 2, round(rx * 1.1), endpoint=False):
        d = u(0.77, 0.95)
        p = foot(x + rx * d * cos(a), z + rz * d * sin(a))
        p[1] = max(WATER - 0.25, p[1] - 0.41)
        size = u(0.38, 1.21)
        g.ball(p, (size, 0.62 * size, size * 0.93), ROCK)
        g.ball(
            p + vec(0, 0.31 * size, 0), (0.92 * size, 0.46 * size, 0.86 * size), POWDER
        )
    w.add(g)
    return foot


def landing(w):
    """Moored boats, wooden wharf and the enamel station name."""
    x, z, yaw = 122, 61, 0.083
    p = vec(x, WATER, z)
    quay(w, p, yaw, 47)
    g = Model(p, 271, yaw)
    # A foundation under the warehouses. Gaps in the front planks
    # reveal a stone wall and the pilings below them.
    g.box((0, -0.07, 18), (51.5, 2.34, 22.3), MORTAR)
    g.box((0, 1.24, 18), (51.6, 0.33, 22.5), SNOWCAP)
    for x1 in range(-25, 26, 2):
        g.line((x1, -1.34, 6.62), (x1, 1.93, 6.62), 0.18, BEAM)
        g.ball((x1, 1.94, 6.62), (0.256, 0.16, 0.256), POWDER)
    for a, color, size, floors in [
        (-16, RED, 1.18, 2),
        (0.0, OCHRE, 1.07, 1),
        (15, RED, 1.16, 2),
    ]:
        cottage(
            w,
            g.at((a, 1.41, 12)),
            286 + int(a),
            yaw,
            size,
            color,
            floors,
            True,
            True,
            0.86,
        )
    for i, (a, b, h) in enumerate(
        [(-23, 9.8, 8.5), (-8.4, 10.4, 8.7), (7.3, 10.7, 11.1), (22.5, 9.4, 9.6)]
    ):
        spruce(w, g.at((a, 1.405, b)), h, h * 0.277, 9184 + i, detail=1, festive=i == 2)
    if w.through:
        back_quay(w, g)
    w.add(g)
    name = Model(g.at((-0.32, 1.16, -0.08)), 807, yaw)
    for side in (-1, 1):
        name.box((side * 2.47, 1.51, 0), (0.285, 3.51, 0.287), BEAM)
        name.box((side * 2.47, 0.26, 0), (0.38, 0.68, 0.38), IRON)
    sign(name, "BODØ", 2.77, 0, 1.24)
    garland(name, -3.17, 3.17, 1.74, -0.093, 0.42)
    w.add(name)
    w.pool(name.at((0, 2.67, -0.36)), 3.6, 0.67)
    mooring(w, 0)
    mooring(w, 1)
    return g


def back_quay(w, g):
    """The same wharf seen across the sound after our coach turns north."""
    for i, (x, z, h) in enumerate(
        [
            (-23, 22.9, 10.1),
            (-20, 25, 6.2),
            (-8, 22, 8.2),
            (7.7, 23, 7.1),
            (22, 25, 9.3),
        ]
    ):
        spruce(w, g.at((x, 1.4, z)), h, h * 0.235, 7437 + i, detail=1, festive=i == 2)
    for x in (-16, 1, 16):
        lamp(g, x, 1.39, 28.1, 0.89)
        w.pool(g.at((x, 1.52, 28.1)), 3.86, 1.17)
    # Wooden fenders around the stone foot, with a rough margin of
    # snow-covered rocks where the sea has washed up against the quay.
    for i in range(33):
        x = min(25.7, -25.7 + 2.57 * i)
        z = 29.31 - 1.9 * max(0, i - 20)
        if i > 20:
            x = -26
        if i % 2 == 0:
            y = g.r.uniform(1.81, 2.29)
            g.line((x, -0.68, z), (x, y, z), 0.265, WOOD)
            g.ball((x, y + 0.02, z), (0.332, 0.166, 0.332), POWDER)
        for _ in range(3):
            s = g.r.uniform(0.55, 1.84)
            p = vec(x - g.r.uniform(0.23, 1.75), -0.08, z + g.r.uniform(0.17, 1.66))
            g.ball(p, (1.09 * s, s * 0.61, s), ROCK)
            g.ball(p + vec(0, 0.39 * s, 0), (1.02 * s, 0.362 * s, 0.94 * s), POWDER)


def seaward_light(w, base):
    """The keeper's door, two deep windows and a snow lip on the lantern."""
    g = Model(base, 703, -2.15, 1.22)
    window(g, 0, 5.4, -2.62, 0.95, 1.36)
    window(g, 0, 11.79, -2.12, 0.76, 1.04)
    g.box((0, 1.26, -3.03), (1.86, 2.93, 0.26), CREAM)
    g.box((0, 1.22, -3.194), (1.54, 2.68, 0.139), TEAL)
    window(g, 0, 1.93, -3.19, 0.78, 0.67)
    g.ball((0.54, 1.12, -3.31), 0.087, GOLD)
    g.box((0, 2.8, -3.27), (2.24, 0.19, 0.92), WOOD)
    g.box((0, 2.94, -3.28), (2.27, 0.18, 0.93), SNOWCAP)
    w.pool(g.at((0, 0.2, -3.51)), 2.49, 0.64)
    for i in range(28):
        a, b = i * pi / 14, (i + 1) * pi / 14
        for r, y, thick, mat in (
            (1.86, 16.83, 0.05, IRON),
            (2.51, 17.44, 0.105, POWDER),
        ):
            g.line((r * cos(a), y, r * sin(a)), (r * cos(b), y, r * sin(b)), thick, mat)
        if i % 4 == 0:
            g.line((2.51 * cos(a), 17.43, 2.51 * sin(a)), (0, 19.7, 0), 0.054, IRON)
    g.ball((0, 21.86, 0), 0.236, GOLD)
    w.add(g)


def sound(w):
    """The harbour light sits off to the right of the open lane."""
    foot = skerry(w, 143, 250, 34, 18, 3.9, 743)
    beacon(w, foot(129, 247), 1.22)
    if w.through:
        seaward_light(w, foot(129, 247))
        mooring(w, 3)
    cottage(w, foot(146, 244), 731, -0.08, 1.15, RED, 1, True)
    for j, (x, z, h) in enumerate(
        [
            (137, 252, 11),
            (141, 256, 15),
            (155, 250, 10),
            (159, 245, 9.1),
            (160, 249, 7.6),
            (166, 252, 7.9),
            (149, 256, 13.3),
            (124, 253, 6.9),
        ]
    ):
        spruce(w, foot(x, z), h, 0.243 * h, 2601 + j, detail=0)
    mooring(w, 2)
    foot = skerry(w, 258, 315, 68, 28, 6.4, 894)
    r = Random(1042)
    for j, x in enumerate([211, 230, 245, 261, 284, 304]):
        cottage(
            w,
            foot(x, 307 + r.uniform(-5, 6)),
            251 + j,
            r.uniform(-0.46, 0.42),
            r.uniform(0.8, 1.14),
            [CREAM, RED, BLUE, OCHRE][j % 4],
            1 + j % 2,
            True,
            j % 3 == 0,
        )
    for i in range(24):
        x, z = r.uniform(215, 304), r.uniform(319, 326)
        h = r.uniform(8, 19)
        spruce(w, foot(x, z), h, h * 0.239, 1326 + i, detail=0)


def pier(w):
    """A lamp under every other beam. Their light stays behind."""
    leg = w.leg
    for i in range(9):
        s = leg.edge - 10 * i
        x, z, u, v = leg.chord(s - 5, 5.0)
        g = Model(vec(x, RAILHEAD, z), 2146 + i, atan2(v, u))
        g.box((0, -0.71, 0), (10.03, 0.73, 4.27), WOOD)
        for j in range(13):
            x1 = -4.62 + 10 * j / 13
            g.box((x1, -0.31, 0), (0.312, 0.256, 3.47), WOOD)
        for side in (-1, 1):
            g.box((0, -1.16, side * 1.63), (10.03, 0.76, 0.51), BEAM)
            g.box((0, -0.35, side * 1.68), (10.035, 0.206, 1.17), SNOWCAP)
            g.box((0, -0.087, side * 0.95), (10.07, 0.174, 0.146), RAIL)
        w.add(g)
        g = Model(vec(0, 0, 0), 1746 + i)
        for side in (-1, 1):

            def post(a, h, s=s, side=side):
                return leg.at_rail(s + a, h, side * 1.625)

            g.line(post(0, -12.4), post(0, -1.1), 0.422, WOOD, 0.349)
            for h in (-2.63, -9.77):
                g.line(post(0, h - 0.17), post(0, h + 0.17), 0.445, IRON)
            g.line(post(0, -1.67), post(-10, -9.73), 0.198, BEAM)
            g.line(post(0, -9.73), post(-10, -1.67), 0.198, BEAM)
            g.line(post(0, -2.0), post(-10, -2.0), 0.206, BEAM)
            g.line(post(0, -9.46), post(-10, -9.46), 0.181, IRON)
        g.line(leg.at_rail(s, -1.37, -2.44), leg.at_rail(s, -1.37, 2.44), 0.523, WOOD)
        if i % 2 == 0:
            pos = leg.at_rail(s, -1.75, 2.58)
            g.line(pos - vec(0, 0.18, 0), pos + vec(0, 0.71, 0), 0.085, IRON)
            g.line(pos - vec(0, 0.18, 0), pos - vec(0, 0.77, 0), 0.262, LAMP)
            g.line(pos - vec(0, 0.85, 0), pos - vec(0, 0.76, 0), 0.347, IRON)
            g.line(pos - vec(0, 0.19, 0), pos + vec(0, 0.1, 0), 0.411, IRON, 0.143)
            w.pool(pos, 2.83, 1.33)
        w.add(g)


def star_rail(w):
    leg = w.leg
    g = Model(vec(0, 0, 0), 2077)
    for d in np.arange(QUAY, 362, 0.5):
        for side in (-0.95, 0.95):
            p = leg.at_rail(leg.start + d, -0.103, side)
            q = leg.at_rail(leg.start + d + 0.501, -0.103, side)
            g.line(p, q, 0.115, SILVER, tone=d)
        if g.r.random() < 0.116:
            p = leg.at_rail(leg.start + d, -0.273, 1.3)
            g.ball(p, 0.251, SPARK, tone=d)
            r = g.r.uniform(0.66, 1.32)
            for k in range(8):
                a = pi * 0.25 * k
                size = r if k % 2 == 0 else r * 0.48
                q = leg.at_rail(
                    leg.start + d + size * cos(a), -0.273 + size * sin(a), 1.3
                )
                g.line(p, q, 0.149, TIP, 0.005, tone=d)
        if g.r.random() < 0.36:
            p = leg.at_rail(
                leg.start + d, g.r.uniform(-2.6, -0.44), g.r.uniform(-0.8, 1.24)
            )
            g.ball(p, g.r.uniform(0.044, 0.149), TIP, tone=d)
    w.add(g)


def leading_edge(leg, t):
    """Metres of track lit beyond the last pile, straight out to sea."""
    if leg.edition in CLIMBS:
        from ascent import leading_edge as spark

        return spark(t)
    if t <= START + KINDLE:
        return 0.0
    distance = leg.odometer(t) + leg.offsets[0] + 9.386 - leg.edge
    u = min(1.0, (t - START - KINDLE) / 2.26)
    return float((distance + LEAD) * u * u * (3.0 - 2.0 * u))


def railway(w, reach=None):
    """Model the rail on the final tangent. B30 bends it in the vertex shader."""
    leg = w.leg
    axis = leg.line(leg.edge, 1)
    g = Model(leg.at_rail(leg.edge), 2912, atan2(axis[1], axis[0]))
    count = ceil((reach or leading_edge(leg, leg.end)) / SPACING) + 2
    # Split the glint from the last pile in two. Each follows one rail.
    for side in (-1, 1):
        p = (0, -0.08, side * 0.95)
        g.ball(p, 0.238, SEED, tone=side)
        for k in range(8):
            angle = pi * k / 4
            radius = 1.21 if k % 2 == 0 else 0.58
            q = (radius * cos(angle), p[1] + radius * sin(angle), p[2])
            g.line(p, q, 0.129, SEED, 0.005, tone=side)
    if reach:
        from ascent import ignition

        # Only the two tiny stars move from one section into another.
        start = len(w.tiles)
        w.add(g)
        for tile in w.tiles[start:]:
            tile.begin, tile.end = START + KINDLE, START + KINDLE + 5.5
        g.rods.clear()
        g.balls.clear()
        group = 0
        # A few falling ice crumbs separate from the two tips. Every
        # birth is tied to the time and position of its parent rail.
        ice = Model(vec(0, 0, 0), 963)
        rng = np.random.default_rng(7216)
        d = np.arange(5.0, 515.0, 1.88)
        d += rng.uniform(-0.73, 0.73, len(d))
        ends = leg.sparks(d, rng.choice([-1, 1], len(d)))
        for p, t, distance in zip(ends, ignition(d), d, strict=True):
            r = ice.r.uniform(0.076, 0.172) * (1 + distance / 540)
            ice.ball(p, r, FLURRY, tone=t)
        start = len(w.tiles)
        w.add(ice)
        for tile in w.tiles[start:]:
            tile.begin, tile.end = START + KINDLE, float(ignition(d[-1])) + 0.63
    for i in range(count):
        x = (i + 0.5) * SPACING
        for z in (-0.95, 0.95):
            # The two rail ends can bend as they form. Share vertices at
            # the joints, but move each timber as a single rigid piece.
            g.box((x, -0.083, z), (SPACING, 0.166, 0.23), SILVER, tone=0)
            g.box((x, -0.259, z), (SPACING, 0.186, 0.105), WEB, tone=0)
            g.box((x, -0.402, z), (SPACING, 0.10, 0.373), LIP, tone=0)
        g.box((x, -0.697, 0), (0.505, 0.49, 3.47), SLEEPER, tone=x)
        for side in (-1, 1):
            z = side * 1.73
            g.box((x, -0.672, z), (0.594, 0.54, 0.24), CAP, tone=x)
            g.box((x, -0.386, z), (0.621, 0.122, 0.32), RIME, tone=x)
            g.ball((x, -0.681, z + side * 0.128), (0.128, 0.128, 0.047), SPARK, tone=x)
        if i % 9 == 3:
            tip = g.r.uniform(0.73, 1.13)
            for k in range(4):
                u = pi * 0.5 * k
                g.line(
                    (x, -0.9, -1.89),
                    (x + tip * cos(u), -0.9 + tip * sin(u), -1.89),
                    0.134,
                    TIP,
                    0.004,
                    tone=x,
                )
        if g.r.random() < 0.72:
            g.ball(
                (x, g.r.uniform(-2.44, -0.91), g.r.uniform(-1.7, 1.7)),
                g.r.uniform(0.045, 0.113),
                TIP,
                tone=x,
            )
        if reach and (i == count - 1 or (i + 1) % 48 == 0):
            # Cull batches on the *finished* line, without inflating the
            # static harbour's shadow map to cover a kilometre of ice.
            start = len(w.tiles)
            w.add(g)
            xyz = leg.at_rail(leg.edge + np.arange(group, i + 2) * SPACING)
            lit = float(ignition(group * SPACING)) - 1 / 48
            for tile in w.tiles[start:]:
                tile.x0, _, tile.z0 = xyz.min(axis=0) - 6
                tile.x1, _, tile.z1 = xyz.max(axis=0) + 6
                leg.bounds(tile)
                tile.begin = max(tile.begin, lit)
                # The whole track has gone behind the seat on the turn.
                tile.end = min(tile.end, leg.entry + 19)
            group = i + 1
            g.rods.clear()
            g.balls.clear()
            g.triangles.clear()
    if not reach:
        w.add(g)


def harbour(leg):
    w = Landscape(leg)
    w.through = leg.edition in CLIMBS
    dock = landing(w)
    sound(w)
    pier(w)
    if leg.edition == "B31":
        from home_shore import mainland

        mainland(w, dock)
    if leg.edition == "B29":
        railway(w)
    elif leg.edition == "B28":
        star_rail(w)
    w.finish()
    if leg.edition in CLIMBS:
        from ascent import REACH

        w.shadow_stage = w.stage()
        railway(w, REACH)
    aboard(w)
    return w


class OpenSea(Passage):
    def install(self, ride):
        super().install(ride)
        boats = OFFSHORE if self.leg.edition in CLIMBS else BERTHS
        ride.scenery["moored"].write(
            np.array([(x, z, cos(a), sin(a)) for x, z, a in boats], "f4")
        )
        if self.leg.edition != "B28":
            ride.scenery["railAxis"].value = tuple(self.leg.chord(self.leg.edge, 1))

    def prepare(self, ride, t):
        if self.leg.edition != "B28":
            dt = 1.0 / 256.0
            start = leading_edge(self.leg, t)
            ride.scenery["front"].value = (
                start,
                (leading_edge(self.leg, t + dt) - start) / dt,
            )
            ride.snow.p["extraTravel"].value = tuple(
                float(self.leg.odometer(t, n) - ODOMETER(t, n)) for n in (0, 1)
            )
            return super().prepare(ride, t)
        age = np.clip((t - START - KINDLE + 0.09) / 0.87, 0.0, 1.0)
        nose = ODOMETER(t) - self.leg.start + self.leg.offsets[0] + 8.3
        # The first glint strikes the quay only when Pip's ice reaches it.
        ride.scenery["headway"].value = float(
            nose - 20 * (1 - age * age * (3 - 2 * age))
        )
        return super().prepare(ride, t)


def picture(seat, width=1280, samples=56, edition="B28"):
    leg = crossing(edition)
    if edition in CLIMBS:
        from cloudbank import CloudPass

        travel = CloudPass(leg)
    else:
        travel = OpenSea(leg)
    return Ride(
        harbour(leg),
        width,
        samples,
        600,
        cast=partial(Locomotive, leg=leg),
        edition=edition,
        cabin=seat,
        ridges=leg.ridges(),
        travel=travel,
    )
