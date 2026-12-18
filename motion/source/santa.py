"""A carved Father Christmas for the last platform.

The hat, whiskers, eyelids and hands are separate parts of one jointed model.
Use the same beech, buckskin and spun wool as the Mo i Rana conductor.
"""

import random
from math import cos, pi, sin, sqrt, tau

import numpy as np
from atelier import (
    Geo,
    O,
    Vector,
    X,
    Y,
    Z,
    color,
    empty,
    felt,
    glow,
    rx,
    ry,
    rz,
    v,
)
from conductor import curls, palette, sleeve_pose


def dyes():
    return {
        **palette(),
        "robe": felt("ac0c21", grain=0.62, scale=174, nap=0.184),
        "lining": felt("65182a", grain=0.53, scale=185, nap=0.2),
        "snow": felt("fff2d9", scale=221, grain=0.614, nap=0.423),
        "down": felt("e5d4bf", scale=194, grain=0.51, nap=0.32),
        "shade": felt("bcb1a8", scale=217, grain=0.577, nap=0.32),
        "locks": felt("f5e9d3", scale=247, grain=0.487, nap=0.26),
        "bright": felt("fffbef", scale=211, grain=0.48, nap=0.38),
        "holly": felt("094546", scale=211, nap=0.17),
        "palm": felt("152e31", scale=239, nap=0.22),
        "suit": color("Glazed buttons", "c98a38", rough=0.3, metal=0.63, coat=0.35),
        "berry": color("Holly berries", "b11119", rough=0.38, coat=0.43),
    }


def fleece(g, p, w, h, radius, m, seed, count=61):
    """A small scallop at the edge of the sheep's wool, with a few loose tufts."""
    rng = random.Random(seed)
    for i in range(count):
        a = tau * i / count
        d = v(sin(a), -cos(a), 0)
        q = p + v(w * d.x, h * d.y, rng.uniform(-0.17, 0.17) * radius)
        b = radius * rng.uniform(0.82, 1.08)
        g.ball(q, (b * 0.84, b * 0.821, b), m["snow"], 12, lump=0.22, seed=seed + i)
        for j in range(3):
            tail = q + d * rng.uniform(0.42, 0.736) * b + Z * b * (j - 1) * 0.502
            g.ball(
                tail,
                b * rng.uniform(0.231, 0.39),
                m["bright"] if j != 0 else m["down"],
                9,
                lump=0.27,
                seed=i,
            )


def holly(g, p, m, size=1.0):
    for sign, a in ((1, 0.82), (-1, 1.16), (1, 1.37)):
        leaf = rz(-0.54) @ ry(a * sign)
        d = leaf @ Z
        c = p + d * 0.059 * size
        g.ball(c, (0.022 * size, 0.009 * size, 0.061 * size), m["holly"], 12, r=leaf)
        for j in (1, -1):
            for k in (0, 1):
                pt = c + d * (0.037 * k - 0.025) * size
                g.rod(
                    pt,
                    pt + leaf @ v(j * 0.028, 0, 0.026) * size,
                    0.013 * size,
                    m["holly"],
                    6,
                    0.001,
                )
        g.rod(
            p - Y * 0.004,
            c + d * 0.045 * size - Y * 0.011,
            0.003 * size,
            m["gold"],
            6,
            0.0009,
        )
    for j in range(3):
        g.ball(
            p + v(0.021 * sin(j * tau / 3), -0.008, 0.017 * cos(j * tau / 3)) * size,
            0.017 * size,
            m["berry"],
            14,
        )


