"""Hoarfrost calf, poised in midair. The last nuzzle is keyed to Pip's glove."""

from math import hypot, sin

import skia as sk
from icework import (
    COLD,
    GREY,
    LIGHT,
    PALE,
    PEARL,
    SILK,
    Glass,
    bump,
    curve,
    ease,
    keys,
    linear,
    radial,
    turn,
)
from pip_frost import pose

DEER_BOX = (396, 216, 566, 445)
SIZE = 0.406
SEED = (676, 451)
CHEST = (218, 394)
POLL = (232, 233)
NECK = (217, 342)
NOSE = (117, 193)


def deer_pose(t):
    awake = ease(11.31, 11.77, t)
    shake = bump(t, 12.32, 0.34) * sin(17.0 * (t - 12.06))
    flop = bump(t, 12.41, 0.39) * sin(17.0 * (t - 12.17))
    leap = ease(12.48, 13.99, t)
    lift = bump(t, 13.24, 0.35)
    tuck = bump(t, 12.78, 0.23)
    nudge = bump(t, 14.14, 0.27)
    pitch = keys(
        t,
        (11.45, 0.0),
        (12.16, 0.044),
        (12.85, -0.15),
        (13.25, 0.14),
        (13.92, -0.09),
        (14.4, -0.065),
        (15.0, 0.03),
    )
    tilt = (
        keys(
            t,
            (11.39, 0.0),
            (11.93, 0.18),
            (12.66, -0.15),
            (13.16, 0.05),
            (13.95, -0.21),
            (14.33, -0.26),
            (14.76, 0.015),
            (15.0, 0.06),
        )
        + 0.183 * shake
    )
    bend = (
        keys(
            t,
            (11.45, 0.0),
            (11.89, 0.15),
            (12.8, -0.27),
            (13.24, -0.064),
            (13.98, -0.38),
            (14.31, -0.37),
            (14.82, -0.22),
            (15.0, -0.19),
        )
        + 0.068 * flop
    )
    twitch = (
        0.18 * flop
        + 0.17 * bump(t, 11.86, 0.1)
        - 0.12 * bump(t, 12.87, 0.12)
        + 0.22 * bump(t, 14.61, 0.17)
    )
    blink = ease(10.29, 10.8, t) * (1 - max(bump(t, 12.27, 0.099), bump(t, 14.12, 0.138)))
    x = SEED[0] + 7 * awake - 126 * leap + 15 * ease(14.29, 14.91, t)
    y = SEED[1] - 7 * awake + 26 * tuck - 29 * lift + 45 * leap + 4.3 * awake * sin(t * 6.4)

    # Forward kinematics from rib cage to nose. Match the moving fingertips
    # during contact, then release into the little upward nod.
    def swivel(pt, angle, pin):
        return turn((pt[0] - pin[0], pt[1] - pin[1]), angle, pin)

    def relative(pt):
        u, v = swivel(swivel(pt, tilt, POLL), bend, NECK)
        return turn(((u - CHEST[0]) * SIZE, (v - CHEST[1]) * SIZE), pitch)

    dx, dy = relative(NOSE)
    finger = pose(t)["target"]
    weight = ease(13.46, 13.96, t) * (1 - ease(14.32, 14.93, t))
    x += weight * (finger[0] + 4.0 - x - dx)
    y += weight * (finger[1] - 4.0 + 2.0 * nudge - y - dy)
    nose = (x + dx, y + dy)
    return locals()


