"""B32. From the nuzzle to the far edge of the window.

Use the tracked B17 performance until the calf raises its chin. Solve the
nip in profile. During the turning hop, project the skeleton around a
vertical axis. Each foot keeps its own take-off, flight and landing.
"""

from math import atan2, cos, hypot, pi, sin, tau

from calf_turn import paint
from frost_calf import FLOOR, HEAD, elbow, limb, minus, plus
from frost_calf import skeleton as hop
from icework import Glass, bump, clamp, ease, glide, turn
from little_bow import cap_point, pane, pose

TOUCH = 16.625
PLUCK = 17.0
PIVOT = (18.1875, 18.708333333333332)
TROT = 18.958333333333332
STEP = 14 / 48
STANCE = 9 / 48
PACE = 306.0
# The lower lip is offset from the much darker nose. The puff hangs
# from its top right edge, so the nose remains visible during the pull.
LIP = (-110.0, -14.0)
GRIP = (11.0, -7.0)
# back, near, first toe location, last toe location, start, finish,
# take-off, landing. The opposite diagonal starts the first full stride.
FEET = (
    (True, False, 748, 730, 15.26, 15.63, 18.115, 18.883),
    (False, False, 643, 625, 15.756, 16.17, 17.93, 18.742),
    (True, True, 696, 678, 15.78, 16.18, 18.157, 18.842),
    (False, True, 605, 578, 15.17, 15.67, 17.994, 18.784),
)
EXIT = 21.0
BOX = (408, 146, 748, 485)


def bite(t):
    """A few fibres stretch from the seam before the red ball comes free."""
    start = pane(cap_point(pose(t)))
    pull = ease(16.75, PLUCK, t)
    return plus(start, (GRIP[0] + 7.8 * pull, GRIP[1] - 3.5 * pull))


def reach(throat, lip):
    x, y = LIP
    p = elbow(throat, lip, 75, HEAD * hypot(x, y), -1)
    dx, dy = minus(p, throat)
    return atan2(dx, -dy), atan2(p[1] - lip[1], p[0] - lip[0]) - atan2(-y, -x)


def spring(t):
    return pi * ease(*PIVOT, t)


def distance(t):
    """The trunk starts moving in the new direction as the rear feet land."""
    a = max(0, t - 18.9)
    return 720 + PACE * (a * a / 0.48 if a < 0.24 else a - 0.12)


def middle(t):
    if t >= 18.9:
        return distance(t)
    return glide(
        t,
        (15, 667),
        (15.26, 665),
        (15.69, 657),
        (16.21, 649),
        (16.78, 650),
        (17, 651),
        (17.29, 657),
        (17.69, 655),
        (17.99, 659),
        (18.23, 667),
        (18.5, 703),
        (18.73, 717),
        (18.9, 720),
    )


def frame(t):
    def g(*a):
        return glide(t, *a)

    x = middle(t)
    bounce = (t - TROT) * tau / STEP
    run = ease(18.87, TROT, t)
    height = g(
        (15, 467.2),
        (15.24, 469.1),
        (15.48, 465.7),
        (15.73, 470.3),
        (15.94, 467.6),
        (16.22, 468.5),
        (16.55, 466.2),
        (16.78, 470.4),
        (17.13, 467.2),
        (17.46, 471),
        (17.66, 469),
        (17.898, 484),
        (18.08, 468),
        (18.19, 444),
        (18.296, 413),
        (18.424, 398),
        (18.535, 405),
        (18.654, 435),
        (18.756, 458),
        (18.868, 479.5),
        (TROT, 477.8),
    )
    height += run * (472.2 + 5.6 * cos(bounce) - height)
    pitch = g(
        (15, 0),
        (15.21, -0.018),
        (15.48, 0.043),
        (15.76, -0.054),
        (16.02, 0.017),
        (16.24, -0.03),
        (16.61, 0.052),
        (16.79, 0.031),
        (17.2, 0.056),
        (17.52, -0.035),
        (17.89, -0.094),
        (18.07, 0.302),
        (18.22, 0.41),
        (18.35, 0.21),
        (18.515, -0.056),
        (18.718, -0.282),
        (18.867, -0.128),
        (TROT, 0),
    )
    pitch += run * 0.037 * sin(bounce)
    return x, height, pitch


