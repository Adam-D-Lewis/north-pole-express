"""Scenery construction kit. All anchors and dimensions are in metres.

The camera crosses x=0 at t=0. A timetable entry fixes where a building or
tree stands, never its speed on screen. Frames can be rendered out of order.
"""

import random
from dataclasses import dataclass
from math import cos, pi, sin

import numpy as np
from bank import unit, vec
from firs import Firs
from window_seat import ANGLE, SPEED, VX, VZ

WATER = -13.8
WOOD, BERRY, POWDER, PINE, IRON, GROUND = range(6)
RED, GLASS, BEAM, SHADOW, SLATE, ROCK, CREAM, OCHRE, TEAL, BRICK = range(6, 16)
GOLD, RUBY, JADE, LAMP, RAIL, BLUE, STONE, MORTAR, SNOWCAP, FROST = range(16, 26)
UP = vec(0, 1, 0)


def site(t, depth, height=0):
    """World position of a landmark that passes the pane's centre at t."""
    return vec(-VX * t, height, depth + VZ * t)


def crossing(x, z):
    t = -x / VX
    return t, z - VZ * t


def project(p, t):
    """Position as a fraction of frame dimensions, before subpixel jitter."""
    x, y, z = p - site(t, 0)
    return 0.5 + 0.801 * x / z, 0.417 - 0.801 * (16 / 9) * y / z


def ramp(x, a, b):
    f = np.clip((x - a) / (b - a), 0, 1)
    return f * f * (3 - 2 * f)


@dataclass
class Tile:
    shape: int
    data: np.ndarray
    indices: np.ndarray | None = None

    def __post_init__(self):
        a = self.data
        # Conservative bounds include long branches, gable peaks and pier caps.
        if self.shape == 0:
            pad = np.max(a[:, 6:8])
            pts = np.concatenate((a[:, :3], a[:, 3:6]))
        elif self.shape == 1:
            pad = np.max(a[:, 3:6])
            pts = a[:, :3]
        else:
            pad = 0
            pts = a[:, :3]
        self.x0, _, self.z0 = pts.min(axis=0) - pad
        self.x1, _, self.z1 = pts.max(axis=0) + pad
        # Extremes of the horizontal viewing frustum. Include extra width for
        # the lens, exposure interval, and the edge of the water reflection.
        self.begin = float((-self.x1 - 0.65 * self.z1) / (VX - 0.65 * VZ))
        self.end = float((0.65 * self.z1 - self.x0) / (VX + 0.65 * VZ))

    def visible(self, t):
        return self.begin <= t <= self.end


class Set:
    def __init__(self, edition="B20"):
        self.edition = edition
        self.tiles = []
        self.smoke = []
        self.pools = []

    def pool(self, point, width, energy=1.0):
        self.pools.append((*point, width, energy))

    def add(self, model):
        for i, items in enumerate([model.rods, model.balls, model.triangles]):
            if items:
                self.tiles.append(Tile(i, np.asarray(items, "f4")))

    def landscape(self, height, start, end, depth, step=0.3):
        # Use a single normal field before cutting into tiles. Adjacent tiles
        # then have identical boundary vertices and lighting.
        at = np.linspace(start, end, int((end - start) * VX / step) + 1)
        t, z = np.meshgrid(at, np.linspace(7, depth, int((depth - 7) / step) + 1))
        x = -t * VX
        w = z + VZ * t
        y = height(x, w)
        xyz = np.stack((x, y, w), axis=-1)
        n = np.cross(np.gradient(xyz, axis=1), np.gradient(xyz, axis=0))
        n /= np.linalg.norm(n, axis=2, keepdims=True)
        mat = np.empty((*x.shape, 2))
        mat[:] = (GROUND, 0.65)
        buf = np.concatenate((xyz, n, mat), axis=-1).astype("f4")
        unit = max(12, round(16 / step))
        for j in range(0, len(z) - 1, unit):
            for i in range(0, len(at) - 1, unit):
                a = buf[j : j + unit + 1, i : i + unit + 1]
                if a[:, :, 1].max() < WATER:
                    continue
                h, w = a.shape[:2]
                ix = np.arange(w * h, dtype="i4").reshape(h, w)[:-1, :-1].reshape(-1, 1)
                ix = ix + np.array([0, 1, w, 1, w + 1, w], dtype="i4")
                self.tiles.append(Tile(2, a.reshape(-1, 8).copy(), ix))


