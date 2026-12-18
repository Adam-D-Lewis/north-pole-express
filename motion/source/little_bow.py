"""Pip's first visit. All poses are in seconds from the two taps.

Keep B17's body, coat, scarf and beanie on a single puppet throughout.
Follow the measured Wan mitten through the hop. The two later contacts
depend on the same point on the moving crown, even after the yarn is gone.
"""

from math import atan2, pi, sin

from frost_calf import along, elbow, minus, plus
from icework import Glass, bump, ease, glide, turn
from pip_coat import beanie, coat, collar, gathering, legs, outer_arm, tail
from pip_frost import ORIGIN, UNIT, ear, expression, hair
from pip_frost import pose as opening
from pip_performance import mitten

BOX = (122, 208, 510, 452)
PAT = (20.625, 21.25)
CHECK = 22.625
LAND = 24.125


def pane(v):
    return ORIGIN[0] + UNIT * (v[0] - 400), ORIGIN[1] + UNIT * (v[1] - 786)


def cap_point(q):
    return turn(minus(gathering(q), (435, 372)), q["tilt"], q["pivot"])


def hand_at(t, q):
    """One unbroken sleeve from the offer to the chin-up after the nuzzle."""
    if t < 11.5:
        return
    m = ease(11.5, 11.88, t) * (1 - ease(14.48, 15.16, t))

    def g(*a):
        return glide(t, *a)

    palm = g(
        (14.29, 0.04),
        (15.11, 0.13),
        (15.54, 0.46),
        (16.29, 1.33),
        (17.12, 1.24),
        (17.66, 1.54),
        (18.2, 0.46),
        (18.83, -0.66),
        (19.31, -0.33),
        (19.89, 0.74),
        (20.64, 1.16),
        (21.31, 1.07),
        (22.05, 0.64),
        (22.89, 0.35),
        (23.43, 0.63),
        (24.1, 0.71),
        (24.55, -0.07),
        (25.13, 0.21),
        (26, 0.83),
    )
    upper = g(
        (14.2, 0.41),
        (15.02, 0.61),
        (15.56, 0.78),
        (16.4, 1.15),
        (17.49, 1.38),
        (18.15, 0.66),
        (18.9, 0.4),
        (19.8, 1.13),
        (20.71, 1.28),
        (21.8, 1.33),
        (22.44, 0.86),
        (22.98, 0.51),
        (23.38, 0.62),
        (24.16, 0.94),
        (24.7, 0.48),
        (25.22, 0.73),
        (26, 1.12),
    )
    lower = g(
        (14.19, -0.23),
        (15.16, -0.32),
        (15.51, 0.11),
        (16.3, 0.86),
        (17.25, 0.71),
        (17.65, 0.88),
        (18.35, -0.39),
        (18.85, -1.07),
        (19.3, -0.74),
        (19.94, 0.49),
        (20.93, 0.87),
        (21.4, 0.46),
        (22.08, -0.24),
        (22.87, -0.57),
        (23.61, -0.42),
        (24.14, 0.18),
        (24.57, -0.54),
        (25.14, -0.41),
        (26, 0.44),
    )
    a = q["shoulder"]
    if m:
        target = mitten(t)
        tip = (
            (target[0] - ORIGIN[0]) / UNIT + 400,
            (target[1] - ORIGIN[1]) / UNIT + 786,
        )
        angle = g(
            (11.5, 0.21),
            (12.22, -0.32),
            (12.83, -0.27),
            (13.46, 0.035),
            (14.02, 0.1),
            (14.38, 0.054),
            (15.16, 0.13),
        )
        hand = minus(tip, turn((90, -6), angle))
        bend = elbow(a, hand, 87, 93, -1)

        def direction(p, b):
            x, y = minus(b, p)
            return atan2(y, x)

        upper += m * (direction(a, bend) - upper)
        lower += m * (direction(bend, hand) - lower)
        palm += m * (angle - palm)
    k = ease(11.5, 11.88, t)
    upper = (1 - k) * q["upper"] + k * upper
    lower = (1 - k) * q["lower"] + k * lower
    q["upper"], q["lower"] = upper, lower
    q["palm"] += (palm - q["palm"]) * k
    q["elbow"] = turn((87, 0), upper, a)
    q["wrist"] = turn((93, 0), lower, q["elbow"])
    q["fingertip"] = turn((90, -6), q["palm"], q["wrist"])
    q["target"] = pane(q["fingertip"])


