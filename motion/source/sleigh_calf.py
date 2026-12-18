"""Felt counterpart of the frost reindeer. The tuft snags on the right tine."""

import random
from math import cos, pi, sin, sqrt, tau

from atelier import (
    Geo,
    O,
    Vector,
    X,
    Y,
    Z,
    brass,
    color,
    empty,
    felt,
    glow,
    rx,
    ry,
    rz,
    v,
)
from reunion import TINE


def fibres(g, p, r, m, seed, amount=300, length=0.011):
    """Scatter a short nap, biased towards the edge of the cut felt."""
    rng = random.Random(seed)
    for i in range(amount):
        z = rng.uniform(-1, 1)
        t = i * 2.399963
        d = v(sqrt(1 - z * z) * cos(t), sqrt(1 - z * z) * sin(t), z)
        start = p + Vector(r) * d
        end = start + length * (
            d + v(rng.uniform(-0.76, 0.76), 0.12, rng.uniform(-1.34, 0.04))
        )
        g.rod(start - d * 0.004, end, 0.0017, rng.choice(m), 4, 0.00017)


def red_wool(parent):
    """Wound yarn with the same single red kink as B32's frost drawing."""
    g = Geo()
    m = [
        felt(c, scale=357, nap=0.14)
        for c in ("b50724", "d7091c", "ff3424", "ae061c", "dc1028")
    ]
    light = color("Red fuzz", "ff6958", 0.62, emit="fc3921", glow=0.21)
    g.ball(O, 0.042, m[3], 23, lump=0.082)
    rng = random.Random(9621)
    for j in range(380):
        z = rng.uniform(-1, 1)
        a = j * 2.39996
        d = v(cos(a) * sqrt(1 - z * z), sin(a) * sqrt(1 - z * z), z)
        p = d * rng.uniform(0.041, 0.052)
        r = rng.uniform(0.0012, 0.0052)
        shade = rng.choice(m)
        g.rod(d * 0.029, p, r, shade, 5, r * 0.84)
        if j % 5 == 0:
            g.ball(p, r * 1.07, light if j % 3 == 0 else shade, 6)
    tail = [
        (-0.028, -0.004, -0.018),
        (-0.047, 0.001, -0.041),
        (-0.058, 0, -0.026),
        (-0.074, -0.002, -0.031),
    ]
    g.tube(tail, 0.0037, m[0], 7, sub=6)
    g.tube([Vector(p) - Y * 0.0028 for p in tail], 0.0016, light, 5, sub=6)
    return g.mesh("The missing tuft", parent)


def antler(g, s):
    """Tapered tines. Make the last inboard branch short enough for a mitten."""
    shade = felt("9f6340", scale=236)
    tip = felt("e2bb86", scale=234)
    trunk = [
        (0.109, 0.029, 0.147),
        (0.159, 0.058, 0.258),
        (0.247, 0.102, 0.361),
        (0.294, 0.135, 0.498),
        (0.31, 0.143, 0.587),
        (0.343, 0.141, 0.671),
    ]
    for j, (pts, w) in enumerate(
        [
            (trunk, 0.038),
            (
                [
                    (0.239, 0.102, 0.354),
                    (0.337, 0.116, 0.383),
                    (0.407, 0.128, 0.463),
                    (0.449, 0.116, 0.507),
                ],
                0.024,
            ),
            (
                [(0.298, 0.14, 0.531), (0.38, 0.151, 0.592), (0.392, 0.173, 0.656)],
                0.017,
            ),
            (
                [
                    (0.159, 0.06, 0.252),
                    (0.203, -0.008, 0.321),
                    (0.221, -0.087, 0.367),
                    (0.232, -0.126, 0.435),
                ],
                0.023,
            ),
        ]
    ):
        if s == 1 and j == 3:
            pts = [
                (0.17, 0.056, 0.273),
                (0.246, -0.019, 0.314),
                (0.341, -0.113, 0.377),
                TINE,
            ]
        p = [v(s * x, y, z) for x, y, z in pts]
        if s < 0:
            # Keep a common bend for the trunk and its three branches.
            # A fork can start halfway up, so deform by height, never by
            # a point's index along its own twig.
            p = [q + v(0, 0.362, -0.105) * (q.z - 0.147) for q in p]
        g.tube(p, lambda t, w=w: w * (1 - 0.72 * t), shade, 12, sub=6)
        g.tube(
            [p[-2].lerp(p[-1], 0.48), p[-2].lerp(p[-1], 0.71), p[-1]],
            lambda t, w=w: w * (0.41 - 0.113 * t),
            tip,
            10,
            sub=5,
        )
        g.ball(p[-1], 0.293 * w, tip, 12)
    g.hoop((0.119 * s, 0.036, 0.188), (0.044, 0.04), 0.008, shade, 17, 6)


