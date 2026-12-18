"""The pressed ticket on the window ledge at the end of the journey.

The illustrated engine, trees, brass type and double border are all geometry.
The passing highlight is a reflection of a warm compartment lamp.
"""

import random
from math import cos, pi, sin, tau
from pathlib import Path

import bpy
from atelier import (
    Geo,
    O,
    Vector,
    Y,
    Z,
    add_obj,
    base_light,
    brass,
    cat,
    color,
    empty,
    felt,
    lamp,
    net,
    rx,
    ry,
    rz,
    v,
    wood,
)


def stamp(parent, text, x, y, width, ink, *, bold=True, face="Serif", tracking=1.0):
    """Cut type to the measure of the ticket, independent of the typeface."""
    data = bpy.data.curves.new(text, "FONT")
    path = (
        Path("/usr/share/fonts/truetype/liberation")
        / f"Liberation{face}-{'Bold' if bold else 'Regular'}.ttf"
    )
    if path.exists():
        data.font = bpy.data.fonts.load(str(path), check_existing=True)
    data.body = text
    data.size = 1
    data.space_character = tracking
    data.align_x = data.align_y = "CENTER"
    data.materials.append(ink)
    data.resolution_u = 14
    ob = add_obj(text, data, parent)
    bpy.context.view_layer.update()
    scale = width / ob.dimensions.x
    box = [Vector(pt) for pt in ob.bound_box]
    ob.location = v(x, y, 0.012) - (box[0] + box[6]) * (scale / 2)
    ob.scale = (scale,) * 3
    data.extrude = 0.012 / scale
    data.bevel_depth = min(0.009, 0.007 / scale)
    data.bevel_resolution = 2


def scallops(inset):
    """The outline of thick die-cut pasteboard and its concentric rules."""
    a, b = 5 - inset, 2.113 - inset
    r = 0.294 + inset
    notch = 0.22 + inset
    # Right side, two quarter circles and a thumb notch. Rotate for the left.
    pts = []
    for j in range(2):
        for cx, cy, radius, beg, sweep in [
            (a, -b, r, pi, -pi / 2),
            (a, 0, notch, -pi / 2, -pi),
            (a, b, r, -pi / 2, -pi / 2),
        ]:
            for i in range(33):
                t = beg + sweep * i / 32
                pts.append(
                    v(cx + radius * cos(t), cy + radius * sin(t), 0) * (-1 if j else 1)
                )
    return pts


def pasteboard(g, face):
    rough = felt("b59262", scale=73, grain=0.35, nap=0.026)
    gold = brass("cb8a38")
    for z, h, material in [
        (-0.065, 0.035, rough),
        (-0.030, 0.010, gold),
        (-0.020, 0.020, face),
    ]:
        path = scallops(0)
        n = len(path)
        verts = [p + Z * k for k in (z, z + h) for p in path]
        g.add(
            verts,
            net(n, 2) + [tuple(range(n))[::-1], tuple(range(n, 2 * n))],
            material,
            False,
        )


def star(g, x, y, r, ink, k=8, spin=0, depth=0.007):
    g.star(
        (x, y, 0.009),
        r,
        0.308 if k > 5 else 0.436,
        ink,
        k,
        depth / r,
        spin,
        rx(-pi / 2),
    )


def line(g, path, weight, ink, height=0.006):
    g.tube([(x, y, height) for x, y in path], weight, ink, 7)


def leaf(g, a, b, breadth, ink, z=0.007):
    u, w = Vector(a), Vector(b)
    d = w - u
    n = v(-d.y, d.x, 0).normalized()
    pts = []
    for i in range(10):
        t = i / 9
        p = u + d * t
        for s in (-1, 0, 1):
            pts.append(
                p
                + n * (s * breadth * sin(pi * t) ** 0.83)
                + Z * (z + 0.007 * (1 - abs(s)))
            )
    g.add(pts, net(3, 10, False), ink)


