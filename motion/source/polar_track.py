"""The last 80 seconds of the short film. Distances are measured to the stop.

Coordinates are in the workshop, with +X down the platform behind our seat,
+Y across it and Z upwards. The train is still looking slightly forward.
"""

from runpy import run_path

import numpy as np
from departure import START, distance, velocity
from depot_pass import BASIS
from window_seat import FPS, ROOT, SHUTTER

STOP = 34
END = 80
FIRST = 4 * FPS
STILL = STOP * FPS
EYE = 1.95
SCALE = 1.13


def last_joint():
    """One last pair of wheels under the seat. The latch rebounds forward."""
    quiet = run_path(str(ROOT / "sound/source/quiet.py"))
    at = STOP + START - 13.6
    contacts = tuple(at + dt for dt, _ in quiet["LATCH"])
    return quiet["Joint"](at, 0.41, 0.030, contacts)


def latch(samples):
    from suspension import catch

    # The suspension is indexed by the remaining run. The smaller and
    # smaller rebounds must still follow the lift, even while braking.
    at = (index(0) - np.arange(samples)) / FPS
    return catch(at[:, None] + SHUTTER * (np.arange(5) - 2) / 5, [last_joint()])


def remaining(t):
    """Brake on the same spacing of ties as the B33 departure."""
    return distance(START + STOP - np.asarray(t))


def pace(t):
    return velocity(START + STOP - np.asarray(t))


def index(n):
    return max(0, round((START + STOP) * FPS) - n)


def cameras(eyes):
    """Interpolate through the shutter even at the far edge of the bank."""
    from cabin import camera

    poses = np.empty((STILL + 2, 3, 4))
    for n in range(len(poses)):
        height, pitch, roll = eyes[index(n), :3]
        poses[n, :, :3] = (BASIS @ camera(0, pitch, roll)[:3, :3].T) * (1, 1, -1)
        poses[n, :, 3] = (remaining(n / FPS) / SCALE, 0, EYE + height / SCALE)
    return poses


def project(point, pose):
    """World to glass, in the 1280-pixel reference frame."""
    q = (np.asarray(point) - pose[:, 3]) @ pose[:, :3]
    return (640, 720 * 0.417) + np.array((-1, 1)) * (1280 * 0.801 / q[..., 2:3]) * q[
        ..., :2
    ]
