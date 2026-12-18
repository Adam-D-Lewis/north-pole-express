"""Pip and the returned pom-pom, on the passenger's side of the glass.

Use the same knitted cap, mittens, planted boots and translucent strokes as
the opening. The contact on the glass, his catch and the closing of the
mitten around the tuft are shared with the timing of the platform puppets.
"""

from functools import lru_cache
from math import cos, dist, pi, sin, tau

import numpy as np
from frost_calf import along, elbow, minus, plus
from frost_pass import Pane
from icework import Glass, curve, radial, turn
from little_bow import cap_point
from little_bow import pose as opening
from pip_coat import beanie, coat, collar, legs, outer_arm, tail
from pip_frost import UNIT, ear, expression, hair, pompom
from reunion import (
    CLASP,
    CROWN,
    FROST,
    PASS,
    SNATCH,
    TAKE,
    TAPS,
    TOSS,
    arc,
    blinking,
    bump,
    hold,
    soft,
)
from snowfall import glimmer
from theft import flecks
from window_seat import FPS, SOURCE

SOLE = (553.0, 619.0)
FIGURE = (302, 182, 479, 470)
WOOL = (341, 144, 409, 367)
SPRAY = (325, 130, 529, 539)
BRANCH = (271, 515, 587, 164)
PAT = (1966 / FPS, 1996 / FPS)
BOW = 59.875


def window(point):
    return (SOLE[0] + UNIT * (point[0] - 400), SOLE[1] + UNIT * (point[1] - 786))


def local(point):
    return ((point[0] - SOLE[0]) / UNIT + 400, (point[1] - SOLE[1]) / UNIT + 786)


def offer(t):
    """Hold against the pane, gather the wool, dip and push off."""
    return arc(
        t,
        (FROST, *PASS),
        (TAKE, *PASS),
        (54.733, 666, 403),
        (55.251, 650, 415),
        (55.604, 657, 410),
        (55.984, 672, 428),
        (56.234, 671, 403),
        (TOSS, 658, 357),
        (56.512, 641, 316),
    )


def bend(shoulder, wrist, sign, length):
    # Perspective shortens the sleeves when seen end-on. A continuous
    # margin prevents a fully straight arm snapping to a new elbow plane.
    reach = dist(shoulder, wrist)
    length = max(length, 0.5 * reach + 0.9)
    return elbow(shoulder, wrist, length, length, sign)


def arm(t, q):
    a = turn((70, -97), q["lean"], q["root"])
    b = turn((45, 121), q["lean"] + 0.08 * sin(t * 3.16), a)
    palm = 1.34 + 0.14 * sin(t * 3.37)
    # First wonder, then an open hand. The last few centimetres on the
    # way down to his palm come from his wrist relaxing under the weight.
    ask = hold(t, 42.46, 43.613, 44.71, 45.961)
    surprise = hold(t, 46.661, 47.704, 48.176, 49.482)
    think = ask + surprise
    b = along(b, turn((132, -8 - 20 * surprise), q["lean"], a), think)
    palm += (-0.674 - 0.45 * surprise - palm) * think
    # The pad of the mitten, never the tip of the sleeve, carries the tuft.
    reach = hold(t, 50.19, 53.53, 56.415, 57.883)
    wrist = minus(local(offer(t)), (60, -32))
    follow = soft(t, TOSS, 56.641)
    wrist = along(wrist, turn((118, -132), q["lean"], a), follow)
    b = along(b, wrist, reach)
    high = sin(pi * reach)
    b = plus(b, (36 * high, 20 * high))
    palm = (1 - reach) * palm + reach * (-0.026 - 1.516 * follow)
    # He takes a small stage bow. His other hand stays over his heart.
    flourish = hold(t, 58.647, 59.46, 60.09, 60.884)
    b = along(b, turn((146, 94), q["lean"] * 0.38, a), flourish)
    palm += flourish * (0.713 - palm)
    # The far hand grabs the far brim. The near one cups the actual wool.
    grab = hold(t, 62.245, CLASP, 64.624, 65.762)
    brim = turn((138, -119), q["tilt"], q["pivot"])
    b = along(b, brim, grab)
    b = plus(b, (103 * sin(pi * grab), -11 * sin(pi * grab)))
    palm += grab * (-2.447 - palm)
    # An answering wave to the driver and to the people on the platform.
    wave = hold(t, 68.38, 69.329, 72.91, 74.391)
    stretch = turn((155 + 16 * sin(7.576 * t), -116 + 11 * sin(3.7 * t)), q["lean"], a)
    b = along(b, stretch, wave)
    b = plus(b, (53 * sin(pi * wave), 18 * sin(pi * wave)))
    palm += wave * (-1.346 + 0.643 * sin(7.576 * t + 0.39) - palm)
    return {"shoulder": a, "wrist": b, "palm": palm, "elbow": bend(a, b, 1, 95)}