def ear(head, s, m):
    g = Geo()
    # Slightly cupped. A smaller patch of pink roving sits inside the rim.
    g.lathe(
        O,
        [
            (0, 0.038, 0.034),
            (0.053, 0.079, 0.053),
            (0.146, 0.093, 0.052),
            (0.22, 0.064, 0.041),
            (0.289, 0.019, 0.009),
            (0.307, 0.004, 0.003),
        ],
        m["trim"],
        21,
        sub=4,
    )
    g.lathe(
        (0, -0.028, 0.014),
        [
            (0, 0.021, 0.016),
            (0.058, 0.058, 0.039),
            (0.134, 0.071, 0.032),
            (0.194, 0.047, 0.026),
            (0.247, 0.009, 0.008),
        ],
        m["inner"],
        18,
        sub=4,
    )
    g.tube(
        [
            (0, -0.057, 0.012),
            (0.024, -0.068, 0.083),
            (0.012, -0.067, 0.124),
            (0, -0.064, 0.163),
        ],
        lambda t: 0.011 * (1 - 0.83 * t),
        m["tuft"],
        8,
        sub=4,
    )
    return g.mesh("Listening ear", head, (s * 0.141, 0.036, 0.103))


def mask(head, m):
    g = Geo()
    # A pale, heart-shaped face, a long muzzle and a little dark chin.
    g.ball((0, 0.006, 0.003), (0.212, 0.216, 0.206), m["fur"], 36, lump=0.034)
    g.ball((0, -0.062, -0.046), (0.196, 0.183, 0.168), m["cream"], 32)
    g.ball((0, -0.203, -0.041), (0.139, 0.166, 0.107), m["tan"], 30, r=rx(0.244))
    g.ball((0, -0.289, -0.105), (0.132, 0.129, 0.081), m["cream"], 31)
    g.ball((0, -0.261, -0.145), (0.116, 0.134, 0.063), m["tuft"], 25)
    fibres(
        g, v(0, 0.004, 0.006), (0.212, 0.217, 0.204), [m["fur"], m["tan"]], 227, 1470
    )
    g.ball((0, -0.38, -0.065), (0.081, 0.056, 0.057), m["nose"], 25, lump=0.054)
    g.ball((-0.028, -0.429, -0.049), (0.013, 0.004, 0.006), m["shine"], 10)
    for s in (-1, 1):
        g.ball(
            (s * 0.053, -0.416, -0.074),
            (0.022, 0.012, 0.01),
            m["eye"],
            13,
            r=ry(-s * 0.41),
        )
        g.tube(
            [
                (0, -0.421, -0.137),
                (0.043 * s, -0.41, -0.136),
                (0.092 * s, -0.38, -0.132),
                (0.124 * s, -0.324, -0.113),
            ],
            lambda t: 0.0042 * (0.67 + 0.36 * sin(t * pi)),
            m["dark"],
            6,
            sub=4,
        )
        g.ball(
            (0.124 * s, -0.167, 0.008),
            (0.098, 0.055, 0.103),
            m["cream"],
            25,
            r=rz(s * 0.778),
        )
        g.ball(
            (0.168 * s, -0.134, -0.064),
            (0.057, 0.032, 0.044),
            m["trim"],
            19,
            r=rz(s * 0.786),
        )
        g.tube(
            [
                v(s * x, y, z)
                for x, y, z in [
                    (0.062, -0.207, 0.074),
                    (0.108, -0.183, 0.114),
                    (0.141, -0.153, 0.122),
                    (0.179, -0.101, 0.105),
                ]
            ],
            lambda t: 0.016 * (1 - 0.62 * t),
            m["tan"],
            9,
            sub=5,
        )
        for i in range(4):
            g.ball(
                (
                    s * (0.144 + 0.012 * i),
                    -0.184 + 0.014 * i,
                    -0.064 + 0.013 * sin(i * 4),
                ),
                0.008 if i % 2 else 0.006,
                m["tuft"],
                9,
            )
        antler(g, s)
    # Brushed forelock with two stray ends.
    g.ball(
        (0, -0.093, 0.149), (0.094, 0.116, 0.072), m["fur"], 22, r=rx(0.441), lump=0.103
    )
    for j in range(9):
        x = 0.014 * (j - 4)
        q = v(x, -0.018, 0.19)
        p = v(
            0.549 * x - 0.042,
            -0.199,
            0.073 + 0.038 * abs(x / 0.067) + 0.012 * sin(j * 7.25),
        )
        path = [q, q + v(0.011, -0.063, 0.011), v(x - 0.018, -0.146, 0.155), p]
        g.tube(path, lambda t: 0.014 * (1 - 0.937 * t), m["fur"], 9, sub=4)
        g.tube(
            [r + v(0, -0.007, 0.011) for r in path],
            lambda t: 0.00148 * (1 - 0.816 * t),
            m["tan"],
            6,
            sub=4,
        )
    g.mesh("Toffee and cream", head)
    eyes = []
    for s in (-1, 1):
        orbit = empty("Eye socket", (0.134 * s, -0.194, 0.012), head, rz(s * 0.796))
        joint = empty("Velvet lids", O, orbit)
        g = Geo()
        g.ball(O, (0.048, 0.025, 0.051), m["glass"], 25)
        g.tube(
            [
                (s * x, y, z)
                for x, y, z in [
                    (-0.044, -0.012, 0.001),
                    (-0.022, -0.024, 0.038),
                    (0.018, -0.021, 0.046),
                    (0.044, -0.013, 0.02),
                    (0.063, -0.004, 0.036),
                ]
            ],
            lambda t: 0.0071 * (1 - 0.54 * t),
            m["dark"],
            8,
            sub=5,
        )
        g.mesh("Eyes and lashes", joint)
        g = Geo()
        g.ball(O, (0.042, 0.023, 0.045), m["iris"], 25)
        g.ball((0, -0.014, 0.005), (0.032, 0.014, 0.037), m["eye"], 23)
        g.ball((-0.012, -0.032, 0.014), 0.01, glow("ffeeda", 2.5), 11)
        g.ball((0.014, -0.029, -0.005), 0.0049, glow("ffdf98", 1.16), 9)
        pupil = g.mesh("Glass bead", joint, (0, -0.009, 0))
        g = Geo()
        g.tube(
            [
                (x * s, y, z)
                for x, y, z in (
                    (-0.046, -0.025, 0.004),
                    (-0.027, -0.031, -0.011),
                    (0.003, -0.034, -0.015),
                    (0.029, -0.032, -0.008),
                    (0.045, -0.028, 0.004),
                    (0.059, -0.024, 0.012),
                )
            ],
            lambda t: 0.007 * (0.39 + 0.61 * sin(pi * t)),
            m["eye"],
            9,
            sub=4,
        )
        shut = g.mesh("Folded lashes", orbit)
        eyes.append((joint, pupil, shut))
    return eyes


