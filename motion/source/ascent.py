"""B30. A single climbing line from the last pile to the top of a cloud bank.

The track distance is arc length, shared with the wheels. Heights are relative
to the original rail head. Angles are in radians, positive uphill, or to the
right of the northbound tangent for the second bend.
"""

from math import cos, sin

import numpy as np
from bends import BOGIES, RAILHEAD, SEAT, TRACK_ANGLE
from bodo import FPS, KINDLE, START, SeaBend
from cabin import camera
from rails import PASSAGE
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicSpline

DURATION = 80
REACH = 1080.0
STRIDE = 0.25
RATES = PASSAGE["ASCENT_RATES"]


def leading_edge(t):
    """The two points of ice have their own accelerating clock, in metres."""
    dt = np.clip(t - START - KINDLE, 0.0, 6.0)
    # Keep some of the arriving snowflake's forward speed. Starting at rest
    # would leave the first sleeper half open when the plough crosses it.
    launch = 10.8 * dt * np.maximum(0.0, 1.0 - dt / 1.75) ** 3
    return launch + dt**2 * (20.0 + dt * (1.7 + 0.19 * dt))


def ignition(distance):
    """Time on the shared wheel clock when a particular rail tie appears."""
    t = START + KINDLE + np.arange(0.0, 6.001, 1 / 512)
    return np.interp(distance, leading_edge(t), t)


class Ascent(SeaBend):
    tunnels = PASSAGE["OPEN_WATER"]["tunnels"]

    def __init__(self, edition="B30"):
        super().__init__(edition, duration=DURATION, rates=RATES)
        # Retain the complete approach from B29. Only the line on the
        # seaward side of the pier can bend in the vertical plane.
        d = np.arange(-856.0, 1560.125, 0.125)
        s = self.edge + d
        at = np.searchsorted(d, 0)
        xz = self.line(s)
        grade = np.zeros_like(d)
        step = PASSAGE["smooth"]
        onward = d[at:]
        bank = np.radians(30.0) * (
            step(onward, 88.0, 300.0) - step(onward, 532.0, 914.0)
        )
        tilt = np.radians(12.4) * (step(onward, 3.0, 71.0) - step(onward, 275.0, 448.0))
        bearing = TRACK_ANGLE + self.angle + bank
        f = np.stack(
            (
                -np.cos(bearing) * np.cos(tilt),
                np.sin(tilt),
                np.sin(bearing) * np.cos(tilt),
            ),
            axis=1,
        )
        arc = cumulative_trapezoid(f, onward, axis=0, initial=0)
        xz[at:] = arc[:, [0, 2]] + xz[at]
        grade[at:] = arc[:, 1]
        self.line = CubicSpline(s, xz)
        self.height = CubicSpline(s, grade)

        # The centre and pitch of the passenger car come from the very
        # same two bogies as any other car. The eye is above the floor,
        # beside the right-hand window, and behind the centre on a grade.
        t = np.arange(self.first - 30, self.end + 7, 1 / FPS)
        s = self.odometer(t)
        seat = self.chord(s, 5.67)
        y, angle = self.incline(s, 5.67).T
        right = np.column_stack((seat[:, 3], -seat[:, 2]))
        eye = (
            seat[:, :2]
            + SEAT * right
            + (RAILHEAD * np.sin(angle))[:, None] * seat[:, 2:]
        )
        yaw = np.unwrap(np.arctan2(seat[:, 3], -seat[:, 2])) - TRACK_ANGLE
        self.path = CubicSpline(t, np.column_stack((eye, yaw)))
        self.cabin = CubicSpline(
            t, np.column_stack((y + RAILHEAD * (1.0 - np.cos(angle)), angle))
        )

    def incline(self, distance, half):
        """Rail height and pitch of a rigid vehicle spanning the two trucks."""
        back, front = distance - half, distance + half
        a, b = self.height(back), self.height(front)
        run = np.linalg.norm(self.line(front) - self.line(back), axis=-1)
        return np.stack(((a + b) * 0.5, np.arctan2(b - a, run)), axis=-1)

    def vertical(self, t):
        return self.incline(self.odometer(t)[..., None] + self.offsets, BOGIES)

    @staticmethod
    def mounted(incline, along, above):
        """Forward offset and world height of a point fixed to a vehicle."""
        rise, pitch = np.moveaxis(incline, -1, 0)
        c, s = np.cos(pitch), np.sin(pitch)
        return along * c - above * s, RAILHEAD + rise + along * s + above * c

    def at_rail(self, s, h=0.0, side=0.0):
        """Resolve local dimensions in the sloping track frame."""
        x, z = np.moveaxis(self.line(s), -1, 0)
        u, v = np.moveaxis(self.line(s, 1), -1, 0)
        run = np.hypot(u, v)
        up = self.height(s, 1)
        return np.stack(
            np.broadcast_arrays(
                x + (v * side - u * up * h) / run,
                RAILHEAD + self.height(s) + run * h,
                z - (u * side + v * up * h) / run,
            ),
            -1,
        )

    def sparks(self, distance, side):
        """Centre of the two glints as they separate into the canted rails."""
        split = PASSAGE["smooth"](np.sqrt(distance), 0, 1)
        spread = PASSAGE["smooth"](distance, 13, 37)
        c = np.cos(1.19 * spread)
        s = np.sin(1.19 * spread)
        y = -0.08 * split
        z = 0.95 * side * (split + 0.24 * spread)
        return self.at_rail(
            self.edge + distance, y * c - z * s + 1.29 * spread, z * c + y * s
        )

    def track(self):
        """Centre and tangent at 25 cm intervals for the vertex shader."""
        s = self.edge + np.arange(0.0, REACH + 4.0, STRIDE)
        p = self.at_rail(s)
        x, z = self.line(s, 1).T
        tangent = np.column_stack((x, self.height(s, 1), z))
        return np.stack((p, tangent)).astype("f4")

    def view(self, t):
        # The passenger keeps their head nearly level as the floor tilts.
        # A small part of the climb still registers against the jamb.
        height, pitch = self.cabin(t)
        return height, 0.35 * sin(TRACK_ANGLE) * pitch, 0.16 * cos(TRACK_ANGLE) * pitch

    def project(self, p, t):
        """Position in the window before the small suspension movements."""
        height, pitch, roll = self.view(t)
        if height <= 1e-6:
            return super().project(p, t)
        a, b, c, s = self.pose(t)
        x, y, z = p
        side, front = c * (x + a) - s * (z + b), s * (x + a) + c * (z + b)
        q = camera(height, pitch, roll) @ [side, y, front, 1.0]
        return (0.5, 0.417) + q[:2] * [0.801, -0.801 * 16 / 9] / q[2]
