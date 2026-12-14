"""A jointed, hand-stitched platform puppet. Pose and expose on twos."""

from atelier import *
import argparse, json
from story import screen


def palette():
    return dict(
        skin=color("Painted beech", "e79964", 0.64, grain=0.22, scale=115, mottled=0.24, ss=0.08),
        flush=color("Winter blush", "d96a43", 0.68, grain=0.23, scale=174, mottled=0.35, ss=0.07),
        dark=felt("35231f", scale=260),
        hair=felt("755449", scale=250),
        beard=felt("9b8170", scale=231),
        tip=felt("bda088", scale=214),
        tunic=felt("0d3335", nap=0.21, grain=0.61, scale=185),
        facing=felt("0c252a", scale=177),
        trim=brass("d99446"),
        gold=brass("ffca62"),
        red=felt("9f1925", scale=244),
        wine=felt("5a1420", scale=240),
        tan=felt("d68541", scale=241),
        glove=color("Buckskin", "963d22", 0.8, grain=0.34, scale=166, mottled=0.41, nap=0.14),
        strap=color("Oiled strap", "5a291d", 0.41, grain=0.39, scale=190, mottled=0.41, coat=0.21),
    )


def curls(g, p, r, vec, seed, shade, shine):
    rng = random.Random(seed)
    p = Vector(p)
    d = Vector(vec)
    g.ball(p, (r, r * 0.96, r * 1.12), shade, 12, lump=0.191, seed=seed)
    axis = d.cross(Z if abs(d.z) < 0.9 else X).normalized()
    side = d.cross(axis)
    for j in range(4):
        th = rng.uniform(0, tau)
        q = p + d * r * 0.833
        path = [
            q
            + axis * (cos(th + i * 0.66) * r * 0.66)
            + side * (sin(th + i * 0.66) * r * 0.69)
            - Z * (0.103 * r * i)
            for i in range(7)
        ]
        g.tube(path, lambda t: r * (0.082 + 0.044 * sin(t * pi)), shine if j == 0 else shade, 6)


def conductor_hat(head, pal):
    a = empty("Peak and crown", (0, 0.001, 0.135), head, rot=rot(0.047, -0.078, -0.02))
    g = Geo()
    mid = pal["tunic"]
    band = pal["facing"]
    brim = brass("211e1d")
    g.lathe(
        O,
        [
            (0, 0.205, 0.213),
            (0.024, 0.217, 0.216),
            (0.082, 0.218, 0.219),
            (0.103, 0.235, 0.242),
            (0.115, 0.252, 0.261),
            (0.152, 0.254, 0.272, 0.0, -0.012),
            (0.166, 0.235, 0.25, 0.0, -0.017),
            (0.177, 0.192, 0.215, 0.0, -0.012),
            (0.184, 0.114, 0.12),
        ],
        mid,
        48,
        sub=3,
    )
    g.lathe(
        O,
        [(0.004, 0.212, 0.217), (0.012, 0.218, 0.22), (0.057, 0.219, 0.223), (0.066, 0.22, 0.223)],
        band,
        48,
        2,
    )
    for z, w, h, r, c in [
        (0.013, 0.217, 0.221, 0.004, pal["trim"]),
        (0.068, 0.222, 0.226, 0.0057, pal["gold"]),
        (0.16, 0.25, 0.269, 0.0055, pal["trim"]),
    ]:
        g.hoop((0, -0.012 if z > 0.15 else 0, z), (w, h), r, c, 56)
    arc = []
    for i in range(41):
        t = -1.0 + i / 20.0
        arc.append(v(0.209 * t, -0.103 - 0.191 * (1.0 - t * t) ** 0.58, -0.032 + 0.043 * t * t))
    pts = []
    for i in range(5):
        f = i / 4.0
        pts.extend(q.lerp(v(q.x * 0.91, -0.021, 0.026), f) + Z * 0.008 * sin(pi * f) for q in arc)
    g.add(pts, net(41, 5, False), brim)
    g.tube(arc, 0.008, brim, 10)
    g.tube([q - Z * 0.003 - Y * 0.006 for q in arc], 0.0035, pal["trim"], 7)
    for sign in (-1, 1):
        g.ball((sign * 0.174, -0.148, 0.041), 0.0146, pal["gold"], 13)
    g.tube(
        [(0.225 * sin(t), -0.23 * cos(t), 0.031 + 0.013 * t * t) for t in np.linspace(-0.87, 0.87, 32)],
        0.009,
        pal["trim"],
        10,
    )
    p = v(0, -0.263, 0.119)
    g.star(p, 0.048, 0.46, pal["gold"], 8, 0.39)
    g.ball(p - Y * 0.014, 0.013, pal["trim"], 15)
    g.mesh("Uniform cap with a North Star", a)


