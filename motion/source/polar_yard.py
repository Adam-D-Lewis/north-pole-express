"""The lantern road, sorting shed and North Pole terminus in Blender.

The village and the figures share the physical camera in polar_track. The
globe lights, needles, boards, joinery and powder are from the Mo i Rana set.
"""

import random
from math import cos, pi, sin, tau
from pathlib import Path

import bpy
import numpy as np
from atelier import (
    Geo,
    O,
    Vector,
    X,
    Y,
    Z,
    add_obj,
    base_light,
    brass,
    color,
    felt,
    glow,
    lamp,
    net,
    rx,
    ry,
    rz,
    v,
    wood,
)
from platform_set import bench, garland, light_standard, parcels, snowman, spruce_tub
from scipy.ndimage import gaussian_filter, map_coordinates
from town import rowan
from village import (
    chimney,
    cottage,
    crown,
    door,
    ground,
    pelt,
    roof,
    shell,
    window,
    wreath,
)
from woods import Forest, lights, snow, snowfield, spruce


def lettering(body, pos, size, material, bold=True):
    """Cast raised enamel type on the face of the timber."""
    data = bpy.data.curves.new(body, "FONT")
    weight = "Bold" if bold else "Regular"
    path = (
        Path("/usr/share/fonts/truetype/liberation") / f"LiberationSerif-{weight}.ttf"
    )
    if path.exists():
        data.font = bpy.data.fonts.load(str(path), check_existing=True)
    data.body = body
    data.size = size
    data.space_character = 1.08
    data.align_x = data.align_y = "CENTER"
    data.extrude = 0.013
    data.bevel_depth = 0.003
    data.materials.append(material)
    ob = add_obj(body, data)
    ob.location = pos
    ob.rotation_euler = (pi / 2, 0, 0)
    return ob


def peppermint(g, p, h, r):
    """Carved barley-sugar columns, with two spiral stripes down the shaft."""
    p = Vector(p)
    gold = brass("cb8638")
    g.rod(p, p + Z * h, r, pelt(), 18)
    length = round(h / (r * 3.8))
    steps = length * 32
    for j, (phase, breadth) in enumerate(((0, 1.02), (1.40, 0.33))):
        edges = []
        for i in range(steps + 1):
            f = i / steps
            for a in (-breadth, breadth):
                t = tau * length * f + phase + a
                edges.append(p + v(1.014 * r * cos(t), 1.014 * r * sin(t), h * f))
        g.add(edges, net(2, steps + 1, False), wood(("ae1725", "bd2430")[j], axis=2))
    for z in (0.04, 0.16, h - 0.18, h - 0.06):
        g.hoop(p + Z * z, 1.13 * r, 0.21 * r, gold)


def chain(g, a, b, sag, seed, stars=True):
    """A strand of golden lights, broken by little pierced tin stars."""
    rng = random.Random(seed)
    cable = brass("563c24")
    fairy = lights()
    a, b = Vector(a), Vector(b)
    count = int((b - a).length / 0.237)
    pts = []
    for i in range(count + 1):
        t = i / count
        p = a.lerp(b, t) - Z * (4 * sag * t * (1 - t))
        pts.append(p)
        if i % 7 == 3 and stars:
            q = p - Z * rng.uniform(0.23, 0.39)
            g.rod(q, p, 0.008, cable, 5)
            g.star(q, 0.202, 0.41, brass("e0ac45"))
            g.star(q - 0.026 * Y, 0.163, 0.42, glow("ffc76b", 4.2))
        else:
            g.ball(p - Z * 0.037, rng.uniform(0.026, 0.048), rng.choice(fairy), 8)
    g.tube(pts, 0.012, cable, 6)


def parcel(g, p, size, seed):
    """Folded paper, crossed ribbon and the two loops of a bow."""
    rng = random.Random(seed)
    p = Vector(p)
    w, d, h = size
    box = wood(rng.choice(["224543", "9b1a25", "8f3440", "084134", "ab4931", "286165"]))
    ribbon = brass(rng.choice(["fbb23d", "e3ae64", "e5c48e"]))
    g.box(p, size, box, 0.016)
    g.box(p + Z * 0.385 * h, (w + 0.04, d + 0.04, 0.24 * h), box, 0.011)
    r = min(w, d)
    g.box(p, (w + 0.045, r * 0.123, h + 0.01), ribbon, 0.008)
    g.box(p, (r * 0.13, d + 0.043, h + 0.014), ribbon, 0.008)
    for s in (-1, 1):
        q = p + Z * (0.5 * h + 0.01)
        g.tube(
            [q, q + v(0.21 * s, 0, 0.173) * r, q + v(0.277 * s, 0, 0.08) * r, q],
            r * 0.028,
            ribbon,
            6,
            sub=6,
        )


