"""Conifers on the lake side of the track. Branchlets, twig fans and small irregular snow pillows."""

import math

import numpy as np
from bank import Grove, unit, vec


class Firs(Grove):
    def powder(self, p, q, r, u, m=0.7):
        # Uneven pillows over clumps of needles. The surface turns down towards the hanging tip.
        rnd = self.r.uniform
        d = np.linalg.norm(q - p)
        n = 1 + int(d / (r * 1.55))
        for j in range(n):
            a = rnd(0.7, 1.16) * r
            alpha = (j + 0.55) / n
            shade = max(0.05, min(0.94, u + rnd(-0.15, 0.18)))
            v = (
                p * (1.0 - alpha)
                + q * alpha
                + vec(rnd(-0.24, 0.24) * r, rnd(0.52, 0.95) * r, rnd(-0.27, 0.27) * r)
            )
            self.ball(v, vec(a * 1.24, rnd(0.61, 0.98) * a, a * 1.19), 2, shade)
            if self.r.random() < m:
                b = vec(rnd(-0.8, 0.8), rnd(0.06, 0.41), rnd(-0.72, 0.72)) * a
                self.ball(
                    v + b, a * random_radii(self.r, 0.32, 0.68), 2, shade * 0.85 + 0.05
                )

    def conifer(
        self, t, z, top, height, width, lean=0, full=1.0, snow=0.86, visible=None
    ):
        rnd = self.r.uniform
        mini = self.style == 1
        leader = vec(0, -top, z) - self.velocity * t
        root = leader + vec(lean, -height, 0)
        self.rod(root, leader, height * 0.016, 0.007, 0)
        up = unit(leader - root)
        scale = height / 3.6
        tier_n = int(rnd(12, 15) * full)
        u0 = rnd(0, 6.28)
        if visible is None:
            visible = height
        for tier in range(tier_n):
            down = (tier + 0.47) / tier_n
            y = down * 0.948
            if y * height > visible:
                break
            count = 3 + (tier > 0) + int(down * 4.4)
            main = leader + (root - leader) * y
            phase = u0 + tier * 2.43
            for i in range(count):
                a = phase + (i + rnd(-0.1, 0.1)) * 6.28318 / count
                along = vec(math.cos(a), 0, math.sin(a))
                side = vec(-along[2], 0, along[0])
                L = width * (0.07 + 1.06 * down**0.99) * rnd(0.81, 1.16)
                shade = rnd(0.23, 0.84)
                start = main + vec(0, rnd(-0.105, 0.089) * scale, 0)
                droop = rnd(0.28, 0.75) * (0.72 + down * 0.51)
                tip = rnd(0.07, 0.36)

                def bough(v, start=start, L=L, along=along, droop=droop, tip=tip):
                    return start + L * (v * along + up * (-droop * v + tip * v**5))

                last = start
                for j in range(3):
                    v = (j + 1.0) / 3
                    p = bough(v)
                    r = scale * (0.023 + 0.009 * down)
                    self.rod(last, p, r * (1.3 - v), r * (1.06 - v), 3)
                    last = p
                n = 2 + int(L / 0.16)
                bend = rnd(0.04, 0.24)
                powder = self.r.random() < snow
                for j in range(n):
                    f = (j + 0.15) / n
                    origin = bough(f)
                    incline = 1.0 - f
                    spread = (L * 0.2 + 0.068 * scale) * (0.42 + 0.7 * incline)
                    r = (0.069 + 0.018 * incline) * scale
                    if mini:
                        r *= 0.86 + 0.13 * down
                    r *= rnd(0.88, 1.12)
                    for sign in (1.0, -1.0):
                        tipdir = unit(
                            sign * side * rnd(0.57, 1.1)
                            + along * rnd(0.38, 1.06)
                            + vec(0, rnd(-0.6, 0.1) + bend - 0.2 * down, 0)
                        )
                        tip1 = origin + tipdir * rnd(0.82, 1.32) * spread
                        self.rod(origin, tip1, r * 0.74, r * 0.055, 3)
                        half = (origin + tip1) * 0.5
                        if self.r.random() < 0.68:
                            self.ball(half, vec(0.97, 0.78, 1.01) * r, 3, shade)
                        for k in range(3 if mini else 5):
                            base = origin + (tip1 - origin) * rnd(0.15, 0.92)
                            d = tipdir + vec(
                                rnd(-0.85, 0.85), rnd(-0.92, 0.75), rnd(-0.69, 0.69)
                            )
                            length = r * rnd(0.93, 1.52)
                            self.rod(
                                base, base + d * length, r * rnd(0.12, 0.32), 0.001, 3
                            )
                        if powder and self.r.random() < 0.68:
                            self.powder(origin, tip1, r * rnd(0.73, 1.03), shade, 0.36)
                    if powder and self.r.random() < 0.9:
                        self.powder(origin, bough((j + 1.0) / n), r * 1.17, shade, 0.62)
                tuft = bough(1.0)
                for k in range(4):
                    dv = (
                        0.11
                        * scale
                        * vec(rnd(-0.76, 0.76), rnd(-0.64, 0.71), rnd(-0.72, 0.72))
                    )
                    self.rod(
                        tuft,
                        tuft + dv + along * 0.094 * scale,
                        0.0192 * scale,
                        0.001,
                        3,
                    )
                if powder and self.r.random() < 0.75:
                    self.ball(
                        tuft + vec(0, 0.028 * scale, 0),
                        vec(0.061, 0.051, 0.061) * scale,
                        2,
                        shade,
                    )
        # A small broken leader with patches of snow.
        for i in range(17):
            a = i * 2.4
            pos = leader - up * (i + 1) * 0.015 * scale
            edge = pos + vec(0.064 * math.cos(a), 0.121, 0.064 * math.sin(a)) * scale
            self.rod(pos, edge, 0.017 * scale, 0.002, 3)
        self.powder(
            leader - up * 0.24 * scale,
            leader + up * 0.029 * scale,
            0.067 * scale,
            0.88,
            0.79,
        )

    def plant(self):
        # Pin the crossing time in all three shots so the viewer can compare the light.
        self.conifer(2.12, 10.8, -0.95, 5.15, 1.39, -0.12, snow=0.84, visible=4.60)


def random_radii(r, a, b):
    return np.array([r.uniform(a, b) for _ in range(3)])
