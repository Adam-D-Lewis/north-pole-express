"""Snow fields, windbreaks and the things that grow under them along B25."""

import random
from functools import lru_cache
from math import cos, pi, sin

import numpy as np
from bank import vec
from harbour import cottage, lamp
from miniatures import (
    BEAM,
    BERRY,
    CREAM,
    GROUND,
    POWDER,
    RED,
    ROCK,
    SHADOW,
    WATER,
    WOOD,
    Model,
    Set,
    Tile,
    berry_bush,
    ramp,
    spruce,
    tall_fir,
)


def bell(x):
    return np.exp(-x * x)


def region(t, a, b, w):
    return ramp(t, a - w, a + w) * (1 - ramp(t, b - w, b + w))


def powder(t, d):
    x = -6.18 * t
    u = x + 1.43 * np.sin(0.66 * d + 0.41 * x) + 0.62 * np.sin(0.76 * x - 0.38 * d)
    v = d + 1.19 * np.cos(0.41 * x - 0.72 * d) + 0.48 * np.cos(0.53 * d + 0.69 * x)
    return (
        0.23 * np.sin(0.54 * u - 0.31 * v)
        + 0.15 * np.sin(0.91 * u + 0.42 * v)
        + 0.14 * np.cos(v * 0.74)
        + 0.046 * np.sin(1.04 * u + 2.1 * d)
        + 0.037 * np.sin(2.98 * x - 1.77 * v)
        + 0.027 * np.cos(3.18 * u + 2.7 * v)
    )


def close_snow(t, d):
    # Keep the nearest ground below the sill even when the train leans.
    return (
        -1.62
        - 0.404 * d
        + 0.43 * np.sin(t * 0.804 - 0.091 * d)
        + 0.93 * np.sin(0.408 * t + 0.124 * d)
    )


class Field:
    """A winter hillside with flattened building pads and a sloping verge."""

    def __init__(self, world, fn, pads=(), end=196):
        self.world = world
        self.fn = fn
        self.end = end
        self.first, self.last = -np.inf, np.inf
        self.pads = []
        for t, d, w, h, y in pads:
            self.pads.append((t, d, w, h, fn(t, d) if y is None else y))
        world.slope = self

    def __call__(self, t, d):
        drift = powder(t, d)
        height = self.fn(t, d) + drift
        for a, b, w, h, y in self.pads:
            # Round the corner of the terrace as it meets the snow.
            edge = np.maximum(np.abs(t - a) * 5.7 - w, np.abs(d - b) - h)
            height += (y + 0.11 * drift - height) * (1.0 - ramp(edge, 0.0, 3.17))
        v = ramp(d, 19.5, 29.0)
        height = height * v + (1.0 - v) * (close_snow(t, d) + drift * 0.78)
        height += ramp(d, self.end - 35, self.end - 1) * (WATER - 1.0 - height)
        return height + (1.0 - ramp(d, 10.0, 16.0)) * np.minimum(0, -0.483 * d - height)

    def build(self, margin=17, step=0.38):
        w = self.world
        self.first, self.last = w.leg.first - margin, w.leg.end + margin
        w.field(self, self.first, self.last, far=self.end, step=step)

    def on_bank(self, t):
        # Clusters can straddle a change of set. The height function still
        # returns a value beyond the last triangle of snow.
        return self.first <= t <= self.last

    def clear(self, t, d, margin=0.0):
        return all(
            abs(t - a) * 5.2 > r + margin or abs(d - b) > s + margin
            for a, b, r, s, _ in self.pads
        )


def meadow(t, d):
    """Rolling snow catching the moon. Long folds have distinct directions."""
    near = (
        -7.61
        + 1.15 * np.cos(0.243 * t + 0.118 * d)
        + 0.52 * np.sin(0.476 * t - 0.213 * d)
    )
    rise = (
        -5.69
        + 0.047 * (d - 50)
        + 2.03 * np.sin(0.049 * d - 0.14 * t)
        + 1.08 * np.cos(0.19 * d + 0.34 * t)
    )
    return near + (rise - near) * ramp(d, 47, 128)