def star_clock(g, c):
    """The brass hands are a few minutes short of midnight."""
    dark, gilt = brass("462731"), brass("d89949")
    g.rod(c + Y * 0.121, c - Y * 0.103, 0.56, dark, 48)
    g.rod(c, c - Y * 0.126, 0.493, glow("ffcf84", 1.41), 48)
    g.hoop(c - Y * 0.128, 0.498, 0.036, gilt, 52, 7, rx(pi / 2))
    a = c - Y * 0.138
    for i in range(12):
        d = v(sin(i * pi / 6), 0, cos(i * pi / 6))
        g.rod(a + d * 0.37, a + d * 0.447, 0.019, dark, 7)
    for theta, length in ((-0.095, 0.285), (-0.875, 0.392)):
        g.rod(a, a + v(sin(theta), 0, cos(theta)) * length, 0.023, dark, 7)
    g.ball(a - Y * 0.024, 0.044, gilt, 11)


def depot():
    """Deep spruce-green ticket hall. Keep the name above the action."""
    g = Geo()
    origin = v(-2.55, 20.47, 0.0)
    gold, cream = brass("e3ac52"), pelt()
    w = 8.6
    shell(g, w, 8.11, 4.68, 2.18, "12433e", 288, True)
    roof(g, (0, 4.05, 0), w, 8.11, 4.68, 2.18, 219, grand=True)
    star_clock(g, v(0, -0.18, 5.743))
    for s in (-1, 1):
        g.star(v(1.09 * s, -0.15, 5.59), 0.224, 0.34, gold, 8)
        g.star(v(1.09 * s, -0.18, 5.59), 0.173, 0.34, glow("ffc84f", 3), 8)
        for j in range(1, 9):
            x = s * (0.47 * j)
            z = 6.86 - abs(x) * 2.18 / 4.3
            q = v(x, -0.253, z)
            g.plank(q, q - Z * 0.34, 0.071, 0.071, cream, 0.009)
            g.ball(q - Z * 0.33, 0.065, gold, 9)
        for k in (1.272, 3.912):
            peppermint(g, (s * k, -0.457, 0.0), 3.79, 0.118)
            for a in (-1, 1):
                q = v(s * k, -0.457, 2.86)
                g.tube(
                    [q, q + v(a * 0.16, 0, 0.527), q + v(a * 0.611, 0, 0.847)],
                    0.057,
                    cream,
                    8,
                    sub=4,
                )
        window(g, (s * 2.65, 0, 1.94), 1.818, 2.366, 442 + s, grand=True, station=True)
        lamp(
            "Panes of the waiting room",
            origin + v(s * 2.64, -1.39, 1.41),
            132,
            1.2,
            "ffae5d",
        )
    door(g, 0, 2.93, 786, col="842026")
    wreath(g, (0, -0.121, 3.296), 0.319, 294)
    g.box((0, -0.289, 3.776), (w, 0.59, 0.192), wood("71352a"), 0.025)
    garland(g, (-4.28, -0.563, 3.781), (4.28, -0.563, 3.781), 0.299, 774, 5, 0.109)
    p = v(0, -0.46, 4.466)
    g.box(p, (6.95, 0.27, 1.176), wood("592122"), 0.102, n=3)
    g.box(p - Y * 0.104, (6.793, 0.12, 1.051), wood("152c2a"), 0.051)
    for s in (-1, 1):
        g.box(p + v(0, -0.177, s * 0.489), (6.58, 0.027, 0.039), gold, 0.011)
        g.box(p + v(3.29 * s, -0.177, 0), (0.039, 0.027, 1.012), gold, 0.011)
        g.star(p + v(3.016 * s, -0.196, 0), 0.178, 0.389, glow("ffcb6a", 1.6), 8)
    crown(g, p - X * 3.48 + Z * 0.581, p + X * 3.48 + Z * 0.581, 0.135, 538)
    enamel = color("Ivory lettering", "ffdeb0", 0.5, emit="ffcd78", glow=1.54)
    lettering("NORTH POLE", origin + p - Y * 0.19 + Z * 0.012, 0.875, enamel)
    g.mesh("The last ticket office", loc=origin)
    lamp(
        "Clock face",
        origin + v(0, -1.22, 5.454),
        121,
        1.15,
        "ffb358",
        "AREA",
        at=origin + Z * 5.57,
    )
    lamp("Under the portico", origin + v(0, -2.1, 3.75), 126, 1.4, "ffae61")
    vents = []
    for s in (-1, 1):
        g = Geo()
        side = origin + v(7.49 * s, 0.964, 0)
        shell(g, 6.311, 6.11, 4.03, 0.0, "891d28", 528 + s, True)
        roof(
            g,
            (0, 3.055, 0),
            6.11,
            6.311,
            4.029,
            1.691,
            430 + s,
            M=rz(pi / 2),
            grand=True,
        )
        for i in (-1, 0, 1):
            window(g, (i * 2.017, 0, 1.861), 1.267, 2.012, 127 + i + s * 7, grand=True)
        garland(
            g, (-3.12, -0.327, 3.702), (3.12, -0.327, 3.702), 0.296, 986 + s, 3, 0.128
        )
        top = chimney(g, (0.18, 2.1, 4.33), 2.48, 439 + s, 0.538)
        vents.append((list(side + top), 0.59))
        g.mesh("A warm room at the end of the line", loc=side)
        lamp("Candles", side + v(0, -1.27, 1.875), 211, 1.8, "ff9e4c")
    return vents


