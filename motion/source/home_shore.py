"""B31. The land behind the quay, seen again from the climbing train."""

import itertools
from functools import lru_cache
from math import atan2, cos, pi, sin
from random import Random

import numpy as np
from bank import vec
from bends import RAILHEAD, TRACK_ANGLE
from bodo import RADIUS
from harbour import belfry, cottage, lamp, window
from miniatures import (
    BEAM,
    BLUE,
    CREAM,
    GROUND,
    MORTAR,
    OCHRE,
    PINE,
    POWDER,
    RAIL,
    RED,
    ROCK,
    SNOWCAP,
    TEAL,
    WATER,
    WOOD,
    Model,
    Tile,
    ramp,
    spruce,
)
from moonrise import FOCAL
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from stations import canopy, gable, platform, roof, sign

# The mouth of the boat basin, a second headland across the fishing lane,
# then the quieter, more distant folds of the coast. These are model metres.
HEADLANDS = PchipInterpolator(
    [150, 175, 207, 240, 263, 287, 308, 347, 380, 414, 470, 511, 558, 618, 660],
    [79, 86, 112, 79, 67, 85, 83, 114, 103, 48, 71, 130, 132, 74, 83],
)
WALK_START = (25.35, 1.405, 19.7)
WALK_SPAN, WALK_RISE = 23.5, 1.2


def skyline(leg):
    """Keep the surveyed directions while leaving a sea horizon between headlands."""
    x0, x1, step = leg.data["samples"]
    x = np.arange(x0, x1 + 1, step)
    bearing = leg.bearing + (x - 640) / FOCAL
    inland = ramp(np.degrees(bearing), -7.0, 31.0)
    bands = []
    for layer in leg.data["layers"]:
        # The survey stores apparent height above our eye. Bury empty
        # columns low enough for the extra folds of felt to stay submerged.
        height = np.asarray(layer["crest"])
        far = ramp(layer["distance"], 5500, 14800)
        relief = height * (0.61 + 0.55 * inland) * (1 - 0.36 * far)
        relief -= 24.0 * (1 - ramp(height, 6.5, 20))
        bands.append((layer["distance"], np.column_stack((x, 300.24 - relief))))
    return bands