def inlay(g, foil, pale, copper):
    for k, r in ((0.081, 0.019), (0.151, 0.007)):
        g.tube(scallops(k), r, foil, 9, loop=True)
    for s in (-1, 1):
        for y in (-1, 1):
            # Corner sprays curve around the concave edges.
            path = cat(
                [
                    (s * a, y * b, 0.006)
                    for a, b in [
                        (4.65, 0.484),
                        (4.52, 0.841),
                        (4.47, 1.28),
                        (4.22, 1.588),
                        (3.52, 1.72),
                        (3.11, 1.7),
                    ]
                ],
                6,
            )
            g.tube(path, 0.009, foil, 7)
            for i in range(1, 14):
                p = path[2 * i]
                d = (path[2 * i + 1] - p).normalized()
                n = v(-d.y, d.x, 0)
                m = 0.11 + 0.076 * sin(i * 0.67) ** 2
                leaf(
                    g,
                    p,
                    p + (d * 0.98 + n * (0.61 if i % 2 else -0.61)) * m,
                    0.034,
                    foil,
                )
                if i in (2, 6, 7, 10):
                    g.ball(p - 0.085 * n, (0.029, 0.029, 0.011), copper, 9)
            star(g, 4.217 * s, 1.26 * y, 0.156, pale)
            star(g, 3.981 * s, 1.49 * y, 0.052, foil, 4)
            star(g, 4.443 * s, 0.863 * y, 0.063, foil, 4)
            for i in range(3):
                x = (4.438 - 0.049 * i) * s
                path = [
                    (x + 0.054 * s * (u / 16) ** 1.82, y * (0.07 + u * 0.016))
                    for u in range(17)
                ]
                line(g, path, 0.009, foil)
        for i in range(4):
            y = -1.59 + 0.046 * i
            a = 1.27 + 0.442 * i
            line(g, [(s * a, y), (s * (3.644 - 0.121 * i), y)], 0.006, copper)
        star(g, s * 1.036, -1.51, 0.066, foil)
    # Fine stippling just inside the printer's rules.
    for s in (-1, 1):
        for i in range(-48, 49):
            g.ball((i * 0.079, s * 1.859, 0.0035), (0.010, 0.010, 0.006), foil, 7)