def hat(head, m):
    g = Geo()
    # Tuck the peak behind the ear. The loose ball has its own pendulum.
    g.lathe(
        O,
        [
            (0.143, 0.262, 0.225),
            (0.171, 0.316, 0.269),
            (0.219, 0.313, 0.284),
            (0.273, 0.289, 0.263),
            (0.316, 0.279, 0.246, 0.026, 0.007),
            (0.361, 0.252, 0.212, 0.049, 0.013),
            (0.413, 0.205, 0.17, 0.095, 0.025),
            (0.457, 0.155, 0.123, 0.138, 0.029),
            (0.491, 0.101, 0.081, 0.183, 0.036),
            (0.497, 0.041, 0.037, 0.209, 0.033),
        ],
        m["robe"],
        46,
        sub=4,
    )
    g.tube(
        [
            (0.087, 0.031, 0.355),
            (0.171, 0.022, 0.407),
            (0.265, 0.021, 0.408),
            (0.342, 0.018, 0.361),
            (0.385, 0.009, 0.255),
            (0.411, -0.001, 0.088),
        ],
        lambda t: 0.126 * (1 - t**1.4) + 0.028,
        m["robe"],
        24,
        sub=5,
        normal=Y,
    )
    g.hoop((0, 0.002, 0.219), (0.296, 0.265), 0.063, m["snow"], 49, 15)
    fleece(g, v(0, 0, 0.221), 0.296, 0.264, 0.067, m, 778, 51)
    holly(g, v(0.238, -0.233, 0.227), m, 0.88)
    g.mesh("A scarlet stocking cap", head)
    root = empty("Hat tip", (0.407, -0.002, 0.119), head)
    g = Geo()
    g.ball((0, 0, -0.084), (0.098, 0.089, 0.108), m["snow"], 20, lump=0.118)
    rng = random.Random(65)
    for j in range(116):
        z = rng.uniform(-1, 1)
        a = j * 2.39996
        d = v(cos(a) * sqrt(1 - z * z), sin(a) * sqrt(1 - z * z), z)
        p = d * 0.091 - Z * 0.086
        g.ball(
            p,
            rng.uniform(0.013, 0.03),
            rng.choice((m["bright"], m["snow"])),
            9,
            lump=0.196,
            seed=j,
        )
    g.mesh("Pom-pom on a thread", root)
    return root


def whiskers(g, points, r, tint, shine, seed):
    """Long, fluted locks with cream-coloured filaments curving over them."""
    rng = random.Random(seed)
    pts = [Vector(p) for p in points]

    def taper(t):
        return r * (0.126 + 0.89 * (1 - t**2.51))

    g.tube(pts, taper, tint, 16, sub=5, normal=Y)
    for i in range(7):
        theta = (i - 3) * 0.39 + rng.uniform(-0.13, 0.13)
        path = []
        for j, u in enumerate(pts):
            f = j / (len(pts) - 1)
            d = (pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)]).normalized()
            side = d.cross(Y).normalized()
            a = theta + 0.42 * sin(2.96 * f + seed)
            path.append(u + (side * sin(a) - Y * cos(a)) * taper(f) * 0.941)
        g.tube(
            path,
            lambda t, i=i: taper(t) * (0.092 if i % 3 else 0.122),
            shine if i % 3 == 1 else tint,
            6,
            sub=4,
        )