class Shore:
    """One snow surface for the town, the railway and the lip of the harbour."""

    def __init__(self, leg):
        self.tip = leg.at_rail(leg.edge - 90)
        self.x = np.r_[np.arange(-145, 385), np.arange(385, 661, 2)]
        self.z = np.r_[np.arange(-298, -58, 3), np.arange(-58, 161)]
        x, z = np.meshgrid(self.x, self.z)
        self.y = self.height(x, z)

    def height(self, x, z):
        # Tangent on arrival, then distance from the centre of the 100 m
        # arc. Leave a flat shoulder below the short easements at both ends.
        c, s = np.cos(TRACK_ANGLE), np.sin(TRACK_ANGLE)
        along, across = -c * x + s * z, s * x + c * z
        side = RADIUS - np.hypot(np.maximum(0, along), np.maximum(0, RADIUS - across))
        shoulder = np.minimum(4.3 - side, self.tip[2] - z)
        point = np.minimum(
            x - 180 + 8 * np.sin(z * 0.061 + 3),
            HEADLANDS(np.maximum(150, x)) - z,
        )
        inside = np.maximum(shoulder, point)
        # Rougher waterline below the snow. Keep the first few metres
        # alongside the steel level, so the rails sit on a continuous bank.
        rng = np.random.default_rng(2477)

        def folds(span):
            pad = 4
            u, v = (x + 150) / span + pad, (z + 300) / span + pad
            fabric = rng.standard_normal((int(u.max()) + pad, int(v.max()) + pad))
            return map_coordinates(fabric, (u, v), order=3)

        broad, medium, small, fine = (folds(n) for n in (49, 16, 6, 2.6))
        ripple = 1.73 * small + 0.86 * fine + 1.3 * medium
        rough = ripple * ramp(inside, 0, -5)
        edge = ramp(inside + rough, -17, 0)
        town = ramp(side, 4, 77)
        ridge = ramp(-side, 16, 184)
        hills = 16 + 5.1 * broad + 2.7 * medium + 10 * ramp(x, 320, 580)
        level = RAILHEAD - 0.5 + ridge * hills
        level += town * (-4.2 + 1.54 * medium + 1.85 * broad)
        level += ramp(np.abs(side), 2.4, 12) * (0.26 * small + 0.14 * fine)
        # A knoll between the fishing lane and the line.
        level += (
            10.3
            * np.exp(-(((x - 311) / 53) ** 2) - ((z - 31) / 32) ** 2)
            * ramp(side, 8, 28)
        )
        street = (1 - ramp(abs(z - 84.3), 3, 16)) * (1 - ramp(x, 168, 191))
        street *= ramp(x, 147, 158)
        level += street * (-11.36 + 0.072 * (x - 165) - level)
        # Beyond the last lamps the line runs into a cutting between two
        # wooded hills. Keep the same level clear through the entire cut.
        shoulder = ramp(abs(side), 3.3, 24)
        level += (
            (13.6 + 1.3 * medium)
            * shoulder
            * ramp(x, 424, 567)
            * ramp(abs(side), 93, 36)
        )
        y = (WATER - 1.6) * (1 - edge) + level * edge
        # A shallow drift on the outside of the bank can enter below
        # Pip's boots for just a few frames. Grade back from the rail so
        # the near face stays below the sill, even at maximum suspension.
        grade = np.maximum(
            WATER - 1.6, RAILHEAD - 0.44 - 0.54 * np.maximum(side - 4, 0)
        )
        return y - ramp(x, 161, 146) * ramp(side, 3, 4) * np.maximum(0, y - grade)

    def foot(self, x, z):
        """Anchor a prop to the triangle actually drawn, even on a steep bank."""
        if not (self.x[0] <= x <= self.x[-1] and self.z[0] <= z <= self.z[-1]):
            raise ValueError("Anchor outside the mainland mesh")
        i = max(0, np.searchsorted(self.x, x) - 1)
        j = max(0, np.searchsorted(self.z, z) - 1)
        u = (x - self.x[i]) / (self.x[i + 1] - self.x[i])
        v = (z - self.z[j]) / (self.z[j + 1] - self.z[j])
        a, b = self.y[j, i : i + 2]
        c, d = self.y[j + 1, i : i + 2]
        h = a * (1 - u - v) + b * u + c * v
        if u + v > 1:
            h = b * (1 - v) + c * (1 - u) + d * (u + v - 1)
        return vec(x, h, z)

    def pad(self, x, z, radius):
        """Grade a small plot into the slope, down to its stone footings."""
        h = self.foot(x, z)[1]
        i = abs(self.x - x) < radius + 6
        j = abs(self.z - z) < radius + 6
        r = np.hypot(self.x[i][None, :] - x, self.z[j][:, None] - z)
        block = np.ix_(j, i)
        self.y[block] += (h - self.y[block]) * ramp(r, radius + 6, radius)
        return h

    def install(self, w):
        x, z = np.meshgrid(self.x, self.z)
        dz, dx = np.gradient(self.y, self.z, self.x)
        up = np.stack((-dx, np.ones_like(x), -dz), axis=-1)
        data = np.empty((*x.shape, 8), dtype="f4")
        data[:, :, :3] = np.stack((x, self.y, z), axis=-1)
        data[:, :, 3:6] = up / np.linalg.norm(up, axis=-1, keepdims=True)
        data[:, :, 6:] = GROUND, 0.63
        for j in range(0, len(self.z) - 1, 60):
            for i in range(0, len(self.x) - 1, 60):
                patch = data[j : j + 61, i : i + 61]
                if patch[:, :, 1].max() < WATER:
                    continue
                m, n = patch.shape[:2]
                k = np.arange(m * n, dtype="i4").reshape(m, n)[:-1, :-1, None]
                faces = k + np.array([0, n, 1, 1, n, n + 1], "i4")
                w.tiles.append(Tile(2, patch.reshape(-1, 8), faces.reshape(-1)))


