"""A single tuft of crimson wool from the crown to the exit in B32."""

from math import atan2, cos, exp, hypot, sin, tau

from frost_calf import minus, plus
from icework import Glass, curve, ease, turn
from little_bow import cap_point, pane, pose
from pip_frost import UNIT, pompom
from turn_and_trot import GRIP, PLUCK, STEP, TOUCH, TROT, skeleton

BOX = (221, 220, 930, 282)


def yarn(t):
    """Centre and rotation. Keep a fixed bite radius as the tuft swings."""
    if t < TOUCH:
        q = pose(t)
        return pane(cap_point(q)), q["swing"]
    calf = skeleton(t)
    lip = calf["lip"]
    if t <= PLUCK:
        return minus(lip, GRIP), pose(t)["swing"]
    elapsed = t - PLUCK
    follow = ease(0, 0.23, elapsed)
    stride = (t - TROT) * tau / STEP
    sway = 0.29 * exp(-3 * elapsed) * sin(elapsed * 23) + 0.42 * ease(
        17.8, 18.22, t
    ) * sin(13 * (t - 18.22)) * ease(19.51, 18.51, t)
    sway += ease(18.81, 19.15, t) * (0.148 + 0.15 * sin(stride + 0.3))
    # Art coordinates have +y down. A positive rotation trails to the left.
    catch = atan2(GRIP[0], -GRIP[1])
    swing = catch + follow * (0.70 * cos(calf["heading"]) - catch + sway)
    point = plus(lip, turn((0, hypot(*GRIP)), swing))
    spin = pose(PLUCK)["swing"] + follow * (0.48 - cos(calf["heading"]) * 0.58 + sway)
    return point, spin


def draw(t):
    p = Glass(BOX)
    (x, y), spin = yarn(t)
    pull = ease(16.75, PLUCK, t)
    if t >= 16.75:
        curl = ease(PLUCK, 17.19, t)
        # A short red kink straightens under tension, then curls up again.
        if curl < 1:
            dx, dy = minus(pane(cap_point(pose(t))), (x, y))
        else:
            dx, dy = 0, 0
        with p.joint(x, y):
            end = (-21 - 3 * sin(16 * t), 9 + 3 * sin(19 * t))
            a = (dx * (1 - curl) + end[0] * curl, dy * (1 - curl) + end[1] * curl)
            strand = curve((-6, 5), (-14 * pull, 17 * pull), (-15 * pull, 1), a)
            p.line(strand, 2, "95172d")
            p.taper(strand, 1.05, "ff9871")
    pinch = pull * (1 - ease(PLUCK, 17.15, t))
    with p.joint(x, y, 0, UNIT * (1 + 0.084 * pinch), UNIT * (1 - 0.12 * pinch)):
        pompom(p, 0, 0, t, spin)
    return p