def beard(head, m):
    g = Geo()
    g.ball((0, 0.14, 0.033), (0.282, 0.184, 0.232), m["down"], 28, lump=0.073)
    for i in range(18):
        a = i / 17 * 4.17 - 2.085
        d = v(sin(a), cos(a), 0)
        for k in range(3):
            c = d * 0.267 + Z * (0.079 - 0.081 * k)
            curls(
                g,
                c,
                0.049 + 0.009 * sin(a * 5 + k),
                d,
                46 * i + k,
                m["down"],
                m["snow"],
            )
    g.lathe(
        O,
        [
            (-0.527, 0.046, 0.058, 0.046, -0.294),
            (-0.48, 0.126, 0.122, 0.029, -0.251),
            (-0.406, 0.191, 0.16, 0.014, -0.189),
            (-0.291, 0.242, 0.225, 0, -0.121),
            (-0.201, 0.263, 0.219, 0, -0.069),
            (-0.136, 0.248, 0.211, 0, -0.053),
            (-0.096, 0.189, 0.161, 0, -0.065),
        ],
        m["down"],
        36,
        sub=4,
    )
    # Side whiskers sweep inwards. The bottom of the beard rests on the coat.
    for s in (-1, 1):
        for j in range(6):
            rng = random.Random(794 + 17 * s + j)
            a = 0.79 + 0.148 * j
            start = v(s * 0.251 * sin(a), -0.269 * cos(a) - 0.026, -0.122 + 0.019 * j)
            d = rng.uniform(0.008, 0.046)
            q = v(s * (0.067 + 0.034 * j), -0.333 + 0.033 * j, -0.446 + 0.028 * j)
            whiskers(
                g,
                [
                    start,
                    start + v(0.033 * s, -0.024, -0.078),
                    q + v(0.027 * s, -0.004, 0.097),
                    q,
                    q + v(-0.056 * s, -d, -0.023),
                    q + v(-0.073 * s, -d, 0.002),
                ],
                0.043 + 0.009 * sin(5 * j),
                m["down"] if j % 2 else m["locks"],
                m["bright"],
                83 + j,
            )
    for j in range(7):
        x = (j - 3) * 0.046
        z = 0.087 * abs(x / 0.138)
        s = 1 if j > 2 else -1
        root = v(x, -0.231 - 0.013 * cos(9 * x), -0.18 + 0.038 * abs(x / 0.138))
        q = v(
            x * 0.793 + 0.016,
            -0.373 + 0.022 * abs(x / 0.138),
            -0.486 + z + 0.014 * sin(j * 5),
        )
        whiskers(
            g,
            [
                root,
                root + v(0.013 * s, -0.068, -0.091),
                q + v(-0.011 * s, 0.012, 0.069),
                q,
                q + v(0.027 * s, -0.008, -0.055),
                q + v(0.071 * s, -0.016, -0.048),
                q + v(0.067 * s, -0.014, -0.016),
            ],
            0.048 - 0.007 * cos(j * 4),
            m["locks"],
            m["bright"],
            j * 37,
        )
    g.mesh("Waves of spun wool", head)
    g = Geo()
    for s in (-1, 1):
        for j in range(2):
            pts = [
                (0.002, -0.301, -0.051),
                (0.078, -0.306, -0.064),
                (0.128, -0.278, -0.092),
                (0.176, -0.249, -0.077),
                (0.202, -0.224, -0.052),
                (0.208, -0.212, -0.028),
            ]
            path = [v(x * s, y + 0.009 * j, z - 0.022 * j) for x, y, z in pts]
            whiskers(
                g,
                path,
                0.036 if not j else 0.026,
                m["bright"] if not j else m["locks"],
                m["snow"],
                373 + j,
            )
    return g.mesh("A snowy moustache", head)


def smile(head):
    g = Geo()
    for h, w, d, z, tint in [
        (0.033, 0.086, 0.016, 0, "451723"),
        (0.009, 0.062, 0.004, 0.016, "ffe3c0"),
        (0.008, 0.038, 0.005, -0.019, "ca5b57"),
    ]:
        path = [
            v(x * w, 0.017 * x * x - 0.015 * int(z != 0), z + 0.032 * x * x)
            for x in np.linspace(-1, 1, 17)
        ]
        g.tube(
            path,
            lambda t, d=d, h=h: (
                d * max(0.04, sin(pi * t) ** 0.47),
                h * max(0.035, sin(pi * t) ** 0.66),
            ),
            tint,
            12,
            normal=Y,
        )
    return g.mesh("Smile under the whiskers", head, (0, -0.279, -0.116))


