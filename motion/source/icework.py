"""Small tools for drawing original articulated frost tracery into the glass pass.

Coordinates are in the local frame of each bone. Every frond is seeded in this
frame, so its barbs, highlights and grains stay put through changes of pose.
"""

import re
from contextlib import contextmanager
from functools import lru_cache
from itertools import pairwise
from math import cos, degrees, exp, pi, sin
from random import Random

import numpy as np
import skia as sk

PEARL = "ffe5cf"
LIGHT = "fff6e4"
SILK = "ffdabfee"
PALE = "ead9d8b0"
FINE = "f6dece8c"
COLD = "c6e4ffbe"
INK = "121c38"
SHADOW = "132342a8"
GREY = "637baf55"


def clamp(x):
    return min(1.0, max(0.0, x))


def ease(a, b, t):
    x = clamp((t - a) / (b - a))
    return x * x * (3 - 2 * x)


def bump(t, c, w):
    return exp(-(((t - c) / w) ** 2))


def keys(t, *pairs):
    """Interpolate a list of timed poses with a brief settle on each key."""
    for (a, x), (b, y) in pairwise(pairs):
        if t <= b:
            return x + (y - x) * ease(a, b, t)
    return pairs[-1][1]


def glide(t, *keys):
    """Shape-preserving Hermite spline. Only true extrema come to rest."""
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]

    def slope(i):
        if i <= 0 or i >= len(keys) - 1:
            return 0
        ta, a = keys[i - 1]
        tb, b = keys[i]
        tc, c = keys[i + 1]
        before, after = (b - a) / (tb - ta), (c - b) / (tc - tb)
        return 2 * before * after / (before + after) if before * after > 0 else 0

    i = next(i for i, (x, _) in enumerate(keys) if x > t)
    ta, a = keys[i - 1]
    tb, b = keys[i]
    dt = tb - ta
    u = (t - ta) / dt
    return (
        a
        + (b - a) * u * u * (3 - 2 * u)
        + dt * u * (1 - u) * ((1 - u) * slope(i - 1) - u * slope(i))
    )


def turn(p, a, offset=(0, 0)):
    c, s = cos(a), sin(a)
    x, y = p
    return (offset[0] + c * x - s * y, offset[1] + s * x + c * y)


@lru_cache(1024)
def rgba(c):
    return int(c[:6], 16) | ((int(c[6:8], 16) if len(c) > 6 else 255) << 24)


def linear(a, b, *colors):
    return sk.GradientShader.MakeLinear([a, b], list(map(rgba, colors)))


def radial(x, y, r, *colors):
    return sk.GradientShader.MakeRadial((x, y), r, list(map(rgba, colors)))


@lru_cache(2048)
def path(data):
    p = sk.Path()
    cmds = {
        "M": (2, p.moveTo),
        "L": (2, p.lineTo),
        "Q": (4, p.quadTo),
        "C": (6, p.cubicTo),
        "Z": (0, p.close),
    }
    args = re.findall(r"[MLQCZ]|-?\d*\.?\d+(?:e[-+]?\d+)?", data)
    i = 0
    while i < len(args):
        op = args[i]
        count, action = cmds[op]
        action(*map(float, args[i + 1 : i + 1 + count]))
        i += 1 + count
    return p


def shape(s):
    return path(s) if isinstance(s, str) else s


def curve(*pts):
    p = sk.Path().moveTo(*pts[0])
    if len(pts) == 2:
        return p.lineTo(*pts[1])
    if len(pts) == 3:
        return p.quadTo(*pts[1], *pts[2])
    return p.cubicTo(*pts[1], *pts[2], *pts[3])


@lru_cache(2048)
def brush(c, w):
    ink = sk.Paint(AntiAlias=True)
    if isinstance(c, str):
        ink.setColor(rgba(c))
    else:
        ink.setShader(c)
    if w:
        ink.setStyle(sk.Paint.kStroke_Style)
        ink.setStrokeWidth(w)
        ink.setStrokeCap(sk.Paint.kRound_Cap)
        ink.setStrokeJoin(sk.Paint.kRound_Join)
    return ink


