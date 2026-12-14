"""The painted station, platform clock, enamel nameboard, baggage and lamplight."""

from village import *
from woods import spruce
from town import fence, rowan


def garland(g, a, b, dip, seed, count=2, rad=0.108):
    a = Vector(a)
    b = Vector(b)
    length = (b - a).length
    rng = random.Random(seed)
    u = rng.uniform
    leaves = needles()
    wire = brass("704220")
    fairy = lights()

    def point(t):
        return a.lerp(b, t) - Z * dip * abs(sin(count * pi * t)) + Y * 0.022 * sin(19 * t)

    n = int(length * 22.0)
    g.tube([point(t / n) for t in range(n + 1)], rad * 0.76, leaves[0], 8)
    pts = []
    for i in range(n + 1):
        f = i / n
        q = point(f)
        for j in range(4):
            d = v(u(-0.58, 1.14), u(-0.96, 0.34), u(-1.4, 1.18))
            g.rod(q, q + rad * 1.39 * d, rad * 0.49, rng.choice(leaves), 6, rad * 0.024)
        if i % 5 == 0:
            g.ball(q + Z * 0.92 * rad, (0.103, 0.074, 0.071), snow(), 8, lump=0.27, seed=i)
        p = q + v(0.0, -1.23, 1.12 * sin(f * length * 7.0)) * rad
        pts.append(p)
        if i % 3 == 0:
            g.ball(p - Y * 0.026, u(0.021, 0.036), rng.choice(fairy), 8)
        if i % 11 == 2:
            g.ball(q + v(0, -1.11, -1.33) * rad, 0.064, rng.choice([brass("edac43"), brass("ba3529")]), 9)
    g.tube(pts, 0.008, wire, 5)


def light_standard(g, pos, tall=True):
    p = Vector(pos)
    iron = brass("363233")
    glass = glow("ffac3e", 4.36)
    gold = brass("d69742")
    if tall:
        g.lathe(
            p,
            [
                (-0.062, 0.198),
                (0.132, 0.186),
                (0.166, 0.15),
                (0.211, 0.133),
                (0.306, 0.117),
                (0.338, 0.135),
                (0.376, 0.144),
                (0.409, 0.102),
                (0.58, 0.099),
                (0.62, 0.073),
                (2.52, 0.043),
                (2.56, 0.072),
                (2.622, 0.038),
                (2.674, 0.119),
            ],
            iron,
            20,
        )
        for h, r in [(0.207, 0.142), (0.391, 0.145), (0.681, 0.094), (2.34, 0.062), (2.594, 0.079)]:
            g.hoop(p + Z * h, r, 0.015, gold)
        for i in range(4):
            tang = rz(i * pi / 2) @ X
            q = p + Z * 2.37
            g.tube(
                [
                    q,
                    q + tang * 0.128 + Z * 0.175,
                    q + tang * 0.101 + Z * 0.217,
                    q + tang * 0.069 + Z * 0.185,
                ],
                0.018,
                iron,
                7,
                sub=3,
            )
        g.ball(p, (0.295, 0.25, 0.152), snow(), 12, lump=0.27)
        p += Z * 2.65
    else:
        g.box(p + Y * 0.414, (0.134, 0.17, 0.45), iron, 0.018)
        g.tube(
            [p + Y * 0.419 - Z * 0.114, p + Y * 0.251 - Z * 0.126, p - Z * 0.11, p], 0.026, iron, 8, sub=4
        )
    g.lathe(p, [(0, 0.095), (0.026, 0.166), (0.066, 0.179), (0.087, 0.15)], iron, 6)
    g.rod(p + Z * 0.079, p + Z * 0.481, 0.128, glass, 6, 0.208)
    for i in range(6):
        d = rz(i * tau / 6) @ X
        g.rod(p + d * 0.143 + Z * 0.081, p + d * 0.232 + Z * 0.477, 0.022, iron, 6, 0.026)
        g.ball(p + d * 0.156 + Z * 0.079, 0.03, gold, 8)
    g.lathe(
        p,
        [
            (0.459, 0.221),
            (0.474, 0.266),
            (0.511, 0.269),
            (0.538, 0.203),
            (0.577, 0.18),
            (0.612, 0.083),
            (0.688, 0.057),
        ],
        iron,
        12,
    )
    g.hoop(p + Z * 0.489, 0.264, 0.012, gold)
    g.ball(p + Z * 0.596, (0.248, 0.241, 0.101), snow(), 14, lump=0.28)
    g.ball(p + Z * 0.719, 0.065, gold, 11)
    g.ball(p + Z * 0.761, (0.065, 0.069, 0.052), snow(), 10, lump=0.18)
    lamp("Gaslight", p - Y * 0.25 + Z * 0.261, 61 if tall else 48, 0.277, "ffae57")
    lamp("Spill onto the snow", p - Z * 0.82, 94 if tall else 40, 0.926, "ffb060")


