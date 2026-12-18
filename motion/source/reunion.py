"""Choreography for the last stop. One clock for wool, frost and sound.

The platform figures use metres relative to a stopped camera. Pip and the
contact patch live in the 1280 x 720 drawing on the glass. No Blender or
graphics context is needed to rehearse the handoff or to check continuity.
"""

from dataclasses import dataclass
from functools import lru_cache
from math import cos, exp, pi, sin, sqrt

import numpy as np
from scipy.interpolate import PchipInterpolator

FPS = 48
ENTRANCE = 28 * FPS + 12  # Last clean frame before the left curtain reveals his sleeve
LAST = 76 * FPS
TAPS = (38.375, 38.6875)
LIFT = 47.75
PRESS = 52.25
FROST = 53
TAKE = 54.125
TOSS = 56.375
CROWN = 57.5
SNATCH = 62.625
CLASP = 62.875
WINK = 70.5
PASS = (675.0, 386.0)
TINE = (0.398, -0.217, 0.517)
NOSE = (0.0, -0.436, -0.065)
GRIP = (0.026, -0.087, 0.103)
EYE = 1.75
FOCAL = 1280 * 0.801
HORIZON = 720 * 0.417
# Map the platform puppets onto B33's track. The platform is 20 cm higher
# than the ground at the stop, and the eye looks a little down the line.
ANGLE = 0.12579632679489655
RISE = 0.20


@lru_cache(maxsize=128)
def _path(keys):
    values = np.array(keys, dtype=float)
    return PchipInterpolator(values[:, 0], values[:, 1:], extrapolate=False)


def arc(t, *keys):
    pt = _path(keys)(max(keys[0][0], min(keys[-1][0], t)))
    return float(pt[0]) if len(pt) == 1 else pt


def bump(t, at, w):
    return exp(-(((t - at) / w) ** 2))


def soft(t, a, b):
    x = min(1.0, max(0.0, (t - a) / (b - a)))
    return x * x * (3.0 - 2.0 * x)


def hold(t, a, b, c, d):
    return soft(t, a, b) * (1.0 - soft(t, c, d))


def blinking(t, times, span=0.064):
    return max(bump(t, at, span if t <= at else span * 1.326) for at in times)


def vector(x=0.0, y=0.0, z=0.0):
    return np.array((x, y, z), float)


def turn(x=0.0, y=0.0, z=0.0):
    """XYZ Euler rotation from the puppet stage, in column-vector order."""
    a, b, c, d, e, f = cos(x), sin(x), cos(y), sin(y), cos(z), sin(z)
    return np.array(
        (
            (e * c, e * d * b - f * a, e * d * a + f * b),
            (f * c, f * d * b + e * a, f * d * a - e * b),
            (-d, c * b, c * a),
        )
    )


def pane(p):
    x, y, z = p
    return np.array([640 + FOCAL * x / y, HORIZON - FOCAL * (z - EYE) / y])


def through(point, depth):
    x, y = point
    return vector((x - 640) * depth / FOCAL, depth, EYE + (HORIZON - y) * depth / FOCAL)


@dataclass
class YoungDeer:
    shoulder: np.ndarray
    head: np.ndarray
    yaw: float
    nod: float
    roll: float
    ears: tuple
    blink: float
    look: tuple
    bell: float

    def at(self, point):
        return self.head + turn(self.nod, self.roll, self.yaw) @ point