def tree(p, seed, height):
    g = Geo()
    spruce(g, p, height, seed, 0, width=1.09, frost=0.39, decor=True, stem=0.125)
    for i in range(5):
        w = 0.385 + 0.067 * (i % 3)
        h = 0.288 + 0.027 * i**1.5
        parcel(
            g,
            p + v((i - 2) * 0.57, -0.92 - 0.207 * sin(i * 2.38), h / 2 + 0.046),
            (w, 0.464, h),
            seed * 5 + i,
        )
    g.mesh("Tree of stars")
    lamp("Gold on the skirt", p + v(-0.48, -1.18, 0.534), 61, 0.498, "ffac48")
    lamp("Fairy lights", p + v(0.764, -1.53, 2.166), 89, 0.944, "ffb85d")
    lamp("A star at the top", p + v(-0.287, -0.72, height - 0.209), 32, 0.64, "ffac41")


def lighting():
    base_light("839def", 0.32)
    lamp("Moon on the ice", (-39, 7, 26), 1.12, 0.251, "b1c9ff", "SUN", at=O)
    lamp("Twilight fill", (12, -24, 12), 0.226, 0.426, "9fb4ef", "SUN", at=O)


def level(x, y):
    """All the props on the lantern road sit on the same piece of batting."""
    drifts = np.clip((x - 32) / 8, 0, 1) + np.clip((y - 18) / 8, 0, 1)
    height = 0.061 + drifts * (
        0.168
        + 0.143 * np.sin(0.64 * x + 0.15 * y) * np.cos(y * 0.49)
        + 0.052 * np.cos(x * 1.71)
    )
    height += np.clip((y - 41) / 19, 0, 1) * (
        2.13
        + 1.629 * np.sin(0.117 * x + 0.082 * y)
        + 0.79 * np.cos(0.143 * x - 0.36 * y)
    )
    # Soft drifts merge into the ground on both sides of the fence.
    w = np.exp(-(((y - 10.2) / 4.5) ** 2)) * np.clip((x - 31) / 6, 0, 1)
    height += (
        w
        * (
            0.118
            + 0.078 * np.sin(x * 1.136 + y * 0.714)
            + 0.083 * np.cos(y * 1.774 - x * 0.79)
        )
        ** 2
        * 4.3
    )
    return height


