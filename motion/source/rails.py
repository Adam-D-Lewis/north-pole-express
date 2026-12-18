"""The B25 line. Layout by passage time, then project from the moving seat.

Distances are metres. x points right in the view at the reference time, z
points into that view. The whole model stays put when the carriage turns.
A change of set happens only when solid masonry covers the entire aperture.
"""

import json
from dataclasses import dataclass
from functools import cached_property
from math import atan2, cos, sin
from runpy import run_path

import nervatnet
import numpy as np
from miniatures import GROUND, WATER, Set, Tile
from moonrise import KEY
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicSpline, PchipInterpolator
from window_seat import ROOT, SOURCE, SPEED, VX, VZ

PASSAGE = run_path(str(ROOT / "sound/source/passage.py"))
DURATION = PASSAGE["LENGTH"]
PROFILES = SOURCE / "sets/nordland.json"
SURVEY = json.loads(PROFILES.read_text())
SURVEY["nervatnet"] = dict(at=45, **json.loads(nervatnet.PROFILE.read_text()))
# Lift the distant peaks on the level stretches. On the steepest sections,
# leave room for the stitched summit and the light above the nearer firs.
LIFT = {
    "fauske": (1.76, 1.7, 1.65, 0.95, 0.49),
    "pass": (1.72, 1.60, 1.62, 0.93, 0.46),
    "valnesfjord": (1.76, 1.69, 1.45, 1.12, 0.93),
    "sound": (2.03, 1.97, 1.68, 1.12, 0.83),
    "valley": (1.55, 1.45, 1.04, 0.47, 0.27),
    "oteraaga": (1.85, 1.45, 1.23, 0.64, 0.34),
}

# Cumulative distance is also the s coordinate of gallery piers and lamps.
_GRID = np.linspace(0, DURATION, DURATION * 40 + 1)


def running_distance(rates):
    velocity = PASSAGE["pace"](_GRID, rates) * SPEED
    return CubicSpline(_GRID, cumulative_trapezoid(velocity, _GRID, initial=0))


VELOCITY = PASSAGE["pace"](_GRID) * SPEED
ODOMETER = running_distance(PASSAGE["RATES"])
MOON = np.deg2rad(SURVEY["nervatnet"]["grid_bearing"]) + atan2(*KEY)


@dataclass
class Leg:
    odometer = ODOMETER
    name: str
    first: float
    end: float
    # Angle to the surveyed bearing at each key, clockwise in degrees.
    turn: tuple

    def reference(self, data):
        self.data = data
        self.bearing = np.deg2rad(self.data["grid_bearing"])
        self.at = self.data["at"]
        # Keep the original world coordinates and animal anchors for B24.
        self.origin = 0 if self.name == "nervatnet" else self.at
        self.sun = (
            float(np.sin(MOON - self.bearing) * np.hypot(*KEY)),
            float(np.cos(MOON - self.bearing) * np.hypot(*KEY)),
        )
        self.ridge_time = self.at if not self.origin else 0

    def __post_init__(self):
        self.reference(SURVEY[self.name])
        x, y = zip(*self.turn)
        curve = PchipInterpolator(x, np.deg2rad(y))
        t = (
            np.arange(round((self.first - 45) * 40), round((self.end + 45) * 40) + 1)
            / 40
        )
        angle = curve(np.clip(t, x[0], x[-1]))
        c, s = np.cos(angle), np.sin(angle)
        vel = (
            np.interp(t, _GRID, VELOCITY)[:, None]
            / SPEED
            * np.stack((-VX * c + VZ * s, VX * s + VZ * c), -1)
        )
        pos = cumulative_trapezoid(vel, t, axis=0, initial=0.0)
        pos -= pos[np.searchsorted(t, self.origin)]
        self.path = CubicSpline(t, np.column_stack((pos, angle)))

    def pose(self, t):
        x, z, a = np.moveaxis(self.path(t), -1, 0)
        return np.stack((-x, -z, np.cos(a), np.sin(a)), -1)

    def site(self, t, d, y=0.0):
        """A fixed point seen dead centre at t, distance d along that ray."""
        x, z, a = self.path(t)
        return np.array([x + sin(a) * d, y, z + cos(a) * d])

    def facing(self, t, offset=0.0):
        return offset - float(self.path(t)[2])

    def project(self, p, t):
        q = self.pose(t)
        x, y, z = np.asarray(p)
        u, v = x + q[0], z + q[1]
        depth = q[3] * u + q[2] * v
        return np.array(
            [
                0.5 + 0.801 * (q[2] * u - q[3] * v) / depth,
                0.417 - 0.801 * 16 / 9 * y / depth,
            ]
        )

    def ridges(self):
        if self.name == "nervatnet":
            return nervatnet.ridges()
        start, end, step = self.data["samples"]
        x = np.arange(start, end + 1, step)
        bands = []
        for i, band in enumerate(self.data["layers"]):
            h = np.array(band["crest"]) * self.data.get("lift", LIFT[self.name])[i]
            h = np.clip(h, (14, 14, 12, 9, 11)[i], 224)
            bands.append((band["distance"], np.column_stack((x, 300.24 - h))))
        return bands

    @cached_property
    def frustum(self):
        # Conservative tests for a tile against each side of the aperture.
        t = np.linspace(self.first, self.end, int((self.end - self.first) * 8) + 1)
        x, z, a = self.path(t).T
        r = np.column_stack((np.cos(a), -np.sin(a)))
        f = np.column_stack((np.sin(a), np.cos(a)))
        planes = np.stack((f * 0.661 - r, f * 0.661 + r))
        return t, planes, np.einsum("ijk,jk->ij", planes, np.column_stack((x, z)))

    def bounds(self, tile):
        t, planes, d = self.frustum
        support = np.maximum(planes[:, :, 0] * tile.x0, planes[:, :, 0] * tile.x1)
        support += np.maximum(planes[:, :, 1] * tile.z0, planes[:, :, 1] * tile.z1)
        indices = np.flatnonzero((support >= d - 0.9).all(axis=0))
        if len(indices):
            tile.begin, tile.end = t[indices[0]] - 0.2, t[indices[-1]] + 0.2
        else:
            tile.begin, tile.end = self.end + 1, self.first - 1

    def sky(self, t):
        return self.bearing + float(self.path(t)[2])