def make_head(parent, m):
    head = empty("Painted head", (0, -0.062, 1.807), parent)
    g = Geo()
    skin = m["skin"]
    rng = random.Random(30331)
    g.lathe(
        O,
        [
            (-0.209, 0.049, 0.066),
            (-0.197, 0.116, 0.133),
            (-0.17, 0.156, 0.158),
            (-0.119, 0.194, 0.185),
            (-0.062, 0.222, 0.207),
            (0.025, 0.217, 0.203),
            (0.08, 0.208, 0.19),
            (0.14, 0.183, 0.175),
            (0.19, 0.117, 0.123),
            (0.21, 0.041, 0.046),
        ],
        skin,
        52,
        sub=4,
    )
    g.ball((0.0, -0.193, 0.013), (0.044, 0.036, 0.074), skin, 28)
    g.ball((0.0, -0.228, -0.018), (0.061, 0.059, 0.046), m["flush"], 32)
    for j in range(2):
        s = 2 * j - 1
        g.ball((s * 0.214, -0.026, -0.029), (0.047, 0.037, 0.063), skin, 21, r=ry(s * 0.19))
        g.ball((s * 0.230, -0.051, -0.028), (0.024, 0.018, 0.04), m["flush"], 18)
        g.ball((s * 0.22, -0.061, -0.043), (0.016, 0.016, 0.028), skin, 14)
        g.ball((s * 0.125, -0.155, -0.043), (0.079, 0.051, 0.058), skin, 25, r=rz(s * 0.65))
        g.ball((s * 0.142, -0.174, -0.039), (0.047, 0.031, 0.035), m["flush"], 22, r=rz(s * 0.72))
        for k in range(7):
            x = rng.uniform(0.106, 0.163)
            g.ball((s * x, -0.2 + 0.72 * (x - 0.134), rng.uniform(-0.063, -0.029)), 0.0035, "ab4d33", 8)
        for k in range(4):
            q = v(s * (0.06 + 0.031 * k), -0.207 + 0.022 * k, -0.086 - 0.012 * k)
            g.ball(q, (0.041, 0.031, 0.026), m["beard"], 14)
    # A mass of spun wool under the individually curled sideburns.
    g.ball((0, 0.101, 0.058), (0.227, 0.16, 0.196), m["hair"], 25)
    g.ball((0, -0.031, -0.131), (0.204, 0.184, 0.116), m["beard"], 26, lump=0.062)
    for i in range(16):
        t = i / 15.0
        a = t * 3.98 - 1.99
        d = v(sin(a), cos(a), 0)
        for k in range(3):
            z = 0.109 - k * 0.069 + 0.012 * rng.uniform(-1, 1) + 0.063 * abs(sin(a)) ** 8
            q = d * (0.203 + 0.024 * cos(a)) + Z * z
            curls(g, q, rng.uniform(0.036, 0.058), d, i * 53 + k, m["hair"], m["beard"])
    for j in range(46):
        a = rng.uniform(-1.42, 1.42)
        d = v(sin(a), -cos(a), -0.131)
        z = -0.145 + 0.093 * abs(sin(a)) ** 3 + rng.uniform(-0.031, 0.028)
        if abs(a) < 0.45:
            z -= 0.038
        p = d * (0.193 + 0.012 * cos(a)) + Z * (z + 0.023)
        curls(
            g,
            p,
            rng.uniform(0.021, 0.043),
            d,
            j * 386,
            rng.choice([m["hair"], m["beard"], m["beard"]]),
            m["tip"],
        )
    g.mesh("Carved wood, curls and sideburns", head)
    g = Geo()
    for s in [-1, 1]:
        ctr = v(0.019 * s, -0.232, -0.059)
        path = [
            ctr,
            v(0.056 * s, -0.239, -0.059),
            v(0.1 * s, -0.218, -0.08),
            v(0.135 * s, -0.193, -0.064),
            v(0.153 * s, -0.18, -0.043),
        ]
        g.tube(
            path,
            lambda t: (0.026 * (1 - t**2.3) + 0.001, 0.028 * (1 - t**2.3) + 0.001),
            m["beard"],
            13,
            sub=5,
        )
        for j in range(13):
            off = Z * (0.019 * sin(tau * j / 13)) - Y * (0.021 * cos(tau * j / 13))
            g.tube(
                [q + off * (1.0 - i * 0.205) + Z * sin(j + i) * 0.003 for i, q in enumerate(path)],
                lambda t: 0.0038 * (1 - t * 0.89),
                m["tip"] if j % 4 == 0 else m["hair"],
                6,
                sub=3,
            )
    tash = g.mesh("A curled moustache", head)
    eyes = []
    brows = []
    for s in [-1, 1]:
        center = empty("Glass eye", (0.084 * s, -0.192, 0.034), head, rz(s * 0.32))
        g = Geo()
        g.ball(O, (0.032, 0.018, 0.035), color("Bone glass", "ffe0b7", 0.28, coat=0.21), 21)
        g.ball((0.004, -0.013, 0), (0.024, 0.014, 0.028), color("Iris", "362022", 0.25, coat=0.39), 22)
        g.ball(
            (0.006, -0.019, 0.002),
            (0.017, 0.012, 0.023),
            color("Jet pupil", "0d0b12", 0.22, coat=0.58),
            24,
        )
        g.ball((-0.002, -0.031, 0.01), 0.0055, glow("ffedc3", 1.8), 10)
        g.tube(
            [
                (-0.032, -0.004, 0.002),
                (-0.02, -0.011, 0.026),
                (0, -0.011, 0.033),
                (0.02, -0.011, 0.026),
                (0.032, -0.004, 0.001),
            ],
            0.0047,
            m["dark"],
            8,
            sub=3,
        )
        g.mesh("Eye and lashes", center)
        eyes.append(center)
        g = Geo()
        for j in range(5):
            path = [
                v(s * x, -0.011 + 0.0005 * j, z + 0.003 * j)
                for x, z in [
                    (-0.039, -0.003),
                    (-0.02, 0.007),
                    (0.009, 0.012),
                    (0.036, 0.0),
                    (0.048, -0.009),
                ]
            ]
            g.tube(
                path, lambda t: 0.0071 * (1.0 - 0.66 * t), m["beard"] if j == 4 else m["hair"], 8, sub=3
            )
        brows.append(g.mesh("Wool eyebrow", head, (s * 0.092, -0.177, 0.084), rz(s * 0.39)))
    g = Geo()
    for i, (height, width, depth, z, mat) in enumerate(
        [
            (0.041, 0.072, 0.016, 0.00, color("Smile interior", "3a0d18", 0.88)),
            (0.013, 0.059, 0.004, 0.017, "ffe0af"),
            (0.009, 0.039, 0.004, -0.024, "bb4843"),
        ]
    ):
        g.tube(
            [
                v(x * width, 0.018 * x * x - 0.016 * int(i > 0), z + 0.026 * x * x)
                for x in np.linspace(-1, 1, 25)
            ],
            lambda t: (depth * max(0.05, sin(pi * t) ** 0.44), height * max(0.05, sin(pi * t) ** 0.67)),
            mat,
            12,
            normal=Y,
        )
    mouth = g.mesh("Voice", head, (0, -0.221, -0.104))
    conductor_hat(head, m)
    return head, tash, eyes, brows, mouth


