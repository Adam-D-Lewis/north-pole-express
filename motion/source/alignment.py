"""B27. A single railway under all seven sets, measured along the track.

Positions are miniature metres. The route study supplies grid north and
reference directions. Bends in the foreground are scenic inventions. Turn
gently back to a surveyed bearing after each view of the locomotive.
"""

import json
from copy import copy
from dataclasses import dataclass
from math import cos, sin

import numpy as np
from bends import MOUTH, OFFSETS, PANORAMA, SEAT, TRACK_ANGLE, Railway
from rails import DURATION, ODOMETER, PASSAGE, SURVEY, Leg
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from window_seat import SOURCE

CROSSING = SOURCE / "sets/crossing.json"
PROFILES = {
    **SURVEY,
    "fauske": dict(at=SURVEY["fauske"]["at"], **json.loads(PANORAMA.read_text())),
    **json.loads(CROSSING.read_text()),
}
# At km 689.94 the nearby shoulder is steep. Reduce its relief to
# retain the actual contour instead of clipping it at the top of the sky.
PROFILES["sound"]["lift"] = (1.77, 1.38, 0.76, 0.40, 0.205)
# Wait for our carriage to follow the locomotive across the water before
# the short ribbed tunnel. The set change is still completely under cover.
TUNNELS = (*PASSAGE["TUNNELS"][:5], (479.5, 483.1), PASSAGE["TUNNELS"][6])
WATER = (*PASSAGE["WATER"][:5], (401.0, TUNNELS[5][0]), PASSAGE["WATER"][6])
SPLICE = 481.0


def when(s, odometer=ODOMETER):
    return brentq(lambda t: odometer(t) - s, 0, DURATION)


@dataclass(frozen=True)
class Crossing:
    mouth: float
    span: tuple  # first pier, last pier, spacing from the start of the bend
    radius: float
    degrees: float
    incoming: float  # compass direction through the right window
    transition: float = 36.0

    @property
    def start(self):
        return self.mouth - self.span[1]

    @property
    def finish(self):
        return self.start + np.deg2rad(self.degrees) * self.radius

    @property
    def first(self):
        return self.start - self.transition / 2

    @property
    def last(self):
        return self.finish + self.transition / 2


BRIDGES = {
    "fauske": Crossing(MOUTH, (156.0, 312.0, 12.0), 100.0, 102.0, -42.0),
    "sound": Crossing(
        float(ODOMETER(TUNNELS[5][0])),
        (92.0, 300.0, 16.0),
        96.0,
        102.0,
        PROFILES["sound"]["grid_bearing"],
    ),
}
DECK = when(BRIDGES["fauske"].start + BRIDGES["fauske"].span[0])
SEA_DECK = when(BRIDGES["sound"].start + BRIDGES["sound"].span[0])


def turn_fraction(s, begin, end, ease):
    """Integrated curvature of the two transitions and the arc between them."""
    length = end - begin
    if length < 2 * ease or ease <= 0:
        raise ValueError("Overlapping transition curves")
    x = np.clip(s - begin, 0, length)
    up, down = np.minimum(x, ease), np.maximum(x - (length - ease), 0)
    integral = np.maximum(0, x - ease) + (up**2 - down**2) / (2 * ease)
    return integral / (length - ease)


def alignment(s):
    """Integrate curvature in grid coordinates, before separating the sets.

    Each turn has a linear increase in curvature, an arc, and a linear
    decrease to zero. The integral of that trapezoid is the change in
    direction. This includes the two return curves and every tunnel.
    """
    bearings = {k: v["grid_bearing"] for k, v in PROFILES.items()}
    country, coast = BRIDGES["fauske"], BRIDGES["sound"]
    direction = bearings["nervatnet"]
    heading = np.full_like(s, direction, dtype=float)
    last = 0.0

    def curve(begin, end, target, ease):
        nonlocal last, direction
        if begin < last:
            raise ValueError("Overlapping transition curves")
        heading[:] += (target - direction) * turn_fraction(s, begin, end, ease)
        last = end
        direction = target

    def steer(a, b, target, ramp=0.24):
        begin, end = ODOMETER([a, b])
        curve(begin, end, target, ramp * (end - begin))

    def cross(bridge):
        curve(
            bridge.first,
            bridge.last,
            bridge.incoming + bridge.degrees,
            bridge.transition,
        )

    # Keep the lake straight and the station platforms nearly parallel.
    steer(106.5, 135.5, 11.0)
    steer(155.0, 180.0, bearings["fauske"])
    steer(180.0, 216.5, country.incoming)
    cross(country)
    steer(260.0, 290.0, bearings["pass"])
    steer(291.0, 314.0, bearings["valnesfjord"] + 2.0)
    # Hold the same view of the paper stars at 350 s as the original pass.
    steer(344.69, 361.0, bearings["valnesfjord"] - 6.3)
    steer(361.0, 375.0, bearings["valnesfjord"])
    steer(375.0, 393.0, 46.2)
    steer(393.0, 425.0, coast.incoming, 0.20)
    cross(coast)
    steer(467.0, 489.8, bearings["valley"], 0.135)
    steer(491.0, 514.0, -24.2)
    steer(516.0, 539.0, -16.0)
    steer(539.0, 571.0, bearings["oteraaga"])
    steer(571.0, 589.0, 21.2)
    steer(589.0, 600.0, 5.2)
    theta = np.deg2rad(heading) + TRACK_ANGLE
    tangent = np.column_stack((-np.cos(theta), np.sin(theta)))
    return cumulative_trapezoid(tangent, s, axis=0, initial=0.0)


