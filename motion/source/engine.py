"""A clockwork green locomotive, tender and lit carriages for the two bends.

All model coordinates are local to a car. The positive x axis points toward
the headlamp, y is height above rail, and the visible side of the boiler is
at negative z. The running gear is driven by distance travelled.
"""

from itertools import pairwise
from math import cos, pi, sin

import moderngl as gl
import numpy as np
from bank import vec
from bends import RAILHEAD, SHEDS
from miniatures import GOLD, IRON, POWDER, SHADOW, SLATE, Model
from rails import PASSAGE
from scipy.optimize import brentq
from window_seat import SHUTTER, SOURCE

BLACK, GREEN, CLARET, SCARLET, BRASS, STEEL, WINDOW, HEADLAMP = range(32, 40)
RADIUS = 1.122
STACK = 5.86
RIM = 6.36


def drum(g, origin, axis, sections, finish, count=20, cap=None):
    """Turn a stepped profile around a boiler, roof, funnel or wheel axis."""
    direction = np.eye(3)[axis]
    a, b = np.eye(3)[(axis + 1) % 3], np.eye(3)[(axis + 2) % 3]
    ring = np.array(
        [
            a * cos(j * 2 * pi / count) + b * sin(j * 2 * pi / count)
            for j in range(count)
        ]
    )
    rows = [origin + direction * x + r * ring for x, r in sections]
    for i, (p, q) in enumerate(pairwise(rows)):
        for j in range(count):
            g.face((p[j - 1], p[j], q[j], q[j - 1]), finish[i], 0.63)
    for i, side in ((-1, False), (0, True)):
        g.face(rows[i], finish[i] if cap is None else cap, 0.49, side)


def tire(g, x, radius, z, driver=False):
    # The steel tyre meets the rails. The spokes and the eccentric pin
    # get their own rotations, leaving the sideframes on their bogies.
    g.line((x, radius, -z), (x, radius, z), 0.164, BLACK)
    for k in (-1, 1):
        rim = z * k
        drum(
            g,
            vec(x, radius, rim),
            2,
            [
                (-0.122, radius * 0.93),
                (-0.081, radius),
                (0.081, radius),
                (0.122, radius * 0.93),
            ],
            [STEEL, IRON, STEEL],
            20 if driver else 12,
            BLACK,
        )
        if not driver:
            g.ball((x, radius, rim + 0.137 * k), (0.183, 0.183, 0.095), IRON)
            g.ball((x, radius, rim + 0.204 * k), 0.083, BRASS)


def drivers(g):
    for i in range(3):
        x = -2.2 + 2.49 * i
        tire(g, x, RADIUS, 1.073, True)
        for k in (-1, 1):
            ring = k * 1.216
            for j in range(18):
                a, b = pi * j / 9, pi * (j + 1) / 9
                p = (x + 0.95 * cos(a), RADIUS + 0.95 * sin(a), ring)
                q = (x + 0.95 * cos(b), RADIUS + 0.95 * sin(b), ring)
                g.line(p, q, 0.083, SCARLET)
                g.line((x, RADIUS, ring), p, 0.054, CLARET + 512 * (i + 1))
            g.ball((x, RADIUS, ring), (0.33, 0.33, 0.228), BRASS)
            g.line(
                (x, RADIUS, k * 1.23),
                (x + 0.544, RADIUS, k * 1.461),
                0.128,
                CLARET + 512 * (i + 1),
            )
            g.ball((x, RADIUS, k * 1.578), 0.167, BRASS + 512 * 4)
    for side in (-1, 1):
        g.line(
            (-2.2, RADIUS, 1.51 * side),
            (2.78, RADIUS, 1.51 * side),
            0.092,
            STEEL + 512 * 4,
        )
        g.line(
            (2.78, RADIUS, 1.62 * side),
            (5.96, RADIUS, 1.62 * side),
            0.098,
            BRASS + 512 * 5,
        )
        g.box((5.96, 1.128, 1.45 * side), (1.702, 0.726, 0.64), GREEN)
        for j in (-1, 1):
            g.box((5.96 + 0.721 * j, 1.128, 1.45 * side), (0.13, 0.777, 0.697), BRASS)