def uniform(parent, m):
    g = Geo()
    for s in (-1, 1):
        g.lathe(
            (s * 0.143, 0, 0),
            [(0.11, 0.093, 0.119), (0.52, 0.114, 0.131), (0.94, 0.148, 0.16)],
            m["facing"],
            18,
            3,
        )
    g.lathe(
        O,
        [
            (0.624, 0.366, 0.272),
            (0.65, 0.377, 0.289),
            (0.99, 0.345, 0.275),
            (1.185, 0.336, 0.266),
            (1.341, 0.32, 0.242),
            (1.424, 0.319, 0.229),
            (1.487, 0.302, 0.206),
            (1.529, 0.233, 0.161),
            (1.572, 0.19, 0.159),
        ],
        m["tunic"],
        42,
        4,
    )
    g.lathe(O, [(1.44, 0.244, 0.2), (1.49, 0.264, 0.217), (1.584, 0.217, 0.206)], m["facing"], 37, 3)
    g.tube(
        [(0.028, -0.288, 0.63), (0.028, -0.283, 1.06), (0.029, -0.261, 1.273), (0.028, -0.208, 1.476)],
        0.008,
        m["facing"],
        9,
        sub=4,
    )
    for s in (-1, 1):
        for z, y in [(0.826, 0.28), (0.986, 0.276), (1.142, 0.271), (1.299, 0.248), (1.442, 0.212)]:
            p = v(s * 0.099, -y, z)
            g.ball(p, (0.028, 0.018, 0.028), m["trim"], 18)
            g.hoop(p - Y * 0.012, 0.021, 0.0026, m["gold"], 20, 6, rx(pi / 2))
            g.star(p - Y * 0.017, 0.014, 0.51, m["gold"], 6, 0.2)
        g.box(
            (s * 0.265, -0.208, 0.846),
            (0.142, 0.04, 0.075),
            m["facing"],
            0.012,
            r=rz(s * 0.82) @ ry(-s * 0.41),
        )
    paths = [
        v(*p)
        for p in [
            (0.248, -0.086, 1.509),
            (0.181, -0.193, 1.415),
            (0.116, -0.253, 1.334),
            (0.0, -0.295, 1.185),
            (-0.131, -0.268, 1.036),
            (-0.24, -0.227, 0.872),
            (-0.339, -0.117, 0.775),
        ]
    ]
    g.tube(paths, (0.042, 0.013), m["strap"], 12, sub=5, normal=v(0.8, 0, -0.6))
    for s in (-1, 1):
        g.tube([p + v(0.026 * s, -0.012, -0.019 * s) for p in paths], 0.0019, m["tan"], 5, sub=4)
    p = v(-0.049, -0.305, 1.129)
    g.box(p, (0.093, 0.022, 0.065), m["gold"], 0.008, r=ry(-0.625))
    g.box(p - Y * 0.006, (0.073, 0.023, 0.043), m["strap"], 0.007, r=ry(-0.625))
    for j in range(3):
        a = ry(-0.116 + 0.084 * j) @ rx(0.122 - 0.088 * j)
        base = v(0, -0.06, 1.491 + j * 0.049)
        col = m["red"] if j != 1 else m["wine"]
        g.hoop(base, (0.216 + 0.013 * sin(j), 0.184), 0.046, col, 65, 14, a)
        for i in range(108):
            th = i * tau / 108
            q = base + a @ v((0.216 + 0.013 * sin(j)) * cos(th), 0.184 * sin(th), 0)
            d = a @ v(cos(th), sin(th), 0)
            g.tube(
                [q + d * (0.043 * cos(k)) + Z * 0.043 * sin(k) for k in np.linspace(-1.1, 1.1, 6)],
                0.0053,
                m["tan"] if i % 9 == 0 else col,
                6,
            )
    for j in range(4):
        z = 1.456 + j * 0.056
        g.hoop((0, -0.06, z), (0.239, 0.221), 0.004, m["tan"] if j == 0 else m["red"], 39, 6, rx(0.06))
    ends = [
        v(-0.127, -0.256, 1.549),
        v(-0.167, -0.26, 1.466),
        v(-0.173, -0.238, 1.365),
        v(-0.193, -0.249, 1.174),
    ]
    g.tube(ends, (0.068, 0.026), m["red"], 18, sub=4, normal=X)
    for i in range(13):
        p = ends[-1] + X * ((i - 6.0) * 0.0095)
        g.tube(
            [
                p,
                p + v(-0.01, -0.012, -0.044),
                p + v(0.005 * sin(i * 4.2), -0.02, -0.061 - 0.013 * cos(i)),
            ],
            0.0057,
            m["red"] if i % 4 else m["tan"],
            6,
        )
        g.tube(
            [q + X * (i - 6) * 0.009 - Y * 0.023 for q in ends],
            0.003,
            m["red"] if i % 6 else m["tan"],
            6,
            sub=4,
        )
    for q in cat(ends, 4)[2::3]:
        g.tube(
            [q + X * (j * 0.012) - Y * (0.033 - 0.00056 * j * j) for j in range(-5, 6)],
            0.006,
            m["wine"],
            7,
        )
    g.mesh("Piped overcoat and woven scarf", parent)