class Model:
    """Local x goes right along the front, z goes through to the back wall."""

    def __init__(self, origin, seed=0, yaw=0, scale=1.0):
        self.origin = origin
        self.r = random.Random(seed)
        self.scale = scale
        self.turn = np.array(
            [[cos(yaw), 0, sin(yaw)], [0, 1, 0], [-sin(yaw), 0, cos(yaw)]]
        )
        self.rods = []
        self.balls = []
        self.triangles = []

    def at(self, p):
        return self.origin + np.dot(p, self.turn) * self.scale

    def ball(self, p, r, m, tone=None):
        rr = np.broadcast_to(r, (3,)) * self.scale
        shade = self.r.random() if tone is None else tone
        self.balls.append((*self.at(p), *rr, 0, 0, m, shade))

    def line(self, p, q, r, m, end=None, tone=None):
        shade = self.r.random() if tone is None else tone
        self.rods.append(
            (
                *self.at(p),
                *self.at(q),
                r * self.scale,
                (r if end is None else end) * self.scale,
                m,
                shade,
            )
        )

    def face(self, points, mat, tone=None, reverse=False):
        pts = np.asarray(points)
        if reverse:
            pts = pts[::-1]
        pts = pts @ self.turn * self.scale + self.origin
        n = unit(np.cross(pts[1] - pts[0], pts[2] - pts[0]))
        shade = self.r.random() if tone is None else tone
        vertices = [(*p, *n, mat, shade) for p in pts]
        for k in range(1, len(pts) - 1):
            self.triangles.extend((vertices[0], vertices[k], vertices[k + 1]))

    def box(self, center, size, m, roll=0, tone=None):
        a, b, c = np.array(size) / 2
        u = vec(cos(roll), sin(roll), 0) * a
        v = vec(-sin(roll), cos(roll), 0) * b
        w = vec(0, 0, c)
        p = np.asarray(center)
        shade = self.r.random() if tone is None else tone
        for i, j, k in [(u, v, w), (v, w, u), (w, u, v)]:
            self.face(
                (p - i - j + k, p + i - j + k, p + i + j + k, p - i + j + k), m, shade
            )
            self.face(
                (p - i - j - k, p - i + j - k, p + i + j - k, p + i - j - k), m, shade
            )

    def prism(self, outline, z0, z1, m, tone=None):
        # Outline is counterclockwise viewed on the x/y plane.
        pts = [(*p, z0) for p in outline]
        back = [(*p, z1) for p in outline]
        self.face(pts, m, tone, True)
        self.face(back, m, tone)
        for j in range(len(pts)):
            self.face((pts[j - 1], pts[j], back[j], back[j - 1]), m, tone)

    def garland(self, a, b, n, sag=0.2, radius=0.06, colors=(GOLD,), wire=True):
        prev = np.array(a)
        for i in range(n + 1):
            f = i / n
            p = np.array(a) * (1 - f) + np.array(b) * f - UP * (4 * sag * f * (1 - f))
            if i and wire:
                self.line(prev, p, 0.017, IRON)
            self.ball(p, radius, colors[i % len(colors)])
            prev = p


class Grove(Firs):
    """Reuse B19's individual twig fans and berries at the front of a stand."""

    def plant(self):
        self.triangles = []
        self.balls = self.spheres


def tall_fir(world, base, h, width, seed, snow=0.85):
    g = Grove("B2", seed=seed, train=SPEED, direction=1.0, angle=ANGLE)
    t, z = crossing(base[0], base[2])
    g.conifer(t, z, -base[1] - h, h + 0.24, width, g.r.uniform(-0.25, 0.25), 1.16, snow)
    world.add(g)


def berry_bush(world, base, h, seed):
    g = Grove("B2", seed=seed, train=SPEED, direction=1.0, angle=ANGLE)
    t, z = crossing(base[0], base[2])
    g.bush(t, z, -base[1] - h, h + 0.17, 0.86, 5, h * 0.26, 0.78)
    world.add(g)