def dial(g, p, R):
    c = Vector(p)
    dark = brass("3f2e29")
    gold = brass("f2bf72")
    g.rod(c, c - Y * 0.213, R, dark, 48)
    g.rod(c - Y * 0.181, c - Y * 0.237, 0.882 * R, glow("ffda89", 1.51), 48)
    g.hoop(c - Y * 0.235, R * 0.925, 0.028, gold, 46, 8, rx(pi / 2))
    for i in range(60):
        d = v(sin(i * pi / 30), 0, cos(i * pi / 30))
        a = c - Y * 0.246
        g.rod(
            a + d * R * 0.785,
            a + d * R * (0.59 if i % 5 == 0 else 0.713),
            0.015 if i % 5 == 0 else 0.006,
            dark,
            6,
        )
    for theta, l in [(2.094, 0.59), (-0.17, 0.79)]:
        g.rod(a, a + v(sin(theta), 0, cos(theta)) * R * l, 0.021, dark, 8)
    g.ball(a, 0.048, gold, 13)


def enamel(g, x, y):
    p = v(x, y, 2.06)
    green = wood("113932")
    gold = brass("e6b45d")
    cream = color("Sign paint", "ffe1ae", 0.48, emit="ffd186", glow=0.37)
    w = 3.42
    h = 0.726
    for sign in [-1, 1]:
        q = p + X * (w * 0.535 * sign)
        g.box(q - Z * 0.883, (0.166, 0.154, 2.384), green, 0.017)
        g.box(q + Z * 0.333, (0.208, 0.223, 0.064), gold, 0.012)
        g.ball(q + Z * 0.457, 0.095, gold, 13)
        g.ball(q + Z * 0.512, (0.104, 0.103, 0.069), snow(), 9, lump=0.2)
        for k in [-1, 1]:
            g.rod(q + Z * 0.202 * k, q + Z * 0.202 * k - X * 0.18 * sign, 0.038, gold, 8)
    g.box(p, (w, 0.116, h), green, 0.04, n=2)
    for sign in [-1, 1]:
        g.box(p + v(0, -0.068, sign * 0.414 * h), (0.962 * w, 0.033, 0.022), cream, 0.005)
        g.box(p + v(sign * 0.476 * w, -0.068, 0), (0.024, 0.03, 0.844 * h), cream, 0.004)
        g.star(p + v(sign * 1.423, -0.084, 0), 0.107, 0.41, gold, 8)
    crown(g, p - X * w * 0.5 + Z * 0.364, p + X * w * 0.5 + Z * 0.364, 0.126, 342, rough=0.8)
    font = bpy.data.curves.new("Enamel lettering", "FONT")
    font.body = "MO I RANA"
    font.size = 0.452
    font.space_character = 1.15
    font.align_x = "CENTER"
    font.align_y = "CENTER"
    font.extrude = 0.008
    font.bevel_depth = 0.0026
    font.materials.append(cream)
    ob = add_obj("Mo i Rana", font)
    ob.rotation_euler = (pi / 2, 0, 0)
    ob.location = p - Y * 0.086
    lamp("Sign light", p + v(0, -1.19, 0.62), 57, 0.75, "ffb361", "AREA", at=p)
    garland(g, p + v(-1.75, 0, -0.387), p + v(1.75, 0, -0.387), 0.283, 722)