def sleeve(t, q):
    # Reprise the two pats from the opening at the same spacing.
    pat = hold(t, 39.846, 40.26, 41.98, 42.764)
    s = t - PAT[0] + 20.625
    a = turn((-46, -79), q["lean"], q["root"])
    b = turn((-47, 109), q["lean"] + 0.1 * sin(t * 2.7), a)
    hinge = turn((-82, 48), q["lean"], a)
    palm = 1.69 + 0.096 * sin(2.71 * t) + 0.41 * q["lean"]
    if pat:
        original = opening(s)
        key = original["near"]
        offset = minus(cap_point(q), cap_point(original))
        lift = hold(t, 40.394, 40.778, 41.783, 42.172)
        dx = offset[0] * lift
        dy = offset[1] * lift
        a = along(a, turn((-46, -117), q["lean"], q["root"]), pat)
        b = along(b, plus(key["wrist"], (dx, dy)), pat)
        hinge = along(hinge, plus(key["elbow"], (0.5 * dx, 0.5 * dy)), pat)
        palm = palm + (key["palm"] - palm) * pat
    heart = hold(t, 53.846, 54.967, 60.49, 61.268)
    lift = hold(t, 55.81, 56.422, 57.23, 58.253)
    b = along(b, turn((60, 42), q["lean"], a), heart)
    b = plus(b, (-114 * lift, 20 * lift))
    hinge = along(hinge, turn((-39, 112), q["lean"], a), heart)
    hinge = plus(hinge, (-66 * lift, -60 * lift))
    palm = palm + (q["lean"] - 0.235 + lift * 2.832 - palm) * heart
    # A small outward arc clears the scarf on the way to the hat.
    protect = hold(t, 62.217, CLASP, 65.013, 66.214)
    if protect:
        a = plus(a, (0, -40 * protect))
        sweep = sin(pi * protect)
        palm += (5.065 - palm) * protect
        under = plus(cap_point(q), (-20, 25))
        target = minus(under, turn((69, 5), 5.065))
        b = plus(along(b, target, protect), (-85 * sweep, -26 * sweep))
        hinge = along(hinge, bend(a, b, 1, 127), protect)
    # Relax with a small wave from the other arm.
    return {"shoulder": a, "elbow": hinge, "wrist": b, "palm": palm}