def snowpack(limit):
    x = np.linspace(-65, limit + 45, round((limit + 110) / 0.24))
    y = np.linspace(-3, 97, 374)
    # Sample the texture in metres before subdividing. Otherwise a visible
    # band of coarse grain follows the edges of the high resolution patch.
    fur = np.random.default_rng(773).standard_normal((len(y), len(x)))
    ripples = 0.055 * gaussian_filter(fur, 0.87) + 0.005 * fur
    dx, dy = x[1] - x[0], y[1] - y[0]
    # Subdivide only the span that takes the impressions in the snow.
    if limit > 40:
        x = np.r_[x[x < 40], np.linspace(40, 66, 761), x[x > 66]]
        y = np.r_[y[y < 3], np.linspace(3, 14, 377), y[y > 14]]
    xx, yy = np.meshgrid(x, y)
    zz = level(xx, yy) + map_coordinates(
        ripples, [(yy - y[0]) / dy, (xx - x[0]) / dx], order=3, mode="nearest"
    )
    # Two sets of tracks curve out between breaks in the fence. Each
    # impression has a pair of toes and a little rim of displaced snow.
    for k in (0, 1):
        for i in range(39):
            cx = 43.51 + 0.482 * i + 1.69 * k
            cy = 4.15 + 7.41 * ((i - 19) / 19) ** 2 + 0.133 * (-1) ** i + 1.172 * k
            ids = np.s_[
                np.searchsorted(y, cy - 0.35) : np.searchsorted(y, cy + 0.35),
                np.searchsorted(x, cx - 0.35) : np.searchsorted(x, cx + 0.35),
            ]
            a = np.arctan(0.085 * (i - 19))
            dx = xx[ids] - cx
            dy = yy[ids] - cy
            u = dx * cos(a) + dy * sin(a)
            w = dy * cos(a) - dx * sin(a)
            r = (u / 0.102) ** 2 + ((np.abs(w) - 0.049 + 0.096 * u) / 0.036) ** 2
            zz[ids] += 0.014 * np.exp(-r * 0.239) - 0.068 * np.exp(-(r**1.55))

    g = Geo()
    g.add(
        np.stack((xx, yy, zz), axis=-1).reshape(-1, 3).tolist(),
        net(len(x), len(y), False),
        snowfield(),
    )
    g.mesh("Powder at the North Pole")


def platform():
    vents = depot()
    tree(v(-6.19, 12.74, 0.008), 682, 4.344)
    tree(v(3.94, 14.61, 0.008), 463, 3.56)
    g = Geo()
    rng = random.Random(28)
    pine, pale = wood("35504b"), wood("96736a")
    # Lower timber edge, with a thin line of drifted snow.
    for i in range(43):
        p = v(-12 + i * 1.027, 6.111, 0.099)
        g.box(p, (1.019, 0.263, 0.244), pale, 0.018)
        g.box(p + Z * 0.127, (1.024, 0.296, 0.051), snow(), 0.023)
    for y in (6.36, 6.543):
        g.box((9.66, y, 0.135), (43.66, 0.195, 0.118), snow(), 0.022)
    for x in (-5.086, 2.724, 7.813, 16.25, 21.85, 29.61):
        light_standard(g, (x, 8.063, 0.042))
    for x, end in ((2.724, 7.813), (16.25, 21.85), (21.85, 29.61)):
        chain(g, (x, 8.061, 2.601), (end, 8.061, 2.601), 0.369, int(741 * x))
    for x in (-11.47, 6.377):
        for s in (-1, 1):
            p = v(x + 2.043 * s, 13.16, 0)
            g.rod(p, p + Z * 3.619, 0.072, pine, 10)
            g.ball(p + Z * 3.605, 0.147, snow(), 9, lump=0.176)
        chain(g, (x - 2.04, 13.16, 3.53), (x + 2.04, 13.16, 3.53), 0.386, 773)
    for j, x in enumerate([-8.89, -4.37, 3.409, 8.891, 17.777, 22.762, 29.46]):
        rowan(g, (x, 10.353, 0.082), 1.092 + 0.111 * (j % 3), 781 + j)
    bench(g, (0.644, 11.824, 0.071))
    parcels(g, (2.771, 10.211, 0.068))
    for i in range(186):
        p = v(
            rng.uniform(-9, 30),
            rng.choice((6.302, 10.081, 14.02)) + rng.uniform(-0.211, 0.21),
            0.089,
        )
        w = rng.uniform(0.129, 0.574)
        g.ball(p, (w, w * 0.612, w * 0.211), snow(), 9, lump=0.254, seed=i)
    g.mesh("Platform lanterns, luggage and kerb")
    for x in (-4.9, 2.58, 7.71, 12.86, 21.85, 29.4):
        lamp(
            "Paving stones",
            (x, 7.129, 2.13),
            96,
            1.14,
            "ffaf60",
            "AREA",
            at=(x, 8.1, 0),
        )
    lamp(
        "Warmth from the carriage",
        (0, 3.0, 2.44),
        89,
        2.529,
        "ffa958",
        "AREA",
        at=(0, 5.9, 0),
    )
    return vents