def sleeves(parent, m, side):
    limbs = []
    for j in range(2):
        g = Geo()
        if j == 0:
            g.lathe(
                O,
                [
                    (-0.25, 0.027),
                    (-0.168, 0.084),
                    (0.045, 0.126),
                    (0.32, 0.121),
                    (0.72, 0.109),
                    (0.81, 0.113),
                    (0.888, 0.097),
                    (0.946, 0.114),
                    (1.03, 0.109),
                    (1.15, 0.064),
                    (1.21, 0.032),
                ],
                m["tunic"],
                23,
                sub=3,
            )
        else:
            g.lathe(
                O,
                [
                    (-0.18, 0.038),
                    (-0.1, 0.087),
                    (0.017, 0.104),
                    (0.16, 0.113),
                    (0.22, 0.101),
                    (0.314, 0.109),
                    (0.774, 0.098),
                    (0.832, 0.103),
                    (0.986, 0.094),
                ],
                m["tunic"],
                24,
                sub=3,
            )
            g.lathe(
                O, [(0.71, 0.105), (0.741, 0.111), (0.996, 0.104), (1.0, 0.099)], m["facing"], 27, sub=2
            )
            for z, r in [(0.77, 0.109), (0.826, 0.108), (0.977, 0.104)]:
                g.hoop((0, 0, z), r, 0.005, m["trim"], 31)
        limbs.append(g.mesh("Tailored sleeve", parent))
    return limbs