@lru_cache(128)
def pose(t):
    """Weight, compression, hinge at the hips and turn of the head."""
    x, dip, lean, tilt = arc(
        t,
        (38.25, -7, 13, -0.05, 0.08),
        (39.707, -8, 9, -0.065, 0.026),
        (40.206, -2, -6, 0.012, -0.143),
        (40.615, -14, 2, -0.087, -0.12),
        (PAT[0], -17, 7, -0.061, -0.112),
        (41.237, -16, 1, -0.055, -0.154),
        (PAT[1], -14, 9, -0.06, -0.113),
        (41.968, -10, -4, -0.082, -0.253),
        (42.548, -6, 4, -0.125, -0.076),
        (43.185, 17, -4, 0.061, -0.252),
        (43.813, 9, 2, 0.038, -0.109),
        (44.69, -6, -3, -0.048, -0.282),
        (46.116, 12, 16, 0.018, 0.027),
        (47.124, 13, 17, 0.087, 0.096),
        (47.71, -4, 4, -0.055, -0.139),
        (48.511, -13, -9, -0.14, -0.352),
        (49.824, 6, -2, 0.027, -0.254),
        (51.252, 14, -3, 0.158, -0.176),
        (52.723, 18, -7, 0.184, -0.112),
        (53.144, 11, 3, 0.135, 0.036),
        (53.976, 22, -7, 0.197, -0.109),
        (54.394, 19, 4, 0.177, -0.015),
        (55.324, 11, 13, 0.166, 0.113),
        (55.687, 8, 3, 0.077, 0.048),
        (56.084, 24, 29, 0.243, 0.19),
        (TOSS, 15, -13, 0.113, -0.096),
        (56.811, 1, -9, -0.085, -0.349),
        (57.295, 0, -7, -0.084, -0.128),
        (CROWN, 4, 4, -0.009, -0.029),
        (57.63, 9, 19, 0.046, 0.103),
        (57.963, 0, -7, -0.041, -0.123),
        (58.564, -3, 4, -0.045, -0.043),
        (58.97, -6, -4, -0.101, -0.131),
        (59.547, -14, 21, 0.46, 0.567),
        (BOW, -19, 29, 0.61, 0.694),
        (60.17, -15, 22, 0.46, 0.51),
        (60.694, -3, -2, -0.047, -0.211),
        (61.292, 8, 5, 0.061, 0.055),
        (61.936, 4, 0, 0.006, -0.033),
        (62.316, -3, -2, -0.061, -0.095),
        (SNATCH, 9, 0, 0.067, -0.136),
        (CLASP, 26, 9, 0.198, -0.142),
        (63.164, 34, 17, 0.277, -0.085),
        (63.488, 26, 12, 0.197, -0.125),
        (63.926, 31, 10, 0.261, -0.033),
        (64.688, 16, -1, 0.103, -0.139),
        (65.279, 13, 6, 0.079, -0.081),
        (66.047, -15, -8, -0.088, -0.211),
        (66.78, -7, 4, -0.037, 0.028),
        (67.56, 6, -1, 0.046, -0.042),
        (68.236, 17, 11, 0.182, 0.122),
        (68.973, 2, -3, 0.018, -0.183),
        (69.693, 0, 2, 0.015, -0.085),
        (70.52, -11, 2, -0.078, -0.106),
        (71.327, 1, -1, 0.017, -0.021),
        (72.063, -11, 4, -0.046, -0.17),
        (72.838, 3, -1, 0.025, -0.016),
        (73.566, 15, 8, 0.14, 0.137),
        (74.253, 0, 1, -0.037, -0.093),
        (75.925, 3, -3, -0.019, 0.014),
    )
    hop = hold(t, 56.368, 56.566, 56.653, 56.873)
    dip += 2.34 * sin(t * 3.413) - 34 * hop
    chuckle = hold(t, 64.848, 65.564, 66.974, 67.97) * sin(10.714 * t)
    dip += 4.51 * chuckle
    lean += 0.012 * sin(2.816 * t) + 0.021 * chuckle
    tilt += 0.012 * cos(3.631 * t) + 0.038 * chuckle
    root = turn((0, -61), lean, (400 + x + 2.12 * sin(2.68 * t), 565 + dip))
    pivot = turn((35, -132), lean, root)
    glance = hold(t, 40.295, 40.794, 41.961, 42.54)
    glance += hold(t, 43.036, 43.253, 47.516, 48.679)
    glance += hold(t, 56.769, 57.21, 58.438, 58.68)
    glance += hold(t, 61.514, 61.946, 67.964, 68.573)
    look = 0.839 - 1.747 * glance + 0.079 * sin(4.351 * t)
    y = arc(
        t,
        (38, -0.68),
        (40, -0.37),
        (40.86, -1.0),
        (41.815, -1.0),
        (42.5, 0.03),
        (43.469, -0.89),
        (45.581, -0.73),
        (46.981, -0.6),
        (48.248, -1.0),
        (49.557, -0.78),
        (51.857, -0.216),
        (53.48, -0.132),
        (55.426, 0.473),
        (56.066, 0.739),
        (56.627, -1.0),
        (57.839, -0.97),
        (58.95, -0.47),
        (59.792, 0.762),
        (60.952, -0.864),
        (61.869, -0.514),
        (63.295, -0.748),
        (64.689, -0.41),
        (65.56, -0.29),
        (68.358, 0.36),
        (69.439, -0.719),
        (70.779, -0.094),
        (71.774, -0.743),
        (73.68, -0.114),
        (74.33, -0.561),
    )
    eyelids = blinking(
        t,
        [
            39.818,
            40.315,
            41.035,
            41.648,
            42.411,
            44.7,
            46.083,
            47.834,
            49.295,
            51.458,
            53.097,
            54.482,
            56.137,
            57.607,
            58.436,
            60.687,
            62.486,
            63.145,
            64.054,
            65.337,
            66.341,
            67.357,
            68.411,
            69.585,
            70.614,
            71.238,
            72.971,
            74.224,
        ],
        0.052,
    )
    happy = hold(t, 64.832, 65.641, 66.812, 67.94)
    eyelids = max(eyelids, hold(t, 59.231, 59.551, 60.134, 60.484), 0.829 * happy)
    wonder = hold(t, 41.471, 41.875, 42.884, 43.701)
    wonder += hold(t, 47.289, 47.836, 48.429, 49.112)
    wonder += hold(t, 52.582, 52.997, 53.608, 54.392)
    wonder += hold(t, 61.977, 62.358, 63.806, 64.733)
    grin = hold(t, 44.098, 44.871, 47.308, 47.754) + hold(
        t, 48.825, 49.637, 52.311, 53.138
    )
    grin += hold(t, 53.88, 54.647, 61.67, 62.168) + hold(t, 64.215, 64.75, 74.64, 75.76)
    fy = 1.174 * bump(t, 56.497, 0.25) + 1.481 * bump(t, 62.973, 0.293)
    q = {
        "t": t,
        "dip": dip,
        "root": root,
        "lean": lean,
        "tilt": tilt,
        "pivot": pivot,
        "boots": {s: (0, -hop * (36 - 8 * s), -s * hop * 0.14) for s in (-1, 1)},
        "blink": 1 - eyelids,
        "look": look,
        "look_y": y,
        "nod": y,
        "yaw": look * 0.53,
        "brow": 1.413 * sin(3.374 * t) - 9.47 * wonder - 4.23 * happy,
        "fly": 0.59 * sin(2.79 * t) + fy + 0.37 * chuckle,
        "prick": 0.42 * sin(3.28 * t) + 1.38 * wonder,
        "smile": 0.29 + 0.614 * grin - 0.19 * wonder,
        "laugh": 0.1 + 0.527 * grin + 0.532 * wonder + 0.273 * happy,
        "surprise": wonder,
        "swing": 0.173 * sin(3.72 * t) + 0.119 * chuckle + fy * 0.351,
    }
    q.update(arm(t, q))
    q["near"] = sleeve(t, q)
    return q


