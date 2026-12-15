"""Paint on the boards inside three of the tunnels.

Flat, cut-brush shapes in a restricted palette, like painted wooden boxes.
The panels share Pip's path tools. Stain, tool marks, wood grain, gaps,
shadows, lamps and the bevel of the frame belong to the 3D wall.
"""

from functools import lru_cache
from math import cos, pi, sin
from random import Random

import numpy as np
from icework import Glass, curve, linear

IVORY = "f4daac"
GILT = "f5b953"
OXIDE = "ca4834"
SPRUCE = "165454"
MIDNIGHT = "13263b"
LAGOON = "52958c"


def star(g, x, y, r, color=IVORY, rays=8):
    edges = np.arange(rays * 2) * pi / rays
    radii = np.where(np.arange(rays * 2) % 2, 0.378, 1.0) * r
    g.body(
        " ".join(
            ("L" if i else "M") + f"{x + k * cos(a):.2f} {y + k * sin(a):.2f}"
            for i, (k, a) in enumerate(zip(radii, edges))
        )
        + "Z",
        color,
        None,
    )


def night(g, sea):
    r = Random(1229 + sea)
    g.body(
        "M0 0L2400 0L2400 480L0 480Z",
        linear((0, 0), (0, 292), MIDNIGHT, SPRUCE if sea else "5d3948"),
        None,
    )
    if sea:
        for i in range(4):
            shift = i * 16
            with g.joint(0, shift):
                g.line(
                    "M0 173 C490 48 621 254 989 103 C1364 -44 1711 214 2400 82",
                    12 - 2 * i,
                    "70cbb169",
                )
    for i in range(150):
        x, y = r.uniform(13, 2387), r.uniform(21, 323)
        if i % 10 == 0:
            star(g, x, y, r.uniform(7, 14), GILT, 4)
        else:
            g.dot(x, y, r.uniform(0.9, 3.1), "fdd38ac4")
    for x in range(44, 2400, 220):
        star(g, x, r.uniform(55, 111), r.uniform(12, 25), r.choice([IVORY, GILT]))
    # The gold pinstripes continue around the ends in the wooden surround.
    for y in (10, 470):
        g.line(curve((0, y), (2400, y)), 4, GILT)


def fir(g, x, y, h, color):
    with g.joint(x, y, sx=h / 150):
        g.line("M0 1L0 -98", 7, MIDNIGHT)
        g.body(
            "M0 -150 Q-9 -117 -25 -102 L-13 -105 Q-20 -85 -38 -72 "
            "L-22 -74 Q-33 -49 -49 -40 L-28 -44 Q-41 -23 -57 -14 "
            "Q0 -6 57 -14 Q41 -26 28 -44 L49 -40 Q33 -51 22 -74 L38 -72 "
            "Q20 -85 13 -105 L25 -102 Q12 -117 0 -150Z",
            color,
            None,
        )
        g.line(
            "M0 -144 L0 -16 M-35 -24 L0 -41 L37 -24 M-28 -52 L0 -69 L28 -52 "
            "M-18 -85 L0 -96 L18 -85",
            2.6,
            "d5e3c0ac",
        )
        for a, b in ((-11, -77), (19, -45), (-26, -19), (6, -103)):
            g.dot(a, b, 3.2, GILT)


def roofs(g, x, y, scale, color):
    with g.joint(x, y, sx=scale):
        g.body("M-77 0L-77 -92L-21 -130L26 -92L26 0Z", color, IVORY, 3)
        g.body("M26 0L26 -92L77 -92L77 0Z", MIDNIGHT, IVORY, 3)
        g.body("M-86 -89L-22 -140L31 -140L89 -90L25 -90L-23 -126Z", IVORY, IVORY)
        for a in (-50, 4, 49):
            g.body(
                f"M{a - 12} -61L{a + 12} -61 L{a + 12} -33 L{a - 12} -33Z",
                GILT,
                IVORY,
                3,
            )
            g.line(curve((a, -61), (a, -33)), 3, OXIDE)
            g.line(curve((a - 12, -46), (a + 12, -46)), 3, OXIDE)
        star(g, -22, -97, 14, IVORY)