def emblem(g, x, y, z, r):
    # An eight-point compass rose repeats the insignia in the third tunnel.
    for j in range(8):
        a = j * pi / 4
        size = r * (0.76 if j % 2 else 1)
        g.line(
            (x, y, z), (x + size * cos(a), y + size * sin(a), z), 0.26 * r, BRASS, 0.021
        )
    g.ball((x, y, z), 0.184 * r, GOLD)


def engine():
    g = Model(vec(0, 0, 0), 6652)
    # The steel frame, scarlet buffer beam and a snow plough with brass lip.
    g.box((-0.14, 1.62, 0), (16.911, 1.028, 1.849), BLACK)
    g.box((-0.25, 2.184, 0), (16.75, 0.237, 3.34), CLARET)
    g.box((8.171, 1.736, 0), (0.384, 1.049, 3.61), SCARLET)
    for sign in (-1, 1):
        g.face(
            (
                (8.251, 1.424, 0),
                (8.091, 1.424, sign * 1.746),
                (8.411, 0.176, sign * 1.84),
                (9.386, 0.176, 0),
            ),
            CLARET,
            reverse=sign < 0,
        )
        g.line((9.386, 0.176, 0), (8.411, 0.176, sign * 1.84), 0.069, BRASS)
        g.line((7.83, 1.686, 1.174 * sign), (8.823, 1.686, 1.174 * sign), 0.248, BLACK)
        g.line((-8.45, 2.287, sign * 1.66), (8.113, 2.287, sign * 1.66), 0.066, BRASS)
    for x in (-6.87, -5.13, 4.77, 6.61):
        tire(g, x, 0.696, 0.982)
    drivers(g)
    # Cast brass boiler hoops, enamel jacket, smokebox and a round door.
    drum(
        g,
        vec(0, 3.366, 0),
        0,
        [
            (-4.088, 1.31),
            (-2.94, 1.31),
            (-2.79, 1.21),
            (4.363, 1.21),
            (4.503, 1.26),
            (7.371, 1.26),
            (7.519, 1.18),
            (7.601, 1.10),
            (7.686, 0.981),
            (7.831, 0.912),
        ],
        [BLACK, BRASS, GREEN, BRASS, BLACK, BRASS, BLACK, BRASS, BLACK],
        24,
    )
    for x in (-2.47, 0.416, 3.226, 7.116):
        drum(
            g,
            vec(x, 3.366, 0),
            0,
            [(-0.071, 1.252 if x < 4 else 1.31), (0.071, 1.252 if x < 4 else 1.31)],
            [BRASS],
        )
    for k in (-1, 1):
        g.line((-4.74, 3.742, k * 1.314), (7.516, 3.742, k * 1.314), 0.068, BRASS)
        g.line((-5.13, 2.59, k * 1.26), (6.844, 2.59, k * 1.26), 0.186, BLACK)
        for j in range(12):
            x = -3.927 + j * 0.96
            g.line((x, 3.74, k * 1.104), (x, 3.74, k * 1.348), 0.055, BLACK)
            g.ball((x, 2.308, 1.69 * k), 0.056, GOLD)
    # A pair of domes, a bell and the flared black stack.
    for x, r in ((-1.173, 0.625), (1.866, 0.507)):
        g.line((x, 4.35, 0), (x, 5.08, 0), r, BRASS)
        g.ball((x, 5.13, 0), (r, 0.412, r), BRASS)
        g.line((x, 4.39, 0), (x, 4.617, 0), r * 1.244, GREEN, r * 1.073)
    g.line((3.69, 4.471, 0), (3.69, 5.037, 0), 0.396, BRASS, 0.199)
    g.ball((3.69, 5.099, 0), 0.214, BRASS)
    drum(
        g,
        vec(STACK, 0, 0),
        1,
        [
            (4.52, 0.791),
            (4.79, 0.467),
            (5.25, 0.481),
            (5.39, 0.673),
            (6.03, 0.929),
            (6.12, 0.961),
            (6.222, 1.006),
            (RIM, 0.932),
        ],
        [BRASS, BLACK, BRASS, BLACK, BRASS, BLACK, BLACK],
    )
    # A warm headlamp housing, two little marker lamps, and a glowing cab.
    g.box((7.66, 4.458, 0), (0.559, 0.829, 0.949), BLACK)
    drum(
        g,
        vec(0, 4.45, 0),
        0,
        [(7.663, 0.437), (7.938, 0.557), (8.066, 0.527)],
        [BRASS, BRASS],
    )
    g.ball((8.118, 4.45, 0), (0.257, 0.456, 0.456), HEADLAMP)
    for k in (-1, 1):
        g.ball((7.898, 2.55, k * 1.486), 0.204, HEADLAMP)
    g.box((-6.22, 3.748, 0), (4.328, 2.976, 3.274), GREEN)
    g.box((-6.237, 2.877, 0), (4.34, 0.911, 3.317), CLARET)
    g.box((-6.17, 5.361, 0), (5.144, 0.298, 3.892), BLACK)
    g.box((-6.212, 5.514, 0), (5.105, 0.141, 3.828), POWDER)
    for k in (-1, 1):
        for x in (-7.133, -5.379):
            g.box((x, 4.217, k * 1.663), (1.474, 1.463, 0.088), BRASS)
            g.box((x, 4.217, k * 1.717), (1.277, 1.255, 0.076), WINDOW, tone=0.93)
            g.line(
                (x - 0.651, 4.452, k * 1.76), (x + 0.651, 4.452, k * 1.76), 0.067, BLACK
            )
        emblem(g, -6.167, 2.829, k * 1.711, 0.526)
        g.line((-8.54, 5.26, 1.92 * k), (-3.86, 5.26, 1.92 * k), 0.071, BRASS)
        g.line((-8.518, 2.376, k * 1.649), (-8.518, 0.583, k * 1.649), 0.074, IRON)
        for i in range(4):
            g.box((-8.176, 1.95 - i * 0.416, k * 1.655), (0.938, 0.081, 0.517), STEEL)
    return g