def calf_coat(base, m):
    # Shape the flanks under the dapples. Lay each cream spot along the local
    # surface rather than setting it at a fixed offset from the centre line.
    from atelier import cat

    g = Geo()
    twist = rz(-0.53)
    profile = cat(
        [
            (-1.148, 0.036, 0.051, 0.024),
            (-1.066, 0.168, 0.191, 0.001),
            (-0.892, 0.229, 0.278, -0.031),
            (-0.613, 0.214, 0.261, -0.044),
            (-0.363, 0.242, 0.304, -0.068),
            (-0.094, 0.262, 0.331, -0.05),
            (0.049, 0.251, 0.304, -0.039),
            (0.162, 0.193, 0.239, -0.013),
            (0.216, 0.061, 0.081, 0.026),
        ],
        6,
    )

    def point(i, a, dr=0):
        x, w, h, z = profile[i]
        return twist @ v(x, -(w + dr) * cos(a), z + (h + dr) * sin(a))

    angles = [-tau * j / 48 for j in range(48)]
    g.rings(
        [point(i, a) for i in range(len(profile)) for a in angles],
        48,
        m["fur"],
        caps=True,
    )
    for i in range(7, len(profile) - 7):
        pts = [
            point(row, -1.048 - 0.994 * j / 16, 0.002)
            for row in (i, i + 1)
            for j in range(17)
        ]
        for j in range(16):
            g.quad(pts[j], pts[j + 1], pts[j + 18], pts[j + 17], m["cream"])
    for j, i in enumerate((10, 14, 18, 22, 26, 30, 34)):
        a = 0.346 + 0.063 * sin(j * 4.0)
        for extra in range(2 if j > 0 else 1):
            u = point(i - extra, a + 0.291 * extra, -0.003)
            r = 0.027 if not extra else 0.013
            g.ball(
                u,
                (r * 1.178, 0.009, r),
                m["cream"],
                15,
                r=twist @ rx(-a - 0.23 * extra),
                lump=0.156,
                seed=i,
            )
    # A lifted white tail.
    g.ball(
        twist @ v(-1.128, 0.009, 0.087),
        (0.074, 0.071, 0.175),
        m["tuft"],
        21,
        r=twist @ ry(-0.546),
    )
    g.ball(
        twist @ v(-1.103, -0.01, 0.152),
        (0.068, 0.062, 0.136),
        m["fur"],
        22,
        r=twist @ ry(-0.538),
    )
    rng = random.Random(7132)
    for j in range(2260):
        i = rng.randrange(3, 44)
        a = rng.uniform(-0.86, 1.944)
        p = point(i, a)
        d = (point(i, a, 0.011) - p) + v(-0.007, -0.003, rng.uniform(-0.009, 0.008))
        g.rod(
            p - 0.3 * d,
            p + d * (1 if a > 1.39 else 0.45),
            0.00092,
            m["tan"] if j % 2 else m["fur"],
            4,
            0.00021,
        )
    g.mesh("Dappled felt", base)
    # The shins move with the step. The hooves remain below the sill.
    legs = []
    for back in (0, 1):
        for s in (-1, 1):
            g = Geo()
            if back:
                path = [
                    (0, 0, 0.11),
                    (0.008, 0, -0.156),
                    (0.046, 0, -0.255),
                    (-0.107, 0, -0.509),
                    (-0.166, 0, -0.581),
                    (-0.152, 0, -0.852),
                    (-0.127, 0, -1.014),
                ]
                g.ball(
                    (-0.018, 0, -0.077),
                    (0.154, 0.094, 0.241),
                    m["fur"],
                    22,
                    r=ry(-0.163),
                )
                seat = v(-0.923, 0.139 * s, 0.012)
            else:
                path = [
                    (0, 0, 0.118),
                    (-0.032, 0, -0.167),
                    (0.032, 0, -0.331),
                    (0.026, 0, -0.529),
                    (0.012, 0, -0.577),
                    (0.014, 0, -0.79),
                    (0.056, 0, -1.01),
                ]
                g.ball(
                    (-0.006, 0, -0.129),
                    (0.137, 0.089, 0.192),
                    m["fur"],
                    21,
                    r=ry(-0.246),
                )
                seat = v(-0.061 * s, 0.142 * s, 0)
            g.tube(
                path,
                lambda t: 0.053 + 0.064 * (1 - t) ** 2 + 0.011 * sin(t * pi * 2),
                m["tan"],
                15,
                sub=5,
            )
            g.ball(Vector(path[-1]) + X * 0.012, (0.078, 0.054, 0.062), m["dark"], 13)
            legs.append(g.mesh("Jointed leg", base, twist @ seat))
    return legs


