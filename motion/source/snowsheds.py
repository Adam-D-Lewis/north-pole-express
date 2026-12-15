"""Two real timber galleries and the far portal of the first bend.

The same beams first frame the locomotive, then the passenger. All four
walls meet the distances in the soundtrack. Heights are above rail.
"""

from itertools import pairwise
from math import atan2, cos, pi, sin

import numpy as np
from bank import vec
from bends import RAILHEAD, SHEDS
from engine import BRASS
from joinery import VERDIGRIS
from miniatures import (
    BEAM,
    CREAM,
    GLASS,
    GOLD,
    GROUND,
    IRON,
    MORTAR,
    POWDER,
    RED,
    ROCK,
    SLATE,
    STONE,
    TEAL,
    WOOD,
    Model,
    Tile,
    ramp,
    spruce,
)


def box_beam(g, p, q, width, height, material):
    """A beam between two points, width across rail, height in its plane."""
    axis = q - p
    side = np.array([-axis[2], 0.0, axis[0]])
    side /= np.linalg.norm(side)
    rise = np.cross(side, axis)
    rise /= np.linalg.norm(rise)
    a, b = 0.5 * width * side, 0.5 * height * rise
    for u, v in ((a, b), (b, -a), (-a, -b), (-b, a)):
        g.face((p + u - v, p + u + v, q + u + v, q + u - v), material)


def bay(w, left, right, index):
    g = Model(vec(0, 0, 0), 1908 + index)
    rail = w.bend.at_rail
    length = right - left
    for side in (-1, 1):
        # Line the two walls above the parapet with long, sawn beams.
        def point(s, h, shift=0.0, side=side):
            return rail(s, h, side * (8.68 + shift))

        def beam(h, span, width, mat, shift=0.0):
            box_beam(
                g,
                point(left - 0.104, h, shift),
                point(right + 0.104, h, shift),
                width,
                span,
                mat,
            )

        beam(0.03, 1.506, 0.748, MORTAR)
        beam(0.834, 0.207, 0.92, SLATE)
        beam(0.972, 0.085, 0.936, POWDER)
        beam(0.627, 0.161, 0.834, STONE)
        beam(4.681, 0.418, 0.73, WOOD)
        beam(4.492, 0.102, 0.83, BEAM)
        beam(6.37, 0.514, 1.075, BEAM)
        for j in range(6):
            beam(4.992 + j * 0.245, 0.238, 0.383, WOOD)
        # Knee braces at both ends. The square post, iron strap, rivet and
        # bolt head have different depths on the way past the camera.
        for start, direction in ((left, 1.0), (right, -1.0)):
            s = start + 0.273 * direction
            pose = w.bend.chord(s, 1.239)
            post = Model(point(s, 0.0), 217 + index, atan2(pose[3], pose[2]))
            post.box((0, 3.463, 0), (0.634, 6.18, 0.636), WOOD)
            for k, h in enumerate((1.115, 3.454, 4.416)):
                post.box((0, h, 0), (0.709, 0.234 if k else 0.337, 0.701), IRON)
                for u in (-1, 1):
                    for v in (-1, 1):
                        post.ball((u * 0.169, h, v * 0.347), 0.038, BRASS)
            post.box((0, 0.842, 0), (0.808, 0.279, 0.856), BEAM)
            post.box((0, 4.138, 0), (0.811, 0.226, 0.839), BEAM)
            post.box((0, 4.328, 0), (0.981, 0.172, 1.014), WOOD)
            w.add(post)
            box_beam(
                g,
                point(s, 3.083),
                point(s + 1.648 * direction, 4.573),
                0.473,
                0.442,
                BEAM,
            )
            box_beam(
                g,
                point(s, 3.179),
                point(s + 1.538 * direction, 4.59),
                0.489,
                0.292,
                WOOD,
            )
        # Pitched, snow-loaded roof. A thin line of gold runs along the
        # fascia and there is a broad, flared eave over the portal.
        a, b = rail(left, 8.873, 0), rail(right, 8.873, 0)
        u, v = point(left, 6.814, 1.573), point(right, 6.814, 1.573)
        g.face((a, b, v, u), SLATE, reverse=side < 0)
        cap = vec(0, 0.27, 0)
        g.face((a + cap, b + cap, v + cap, u + cap), POWDER, reverse=side > 0)
        g.face((u, v, v + cap, u + cap), CREAM)
        beam(6.676, 0.283, 1.071, RED, 1.17)
        for s in np.linspace(left + 0.77, right - 0.77, 9):
            g.ball(point(s, 6.483, 1.412), 0.084, GOLD)
        # At the bridge the gallery also needs a sill and outriggers.
        box_beam(
            g,
            rail(left, -0.412, side * 0.88),
            point(left, -0.412, 0.53),
            0.631,
            0.673,
            BEAM,
        )
        box_beam(
            g,
            rail(right, -0.412, side * 0.88),
            point(right, -0.412, 0.53),
            0.631,
            0.673,
            BEAM,
        )
        if length > 7.0:
            beam(-0.683, 0.711, 0.882, BEAM)
    w.add(g)