def search(t, q):
    """The near arm sweeps around the ear. The fingertips land twice."""

    def g(*a):
        return glide(t, *a)

    lift = g((19.64, 0), (20.49, 1), (21.48, 1), (22.25, 0))
    a = turn((-46, -79 - 38 * lift), q["lean"], q["root"])
    swing = g(
        (14.63, 0),
        (15.23, 0.31),
        (16.22, 0.88),
        (17.41, 0.73),
        (18.21, -0.27),
        (18.95, 0.19),
        (19.63, 0),
        (22.35, 0.52),
        (22.92, 1.17),
        (23.43, 1.28),
        (24.15, 0.08),
        (24.62, 0.87),
        (25, 0.69),
        (26, 0.07),
    ) + 0.057 * sin(3 * t)
    angle = 1.94 + q["lean"] + swing
    rest = turn((0, 112), angle - pi / 2, a)
    hinge = turn((-63, 47), q["lean"] + swing, a)
    # First unfurl, carry the mitten up, then recoil a little and pat again.
    extent = g((19.53, 0), (20.11, 1), (21.65, 1), (22.34, 0))
    palm = g(
        (19.58, 1.86),
        (19.99, 3.11),
        (20.31, 4.36),
        (20.62, 5.05),
        (20.98, 4.87),
        (21.25, 5.08),
        (21.56, 4.91),
        (21.97, 3.62),
        (22.36, 2.19),
    )
    palm = extent * palm + (1 - extent) * (angle - 0.29)
    b = turn(
        (190, 0),
        g(
            (19.58, 2.36),
            (19.96, 3.28),
            (20.45, 3.9),
            (21.69, 3.91),
            (22.08, 3.05),
            (22.36, 2.26),
        ),
        a,
    )
    reach = ease(20.01, 20.46, t) * (1 - ease(21.4, 21.87, t))
    rebound = g((20.29, 26), (PAT[0], 0), (20.9, 33), (PAT[1], 0), (21.58, 22))
    gap = (-4 - rebound, -1 - rebound * 0.3)
    tip = plus(cap_point(q), gap)
    grasp = turn((90, 6), palm)
    b = along(b, minus(tip, grasp), reach)
    # On the way down, clear the crown before folding at the elbow.
    # Otherwise the mitten brushes the seam a third time.
    arc = (
        65 * bump(t, 21.76, 0.188) * ease(21.32, 21.54, t) * (1 - ease(21.93, 22.25, t))
    )
    b = plus(b, (-arc, 0))
    active = elbow(a, b, 134, 137, 1) if extent else hinge
    return {
        "shoulder": a,
        "elbow": along(hinge, active, extent),
        "wrist": along(rest, b, extent),
        "palm": palm,
    }