def yarn(t):
    if t < TOSS:
        return offer(t), 0.243 * sin(4.753 * t) * soft(t, TAKE, TOSS)
    if t < CROWN:
        u = (t - TOSS) / (CROWN - TOSS)
        a = offer(TOSS)
        b = window(cap_point(pose(CROWN)))
        dx, dy = along(a, b, u)
        return (dx + 51 * u * (1 - u), dy - 436 * u * (1 - u)), tau * -1.0 * u
    q = pose(t)
    return window(cap_point(q)), q["swing"]


def figure(t):
    p = Glass(FIGURE)
    q = pose(t)
    with p.joint(*SOLE, 0, UNIT):
        p.c.translate(-400, -786)
        legs(p, q)
        outer_arm(p, q)
        with p.joint(*q["root"], q["lean"]):
            p.c.translate(-400, -504)
            with p.joint(375, 409, -0.76 * q["lean"]):
                p.c.translate(-375, -409)
                tail(p, q)
            coat(p)
            collar(p)
        with p.joint(*q["pivot"], q["tilt"]):
            p.c.translate(-435, -372)
            expression(p, q)
            beanie(p, q, bobble=False)
            hair(p, q)
            ear(p, q)
        near = q["near"]
        x, y = near["wrist"]
        with p.joint(x, y, 0, -1, 1):
            mirrored = {k: (x - v[0], v[1] - y) for k, v in near.items() if k != "palm"}
            outer_arm(p, dict(**mirrored, palm=pi - near["palm"]))
    return p