def hands(parent, m):
    g = Geo()
    brown = m["glove"]
    g.ball((0.009, -0.021, 0.049), (0.081, 0.047, 0.084), brown, 21)
    for i in range(4):
        x = -0.051 + i * 0.037
        h = [0.206, 0.225, 0.201, 0.175][i]
        g.tube(
            [
                (x, -0.014, 0.088),
                (x + 0.004, -0.021, 0.142),
                (x - 0.009, -0.039, h - 0.02),
                (x - 0.014, -0.042, h),
            ],
            lambda t: 0.023 - 0.004 * t,
            brown,
            12,
            sub=4,
        )
        g.ball((x - 0.014, -0.042, h), 0.019, brown, 13)
    g.tube(
        [(-0.026, 0, 0.007), (-0.057, -0.047, 0.049), (-0.106, -0.047, 0.07), (-0.11, -0.058, 0.096)],
        lambda t: 0.043 - 0.019 * t,
        brown,
        13,
        sub=3,
    )
    g.ball((-0.11, -0.058, 0.096), 0.024, brown, 13)
    g.tube(
        [(-0.065, -0.044, 0.017), (0.017, -0.069, 0.017), (0.074, -0.039, 0.017)],
        0.0041,
        m["tan"],
        7,
        sub=4,
    )
    waving = g.mesh("Glove at the mouth", parent)
    g = Geo()
    g.ball((0, 0.01, 0), (0.081, 0.061, 0.071), brown, 21)
    for j in range(4):
        x = (j - 1.5) * 0.0327
        g.tube(
            [
                (x, 0.013, 0.016),
                (x, -0.032, 0.028),
                (x, -0.063, 0.001),
                (x, -0.049, -0.041),
                (x, -0.016, -0.054),
            ],
            0.021,
            brown,
            10,
            sub=3,
        )
    g.tube(
        [(0.047, 0, 0.017), (0.073, -0.049, 0.01), (0.047, -0.069, -0.018), (0.017, -0.077, -0.022)],
        lambda t: 0.034 - t * 0.013,
        brown,
        11,
        sub=3,
    )
    holding = g.mesh("Glove on handle", parent)
    return waving, holding