def stag(g, x, y, scale, angle):
    """A running hind. Counterpose the legs behind the chest and haunch."""
    with g.joint(x, y, angle, scale):
        for path in (
            "M-63 -2 Q-101 40 -117 12 L-145 35",
            "M69 -6 L91 24 L149 -4",
        ):
            g.line(path, 12, "b97848")
        g.body(
            "M-94 -13 Q-143 -40 -108 -85 Q-93 -65 -82 -48 "
            "Q-63 -45 -28 -53 Q32 -70 76 -51 Q88 -53 103 -69 "
            "Q110 -46 89 -32 Q99 -14 81 9 L108 37 L155 49 L161 62 L96 49 "
            "L54 19 Q40 12 27 13 Q-13 23 -57 14 L-105 36 L-163 11 L-170 0 "
            "L-108 20 Z",
            IVORY,
            MIDNIGHT,
            3.8,
        )
        g.body(
            "M-111 -63 Q-139 -58 -155 -73 L-169 -99 L-141 -101 "
            "Q-125 -124 -99 -112 Q-90 -124 -65 -121 Q-78 -103 -93 -103 "
            "L-82 -47 Q-92 -14 -116 -21Z",
            IVORY,
            None,
        )
        g.oval(-165, -97, 8, 6, MIDNIGHT)
        g.dot(-131, -96, 4, MIDNIGHT)
        g.line(
            "M-114 -109 Q-106 -142 -125 -170 M-114 -135 Q-88 -149 -78 -187 "
            "M-98 -149 L-89 -177 M-123 -160 L-143 -164 "
            "M-101 -111 Q-45 -139 -31 -174 M-66 -135 L-61 -154 "
            "M-45 -150 L-22 -153",
            6,
            GILT,
        )
        g.line("M-116 -51 L-85 -69 M-48 -44 Q-48 -12 -31 15", 11, OXIDE)
        g.dot(-115, -38, 7, GILT)
        g.line("M-44 -37 Q13 -46 59 -29 L79 -16", 4, OXIDE)
        g.dot(56, -30, 7, GILT)
        for i in range(5):
            g.dot(-15 + 11 * i, -36 - 2 * sin(i), 3.4, SPRUCE)


def sleigh(g):
    # The passenger meets the village, then the team, then the parcels.
    night(g, False)
    g.body(
        "M0 244 Q406 96 846 266 Q1046 315 1512 259 "
        "Q1810 141 2117 233 Q2321 297 2400 190 L2400 480L0 480Z",
        "4f7779",
        None,
    )
    g.body(
        "M0 305 C423 142 746 414 1265 331 Q1673 151 2400 292 L2400 480L0 480Z",
        "9fb7a6",
        IVORY,
        5,
    )
    for x, y, s in (
        (1537, 254, 45),
        (1622, 234, 62),
        (1800, 274, 103),
        (2277, 269, 165),
        (2175, 297, 116),
        (81, 277, 151),
    ):
        fir(g, x, y, s, SPRUCE)
    roofs(g, 1676, 256, 0.89, SPRUCE)
    roofs(g, 2112, 271, 1.11, OXIDE)
    roofs(g, 1935, 292, 0.86, OXIDE)
    g.body(
        "M0 210 Q322 360 562 304 C987 213 1214 395 1637 286 "
        "Q1916 234 2400 334 L2400 480 L0 480Z",
        MIDNIGHT,
        GILT,
        3,
    )
    g.body(
        "M0 349 Q368 273 772 362 C1184 477 1517 231 2046 344 "
        "Q2302 404 2400 272 L2400 480 L0 480Z",
        SPRUCE,
        "93cbb8",
        5,
    )
    g.body(
        "M0 365 Q356 322 799 394 C1283 479 1515 326 1942 396 "
        "Q2318 478 2400 320 L2400 455 L0 455Z",
        IVORY,
        IVORY,
    )
    for i, (x, h) in enumerate(
        (
            (75, 287),
            (229, 209),
            (321, 145),
            (1779, 213),
            (2139, 184),
            (2221, 321),
            (2331, 240),
        )
    ):
        fir(g, x, 398 + 24 * cos(x), h, SPRUCE if i % 2 else MIDNIGHT)
    g.line("M492 238 Q955 333 1312 252 Q1436 248 1512 267", 5, GILT)
    stag(g, 628, 258, 1.004, -0.083)
    stag(g, 1039, 275, 0.89, 0.089)
    with g.joint(1431, 281, -0.07):
        g.line(
            "M-190 46 C-213 37 -226 89 -151 89 L155 89 M-102 36L-71 85 M98 33L88 85",
            11,
            GILT,
        )
        for x, h, tone in ((-73, 81, IVORY), (2, 142, OXIDE), (78, 94, "4aa192")):
            g.body(
                f"M{x - 36} 0L{x - 36} {-h}L{x + 36} {-h}L{x + 36} 0Z", tone, GILT, 4
            )
            g.line(curve((x, -h), (x, 0)), 9, GILT)
            with g.joint(x, -h):
                g.line("M0 0 C-64 -37 -17 -48 0 0 C24 -55 57 -31 0 0", 6, GILT)
        g.body(
            "M-177 -25 Q-143 39 0 -3 Q136 -15 118 -72 Q212 -83 183 -56 "
            "Q121 -22 143 50 L-81 58 Q-147 45 -177 -25Z",
            OXIDE,
            GILT,
            6,
        )
        for x in (-69, 0, 75):
            star(g, x, 25, 19)


