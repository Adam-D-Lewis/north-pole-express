"""An articulated drawing on the pane. Each stroke can branch like fern frost."""

import cv2 as cv
import numpy as np
from math import cos, sin, pi, atan2, hypot, tau
from random import Random
from story import S, ease, bump, keyed, clamp

cv.setNumThreads(2)


def pt(x, y):
    return np.array((x, y), "f4")


def turn(a):
    return np.array([[cos(a), -sin(a)], [sin(a), cos(a)]], "f4")


def mix(a, b, t):
    return (1 - t) * np.asarray(a) + t * np.asarray(b)


def at(p, a=0, sx=1.0, sy=None):
    r = turn(a) @ np.diag([sx, sy if sy is not None else sx])
    return lambda x, y: np.asarray(p) + r[:, 0] * x + r[:, 1] * y


def unit(d):
    return d / (hypot(*d) + 1.0e-7)


def left(d):
    return pt(-d[1], d[0])


def bend(a, b, h=0.22):
    a = np.array(a)
    b = np.array(b)
    return np.array([a, (a + b) * 0.5 + left(b - a) * h, b])


def curve(points, closed=False, res=6):
    p = np.array(points, "f4")
    if len(p) < 3 or res <= 1:
        return p
    if closed:
        p = np.vstack([p[-1], p, p[:2]])
    else:
        p = np.vstack([p[:1], p, p[-1:]])
    a, b, c, d = [p[j : j + len(p) - 3, None] for j in range(4)]
    t = np.arange(res, dtype="f4")[None, :, None] / res
    path = (
        (
            b * 2
            + (c - a) * t
            + (a * 2 - b * 5 + c * 4 - d) * (t * t)
            + (-a + b * 3 - c * 3 + d) * (t * t * t)
        )
        * 0.5
    ).reshape(-1, 2)
    return path if closed else np.vstack([path, p[-2]])


def sample(line, ts):
    a = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))))
    return np.stack([np.interp(np.asarray(ts) * a[-1], a, line[:, i]) for i in (0, 1)], axis=-1)


def oval(p, r, q, angle=0):
    theta = np.linspace(0, tau, 48, endpoint=False)
    return np.stack([np.cos(theta) * r, np.sin(theta) * q], axis=1) @ turn(angle).T + p


def col(alpha, ice=1.0, rose=0, amber=0):
    return tuple(int(clamp(i) * 255) for i in (alpha * ice, alpha * rose, alpha * amber, alpha))


ICE = col(0.94)
WHITE = col(1.0)
LINEN = col(0.7)
HAZE = col(0.46)
TINT = col(0.29, 0.63)
NAVY = col(0.97, 0.0)
INK = col(0.82, 0.005)
DEEP = col(0.54, 0.012)
DARK = col(0.68, 0.013)
BERRY = col(1.0, 0.0, 1.0)
PINK = col(0.96, 0.13, 0.69, 0.03)
FIRE = col(0.99, 0.015, 0.35, 0.42)