def red(t):
    p = Glass(WOOL)
    (x, y), spin = yarn(t)
    curl = 1 - soft(t, TOSS, CROWN)
    if curl:
        with p.joint(x, y, spin):
            end = (
                (-22 + 2.7 * sin(t * 6.5)) * curl,
                (15 + 3.2 * cos(t * 5.721)) * curl,
            )
            strand = curve((-7, 7), (-11, 18 * curl), (-19 * curl, 6), end)
            p.line(strand, 2.34, "991d26")
            p.taper(strand, 1.02, "ff9467")
    press = 1 - soft(t, FROST, FROST + 0.341)
    scale = 1 + 0.067 * press
    squash = 0.149 * bump(t, CROWN + 0.04, 0.097) + 0.062 * bump(t, CLASP, 0.195)
    with p.joint(x, y, 0, UNIT * (scale + squash), UNIT * (scale - squash)):
        pompom(p, 0, 0, t, spin)
    return p


def spray(t):
    """Taps in the rime and a very small fall of gold at each contact."""
    p = Glass(SPRAY, 2)
    for j, at in enumerate(TAPS):
        u = (t - at) / 0.362
        if 0 <= u < 1:
            x, y = 553 + 7 * j, 510 - 8 * j
            glimmer(p, x, y, 3.033, (1 - u) ** 2)
            for k in range(7):
                a = tau * (k + 0.17 * j) / 7
                r = 6 + 21 * u
                glimmer(p, x + r * cos(a), y + r * sin(a), 1.042, 0.818 * sin(pi * u))
    if TAPS[0] < t < 39.463:
        a = hold(t, TAPS[0], 38.892, 39.093, 39.463)
        p.oval(
            553,
            510,
            66,
            71,
            radial(553, 510, 69, f"e0f2ff{round(65 * a):02x}", "dee8ff00"),
        )
    for at in PAT:
        if 0 <= t - at < 0.44:
            x, y = window(cap_point(pose(at)))
            flecks(p, t, at, x - 6, y, 9, 18, 20, 0.391)
    # Spin clockwise, then land. Keep the crossing of the two sides of
    # the window legible even with the sound off.
    if 52.114 < t < 54.432:
        x, y = PASS
        for j in range(9):
            u = (t - 52.137 - 0.093 * j) / 1.186
            if 0 < u < 1:
                a = tau * (0.744 * u + j * 0.61803)
                r = 48 - 35 * u
                glimmer(
                    p, x + r * cos(a), y + r * sin(a), 1.834, sin(pi * u), j % 2 == 0
                )
        glimmer(p, x - 4, y - 5, 6.532, bump(t, FROST, 0.108), True)
        flecks(p, t, FROST, x, y, 27, 68, 59, 1.043, True)
    if TOSS < t < CROWN + 0.593:
        for j in range(42):
            at = TOSS + j * (CROWN - TOSS) / 42
            age = (t - at) / 0.548
            if 0 < age < 1:
                (x, y), _ = yarn(at)
                x += 15 * sin(j * 5.128) * age
                y += (8 + 11 * cos(j * 3.7)) * age + 32 * age * age
                glimmer(
                    p,
                    x,
                    y,
                    1.48 + 0.31 * sin(j),
                    (0.82 - 0.3 * age) * sin(pi * age),
                    j % 5 != 0,
                )
    if CROWN - 0.69 < t < CROWN + 1.33:
        x, y = window(cap_point(pose(CROWN)))
        glimmer(p, x, y - 7, 4.576, bump(t, CROWN + 0.038, 0.076), True)
        flecks(p, t, CROWN, x, y, 31, 73, 59, 1.08, True)
        flecks(p, t, 56.863, 561, 617, 18, 41, 29, 0.651)
    if CLASP - 0.155 < t < CLASP + 1.0:
        x, y = window(cap_point(pose(CLASP)))
        flecks(p, t, CLASP, x + 3, y - 13, 13, 41, 47, 0.64)
    return p