def birch(w, t, d, h, seed):
    """Narrow white trunks with black lenticels, snow along the older forks."""
    if not w.slope.on_bank(t):
        return
    root = w.stand(t, d)
    if root[1] < WATER + 0.17:
        return
    g = Model(root, seed)
    u = g.r.uniform
    lean = u(-0.102, 0.102)
    tip = vec(lean * h, h, u(-0.063, 0.063) * h)

    def spray(p, v, r, deep):
        q = p + v
        g.line(p, q, r, CREAM if deep >= 2 else WOOD, r * 0.56)
        if deep == 2 and r > 0.047:
            g.line(
                p + vec(0, r, 0), q + vec(0, r * 0.71, 0), r * 0.87, POWDER, r * 0.38
            )
        if not deep:
            return
        off = vec(u(-1, 1), u(0.05, 0.54), u(-1, 1)) * np.linalg.norm(v) * 0.44
        spray(q, v * u(0.58, 0.84) + off * 0.46, r * 0.66, deep - 1)
        spray(q, v * u(0.34, 0.69) - off, r * 0.53, deep - 1)

    p = vec(0, -0.53, 0)
    for i in range(11):
        f = (i + 1) / 11
        r = 0.022 * h * (1.0 - f * 0.94)
        q = tip * f + vec(0.011 * h * sin(7 * f), 0, 0.006 * h * cos(13 * f))
        g.line(p, q, r, CREAM, r * 0.93)
        for j in range(4):
            center = p + (q - p) * u(0.16, 0.87) - vec(0, 0, r * 0.874)
            g.ball(center, (u(0.23, 0.79) * r, 0.114 * r, 0.16 * r), SHADOW)
        if i >= 2:
            for j in range(2):
                a = i * 2.44 + j * pi
                v = (
                    vec(cos(a), u(0.39, 0.95), sin(a))
                    * (1.14 - 0.92 * f)
                    * h
                    * u(0.085, 0.157)
                )
                spray(q, v, r * 0.5, 3)
        p = q
    w.add(g)


@lru_cache(maxsize=35)
def nursery(i, detail):
    s = Set("B21")
    u = random.Random(30751 + i).uniform
    spruce(s, vec(0, 0, 0), 10, u(1.82, 2.88), 17594 + i, u(0.69, 0.996), detail)
    return s.tiles


def tree(w, t, d, h, seed, detail=0):
    """Plant a tree, scaling its actual branches, needles and snow pillows."""
    if not w.slope.on_bank(t):
        return
    root = w.stand(t, d)
    if root[1] < WATER + 0.17:
        return
    if detail == 3:
        tall_fir(w, root, h, h * random.Random(seed).uniform(0.19, 0.252), seed, 0.87)
    elif detail == 2:
        spruce(w, root, h, h * 0.248, seed, 0.891, 2)
    else:
        # Middle and far rows share a small set of tree species. Rotate
        # and scale the twig fans, keeping the stem and shadow together.
        u = random.Random(seed + 3458).uniform
        angle = u(0, 2 * pi)
        r = h / 10
        a, b = cos(angle) * r, sin(angle) * r
        for tile in nursery(seed % 17, detail):
            p = tile.data.copy()
            for j in (0, 3) if tile.shape == 0 else (0,):
                v = tile.data[:, j : j + 3]
                p[:, j] = v[:, 0] * a + v[:, 2] * b + root[0]
                p[:, j + 1] = v[:, 1] * r + root[1] - 0.18
                p[:, j + 2] = -v[:, 0] * b + v[:, 2] * a + root[2]
            if tile.shape == 0:
                p[:, 6:8] *= r
            else:
                p[:, 3:6] *= r
            w.tiles.append(Tile(tile.shape, p))


def stand(w, seed, a, b, d0, d1, count, h0=5, h1=14, skip=None):
    r = random.Random(seed)
    u = r.uniform
    for i in range(count):
        t, d = u(a, b), u(d0, d1)
        if not w.slope.clear(t, d, 1.22) or (skip and skip(t, d)):
            continue
        h = u(h0, h1)
        tree(w, t, d, h, seed * 1000 + i, int(d < 59))


def rear_trees(w, seed, a, b, depth, amount, skip=None):
    """A final row of firs before the hill drops away.

    Use the same conifers as the middle distance. Fewer stems and deeper
    variations in height preserve the tops of individual trees on the ridge.
    """
    u = random.Random(seed).uniform
    for i in range(round(amount / 17)):
        center = u(a, b)
        d0 = depth + u(-14.0, 14.0)
        for j in range(10):
            t, d = center + u(-3.61, 3.61), d0 + u(-8, 8)
            if (skip and skip(t, d)) or not w.slope.clear(t, d):
                continue
            tree(w, t, d, u(4.38, 13.68), seed * 10000 + 17 * i + j)


def lamp_post(w, t, d, s=1.0, energy=1.0, seed=42):
    p = w.stand(t, d)
    g = Model(p, seed, w.facing(t))
    lamp(g, 0, 0, 0, s)
    w.add(g)
    w.pool(p + vec(0, 0.72, 0), 5.6 * s, energy)