def face(head, m):
    g = Geo()
    skin = color(
        "Carved maple", "eca36c", 0.711, grain=0.278, scale=164, mottled=0.233, ss=0.086
    )
    rouge = color(
        "Pink cheeks", "df7150", 0.66, grain=0.229, scale=166, mottled=0.326, ss=0.076
    )
    g.ball((0, 0, 0.015), (0.282, 0.247, 0.273), skin, 54)
    g.ball((0, -0.224, 0.038), (0.054, 0.041, 0.094), skin, 33)
    g.ball((0, -0.287, -0.01), (0.076, 0.075, 0.062), rouge, 36)
    g.ball((-0.022, -0.352, 0.012), (0.016, 0.004, 0.009), skin, 11, r=rz(-0.34))
    for s in (-1, 1):
        g.ball((0.27 * s, -0.03, -0.011), (0.064, 0.057, 0.084), skin, 21)
        g.ball((0.287 * s, -0.067, -0.008), (0.039, 0.028, 0.048), rouge, 18)
        g.ball(
            (0.143 * s, -0.184, -0.037),
            (0.117, 0.071, 0.078),
            skin,
            32,
            r=rz(s * 0.564),
        )
        g.ball(
            (0.169 * s, -0.205, -0.037),
            (0.067, 0.044, 0.047),
            rouge,
            25,
            r=rz(s * 0.637),
        )
        for j in range(4):
            g.ball(
                (
                    s * (0.128 + 0.016 * j),
                    -0.263 + 0.0105 * j,
                    -0.042 + 0.012 * sin(j * 3.63),
                ),
                0.0042,
                "a7412e",
                9,
            )
        # Fine, low brass frames with two small highlights on the polished metal.
        p = v(s * 0.111, -0.294, 0.043)
        g.hoop(p, (0.079, 0.081), 0.0051, m["trim"], 44, 8, rx(pi / 2))
        g.tube(
            [
                p + v(0.078 * s, 0, 0.008),
                v(0.218 * s, -0.223, 0.019),
                v(0.278 * s, -0.112, 0.036),
                v(0.292 * s, -0.045, 0.036),
                v(0.291 * s, -0.024, 0.014),
            ],
            0.0048,
            m["gold"],
            7,
            sub=3,
        )
        g.ball(p + X * 0.079 * s, 0.0083, m["gold"], 10)
        g.tube(
            [
                p + v(0.079 * cos(a), -0.004, 0.081 * sin(a))
                for a in np.linspace(1.93, 2.53, 12)
            ],
            0.0022,
            glow("ffebbf", 1.49),
            6,
        )
    g.tube(
        [
            (-0.035, -0.294, 0.040),
            (-0.019, -0.308, 0.055),
            (0.019, -0.308, 0.055),
            (0.035, -0.294, 0.040),
        ],
        0.0054,
        m["gold"],
        9,
        sub=5,
    )
    g.mesh("Maple cheeks and half-moon spectacles", head)
    eyes = []
    for s in (-1, 1):
        orbit = empty("Eye socket", (0.103 * s, -0.228, 0.062), head, rz(s * 0.292))
        joint = empty("Eyelid", (0, 0, 0), orbit)
        g = Geo()
        g.ball(
            O, (0.042, 0.023, 0.043), color("Warm glass", "ffe2b2", 0.38, coat=0.2), 28
        )
        g.tube(
            [
                (-0.043, -0.001, 0.001),
                (-0.026, -0.015, 0.031),
                (-0.004, -0.014, 0.039),
                (0.027, -0.012, 0.03),
                (0.041, -0.004, 0.001),
            ],
            0.0056,
            m["dark"],
            7,
            sub=4,
        )
        g.mesh("An almond of opal", joint)
        g = Geo()
        g.ball(
            O,
            (0.032, 0.017, 0.035),
            color("Blue glass", "264548", 0.369, coat=0.56),
            24,
        )
        g.ball(
            (0, -0.011, 0.001),
            (0.024, 0.012, 0.029),
            color("Obsidian", "130e19", 0.226, coat=0.587),
            22,
        )
        g.ball((-0.008, -0.022, 0.012), 0.0074, glow("ffffe5", 2.5), 10)
        g.ball((0.011, -0.023, -0.011), 0.0029, glow("ffd18f", 1.6), 9)
        gaze = g.mesh("Blue bead and glint", joint, (0, -0.018, 0))
        g = Geo()
        whiskers(
            g,
            [
                v(s * x, -0.009, z)
                for x, z in [
                    (-0.042, -0.009),
                    (-0.024, 0.009),
                    (0.012, 0.013),
                    (0.044, 0.002),
                    (0.071, -0.015),
                ]
            ],
            0.019,
            m["bright"],
            m["down"],
            438 + s,
        )
        brow = g.mesh(
            "Quizzical eyebrow", head, (s * 0.109, -0.223, 0.122), rz(0.347 * s)
        )
        g = Geo()
        g.tube(
            [
                (-0.043, -0.009, -0.001),
                (-0.027, -0.019, 0.012),
                (0.001, -0.023, 0.015),
                (0.027, -0.018, 0.011),
                (0.043, -0.01, -0.002),
            ],
            0.0059,
            m["dark"],
            10,
            sub=4,
        )
        lid = g.mesh("Smiling crease", orbit)
        eyes.append((joint, gaze, brow, lid))
    return eyes