def build(close=False):
    lighting()
    snowpack(21 if close else 142)
    vents = platform()
    if not close:
        vents.extend(lantern_road())
    return np.asarray([(*p, w) for p, w in vents])


def sleigh(pos):
    """Scalloped side boards, turned runners and a sack full of toys."""
    from atelier import cat

    g = Geo()
    gold, dark = brass("f1ac38"), wood("411529")
    lacquer = wood("841224", coat=0.33, scale=8)
    for s in (-1, 1):
        y = s * 0.534
        runner = [
            (-1.47, 0.35),
            (-1.39, 0.48),
            (-1.46, 0.632),
            (-1.685, 0.64),
            (-1.759, 0.41),
            (-1.612, 0.18),
            (-1.25, 0.063),
            (0.709, 0.063),
            (1.444, 0.1),
            (1.625, 0.28),
            (1.481, 0.394),
            (1.379, 0.282),
        ]
        g.tube([(x, y, z) for x, z in runner], (0.052, 0.046), gold, 10, sub=6)
        for j in (-1, 1):
            g.tube(
                [(j * 1.05, y, 0.091), (j * 0.864, y, 0.219), (j * 0.732, y, 0.484)],
                (0.039, 0.066),
                gold,
                9,
                sub=4,
            )
            g.tube(
                [
                    (j * 0.948, y, 0.429),
                    (j * 0.744, y, 0.389),
                    (j * 0.533, y, 0.201),
                    (j * 0.304, y, 0.089),
                ],
                0.041,
                dark,
                9,
                sub=4,
            )
        pts = [
            (-1.346, 1.21),
            (-1.274, 0.904),
            (-1.106, 0.491),
            (-0.831, 0.434),
            (0.91, 0.432),
            (1.211, 0.521),
            (1.512, 1.162),
            (1.684, 1.722),
            (1.652, 1.808),
            (1.469, 1.798),
            (0.973, 1.447),
            (0.385, 1.058),
            (-0.184, 0.901),
            (-0.652, 1.117),
            (-1.011, 1.383),
            (-1.327, 1.337),
        ]
        path = cat([v(x, y, z) for x, z in pts], 5, True)
        count = len(path)
        g.add(
            [p + Y * k for k in (-0.04, 0.04) for p in path],
            net(count, 2) + [tuple(range(count))[::-1], tuple(range(count, 2 * count))],
            lacquer,
            False,
        )
        g.tube(path, 0.059, gold, 12, loop=True)
        # Shadow seams in the planking beneath the rubbed gold leaf.
        for h, lo, hi in (
            (0.585, -1.13, 1.187),
            (0.786, -1.22, 1.28),
            (0.988, -1.223, -0.418),
            (0.99, 0.328, 1.408),
            (1.186, 0.667, 1.481),
            (1.422, 1.001, 1.568),
        ):
            g.rod((lo, y + s * 0.041, h), (hi, y + s * 0.041, h), 0.0067, dark, 6)
        g.tube(
            [p + Y * 0.036 * s + Z * 0.011 for p in path],
            0.011,
            brass("ffcf76"),
            6,
            loop=True,
        )
        g.tube(
            [
                (x, y + s * 0.054, z)
                for x, z in [
                    (-1.188, 1.183),
                    (-1.11, 0.859),
                    (-0.849, 0.608),
                    (0.357, 0.563),
                    (0.946, 0.73),
                    (1.431, 1.36),
                    (1.331, 1.423),
                    (1.044, 1.209),
                ]
            ],
            0.017,
            gold,
            7,
            sub=6,
        )
        for x, r, z in (
            (-0.919, 0.114, 1.012),
            (-0.622, 0.052, 0.794),
            (0.45, 0.077, 0.846),
            (0.867, 0.142, 1.009),
            (0.66, 0.049, 1.039),
        ):
            g.star((x, y + 0.052 * s, z), r, 0.42, gold, 8)
        for i in range(6):
            x = -0.4 + i * 0.13
            g.ball((x, y + s * 0.049, 0.725), 0.029, gold, 9)
    g.box((0, 0, 0.502), (2.243, 1.043, 0.077), dark, 0.032)
    g.box((-1.174, 0, 0.849), (0.091, 1.041, 0.828), lacquer, 0.019, ry(-0.246))
    g.box((1.396, 0, 1.11), (0.096, 1.051, 1.309), lacquer, 0.021, ry(0.359))
    g.box((-0.608, 0, 0.724), (0.584, 1.021, 0.286), felt("274245"), 0.092, n=3)
    sack = wood("885039", axis=2)
    g.lathe(
        (0.704, 0.129, 0.626),
        [
            (0, 0.273),
            (0.16, 0.63),
            (0.68, 0.698),
            (1.131, 0.57),
            (1.48, 0.226, 0.197, 0.162),
            (1.71, 0.376, 0.347, 0.206),
        ],
        felt("a65b30", grain=0.738),
        22,
        sub=3,
    )
    g.hoop((0.879, 0.129, 2.117), 0.244, 0.037, sack, 23, 6)
    for i in (-1, 1):
        g.tube(
            [
                (0.786, -0.117, 2.109),
                (0.74 + i * 0.126, -0.253, 2.015),
                (0.82 + i * 0.132, -0.351, 1.895),
                (0.81 + i * 0.148, -0.434, 1.736),
            ],
            0.024,
            sack,
            8,
            sub=4,
        )
        g.ball((0.81 + i * 0.148, -0.434, 1.736), 0.036, brass("e9a24e"), 11)
    for i in range(9):
        q = 2 * pi * i / 9
        g.ball(
            (0.934 + 0.321 * cos(q), 0.129 + 0.304 * sin(q), 2.35),
            (0.082, 0.094, 0.063),
            felt("bc7542"),
            11,
        )
    # A teddy bear tucked inside the sack.
    a = v(0.994, 0.171, 2.528)
    fur = felt("bd7849")
    g.ball(a, (0.216, 0.169, 0.186), fur, 20)
    g.ball(a + v(0, -0.143, -0.043), (0.101, 0.078, 0.084), felt("f0bb7b"), 16)
    g.ball(a + v(0, -0.209, -0.022), (0.039, 0.025, 0.026), dark, 12)
    for s in (-1, 1):
        g.ball(a + v(0.159 * s, 0, 0.119), 0.091, fur, 14)
        g.ball(a + v(0.166 * s, -0.049, 0.124), 0.055, felt("733d2a"), 11)
        g.ball(a + v(0.082 * s, -0.153, 0.023), 0.022, dark, 12)
        g.ball(a + v(0.079 * s, -0.171, 0.031), 0.006, glow("ffe0ae", 1), 8)
        g.ball(a + v(0.126 * s, -0.218, -0.163), (0.074, 0.112, 0.061), fur, 15)
        g.ball(
            a + v(0.124 * s, -0.308, -0.151), (0.049, 0.035, 0.031), felt("f3c38d"), 14
        )
    parcel(g, (-0.096, -0.117, 1.043), (0.611, 0.68, 0.501), 347)
    parcel(g, (-0.031, -0.096, 1.505), (0.466, 0.473, 0.409), 348)
    parcel(g, (-0.57, 0.31, 1.041), (0.341, 0.338, 0.322), 351)
    g.mesh("One more present", loc=pos)
    lamp(
        "Light on the runners",
        pos + v(-1.361, -1.672, 2.718),
        106,
        1.121,
        "ffb768",
        "AREA",
        at=pos + Z,
    )


