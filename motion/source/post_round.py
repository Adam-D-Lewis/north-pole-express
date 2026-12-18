"""Snow contact and footfall times for the two little platform helpers."""

from math import pi, sin, tau

import numpy as np
from reunion import soft, turn, vector

SPEED = 0.813
STRIDE = 0.793
STANCE = 0.594
BASE = 0.058
MAIL = (25.51, 8.963)
GIFT = (14.418, 8.578)
BEAT = 24.375
INTERVALS = ((20.375, 23.4), (22.625, 27.54))


def location(which, t):
    if which == 0:
        return vector(*MAIL, BASE)
    return vector(GIFT[0] - SPEED * (t - BEAT), GIFT[1], BASE)


def phase(t, side):
    return ((t - BEAT) / STRIDE + (0.5 if side < 0 else 0.0)) % 1.0


def boot(which, t, side):
    """Local to a body moving down the quay, looking along negative Y."""
    if which == 0:
        return vector(0.121 * side, 0.037 * side, 0.0), 0.0
    u = phase(t, side)
    v = soft(u, STANCE, 1.0)
    dy = STRIDE * SPEED * (u - 0.5 * STANCE - v)
    lift = max(0.0, (u - STANCE) / (1.0 - STANCE))
    h = sin(pi * lift) ** 2
    toe = sin(tau * lift)
    return vector(0.091 * side, dy, 0.083 * h + 0.034 * toe * toe), 0.298 * toe


def yaw(which):
    return -0.15 if which == 0 else -pi / 2


def feet(which, t):
    """World-space soles. Use these same coordinates for contact shadows."""
    center = location(which, t)
    r = turn(z=yaw(which))
    for side in (-1, 1):
        p, _ = boot(which, t, side)
        yield center + r @ (p + vector(0, -0.049, 0))


def shadows(t, camera):
    from polar_track import project

    out = np.zeros((4, 4), "f4")
    for which in range(2):
        for i, p in enumerate(feet(which, t)):
            depth = float((p - camera[:, 3]) @ -camera[:, 2])
            if depth > 0.1:
                x, y = project((*p[:2], BASE), camera)
                out[2 * which + i] = (
                    x,
                    y,
                    1025.28 / depth,
                    np.exp(-11 * (p[2] - BASE)),
                )
    return out