def bench(g, pos):
    q = Vector(pos)
    iron = brass("343239")
    for j in range(5):
        p = q + v(0, 0.232 + j * 0.023, 0.53 + j * 0.117)
        g.box(p, (1.88, 0.06, 0.094), wood(["91512a", "a7663a"][j % 2]), 0.016, r=rx(-0.176))
        if j == 4:
            crown(g, p - X * 0.943 + Z * 0.055, p + X * 0.944 + Z * 0.055, 0.091)
        g.box(q + v(0, -0.204 + j * 0.105, 0.412), (1.93, 0.092, 0.071), wood("9b602f"), 0.012)
    crown(g, q + v(-0.93, -0.16, 0.465), q + v(0.92, -0.16, 0.465), 0.151, 98, 0.267)
    for k in [-1, 1]:
        p = q + X * (k * 0.816)
        for d in [-1, 1]:
            g.tube(
                [
                    p + v(0, d * 0.249, 0.029),
                    p + v(0, d * 0.197, 0.17),
                    p + v(0, d * 0.213, 0.393),
                    p + v(0, 0, 0.422),
                ],
                0.034,
                iron,
                8,
                sub=4,
            )
        g.rod(p + v(0, 0.303, 0.404), p + v(0, 0.394, 1.0), 0.036, iron, 8)
        g.tube(
            [
                p + v(0, 0.32, 0.677),
                p + v(0, -0.195, 0.685),
                p + v(0, -0.21, 0.466),
                p + v(0, -0.107, 0.457),
                p + v(0, -0.143, 0.563),
            ],
            0.028,
            iron,
            8,
            sub=4,
        )


def parcels(g, c):
    c = Vector(c)
    gold = brass("cd924b")
    iron = brass("312729")
    leather = wood("7e3c20")
    g.box(c + Z * 0.289, (1.55, 0.711, 0.12), leather, 0.025)
    g.box(c + Z * 0.294, (1.57, 0.743, 0.045), gold, 0.015)
    for i in [-1, 1]:
        for j in [-1, 1]:
            q = c + v(0.502 * i, 0.304 * j, 0.144)
            g.rod(q - Y * 0.041, q + Y * 0.041, 0.155, iron, 13)
            g.hoop(q - Y * 0.048, 0.12, 0.017, gold, 16, 5, rx(pi / 2))
            g.ball(q - Y * 0.066, 0.041, gold, 9)
        g.tube(
            [c + v(0.735, 0.29 * i, 0.297), c + v(0.76, 0.29 * i, 1.117), c + v(0.89, 0.29 * i, 1.32)],
            0.031,
            gold,
            8,
            sub=3,
        )
    g.rod(c + v(0.89, -0.293, 1.32), c + v(0.89, 0.293, 1.32), 0.044, iron, 9)
    for i, (x, z, w, h, col) in enumerate(
        [
            (-0.259, 0.535, 0.935, 0.339, "63331f"),
            (-0.315, 0.864, 0.837, 0.305, "472220"),
            (-0.402, 1.19, 0.456, 0.322, "c48f5d"),
            (0.455, 0.509, 0.474, 0.285, "d9ac6f"),
            (0.392, 0.847, 0.433, 0.376, "b33a23"),
            (0.352, 1.164, 0.304, 0.244, "eac394"),
        ]
    ):
        p = c + v(x, 0, z)
        d = w * 0.687
        g.box(p, (w, d, h), wood(col), 0.034, n=2)
        if i < 2:
            for k in [-1, 1]:
                g.box(p + X * w * 0.323 * k, (0.05, d + 0.03, h + 0.017), wood("ad6839"), 0.01)
                g.box(p + X * w * 0.323 * k - Y * (d * 0.5 + 0.023), (0.067, 0.027, 0.067), gold, 0.008)
            g.box(p - Z * 0.011, (w + 0.005, d + 0.019, 0.018), iron)
            g.box(p - Y * (d * 0.5 + 0.03), (0.133, 0.034, 0.087), gold, 0.008)
        else:
            ribbon = felt("9f1926" if i != 4 else "f4b85d")
            g.box(p, (0.04, d + 0.01, h + 0.013), ribbon, 0.004)
            g.box(p, (w + 0.01, d + 0.012, 0.034), ribbon, 0.006)
            for k in [-1, 1]:
                g.hoop(
                    p + v(0.046 * k, 0, h * 0.5 + 0.026),
                    (0.063, 0.031),
                    0.013,
                    ribbon,
                    13,
                    6,
                    ry(-k * 0.399) @ rx(pi / 2),
                )