def sorting_room():
    g = Geo()
    origin = v(24.71, 18.899, 0)
    shell(g, 7.61, 6.6, 3.81, 2.63, "9a2531", 724, True)
    roof(g, (0, 3.3, 0), 7.61, 6.6, 3.81, 2.63, 521, grand=True)
    for s in (-1, 1):
        window(g, (2.275 * s, 0, 1.806), 1.74, 2.07, 724 + s, grand=True, station=True)
        peppermint(g, (3.52 * s, -0.236, 0.03), 3.718, 0.102)
        lamp("Post room", origin + v(s * 2.54, -1.019, 1.57), 137, 1.21, "ff9840")
    door(g, 0, 2.77, 437)
    garland(g, (-3.746, -0.25, 3.582), (3.746, -0.25, 3.582), 0.282, 148, 4, 0.093)
    p = v(0, -0.169, 4.279)
    g.box(p, (4.449, 0.179, 0.935), wood("183e3b"), 0.089, n=3)
    for s in (-1, 1):
        g.box(
            p + v(0, -0.097, s * 0.399), (4.296, 0.052, 0.037), brass("d99941"), 0.016
        )
        g.star(p + v(s * 1.854, -0.117, 0), 0.149, 0.42, brass("d8b264"))
    lettering("POST", origin + p - Y * 0.138, 0.916, glow("ffdeb1", 1.5))
    # A sealed envelope over the door.
    p = v(0, -0.189, 5.37)
    g.box(p, (1.23, 0.107, 0.752), pelt(), 0.051)
    g.tube(
        [p + v(s * 0.581, -0.063, 0.295 if s else -0.064) for s in (-1, 0, 1)],
        0.024,
        brass("813a26"),
        6,
    )
    g.ball(p + v(0, -0.075, -0.044), (0.097, 0.039, 0.094), wood("ac1021"), 11)
    top = chimney(g, (1.847, 3.09, 4.209), 2.581, 637, 0.521)
    g.mesh("Letters to Santa", loc=origin)
    lamp(
        "Lit envelope",
        origin + v(-0.532, -1.967, 4.978),
        121,
        1.2,
        "ffc479",
        "AREA",
        at=origin + p,
    )
    g = Geo()
    # A short cast-iron pillar box with a brass slot.
    p = O
    g.lathe(
        p,
        [
            (0, 0.374),
            (0.092, 0.375),
            (0.187, 0.313),
            (1.32, 0.31),
            (1.369, 0.368),
            (1.439, 0.345),
            (1.527, 0.212),
            (1.57, 0.072),
        ],
        wood("ae1d23", axis=2),
        25,
        sub=3,
    )
    for h in [0.222, 0.883, 1.347]:
        g.hoop(p + Z * h, 0.318, 0.017, brass("d89532"))
    g.box(p + v(0, -0.314, 1.103), (0.486, 0.073, 0.162), brass("da9e44"), 0.02)
    g.box(p + v(0, -0.358, 1.114), (0.409, 0.016, 0.089), wood("24171b"), 0.01)
    g.ball(p + Z * 1.527, (0.381, 0.383, 0.132), snow(), 15, lump=0.124)
    g.star(p + v(0, -0.317, 0.641), 0.113, 0.454, brass("efaf41"), 8)
    g.mesh("Letters in the snow", loc=(26.883, 10.11, 0.04))
    return [(list(origin + top), 0.581)]