def gangway(w, dock):
    """A short wooden approach from the back of the landing to the lower town."""
    g = Model(dock.at(WALK_START), 5291, atan2(dock.turn[0, 2], dock.turn[0, 0]))
    span, rise = WALK_SPAN, WALK_RISE
    for i in range(61):
        f = (i + 0.5) / 61
        g.box((f * span, f * rise - 0.18, 0), (0.38, 0.39, 4.9), WOOD)
    for side in (-1, 1):
        z = side * 2.34
        for y, r, material in [
            (-0.48, 0.31, BEAM),
            (0.94, 0.091, WOOD),
            (1.02, 0.071, POWDER),
        ]:
            g.line((0, y, z), (span, y + rise, z), r, material)
        for i in range(11):
            x, y = i * span / 10, i * rise / 10
            g.line((x, -2.2, z), (x, y + 1.1, z), 0.157, BEAM)
            if i in (1, 8):
                lamp(g, x, y, z, 0.84)
                w.pool(g.at((x, y, z)), 3.7, 0.83)
            else:
                g.ball((x, y + 1.1, z), (0.21, 0.13, 0.21), POWDER)
        g.box(
            (span / 2, rise / 2, z * 0.83),
            (span, 0.21, 0.85),
            SNOWCAP,
            atan2(rise, span),
        )
    w.add(g)


def approach(w):
    """Two cold steel rails from the cutting to the first wooden span."""
    leg = w.leg
    end = leg.edge - 90
    for j, high in enumerate(np.arange(end, leg.start - 585, -60)):
        g = Model(vec(0, 0, 0), 6154 + j)
        s = np.linspace(high - 60, high, 31)
        for side in (-1, 1):
            heads = leg.at_rail(s, -0.097, side * 0.95)
            for first, last in itertools.pairwise(heads):
                g.line(first, last, 0.112, RAIL)
        ties = high - (np.arange(78) + 0.5) * (60 / 78)
        for a, b in zip(
            leg.at_rail(ties, -0.33, -1.62), leg.at_rail(ties, -0.33, 1.62), strict=True
        ):
            g.line(a, b, 0.186, WOOD)
        w.add(g)
    # Lamps on the landward side of the approach. The opening view
    # through the opposite window stays clear all the way to the pier.
    g = Model(vec(0, 0, 0), 4671)
    for d in np.arange(-58, -577, -24):
        if -184 < d < -116:
            continue
        p = leg.at_rail(leg.start + d, -0.49, -3.7)
        lamp(g, *p, 1.14)
        w.pool(p, 4.3, 1.14)
    w.add(g)


def terminus(w):
    """The late train has left an empty, lit platform across the water."""
    s = w.leg.start - 150
    base = w.leg.at_rail(s, 0.23, -9.55)
    yaw = pi - TRACK_ANGLE
    platform(w, base, yaw, 29.2, 7052)
    g = Model(base, 7152, yaw)
    g.box((0, 2.52, 4), (33, 7.72, 8.1), RED)
    roof(g, 17.1, 8.0, 6.39, 0.77)
    g.prism([(-4.6, 0), (4.6, 0), (4.6, 7), (0, 11.6), (-4.6, 7)], -1.4, 4.5, CREAM)
    gable(g, 4.6, 5.0, 11.6, 1, -2.13)
    window(g, 0, 8.77, -1.46, 1.69, 2.27)
    sign(g, "BODØ", 6.08, -1.54, 1.24)
    canopy(g, 19.1, 4.29, np.linspace(-18.6, 18.6, 9))
    for side in (-1, 1):
        for x in (6.3, 9.3, 12.3, 15.3):
            window(g, side * x, 2.71, -0.09, 1.76, 2.35)
        for x in (16.43, 4.78):
            g.box((x * side, 3.1, -0.18), (0.33, 6.26, 0.32), CREAM)
        window(g, side * 2.69, 2.64, -1.45)
        lamp(g, side * 24, 0.31, -4.2, 1.18)
        w.pool(g.at((side * 24, 0.45, -4.2)), 5.7, 1.09)
    for z in (1.71, 4.12, 6.49):
        window(g, 16.56, 2.7, z, 1.43, 2.08, side=True)
    for x in (-12, -6, 0, 6, 12):
        w.pool(g.at((x, 1.38, -2.6)), 4.7, 0.73)
    w.add(g)