def appendage(p, points, radii, hoof, near, seed):
    """Tapered articulated segments, rounded elbows, pasterns and split hooves."""
    bright = PEARL if near else PALE
    # Smooth the two contours of a limb about its moving joint centres.
    sides = []
    for sign in (-1.0, 1.0):
        pts = []
        for i, ((x, y), r) in enumerate(zip(points, radii)):
            a = points[max(0, i - 1)]
            b = points[min(i + 1, len(points) - 1)]
            dx, dy = b[0] - a[0], b[1] - a[1]
            f = r * sign / max(0.01, hypot(dx, dy))
            pts.append((x - dy * f, y + dx * f))

        def blend(a, b, u):
            return (a[0] * (1 - u) + b[0] * u, a[1] * (1 - u) + b[1] * u)

        a, b, c, d = pts
        side = curve(a, blend(a, b, 0.65))
        side.quadTo(*b, *blend(b, c, 0.36)).lineTo(*blend(b, c, 0.69)).quadTo(
            *c, *blend(c, d, 0.34)
        )
        side.quadTo(*blend(c, d, 0.73), *d)
        sides.append(side)
    area = sk.Path().addPath(sides[0])
    rev = sk.Path().reverseAddPath(sides[1])
    area.addPath(rev, sk.Path.kExtend_AddPathMode).close()
    p.body(area, linear(points[0], points[-1], "2f4a6200", "5166907f", "ebd8bc77"), None)
    for j, edge in enumerate(sides):
        ink = linear(points[0], points[1], "fff0d300", bright, bright)
        p.feather(
            edge, 12 if near else 9, 3.7 if near else 3.1, seed + j, 7.6, 2 * j - 1, ink, trim=False
        )
    p.feather(curve(*points[:3]), 11, 2.6, seed, 8, 0, PALE, 1)
    p.feather(curve(points[-2], points[-1]), 8, 1.8, seed + 2, 8, 0, PALE)
    p.grains(sides[0], 48, seed, 1.42)
    with p.joint(*points[-1], hoof):
        p.body(
            "M-10 1 Q-9 18 0 31 Q9 21 11 1 Q-1 -8 -10 1 Z",
            linear((-11, 0), (11, 0), "e9c3a8b3", "674f63da", "f2cbadbb"),
            bright,
            3.0,
        )
        p.taper("M1 24 L2 7", 2.1, PEARL)


def legs(p, q, near):
    t = q["t"]
    stride = sin(8.0 * (t - 12.21) + (0.0 if near else 2.64)) * q["awake"]
    fold = q["tuck"]
    land = ease(13.36, 14.0, t)
    spring = q["lift"]
    # Foreleg folds at the carpus, the far leg reaching ahead on alternate beats.
    if near:
        knee = (
            83 - 37 * spring + 13 * stride + 66 * land,
            422 + 14 * stride + 49 * fold + 85 * land,
        )
        hoof = (
            150 - 100 * spring + 37 * stride + 28 * land,
            513 - 8 * stride - 17 * fold + 91 * land,
        )
        shoulder = (227, 416)
        h = -0.61 + spring * 0.65 + 0.11 * stride + 0.49 * land
    else:
        knee = (68 + 18 * stride + 62 * land, 358 + 15 * stride + 52 * fold + 126 * land)
        hoof = (36 + 18 * stride + 51 * land + 29 * spring, 455 + 14 * stride + 125 * land)
        shoulder = (206, 398)
        h = -0.2 + 0.12 * stride + 0.45 * land

    def joint(a, b, f, dx, dy):
        return (a[0] + (b[0] - a[0]) * f + dx, a[1] + (b[1] - a[1]) * f + dy)

    front = [shoulder, joint(shoulder, knee, 0.67, -3, -10 + 21 * land), knee, hoof]
    # Hip, stifle, hock, fetlock. The rear pair gather at the bottom of the hop.
    d = fold * 0.72 + land
    if near:
        leg = [
            (426, 421),
            (473 - 58 * d + 14 * stride, 472 + 30 * d),
            (559 - 70 * d + 10 * stride, 488 + 55 * d - 13 * spring),
            (634 - 173 * d + 33 * stride, 572 + 47 * d - 42 * spring),
        ]
    else:
        leg = [
            (459, 386),
            (514 - 74 * d, 445 + 24 * d),
            (597 - 50 * d + 20 * stride, 465 + 81 * d - 28 * spring),
            (680 - 127 * d + 21 * stride, 547 + 48 * d - 41 * spring),
        ]
    appendage(p, leg, [42, 26, 12, 8], -0.84 + 0.62 * d + 0.18 * stride, near, 418 + int(near))
    appendage(p, front, [24, 12, 11, 8], h, near, 50 + int(near))


def head(p, q, *, antlers=None):
    # The distal tines and ear tips lag slightly during the head shake.
    with p.joint(232, 185, q["twitch"] * 0.23):
        if antlers:
            antlers(p)
        else:
            full_antlers(p)
    features(p, q)