def verge():
    """A low fence and a procession of cloven hoofprints through new snow."""
    g = Geo()
    rng = random.Random(71054)
    for x, y, count in (
        (35.77, 9.29, 6),
        (53.41, 12.52, 7),
        (74.28, 13.613, 8),
        (96.1, 17.18, 9),
    ):
        old = None
        for j in range(count + 1):
            u = x + 1.937 * j
            q = y + 0.85 * sin(0.21 * u)
            p = v(u, q, level(u, q) - 0.071)
            tip = p + Z * rng.uniform(0.922, 1.062)
            g.plank(p, tip, 0.159, 0.146, wood("60392c", axis=2), 0.015)
            g.ball(tip, (0.162, 0.163, 0.104), snow(), 11, lump=0.212, seed=j)
            if old is not None:
                for k in (0.216, 0.578):
                    a, b = [pt - Y * 0.116 - Z * k for pt in (old, tip)]
                    g.plank(a, b, 0.128, 0.096, wood("815041"), 0.022)
                    crown(g, a + Z * 0.068, b + Z * 0.068, 0.088, seed=j + 88)
            old = tip
            if j in (2, 5, 6):
                rowan(g, p - Y * 0.686, rng.uniform(0.74, 1.35), int(u * 32))
    g.mesh("The lantern road")


