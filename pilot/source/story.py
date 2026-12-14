"""Shared timing and coordinates. X runs along the platform, Y points out the window."""

import math, os
import numpy as np
from scipy.interpolate import PchipInterpolator

FPS = 24
W = int(os.environ.get("NPE_WIDTH", "1280"))
S = W / 1280.0
FOCAL = 0.795
HORIZON = 0.456
EYE = 1.745
START = 12.4
SPEED = PchipInterpolator(
    [0, START, 13.85, 17.25, 19.96, 22.4, 24.4, 26.36, 30.4, 37, 48, 60, 64],
    [0, 0, 0.45, 1.72, 3.02, 4.4, 5.6, 6.6, 8.2, 9.5, 10.7, 10.95, 10.96],
)
ARC = SPEED.antiderivative()


def distance(t):
    return float(ARC(max(t, 0.0)))


def velocity(t):
    return float(SPEED(max(t, 0.0)))


def clamp(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def ease(a, b, x):
    v = clamp((x - a) / (b - a))
    return v * v * (3 - 2 * v)


def bump(t, at, duration=0.25):
    u = (t - at) / duration
    return math.exp(-u * u)


def keyed(t, keys):
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            return x + (y - x) * ease(a, b, t)
    return keys[-1][1]


def seat(t):
    """Camera at the right window, looking horizontally across a straight line."""
    d = distance(t)
    v = velocity(t)
    f = v / 10.0
    s = math.sin
    body = 0.22 * ease(10, 13, t) + 0.78 * ease(12.3, 19, t)
    starts = 0.0028 * bump(t, 12.84, 0.44) * s((t - 12.61) * 12.0)
    jolt = 0.00165 * bump(t, 10.20, 0.15) * s((t - 10.12) * 66.0)
    bounce = sum(
        0.0022 * math.exp(-(((t - u) / 0.17) ** 2)) * s((t - u) * 32)
        for u in [13.6, 14.25, 17.25, 17.68, 19.96, 20.28, 22.4, 22.65, 24.4, 24.61, 26.36, 26.54]
    )
    dz = (
        jolt
        + starts
        + bounce
        + body
        * (
            0.0038 * s(3.35 * t)
            + 0.00136 * s(6.74 * t)
            + 0.00222 * s(0.512 * d)
            + 0.00085 * f * s(13.25 * t)
        )
    )
    dy = body * (0.0083 * s(2.25 * t) + 0.0032 * s(1.15 * t + 0.24) + 0.0011 * s(0.67 * d))
    roll = body * 0.00078 * s(t * 2.15 + 0.25) + 0.00056 * body * s(0.7 * d + 0.5)
    pitch = body * (0.00125 * s(2.6 * t) + 0.00051 * s(5.2 * t + 0.7)) + 0.23 * starts + 0.17 * bounce
    yaw = 0.0006 * body * s(1.39 * t)
    return (-d, dy, EYE + dz), (math.pi / 2 + pitch, roll, yaw)


def screen(p, t, w=W):
    pos, rot = seat(t)
    x, y, z = [p[i] - pos[i] for i in range(3)]
    pitch, roll, yaw = rot[0] - math.pi * 0.5, rot[1], rot[2]
    xx = x + yaw * y - roll * z
    zz = z + roll * x - pitch * y
    yy = y - yaw * x + pitch * z
    return ((0.5 + FOCAL * xx / yy) * w, (HORIZON * 9 / 16 - FOCAL * zz / yy) * w, yy)


if __name__ == "__main__":
    for t in range(12, 61, 2):
        print(t, round(velocity(t), 2), round(distance(t), 2))
