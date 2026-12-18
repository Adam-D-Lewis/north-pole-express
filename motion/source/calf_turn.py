"""B32. Draw the other side of the B17 calf as it wheels in the air.

The chin, skull, chest and feet arrive at the new heading at different
times. Draw the features around those joints. In both profiles the usual
B17 drawing is used directly.
"""

from math import atan2, cos, hypot, sin

import skia as sk
from fawn import POLL, WARM, ear, eye_detail, head
from frost_calf import HEAD, along, barrel, hoofprint, minus, neck, velvet
from icework import LIGHT, PALE, PEARL, SILK, curve, ease, radial


def tines(p, q, u):
    # The far velvet antler comes out from behind its twin. The two fans
    # have matching tips in the drawing that looks out at the audience.
    def tip(a, b, c, d):
        return along((a, b), (c, d), u)

    with p.joint(232, 185, q["twitch"] * 0.23 * (1 - u)):
        for i, (stem, w) in enumerate(
            (
                (
                    curve(
                        tip(-14, -1, -25, 0),
                        tip(-7, -65, -56, -58),
                        tip(70, -64, -107, -58),
                        tip(65, -137, -103, -130),
                    ),
                    12,
                ),
                (
                    curve(
                        tip(15, -54, -66, -49),
                        tip(-1, -68, -58, -69),
                        tip(9, -100, -63, -91),
                    ),
                    6.4,
                ),
                (
                    curve(
                        tip(53, -95, -95, -85),
                        tip(87, -93, -119, -81),
                        tip(107, -118, -139, -109),
                    ),
                    7.8,
                ),
                (
                    curve(
                        tip(6, 9, 25, 0),
                        tip(54, -67, 56, -58),
                        tip(163, -10, 107, -58),
                        tip(178, -117, 103, -130),
                    ),
                    13.8,
                ),
                (
                    curve(
                        tip(85, -36, 66, -49),
                        tip(112, -45, 58, -69),
                        tip(113, -78, 63, -91),
                    ),
                    8.5,
                ),
                (
                    curve(
                        tip(153, -63, 95, -85),
                        tip(193, -54, 119, -81),
                        tip(219, -90, 139, -109),
                    ),
                    8.6,
                ),
            )
        ):
            p.taper(stem, w, PEARL, 1.9)
            p.feather(stem, 11 if i in (0, 3) else 9, 2.8, 771 + i, 11, 0, SILK)
        for end in (
            tip(65, -137, -103, -130),
            tip(178, -117, 103, -130),
            tip(219, -90, 139, -109),
        ):
            p.dot(*end, 2.6, LIGHT)