def neck(parent, m):
    g = Geo()
    g.lathe(
        O,
        [
            (-0.157, 0.139),
            (0.047, 0.245),
            (0.268, 0.23),
            (0.592, 0.168),
            (0.804, 0.144),
            (0.932, 0.128),
            (1.031, 0.109),
        ],
        m["fur"],
        33,
        sub=4,
    )
    g.lathe(
        (0, -0.114, -0.138),
        [
            (0.02, 0.078, 0.08),
            (0.123, 0.154, 0.149),
            (0.362, 0.181, 0.156),
            (0.614, 0.116, 0.091),
            (0.901, 0.083, 0.056),
            (1, 0.062, 0.02),
        ],
        m["cream"],
        24,
        sub=4,
    )
    # The bib has a brushed rim, tapering into the leather at the throat.
    rng = random.Random(266)
    g.ball((0, -0.171, 0.216), (0.183, 0.127, 0.274), m["cream"], 24, lump=0.059)
    for j in range(67):
        a = rng.uniform(-1.42, 1.42)
        p = v(0.141 * sin(a), -0.164 - 0.092 * cos(a), 0.356 - 0.237 * rng.random())
        g.ball(
            p,
            (0.047, 0.048, 0.081),
            m["cream"] if j % 3 else m["tuft"],
            14,
            r=ry(-0.24 * sin(a)),
            lump=0.164,
            seed=j,
        )
    for j in range(1240):
        a = rng.uniform(-1.64, 1.64)
        p = v(0.164 * sin(a), -0.161 - 0.126 * cos(a), 0.44 - rng.random() * 0.438)
        g.rod(
            p,
            p + v(0.016 * sin(a), -0.014, -0.025) * rng.uniform(0.67, 1.145),
            0.00128,
            m["cream"] if j % 3 else m["tuft"],
            5,
            0.00018,
        )
    g.rod((0, -0.201, 0.589), (0, -0.261, 0.563), 0.016, m["gilt"], 10)
    g.ball((0, -0.249, 0.57), 0.016, m["gilt"], 10)
    for z in (0.561, 0.602, 0.643):
        g.hoop((0, 0, z), (0.169, 0.196), 0.018, m["collar"], 33, 7)
    for z in (0.534, 0.673):
        g.hoop((0, 0, z), (0.175, 0.201), 0.005, m["gilt"], 31)
    g.lathe(
        O,
        [(0.536, 0.176, 0.202), (0.616, 0.179, 0.201), (0.676, 0.174, 0.196)],
        m["collar"],
        36,
        sub=3,
    )
    for i in range(7):
        a = (i - 3) * 0.511
        g.ball((0.178 * sin(a), -0.202 * cos(a), 0.609), 0.012, m["gilt"], 11)
    return g.mesh("Cream bib and garnet leather", parent)