def underframe(g, half, truck):
    g.box((0, 1.116, 0), (half * 2, 0.42, 3.08), BLACK)
    g.box((0, 1.338, 0), (half * 2, 0.224, 3.291), CLARET)
    for k in (-1, 1):
        g.box((k * (half + 0.27), 1.12, 0), (0.603, 0.32, 0.976), BLACK)
        for end in (-1, 1):
            tire(g, k * truck + end * 0.959, 0.574, 0.97)
            g.box((k * truck, 0.806, end * 1.134), (3.33, 0.37, 0.441), BLACK)
            g.box((k * truck, 0.91, end * 1.352), (2.59, 0.081, 0.179), STEEL)


def tender():
    g = Model(vec(0, 0, 0), 1523)
    underframe(g, 5.481, 3.71)
    g.box((0, 2.807, 0), (10.726, 2.921, 3.292), GREEN)
    g.box((0, 4.146, 0), (10.841, 0.382, 3.441), CLARET)
    for k in (-1, 1):
        for x in (-5.185, 5.185):
            g.box((x, 2.752, k * 1.659), (0.151, 2.68, 0.14), BRASS)
        for y in (1.663, 3.85):
            g.box((0, y, k * 1.659), (10.488, 0.111, 0.144), BRASS)
        emblem(g, 0, 2.729, k * 1.705, 1.046)
        for sign in (-1, 1):
            g.box((sign * 2.86, 2.73, k * 1.72), (3.82, 0.071, 0.071), BRASS)
    # Uneven pile of coal, with a little frost gathered around the lip.
    for i in range(96):
        x = g.r.uniform(-4.866, 4.876)
        y = 4.337 + 0.663 * (1.0 - abs(x / 5))
        g.ball((x, y, g.r.uniform(-1.17, 1.17)), g.r.uniform(0.206, 0.479), BLACK)
    for k in (-1, 1):
        g.line((-5.352, 4.34, k * 1.626), (5.352, 4.34, k * 1.626), 0.121, POWDER)
    return g