def cheek(p, q, u):
    """u is the visible fraction of the other side of the face."""

    def at(a, b, c, d):
        return along((a, b), (c, d), u)

    tines(p, q, u)
    far = ease(0.24, 0.86, u)
    if far:
        ear(p, q, 189 - 7 * u, 195 + 15 * u, -1, far * 0.92)
    ear(p, q, 261 + 21 * u, 210, 1, 1 - 0.08 * u)
    top = curve(
        at(271, 214, 299, 214),
        at(269, 172, 295, 147),
        at(216, 142, 213, 144),
        at(177, 174, 182, 174),
    )
    top.cubicTo(
        *at(155, 193, 172, 184), *at(140, 190, 166, 197), *at(111, 187, 165, 214)
    )
    bottom = curve(
        at(111, 187, 165, 214), at(98, 226, 161, 246), at(151, 237, 202, 266)
    )
    bottom.cubicTo(
        *at(193, 252, 219, 278), *at(195, 279, 245, 278), *at(241, 254, 262, 266)
    )
    bottom.quadTo(*at(266, 248, 303, 246), *at(271, 214, 299, 214))
    outline = sk.Path(top).addPath(bottom, sk.Path.kExtend_AddPathMode).close()
    p.body(
        outline,
        radial(159 + 73 * u, 220, 114, "d9d2cdda", "96a5c3e4", "414e71e2", "243657be"),
        None,
    )
    with p.clip(outline):
        p.oval(
            230 + 2 * u,
            225,
            69,
            66,
            radial(211 + 21 * u, 211, 60, "23334bf4", "374361b5", "39406800"),
        )
        p.oval(
            183 + 49 * u,
            169,
            80,
            34,
            radial(191 + 41 * u, 154, 61, "fff4dcdf", "e4d3c700"),
        )
        p.oval(
            153 + 79 * u,
            235 + 14 * u,
            50,
            28,
            radial(130 + 102 * u, 236 + 13 * u, 65, "fff6def8", "ffdea589", "ffddcd00"),
        )
        p.dust((105, 155, 194, 123), 641, 167, size=1.45)
        with p.joint(203 + 61 * u, 204, 0, 1 - 0.116 * u, 1):
            p.c.translate(-203, -204)
            eye_detail(p, q)
        visible = ease(0.27, 0.94, u)
        if visible:
            with p.joint(129 + 71 * u, 204, 0, -0.884 * visible, 1):
                p.c.translate(-203, -204)
                eye_detail(p, q)
    p.feather(top, 7, 4.5, 348, 7.6, -1, PEARL)
    p.feather(bottom, 8, 3.6, 655, 6.9, 1, PEARL)
    p.feather(
        curve(at(186, 233, 254, 246), at(232, 252, 277, 248), at(259, 215, 288, 223)),
        8,
        1.85,
        696,
        7,
        0,
        PALE,
    )
    # Move the whole muzzle on the same arc as the bite point. The tuft
    # stays below the smile when the calf faces the audience.
    x, y = at(122, 219, 232, 270)
    p.taper(
        curve(
            (x - 7 - 9 * u, y - 2 - 9 * u),
            (x + 21 - 21 * u, y + 13 - 11 * u),
            (x + 42 - 26 * u, y + 1 - 12 * u),
        ),
        3.1,
        "252339",
    )
    p.taper(
        curve(
            (x - 3 - 10 * u, y + 4 - 10 * u),
            (x + 11 - 11 * u, y + 18 - 14 * u),
            (x + 44 - 31 * u, y + 9 - 15 * u),
        ),
        3.9,
        WARM,
    )
    with p.joint(x - 3 + 3 * u, y - 27, 0, 1 + 0.28 * u, 1):
        p.c.translate(-119, -192)
        p.body(
            "M108 185 Q123 175 132 190 Q133 200 114 205 Q104 198 108 185 Z",
            radial(113, 184, 23, "735244", "271f29", "060e22"),
            PEARL,
            2.3,
        )
        p.dot(114, 186, 3, LIGHT)


def face(p, q):
    facing = cos(q["heading"])
    with p.joint(*q["poll"], q["tilt"] * facing, HEAD if facing >= 0 else -HEAD, HEAD):
        p.c.translate(-POLL[0], -POLL[1])
        if abs(facing) > 0.9999:
            head(p, q, antlers=velvet)
        else:
            cheek(p, q, 1 - abs(facing))


def paint(p, q):
    c, s = cos(q["yaw"]), sin(q["yaw"])
    side = 1 if c >= 0 else -1
    mid = q["mid"]

    def local(pt):
        return (2 * mid - pt[0], pt[1]) if side < 0 else pt

    with p.joint(mid, 0, 0, side, 1):
        p.c.translate(-mid, 0)
        profile = {
            **q,
            "center": local(q["center"]),
            "poll": local(q["poll"]),
            "throat": local(q["throat"]),
        }
        chains = [([local(pt) for pt in pts], h, n, b) for pts, h, n, b in q["limbs"]]
        # Front hooves come toward us as the pelvis turns away.
        frontal = ease(0.87, 0.21, abs(c))
        if abs(c) < 0.55:
            chains = [(points, h, not back, back) for points, h, near, back in chains]
        chains.sort(key=lambda v: (v[2], not v[3]))
        for chain in chains[:2]:
            hoofprint(p, chain, frontal)
        if abs(c) > 0.99999:
            barrel(p, profile)
        else:
            width = hypot(c, 0.416 * s)
            with p.joint(mid, q["height"], q["pitch"] * abs(c), width, 1):
                barrel(p, {**q, "center": (-51, 0), "pitch": 0}, frontal)
        dx, dy = minus(profile["poll"], profile["throat"])
        neck(p, {**profile, "neck": atan2(dx, -dy)}, frontal)
        for chain in chains[2:]:
            hoofprint(p, chain, frontal)
    face(p, q)