def calf(t):
    """Look up, offer the antler, follow the tuft and try one last sniff."""
    # Match Herd20's measured dip and one-second lift as our train rolls up.
    lift = soft(t, 30.48, 31.78)
    offer = hold(t, 44.39, 46.87, 48.39, 50.53)
    curious = hold(t, 60.94, 62.93, 63.47, 64.92)
    sniff = bump(t, 63.12, 0.128) + 0.651 * bump(t, 63.51, 0.146)
    shake = hold(t, 34.84, 35.28, 35.77, 36.33) * sin((t - 35.24) * 12.5)
    rattle = hold(t, 64.62, 65.04, 65.49, 65.86) * sin((t - 64.85) * 14.8)
    breath = sin(t * 2.436)
    ear = hold(t, 38.18, 38.56, 38.82, 39.37)
    peep = hold(t, 39.1, 40.55, 42.31, 43.84)
    follow = hold(t, 50.62, 52.56, 55.63, 56.68)
    watch = hold(t, 56.32, 56.87, 57.65, 58.31)
    nuzzle = hold(t, 66.61, 67.96, 68.66, 70.42)
    weight = arc(
        t,
        (28, -0.083),
        (31.7, 0.014),
        (33, -0.009),
        (35.3, 0.015),
        (36.83, -0.032),
        (39.45, 0.031),
        (40.96, -0.02),
        (43.23, -0.017),
        (46.7, 0.101),
        (48.02, 0.109),
        (50, -0.014),
        (53, 0.018),
        (56.81, -0.033),
        (58.78, -0.019),
        (61.0, 0.015),
        (63.13, 0.154),
        (64.94, -0.013),
        (65.6, -0.046),
        (67.7, 0.079),
        (70, -0.01),
        (74, 0.005),
    )
    a = vector(
        -1.346 + 0.392 * weight,
        3.617 + 0.024 * sin(t * 1.319) - 0.017 * follow,
        1.071 + 0.006 * breath - 0.011 * offer - 0.013 * curious,
    )
    # Direction at the poll. Keep the length of the neck constant as the
    # nose dips or reaches. The shoulder takes the last bit of the stretch.
    forward = 0.519 + 0.015 * sin(t * 2.12) + 0.016 * sin(t * 0.822)
    forward += (
        0.527 * (1 - lift)
        + 0.461 * offer
        + 0.341 * curious
        + 0.105 * peep
        + 0.097 * follow
        - 0.142 * watch
        + 0.31 * nuzzle
    )
    forward += 0.034 * shake - 0.081 * bump(t, 48.608, 0.261) + 0.021 * sniff
    head_turn = arc(
        t,
        (28, 0.98),
        (31.89, 0.74),
        (33.1, 0.44),
        (34.38, 0.71),
        (35.8, 0.921),
        (37.93, 0.586),
        (40.17, 0.537),
        (43.4, 0.779),
        (46.82, 0.881),
        (48.15, 0.893),
        (49.3, 0.872),
        (52.39, 0.841),
        (56.1, 0.786),
        (56.98, 1.062),
        (58.9, 0.702),
        (60.4, 0.813),
        (62.98, 0.826),
        (63.41, 0.852),
        (65.38, 0.32),
        (66.4, 0.558),
        (68.31, 0.997),
        (71.38, 0.512),
        (74, 0.491),
    )
    d = 0.667 * sin(forward)
    b = a + vector(d * sin(head_turn), -d * cos(head_turn), 0.667 * cos(forward))
    yaw = arc(
        t,
        (28, 1.292),
        (31.673, 0.852),
        (32.821, 0.534),
        (33.51, 0.58),
        (34.817, 1.043),
        (36.226, 1.114),
        (38.316, 0.759),
        (39.6, 0.942),
        (41.8, 0.756),
        (43.598, 1.126),
        (45.82, 0.888),
        (46.94, 0.746),
        (48.2, 0.735),
        (49.61, 1.051),
        (50.21, 1.132),
        (52.76, 1.045),
        (55.828, 0.987),
        (57.51, 0.834),
        (59.15, 0.782),
        (61.14, 0.912),
        (62.94, 1.118),
        (63.7, 1.084),
        (64.73, 0.672),
        (65.9, 0.363),
        (66.52, 0.629),
        (67.93, 1.234),
        (68.24, 1.193),
        (69.904, 0.493),
        (71.8, 0.336),
        (73.18, 0.689),
        (75, 0.771),
    )
    yaw += 0.014 * sin(t * 2.817) + 0.177 * shake - 0.195 * rattle
    nod = arc(
        t,
        (29, 0.536),
        (30.58, 0.405),
        (31.82, -0.108),
        (33.677, 0.044),
        (34.789, -0.199),
        (36.714, -0.076),
        (38.5, 0.118),
        (40.31, 0.182),
        (43.08, 0.037),
        (44.148, -0.143),
        (46.96, 0.281),
        (48.4, 0.283),
        (49.049, 0.146),
        (49.784, -0.225),
        (50.35, -0.193),
        (52.195, 0.104),
        (54.11, 0.169),
        (55.37, 0.061),
        (56.26, 0.122),
        (56.95, -0.294),
        (57.668, -0.181),
        (58.93, 0.032),
        (60.216, 0.111),
        (61.22, -0.012),
        (62.85, -0.469),
        (63.59, -0.448),
        (64.63, -0.107),
        (65.749, 0.089),
        (66.33, 0.018),
        (67.816, -0.202),
        (69.866, 0.014),
        (70.438, 0.048),
        (71.08, -0.079),
        (72.451, 0.185),
        (73.374, -0.037),
        (75.94, 0.031),
    )
    nod += 0.017 * breath + 0.027 * rattle + 0.035 * sniff - 0.037 * shake
    roll = (
        0.039 * sin(t * 1.104)
        + 0.024 * cos(t * 2.336)
        + 0.114 * ear
        - 0.143 * peep
        + 0.086 * offer
        + 0.193 * shake
    )
    roll += 0.109 * curious + 0.123 * rattle - 0.084 * nuzzle
    ear_a = (
        0.115 * sin(3.43 * t)
        + 0.637 * bump(t, 33.86, 0.206)
        + 0.747 * bump(t, 50.92, 0.129)
    )
    ear_b = (
        0.078 * cos(2.56 * t)
        + 0.804 * bump(t, 36.47, 0.119)
        + 0.861 * bump(t, 58.734, 0.124)
    )
    ears = (
        ear_a
        + 0.372 * shake
        - 0.713 * ear
        - 0.328 * curious
        + 0.55 * bump(t, 64.32, 0.19),
        ear_b
        - 0.34 * shake
        - 0.633 * ear
        + 0.524 * offer
        + 0.492 * bump(t, 64.75, 0.25),
    )
    blink = blinking(
        t,
        [
            31.57,
            33.65,
            35.371,
            37.75,
            39.973,
            42.621,
            44.44,
            46.913,
            48.372,
            50.75,
            53.42,
            56.765,
            59.129,
            61.48,
            63.917,
            65.237,
            67.91,
            69.832,
            71.784,
            74.036,
        ],
        0.069,
    )
    blink = max(
        blink, 0.85 * hold(t, 47.078, 47.3, 47.89, 48.155), 0.57 * bump(t, 63.22, 0.58)
    )
    look = (
        0.714
        - 0.751 * bump(t, 32.737, 0.998)
        - 0.88 * bump(t, 65.7, 0.917)
        - 0.67 * bump(t, 71.123, 0.874),
        -1.44 * nod + 0.145 * sin(t * 4.53) + 0.224 * watch,
    )
    bell = (
        0.18 * sin(t * 3.874)
        + 1.1 * shake
        - 0.38 * offer
        + 0.224 * watch
        + 0.311 * curious
        + 0.685 * rattle
        + 0.82 * bump(t, 31.71, 0.678) * sin((t - 31.48) * 11.67)
        + 0.591 * bump(t, 49.2, 0.796) * cos((t - 49.32) * 11.8)
    )
    return YoungDeer(a, b, yaw, nod, roll, ears, blink, look, bell)