def portal_frame(leg):
    """Local x follows the entrance tangent, even where the rails curve away."""
    x, z, u, v = leg.chord(leg.mouth, 4.3)
    return Model(vec(x, RAILHEAD, z), 85480, atan2(v, u))


def beneath_spur(frame, site):
    """Reserve the core of the hill for the trees planted on its upper mesh."""
    x, _, z = (site - frame.origin) @ frame.turn.T
    # hillside() reaches 90.64 m behind the mouth. Allow another two
    # metres for boughs at the shoulders of the 22 m half-width crown.
    return 0.0 < x < 91.0 and abs(z) < 24.0


def portal(w):
    """Masonry return, arch, coping and the snow-covered rock above the bore."""
    g = portal_frame(w.leg)
    spring = 4.825
    r = 7.66
    top = 10.74
    marine = w.sea
    for side in (-1, 1):
        wall = side * 9.861
        g.box((0.69, 4.96, wall), (2.93, 11.07, 4.516), MORTAR)
        g.box((13.1, 3.99, side * 8.51), (25.79, 9.54, 1.386), ROCK)
        for i in range(6):
            g.box(
                (-0.987, 0.376 + i * 0.813, side * (r + 0.59)),
                (0.433, 0.792, 1.201),
                VERDIGRIS if marine else STONE,
            )
            if marine:
                for z in (r + 0.16, r + 1.012):
                    g.ball(
                        (-1.208, 0.378 + i * 0.813, side * z),
                        (0.042, 0.082, 0.082),
                        BRASS,
                    )
        for y in (1.244, 4.772):
            g.box((-1.03, y, wall), (0.683, 0.362, 4.461), STONE)
        g.box((-1.012, 5.063, side * 11.18), (0.86, 11.381, 2.16), MORTAR)
        g.box((-1.131, 9.86, side * 11.18), (1.066, 0.68, 2.551), STONE)
        g.box((-1.131, 10.313, side * 11.18), (1.078, 0.274, 2.613), POWDER)
        # Fixed lamps, visible briefly under the leading edge of the roof.
        z = side * 9.44
        g.line((-1.19, 4.42, z), (-1.971, 4.42, z), 0.047, IRON)
        g.line((-1.27, 4.153, z), (-1.661, 4.42, z), 0.043, IRON)
        g.line((-1.83, 4.136, z), (-1.83, 4.447, z), 0.058, BRASS)
        g.line((-1.83, 3.34, z), (-1.83, 3.421, z), 0.097, IRON, 0.281)
        g.line((-1.83, 3.41, z), (-1.83, 3.974, z), 0.197, GLASS, 0.217, tone=0.736)
        g.line((-1.83, 3.968, z), (-1.83, 4.183, z), 0.326, TEAL, 0.091)
        for j in range(6):
            a = j * pi / 3
            x, v = -1.83 + 0.212 * cos(a), z + 0.212 * sin(a)
            g.line((x, 3.413, v), (x, 3.988, v), 0.022, IRON)
        g.line((-1.83, 3.807, z), (-1.83, 3.855, z), 0.251, BRASS)
        w.pool(g.at((-1.962, 3.676, side * 9.441)), 4.438, 0.81)

    def arch(t, extra):
        return spring + (3.544 + extra) * sin(t), (r + extra) * cos(t)

    for j in range(25):
        a, b = pi * j / 25, pi * (j + 1) / 25
        y, z = arch(a, 0.0)
        Y, Z = arch(b, 0.0)
        g.face(
            ((-0.821, y, z), (-0.821, Y, Z), (-0.821, top, Z), (-0.821, top, z)), MORTAR
        )
        g.face(((-0.823, y, z), (-0.823, Y, Z), (9.0, Y, Z), (9.0, y, z)), ROCK)
        # An individually cut keystone and two concentric rows of stone.
        for d, e, depth, stone in (
            (0.0, 1.013, -1.173, VERDIGRIS if marine else STONE),
            (1.033, 1.224, -1.35, BRASS if marine else CREAM),
        ):
            aa, bb = arch(a + 0.0022, d), arch(b - 0.0022, d)
            cc, dd = arch(b - 0.0022, e), arch(a + 0.0022, e)
            g.face(((depth, *aa), (depth, *bb), (depth, *cc), (depth, *dd)), stone)
        if marine:
            for dy in (0.192, 0.817):
                g.ball((-1.19, *arch((a + b) * 0.5, dy)), (0.069, 0.086, 0.086), BRASS)
    g.box((0.483, top, 0), (3.32, 0.534, 25.236), STONE)
    g.box((0.266, top + 0.412, 0), (3.312, 0.39, 25.344), POWDER)
    # The cap has a cutout underneath. Never fill the arch with terrain
    # when the passenger catches up with the engine.
    g.box((37.36, 9.071, 0), (72.86, 1.37, 19.731), ROCK)
    w.add(g)
    hillside(w, g)