def lantern(parent, m):
    g = Geo()
    b = m["trim"]
    dark = brass("6a3720")
    light = glow("ffc774", 6.54)
    g.tube(
        [
            (-0.086, 0, -0.166),
            (-0.086, 0, -0.039),
            (-0.056, 0, -0.013),
            (0, 0, -0.013),
            (0.056, 0, -0.013),
            (0.086, 0, -0.039),
            (0.086, 0, -0.166),
        ],
        0.0076,
        b,
        8,
        sub=4,
    )
    g.lathe(O, [(-0.348, 0.09), (-0.323, 0.088), (-0.311, 0.064), (-0.291, 0.068)], b, 24, sub=3)
    g.hoop((0, 0, -0.341), 0.09, 0.008, dark)
    g.lathe(
        O,
        [
            (-0.173, 0.082),
            (-0.156, 0.084),
            (-0.137, 0.059),
            (-0.127, 0.061),
            (-0.116, 0.035),
            (-0.098, 0.039),
            (-0.095, 0.018),
        ],
        b,
        24,
        sub=2,
    )
    for z, r in [(-0.174, 0.082), (-0.295, 0.074), (-0.143, 0.064), (-0.115, 0.041)]:
        g.hoop((0, 0, z), r, 0.007, dark)
    g.lathe(
        (0, 0, -0.237),
        [(-0.067, 0.058), (-0.049, 0.07), (0.043, 0.054), (0.067, 0.059)],
        light,
        23,
        sub=3,
    )
    for s in [-1, 1]:
        g.rod((s * 0.068, 0, -0.309), (s * 0.081, 0, -0.161), 0.012, dark, 9)
        g.tube(
            [
                (s * 0.074, 0, -0.31),
                (s * 0.056, -0.048, -0.285),
                (0, -0.069, -0.237),
                (-s * 0.048, -0.051, -0.195),
                (-s * 0.083, 0, -0.168),
            ],
            0.0045,
            b,
            7,
            sub=3,
        )
    g.mesh("Brass storm lantern", parent)
    lamp("Amber flame", (0.062, -0.074, -0.192), 2.13, 0.1, "ffa23d", parent=parent)


def sleeve_pose(limbs, shoulder, elbow, wrist):
    for o, a, b in zip(limbs, [shoulder, elbow], [elbow, wrist]):
        o.location = a
        o.scale.z = (b - a).length
        o.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()


def envelope(t):
    outs = []
    for at, e in [
        (4.055, [0, 6, 9, 8, 7, 3, 7, 9, 7, 4, 2, 2, 1]),
        (5.827, [5, 9, 8, 7, 3, 6, 8, 7, 3, 3, 4, 5, 6, 5, 2, 1, 6, 7, 3, 1, 0]),
    ]:
        outs.append(
            float(np.interp((t - at) * 12, [i - 1 for i in range(len(e) + 2)], [0] + e + [0])) / 9.0
        )
    return max(outs)