def fronds(t):
    p = Glass(BRANCH)
    for j, (start, span, stroke, length, width, side) in enumerate(
        (
            (
                38.653,
                0.51,
                "M548 656 Q528 620 570 619 C594 618 614 618 648 596",
                10,
                2.21,
                0,
            ),
            (
                38.841,
                0.66,
                "M563 619 C489 622 411 619 392 576 Q375 549 361 565",
                11,
                2.02,
                0,
            ),
            (39.073, 0.51, "M482 615 Q440 629 410 605 Q386 582 348 602", 7, 1.36, -1),
            (39.241, 0.784, "M409 598 Q389 537 344 544 Q316 549 329 575", 9, 1.447, 0),
            (39.183, 0.426, "M579 619 Q659 608 697 572 Q713 557 708 545", 11, 2.31, 0),
            (
                39.522,
                0.81,
                "M584 619 C627 632 721 602 757 619 Q801 641 810 611",
                10,
                1.627,
                0,
            ),
            (39.851, 0.633, "M720 613 Q747 596 764 591 Q801 583 777 567", 8, 1.606, 0),
            (54.22, 1.85, "M632 609 Q699 573 747 563 Q783 553 776 539", 7, 1.364, 0),
            (57.54, 0.71, "M516 620 Q448 648 387 610 Q348 583 331 618", 6, 1.64, 0),
        )
    ):
        p.feather(
            stroke,
            length,
            width,
            1934 + j,
            4.87,
            side,
            grow=soft(t, start, start + span),
            shine=0.254,
        )
    return p


class Home(Pane):
    """Allocate before Arrival, so both stages can share one GL context."""

    def __init__(self):
        source = (SOURCE / "glass.frag").read_text().split("#ifdef B28")[0]
        source = source.replace("#version 430 core", "#version 430 core\n#define B32")
        source += (SOURCE / "reunion.glsl").read_text()
        layers = [
            ("pip", FIGURE, 3),
            ("wool", WOOL, 3),
            ("spell", SPRAY, 2),
            ("ferns", BRANCH, 3),
        ]
        super().__init__(1280, np.zeros((1, 5)), source, layers)

    def draw(self, rgb, n):
        t = n / FPS
        if t < TAPS[0]:
            return rgb
        # The train and the seat are both at rest by the first tap.
        self.update("pip", n if t >= 38.81 else -1, figure)
        self.update("wool", n if t >= FROST else -1, red)
        motion = (
            t < 39.47
            or 40.96 < t < 42.078
            or 52.11 < t < 54.44
            or TOSS < t < 58.85
            or 62.711 < t < 63.89
        )
        self.update("spell", n if motion else -1, spray)
        for a, b in ((40.51, 54.21), (56.09, 57.53), (58.3, 80)):
            if a <= t < b:
                n = round(a * FPS)
                break
        self.update("ferns", n, fronds)
        self.p["pos"].value = window(pose(t)["pivot"])
        return self.expose(rgb, 0, t)