def full_antlers(p):
    for k, (branch, w, h) in enumerate(
        [
            ("M-11 8 C10 -32 20 -58 59 -84 Q94 -101 83 -139", 9, 19),
            ("M18 -51 Q-5 -72 24 -94", 5.0, 13),
            ("M43 -73 Q106 -50 122 -98", 5.2, 16),
            ("M83 -119 Q83 -135 101 -140", 3.5, 8.0),
            ("M7 6 Q42 -63 141 -46 Q215 -32 222 -117", 10.0, 24),
            ("M23 -19 C46 -63 94 -68 125 -51", 5.2, 12),
            ("M100 -50 Q142 -51 154 -86", 4, 16),
            ("M134 -44 Q212 -31 247 -63", 5.7, 16),
            ("M207 -72 Q244 -73 252 -100", 4.6, 13),
            ("M193 -59 Q219 -122 206 -132", 4.7, 14),
        ]
    ):
        p.feather(branch, h, w, 211 + k, 10.3, 0, PEARL if k >= 4 else SILK, 1)
        p.grains(branch, 35, 14 + k, 1.65)


def ear(p, q, x=261, y=210, side=1, width=1):
    with p.joint(x, y, side * q["twitch"], side * width, 1):
        p.body(
            "M-15 -3 C35 -19 51 -51 138 -27 C85 5 68 49 -4 10 Z",
            linear((59, -33), (65, 18), "eac6acbc", "17284acc", "e9baa79f"),
            PEARL,
            4.1,
        )
        p.taper("M15 6 C85 29 101 -46 31 -9", 4.2, SILK)
        p.taper("M0 2 Q42 -12 69 -3", 4.5, WARM)
        p.feather("M-2 11 C64 57 96 -6 137 -26", 10, 4.0, 240, 7.0, -1, PEARL)
        p.feather("M-10 1 C61 -54 80 -36 136 -29", 8, 4.0, 243, 8.0, 0, SILK)


def features(p, q):
    ear(p, q)
    silhouette = "M271 214 C269 172 216 142 177 174 C155 193 140 190 111 187 Q98 226 151 237 C193 252 195 279 241 254 Q266 248 271 214 Z"
    p.body(silhouette, radial(159, 220, 114, "d9d2cdda", "96a5c3e4", "414e71e2", "243657be"), None)
    with p.clip(silhouette):
        p.oval(230, 225, 69, 66, radial(211, 211, 60, "23334bf4", "374361b5", "39406800"))
        p.oval(183, 169, 80, 34, radial(191, 154, 61, "fff4dcdf", "e4d3c700"))
        p.oval(153, 235, 50, 28, radial(130, 236, 65, "fff6def8", "ffdea589", "ffddcd00"))
        p.dust((105, 155, 170, 116), 641, 167, size=1.45)
    p.feather("M118 188 C189 201 174 121 256 184", 7, 4.5, 348, 7.6, -1, PEARL)
    p.feather("M109 192 Q107 226 150 235 Q213 282 246 251", 8, 3.6, 655, 6.9, 1, PEARL)
    p.feather("M186 233 Q232 252 259 215", 8, 1.85, 696, 7, 0, PALE)
    p.taper("M115 217 Q143 232 164 220", 3.1, "252339")
    p.taper("M119 223 Q133 237 166 228", 3.9, WARM)
    p.body(
        "M108 185 Q123 175 132 190 Q133 200 114 205 Q104 198 108 185 Z",
        radial(113, 184, 23, "735244", "271f29", "060e22"),
        PEARL,
        2.3,
    )
    p.dot(114, 186, 3.0, LIGHT)
    eye_detail(p, q)