# The miniature keeps the main turns and eases their radii for the seat.
# The first 90 seconds stay straight, as in the approved Nervatnet run.
LEGS = (
    Leg("nervatnet", 0, 116, ((0, 0), (90, 0), (111, 5.6), (116, 5.6))),
    Leg(
        "fauske",
        116,
        276,
        (
            (116, 14),
            (139, 15.5),
            (155, 14.2),
            (180, 0),
            (212, -13.5),
            (234, -13.2),
            (267, 4),
            (276, 4),
        ),
    ),
    Leg("pass", 276, 325, ((276, -4), (290, 0), (309, 6.8), (325, 7))),
    Leg(
        "valnesfjord",
        325,
        401,
        ((325, 2), (344, 2), (361, -6.3), (375, 0), (397, 18), (401, 18)),
    ),
    Leg("sound", 401, 448.5, ((401, 4), (412, 0), (424, -7), (444, -21), (448.5, -21))),
    Leg(
        "valley",
        448.5,
        551,
        ((448.5, -6.3), (470, 0), (483, 0.7), (513, -18), (539, -10.2), (551, -8)),
    ),
    Leg("oteraaga", 551, 600, ((551, -7.3), (571, 0), (589, 6.6), (600, 2.7))),
)


def leg_at(t):
    return next(leg for leg in LEGS if leg.first <= t < leg.end)


class Landscape(Set):
    """Snowbanks, ridges and buildings in the same coordinates as the track."""

    def __init__(self, leg):
        super().__init__("B21")
        self.leg = leg
        self.site = leg.site
        self.facing = leg.facing

    def stand(self, t, d):
        return self.site(t, d, self.slope(t, d))

    def field(self, fn, start, end, near=7, far=170, step=0.39):
        # Sample a ribbon of ground in coordinates along and across the line.
        # No shared edge is recomputed after the surface normals are formed.
        t = np.linspace(start, end, round((end - start) * SPEED / step) + 1)
        d = np.linspace(near, far, round((far - near) / step) + 1)[:, None]
        x, z, angle = self.leg.path(t).T
        u = x + d * np.sin(angle)
        v = z + d * np.cos(angle)
        h = fn(t, d) + np.zeros_like(u)
        xyz = np.stack((u, h, v), -1)
        n = np.cross(np.gradient(xyz, axis=1), np.gradient(xyz, axis=0))
        n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
        buf = np.empty((*u.shape, 8), dtype="f4")
        buf[:, :, :3] = xyz
        buf[:, :, 3:6] = n
        buf[:, :, 6:] = (GROUND, 0.65)
        size = max(12, round(18 / step))
        for j in range(0, len(d) - 1, size):
            for i in range(0, len(t) - 1, size):
                a = buf[j : j + size + 1, i : i + size + 1]
                if a[:, :, 1].max() < WATER:
                    continue
                height, width = a.shape[:2]
                ix = (
                    np.arange(height * width, dtype="i4")
                    .reshape(height, width)[:-1, :-1]
                    .reshape(-1, 1)
                )
                ix = ix + np.array([0, 1, width, 1, width + 1, width], dtype="i4")
                self.tiles.append(Tile(2, a.reshape(-1, 8).copy(), ix))

    def finish(self):
        for tile in self.tiles:
            self.leg.bounds(tile)
        return self

    def stage(self):
        if hasattr(self, "shadow_stage"):
            return self.shadow_stage
        x0, z0 = np.floor(np.min([(a.x0, a.z0) for a in self.tiles], axis=0) - 44)
        x1, z1 = np.ceil(np.max([(a.x1, a.z1) for a in self.tiles], axis=0) + 44)
        return tuple(int(n) for n in (-x0, -z0, x1 - x0, z1 - z0))