def snow_under(tiles, bases):
    """Find the uppermost snow triangle at each point in the finished terrain."""
    x, _, z = bases.T
    heights = np.full(len(x), -np.inf)
    for tile in tiles:
        if tile.shape != 2 or tile.data[0, 6] != GROUND:
            continue
        inside = (tile.x0 <= x) & (x <= tile.x1) & (tile.z0 <= z) & (z <= tile.z1)
        if not inside.any():
            continue
        xyz = tile.data[:, :3].astype(float)
        if tile.indices is not None:
            xyz = xyz[tile.indices.ravel()]
        a, b, c = xyz.reshape(-1, 3, 3).transpose(1, 0, 2)
        u, v = b - a, c - a
        det = u[:, 0] * v[:, 2] - u[:, 2] * v[:, 0]
        for i in np.flatnonzero(inside):
            # Barycentric coordinates in plan view. Vertical triangles
            # have no area in this view and cannot support a plant or stone.
            dx, dz = x[i] - a[:, 0], z[i] - a[:, 2]
            with np.errstate(divide="ignore", invalid="ignore"):
                s = (dx * v[:, 2] - dz * v[:, 0]) / det
                t = (dz * u[:, 0] - dx * u[:, 2]) / det
                hit = (s >= 0) & (t >= 0) & (s + t <= 1)
            if hit.any():
                y = a[hit, 1] + s[hit] * u[hit, 1] + t[hit] * v[hit, 1]
                heights[i] = max(heights[i], y.max())
    return heights


def settle_stones(w, groups):
    """Seat loose pebbles on steep banks, carrying their snow caps with them."""
    if not groups:
        return
    # Each cluster starts on a level line across the main stone. Neighbours
    # that meet along that line can support each other over a drop.
    stones = np.stack([tile.data[::2, :6] for tile in groups])
    x, y, _, rx, ry, _ = np.moveaxis(stones, -1, 0)
    floor = snow_under(w.tiles, stones[:, :, :3].reshape(-1, 3)).reshape(x.shape)
    seated = y - ry <= floor
    touching = abs(x[:, :, None] - x[:, None, :]) < rx[:, :, None] + rx[:, None, :]
    for _ in range(x.shape[1] - 1):
        seated |= np.any(touching & seated[:, None, :], axis=2)
    # Bury the lower half of each detached stone. Anything beyond the
    # last triangle disappears under the lake.
    shift = np.where(seated, 0, np.maximum(floor, WATER - 2 * ry) - y)
    for tile, dy in zip(groups, shift):
        tile.data[:, 1] += np.repeat(dy, 2)


def edge(w, seed, a, b, d0, d1, n):
    """A low verge of rowan, stones, snow pillows and grass."""
    groups = []
    u = random.Random(seed).uniform
    for i in range(n):
        t, d = u(a, b), u(d0, d1)
        p = w.stand(t, d)
        if p[1] < WATER + 0.2 or not w.slope.clear(t, d, 0.84):
            continue
        if i % 6 == 0:
            h = u(1.35, 2.76)
            if w.slope.on_bank(t):
                berry_bush(w, p, h, seed * 100 + i)
            continue
        g = Model(p, seed + i)
        if i % 3 == 1:
            for k in range(14):
                h = u(0.22, 1.04)
                v = vec(u(-0.86, 0.86), h, u(-0.21, 0.21))
                g.line((0, -0.21, 0), v, 0.036, BEAM, 0.012)
                g.ball(v, (0.052, 0.091, 0.061), CREAM if k % 3 else BERRY)
        else:
            for k in range(5):
                r = u(0.26, 0.96) * (0.48 if k else 1.0)
                x = u(-1.14, 1.14) if k else 0
                g.ball((x, -0.1, 0), (r, r * 0.74, r * 0.91), ROCK)
                g.ball((x, 0.42 * r, 0), (0.98 * r, r * 0.44, r * 0.83), POWDER)
        if w.slope.on_bank(t):
            w.add(g)
            if i % 3 != 1:
                groups.append(w.tiles[-1])
    settle_stones(w, groups)


def fence(w, a, b, lo, hi, seed, *, snow=1.0, step=0.59):
    posts = round((b - a) / step) + 1
    g = Model(vec(0, 0, 0), seed)
    u = g.r.uniform
    last = None
    for i, t in enumerate(np.linspace(a, b, posts)):
        d = lo + (hi - lo) * (t - a) / (b - a) + 0.63 * sin(0.41 * t)
        p = w.stand(t, d)
        top = p + vec(u(-0.116, 0.11), u(1.32, 1.67), 0.01)
        g.line(p - vec(0, 0.54, 0), top, 0.121, BEAM, 0.098)
        g.ball(top, (0.183, 0.14, 0.171), POWDER)
        if last is not None:
            for k in (0.48, 1.11):
                v = vec(0, k, -0.104)
                g.line(last + v, p + v, 0.09, WOOD)
                if u(0, 1) < snow:
                    q = v + vec(0, 0.099, 0)
                    g.line(last + q, p + q, 0.098, POWDER, 0.061)
        last = p
    w.add(g)


def home(
    w,
    t,
    d,
    seed,
    yaw=0.0,
    scale=1.0,
    color=RED,
    levels=1,
    festive=False,
    smoke=True,
    pitch=0.79,
):
    cottage(
        w,
        w.stand(t, d),
        seed,
        w.facing(t, yaw),
        scale,
        color,
        levels,
        festive,
        smoke,
        pitch,
    )
