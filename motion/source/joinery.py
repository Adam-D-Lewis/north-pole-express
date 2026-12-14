"""Extra carpentry on the same B20 foundations, for the lamplight pass."""

from math import atan, cos, pi, sin

import numpy as np
from bank import vec
from miniatures import BEAM, CREAM, FROST, IRON, OCHRE, POWDER, SNOWCAP, TEAL, WOOD

VERDIGRIS = 26
COPPER = 27
UNDER_EAVES = 28
FASCIA = 29


def spire(g, top):
    """Staggered rows of cut copper scales on four tapering sides."""
    u = g.r.uniform
    for side in range(4):
        a = pi / 2 * side + pi / 4
        q = vec(3.29 * cos(a), 13.34, 3.29 * sin(a) - 0.41)
        b = vec(-3.29 * sin(a), 13.34, 3.29 * cos(a) - 0.41)
        g.face((q, top, b), IRON)
        across = b - q
        n = np.cross(top - q, across)
        n /= np.linalg.norm(n)
        g.line(q + 0.062 * n, top, 0.139, COPPER, 0.056)

        def shingle(x, y, offset, corner=q, span=across, normal=n):
            return (1 - y) * (corner + x * span) + y * top + normal * offset

        for row in range(12):
            lo, hi = row / 12, (row + 1.035) / 12
            count = 9 - int(row * 0.73)
            phase = 0.5 if row % 2 == 0 else 0.0
            for i in range(count + int(phase > 0)):
                x0 = max(0.0, (i - phase) / count) + 0.010 / count
                x1 = min(1.0, (i + 1 - phase) / count) - 0.010 / count
                # A slight overlap, a curved lower lip and the seam beneath.
                left = shingle(x0, lo, 0.099)
                right = shingle(x1, lo, 0.099)
                toe = shingle((x0 + x1) * 0.5, lo - u(0.008, 0.019), 0.122)
                g.face(
                    (left, shingle(x0, hi, 0.021), shingle(x1, hi, 0.021), right, toe),
                    VERDIGRIS,
                )
                g.line(left, toe, 0.022, COPPER)
                g.line(toe, right, 0.022, COPPER)
                drift = (side == 1 and row < 3) or (
                    side == 2 and (x0 > 0.68 or row < 2)
                )
                if u(0, 1) < (0.56 if drift else 0.095):
                    g.line(
                        left + 0.026 * n, toe + 0.022 * n, u(0.024, 0.064), POWDER, 0.04
                    )
            if row in (0, 3, 7):
                p = (1 - lo) * q + lo * top
                g.ball(p, 0.151, COPPER)
        # Snow sits on the raised hips. Small ridges remain bare on one side.
        for i in range(27):
            f = i / 27
            if i < 3 or u(0, 1) < (0.96 - 0.49 * f):
                p = top * f + (1 - f) * q + 0.078 * n
                g.line(
                    p,
                    p + (top - q) / 26.5,
                    u(0.082, 0.177) * (1 - 0.27 * f),
                    SNOWCAP,
                    0.062,
                )
        g.line(q, b, 0.137, COPPER)
        g.line(q + n * 0.12, b + n * 0.12, 0.083, SNOWCAP)
        # Snow curls around the ledge and thins under the little copper cap.
        for j in range(17):
            t = (j + 0.27) / 17
            point = q + t * across + 0.146 * n + vec(0, 0.045, 0)
            g.ball(point, (0.263, u(0.092, 0.209), 0.24), SNOWCAP)
            if side == 2 and j % 5 == 1:
                g.line(
                    point,
                    point - vec(0.021, u(0.27, 0.526), 0.019),
                    0.043,
                    FROST,
                    0.004,
                )
    # The gold leaf finial has a dark collar below a little ball.
    g.line(top - vec(0, 0.29, 0), top + vec(0, 0.55, 0), 0.14, COPPER, 0.071)
    g.ball(top, 0.217, COPPER)
    for level in (5.47, 8.98, 12.53):
        g.box((0, level, -0.41), (4.15, 0.186, 4.05), BEAM)
        g.box((0, level + 0.127, -0.41), (4.23, 0.127, 4.12), SNOWCAP)
    for s in (-1, 1):
        for i in range(5):
            g.box((s * (0.19 + i * 0.321), 10.81, -2.285), (0.284, 3.16, 0.054), CREAM)
        for i in range(6):
            g.box((s * 1.927, 8.14, -1.94 + 0.585 * i), (0.11, 8.88, 0.08), BEAM)
        g.box((1.72 * s, 11.03, -2.46), (0.113, 3.13, 0.19), FASCIA)
    g.box((0, 12.44, -2.48), (3.4, 0.126, 0.31), COPPER)