class Glass:
    def __init__(self, box, samples=3):
        x, y, w, h = box
        self.box = box
        self.data = np.zeros((h * samples, w * samples, 4), np.uint8)
        self.c = sk.Canvas(
            self.data, sk.ColorType.kRGBA_8888_ColorType, sk.AlphaType.kPremul_AlphaType
        )
        self.c.scale(samples, samples)
        self.c.translate(-x, -y)

    @contextmanager
    def joint(self, x=0, y=0, a=0, sx=1.0, sy=None):
        c = self.c
        c.save()
        c.translate(x, y)
        if a:
            c.rotate(degrees(a))
        if sx != 1 or sy is not None:
            c.scale(sx, sy if sy is not None else sx)
        yield
        c.restore()

    @contextmanager
    def clip(self, p):
        self.c.save()
        self.c.clipPath(shape(p), True)
        yield
        self.c.restore()

    def line(self, p, w=1.0, col=PEARL):
        if w > 0:
            self.c.drawPath(shape(p), brush(col, w))

    def body(self, p, fill, edge=PEARL, w=1.6):
        p = shape(p)
        if fill:
            self.c.drawPath(p, brush(fill, 0))
        if edge:
            self.line(p, w, edge)

    def oval(self, x, y, rx, ry, col, edge=None, w=1.0):
        if min(rx, ry) <= 0.001:
            return
        q = sk.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry)
        self.c.drawOval(q, brush(col, 0))
        if edge:
            self.c.drawOval(q, brush(edge, w))

    def dot(self, x, y, r, col=LIGHT):
        self.c.drawCircle(x, y, r, brush(col, 0))

    def glint(self, x, y, r, shade=LIGHT):
        self.dot(x, y, r * 0.25, shade)
        self.oval(x, y, r, r * 0.073, shade)
        self.oval(x, y, r * 0.072, r * 1.35, shade)

    def grains(self, p, n, seed, amount=1.0):
        pm = sk.PathMeasure(shape(p), False, 2.0)
        r = Random(seed)
        length = pm.getLength()
        for _ in range(n):
            (x, y), _ = pm.getPosTan(length * r.random())
            self.dot(
                x + r.gauss(0, 2.2),
                y + r.gauss(0, 2.2),
                r.uniform(0.18, 0.84) * amount,
                r.choice([PEARL, FINE, COLD, PALE]),
            )

    def dust(self, box, density, seed=1, colors=(LIGHT, FINE, PALE, COLD), size=1.0):
        x, y, w, h = box
        r = Random(seed)
        for i in range(density):
            self.dot(
                x + w * r.random(),
                y + h * r.random(),
                (0.25 + 0.62 * r.random() ** 2) * size,
                r.choice(colors),
            )

    def taper(self, p, w=2.0, col=PEARL, tip=0.0):
        """Taper along a curved centre line with an elliptical chisel."""
        pm = sk.PathMeasure(shape(p), False, 2.0)
        L = pm.getLength()
        if L <= 0.01:
            return
        res = min(42, int(L / 4) + 4)
        left, right = [], []
        for i in range(res + 1):
            u = i / res
            (x, y), (a, b) = pm.getPosTan(L * u)
            r = 0.5 * (tip + (w - tip) * (1 - u) ** 0.71)
            left.append((x - r * b, y + r * a))
            right.append((x + r * b, y - r * a))
        self.c.drawPath(sk.Path().addPoly(left + right[::-1], True), brush(col, 0))

    def feather(
        self,
        p,
        size=7,
        w=1.7,
        seed=4,
        step=5.6,
        side=0,
        col=PEARL,
        barbs=0,
        grow=1.0,
        trim=True,
        shine=0.09,
    ):
        """A fern growing along a path. A seed picks each crystal's habit."""
        if grow <= 0:
            return
        p = shape(p)
        pm = sk.PathMeasure(p, False, 2.0)
        length = pm.getLength()
        if length < 0.2:
            return
        r = Random(seed)
        if grow < 1:
            p = sk.Path()
            pm.getSegment(0.0, min(length, length * grow * 1.14), p, True)
        if trim:
            self.taper(p, w, col, tip=0.22)
        else:
            self.line(p, w, col)
        n = max(1, int(length / step))
        for j in range(n):
            u = (j + r.uniform(0.16, 0.82)) / n
            age = clamp((1.14 * grow - u) / 0.14)
            if age <= 0:
                break
            (x, y), (a, b) = pm.getPosTan(u * length)
            k = side or (-1 if j % 2 else 1)
            v = k * r.uniform(0.39, 0.98)
            dx, dy = a * cos(v) - b * sin(v), b * cos(v) + a * sin(v)
            h = age * size * r.uniform(0.63, 1.31) * (0.49 + 0.59 * sin(pi * (0.93 * u + 0.07)))
            base = min(3.4, max(0.75, size * 0.238)) * r.uniform(0.78, 1.32) * age
            bend = k * r.uniform(-0.05, 0.22) * h
            end = (x + dx * h, y + dy * h)
            # Slightly curved, asymmetric branchlet ending in a point.
            mx = x + 0.62 * h * dx - bend * dy
            my = y + 0.62 * h * dy + bend * dx
            leaf = (
                sk.Path()
                .moveTo(x, y)
                .cubicTo(
                    mx - base * dy,
                    my + base * dx,
                    end[0] - 0.13 * h * dx - base * 0.52 * dy,
                    end[1] - 0.13 * h * dy + base * 0.52 * dx,
                    *end,
                )
            )
            leaf.cubicTo(
                end[0] - 0.13 * h * dx + base * 0.35 * dy,
                end[1] - 0.13 * h * dy - base * 0.35 * dx,
                mx + 0.55 * base * dy,
                my - 0.55 * base * dx,
                x,
                y,
            ).close()
            tint = r.choice([col, col, SILK, COLD, PALE])
            self.c.drawPath(leaf, brush(tint, 0))
            if barbs and h > 5.5:
                for i in range(barbs):
                    f = 0.17 + 0.51 * i / barbs
                    g = h * (0.35 - 0.06 * i)
                    sign = k * (-1 if i % 2 else 1)
                    qx = x + f * h * dx - bend * 0.37 * dy
                    qy = y + f * h * dy + bend * 0.37 * dx
                    self.line(
                        curve(
                            (qx, qy),
                            (qx + g * (dx - 0.8 * dy * sign), qy + g * (dy + 0.8 * dx * sign)),
                        ),
                        0.8 + base * 0.21,
                        tint,
                    )
            if r.random() < shine:
                self.dot(*end, r.uniform(0.47, 1.09) * age, LIGHT)
            if r.random() < 0.56:
                self.dot(x + r.gauss(0, 2.6), y + r.gauss(0, 2.6), r.uniform(0.29, 0.78), tint)