def pose(t):
    q = opening(t)
    if t > 11.5:

        def g(*v):
            return glide(t, *v)

        f = ease(11.5, 11.83, t)

        def set_pose(**fields):
            for name, value in fields.items():
                q[name] += f * (value - q[name])

        # The calf is still coming to rest when Pip offers his mitten.
        # Lead with the eyes, lift the chin, then hinge from the hips.
        lean = g(
            (11.5, -0.050),
            (12.02, -0.101),
            (12.43, -0.052),
            (12.98, -0.116),
            (13.59, 0.022),
            (14.11, 0.071),
            (14.74, 0.021),
            (15.31, -0.09),
            (15.55, -0.046),
            (16.32, 0.847),
            (16.63, 0.825),
            (16.97, 0.862),
            (17.28, 0.783),
            (17.45, 0.8),
            (18.12, -0.123),
            (18.55, 0.094),
            (18.88, 0.031),
            (19.54, 0.12),
            (20.16, 0.024),
            (20.63, -0.048),
            (21.25, -0.068),
            (21.61, -0.097),
            (22.17, 0.038),
            (22.53, 0.111),
            (23.12, 0.42),
            (23.65, 0.402),
            (24.13, -0.055),
            (24.39, 0.03),
            (24.72, -0.05),
            (25.24, 0.032),
            (26, 0.15),
        )
        tilt = g(
            (11.47, -0.132),
            (12.11, -0.284),
            (12.4, -0.124),
            (12.85, -0.24),
            (13.16, -0.115),
            (13.76, 0.027),
            (14.13, 0.13),
            (14.49, 0.09),
            (14.84, -0.048),
            (15.33, -0.218),
            (15.61, -0.076),
            (16.36, 1.129),
            (16.59, 1.1),
            (16.98, 1.124),
            (17.26, 1.064),
            (17.48, 1.096),
            (18.14, -0.238),
            (18.44, -0.028),
            (19.09, -0.102),
            (19.49, 0.11),
            (19.91, 0.017),
            (20.65, -0.116),
            (20.93, -0.032),
            (21.25, -0.148),
            (21.65, -0.243),
            (21.94, -0.128),
            (22.43, 0.41),
            (23.15, 0.732),
            (23.55, 0.809),
            (23.89, 0.641),
            (24.19, 0.247),
            (24.56, -0.077),
            (24.98, 0.081),
            (25.38, -0.026),
            (26, 0.238),
        )
        dip = g(
            (11.5, 0),
            (12.22, 5),
            (12.8, -6),
            (13.43, 7),
            (14.1, 13),
            (14.69, -3),
            (15.31, -7),
            (16.34, 23),
            (16.89, 20),
            (17.43, 21),
            (18.1, -5),
            (18.35, 7),
            (18.93, -3),
            (19.5, 4),
            (20.66, 5),
            (20.87, -3),
            (21.27, 8),
            (21.55, -5),
            (22.32, 8),
            (22.67, 20),
            (23.17, 30),
            (23.66, 19),
            (23.94, 13),
            (24.18, 22),
            (24.6, -6),
            (24.99, 6),
            (25.33, 0),
            (26, 14),
        ) + 1.37 * sin(t * 4.3)
        weight = g(
            (11.49, 0),
            (12.36, -2),
            (13.03, -9),
            (14.2, 4),
            (15.3, -4),
            (16.36, 3),
            (16.67, 2),
            (17.02, 7),
            (17.43, 3),
            (18.16, -3),
            (18.71, 5),
            (19.52, 18),
            (20.43, -17),
            (21.24, -12),
            (22.15, 2),
            (22.72, -40),
            (23.19, -49),
            (23.87, -43),
            (24.18, 6),
            (24.95, -5),
            (26, 1),
        )
        set_pose(lean=lean, tilt=tilt, dip=dip)
        q["root"] = along(
            q["root"],
            turn((0, -61), lean, (400 + weight + 2.7 * sin(2.6 * t), 565 + dip)),
            f,
        )
        q["pivot"] = turn((35, -132), q["lean"], q["root"])
        q["shoulder"] = turn((71, -99), q["lean"], q["root"])
        q["swing"] += 0.26 * sin(3.7 * t) * f
        q["prick"] += (
            bump(t, 17.13, 0.11) + bump(t, 20.67, 0.13) + 0.7 * bump(t, 21.34, 0.14)
        )
        q["fly"] += f * (
            0.63 * sin(t * 3.75)
            + 1.48 * bump(t, 16.5, 0.47)
            - 1.5 * bump(t, 17.93, 0.31)
        )
        # Glance up at the new, empty spot, then follow the raised toe down.
        look = g(
            (11.52, 0.96),
            (12.43, 0.96),
            (12.79, 0.85),
            (13.31, 0.96),
            (13.8, 0.65),
            (14.53, 0.8),
            (15.1, 0.95),
            (16, 0.52),
            (17.98, 0.44),
            (18.28, 0.94),
            (19.31, 1),
            (20.18, 0.86),
            (20.66, -0.93),
            (21.23, -0.72),
            (21.7, -1),
            (21.96, 0.77),
            (22.33, 0.31),
            (22.75, 0.73),
            (23.33, 0.38),
            (23.9, 0.77),
            (24.26, -0.84),
            (24.89, -0.87),
            (25.28, 0.18),
            (26, 0.96),
        )
        gaze = g(
            (11.52, -0.5),
            (12.3, -0.31),
            (12.81, -1),
            (13.16, -0.48),
            (13.69, 0.95),
            (14.42, 0.8),
            (14.79, -0.52),
            (16, 0.64),
            (17.67, 0.65),
            (18.13, -0.34),
            (18.8, -0.19),
            (19.44, 0.65),
            (20.15, 0.41),
            (20.55, -0.99),
            (21.76, -0.96),
            (21.97, -0.27),
            (22.27, 1),
            (23.89, 0.96),
            (24.31, -0.13),
            (24.88, 0.04),
            (26, 0.77),
        )
        closed = max(
            bump(t, a, b)
            for a, b in [
                (12.12, 0.116),
                (13.415, 0.072),
                (14.156, 0.14),
                (18.42, 0.074),
                (19.94, 0.091),
                (20.63, 0.068),
                (21.26, 0.084),
                (22.32, 0.096),
                (23.68, 0.087),
                (24.23, 0.086),
                (25.21, 0.088),
            ]
        )
        lid = (1 - closed) * (1 - ease(15.51, 15.81, t) * (1 - ease(17.72, 18.025, t)))
        set_pose(
            look=look,
            look_y=gaze,
            nod=gaze,
            yaw=0.62 * look - 0.36,
            blink=lid,
            brow=2.2 * sin(t * 3.8)
            - 7 * bump(t, 14.34, 0.4)
            - 13 * bump(t, 20.91, 0.32)
            - 12 * bump(t, 21.55, 0.33)
            + 6 * bump(t, 23.39, 0.54)
            - 8 * bump(t, 24.6, 0.3),
            smile=g(
                (11.5, 0.72),
                (12.13, 0.84),
                (12.66, 0.41),
                (13.32, 0.44),
                (14.36, 1),
                (15.27, 0.97),
                (16.4, 0.67),
                (18.21, 1),
                (19.5, 0.88),
                (20.6, 0.59),
                (20.94, 0),
                (23.79, 0.04),
                (24.47, 0.38),
                (24.94, 0.88),
                (26, 0.71),
            ),
            laugh=g(
                (11.5, 0.75),
                (12.06, 0.08),
                (12.91, 0.17),
                (13.48, 0.46),
                (14.07, 0.02),
                (14.4, 1),
                (14.89, 0.27),
                (15.42, 0.12),
                (16.37, 0),
                (17.82, 0.01),
                (18.24, 0.85),
                (19.39, 0.5),
                (20.58, 0.05),
                (20.9, 0.44),
                (21.16, 0.38),
                (21.53, 0.44),
                (22.026, 0.074),
                (22.73, 0.22),
                (23.56, 0.29),
                (24.2, 0.02),
                (24.76, 0.16),
                (25.6, 0.66),
            ),
        )
        q["surprise"] = g(
            (20.59, 0),
            (20.97, 0.96),
            (21.3, 0.87),
            (21.63, 1),
            (22.2, 0.62),
            (23.47, 0.89),
            (24.2, 0.6),
            (24.49, 0),
        )
        raised = g(
            (CHECK, 0),
            (22.95, 0.81),
            (23.16, 1),
            (23.39, 0.94),
            (23.7, 1),
            (23.9, 0.81),
            (LAND, 0),
        )
        q["boots"] = {
            -1: (0, 0, 0),
            1: (
                99 * raised,
                -93 * raised,
                -raised * (0.43 + 0.24 * bump(t, 23.49, 0.29)),
            ),
        }
    hand_at(t, q)
    q["near"] = search(t, q)
    return q


def draw(t):
    p = Glass(BOX)
    q = pose(t)
    with p.joint(*ORIGIN, 0, UNIT):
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
        # Reflect the second sleeve so the thumb points inwards.
        arm = q["near"]
        x, y = arm["wrist"]
        with p.joint(x, y, 0, -1, 1):
            sleeve = {
                key: (x - v[0], v[1] - y) for key, v in arm.items() if key != "palm"
            }
            outer_arm(p, dict(**sleeve, palm=pi - arm["palm"]))
    return p