def coat(parent, m):
    g = Geo()
    g.lathe(
        O,
        [
            (0.526, 0.436, 0.328),
            (0.587, 0.465, 0.341),
            (0.648, 0.454, 0.346),
            (0.803, 0.467, 0.358),
            (0.98, 0.493, 0.383),
            (1.115, 0.46, 0.377),
            (1.216, 0.445, 0.354),
            (1.326, 0.427, 0.336),
            (1.43, 0.406, 0.302),
            (1.501, 0.359, 0.275),
            (1.55, 0.281, 0.239),
            (1.598, 0.206, 0.171),
            (1.664, 0.147, 0.129),
        ],
        m["robe"],
        56,
        sub=4,
    )
    g.hoop((0, 0, 0.556), (0.435, 0.324), 0.055, m["snow"], 57, 11)
    fleece(g, Z * 0.568, 0.446, 0.326, 0.052, m, 431)
    g.hoop((0, 0, 1.536), (0.305, 0.252), 0.054, m["down"], 49, 14)
    fleece(g, Z * 1.536, 0.326, 0.271, 0.069, m, 618)
    for side in (-1, 1):
        g.lathe(
            (0.204 * side, 0, 0),
            [(0, 0.143), (0.572, 0.153), (0.642, 0.16)],
            m["lining"],
            23,
            sub=2,
        )
        g.ball((0.194 * side, -0.059, 0.106), (0.16, 0.216, 0.126), m["strap"], 19)
        g.lathe(
            (0.194 * side, 0.018, 0),
            [(0, 0.151), (0.141, 0.151), (0.391, 0.152), (0.432, 0.163)],
            m["strap"],
            23,
            sub=2,
        )
        for j in range(17):
            f = j / 16
            p = v(
                side * 0.107,
                -0.353 + 0.071 * (f**3) - 0.041 * sin(pi * f),
                0.612 + 0.817 * f,
            )
            g.ball(p, (0.011, 0.012, 0.014), m["gold"], 8)
    for i in range(33):
        t = i / 32
        p = v(0, -0.346 - 0.05 * sin(t * pi) + 0.049 * t**4, 0.592 + 0.844 * t)
        if not 0.91 < p.z < 1.076:
            g.ball(
                p,
                (0.061, 0.021, 0.037),
                m["snow"] if i % 3 else m["locks"],
                16,
                lump=0.193,
                seed=i,
            )
            for k in (-1, 1):
                g.ball(
                    p + v(0.044 * k, -0.009, 0.013 * sin(i * k)),
                    0.022,
                    m["snow"],
                    10,
                    lump=0.274,
                    seed=i * 3,
                )
    for z, y in [(1.231, -0.396), (1.427, -0.349), (0.803, -0.409)]:
        g.ball((0, y, z), (0.037, 0.026, 0.037), m["suit"], 17)
        g.star((0, y - 0.027, z), 0.023, 0.471, m["lining"], 6)
    g.lathe(
        O,
        [
            (0.922, 0.484, 0.392),
            (0.931, 0.501, 0.407),
            (1.052, 0.494, 0.405),
            (1.067, 0.481, 0.394),
        ],
        m["strap"],
        58,
        sub=3,
    )
    for h in (0.94, 1.046):
        for j in range(60):
            a = j * pi / 30
            p = v(0.501 * sin(a), -0.41 * cos(a), h)
            g.ball(p, (0.014, 0.0024, 0.0021), m["tan"], 8, r=rz(a))
    buckle = v(0.02, -0.426, 0.993)
    g.tube(
        [
            buckle + v(x, 0, z)
            for x, z in [
                (-0.127, 0.061),
                (-0.104, 0.082),
                (0.101, 0.082),
                (0.127, 0.061),
                (0.127, -0.065),
                (0.106, -0.081),
                (-0.104, -0.081),
                (-0.127, -0.064),
            ]
        ],
        0.016,
        m["gold"],
        11,
        sub=4,
        loop=True,
    )
    g.rod(buckle + X * 0.13, buckle - X * 0.012, 0.011, m["gold"], 9)
    g.ball(buckle, 0.016, m["trim"], 11)
    for k in (-1, 1):
        g.ball(buckle + v(k * 0.179, 0.046, 0), (0.021, 0.019, 0.021), m["suit"], 10)
    g.mesh("Flannel, braid and the brass buckle", parent)