def snowman(g, p):
    p = Vector(p)
    black = brass("241925")
    red = felt("ad1725")
    for j, (z, r) in enumerate([(0.35, 0.412), (0.872, 0.314), (1.305, 0.247)]):
        q = p + Z * z
        g.ball(q, (r, r * 0.908, r * 0.978), snow(), 17, lump=0.084, seed=j * 194)
    for s in [-1, 1]:
        g.ball(q + v(s * 0.083, -0.214, 0.054), (0.024, 0.024, 0.034), black, 10)
        a = p + v(0.237 * s, 0, 0.934)
        b = a + v(0.372 * s, 0, 0.158 + 0.173 * s)
        g.rod(a, b, 0.026, wood("644238"), 6, 0.018)
        g.rod(b, b + v(0.077 * s, 0, 0.162), 0.016, wood("644238"), 6, 0.008)
        g.rod(b, b + v(0.179 * s, 0, 0.065), 0.016, wood("644238"), 6, 0.007)
    for j in range(7):
        dx = (j - 3) * 0.034
        g.ball(q + v(dx, -0.214 + 0.0031 * (j - 3) ** 2, -0.101 + 0.005 * (j - 3) ** 2), 0.014, black, 7)
    g.rod(q - Y * 0.194, q + v(-0.174, -0.433, 0.032), 0.042, "ed611f", 9, 0.005)
    g.lathe(
        q + Z * 0.198,
        [(0, 0.311), (0.037, 0.311), (0.049, 0.191), (0.268, 0.17), (0.287, 0.184)],
        black,
        24,
        r=ry(0.103),
    )
    g.hoop(q + Z * 0.291, 0.178, 0.031, red, 22, 8, ry(0.103))
    g.ball(q + Z * 0.494, (0.197, 0.199, 0.069), snow(), 13, lump=0.21)
    g.hoop(p + Z * 1.126, (0.241, 0.211), 0.077, red, 27, 10)
    g.tube(
        [p + v(-0.13, -0.209, 1.126), p + v(-0.14, -0.287, 0.889), p + v(-0.18, -0.239, 0.683)],
        (0.067, 0.025),
        red,
        11,
        sub=3,
        normal=X,
    )
    for z in [0.96, 0.83, 0.7]:
        g.ball(p + v(0, -0.277, z), 0.033, black, 10)


def spruce_tub(g, pos, seed, h):
    q = Vector(pos)
    g.lathe(q, [(0, 0.259), (0.082, 0.281), (0.34, 0.325), (0.434, 0.328)], wood("855033", axis=2), 17)
    for z, r in [(0.084, 0.286), (0.342, 0.325), (0.429, 0.334)]:
        g.hoop(q + Z * z, r, 0.019, brass("835639"), 25)
    g.ball(q + Z * 0.449, (0.384, 0.382, 0.092), snow(), 15, lump=0.21)
    spruce(g, q + Z * 0.394, h, seed, 0, decor=True, frost=0.275, stem=0.151)
    lamp("Fairy light scatter", q + v(0.36, -0.947, 1.38), 47.0, 0.77, "ffad52")
    lamp("Tree skirt", q + v(-0.386, -0.41, 0.603), 33.0, 0.45, "ffb363")