def engine(g, foil, pale, ink):
    """A little engraved silhouette in the mountains under seven stars."""
    ground = 0.62

    def rect(x, y, w, h, m=foil, z=0.012):
        g.box((x, y + ground, z), (w, h, 0.013), m, 0.005)

    def path(p, r, m=foil, z=0.016):
        line(g, [(x, y + ground) for x, y in p], r, m, z)

    def poly(p, m, z=0.011):
        g.add([(x, y + ground, z) for x, y in p], [tuple(range(len(p)))], m, False)

    for s in (-1, 1):
        ridge = [
            (s * x, y)
            for x, y in [
                (1.39, 0.175),
                (1.81, 0.568),
                (2.043, 0.484),
                (2.445, 0.856),
                (2.953, 0.353),
                (3.246, 0.603),
                (3.731, 0.139),
            ]
        ]
        path(ridge, 0.010)
        for x, y, d in [
            (2.445, 0.856, 0.31),
            (3.246, 0.603, 0.237),
            (1.81, 0.568, 0.156),
        ]:
            poly(
                [
                    (s * (x - d), y - d * 0.934),
                    (s * x, y),
                    (s * (x + d), y - d),
                    (s * (x + 0.017), y - 0.119),
                    (s * (x - 0.009), y - 0.206),
                    (s * (x - 0.081), y - 0.164),
                ],
                foil,
            )
        for x, h in [
            (1.54, 0.338),
            (1.79, 0.41),
            (2.022, 0.196),
            (2.32, 0.309),
            (2.606, 0.25),
            (2.825, 0.182),
            (3.013, 0.30),
            (3.249, 0.448),
            (3.453, 0.26),
            (3.72, 0.41),
            (3.958, 0.204),
        ]:
            rect(s * x, 0.097, 0.019, 0.144)
            for j in range(3):
                k = 0.082 + h * (0.051 + j * 0.236)
                w = h * (0.294 - j * 0.066)
                poly([(s * (x - w), k), (s * x, k + 0.405 * h), (s * (x + w), k)], foil)
        path(
            [
                (s * 4.123, 0.045),
                (s * 3.94, 0.063),
                (s * 2.59, 0.063),
                (s * 1.962, 0.024),
                (s * 1.12, 0.049),
            ],
            0.010,
        )
        star(g, s * 2.982, 1.395, 0.075, pale, 4)
        star(g, s * 2.106, 1.506, 0.046, foil, 4)
        star(g, s * 1.314, 1.267, 0.062, pale, 4)
    path([(-1.384, 0.048), (1.383, 0.048)], 0.014)
    rect(0.293, 0.312, 1.52, 0.071)
    rect(0.44, 0.491, 1.035, 0.265)
    rect(0.97, 0.488, 0.058, 0.306, pale)
    rect(1.028, 0.48, 0.056, 0.227)
    rect(1.081, 0.584, 0.111, 0.104, pale)
    for x, h, w in (
        (0.103, 0.069, 0.079),
        (0.451, 0.088, 0.093),
        (0.806, 0.225, 0.082),
    ):
        rect(x, h * 0.5 + 0.61, w * 1.65, h)
        if x < 0.7:
            g.ball((x, ground + h + 0.605, 0.013), (w, w, 0.009), foil, 15)
        else:
            poly([(0.737, 0.75), (0.65, 0.939), (0.96, 0.939), (0.875, 0.75)], foil)
            rect(x, 0.944, 0.358, 0.043, pale)
        rect(x - 0.102, 0.483, 0.016, 0.266, ink, 0.025)
    rect(-0.249, 0.547, 0.49, 0.412)
    rect(-0.245, 0.784, 0.681, 0.066, pale)
    for x in (-0.356, -0.142):
        rect(x, 0.604, 0.154, 0.206, ink, 0.029)
    rect(-0.943, 0.37, 0.809, 0.252)
    rect(-0.945, 0.492, 0.86, 0.054, pale)
    for i in range(12):
        g.ball(
            (-1.277 + i * 0.056, ground + 0.507, 0.009),
            (0.055, 0.091 - 0.006 * abs(i - 6), 0.01),
            foil,
            13,
        )
    rect(-0.932, 0.379, 0.671, 0.108, ink, 0.028)
    for x in (-1.199, -1.03, -0.869, -0.703):
        g.star((x, 0.995, 0.041), 0.041, 0.46, pale, 5, 0.12, orient=rx(-pi / 2))
    for i in range(4):
        path([(1.018 + i * 0.062, 0.308), (1.132 + i * 0.074, 0.078)], 0.011)
    for x, r in [
        (-1.201, 0.096),
        (-0.761, 0.096),
        (-0.313, 0.182),
        (0.096, 0.182),
        (0.511, 0.182),
        (0.868, 0.114),
    ]:
        c = v(x, ground + 0.064 + r, 0.043)
        g.rod(c - Z * 0.024, c, r + 0.023, ink, 30)
        g.hoop(c, r, 0.019, pale, 33)
        for j in range(10):
            g.rod(c, c + v(cos(tau * j / 10), sin(tau * j / 10), 0) * r, 0.008, foil, 6)
        g.ball(c, (0.034, 0.034, 0.016), pale, 12)
    path([(-0.305, 0.232), (0.513, 0.232)], 0.017, pale, 0.068)
    # The seven cut-paper lights have become the steam above the engine.
    for i, (x, y, r) in enumerate(
        [
            (0.653, 1.703, 0.042),
            (0.342, 1.763, 0.058),
            (0.043, 1.71, 0.046),
            (-0.281, 1.614, 0.078),
            (-0.646, 1.669, 0.064),
            (-0.876, 1.524, 0.07),
            (-1.265, 1.632, 0.103),
        ]
    ):
        star(g, x, y, r, pale, 8, spin=0.109 * i)
    for i in range(46):
        x = 0.733 - i * 0.045
        y = 1.623 + 0.042 * sin((x + 0.338) * 5.52)
        g.ball((x, y - 0.116 * (1 - x) * 0.43, 0.006), (0.012, 0.012, 0.006), foil, 9)