def hillside(w, g):
    """One continuous, wind-scoured blanket over the actual open arch.

    Starting at the front lintel, turn the first row of the mesh down
    around the two sides of the mouth. No triangles cross the opening.
    """
    z = np.linspace(-77.0, 77.0, 401)[:, None]
    u = np.linspace(0.0, 1.0, 243)[None, :]
    r = abs(z)
    slope = ramp(r, 9.46, 32.0)
    reach = (19.0 + 2.93 * np.sin(z * 0.34) + 1.697 * np.cos(z * 0.57)) * slope
    x = 1.638 + u * 89.0 - (1.0 - u) ** 5 * reach
    ripple = np.sin(x * 0.483 - z * 0.57) + 0.61 * np.sin(1.32 * x + z * 0.71)
    ripple += 0.226 * np.cos(2.41 * z + 0.86 * x) + 0.155 * np.sin(x * 3.41 - z * 4.53)
    furrow = x + 1.61 * np.cos(z * 0.311) + 0.49 * ripple
    over = ramp(furrow, 1.0, 29.0)
    summit = 10.94 + over * (
        10.21 + 3.14 * np.sin(0.134 * x + 0.092 * z) + 0.853 * np.cos(0.47 * z)
    )
    wing = ramp(r, 9.0, 22.0)
    summit += 0.38 * ripple * (0.26 + 0.74 * over) + wing * 0.499 * ripple
    summit -= ramp(r, 13.0, 68.0) * 38.0 + ramp(x, 58.0, 90.0) * 38.0
    apron = ramp(r, 9.68, 11.56) * (1.0 - ramp(u, 0.0, 0.043 + 0.146 * slope))
    y = summit + apron * (-15.0 - summit)
    y += wing * (
        0.691 * np.sin(0.77 * furrow + 0.34 * np.cos(0.4 * x + 0.13 * z))
        + 0.872 * np.sin(0.22 * x + 0.32 * z + 0.553 * np.sin(0.314 * x))
    )
    xyz = np.stack(np.broadcast_arrays(x, y, z), axis=-1) @ g.turn + g.origin
    n = np.cross(np.gradient(xyz, axis=0), np.gradient(xyz, axis=1))
    n /= np.maximum(1e-9, np.linalg.norm(n, axis=-1, keepdims=True))
    rows, cols = y.shape
    a = np.empty((rows, cols, 8), dtype="f4")
    a[:, :, :3] = xyz
    a[:, :, 3:6] = n
    a[:, :, 6:] = (GROUND, 0.73)
    ids = np.arange(rows * cols, dtype="i4").reshape(rows, cols)[:-1, :-1, None]
    ix = ids + np.array([0, cols, 1, cols, cols + 1, 1], dtype="i4")
    w.tiles.append(Tile(2, a.reshape(-1, 8), ix))
    for i in range(249):
        row, col = g.r.randrange(rows), g.r.randrange(cols)
        p = xyz[row, col]
        if p[1] < -7.0 or n[row, col, 1] < 0.713:
            continue
        h = g.r.uniform(3.54, 10.73)
        spruce(w, p, h, h * g.r.uniform(0.18, 0.27), 41781 + i, 0.84, 0)


def shelters(w):
    if w.through:
        import timber

        timber.shelters(w)
        portal(w)
        return
    index = 0
    for pair, bays in zip(SHEDS, (2, 1)):
        path = np.linspace(*pair, bays + 1)
        for a, b in pairwise(path):
            bay(w, a, b, index)
            index += 1
    portal(w)
