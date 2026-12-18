"""Staging for the window-side reunion, in the stationary camera's coordinates."""

from math import cos, sin

import reunion as play
from atelier import base_light, empty, lamp, rz
from mathutils import Matrix, Vector
from santa import Santa
from sleigh_calf import Calf, red_wool


def lamps(root):
    base_light("98b4f3", 0.365)
    lamp(
        "Window light",
        (-1.632, 0.449, 3.418),
        94,
        1.724,
        "ffbd80",
        "AREA",
        at=(0.59, 2.861, 1.65),
        parent=root,
    )
    lamp(
        "Ivory bounce",
        (2.74, 0.983, 1.479),
        27,
        1.237,
        "ffdcc9",
        "AREA",
        at=(0.434, 2.741, 1.71),
        parent=root,
    )
    lamp(
        "Gold from the platform",
        (-1.913, 4.89, 3.22),
        190,
        1.077,
        "ffb04d",
        "AREA",
        at=(-0.567, 2.711, 1.576),
        parent=root,
    )
    lamp(
        "Blue rim",
        (2.319, 4.386, 4.79),
        132,
        1.641,
        "acccff",
        "AREA",
        at=(0.126, 3.13, 1.918),
        parent=root,
    )


def make_cast():
    root = empty("At the pane", (0, 0, play.RISE), rot=rz(play.ANGLE))
    lamps(root)
    santa = Santa(root)
    deer = Calf(root)
    ball = red_wool(root)

    def animate(t):
        q = play.santa(t)
        santa.base.location = q.base
        santa.base.rotation_euler = Matrix(q.rotation).to_euler()
        santa.head.rotation_euler = Matrix(q.head).to_euler()
        santa.tassel.rotation_euler = (*q.loose, 0)
        for j, (lid, eye, brow, crease) in enumerate(santa.eyes):
            blink, x, y, lift = q.eyes
            shut = max(blink, q.wink if j else 0)
            close = play.soft(shut, 0.47, 0.87)
            eye.location = (x, -0.018 + 0.021 * close, y)
            crease.scale = (max(0.001, close),) * 3
            lid.scale.z = max(0.003, 1.0 - shut * 1.095 - 0.194 * q.smile)
            lid.scale.y = 1.0 - 0.69 * close
            brow.location.z = 0.118 + lift - 0.012 * shut + 0.004 * cos(t * 2.77 + j)
            brow.rotation_euler.y = (-1 if j else 1) * (
                0.071 * sin(t * 2.156) + 0.091 * q.wink
            )
        santa.mouth.scale = (1 - 0.13 * (1.0 - q.smile), 1.0, 0.46 + 0.661 * q.smile)
        santa.mouth.location.z = -0.113 - 0.009 * q.smile
        santa.moustache.location.z = 0.011 * q.smile
        for s, arm in q.arms.items():
            santa.reach(
                s,
                Vector(arm.shoulder),
                Vector(arm.elbow),
                Vector(arm.hand),
                Matrix(arm.rotation),
                arm.closed,
            )
        d = play.calf(t)
        deer.pose(
            Vector(d.shoulder),
            Vector(d.head),
            d.yaw,
            d.nod,
            d.roll,
            d.ears,
            d.blink,
            d.look,
            d.bell,
        )
        # Use the solid wool until it touches the frost on the inside surface.
        ball.location = play.wool(t)
        ball.rotation_euler = (
            0.03 * sin(t * 1.972),
            0.284 * d.bell * (1 - play.soft(t, play.LIFT, play.PRESS)),
            0.034 * cos(4 * t),
        )
        ball.hide_render = t >= play.FROST

    return animate