def coach(number):
    g = Model(vec(0, 0, 0), 24731 + number)
    underframe(g, 8.635, 5.67)
    g.box((0, 2.916, 0), (16.806, 3.04, 3.268), CLARET)
    g.box((0, 4.411, 0), (17.051, 0.307, 3.631), BLACK)
    g.box((0, 4.642, 0), (16.884, 0.35, 3.186), SLATE)
    g.box((0, 4.826, 0), (16.945, 0.179, 3.22), POWDER)
    for k in (-1, 1):
        g.box((k * 8.561, 2.692, 0), (0.917, 2.707, 1.763), BLACK)
        for y in (1.612, 2.332, 4.194):
            g.box((0, y, k * 1.668), (16.87, 0.072, 0.064), BRASS)
        g.line((-8.484, 4.495, k * 1.795), (8.484, 4.495, k * 1.795), 0.088, POWDER)
        for j in range(-5, 6):
            x = j * 1.459
            color = 0.14 if j in (-5, 5) else g.r.uniform(0.44, 0.97)
            g.box((x, 3.269, k * 1.651), (1.291, 1.621, 0.101), BLACK)
            g.box((x, 3.269, k * 1.724), (1.132, 1.382, 0.081), WINDOW, tone=color)
            g.line(
                (x - 0.643, 3.649, k * 1.78), (x + 0.643, 3.649, k * 1.78), 0.061, IRON
            )
            if g.r.random() < 0.39:
                g.ball((x + 0.16, 2.776, k * 1.806), (0.261, 0.37, 0.053), SHADOW)
            g.ball((x, 4.286, k * 1.79), 0.067, GOLD)
        for j in (-1, 1):
            x = j * 7.25
            g.box((x, 2.077, k * 1.686), (1.38, 1.27, 0.094), GREEN)
            g.line((x - 0.51, 1.42, k * 1.87), (x + 0.51, 1.42, k * 1.87), 0.083, STEEL)
        emblem(g, 0.0, 1.96, k * 1.734, 0.371)
    for x in (-4.9, 0.0, 4.9):
        g.box((x, 4.967, 0), (0.621, 0.282, 0.933), SLATE)
        g.box((x, 5.111, 0), (0.64, 0.092, 0.945), POWDER)
    return g


def aboard(w):
    """Append the moving geometry only after culling the static scenery."""
    for car in range(len(w.leg.offsets)):
        g = engine() if car == 0 else tender() if car == 1 else coach(car)
        start = len(w.tiles)
        w.add(g)
        for tile in w.tiles[start:]:
            tile.data[:, -2] += 128 + 64 * car
            tile.begin, tile.end = w.leg.entry - 12.0, w.leg.entry + 19.0


def exhaust(leg, *, cutoff=None):
    """Return emission times, arrival times, wheel turns and the cutoff.

    When the engine reaches a visible portal the last beats reach the
    window a little later. Only B26 cuts away early on the coast.
    """
    if leg.mouth is not None:
        end = brentq(
            lambda t: leg.odometer(t) + leg.offsets[0] + STACK - leg.mouth,
            leg.entry,
            leg.end,
        )
    elif cutoff is None:
        end = PASSAGE["TUNNELS"][5][0]
    else:
        end = cutoff
    t = np.linspace(leg.entry - 18.0, end + 2.0, 2001)
    x, z, u, v = leg.stock(t)[:, 0, :].T
    forward = STACK
    if hasattr(leg, "vertical"):
        forward, top = leg.mounted(leg.vertical(t)[:, 0], STACK, RIM)
    point = np.column_stack((x + u * forward, z + v * forward))
    # Refine the travel time to the seat as it moves towards the source.
    # On the faster, climbing line two extra iterations account for both
    # the height change and the motion during the previous estimate.
    lag = 0.0
    for _ in range(4 if hasattr(leg, "vertical") else 2):
        distance = np.linalg.norm(point - leg.path(t + lag)[:, :2], axis=1)
        if hasattr(leg, "vertical"):
            distance = np.hypot(distance, top - leg.cabin(t + lag)[:, 0])
        lag = distance / 340.0
    arrival = t + lag
    if leg.mouth is not None:
        end = np.interp(end, t, arrival)
    return t, arrival, leg.odometer(t) / (2 * pi * RADIUS), end


