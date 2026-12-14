"""Frost deposited on the glass. Main stems split repeatedly along a 60 degree lattice."""

import cv2 as cv
import math, random
from math import sin, cos, pi
import numpy as np


def etch(w, seed=346184):
    h = w * 9 // 16
    ss = 3 if w <= 1500 else 2
    scale = w / 1280 * ss
    rng = random.Random(seed)
    u = rng.uniform
    ice = np.zeros((ss * h, ss * w), np.uint8)

    def p(x, y):
        return (round(x * scale), round(y * scale))

    def stem(x, y, ang, length, thick, cap, kind=0):
        dx = cos(ang)
        dy = sin(ang)
        width = max(1, round(scale * thick))
        f = (x + length * dx, y + length * dy)
        c = rng.randint(115, 243)
        cv.line(ice, p(x, y), p(*f), c, width, cv.LINE_AA)
        if cap:
            i = 0
            t = u(0.08, 0.24)
            while t < 1:
                lx = x + length * dx * t
                ly = y + length * dy * t
                direction = 1 if i % 2 else -1
                size = length * (1.0 - t**1.5) * u(0.22, 0.48)
                if kind:
                    size *= 0.74
                if size > 1.25 and rng.random() > 0.13:
                    stem(
                        lx, ly, ang + direction * u(0.76, 1.05), size, thick * u(0.51, 0.8), cap - 1, kind
                    )
                t += u(0.032, 0.086) if length > 18 else u(0.063, 0.159)
                i += 1
        for k in range(max(1, int(length * 0.7))):
            a = rng.random()
            l = u(-1.0, 1.0) * thick
            pos = p(x + dx * length * a - dy * l, y + dy * length * a + dx * l)
            cv.circle(
                ice, pos, max(1, round(scale * u(0.15, 0.65))), rng.randint(60, 240), -1, cv.LINE_AA
            )

    for side in [0, 1]:
        x0 = 113 if not side else 1166
        for i, (x, y, a, r) in enumerate(
            [
                (-54, 29, 104, 37),
                (-43, 17, 68, 73),
                (-22, 7, 35, 67),
                (-6, 7, 16, 81),
                (16, 2, 51, 40),
                (67, 3, 27, 43),
                (97, 3, 39, 18),
            ]
        ):
            if side:
                a = 180 - a
            stem(x0 + x * (-1 if side else 1), y, pi / 180 * (a + u(-6, 6)), r * u(0.87, 1.13), 1.24, 3)
        for i in range(24):
            x = u(-48, 129)
            a = u(28, 131) if not side else u(51, 158)
            stem(
                x0 + x * (-1 if side else 1),
                8 + max(-x * 0.57, 0),
                a / 180 * pi,
                u(4, 24),
                u(0.25, 0.96),
                2,
            )
        for j in range(21):
            x = u(67, 136)
            y = 646 - max(0, 102 - x) * 0.57
            a = u(-130, -34) if not side else u(-148, -65)
            stem(x if not side else 1280 - x, y, a * pi / 180, u(8, 44), u(0.35, 1.4), 3)
        for i in range(4):
            x = 68 if not side else 1218
            a = u(-74, -17) if not side else u(-159, -114)
            stem(x, u(569, 629), a * pi / 180, u(19, 66), u(0.7, 1.46), 3)
    for j in range(445):
        x = u(86, 1190)
        stem(x, u(646, 655), u(-2.65, -0.51), u(3, 16) * u(0.48, 1.3), u(0.4, 1.3), 1, 1)
    for j in range(3100):
        x = u(83, 1201)
        y = 647 + rng.gauss(0, 2.7) - rng.expovariate(0.31)
        cv.circle(ice, p(x, y), max(1, int(scale * u(0.22, 1.2))), rng.randint(36, 239), -1, cv.LINE_AA)
    a = cv.resize(ice, (w, h), interpolation=cv.INTER_AREA).astype("f4") / 255.0
    blur = cv.GaussianBlur(a, (0, 0), 2.2 * w / 1280)
    return np.stack([a, blur], -1)


def frost(pat):
    h, w = pat.shape[:2]
    y, x = np.ogrid[:h, :w]
    y = y / h
    x = x / w
    warmth = (
        0.33 + 0.61 * np.clip((np.abs(x - 0.5) * 2.0) ** 3 + 0.1 * np.sin(x * 91), 0.0, 1.0)
    ).astype("f4")
    light = np.array([0.41, 0.56, 0.88], "f4") + warmth[..., None] * np.array([1.1, 0.245, -0.318], "f4")
    k = (pat[:, :, 0] * 1.04 + pat[:, :, 1] * 0.55).clip(0.0, 1.0)
    opacity = k[:, :, None]
    return np.dstack((light * opacity, opacity))