def bell(parent, m):
    g = Geo()
    g.hoop((0, 0, -0.021), 0.026, 0.007, m["gilt"], 23, 6, rx(pi / 2))
    p = v(0, 0, -0.103)
    g.ball(p, (0.065, 0.065, 0.069), m["gilt"], 23)
    g.hoop(p, 0.066, 0.0069, brass("b26d39"), 24, 6)
    g.tube(
        [p + v(x, -0.046 - 0.015 * cos(x * 24), -0.032) for x in (-0.039, 0, 0.039)],
        0.0042,
        m["dark"],
        6,
        sub=4,
    )
    for s in (-1, 1):
        g.ball(p + v(0.037 * s, -0.047, -0.033), 0.009, m["dark"], 11)
    return g.mesh("Sleigh bell", parent)


class Calf:
    def __init__(self, parent):
        m = {
            "fur": felt("a85e37", scale=218, grain=0.615),
            "tan": felt("b97847", scale=216, grain=0.51),
            "trim": felt("d7955c", scale=237),
            "cream": felt("f5d29f", scale=251),
            "tuft": felt("fff2d6", scale=270),
            "inner": felt("c17b6b", scale=189),
            "dark": felt("321f1d", scale=277),
            "glass": color("Amber glass", "ffedc2", 0.31, coat=0.2),
            "iris": color("Chestnut glass", "512c22", 0.314, coat=0.432),
            "eye": color("Jet", "120e17", 0.214, coat=0.616),
            "shine": color("Nose glint", "776353", 0.247),
            "nose": color(
                "Dark velvet",
                "2e1e21",
                0.49,
                coat=0.186,
                grain=0.51,
                scale=198,
                mottled=0.48,
            ),
            "collar": felt("9c1221", scale=257, grain=0.576),
            "gilt": brass("eab044"),
        }
        self.base = empty("Calf", parent=parent)
        self.legs = calf_coat(self.base, m)
        self.head = empty("The little thief", parent=parent)
        self.eyes = mask(self.head, m)
        self.ears = [ear(self.head, s, m) for s in (-1, 1)]
        self.neck = neck(parent, m)
        self.bell = bell(parent, m)

    def pose(self, a, b, turn, nod, tilt, flick, blink, look, swing):
        self.base.location = a
        for j, leg in enumerate(self.legs):
            leg.rotation_euler = (
                rz(-0.53) @ ry((0.083, -0.138, -0.117, 0.178)[j])
            ).to_euler()
        neck = b - a - Z * 0.044
        self.neck.location = a
        # Fixed front seam towards the throat, including when the neck is vertical.
        uz = neck.normalized()
        side = uz.cross(v(0.62, -0.788, 0)).normalized()
        front = uz.cross(side)
        from mathutils import Matrix

        frame = Matrix((side, front, uz)).transposed()
        self.neck.rotation_euler = frame.to_euler()
        self.neck.scale.z = neck.length
        self.bell.location = a + neck * 0.565 - front * 0.254
        self.bell.rotation_euler = (0.023 + 0.241 * swing, 0.159 * swing, 0.686)
        mat = rz(turn) @ ry(tilt) @ rx(nod)
        self.head.location = b
        self.head.rotation_euler = mat.to_euler()
        for j, s in enumerate((-1, 1)):
            self.ears[j].rotation_euler = (
                rx(-0.387 + 0.27 * flick[j]) @ ry(s * (1.054 + 0.317 * flick[j]))
            ).to_euler()
            joint, pupil, lashes = self.eyes[j]
            close = min(1.0, max(0.0, (blink - 0.45) / 0.32))
            joint.scale.z = max(0.004, 1 - blink * 1.31)
            joint.scale.y = (0.96 if s < 0 else 0.797) * (1.0 - 0.71 * close)
            lashes.scale = (max(0.001, close), 1.0, max(0.001, close))
            pupil.location = (0.0055 * look[0], -0.012 + 0.02 * close, 0.005 * look[1])