def wool(t):
    """3D centre of the pom-pom. The first glass drawing is concentric."""
    if t <= LIFT:
        return calf(t).at(TINE)
    start = calf(LIFT).at(TINE)
    end = through(PASS, 2.916)
    return arc(
        t,
        (LIFT, *start),
        (48.014, *(start + vector(0.039, -0.019, 0.059))),
        (48.427, *(start + vector(0.109, -0.099, 0.141))),
        (48.779, -0.004, 3.206, 2.046),
        (49.59, 0.214, 3.096, 1.879),
        (50.064, 0.222, 3.121, 1.852),
        (50.64, 0.198, 3.059, 1.793),
        (51.428, 0.113, 2.956, 1.636),
        (52.018, 0.095, 2.912, 1.504),
        (PRESS, *end),
    )


@dataclass
class Arm:
    shoulder: np.ndarray
    elbow: np.ndarray
    hand: np.ndarray
    rotation: np.ndarray
    closed: float

    @property
    def wrist(self):
        return self.hand - self.rotation[:, 2] * 0.085


def bent(s, shoulder, hand, rotation, press):
    # Solve for a rounded elbow pointing down and slightly away from the coat.
    wrist = hand - rotation[:, 2] * 0.085
    d = wrist - shoulder
    length = np.linalg.norm(d)
    axis = d / length
    pole = vector(s * 1.01, -0.468, -1.48)
    bend = pole - axis * np.dot(pole, axis)
    h = sqrt(max(0.009, 0.432**2 - 0.25 * length**2))
    elbow = shoulder + 0.5 * d + bend * h / np.linalg.norm(bend)
    return Arm(shoulder, elbow, hand, rotation, press)


