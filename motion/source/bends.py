"""The two miniature right-hand curves in B26.

Both engine and passenger travel along one rail centreline. Distances are
measured *along* the rails, not between car centres in the aerial view.
The survey locates each landscape, the turns are invented for the model.
"""

import json
from dataclasses import dataclass
from math import atan2

import numpy as np
from rails import LEGS, ODOMETER, PASSAGE, Leg
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.optimize import brentq
from window_seat import SOURCE, VX, VZ

PANORAMA = SOURCE / "sets/horseshoe.json"
TRACK_ANGLE = atan2(VZ, VX)
SEAT = 0.94  # right of the centre of the floor
RAILHEAD = -2.66
# Spacings of 18 m between coaches, 15 m either side of the short tender.
# Omit only the coaches which never reach even the outermost aperture ray.
OFFSETS = np.array([228.0, 213.0, 198.0, 180.0, 162.0, 144.0, 126.0, 108.0])
BOGIES = np.array([5.83, 3.71, *([5.67] * (len(OFFSETS) - 2))])


class Railway:
    """Position rolling stock and bridge parts using distance along the rail."""

    offsets = OFFSETS

    def chord(self, distance, half):
        """Midpoint and unit vector joining the two trucks of a rigid body."""
        rear = self.line(distance - half)
        front = self.line(distance + half)
        delta = front - rear
        direction = delta / np.linalg.norm(delta, axis=-1, keepdims=True)
        return np.concatenate(((front + rear) * 0.5, direction), axis=-1)

    def stock(self, t):
        return self.chord(self.odometer(t)[..., None] + self.offsets, BOGIES)

    def at_rail(self, s, h=0.0, side=0.0):
        """A point h above rail, side positive toward the inside of the arc."""
        center = self.line(s)
        tangent = self.line(s, 1)
        x, z = np.moveaxis(center, -1, 0)
        u, v = np.moveaxis(tangent, -1, 0)
        return np.stack(
            np.broadcast_arrays(x + v * side, h + RAILHEAD, z - u * side), -1
        )

    def ground_coordinates(self, x, z):
        """Distance from curve entry and perpendicular offset on the hillside.

        Approximate the short easements by the outer tangent for terrain.
        Track, bridges and rolling stock always use the actual easements.
        """
        x, z = x - self.anchor[0], z - self.anchor[1]
        a, b = self.tangent
        u, v = a * x + b * z, b * x - a * z
        arc = np.deg2rad(self.degrees)
        angle = np.arctan2(u, self.radius - v)
        # Choose the closest of the two straight tangents beyond the arc.
        angle = np.where(angle < -np.pi + arc * 0.5, angle + 2 * np.pi, angle)
        theta = np.clip(angle, 0, arc)
        c, s = np.cos(theta), np.sin(theta)
        return self.radius * theta + c * u + s * (v - self.radius), c * (
            self.radius - v
        ) + s * u - self.radius


@dataclass
class Bend(Railway, Leg):
    entry: float
    radius: float
    degrees: float
    panorama: bool = False

    def __post_init__(self):
        super().__post_init__()
        self.span = TRESTLE if self.name == "fauske" else VIADUCT
        self.mouth = MOUTH if self.name == "fauske" else None
        if self.panorama:
            self.data = json.loads(PANORAMA.read_text())
        # Extend the rails past each end of the photographed interval.
        # Even when our window enters the tunnel the engine is still rolling.
        t = self.path.x
        distance = ODOMETER(t)
        s = np.arange(np.floor(distance[0]) - 20, np.ceil(distance[-1]) + 340, 0.08)
        self.start = float(ODOMETER(self.entry))
        self.finish = self.start + np.deg2rad(self.degrees) * self.radius
        times, angles = zip(*self.turn)
        base = PchipInterpolator(ODOMETER(times), np.deg2rad(angles))
        yaw = base(np.clip(s, *base.x[[0, -1]]))
        # Linear ramps of curvature at both ends ease the carriages onto
        # and off the arc. Integrate curvature to get the rail direction.
        transition = 18.0

        def ramp(u):
            return np.clip(0.5 + u / transition, 0.0, 1.0)

        curvature = (ramp(s - self.start) - ramp(s - self.finish)) / self.radius
        yaw += cumulative_trapezoid(curvature, s, initial=0.0)
        theta = yaw + TRACK_ANGLE
        tangent = np.column_stack((-np.cos(theta), np.sin(theta)))
        rails = cumulative_trapezoid(tangent, s, axis=0, initial=0.0)
        self.line = CubicSpline(s, rails)
        axis = self.chord(distance, 5.67)
        # Our seat is near the right side of the coach. Tight turns carry
        # it a little more slowly than they carry the centres of the bogies.
        eye = axis[:, :2] + SEAT * np.column_stack((axis[:, 3], -axis[:, 2]))
        offset = eye[np.searchsorted(t, self.origin)]
        self.line = CubicSpline(s, rails - offset)
        # Survey the terrain in coordinates relative to the incoming tangent.
        # A ribbon following the track would fold over at the centre of the arc.
        self.tangent = self.line(self.start - transition, 1)
        self.anchor = self.line(self.start - transition) + transition * self.tangent
        bearing = np.unwrap(np.arctan2(axis[:, 3], -axis[:, 2])) - TRACK_ANGLE
        self.path = CubicSpline(t, np.column_stack((eye - offset, bearing)))

    def approach(self):
        return Leg(self.name, self.first, self.end, self.turn)


# Start, end and span length in track metres from the entry to each arc.
TRESTLE = (144.0, 264.0, 12.0)
VIADUCT = (92.0, 300.0, 16.0)
MOUTH = float(ODOMETER(PASSAGE["TUNNELS"][2][0]))
SHEDS = ODOMETER(np.array(PASSAGE["GALLERIES"][:2]))
COUNTRY = Bend(
    "fauske",
    116,
    276,
    ((116, 14), (139, 15.5), (155, 14.2), (180, 0), (212, -13.5), (225, -28)),
    brentq(lambda t: MOUTH - ODOMETER(t) - TRESTLE[1], 224.0, 236.0),
    81.0,
    119.0,
    True,
)
COAST = Bend(
    "sound",
    401,
    448.5,
    ((401, 4), (412, 0), (424, -7), (433, -20)),
    438.94,
    74.5,
    124.0,
)
CURVES = {"fauske": COUNTRY, "sound": COAST}
LINE = tuple(CURVES.get(leg.name, leg) for leg in LEGS)
DECK = brentq(
    lambda t: ODOMETER(t) - COUNTRY.start - TRESTLE[0], COUNTRY.entry, COUNTRY.end
)