def vapor(leg, t):
    """Emit in world space at the stack position at the time of each puff."""
    ticks = 12
    birth = np.floor(t * ticks) - np.arange(120)
    age = t - birth / ticks
    cohort = 1 + 0.129 * np.cos(birth * 2.63) + 0.092 * np.cos(birth * 1.6)
    s = leg.odometer(t - age) + leg.offsets[0]
    x, z, u, v = leg.chord(s, 5.83).T
    wind = 0.35 + 0.27 * np.cos(birth * 0.253)
    growth = 1 - np.exp(-age * 1.17)
    tube, outlet = STACK, RAILHEAD + RIM
    if hasattr(leg, "vertical"):
        tube, outlet = leg.mounted(leg.incline(s, 5.83), STACK, RIM)
    forward = tube + 2.23 * growth - 2.31 * age
    side = 0.717 * age + 0.86 * np.sin(birth * 0.67 + age * 0.366) * growth
    xyz = np.column_stack(
        (
            x + u * forward + v * side,
            outlet
            + 0.056
            + age * (1.14 + wind)
            + 2.89 * growth
            + 0.676 * growth * np.cos(birth * 1.62),
            z + v * forward - u * side,
        )
    )
    size = (0.754 + 1.39 * growth + 0.586 * age) * cohort
    opacity = (
        (0.34 + 0.42 * np.exp(-age))
        * np.clip(age * 14.0, 0.0, 1.0)
        * (1.0 - age * 0.1) ** 1.67
    )
    # Four exhaust beats per driver revolution. Once emitted, each puff
    # keeps its original phase as it drifts over the trestle.
    opacity *= 0.86 + 0.16 * np.cos(4 * (s - leg.offsets[0]) / RADIUS)
    if leg.mouth is not None:
        # Curls already over the bridge continue to drift after the
        # chimney has passed under cover. No new steam through the hill.
        opacity *= np.clip((leg.mouth - s - STACK) / 3.0, 0.0, 1.0)
    if leg.name == "fauske":
        for enter, leave in SHEDS:
            opacity *= np.clip(
                np.maximum(enter - s - STACK, s + STACK - leave) / 2.3, 0.0, 1.0
            )
    # Blend the most distant wisps first. The depth test also respects
    # foreground boughs, the cab roof and the metal lip of the funnel.
    view = leg.pose(t)
    order = np.argsort(-(xyz[:, 0] * view[3] + xyz[:, 2] * view[2]))
    steam = np.column_stack((xyz, size, opacity, birth % 177.0, age))[order]
    # Warm haze in front of the lens. Negative ages identify the headlight.
    front = np.arange(24) * 0.713
    d = 8.17 + front
    x, z, u, v = leg.stock(t)[0]
    level = RAILHEAD + 4.45 - 0.071 * front
    if hasattr(leg, "vertical"):
        d, level = leg.mounted(leg.vertical(t)[0], d, 4.45 - 0.071 * front)
    halo = np.column_stack(
        (
            x + d * u,
            level,
            z + d * v,
            0.984 + 0.197 * front,
            0.165 * np.exp(-0.172 * front),
            front,
            -np.ones_like(front),
        )
    )
    return np.vstack((steam, halo)).astype("f4")


class Locomotive:
    """One matrix per vehicle, plus steam which has left the locomotive."""

    def __init__(self, ctx, size, leg):
        self.leg = leg
        self.p = ctx.program(
            vertex_shader=(SOURCE / "vapor.vert").read_text(),
            fragment_shader=(SOURCE / "vapor.frag").read_text(),
        )
        self.count = len(vapor(leg, leg.entry))
        self.p["size"].value = size
        self.buffer = ctx.buffer(reserve=self.count * 7 * 4, dynamic=True)
        self.smoke = ctx.vertex_array(
            self.p, [(self.buffer, "3f 4f /i", "center", "puff")]
        )

    def prepare(self, t, terrain):
        ride = self.leg
        self.active = -12.0 <= t - ride.entry <= 19.0
        if self.active:
            dt = SHUTTER * 0.5
            now = ride.stock(t)
            delta = (ride.stock(t + dt) - ride.stock(t - dt)) / (2 * dt)
            terrain["stock"].write(now.astype("f4"))
            terrain["advancing"].write(delta.astype("f4"))
            if hasattr(ride, "vertical"):
                slopes = ride.vertical(t)
                rates = (ride.vertical(t + dt) - ride.vertical(t - dt)) / (2 * dt)
                terrain["incline"].write(np.hstack((slopes, rates)).astype("f4"))
            terrain["mileage"].value = (
                t,
                float(ride.odometer(t)),
                float(ride.odometer(t, 1)),
            )
            terrain["lampAxis"].value = tuple(now[0])
            self.buffer.write(vapor(ride, t))
        else:
            terrain["lampAxis"].value = (0.0, 0.0, 0.0, 0.0)

    def draw(self, t, jitter):
        if self.active:
            self.p["course"].value = self.leg.pose(t).tolist()
            self.p["jitter"].value = jitter
            self.smoke.render(mode=gl.TRIANGLE_STRIP, vertices=4, instances=self.count)