@dataclass
class Father:
    base: np.ndarray
    rotation: np.ndarray
    head: np.ndarray
    roll: float
    wink: float
    smile: float
    eyes: tuple
    loose: tuple
    arms: dict

    def breath(self):
        return self.base + self.rotation @ (
            vector(0, -0.083, 1.882) + self.head @ vector(0, -0.299, -0.124)
        )


def santa(t):
    first = hold(t, 29.01, 30.167, 33.784, 35.11)
    last = hold(t, 68.226, 69.671, 73.631, 75.357)
    wave = first + last
    walk = hold(t, 35.66, 36.13, 37.83, 38.428)
    step = pi * (t - 35.97) / 0.696
    lean = hold(t, 44.71, 47.51, 48.019, 49.829)
    give = hold(t, 49.99, 51.958, 53.661, 55.667)
    belly = hold(t, 63.953, 64.858, 66.63, 68.89)
    chuckle = belly * (0.71 * sin((t - 64.55) * 10.31) + 0.29 * sin(t * 7.26))
    laugh = (
        0.61 * bump(t, 35.876, 0.396)
        + 0.76 * belly
        - 0.21 * chuckle
        + 0.38 * bump(t, 57.933, 0.708)
    )
    nod = arc(
        t,
        (28, 0.018),
        (30.46, -0.061),
        (31.77, -0.142),
        (32.66, 0.042),
        (33.12, -0.078),
        (34.416, -0.043),
        (35.369, 0.181),
        (35.841, 0.136),
        (36.248, -0.078),
        (37.481, 0.022),
        (38.219, -0.007),
        (38.926, 0.162),
        (40.446, 0.147),
        (41.31, 0.115),
        (42.446, 0.163),
        (43.246, -0.004),
        (43.833, 0.261),
        (44.167, 0.051),
        (44.5, 0.153),
        (44.931, 0.069),
        (46.127, 0.163),
        (47.541, 0.064),
        (48.489, -0.066),
        (49.441, -0.012),
        (50.296, 0.112),
        (52.05, 0.287),
        (53.581, 0.18),
        (54.594, 0.248),
        (55.875, 0.132),
        (56.928, -0.096),
        (57.641, 0.087),
        (58.76, 0.12),
        (60.08, 0.222),
        (60.786, 0.085),
        (61.801, 0.033),
        (62.454, -0.052),
        (63.513, 0.141),
        (64.77, -0.073),
        (66.873, -0.097),
        (67.878, 0.135),
        (68.643, -0.057),
        (69.921, 0.019),
        (70.53, 0.073),
        (71.152, -0.036),
        (72.547, 0.012),
        (75, 0.04),
    )
    bearing = arc(
        t,
        (28, 1.126),
        (29.396, 0.764),
        (30.818, 0.269),
        (32.892, -0.212),
        (34.188, -0.277),
        (35.116, -1.049),
        (36.197, -0.956),
        (37.469, -0.276),
        (38.379, -0.213),
        (39.126, -0.54),
        (41.657, -0.604),
        (42.637, -0.71),
        (43.054, -1.073),
        (44.64, -0.921),
        (46.14, -1.242),
        (47.952, -1.11),
        (49.428, -0.971),
        (50.417, -0.673),
        (52.133, -0.778),
        (53.75, -0.594),
        (55.887, -0.622),
        (56.823, -0.755),
        (57.579, -0.866),
        (60.768, -0.656),
        (61.96, -1.07),
        (63.121, -1.149),
        (64.113, -0.884),
        (65.261, -0.376),
        (66.656, -0.407),
        (67.821, -0.673),
        (68.979, -0.292),
        (70.853, -0.257),
        (72.147, -0.244),
        (74.31, -0.374),
    )
    x = (
        0.981
        - 0.062 * soft(t, 35.875, 38.093)
        + 0.009 * sin(t * 2.11)
        + 0.032 * walk * sin(step)
        - 0.089 * lean
        - 0.043 * give
    )
    y = (
        4.283
        - 0.753 * soft(t, 35.785, 38.253)
        - 0.089 * give
        + 0.017 * walk * cos(step)
        + 0.01 * sin(t * 2.153)
    )
    breath = 0.009 * sin(t * 2.4)
    z = breath + 0.014 * chuckle - 0.023 * walk * cos(2 * step) - 0.014 * lean
    yaw = (
        0.336 * (1 - soft(t, 28.33, 32.82))
        - 0.171
        - 0.214 * soft(t, 34.47, 36.75)
        - 0.151 * lean
        + 0.257 * give
        + 0.162 * last
    )
    rot = turn(
        0.008 * cos(t * 2.3) + 0.062 * give,
        -0.122 * lean - 0.034 * give + 0.014 * walk * sin(step) + 0.011 * sin(t * 1.85),
        yaw,
    )
    base = vector(x, y, z + 0.973) - rot @ vector(z=0.973)
    roll = (
        0.014 * sin(t * 1.721)
        + 0.052 * walk * cos(step)
        + 0.097 * bump(t, 39.821, 0.638)
        - 0.092 * bump(t, 43.457, 0.538)
    )
    roll += (
        0.043 * lean
        - 0.055 * give
        + 0.074 * bump(t, 58.95, 0.907)
        - 0.131 * bump(t, WINK, 0.387)
    )
    angle = nod + 0.014 * cos(t * 3.37) + 0.051 * chuckle - 0.028 * walk * sin(step)
    head = rot.T @ turn(angle, roll, bearing + 0.017 * sin(t * 2.863))
    wink = hold(t, 70.28, 70.491, 70.729, 71.148)
    blink = blinking(
        t,
        [
            29.539,
            31.426,
            33.093,
            34.754,
            35.503,
            36.888,
            38.946,
            41.364,
            43.734,
            44.424,
            46.07,
            47.931,
            49.691,
            51.818,
            53.237,
            55.02,
            57.298,
            59.687,
            61.162,
            62.97,
            64.84,
            65.41,
            66.149,
            67.429,
            69.37,
            72.224,
            74.362,
        ],
    )
    smile = arc(
        t,
        (29, 0.641),
        (31.876, 0.776),
        (34.511, 0.496),
        (35.67, 0.233),
        (36.157, 0.511),
        (38.812, 0.297),
        (40.312, 0.514),
        (42.108, 0.372),
        (43.16, 0.24),
        (44.053, 0.637),
        (46.241, 0.389),
        (47.177, 0.178),
        (49.05, 0.675),
        (51.931, 0.57),
        (53.147, 0.487),
        (55.713, 0.661),
        (57.29, 0.794),
        (59.756, 0.661),
        (62.17, 0.224),
        (63.304, 0.36),
        (64.211, 0.792),
        (66.09, 0.672),
        (67.315, 0.763),
        (68.827, 0.709),
        (70.826, 0.886),
        (75, 0.56),
    )
    smile = max(0.12, smile + 0.419 * laugh + 0.044 * sin(t * 2.607))
    look_x = 0.007 * bump(t, 29.641, 1.007) - 0.006 * hold(t, 34.317, 35, 36.25, 37.151)
    look_x += -0.0066 * hold(t, 38.403, 38.776, 64.217, 65.104) + 0.0014 * cos(
        t * 2.842
    )
    look_y = (
        -0.006 * hold(t, 38.537, 38.82, 42.409, 43.021)
        - 0.0041 * hold(t, 50.361, 51.934, 56.245, 56.572)
        + 0.0016 * sin(t * 3.21)
    )
    raise_brow = (
        0.022 * bump(t, 35.464, 0.47)
        + 0.016 * bump(t, 39.056, 0.534)
        + 0.021 * bump(t, 43.278, 0.497)
        + 0.024 * bump(t, 62.602, 0.534)
    )
    eyes = (blink, look_x, look_y, raise_brow + 0.003 * sin(t * 3.156) + 0.009 * smile)
    hat = (
        0.057 * cos(3.11 * t) + 0.147 * walk * sin(step - 0.84),
        -0.097 * chuckle + 0.076 * sin(2.799 * t) + 0.072 * wave,
    )
    arms = {}
    for s in (-1, 1):
        shoulder = base + rot @ vector(0.351 * s, -0.002, 1.432)
        rest = base + rot @ vector(
            0.352 * s,
            -0.402 + 0.052 * walk * s * cos(step),
            1.116 + breath + 0.014 * sin(2.51 * t + s),
        )
        if s == 1:
            angle = 0.462 * sin(t * 5.86 + 0.25) + 0.164 * sin(t * 3.73)
            swing = vector(0.096 * sin(5.86 * t), -0.067, 0.037 * cos(t * 6.652))
            palm = vector(x + 0.673, y - 0.294, 1.927) + swing
            hand = (1.0 - wave) * rest + wave * palm
            hand += vector(0.146, -0.204, 0.053) * sin(wave * pi)
            hand += belly * vector(-0.318, -0.039, 0.088 + 0.024 * chuckle)
            rotation = turn(
                0.06 + 0.149 * wave,
                -1.207 * (1 - wave) + angle * wave,
                0.038 - 0.123 * wave,
            )
            press = 0.0
        else:
            reach = hold(t, 44.962, 47.556, 53.418, 55.652)
            alpha = arc(
                t,
                (43, 1.082),
                (45.032, 0.979),
                (46.273, -0.309),
                (47.731, -0.984),
                (48.594, -0.825),
                (49.775, -1.269),
                (51.084, -1.124),
                (52.194, -0.942),
                (53.775, -0.915),
                (55.819, 1.111),
                (68, 1.143),
            )
            rotation = turn(
                -0.111 * reach, -0.018 * sin(2.67 * t) + alpha, 0.162 * reach
            )
            # The glove pinches one side of the tuft so its face stays visible.
            target = wool(t) - rotation @ GRIP
            hand = (1 - reach) * rest + reach * target
            hand += vector(0.016, -0.282, 0.143) * sin(pi * reach)
            press = hold(t, 47.281, LIFT, 52.942, 53.816)
        arms[s] = bent(s, shoulder, hand, rotation, press)
    return Father(base, rot, head, roll, wink, smile, eyes, hat, arms)