def card():
    ob = empty("One ticket north", loc=(0, 0, 0.069), rot=rz(0.043))
    g = Geo()
    copper = brass("be7834")
    foil = color(
        "Block gold",
        "efb85a",
        0.36,
        0.61,
        grain=0.203,
        scale=62,
        glow=0.132,
        mottled=0.27,
    )
    pale = color(
        "Light on the leaf",
        "ffcf78",
        0.284,
        0.671,
        grain=0.267,
        scale=81,
        glow=0.229,
        mottled=0.33,
    )
    ink = color(
        "Midnight ink",
        "09314c",
        0.718,
        0.241,
        grain=0.588,
        scale=45,
        mottled=0.871,
        nap=0.004,
    )
    pasteboard(g, ink)
    inlay(g, foil, pale, copper)
    engine(g, foil, pale, ink)
    stamp(ob, "North Pole Express", 0, -0.064, 8.363, pale, tracking=1.023)
    for x, w, title in [
        (-2.188, 1.684, "MO I RANA"),
        (0.112, 0.968, "BODØ"),
        (2.211, 0.943, "90° N"),
    ]:
        stamp(ob, title, x, -1.099, w, pale, face="Sans", tracking=1.342)
    for x in (-0.865, 1.146):
        star(g, x, -1.093, 0.102, foil)
    for s in (-1, 1):
        line(
            g,
            [(s * 1.583, -0.725), (s * 3.385, -0.725), (s * 4.11, -0.804)],
            0.007,
            foil,
        )
        line(g, [(s * 0.216, -0.725), (s * 1.478, -0.725)], 0.007, foil)
        star(g, s * 0.155, -0.725, 0.031, foil, 4)
        star(g, s * 1.529, -0.725, 0.038, pale, 4)
        star(g, s * 3.54, -1.096, 0.081, pale, 4)
        line(g, [(s * 3.66, -1.096), (s * 3.978, -1.096)], 0.008, foil)
        line(g, [(s * 3.443, -1.096), (s * 3.128, -1.096)], 0.008, foil)
    star(g, 0, -0.725, 0.073, pale, 4)
    # A tiny snow crystal between the flourishes.
    for k in range(6):
        q = rz(k * pi / 3) @ Y
        side = q.cross(Z)
        a = v(0, -1.51, 0.009)
        g.rod(a, a + q * 0.185, 0.009, pale, 7)
        for j in (-1, 1):
            g.rod(a + q * 0.083, a + q * 0.135 + side * (j * 0.055), 0.009, pale, 7)
    for s in (-1, 1):
        path = cat(
            [
                (s * x, y, 0.007)
                for x, y in [
                    (0.272, -1.566),
                    (0.487, -1.432),
                    (0.76, -1.508),
                    (0.872, -1.473),
                    (0.829, -1.421),
                    (0.788, -1.441),
                ]
            ],
            9,
        )
        g.tube(path, 0.009, foil)
        leaf(g, v(s * 0.335, -1.516, 0.002), v(s * 0.62, -1.595, 0.002), 0.029, foil)
    g.mesh("Hot foil and hand cut borders", ob)
    return ob


def sprig(g, seed, a, b, r):
    rng = random.Random(seed)
    a, b = Vector(a), Vector(b)
    needle = [
        felt(s, grain=0.32, nap=0.057, scale=51)
        for s in ("143a2e", "0c3529", "1a4a34", "2c5036", "356752", "16453c")
    ]
    bark = wood("663c22")
    axis = (b - a).normalized()
    across = axis.cross(Z).normalized()
    g.rod(a, b, 0.043, bark, 9, end=0.016)
    count = round(92 * (b - a).length)
    for i in range(count):
        t = i / count
        p = a.lerp(b, t)
        s = 1 if i % 2 else -1
        m = r * rng.uniform(0.64, 1.14) * (1 - 0.25 * t)
        d = (
            axis * rng.uniform(0.36, 0.97)
            + s * across * rng.uniform(0.24, 1.093)
            + Z * rng.uniform(-0.28, 0.77)
        )
        q = p + d.normalized() * m
        q.z = max(q.z, 0.091)
        g.rod(p, q, 0.019, rng.choice(needle), 6, end=0.002)