def pose_rig():
    m = palette()
    base = empty("Porter")
    uniform(base, m)
    head, lip, eyes, brows, mouth = make_head(base, m)
    far = sleeves(base, m, 1)
    near = sleeves(base, m, -1)
    palm, hand = hands(base, m)
    kerosene = empty("Swing", parent=base)
    lantern(kerosene, m)

    def pose(t):
        arriving = clamp((t - 0.85) / 2.17)
        leaving = clamp((t - 7.88) / 2.14)
        still = ease(2.61, 3.145, t) * (1.0 - ease(7.83, 8.43, t))
        moving = 1 - still
        step = t * 1.601 - 1.516 if t < 6 else (t - 8.36) * 1.695
        bell = sin(step * pi) * moving
        x = -0.818 - 2.06 * (1 - arriving) ** 1.21 + 3.28 * leaving**1.33
        y = 2.959 + 0.128 * (1 - arriving) - 0.397 * leaving
        lift = ease(3.155, 3.91, t) * (1.0 - ease(7.24, 7.92, t))
        look = ease(7.23, 7.82, t) * (1.0 - ease(7.954, 8.465, t))
        lift_lamp = ease(2.545, 3.766, t) * (1.0 - ease(7.89, 8.65, t))
        weight = sin(t * 2.86)
        base.location = (
            x + 0.021 * bell + 0.012 * weight * still,
            y + 0.035 * bell,
            0.007 * weight - moving * 0.025 * cos(tau * step),
        )
        base.rotation_euler = (
            0.008 * cos(t * 2.1) + 0.011 * lift,
            0.009 * bell,
            0.58 + 0.46 * moving + 0.06 * sin(4 * t) - 0.21 * look,
        )
        amp = envelope(t)
        nod = 0.185 * bump(t, 7.86, 0.131)
        head.rotation_euler = (
            -0.037 - 0.07 * moving - 0.134 * lift - 0.065 * amp + nod + 0.024 * sin(t * 6.0),
            0.027 * cos(t * 3.0) - 0.095 * look,
            0.307 + 0.384 * lift + 0.093 * sin(t * 2.2) - 0.385 * look + 0.063 * bell,
        )
        head.location.y = -0.064 - 0.011 * lift - 0.022 * nod
        mouth.scale = (1.0 - 0.291 * amp, 1.0, 0.472 + amp * 0.772)
        mouth.location.z = -0.102 - 0.018 * amp
        lip.location.z = 0.008 * amp
        for i, eye in enumerate(eyes):
            blink = max(bump(t, at, 0.055) for at in [2.404, 3.533, 5.345, 7.731, 8.634, 9.261])
            eye.scale.z = max(0.039, 1.0 - blink - 0.188 * amp)
            brows[i].location.z = (
                0.081 + 0.015 * amp + 0.008 * sin(2 * t + i) + 0.013 * lift + 0.014 * look * (1 - i)
            )
        wrist = v(
            -0.313 - 0.092 * lift_lamp,
            -0.267 - 0.051 * lift_lamp + 0.079 * bell,
            1.168 + 0.352 * lift_lamp + 0.02 * cos(t * 3.03) + 0.031 * bell,
        )
        shoulder = v(-0.248, 0, 1.44)
        elbow = v(-0.393, -0.081 + 0.093 * bell, 1.156 + 0.092 * lift_lamp)
        sleeve_pose(near, shoulder, elbow, wrist)
        hand.location = wrist - Y * 0.062
        hand.rotation_euler = (0.125, 0, -0.369)
        kerosene.location = hand.location
        kerosene.rotation_euler = (
            0.053 + 0.214 * bell + 0.095 * sin(5.0 * t),
            -0.079
            + 0.153 * sin(pi * step + 0.77) * moving
            + 0.163 * sin((t - 2.89) * 7.0) * bump(t, 3.12, 0.663),
            -0.41 - 0.34 * bell,
        )
        wrist = v(0.339, -0.154 - 0.091 * bell, 0.922 + 0.021 * bell).lerp(
            v(0.352, -0.247, 1.619 + 0.014 * amp + 0.009 * sin(4 * t)), lift
        )
        shoulder = v(0.254, 0, 1.432)
        elbow = v(0.357 + 0.142 * lift, -0.102 - 0.115 * lift - 0.041 * bell, 1.165 + 0.181 * lift)
        if 0 < lift < 1:
            wrist += v(0.093, -0.353, 0.065) * sin(pi * lift)
        sleeve_pose(far, shoulder, elbow, wrist)
        palm.location = wrist
        palm.rotation_euler = (0.146 + 2.72 * (1.0 - lift), -0.21 * lift, -0.31 * lift + 0.17)
        bpy.context.view_layer.update()
        breath = head.matrix_world @ v(0.0, -0.247, -0.109)
        flame = kerosene.matrix_world @ v(0, 0, -0.233)
        return [list(breath), list(flame), amp]

    return pose


def warm():
    base_light("a5bdfd", 0.62)
    lamp("Waiting room key", (0.54, 0.714, 2.793), 96.0, 1.34, "ffbc79", "AREA", at=(-0.74, 2.6, 1.7))
    lamp("Train window", (-2.85, 0.522, 1.561), 29.0, 1.86, "ffe2c4", "AREA", at=(-0.71, 2.4, 1.8))
    lamp("Platform edge", (-3.43, 4.21, 3.69), 236.0, 1.36, "ffbf79", "AREA", at=(-0.761, 2.6, 1.98))
    lamp("Blue top", (0.74, 3.88, 4.43), 96.0, 1.75, "9fcdff", "AREA", at=(-0.761, 2.6, 1.98))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("steps", type=int, nargs="*")
    a.add_argument("--all", action="store_true")
    a.add_argument("--width", type=int, default=1280)
    a.add_argument("-s", type=int, default=24)
    opts = a.parse_args()
    sc, cam = setup(opts.width, opts.s, alpha=True)
    warm()
    pose = pose_rig()
    focus = {}
    for step in range(9, 122) if opts.all else opts.steps:
        focus[step] = pose(step / 12.0)
        file = Path("stage" if opts.all else "check") / f"C{step:03d}.exr"
        if not (opts.all and file.exists()):
            save(file)
    if opts.all:
        Path("cache/lamp.json").write_text(json.dumps(focus))