# Preserve the rail centre and direction for the whole length of the train
# even at a change of scenery. Three more coaches allow a shallower turn.
STATIONS = np.arange(-360.0, np.ceil(ODOMETER(DURATION)) + 720.0, 0.125)
TRACK = alignment(STATIONS)


class Section(Railway, Leg):
    """Only a rigid change of coordinates at each scenery boundary."""

    offsets = OFFSETS + 3 * 18.0
    panorama = False
    tunnels = TUNNELS

    def __init__(self, name, first, end):
        super().__init__(name, first, end, ())

    def __post_init__(self):
        self.reference(PROFILES[self.name])
        t = (
            np.arange(round((self.first - 45) * 40), round((self.end + 45) * 40) + 1)
            / 40
        )
        distances = ODOMETER(t)
        # Rotate grid coordinates into the reference frame of these ridges.
        c, v = cos(self.bearing), sin(self.bearing)
        self.rotation = np.array([[c, v], [-v, c]])
        i, j = np.searchsorted(STATIONS, [distances[0] - 16, distances[-1] + 310])
        s = STATIONS[i:j]
        local = TRACK[i:j] @ self.rotation
        self.line = CubicSpline(s, local)
        pose = self.chord(distances, 5.67)
        eye = pose[:, :2] + SEAT * np.column_stack((pose[:, 3], -pose[:, 2]))
        self.offset = eye[np.searchsorted(t, self.origin)].copy()
        self.line = CubicSpline(s, local - self.offset)
        yaw = np.unwrap(np.arctan2(pose[:, 3], -pose[:, 2])) - TRACK_ANGLE
        self.path = CubicSpline(t, np.column_stack((eye - self.offset, yaw)))

    def grid(self, p):
        """Convert local x,z points back to the common railway coordinates."""
        return (p + self.offset) @ self.rotation.T


class Viaduct(Section):
    panorama = True

    def __post_init__(self):
        super().__post_init__()
        layout = BRIDGES[self.name]
        self.span = layout.span
        self.mouth = layout.mouth
        self.start, self.finish = layout.start, layout.finish
        self.entry = when(self.start)
        self.radius, self.degrees = layout.radius, layout.degrees
        self.tangent = self.line(layout.first, 1)
        self.anchor = self.line(layout.first) + self.tangent * (
            self.start - layout.first
        )

    def approach(self):
        # Continue the approach on its tangent. A hillside laid along
        # the turning rails would fold back through itself at the centre.
        incoming = copy(self)
        t = self.path.x
        x = self.path(t)
        until = BRIDGES[self.name].first - 6.0
        anchor = self.path(when(until))
        extra = ODOMETER(t) - until
        x[extra > 0] = anchor + extra[extra > 0, None] * np.r_[self.tangent, 0.0]
        incoming.path = CubicSpline(t, x)
        return incoming

    def ground_coordinates(self, x, z):
        # Begin on the circular approximation. Project the far approach
        # onto the return as well, so the cutting stays under the sleepers.
        s, side = super().ground_coordinates(x, z)
        mask = (s > self.finish - self.start) & (np.abs(side) < 140)
        if not np.any(mask):
            return s, side
        x, z = np.broadcast_arrays(x, z)
        p = np.column_stack((x[mask], z[mask]))
        d = self.start + s[mask]
        for _ in range(3):
            u = p - self.line(d)
            delta = np.sum(u * self.line(d, 1), axis=1)
            d += np.clip(delta, -24, 24)
        u = p - self.line(d)
        a, b = self.line(d, 1).T
        s, side = np.asarray(s), np.asarray(side)
        s[mask] = d - self.start
        side[mask] = u[:, 1] * a - u[:, 0] * b
        return s, side


LINE = (
    Section("nervatnet", 0, 116),
    Viaduct("fauske", 116, 276),
    Section("pass", 276, 325),
    Section("valnesfjord", 325, 401),
    Viaduct("sound", 401, SPLICE),
    Section("valley", SPLICE, 551),
    Section("oteraaga", 551, 600),
)
CURVES = tuple(leg for leg in LINE if isinstance(leg, Viaduct))