def eye_detail(p, q):
    lid = q["blink"]
    eye = curve((181, 208), (191, 218 - 39 * lid), (214, 217 - 32 * lid), (228, 211))
    eye.quadTo(205, 222, 181, 208).close()
    if lid > 0.04:
        p.body(eye, "f9e7d6", None)
        with p.clip(eye):
            p.oval(201, 204, 14, 16, radial(196, 214, 18, "6a91a1", "1c3557", "0b1629"))
            p.oval(199, 204, 10, 12, "0a1424")
            p.dot(195, 201, 4.0, LIGHT)
            p.dot(207, 210, 1.9, PEARL)
    p.line(
        curve((181, 208), (191, 218 - 39 * lid), (214, 217 - 32 * lid), (229, 211)), 4.7, "151729"
    )
    p.taper("M221 205 Q229 212 239 202", 3.9, "0a192e")
    p.taper("M186 202 Q202 167 231 201", 5.4, PEARL)
    p.taper("M195 218 Q211 228 230 214", 3.2, COLD)
    for x, y in [(229, 224), (233, 230), (220, 230), (168, 203)]:
        p.dot(x, y, 1.84, LIGHT)


WARM = "ffe0bb"


def body(p, q):
    with p.joint(481, 350, 0.27 * sin(12 * q["t"]) * q["awake"] - 0.35 * q["lift"]):
        p.body("M-39 -9 Q44 4 49 -39 Q64 -1 3 14 Z", GREY, None)
        p.feather("M-39 -9 Q44 4 49 -39", 16, 4.6, 60, 9, 0, PEARL, 2)
        p.feather("M3 14 Q42 14 56 -22", 10, 4, 20, 6, 0, SILK)
    torso = "M167 328 C117 374 164 461 237 465 C339 484 359 404 429 463 L501 467 Q540 375 453 341 C376 321 323 388 244 321 Z"
    p.body(
        torso, linear((294, 333), (301, 461), "abb7de9b", "162c4c73", "0e213b7c", "887d919a"), None
    )
    with p.clip(torso):
        for i, stem in enumerate(
            [
                "M180 408 Q246 448 253 385 Q251 359 227 375",
                "M283 442 Q312 428 302 397 Q296 378 276 386",
                "M389 406 Q358 408 339 442",
                "M348 455 C373 415 404 438 456 447",
                "M442 434 C395 389 437 335 464 370 Q481 392 457 393",
                "M493 432 Q486 398 462 410 Q441 424 468 449",
                "M216 449 Q234 442 220 401",
                "M441 362 Q390 353 364 369",
                "M419 403 C434 357 390 366 397 395",
            ]
        ):
            p.feather(stem, 13, 2.5, i * 74, 8, 0, PALE, 1)
        p.dust((140, 333, 374, 146), 1175, 899, size=1.48)
    p.feather("M249 322 C301 392 378 320 446 338 Q512 346 523 417", 14.0, 4.5, 818, 8, 0, PEARL, 2)
    p.feather("M185 441 C295 539 350 381 446 473", 13, 3.8, 639, 8, 0, PEARL, 1)
    p.feather("M193 399 C196 502 352 334 396 381", 18, 4.3, 305, 8, 0, PEARL, 2)
    with p.joint(*NECK, q["bend"]):
        p.c.translate(-NECK[0], -NECK[1])
        p.body(
            "M182 235 C205 285 110 324 160 413 Q200 455 273 418 C341 379 224 356 272 220 Z",
            linear((164, 343), (284, 321), "e0c6adad", "3146668e", "17355474", "92a4ce87"),
            None,
        )
        p.feather("M180 232 C204 287 103 353 182 427", 14.0, 5.4, 864, 8.0, 0, PEARL, 1)
        p.feather("M274 205 Q226 317 298 355", 13, 4.5, 646, 7.7, 0, SILK, 1)
        p.feather("M268 245 C201 310 137 364 206 433", 17, 3.6, 55, 9, 0, SILK, 2)
        p.feather("M180 398 C180 328 283 339 268 405", 16, 3.4, 356, 9, 0, PALE, 1)
        p.feather("M229 288 Q247 324 254 340", 13, 2.4, 486, 8, 0, PALE, 1)
        p.grains("M188 274 Q119 378 188 427", 98, 384, 1.9)
        with p.joint(*POLL, q["tilt"]):
            p.c.translate(-POLL[0], -POLL[1])
            head(p, q)


def draw_fawn(t):
    p = Glass(DEER_BOX)
    q = deer_pose(t)
    with p.joint(q["x"], q["y"], q["pitch"], SIZE):
        p.c.translate(-CHEST[0], -CHEST[1])
        legs(p, q, False)
        body(p, q)
        legs(p, q, True)
    return p