def humpback(g, x, y, scale, angle):
    with g.joint(x, y, angle, scale):
        whale = (
            "M-309 -15 C-236 -99 -48 -129 97 -30 Q216 49 264 -57 "
            "Q226 -70 191 -125 Q241 -136 282 -84 Q319 -133 375 -114 "
            "Q334 -65 294 -52 C247 121 -210 197 -309 -15Z"
        )
        g.body(whale, "397d81", IVORY, 5)
        with g.clip(whale):
            g.body("M-324 -23 C-133 39 6 50 238 13 Q-24 236 -310 101Z", IVORY, None)
            for i in range(8):
                x0 = i * 33 - 301
                g.line(
                    curve((x0, -14 + i * 7), (x0 + 53, 98), (x0 + 261, 133)),
                    3,
                    "837762",
                )
        g.line("M-305 -12 Q-202 30 -144 6", 4, MIDNIGHT)
        g.dot(-158, -11, 11, MIDNIGHT)
        g.dot(-160, -14, 4, IVORY)
        g.body("M-76 17 Q109 25 92 125 Q17 116 -76 17Z", "237680", IVORY, 4)
        for a, b in ((-43, -43), (45, -29), (138, 16)):
            star(g, a, b, 24 if a == -43 else 16, GILT)


def sound(g):
    night(g, True)
    g.body("M0 182 Q279 42 681 227 L768 264 L0 331Z", "4c8087", IVORY, 6)
    with g.joint(337, 244, sx=1.03):
        g.body("M-56 0L-33 -135L33 -135L54 0Z", IVORY, IVORY)
        g.body(
            "M-34 -111L39 -90L43 -65L-38 -87Z M-44 -55L46 -33L52 -8L-47 -24Z",
            OXIDE,
            None,
        )
        g.body("M-31 -135L-31 -171L31 -171L31 -135Z", GILT, MIDNIGHT, 5)
        g.body("M-48 -168L0 -201L48 -168Z", OXIDE, IVORY, 3)
        g.body("M33 -155 L448 -113 L422 -48Z", "f3bc695d", None)
    g.body(
        "M0 212 Q263 273 600 207 Q967 169 1422 230 Q1811 267 2400 208 "
        "L2400 454 L0 454Z",
        "276874",
        LAGOON,
        8,
    )
    for row in range(3):
        for x in range(0, 2600, 207):
            with g.joint(x - row * 42, 255 + row * 41 + 18 * sin(x)):
                g.body(
                    "M-81 57Q-16 -49 62 -35C6 -31 11 40 80 12L184 112L-81 108Z",
                    ("204a63", "203b4d", MIDNIGHT)[row],
                    None,
                )
                g.line(
                    "M-81 57 Q-16 -49 62 -35 C6 -31 11 40 80 12",
                    5,
                    ("5ab1ae", "74afb3", "88c4bf")[row],
                )
    humpback(g, 1569, 244, 1.25, -0.05)
    humpback(g, 921, 277, 0.636, 0.16)
    with g.joint(1340, 178):
        g.line(
            "M0 0 C0 -66 -41 -58 -74 -58 M8 0Q16 -74 78 -81 M3 -24 L-3 -99", 6, "b0d4c4"
        )
        for x, y in ((-82, -67), (84, -91), (-3, -117)):
            star(g, x, y, 18, GILT, 6)
    for x in range(-5, 2450, 98):
        with g.joint(x, 417 + 5 * cos(x)):
            g.line("M-14 0 Q16 -26 36 -10 Q68 11 85 -1 M-13 14 Q13 -9 42 8", 5, GILT)


def rosette(g):
    """An eight-point snow rose in concentric rings of leaf scrolls."""
    for r, c in (
        (235, MIDNIGHT),
        (215, GILT),
        (205, OXIDE),
        (195, SPRUCE),
        (136, MIDNIGHT),
    ):
        g.dot(0, 0, r, c)
    for k in range(8):
        with g.joint(a=k * pi / 4):
            g.body("M0 -187Q41 -149 0 -123Q-41 -149 0 -187Z", LAGOON, IVORY, 5)
            g.line("M0 -163L0 -63 M-37 -113L0 -81L37 -113", 8, IVORY)
            for side in (-1, 1):
                with g.joint(sx=side, sy=1.0):
                    g.line(
                        "M23 -143 C39 -182 83 -154 61 -140 C51 -134 48 -141 50 -147",
                        7,
                        GILT,
                    )
            g.dot(0, -145, 7, OXIDE)
    star(g, 0, 0, 101, GILT)
    star(g, 0, 0, 66, OXIDE)
    g.dot(0, 0, 18, IVORY)


@lru_cache(maxsize=1)
def boards():
    panel = Glass((0, 0, 2400, 1440), samples=2)
    for row, design in enumerate((sleigh, sound)):
        with panel.joint(0, 480 * row), panel.clip("M0 0L2400 0L2400 480L0 480Z"):
            design(panel)
    with panel.joint(1200, 1200):
        rosette(panel)
    return np.ascontiguousarray(panel.data[:, :, :3])
