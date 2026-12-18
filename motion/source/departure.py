"""From rest at Mo i Rana to the steady river run, on one distance clock.

The platform and river live in B32 coordinates. A crossing time is a distance
in seconds at line speed. Elapsed film time drives the weather and the lights.
"""

from runpy import run_path

import numpy as np
from first_visit import LENGTH as VISIT
from first_visit import START as RIVER
from miniatures import ramp
from scipy.interpolate import CubicHermiteSpline
from window_seat import ROOT, SPEED, VX, VZ

LENGTH = 90
PILOT = ROOT / "pilot/source/story.py"
_original = run_path(str(PILOT))
START = _original["START"]
JOIN = 20
CRUISE = 28
SETTLED = 31
RIDGE_TIME = VISIT / 2
_old = _original["SPEED"]
# Preserve the first wheel pairs of the pilot. Match both speed and
# acceleration on the way into the slower B32 miniature.
_x = np.r_[_old.x[_old.x < JOIN], JOIN, CRUISE]
pace = CubicHermiteSpline(
    _x,
    np.r_[_old(_x[:-1]), SPEED],
    np.r_[_old.derivative()(_x[:-1]), 0.0],
)
_arc = pace.antiderivative()
TO_CRUISE = float(_arc(CRUISE))


def distance(t):
    """Distance travelled in metres. Accept an array of audio sample times."""
    return _arc(np.clip(t, START, CRUISE)) + SPEED * np.maximum(
        0, np.subtract(t, CRUISE)
    )


def velocity(t):
    return pace(np.clip(t, START, CRUISE))


def position(t):
    """Scene coordinate. From 28 s onward this is exactly B32's clock."""
    return CRUISE - RIVER + (distance(t) - TO_CRUISE) / SPEED


PLATFORM = float(position(0))


def prepare(ride, elapsed):
    """Decouple shutter travel, wheel position and the passing of real time."""
    t = elapsed - RIVER
    at = float(position(elapsed)) if elapsed < CRUISE else t
    speed = float(velocity(elapsed)) if elapsed < CRUISE else SPEED
    # Integrate the shutter at the instantaneous speed. Even on the first
    # pull the difference from the exact curve is under 0.01 mm at the ends.
    ratio = speed / SPEED
    lead = at - ratio * t
    for program in (ride.scenery, ride.smoke):
        program["velocity"].value = (VX * ratio, -VZ * ratio)
        program["course"].value = (VX * lead, -VZ * lead, 1, 0)
    offset = (VX * (at - t), -VZ * (at - t))
    for program in (ride.evening.hills, ride.evening.wood):
        program["course"].value = (*offset, 1, 0)
    ride.view["trackOffset"].value = offset
    ride.snow.p["extraTravel"].value = (
        float(distance(elapsed)) - SPEED * elapsed,
        speed - SPEED,
    )
    # Larger, slower flakes are easy to see in the platform gaslight.
    # Let them thin before the nearest trees pick up speed in the window.
    light = float(ramp(elapsed, 26, 13))
    ride.snow.p["lamplight"].value = light
    ride.snow.p["amt"].value = 1.48 + 0.53 * light
    return t, at


def traction(t):
    # Wheel noise builds as the carriage begins to roll. The initial pull is
    # felt along the track, most clearly at the ends of the wool tassels.
    pull = pace.derivative()(np.clip(t, START, CRUISE))
    # One gentle take-up of slack, just before the first wheel pair. Let
    # the same suspension that handles the joint settle the window again.
    age = t - START
    lift = 0.42 * np.exp(-(((age - 0.32) / 0.115) ** 2))
    lift -= 0.172 * np.exp(-(((age - 0.49) / 0.17) ** 2))
    return ramp(velocity(t), 0, 2.8), 0.57 * pull, lift * ramp(age, 0, 0.17)


def controls(reference, launch, width):
    """Reuse the B24 springs once both readings of the wheels are in phase."""
    from suspension import RATE, catch, poses_and_keys, responses
    from window_seat import FPS, SHUTTER

    _, steady, cloth = responses(*reference)
    t, eyes, wool = responses(*launch, traction=traction)
    film = slice(None, None, RATE // FPS)
    seed, _ = poses_and_keys(cloth[film], width)
    # Match the normalization of the approved ride exactly after the run-up.
    # No springs restart and the two drives already have the same impulses.
    weight = ramp(t, CRUISE, SETTLED)
    eyes = (1 - weight[:, None]) * eyes + weight[:, None] * steady
    wool = (1 - weight[:, None, None]) * wool + weight[:, None, None] * cloth
    eyes[t <= START] = 0
    wool[t <= START] = 0
    poses, keys = poses_and_keys(wool[film], width)
    samples = t[film, None] + SHUTTER * (np.arange(5) - 2) / 5
    return seed, poses, keys, eyes[film], catch(samples, launch[1])