def sleeve(parent, m):
    garments = []
    for a in (0, 1):
        g = Geo()
        if not a:
            path = [
                (-0.36, 0.024),
                (-0.25, 0.124),
                (-0.05, 0.166),
                (0.23, 0.167),
                (0.64, 0.133),
                (0.73, 0.139),
                (0.78, 0.132),
                (0.877, 0.14),
                (1.072, 0.131),
                (1.227, 0.101),
                (1.325, 0.035),
            ]
        else:
            path = [
                (-0.287, 0.034),
                (-0.185, 0.106),
                (0.012, 0.127),
                (0.145, 0.144),
                (0.234, 0.13),
                (0.344, 0.139),
                (0.467, 0.128),
                (0.589, 0.132),
                (0.761, 0.123),
                (0.869, 0.096),
                (0.95, 0.044),
            ]
        g.lathe(O, path, m["robe"], 28, sub=3)
        if a:
            for z in (0.541, 0.601):
                g.hoop(Z * z, 0.134, 0.0063, m["gold"], 32, 7)
            # Use an unscaled mesh for fur. Only the cloth stretches at the elbow.
        garments.append(g.mesh("Crimson sleeve", parent))
    g = Geo()
    g.lathe(
        O,
        [(-0.092, 0.109), (-0.061, 0.146), (0.032, 0.142), (0.056, 0.114)],
        m["snow"],
        28,
        sub=3,
    )
    fleece(g, -Z * 0.046, 0.114, 0.114, 0.038, m, 343, 27)
    fleece(g, Z * 0.016, 0.114, 0.114, 0.037, m, 842, 29)
    return garments, g.mesh("Turned cuff", parent)


def glove(parent, m, side):
    g = Geo()
    g.lathe(
        O,
        [
            (-0.116, 0.047, 0.041),
            (-0.081, 0.091, 0.074),
            (-0.036, 0.096, 0.068),
            (0.056, 0.101, 0.064),
            (0.1, 0.087, 0.052),
            (0.127, 0.064, 0.038),
            (0.142, 0.028, 0.019),
        ],
        m["holly"],
        31,
        sub=3,
    )
    for t in (0.081, 0.086):
        g.hoop((0, 0, -t), (0.079, 0.064), 0.0064, m["palm"], 27)
    g.tube(
        [
            v(-side * 0.077, 0.002, -0.071),
            v(-side * 0.098, 0.002, 0.021),
            v(-side * 0.075, 0.002, 0.113),
            v(0, 0.002, 0.142),
            v(side * 0.076, 0.002, 0.116),
        ],
        0.0034,
        m["down"],
        6,
        sub=6,
    )
    # A small embroidered compass rose on the back of each mitten.
    for j in range(8):
        d = v(sin(j * pi / 4), 0, cos(j * pi / 4))
        c = v(0, -0.069, 0.014)
        g.tube(
            [c, c + d * 0.025, c + d * (0.056 if j % 2 == 0 else 0.045) + Y * 0.008],
            0.0026,
            m["snow"],
            6,
        )
        for s in (-1, 1):
            g.rod(
                c + d * 0.025,
                c + d * 0.036 + v(d.z, 0, -d.x) * s * 0.012,
                0.0025,
                m["down"],
                5,
            )
    g.ball((0, -0.072, 0.014), 0.007, m["gold"], 10)
    hand = g.mesh("Mittens sewn with a North Star", parent)
    g = Geo()
    g.ball(O, (0.046, 0.042, 0.071), m["holly"], 19)
    return hand, g.mesh("Thumb", hand)


class Santa:
    def __init__(self, root):
        m = dyes()
        self.base = empty("Father Christmas", parent=root)
        coat(self.base, m)
        head = self.head = empty("Head", (0, -0.083, 1.882), self.base)
        self.eyes = face(head, m)
        self.moustache = beard(head, m)
        self.mouth = smile(head)
        self.tassel = hat(head, m)
        self.arms = {s: (*sleeve(root, m), *glove(root, m, s)) for s in (-1, 1)}

    def reach(self, s, shoulder, elbow, hand, tilt, press=0):
        sleeve, cuff, palm, thumb = self.arms[s]
        wrist = hand - tilt @ Z * 0.085
        sleeve_pose(sleeve, shoulder, elbow, wrist)
        cuff.location = wrist + (elbow - wrist).normalized() * 0.051
        cuff.rotation_euler = sleeve[1].rotation_euler
        palm.location = hand
        palm.rotation_euler = tilt.to_euler()
        thumb.location = (
            -s * (0.095 - 0.041 * press),
            -0.036 - 0.036 * press,
            0.014 + 0.029 * press,
        )
        thumb.rotation_euler = (0.395, -s * (0.588 - 1.19 * press), 0)