def berries(g, p, d):
    berry = color(
        "Rowan red", "b51123", 0.328, grain=0.103, scale=57, mottled=0.32, coat=0.44
    )
    for i, (x, y, z) in enumerate(
        [
            (0, 0, 0),
            (0.23, -0.16, 0.036),
            (-0.053, -0.27, 0.119),
            (0.287, -0.401, -0.047),
            (0.192, -0.274, 0.261),
        ]
    ):
        q = p + v(x, y, z) * d
        r = (0.149 + 0.009 * sin(i * 4.1)) * d
        g.ball(q, (r, r * 0.979, r * 1.05), berry, 21)
        stem = (v(x - 0.121, y + 0.18, 0.274)).normalized()
        g.ball(q + stem * r, 0.022 * d, wood("4a1911"), 11)
        g.star(
            q + stem * (r + 0.002),
            r * 0.296,
            0.417,
            wood("65231a"),
            5,
            orient=stem.to_track_quat("-Y", "Z").to_matrix(),
        )


def cord(g, ps):
    path = cat(ps, 14)
    wool = [felt(c, scale=91, nap=0.23) for c in ("b21317", "8c0819", "bf2124")]
    for i, col in enumerate(wool):
        res = []
        t = i * tau / 3
        for k, p in enumerate(path):
            a = path[max(0, k - 1)]
            b = path[min(len(path) - 1, k + 1)]
            m = (b - a).normalized().cross(Z).normalized()
            if k:
                t += 23 * (p - path[k - 1]).length
            res.append(p + 0.027 * (m * cos(t) + Z * sin(t)))
        g.tube(res, 0.036, col, 8, sub=2)


def keepsake(g):
    # A bell from the same harness as the young reindeer.
    centre = v(4.688, -2.379, 0.538)
    aim = rz(-0.642) @ rx(-1.94)
    gold = brass("f8b53e")
    groove = brass("451c0e")
    g.ball(centre, 0.53, gold, 53)
    for s in (-1, 1):
        g.hoop(centre + aim @ Z * 0.057 * s, 0.524, 0.015, brass("b3722d"), 68, 8, aim)
        g.ball(centre + aim @ v(0.314 * s, -0.274, -0.33), 0.055, groove, 22)
    g.hoop(centre, 0.531, 0.043, gold, 71, 10, aim)
    for i in range(4):
        angle = i * pi / 2 - 0.082
        d = v(cos(angle), sin(angle), 0)
        path = [
            centre + aim @ (d * sin(j / 16 * 1.133) - Z * cos(j / 16 * 1.133)) * 0.522
            for j in range(17)
        ]
        g.tube(path, 0.024, groove, 8)
        q = path[-1]
        g.ball(q, 0.058, groove, 22)
    ring = centre + aim @ Z * 0.616
    g.hoop(ring, 0.123, 0.038, gold, 28, 8, aim @ ry(pi / 2))
    cord(
        g,
        [
            (6.82, -1.567, 0.16),
            (6.135, -1.327, 0.188),
            (5.706, -1.31, 0.202),
            (5.293, -1.657, 0.434),
            ring,
            (4.904, -1.675, 0.944),
            (4.43, -1.839, 0.874),
            (4.29, -1.994, 0.655),
            (4.382, -2.018, 0.467),
            (4.799, -1.74, 0.573),
            (5.13, -1.691, 0.577),
            (5.383, -1.546, 0.428),
            (5.695, -0.926, 0.176),
            (6.02, -0.74, 0.072),
            (6.62, -0.84, 0.061),
        ],
    )


