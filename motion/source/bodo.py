"""B28 and B29. One track from the last signal on the quay to open sea.

Use the wheel recording to drive the whole train. The first frame of
Pip's visit is frame zero of the review cut and 01:14:38 on the film clock.
The approach looks through the right window at the surveyed Bodø skyline.
Everything beyond the terminus is a piece of model railway.
"""

import json

import numpy as np
from alignment import Section, turn_fraction, when
from bends import SEAT, TRACK_ANGLE, Railway
from journey import CLIMBS
from rails import ODOMETER, PASSAGE, Leg, running_distance
from scipy.integrate import cumulative_trapezoid
from scipy.interpolate import CubicSpline
from window_seat import ANGLE, FPS, SOURCE

PROFILE = SOURCE / "sets/bodo.json"
START = 414
LENGTH = 24
FIRST = START * FPS
RADIUS = 100.0
EASE = 44.0
QUAY = 246.0
# A spark from the pane reaches the last pile a moment before the plough.
KINDLE = 10.5


class SeaBend(Railway, Leg):
    panorama = True
    mouth = None
    # The short tender and the engine have a different wheelbase from the
    # coaches. Use the same 282 m rake and two bogies per vehicle as B27.
    offsets = Section.offsets

    def __init__(self, edition="B28", *, duration=LENGTH, rates=None):
        self.edition = edition
        if rates is not None:
            self.odometer = running_distance(rates)
        elif edition == "B29":
            self.odometer = running_distance(PASSAGE["BODO_RATES"])
        super().__init__("bodo", START, START + duration, ())

    def __post_init__(self):
        # Match the location of the plough when the flake reaches the last
        # timber. The same train then reaches each mark sooner in B29.
        hit = START + KINDLE
        shift = float(self.odometer(hit) - ODOMETER(hit))
        self.entry, self.reveal = START + 18.0, START + 19.0
        self.start = float(ODOMETER(self.entry)) + shift
        if self.edition != "B28":
            self.entry = when(self.start, self.odometer)
            self.reveal = when(ODOMETER(self.reveal) + shift, self.odometer)
        self.reference(dict(at=self.entry, **json.loads(PROFILE.read_text())))
        self.angle = ANGLE - self.bearing  # leave the bend facing grid north
        self.finish = self.start + RADIUS * self.angle
        self.edge = self.start + QUAY
        self.seaward = when(self.edge - self.offsets[0], self.odometer)
        self.arrival = when(self.edge, self.odometer)

        s = np.arange(-650, 961, 0.125)
        fraction = turn_fraction(s, -EASE / 2, RADIUS * self.angle + EASE / 2, EASE)
        heading = TRACK_ANGLE + fraction * self.angle
        tangent = np.column_stack((-np.cos(heading), np.sin(heading)))
        points = cumulative_trapezoid(tangent, s, axis=0, initial=0)
        origin = points[np.searchsorted(s, -EASE / 2)] + EASE / 2 * tangent[0]
        self.line = CubicSpline(s + self.start, points - origin)
        time = np.arange(self.first - 55, self.first + 86, 1 / 48)
        seat = self.chord(self.odometer(time), 5.67)
        eye = seat[:, :2] + SEAT * np.column_stack((seat[:, 3], -seat[:, 2]))
        yaw = np.unwrap(np.arctan2(seat[:, 3], -seat[:, 2])) - TRACK_ANGLE
        self.path = CubicSpline(time, np.column_stack((eye, yaw)))

    def ridges(self):
        if self.edition == "B31":
            from home_shore import skyline

            return skyline(self)
        x0, x1, step = self.data["samples"]
        x = np.arange(x0, x1 + 1, step)
        bands = []
        for level, layer in enumerate(self.data["layers"]):
            height = np.asarray(layer["crest"])
            low = [17, 13, 9, 6, 7][level]
            relief = (
                low + np.maximum(0.0, height) * [2.62, 2.02, 1.84, 1.65, 1.47][level]
            )
            bands.append((layer["distance"], np.column_stack((x, 300.24 - relief))))
        return bands


def crossing(edition):
    if edition in CLIMBS:
        from ascent import Ascent

        return Ascent(edition)
    return SeaBend(edition)