# Front steps of the houses. Leave some sky between the groups and keep the
# nearer boathouses low against the larger ones behind the railway.
HOUSES = (
    (184, 69, -1.8, 0.84, RED, 1),
    (195, 96, -2.29, 0.95, OCHRE, 1),
    (210, 101, -2.67, 1.06, RED, 2),
    (220, 81, -2.32, 0.88, CREAM, 1),
    (206, 34, -1.82, 0.91, BLUE, 1),
    (227, 15, -2.3, 0.94, RED, 2),
    (236, 51, -2.43, 1.1, OCHRE, 1),
    (276, 58, -2.71, 0.81, RED, 1),
    (304, 66, -2.45, 0.88, BLUE, 1),
    (327, 65, -2.62, 0.96, RED, 2),
    (333, 29, -2.4, 0.88, CREAM, 1),
    (346, 91, -2.74, 0.85, OCHRE, 1),
    (361, 97, -2.86, 0.91, RED, 1),
    (374, 62, -2.16, 0.82, BLUE, 1),
    (455, 39, -2.63, 0.95, RED, 1),
    (482, 65, -2.32, 0.83, RED, 2),
    (507, 80, -2.75, 1.03, CREAM, 1),
    (554, 101, -2.27, 0.94, OCHRE, 1),
    (120, -40, -2.67, 0.93, BLUE, 1),
    (147, -65, -2.74, 1.02, RED, 1),
    (175, -58, -2.7, 0.94, OCHRE, 2),
    (191, -44, -2.3, 1.08, CREAM, 1),
    (207, -60, -2.37, 0.94, RED, 1),
    (247, -54, -2.85, 0.98, TEAL, 1),
    (260, -88, -2.25, 1.04, OCHRE, 2),
    (269, -63, -2.68, 0.94, RED, 2),
    (305, -91, -2.5, 0.93, CREAM, 1),
    (380, -83, -2.67, 1.1, RED, 1),
)


def port(w, shore):
    plots = []
    for i, (x, z, angle, scale, paint, floors) in enumerate(HOUSES):
        u, v = x - 4 * scale * sin(angle), z + 4 * scale * cos(angle)
        h = shore.pad(u, v, 7.3 * scale)
        plots.append((u, v, 9.0 * scale))
        cottage(
            w,
            vec(x, h + 0.06, z),
            8424 + i,
            angle,
            scale,
            paint,
            floors,
            festive=i in (1, 10, 23),
            smoke=i in (2, 4, 12, 21),
        )
    h = shore.pad(311, 29, 9.3)
    plots.append((311, 29, 13.0))
    belfry(w, vec(308, h, 32), -2.37)
    return plots


@lru_cache(maxsize=16)
def fir(seed):
    """A light mesh for the woods behind the town. Separate each snowy
    skirt from the darker, longer branch tips underneath it."""
    g = Model(vec(0, 0, 0), 23482 + seed)
    u = g.r.uniform
    width, lean = u(0.16, 0.245), u(-0.062, 0.062)
    for tier in range(8):
        f = tier / 7
        h = 1 - f * 0.692
        top = vec(lean * h, h, 0)
        tips = []
        for j in range(14):
            a = j * pi / 7 + tier * 2.44 + u(-0.11, 0.11)
            r = width * (0.28 + 0.72 * f) * u(0.71, 1.14)
            droop = u(0.176, 0.262)
            if j % 2:
                r *= 0.67
                droop *= 0.81
            tips.append(vec(r * cos(a), -droop, r * sin(a)))
        for a, b in zip(tips, tips[1:] + tips[:1], strict=True):
            g.face((top, top + b, top + a), PINE)
            if u(0, 1) > 0.17:
                lift = top + vec(0, 0.023, 0)
                g.face((lift, lift + 0.91 * b, lift + 0.91 * a), POWDER, tone=0.26)
    return np.asarray(g.triangles, "f4")