class Strokes:
    def __init__(self, rect, s=3):
        x, y, w, h = rect
        self.rect = rect
        self.s = s
        self.base = pt(x, y)
        self.mat = np.zeros((h * s, w * s, 4), "u1")

    def coord(self, p):
        return np.rint((np.array(p) - self.base) * self.s).astype("i4")

    def radius(self, r):
        return max(1, int(round(self.s * r)))

    def dot(self, p, r, c=ICE):
        cv.circle(self.mat, self.coord(p), self.radius(r), c, -1)

    def poly(self, p, c):
        cv.fillPoly(self.mat, [self.coord(p)], c)

    def stroke(self, p, w=1, c=ICE, closed=False):
        cv.polylines(self.mat, [self.coord(p)], closed, c, self.radius(w))

    def line(self, p, w=1, c=ICE, twig=0, seed=0):
        a = curve(p)
        self.stroke(a, w, c)
        if twig:
            self.edges(a, twig, seed)
        return a

    def island(self, p, c=TINT, w=1.24, rim=ICE, twig=0, seed=0, smooth=True):
        a = curve(p, True) if smooth else np.array(p)
        self.poly(a, c)
        self.stroke(a, w, rim, True)
        if twig:
            self.edges(np.vstack([a, a[0]]), twig, seed)
        return a

    def ellipse(self, p, r, q, ang=0.0, fill=TINT, w=1.0, rim=ICE):
        a = oval(p, r, q, ang)
        if fill:
            self.poly(a, fill)
        if w > 0:
            self.stroke(a, w, rim, True)

    def edges(self, path, h, seed=33):
        rng = Random(seed + 144)
        length = np.linalg.norm(np.diff(path, axis=0), axis=-1).sum()
        n = max(1, int(length * 0.51))
        vals = np.linspace(0.014, 0.98, n)
        ps = sample(path, vals)
        ds = sample(path, vals + 0.016) - sample(path, vals - 0.016)
        # Tufts of white and transparent side branches.
        for j, (q, (dx, dy)) in enumerate(zip(ps, ds)):
            a = atan2(dy, dx) + rng.choice((-1, 1)) * rng.uniform(0.61, 1.27)
            l = rng.uniform(0.33, 1.21) * h
            k = q + pt(cos(a) * l, sin(a) * l)
            c = rng.choice((LINEN, HAZE, ICE, LINEN))
            self.stroke([q, k], rng.uniform(0.24, 0.58), c)
            if j % 3 == 0:
                self.dot(k, rng.uniform(0.27, 0.68), c)

    def fern(self, pts, l=5, w=0.84, spacing=3.0, seed=2, shade=ICE):
        rng = Random(seed)
        path = curve(pts)
        self.stroke(path, w, shade)
        extent = np.linalg.norm(np.diff(path, axis=0), axis=-1).sum()
        n = max(2, int(extent / spacing))
        vals = np.linspace(0.04, 0.95, n)
        p = sample(path, vals)
        d = sample(path, vals + 0.02) - sample(path, vals - 0.02)
        for j, (f, q, (dx, dy)) in enumerate(zip(vals, p, d)):
            for sign in [-1, 1]:
                theta = atan2(dy, dx) + sign * rng.uniform(0.53, 1.08)
                dist = l * rng.uniform(0.55, 1.23) * (0.3 + 0.7 * sin(f * pi) ** 0.7)
                k = q + pt(cos(theta), sin(theta)) * dist
                c = rng.choice([shade, LINEN, shade, HAZE])
                self.stroke([q, k], w * 0.6, c)
                self.dot(k, w * 0.49, c)
                if dist > 4.6:
                    a = theta + sign * 0.91
                    p2 = mix(q, k, 0.53)
                    self.stroke([p2, p2 + pt(cos(a), sin(a)) * dist * 0.29], w * 0.46, c)

    def stitch(self, pts, n=8, l=2.0, w=0.81, c=LINEN):
        a = curve(pts)
        tt = np.linspace(0.056, 0.944, n)
        for p, d in zip(sample(a, tt), sample(a, tt + 0.021) - sample(a, tt - 0.021)):
            v = (left(unit(d)) + unit(d) * 0.25) * l
            self.stroke([p - v, p + v], w, c)

    def flecks(self, p, R, n, seed=0, colset=(WHITE, LINEN, HAZE), radii=(0.23, 0.77)):
        rng = Random(seed)
        for i in range(n):
            a = rng.random() * tau
            q = rng.random() ** 0.5
            self.dot(
                p + pt(R[0] * cos(a) * q, R[1] * sin(a) * q), rng.uniform(*radii), rng.choice(colset)
            )

    def spark(self, p, r, c=WHITE):
        path = [
            p + pt(cos(i * pi / 4), sin(i * pi / 4)) * r * (1.0 if i % 2 == 0 else 0.248)
            for i in range(8)
        ]
        self.poly(path, c)

    def rgba(self, grain=0.16):
        x, y, w, h = self.rect
        a = (
            cv.resize(self.mat, (round(w * S), round(h * S)), interpolation=cv.INTER_AREA).astype("f4")
            / 255.0
        )
        # The ice picks up a golden filament from the reading lights in the car.
        ink, red, amber, opacity = cv.split(a)
        rng = np.random.default_rng(83636)
        glints = rng.uniform(1.0 - grain, 1.0 + grain, ink.shape).astype("f4")
        ice = ink * glints
        rgb = ice[:, :, None] * np.array([1.77, 1.369, 1.14], "f4")
        rgb += red[:, :, None] * np.array([1.27, 0.015, 0.014], "f4")
        rgb += amber[:, :, None] * np.array([1.54, 0.446, 0.041], "f4")
        rgb += np.maximum(0.0, opacity - ink)[:, :, None] * np.array([0.004, 0.013, 0.045], "f4")
        # Transparent blue occlusion beneath the crystal edge, very soft at the glass.
        edge = cv.GaussianBlur(opacity, (0, 0), 1.93 * S)
        outer = np.minimum(1.0, opacity + (1.0 - opacity) * edge * 0.844)
        a[:, :, :3] = rgb
        a[:, :, 3] = outer
        return a


def lay(bg, src, rect, mask=1.0, light=0.15):
    x, y, w, h = rect
    H, W = bg.shape[:2]
    if S != 1.0:
        x, y, w, h = [round(u * S) for u in rect]
        if isinstance(mask, np.ndarray):
            mask = cv.resize(mask, (w, h))
    l, r = max(0, -x), min(w, W - x)
    top, bot = max(0, -y), min(h, H - y)
    if r <= l or bot <= top:
        return
    fg = src[top:bot, l:r]
    frame = bg[top + y : bot + y, l + x : r + x]
    if isinstance(mask, np.ndarray):
        mask = mask[top:bot, l:r, None]
    fg = fg * mask
    frame *= 1.0 - fg[:, :, 3:4]
    frame += fg[:, :, :3]
    if light:
        hot = np.maximum(fg[:, :, :3] - 0.49, 0.0)
        frame += light * cv.GaussianBlur(hot, (0, 0), 3.12 * S)