def lantern_road():
    vents = sorting_room()
    verge()
    sleigh(v(11.569, 11.516, 0.026))
    lamp(
        "Rim on the toys",
        (13.372, 12.443, 4.117),
        182,
        1.13,
        "badbff",
        "AREA",
        at=(11.881, 11.516, 1.474),
    )
    g = Geo()
    snowman(g, (18.334, 10.88, 0.024))
    spruce_tub(g, (21.154, 10.153, 0.044), 196, 2.726)
    parcels(g, (23.256, 11.019, 0.058))
    for i in range(4):
        w = 0.407 + 0.071 * (i % 3)
        parcel(g, (14.186 + 0.663 * i, 10.677, 0.054 + w * 0.5), (w, 0.487, w), 120 + i)
    g.mesh("Outside the sorting office")
    # The little settlement is staggered in depth. Keep the woods behind it.
    forest = Forest()
    rng = random.Random(3212)
    u = rng.uniform
    for i in range(199):
        x = u(-52, 146)
        y = u(51, 83)
        forest.plant(
            (x, y, level(x, y) - 0.193), u(3.91, 8.456), i * 517, 2, u(0.852, 1.36)
        )
    for n, (x, y, h) in enumerate(
        [
            (-14.4, 17, 6.2),
            (-11.7, 16, 4.7),
            (-9.6, 15.3, 5.51),
            (-10.6, 12.7, 3.49),
            (5.7, 17, 5.41),
            (8.2, 15, 5.21),
            (16.2, 16, 5.41),
            (17, 14, 4.6),
            (20, 18, 5.36),
            (29.13, 17, 6.1),
            (30.78, 13, 4.92),
            (32.848, 18.22, 6.74),
            (35.1, 13, 4.2),
            (37.13, 16, 5.1),
            (40.86, 11, 3.8),
            (48.18, 13.43, 4.06),
            (54.79, 17.3, 5.7),
            (55, 15, 3.48),
            (59.77, 17.43, 4.91),
            (62.69, 19.176, 3.275),
            (70.887, 15.99, 3.84),
            (81.358, 19.54, 5.12),
            (82.91, 18.88, 3.73),
            (97.655, 24.88, 4.256),
            (119.432, 28.83, 3.362),
        ]
    ):
        forest.plant((x, y, level(x, y) - 0.118), h, 374 + n * 71, 1 if n % 3 else 0)
    for j in range(3):
        g = Geo()
        if not j:
            a, b = 35.65, 14.86
        elif j == 1:
            a, b = 60.81, 21.12
        else:
            a, b = 97, 39.17
        prev = None
        for i in range(6):
            x = a + i * (5.36 + 1.72 * j)
            y = b + (1.115 + 1.38 * j) * i
            p = v(x, y, level(x, y) - 0.039)
            light_standard(g, p)
            if prev is not None:
                chain(
                    g,
                    prev + Z * 2.555,
                    p + Z * 2.555,
                    0.37 + 0.534 * j,
                    417 + i + j * 13,
                )
            prev = p
        g.mesh("Hanging stars")
    settlement = [
        (-18, 41, -24, "a5262c"),
        (-25, 32, 8, "175051"),
        (11.59, 24, -12, "244453"),
        (18.69, 38, -12, "265452"),
        (34, 26, 14, "b12e24"),
        (43.4, 21.29, -12, "a52e28"),
        (52.9, 28, 28, "844433"),
        (57.58, 44, -31, "a97538"),
        (66.788, 33.54, -4, "b0392d"),
        (76.573, 39.473, 26, "8d3026"),
        (87.194, 33, -21, "195454"),
        (110.626, 47, 10, "b53628"),
    ]
    for i, (x, y, turn, paint) in enumerate(settlement):
        # Preserve the original Norwegian joinery. Translate the entire
        # cottage, including the candlelight and the top of the chimney.
        before = set(bpy.data.objects)
        built = []
        cottage(
            (-x, y, turn, 6.56, 7.15, 3.393 + 0.3 * (i % 3), paint, "star"),
            352 + i,
            built,
        )
        lift = float(level(x, y) - ground(-x, y))
        for ob in set(bpy.data.objects) - before:
            if ob.parent is None:
                ob.location.z += lift
        for pt, w in built:
            vents.append((list(Vector(pt) + Z * lift), w))
    for i in range(87):
        x = u(-29, 133)
        y = u(22, 46)
        if (
            any(
                abs(x - x0) < 6.2 and y0 - 3.67 < y < y0 + 10.6
                for x0, y0, _, _ in settlement
            )
            or -17 < x < 12
            and y < 32
        ):
            continue
        forest.plant(
            (x, y, level(x, y) - 0.163),
            u(3.68, 7.81),
            155 + i * 7,
            1 if y < 32 else 2,
            u(0.87, 1.25),
        )
    return vents