def depot(forest, plumes):
    g = Geo()
    cream = pelt()
    origin = v(4.97, 12.59, 0.0)
    shell(g, 5.04, 7.31, 3.77, 1.56, "952223", 274, True)
    roof(g, (0, 3.65, 0), 5.04, 7.3, 3.77, 1.56, 274, grand=True)
    for i in [-1, 1]:
        x = i * 1.514
        window(g, (x, 0, 1.925), 1.147, 1.651, 613 + i, grand=True, station=True)
        light_standard(g, (i * 2.2, -0.451, 2.339), False)
        lamp("Waiting room", origin + v(x, -0.86, 1.547), 48.0, 0.792, "ffb34e")
        g.box((i * 2.48, -0.298, 1.741), (0.151, 0.199, 3.495), cream, 0.018)
        for j in (-1, 1):
            g.tube(
                [
                    v(i * 2.48, -0.299, 2.744),
                    v(i * 2.48 + j * 0.115, -0.299, 3.223),
                    v(i * 2.48 + j * 0.416, -0.299, 3.513),
                ],
                0.048,
                cream,
                9,
                sub=3,
            )
    door(g, 0.0, 2.859, 14)
    dial(g, (0, -0.059, 4.34), 0.432)
    garland(g, (-2.49, -0.28, 3.52), (2.5, -0.28, 3.52), 0.262, 27, 3, 0.118)
    po = g.mesh("The main station gable", loc=origin)
    for obj in list(bpy.data.objects):
        if obj.type == "LIGHT" and obj.parent is None and obj.name.startswith(("Gaslight", "Spill onto")):
            obj.parent = po
    lamp("Footlights by the station", origin + v(0, -1.5, 1.019), 120.0, 0.913, "ffaa54")
    lamp("Clock light", origin + v(-0.3, -0.751, 4.192), 39.0, 0.453, "ffb751")
    g = Geo()
    wing = v(0.292, 14.01, 0.0)
    shell(g, 4.77, 5.21, 3.39, 0.008, "ab2f26", 553, True)
    roof(g, (0.0, 2.58, 0), 5.225, 4.836, 3.39, 1.272, 553, M=rz(pi / 2), grand=True)
    for s in [-1, 1]:
        window(
            g, (s * 1.211, 0.0, 1.78), 1.535, 1.603, 68 + (1 if s == 1 else 0), grand=True, station=True
        )
        lamp("Parlor", wing + v(s * 1.211, -0.77, 1.59), 59.0, 0.643, "ffab50")
    garland(g, (-2.346, -0.219, 3.018), (2.342, -0.219, 3.018), 0.237, 213, 2, 0.094)
    smoke = chimney(g, (0.343, 3.2, 3.553), 1.925, 37, 0.481)
    plumes.append((list(wing + smoke), 0.56))
    g.mesh("Station wing", loc=wing)
    g = Geo()
    # Handlaid stone kerb. The platform is seen obliquely near its far side.
    for i in range(42):
        p = v(8.4 - i * 1.043, 7.21, 0.061)
        g.box(p, (1.039, 0.348, 0.19), wood("806e6c"), 0.026)
        g.box(p + Z * 0.097, (1.04, 0.324, 0.063), snow(), 0.029)
    for k in [1, 2]:
        p = v(-9.3, 7.32 + k * 0.243, 0.055)
        g.box(p, (44.0, 0.367, 0.158), snow(), 0.023)
    for x in [-3.46, -13.69, -24.53, -32.0]:
        light_standard(g, (x, 7.993, 0.036))
    fence(g, (2.0, 11.75), (30.75, 11.75), 64, 1)
    # The bench, cart and sign sit beyond the walking line.
    bench(g, (1.856, 8.745, 0.03))
    parcels(g, (3.968, 8.595, 0.029))
    enamel(g, -9.06, 9.617)
    bench(g, (-17.67, 8.59, 0.027))
    snowman(g, (-20.6, 8.844, 0.052))

    for j, x in enumerate([-5.006, -12.11, -15.56, -23.0, -27.35, -30.0]):
        rowan(g, (x, 9.938, 0.093), 1.134 + 0.118 * (j % 3), 617 + j)
    g.mesh("Hand luggage, bench, snowman and sign")
    for j, x in enumerate([0.146, -6.0, -11.9, -21.9, -28.86]):
        g = Geo()
        spruce_tub(
            g,
            (x, 8.37 if not j else 9.66, 0.069),
            609 + 5112 * j,
            2.577 if not j else 1.85 + 0.361 * (j % 2),
        )
        g.mesh("Lit tree in a tub")
    rng = random.Random(119)
    g = Geo()
    for i in range(200):
        x = rng.uniform(-32, 8)
        y = rng.choice([7.44, 10.84, 11.16]) + rng.uniform(-0.31, 0.25)
        w = rng.uniform(0.143, 0.613)
        g.ball((x, y, 0.052), (w, 0.71 * w, 0.247 * w), snow(), 8, lump=0.249, seed=i)
    g.mesh("Fresh powder on the platform")
    for j, u in enumerate(
        [3.135, 4.77, 7.666, 9.02, 12.64, 13.44, 15.22, 16.77, 19.85, 22.46, 26.98, 27.97, 29.51, 31.69]
    ):
        forest.plant(
            here(u, 14.79 + j % 3 * 1.95, -0.12),
            rng.uniform(3.114, 5.79),
            j * 91,
            0,
            rng.uniform(0.68, 1.01),
        )
    lamp("Golden window light", (-1.8, 3.6, 3.3), 101.0, 2.41, "ffb875", "AREA", at=(0.4, 7.1, 0))
    lamp("Light on the cart", (4.936, 6.24, 3.14), 84.0, 1.49, "ffc47c", "AREA", at=(3.36, 8.79, 0.61))