def woodland(w, shore, plots):
    rng = Random(41323)
    u = rng.uniform
    groups = {}
    trunks = Model(vec(0, 0, 0), 7662)
    for x0 in range(88, 652, 6):
        for z0 in range(-292, 135, 6):
            x, z = x0 + u(-2.9, 2.9), z0 + u(-2.9, 2.9)
            side = x * sin(TRACK_ANGLE) + z * cos(TRACK_ANGLE)
            if abs(side) < 6.8 or (side > 0 and x < 174):
                continue
            if 107 < x < 187 and -24 < side < 0:
                continue
            if any((x - a) ** 2 + (z - b) ** 2 < r * r for a, b, r in plots):
                continue
            # Groups, clearings and a few single firs at the water's edge.
            density = (
                0.35
                + 0.18 * cos(0.067 * x - 0.097 * z)
                + 0.15 * sin(0.048 * x + 0.146 * z)
            )
            if side < -54 or x > 415:
                density += 0.31
            if rng.random() > density:
                continue
            p = shore.foot(x, z)
            if p[1] < WATER + 2.66:
                continue
            h = u(4.4, 13.6) * (1.28 if side < -58 else 0.86)
            if x < 236 and z > -68 and u(0, 1) < 0.46:
                spruce(w, p, h, h * 0.22, rng.randrange(10000), detail=0)
                continue
            tree = fir(rng.randrange(16)).copy()
            tree[:, :3] *= h
            tree[:, :3] += p
            trunks.line(
                p - vec(0, 0.34, 0), p + vec(0, 0.47 * h, 0), h * 0.016, WOOD, h * 0.009
            )
            groups.setdefault((int(x // 110), int(z // 110)), []).append(tree)
    for trees in groups.values():
        w.tiles.append(Tile(2, np.concatenate(trees)))
    w.add(trunks)


def waterline(w, shore):
    """Stonework below the platform, loose snow-capped rock at the tide line."""
    g = Model(w.leg.at_rail(w.leg.start - 134, -0.63, 5.71), 2781, pi - TRACK_ANGLE)
    u = g.r.uniform
    for i in range(5):
        for j in range(44):
            x = (j - 21.5 + 0.5 * (i % 2)) * 1.82
            g.box((x, -0.151 - 0.49 * i, u(-0.05, 0.05)), (1.79, 0.47, 1.65), MORTAR)
            if i == 0:
                g.box((x, 0.145, 0), (1.844, 0.194, 1.81), SNOWCAP)
    # A waist-high timber rail over the harbour wall. Stop it short of
    # our seat at the start, where any near post would flash across Pip.
    for x in range(-39, 13, 3):
        g.line((x, 0, 0), (x, 1.35, 0), 0.124, BEAM)
        g.ball((x, 1.37, 0), (0.179, 0.119, 0.179), POWDER)
    for h in (0.59, 1.16):
        g.line((-39, h, 0), (12, h, 0), 0.085, WOOD)
    g.line((-39, 1.26, 0), (12, 1.26, 0), 0.085, POWDER)
    w.add(g)
    g = Model(vec(0, 0, 0), 4883)
    u = g.r.uniform
    lip = (shore.y > WATER - 0.42) & (shore.y < WATER + 1.06)
    for j, i in zip(*np.nonzero(lip), strict=True):
        x, z = shore.x[i], shore.z[j]
        if x < 70 or x > 595 or u(0, 1) > 0.39:
            continue
        r = u(0.47, 1.72)
        p = vec(x, max(WATER - 0.22, shore.y[j, i] - r * 0.39), z)
        g.ball(p, (1.06 * r, r * 0.68, r), ROCK)
        if p[1] + 0.47 * r > WATER:
            g.ball(p + vec(0, 0.4 * r, 0), (r * 0.93, r * 0.375, 0.9 * r), POWDER)
    w.add(g)


def mainland(w, dock):
    shore = Shore(w.leg)
    plots = port(w, shore)
    shore.install(w)
    waterline(w, shore)
    woodland(w, shore, plots)
    approach(w)
    terminus(w)
    gangway(w, dock)