def spruce(world, base, h, r, seed, snow=0.82, detail=1, festive=False):
    """Layered sweep of the limbs, with a second smaller fan under each bough."""
    g = Model(base, seed)
    u = g.r.uniform
    lean = u(-0.05, 0.05) * h
    g.line((0, -0.3, 0), (lean, h, 0), h * 0.014, WOOD, 0.012)
    phase = u(0, 6.28)
    tiers = [9, 13, 16][detail]
    for j in range(tiers):
        frac = (j + 0.6) / tiers
        hub = vec(lean * (1 - frac), h * (1 - 0.935 * frac), 0)
        count = 5 + detail + int(3 * frac)
        for i in range(count):
            a = phase + 2.4 * j + 2 * pi * (i + u(-0.14, 0.14)) / count
            d = vec(cos(a), 0, sin(a))
            side = vec(d[2], 0, -d[0])
            span = r * (0.07 + frac**0.87) * u(0.69, 1.24)
            center = hub + UP * (u(-0.18, 0.18) * h / tiers)
            v = d * span - UP * (u(0.23, 0.64) * span)
            size = (0.14 + 0.121 * frac) * h / tiers
            size = min(size, span * 0.41)
            g.line(center, center + v, size * 1.33, PINE, 0.028)
            g.line(
                center + v * 0.71,
                center + v + d * (h * 0.018) + UP * 0.047,
                size * 0.68,
                PINE,
                0.014,
            )
            shade = u(0.11, 0.89)
            snowy = u(0, 1) < snow
            if snowy:
                g.line(
                    center + UP * size,
                    center + v + UP * size * 0.48,
                    size * 1.19,
                    POWDER,
                    size * 0.37,
                    shade,
                )
            for k in range(2 + detail * 2):
                f = (k + u(0.36, 0.99)) / (2 + detail * 2)
                b = center + v * f
                offset = (1 - f) * span * 0.3
                branch = (
                    side * ((-1) ** k * u(0.26, 1) * offset)
                    + d * (0.12 * span)
                    - UP * size * u(0.36, 1.11)
                )
                g.line(b, b + branch, size * 0.93, PINE, 0.014)
                if snowy:
                    w = (1.27 - 0.38 * f) * size * u(0.69, 1.44)
                    g.ball(
                        b + UP * size * 0.66 + branch * 0.29,
                        (w * 1.25, w * 0.72, w * 1.19),
                        POWDER,
                        shade,
                    )
                if detail > 0:
                    inv = -1 if k % 2 == 0 else 1
                    tip = (
                        b
                        + branch * 0.5
                        + side * inv * u(0.08, 0.27) * span * (1.0 - f * 0.62)
                        - UP * size * u(0.2, 1.38)
                    )
                    g.line(b, tip, size * 0.72, PINE, 0.011)
                    if snowy and u(0.0, 1.0) < 0.76:
                        w = size * u(0.4, 1.1)
                        g.ball(
                            tip * 0.74 + b * 0.26 + UP * size * 0.57,
                            (w * 1.31, w * 0.79, w * 1.24),
                            POWDER,
                            shade,
                        )
                    if detail == 2:
                        for tip1 in (tip, b + branch):
                            for k1 in range(2):
                                twig = (
                                    tip1
                                    + side * size * u(-0.86, 0.86)
                                    + d * size * u(0.51, 1.35)
                                    - UP * size * u(-0.4, 0.6)
                                )
                                g.line(
                                    tip1 * 0.74 + b * 0.26,
                                    twig,
                                    size * 0.25,
                                    PINE,
                                    0.005,
                                )
            if festive and j > 0:
                p = center + v * 1.015
                m = [GOLD, RUBY, JADE, GOLD, RUBY, GOLD][(i + j * 3) % 6]
                g.ball(p, 0.083, m)
    g.ball((lean, h - 0.05, 0), (0.14, 0.23, 0.14), POWDER)
    if festive:
        for i in range(8):
            a = i * pi / 4
            length = 0.52 if i % 2 == 0 else 0.32
            g.line(
                (lean, h + 0.36, 0),
                (lean + length * cos(a), h + 0.36 + length * sin(a), 0),
                0.13,
                LAMP,
                0.014,
            )
        world.pool(g.at((0, 1.0, -0.9)), 3.5, 0.91)
    world.add(g)