def prance(t, back, near):
    """Hoof position in the calf's vertical plane. Diagonal pairs share a clock.

    A contact is stored on the glass. In flight the toe folds back first,
    reaches beyond the next contact, then rolls down onto the frost.
    """
    a = back != near
    beat = TROT if a else TROT + STEP
    period = 2 * STEP
    half = STANCE / 2
    u = (51 if near else 59) if back else (-51 if near else -40)

    def anchor(s):
        return distance(s) - u + (7.0 if back else 2.0)

    if not a and t < beat - half:
        here = 720 - u - 24
        start, end = 18.925, beat - half
        there = anchor(beat)
    else:
        n = max(0, int((t + half - beat) // period))
        mark = beat + period * n
        here, there = anchor(mark), anchor(mark + period)
        start, end = mark + half, mark + period - half
    h = clamp((t - start) / (end - start))
    rise = sin(pi * h)
    x = here + (there - here) * ease(0, 1, h) - 9 * rise * rise * sin(tau * h)
    lift = rise**1.64 * (35 if back else 42)
    hoof = rise * (-0.46 - 0.57 * sin(tau * h))
    upper = (
        0.59 + 0.38 * rise * sin(2 * pi * h - 2.18)
        if back
        else -0.48 + 0.58 * rise * sin(2 * pi * h - 1.8)
    )
    if not back:
        # Reach forward just before the toe rolls down. A fixed shoulder
        # angle here forces the knee to straighten and snap back at impact.
        phase = (t - beat + half + STEP) % period - STEP
        upper += 0.55 * bump(phase, -0.025, 0.074) * ease(18.845, 18.93, t)
    return middle(t) - x, lift, hoof, upper


def footfall(t, entry):
    back, near, initial, wanted, start, end, up, down = entry
    if t >= down:
        return prance(t, back, near)
    angle = (0.61 if near else 0.4) if back else (-0.4 if near else -0.689)
    if t < up:
        h = ease(start, end, t)
        high = sin(h * pi)
        toe = initial + (wanted - initial) * h
        return (
            toe - middle(t),
            high * (15 if back else 22),
            -0.62 * high,
            angle - 0.14 * high,
        )
    # Echo the bent forelegs of the first hop as the hind pair pushes off.
    u = (t - up) / (down - up)
    h = sin(pi * u)
    a = wanted - middle(up)
    b = prance(down, back, near)[0]
    tr = 0.043 if near else 0
    if back:
        target = glide(
            u, (0, a), (0.181, 97), (0.44, 82), (0.65, 46), (0.84, 47), (1, b)
        )
        high = glide(
            t,
            (up, 0),
            (18.305 + tr, 69),
            (18.486 + tr, 117),
            (18.667 + tr, 76),
            (down, 0),
        )
        angle = glide(
            u, (0, angle), (0.22, -0.82), (0.55, 0.47), (0.86, 0.81), (1, 0.59)
        )
    else:
        target = glide(
            u, (0, a), (0.22, -65), (0.46, -101), (0.74, -92), (0.91, b - 11), (1, b)
        )
        high = glide(
            t,
            (up, 0),
            (18.195 + tr, 92),
            (18.407 + tr, 137),
            (18.58 + tr, 102),
            (down, 0),
        )
        angle = glide(
            u,
            (0, angle),
            (0.26, -0.37),
            (0.48, 0.71),
            (0.69, 0.86),
            (0.87, -0.18),
            (1, -0.48),
        )
    # The wheel of the body carries the feet into the approach to landing.
    target += ease(0.87, 0.98, u) * (middle(t) - middle(down))
    return target, high, h * (-0.64 - 0.53 * sin(tau * u)), angle


def step(t, entry):
    x, rise, hoof, upper = footfall(t, entry)
    back, down = entry[0], entry[-1]
    if not back:
        upper += 0.22 * bump(t, down - 0.016, 0.056)
    return x, rise, hoof, upper


def limbs(t, x, y, pitch, yaw):
    c, s = cos(yaw), sin(yaw)
    chains = []
    for entry in FEET:
        back, near = entry[:2]
        root = ((51 if near else 59), -4) if back else ((-51 if near else -40), 0)
        a = turn(root, pitch, (0, y))
        dx, dy, h, upper = step(t, entry)
        side = 1 if near else -1
        foot = (dx, FLOOR - 1.5 + 1.5 * side * c - dy)
        chain = limb(a, back, near, upper, foot, h)
        z = (15.6 if back else 13.5) * side
        points = [(x + u * c + z * s, v, z * c - u * s) for u, v in chain[0]]
        chains.append((points, h, near if c >= 0 else not near, back))
    return chains


def skull(t, throat):
    def g(*a):
        return glide(t, *a)

    nod = (t - TROT) * tau / STEP
    run = ease(18.85, 19.17, t)
    neck = g(
        (15, -0.51),
        (15.38, -0.32),
        (15.76, -0.465),
        (16.02, -0.28),
        (16.27, -0.137),
        (16.68, -0.26),
        (17, -0.29),
        (17.22, 0.055),
        (17.48, 0.008),
        (17.72, -0.252),
        (17.93, -0.51),
        (18.21, -0.35),
        (18.43, -0.52),
        (18.66, -0.39),
        (18.876, -0.60),
        (19.21, -0.425),
    )
    tilt = g(
        (15, -0.25),
        (15.49, 0.026),
        (15.81, -0.08),
        (16.21, 0.49),
        (16.58, 0.18),
        (17, 0.31),
        (17.21, 0.586),
        (17.46, 0.40),
        (17.66, -0.065),
        (17.73, -0.115),
        (17.93, -0.48),
        (18.23, -0.262),
        (18.42, -0.17),
        (18.69, -0.25),
        (18.858, -0.51),
        (19.19, -0.26),
    )
    neck += run * 0.048 * cos(nod + 1.54)
    tilt += run * 0.088 * cos(nod + 1.1)
    # Lift the prize over the curl of hair that swings past as Pip rises.
    lift = (
        0.36 * bump(t, 17.67, 0.19) * ease(17.22, 17.41, t) * (1 - ease(17.76, 18, t))
    )
    neck += lift
    tilt += 1.37 * lift
    # Match the mouth, including the lip drawing's actual rotation.
    contact = ease(16.285, TOUCH, t) * (1 - ease(PLUCK, 17.224, t))
    if contact:
        if t <= PLUCK:
            real = bite(t)
        else:
            real = plus(bite(PLUCK), (131 * (t - PLUCK), -72 * (t - PLUCK)))
        a, b = reach(throat, real)
        neck += (a - neck) * contact
        tilt += (b - tilt) * contact
    return neck, tilt


def snout(turning):
    """Jaw in drawing coordinates. We see the underside as it faces us."""
    c = abs(cos(turning))
    return (LIP[0] * c, LIP[1] + (1 - c) * 51)


def skeleton(t):
    if t <= 15:
        q = hop(t)
        q.update(yaw=0.0, heading=0.0, neck_yaw=0.0, mid=q["center"][0] + 51)
        q["lip"] = turn((LIP[0] * HEAD, LIP[1] * HEAD), q["tilt"], q["poll"])
        return q
    x, y, pitch = frame(t)
    yaw = spring(t)
    # Glance out of the pane for a beat with the tuft in plain sight.
    heading = pi * glide(
        t,
        (17.874, 0),
        (18.08, 0.186),
        (18.21, 0.45),
        (18.27, 0.5),
        (18.34, 0.536),
        (18.495, 0.832),
        (18.664, 1),
    )
    neck_yaw = pi * ease(18.052, 18.675, t)

    def place(a, b):
        u, v = turn((a, b), pitch)
        return x + u * cos(yaw), y + v

    center = place(-51, 0)
    throat = place(-50, -12)
    neck, tilt = skull(t, throat)
    poll = plus(throat, (75 * sin(neck) * cos(neck_yaw), -75 * cos(neck)))
    side = 1 if heading <= pi / 2 else -1
    u, v = snout(heading)
    lip = turn((side * u * HEAD, v * HEAD), tilt * cos(heading), poll)
    legs = limbs(t, x, y, pitch, yaw)
    pulse = (t - TROT) * tau / STEP
    wag = sin(18 * t)
    return {
        "t": t,
        "mid": x,
        "height": y,
        "yaw": yaw,
        "center": center,
        "pitch": pitch,
        "throat": throat,
        "poll": poll,
        "neck_yaw": neck_yaw,
        "neck": neck,
        "tilt": tilt,
        "lip": lip,
        "heading": heading,
        "chains": legs,
        "limbs": [([r[:2] for r in bones], h, n, b) for bones, h, n, b in legs],
        "blink": 1
        - max(
            bump(t, tick, w)
            for tick, w in (
                (15.36, 0.065),
                (16.94, 0.104),
                (17.91, 0.072),
                (18.86, 0.084),
                (19.69, 0.069),
            )
        ),
        "tail": -0.018 * (1 - ease(15, 15.11, t))
        + 0.16 * wag * ease(15, 15.25, t)
        - 0.29 * bump(t, 17.96, 0.116)
        + 0.22 * bump(t, 18.88, 0.11)
        + 0.26 * ease(19, 19.25, t) * sin(pulse),
        "twitch": 0.29 * bump(t, 15.23, 0.22) * wag * ease(15, 15.08, t)
        - 0.23 * bump(t, 16.95, 0.12)
        + 0.18 * bump(t, 17.43, 0.16)
        + 0.215 * bump(t, 18.12, 0.18)
        - 0.36 * bump(t, 18.92, 0.108)
        - 0.12 * ease(19, 19.2, t) * sin(pulse),
    }


def draw(t):
    p = Glass(BOX)
    paint(p, skeleton(t))
    return p