def house_details(world, g, seed, w, d, peak, eave, pitch, festive, floors):
    """Quilted snow, scalloped fascia, lamplight and little carved details."""
    u = g.r.uniform
    for sign in (-1, 1):
        # Carved band and shadow under the projecting roof.
        run = w + 0.59
        slope = atan(pitch)
        centre = vec(sign * run * 0.5, peak - pitch * run * 0.5, 0)
        roll = -sign * slope
        length = run / cos(slope)
        g.box(centre + vec(0, -0.307, -0.19), (length, 0.39, 0.14), UNDER_EAVES, roll)
        g.box(centre + vec(0, -0.19, -1.06), (length, 0.17, 0.17), FASCIA, roll)
        g.box(centre + vec(0, 0.024, -1.025), (length, 0.133, 0.134), BEAM, roll)
        # Stained boards under the gable. A few catching the warm light.
        for i in range(1, 13):
            x = sign * (i - 0.27) * 0.35
            y = peak - pitch * abs(x)
            g.box((x, y - 0.51, -0.173), (0.119, 0.43, 0.157), WOOD)
        for i in range(15):
            x = run * (0.4 + i) / 15
            y = peak - x * pitch
            if festive or seed % 3 == 0:
                g.ball((x * sign, y - 0.212, -1.02), (0.118, 0.123, 0.103), CREAM)
            if u(0, 1) < 0.47:
                g.line(
                    (x * sign, y + 0.129, -1.09),
                    (x * sign + 0.034, y - u(0.26, 0.79), -1.084),
                    0.054,
                    FROST,
                    0.007,
                )
        # A hand-packed edge follows the pitch. The height variation is
        # correlated along the slope, with much finer flecks at the margin.
        phase = u(0, 6.28)
        for i in range(32):
            x = run * (i + 0.35) / 32
            y = (
                peak
                - pitch * x
                + 0.432
                + 0.089 * sin(phase + x * 2.54)
                + 0.061 * cos(7.86 * x + 0.31 * seed)
            )
            g.ball(
                (x * sign, y, -0.896),
                (u(0.175, 0.31), u(0.123, 0.258), u(0.217, 0.328)),
                SNOWCAP,
            )
            if i % 2 and u(0, 1) < 0.23:
                g.ball((x * sign, y - 0.13, -1.06), 0.13, POWDER)
        # Deep eave and small brackets give the side walls a shadow.
        g.box(
            (sign * (w + 0.07), eave - 0.23, d * 0.5),
            (0.37, 0.54, d + 0.17),
            UNDER_EAVES,
        )
        for x in np.linspace(0.03, d - 0.22, 9):
            g.box((sign * (w + 0.22), eave - 0.37, x), (0.75, 0.17, 0.17), BEAM)
            g.ball(
                (sign * (w + 0.63), eave - 0.12, x),
                (0.41, u(0.22, 0.49), 0.633),
                SNOWCAP,
            )
        roof_drift(world, g, sign, seed, w, d, peak, pitch)
        # A little sill snow and the light thrown by nearby windows.
        for floor in range(floors):
            y = 2.14 + floor * 3.07
            x = 2.76 * sign
            for i in range(9):
                g.ball(
                    (x - 0.79 + 0.201 * i, y - 0.785, -0.46),
                    (0.184, u(0.071, 0.159), 0.217),
                    SNOWCAP,
                )
            if floor == 0:
                world.pool(g.at((x, y, -0.48)), 1.67 * g.scale, 0.454)
        for i in range(9):
            x = sign * (1.24 + 0.41 * i)
            size = u(0.21, 0.52)
            g.ball((x, 0.04, -u(0.29, 0.61)), (size * 1.84, size, size), POWDER)
    if festive:
        for sign in (-1, 1):
            for i in range(12):
                t = i / 12
                x = sign * (0.4 + 3.87 * t)
                y = eave - 0.26 - 0.379 * sin(pi * t)
                g.ball((x, y, -0.237), (0.195, 0.161, 0.109), TEAL)
                if i % 3 == 1:
                    g.ball((x, y - 0.126, -0.327), 0.067, OCHRE)
    world.pool(g.at((0, eave + pitch * 1.26, -0.52)), 1.15 * g.scale, 0.49)


def clock_face(g):
    """Independent round enamel face and brass bezel for the belfry."""
    for radius, z, mat in [
        (1.46, -2.49, IRON),
        (1.34, -2.61, COPPER),
        (1.16, -2.752, 30),
    ]:
        rim = [
            (radius * sin(a), 7.23 + radius * cos(a), z)
            for a in np.linspace(0, 2 * pi, 48, endpoint=False)
        ]
        g.face(rim, mat, 0.67)
        for start, end in zip(rim, rim[1:] + rim[:1]):
            g.face(
                (
                    start,
                    end,
                    vec(*end) + vec(0, 0, 0.21),
                    vec(*start) + vec(0, 0, 0.21),
                ),
                mat,
                0.57,
            )
            if mat == COPPER:
                g.line(start, end, 0.094, mat, tone=0.57)


def roof_drift(world, g, sign, seed, w, d, peak, pitch):
    """A continuous rolling wool surface, turning under at the fascia."""
    from miniatures import Tile
    from scipy.ndimage import gaussian_filter

    rng = np.random.default_rng(seed * 19 + sign)
    x, z = np.meshgrid(
        np.linspace(0, w + 0.653, 44), np.linspace(-1.007, d + 1.061, 68)
    )

    def field(radius):
        q = gaussian_filter(rng.normal(size=x.shape), radius)
        return q / q.std()

    height = 0.691 + 0.077 * field(5.7) + 0.031 * field(2.31) + 0.011 * field(0.75)
    border = np.minimum(w + 0.653 - x, np.minimum(z + 1.007, d + 1.061 - z))
    height -= 0.337 * np.exp(-border / 0.154)
    y = peak - x * pitch + height
    local = np.stack([sign * x, y, z], -1)
    pts = (local @ g.turn) * g.scale + g.origin
    N = sign * np.cross(np.gradient(pts, axis=0), np.gradient(pts, axis=1))
    N /= np.maximum(1e-6, np.linalg.norm(N, axis=-1, keepdims=True))
    val = np.empty((*x.shape, 2))
    val[:] = (SNOWCAP, 0.68)
    mesh = np.concatenate([pts, N, val], axis=-1).reshape(-1, 8).astype("f4")
    ix = np.arange(x.size, dtype="i4").reshape(x.shape)[:-1, :-1, None]
    n = x.shape[1]
    world.tiles.append(Tile(2, mesh, ix + np.array([0, 1, n, n, n + 1, 1], dtype="i4")))