def ledge():
    g = Geo()
    for i in range(-2, 3):
        y = i * 2.283 - 0.279
        m = color(
            f"Polished cherry {i}",
            ["421b0c", "51230f", "451909", "49190a", "552111"][i],
            0.52,
            scale=4.8,
            grain=0.244,
            mottled=0.875,
            stripe=(0.103, 1, 1),
            coat=0.20,
        )
        g.box((0, y, -0.124), (16, 2.274, 0.247), m, 0.02, n=3)
        g.box((0, y + 1.143, -0.051), (16, 0.019, 0.08), brass("482620"), 0.002)
    g.box((0, 3.764, 0.24), (16, 0.52, 0.51), wood("752b17", coat=0.44), 0.053)
    g.box((0, 3.491, 0.408), (16, 0.031, 0.058), brass("aa6633"), 0.015)
    for j, (a, b, r) in enumerate(
        [
            ((-7.4, 2.458, 0.209), (-3.42, 2.558, 0.188), 0.493),
            ((-6.24, 2.506, 0.265), (-5.678, 0.19, 0.097), 0.463),
            ((-5.939, 2.308, 0.299), (-2.662, 3.322, 0.259), 0.544),
            ((-5.469, 2.508, 0.314), (-4.306, 1.86, 0.189), 0.324),
            ((-6.214, 2.418, 0.241), (-5.32, 1.222, 0.201), 0.498),
            ((-6.98, -3.59, 0.151), (-4.606, -2.665, 0.087), 0.362),
            ((-6.74, -3.29, 0.192), (-5.62, -1.507, 0.091), 0.365),
            ((6.544, 3.391, 0.193), (4.157, 2.94, 0.161), 0.486),
            ((6.42, 3.198, 0.231), (5.656, 1.458, 0.132), 0.412),
            ((6.281, 3.064, 0.327), (5.147, 2.551, 0.195), 0.402),
            ((-6.9, -3.168, 0.182), (-3.603, -3.014, 0.086), 0.403),
            ((-6.713, -3.211, 0.12), (-5.267, -2.307, 0.193), 0.37),
            ((-5.89, 2.241, 0.264), (-3.962, 2.243, 0.163), 0.322),
        ]
    ):
        sprig(g, 629 + j, a, b, r)
    berries(g, v(-5.191, 2.669, 0.632), 1.187)
    berries(g, v(-4.631, 2.571, 0.471), 0.901)
    berries(g, v(5.61, 3.023, 0.574), 1.114)
    berries(g, v(-5.693, -2.68, 0.287), 0.973)
    keepsake(g)
    g.mesh("The ledge, winter greenery and sleigh bell")


def souvenir(cam):
    base_light("819ac3", 0.266)
    cam.data.lens = 58
    cam.data.shift_y = 0
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 0.246
    cam.data.dof.aperture_blades = 8
    ledge()
    card()
    lamp("The window", (-5.21, 4.59, 6.29), 237, 4.8, "95c7ff", "AREA", at=O)
    lamp(
        "The left reading lamp",
        (-4.92, -2.691, 5.53),
        364,
        2.126,
        "ffba6b",
        "AREA",
        at=O,
    )
    lamp(
        "The right reading lamp",
        (5.718, 0.732, 4.015),
        214,
        1.91,
        "ffd896",
        "AREA",
        at=(4, -1, 0),
    )
    lamp(
        "Reflected snow",
        (2.011, 4.781, 6.94),
        213,
        3.8,
        "a5c2ff",
        "AREA",
        at=O,
        rect=1.16,
    )
    lamp("String lights", (-4.64, 3.13, 0.937), 28, 0.415, "ff9d2c")
    lamp("In the corner", (5.72, 2.238, 0.839), 24, 0.32, "ffc556")
    lamp(
        "Car lighting",
        (0.064, 2.884, 8.25),
        361,
        5.4,
        "ffeab8",
        "AREA",
        at=O,
        rect=4.97,
    )
    sweep = lamp(
        "Gilded edge", (0, 1.6, 4.25), 124, 1.16, "ffcf79", "AREA", at=O, rect=3.4
    )

    def animate(t):
        progress = max(0, min(1, (t - 73.25) / 6.75))
        u = 1 - (1 - progress) ** 1.745
        cam.location = (0.021, -4.873 + 0.97 * u, 20.213 - 1.487 * u)
        eye = v(0.054, 0, 0.079)
        d = eye - cam.location
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        cam.data.dof.focus_distance = d.length
        x = -7.629 + 14.883 * progress
        sweep.location = (x, 0.943 + sin(progress * pi) * 0.871, 4.2)
        sweep.rotation_euler = (
            (v(x * 0.844, 0, 0) - sweep.location).to_track_quat("-Z", "Y").to_euler()
        )
        sweep.data.energy = 92 + 61 * sin(progress * pi)

    return animate
