"""Pip's glass puppet. Chest, head, hat, elbows, eyes and boots have their own pivots.

The local model sheet uses a 786-unit floor line. Rime branches are grown
along garment seams, with warmer edges on the lamp side of the glass.
"""

from math import atan2, cos, hypot, pi, sin
from random import Random

from icework import (
    COLD,
    FINE,
    GREY,
    LIGHT,
    PALE,
    PEARL,
    SHADOW,
    SILK,
    Glass,
    bump,
    curve,
    ease,
    keys,
    linear,
    path,
    radial,
    turn,
)

PIP_BOX = (132, 222, 456, 445)
ORIGIN = (375.0, 619.0)
UNIT = 0.422
WARM = "ffdbbc"
SUGAR = "ffebd9"
MILK = "ffe8d3c4"
LACE = "ffdfcc96"


def eye(p, x, y, sx, sy, gaze, lift, lid, brow):
    with p.joint(x, y, 0, sx, sy):
        # The cheek pushes up into the lower lid. Blink arcs shut from above.
        p.oval(-2, -7, 33, 33, radial(-4, -9, 34, "22142e9a", "60344128", "462c3600"))
        rise = 29.0 * lid
        opening = curve((-21, 11), (-18, 4 - rise * 1.56), (7, -2 - rise * 1.5), (20, 6))
        opening.quadTo(3, 6, -21, 11).close()
        if lid > 0.075:
            p.body(opening, linear((0, -21), (0, 9), "836971", "f9daca", "fff0db"), None)
            with p.clip(opening):
                u = 4 + gaze * 6.5
                v = -1 + lift * 5.0
                p.oval(
                    u, v, 12.6, 18, radial(u + 4, v + 9, 17, "609ac0", "244a76", "0a1931"), "0d1527", 1.6
                )
                p.oval(u + 0.5, v - 1, 8.1, 14, "091732")
                p.dot(u + 2.4, v - 5, 4.1, LIGHT)
                p.dot(u - 3.0, v + 6.0, 1.44, "ceeaff")
        lash = curve((-21, 11), (-18, 4 - rise * 1.56), (7, -2 - rise * 1.5), (20, 6))
        p.line(lash, 3.85, "291f32")
        p.taper(curve((-19, 9), (-23, 13), (-29, 8)), 3.2, "301e32")
        p.line(curve((-20, 13), (0, 6), (18, 8)), 1.5, "ffe7d289")
        with p.joint(0, brow * 0.78):
            p.taper("M-27 -30 Q-14 -53 8 -42", 5.3, "573e4dee")
            p.taper("M-23 -35 Q-10 -50 7 -43", 1.7, PEARL)


def expression(p, q):
    face = path(
        "M345 272 C341 222 365 171 428 168 C488 166 515 206 519 254 Q520 266 528 273 C546 293 531 328 500 351 Q472 374 421 362 Q348 351 345 272 Z"
    )
    p.body(face, radial(475, 312, 131, "ffefd9fa", "ffe0c7fb", "bd948ccf", "243352bb"), "ffe4c5ba", 3.0)
    with p.clip(face):
        p.oval(401, 241, 138, 104, radial(410, 201, 136, "101838eb", "28365489", "43526d00"))
        p.oval(482, 345, 52, 23, radial(482, 345, 44, "fff8dfac", "ffe9df00"))
        p.oval(486, 290, 55, 92, radial(486, 273, 59, "fff7dcd8", "ffe9da00"))
        p.oval(400, 335, 58, 66, radial(400, 326, 61, "4d446c96", "31345900"))
        # Fine frost crystals in the shade of the fringe.
        p.dust((346, 192, 183, 179), 1657, 501, ("252c4588", "fff9dbb9", "feeacb92", "f6e8f564"), 1.42)
        p.dust((365, 268, 164, 101), 249, 531, (SILK, COLD, LIGHT), 1.48)
        with p.joint(q["yaw"] * 9, q["nod"] * 3.1):
            eye(p, 449, 281, 0.96, 1.0, q["look"], q["look_y"], q["blink"], q["brow"])
            eye(p, 504, 265, 0.60, 0.86, q["look"], q["look_y"], q["blink"], -q["brow"] * 0.5 + 1)
            # Two raised cheekbones, a dimple, mica freckles and the reflected lamp.
            for x, y, rx, rot in [(437, 308, 43, -0.27), (519, 286, 17, -0.42)]:
                with p.joint(x, y, rot, rx / 41, 1):
                    p.oval(0, 4, 45, 30, radial(1, 0, 37, "f37c53c5", "d571509a", "e76c4200"))
                    p.oval(6, -4, 31, 11, radial(5, -10, 29, "ffcf9fdd", "ff8e5054", "ff915000"))
                    p.taper("M34 -10 Q-1 -18 -40 -5", 3.5, "ffe5c696")
                    for u, v, h in [
                        (-9, -2, 2.05),
                        (12, -6, 1.57),
                        (-20, 5, 1.3),
                        (1, 7, 1.35),
                        (-28, -4, 1.56),
                        (4, -8, 1.0),
                    ]:
                        p.dot(u, v, h, "fff5dd")
                        p.dot(u + 1, v + 2, h * 0.7, "9c403b92")
            p.oval(481, 316, 41, 25, radial(480, 320, 36, "80333451", "55334300"))
            smile = q["smile"]
            laugh = q["laugh"]
            u = 471 - 10.0 * smile
            v = 320 - 8.0 * smile
            # Round the lips when the pat finds an empty cap. Preserve the
            # little dimple and the cheek position through the change.
            oh = q.get("surprise", 0)
            u += (476 - u) * oh
            v += (321 - v) * oh
            upper = (
                (u, v),
                (476 + oh * 2, 325 + 5 * smile - 14 * oh),
                (499 - oh * 6, 323 + 5 * smile - 15 * oh),
                (511 - 16 * oh, 301 + 17 * oh),
            )
            top = curve(*upper)
            if laugh > 0.013:
                m = curve(*upper)
                m.cubicTo(499 - 4 * oh, 323 + 24 * laugh + 5 * smile - 7 * oh,
                          476, 325 + 9 * laugh + 5 * smile + 2 * oh, u, v)
                p.body(m, linear((0, 315), (0, 335), "23182a", "521e25", "de6950"), None)
                with p.clip(m):
                    p.line(top, 9.6 * (1-oh), "ffe9ce")
            p.taper(top, 4.6, "37202e", 2.1)
            p.taper(curve((u - 2, v + 4), (u - 2, v - 1), (u + 4, v - 4)), 2.6, "793c3c")
            p.oval(511, 300, 6, 8, radial(511, 301, 8, "78292cd0", "723c2700"))
            p.oval(498, 295, 24, 13, radial(494, 294, 23, "5c252bd7", "a35d3900"))
            with p.joint(499, 289, -0.26):
                p.oval(0, 0, 15, 10, radial(4, -4, 18, "ffd397", "f38b53", "ad452e"), "ffc58499", 1.4)
                p.oval(4, -5, 4.4, 1.85, "fff5d9db")
                p.dot(-7, 7, 1.9, "71332c")
    p.feather("M365 299 Q383 366 468 365", 6.5, 2.4, 302, 4.5, 1, PEARL)
    p.taper("M535 290 Q540 323 495 355", 3.4, LIGHT)
    p.grains("M399 348 Q467 392 520 329", 43, 120, 1.47)


def ear(p, q):
    with p.joint(372, 327, 0.08 * q["prick"]):
        sh = "M12 4 Q-8 -35 -139 -29 C-100 -14 -77 64 -8 31 Q14 21 12 4 Z"
        p.body(sh, radial(-33, 2, 92, "22365acb", "38446ca1", "e7b493b0"), WARM, 4.2)
        p.body(
            "M-5 6 Q-19 -21 -117 -23 C-70 -6 -66 39 -21 22 Q-42 -3 -5 6 Z",
            linear((-40, -16), (-34, 28), "0d1937c3", "4f425ce0", "ffcb979c"),
            None,
        )
        p.taper("M-2 24 C-49 53 -71 -27 -16 -3", 4.2, PEARL)
        p.taper("M-51 21 Q-96 -23 -56 -18", 3.3, SILK)
        p.feather("M7 12 C-1 68 -92 28 -130 -25", 9, 2.6, 366, 7.2, -1, SILK)
        p.grains("M-113 -28 Q-29 -35 5 7", 38, 545, 1.5)


def pompom(p, x, y, t, spin):
    with p.joint(x, y, spin):
        p.dot(0, 0, 46, radial(0, 0, 46, "ff4a2496", "ff180c4d", "ff0d0000"))
        p.dot(0, 0, 33, radial(9, -12, 47, "ff5223", "d70911", "9c0019", "5b031e"))
        r = Random(446)
        for j in range(72):
            a = r.random() * 2 * pi
            u = r.uniform(3, 28)
            v = min(42, u + r.uniform(8, 21))
            with p.joint(0, 0, a):
                p.taper(
                    curve((u, 0), (0.55 * (u + v), r.uniform(-9, 9)), (v, r.uniform(-7, 7))),
                    r.uniform(1.4, 4.6),
                    r.choice(["ff3423", "ef1923", "980321", "ff7748", "ffba7c", "8e0121", "ff1a16"]),
                )
        p.dust((-19, -17, 37, 32), 35, 834, ("ffb580", "ff714e", "ff431f", LIGHT), 1.7)
        p.glint(11, -21, 4.5 + 1.8 * sin(4 * t), LIGHT)
        p.dot(-21, 5, 2.2, "ffe8c7")


def cap(p, q):
    x, y = q["tip"]
    top = f"M461 160 C353 -17 66 46 {x} {y}"
    low = f"M{x} {y} Q182 143 335 144 Q480 180 461 160"
    p.body(
        top + " Q182 143 335 144 Q480 180 461 160 Z",
        linear((186, 60), (234, 228), "a8b7d673", "233c6642", "6a7fb843"),
        None,
    )
    p.feather(top, 22, 5.7, 14, 9, 0, PEARL, 2)
    p.feather(low, 15, 2.6, 4, 8, 0, SILK, 1)
    p.feather("M416 127 Q291 30 233 120", 17, 2.3, 525, 9, 0, PALE, 2)
    p.feather("M326 65 Q247 70 258 171", 18, 2.8, 64, 9, 0, SILK, 1)
    p.feather(f"M239 83 Q164 121 {x} {y - 10}", 14, 2.3, 642, 8, 0, PALE, 2)
    p.taper("M430 138 Q295 3 168 135", 5.5, SILK)
    p.grains(top, 156, 75, 1.9)
    p.body(
        "M275 318 C152 142 399 86 464 159 Q355 214 343 315 Z",
        linear((280, 147), (326, 297), "819bc07b", "172f5788", "0e2149cb"),
        None,
    )
    p.feather("M290 321 C153 166 376 72 453 154", 17, 4.6, 344, 9, 0, PEARL, 2)
    p.feather("M252 261 C233 153 384 112 432 135", 13, 2.7, 45, 6.6, 1, COLD)
    p.feather("M311 291 Q366 161 306 171", 20, 3.3, 937, 9, 0, SILK, 2)
    p.feather("M335 272 Q295 240 293 205", 14, 2.4, 69, 7, 0, PEARL, 1)
    p.feather("M356 239 Q372 162 407 163", 14, 2.9, 56, 8, 0, PEARL, 1)
    p.grains("M247 234 Q239 129 450 134", 112, 721, 2.0)
    pompom(p, x, y, q["t"], q["swing"])


def hair(p, q):
    # Frost curls ride over the cap and catch light on the tips.
    p.body(
        "M332 304 Q321 222 393 194 C474 151 519 172 530 246 Q507 206 479 231 Q423 210 384 295 Z",
        linear((439, 196), (451, 246), "ffdfb6e7", "635875ae", "29315438"),
        None,
    )
    tufts = [
        (331, 316, 339, 274, 375, 203, 450, 195, 7),
        (341, 288, 379, 210, 332, 188, 381, 142, 4),
        (363, 238, 419, 184, 468, 150, 389, 96, 6),
        (377, 225, 400, 197, 500, 178, 435, 122, 9),
        (370, 221, 431, 180, 540, 171, 458, 89, 9),
        (415, 196, 477, 175, 544, 143, 494, 109, 6),
        (424, 191, 472, 188, 507, 152, 528, 126, 4),
        (394, 201, 472, 171, 564, 221, 555, 157, 8),
        (403, 199, 514, 156, 532, 252, 572, 210, 8),
        (422, 196, 506, 170, 547, 254, 566, 243, 5),
        (455, 191, 522, 197, 519, 225, 538, 252, 9),
        (436, 192, 488, 194, 500, 221, 474, 249, 7),
        (392, 205, 437, 200, 455, 224, 448, 241, 6),
        (369, 231, 395, 196, 426, 218, 429, 230, 4),
        (350, 263, 367, 234, 381, 265, 402, 272, 5),
        (342, 286, 359, 241, 376, 291, 405, 284, 6),
        (339, 310, 351, 281, 378, 342, 404, 310, 6),
        (347, 272, 360, 352, 372, 349, 399, 342, 8),
        (362, 297, 353, 324, 389, 352, 416, 348, 5),
        (415, 199, 470, 160, 482, 89, 450, 68, 5),
    ]
    r = Random(284)
    for i, (x, y, a, b, c, d, u, v, w) in enumerate(tufts):
        drift = 4.4 * sin(q["t"] * 3.7 + 0.44 * i) if v < 190 else 0.0
        p.taper(
            curve((x, y), (a, b), (c + drift, d), (u + drift, v)),
            w,
            linear((x, y), (u, v), SILK, LIGHT, SUGAR),
        )
        p.taper(
            curve((x + 2, y + 2), (a + 9, b + 4), (c - 4, d + 4), (u + drift + 5, v + 7)), w * 0.43, PALE
        )
        p.grains(curve((x, y), (a, b), (c + drift, d), (u + drift, v)), 18, 320 + i, 1.4)
        for j in range(5):
            p.dot(
                u + drift + r.uniform(-10, 9),
                v + r.uniform(-9, 9),
                r.uniform(0.5, 1.55),
                r.choice((WARM, PALE, FINE)),
            )
    p.grains("M347 297 Q352 198 522 176", 120, 504, 1.6)
    p.glint(503, 150, 4.5 + 0.8 * cos(4.6 * q["t"]))


def suit(p):
    coat = path("M363 384 Q345 477 259 580 C316 628 485 647 551 571 Q479 486 451 381 Z")
    p.body(coat, linear((322, 431), (510, 505), "7884aa83", "1c345b89", "2d466e51", "60749c89"), None)
    with p.clip(coat):
        p.dust((268, 425, 262, 215), 705, 252, ("9cbbef88", FINE, "fff8d888"), 1.19)
        for k, s in enumerate(
            [
                "M292 591 Q347 569 342 524",
                "M338 605 Q358 554 387 542",
                "M390 625 Q424 561 396 551",
                "M447 617 Q412 582 448 539",
                "M306 595 Q311 576 309 565",
                "M477 612 Q466 560 484 518",
                "M531 585 Q503 545 506 505",
                "M354 508 Q357 460 421 431",
                "M458 499 Q406 471 441 445",
            ]
        ):
            p.feather(s, 14.5, 2.76, k + 39, 7.2, 0, PALE, 1)
        p.taper("M447 420 Q494 546 529 587", 5.0, SILK)
        p.line("M441 418 Q468 539 485 609", 3.9, PEARL)
        for k in range(5):
            x = 449 + k * 7
            y = 453 + k * 32
            p.line(curve((x - 6, y + 3), (x + 9, y - 2)), 2.8, SILK)
    p.feather("M358 406 Q348 468 259 580", 10, 4, 454, 7, 0, SILK)
    p.feather("M456 391 Q484 497 551 573", 9, 4, 386, 6, 0, LIGHT)
    p.feather("M259 580 C316 628 485 647 551 571", 11.8, 4.2, 342, 6, 0, SILK, 1, trim=False)
    p.oval(437, 458, 11, 10, radial(441, 452, 14, "fff3da", "a89cac86", "43537cbd"), SILK, 2.4)
    p.glint(435, 454, 6, LIGHT)
    p.line("M313 516 Q425 547 508 508", 11, "13234168")
    p.body(
        "M320 491 Q397 523 496 482 L507 509 Q432 548 306 518 Z",
        linear((367, 493), (365, 536), "1a2344c2", "6e789a98"),
        SILK,
        3.4,
    )
    p.feather("M332 500 Q392 524 495 491", 6, 1.5, 381, 7, 0, PALE)
    p.grains("M316 518 Q439 546 507 509", 89, 945, 1.28)
    with p.joint(473, 506, -0.17):
        p.body("M-22 -21 L20 -21 L20 19 L-22 19 Z", "272b4f8a", "6f657c", 7)
        p.line("M-22 -21 L20 -21 L20 19 L-22 19 Z", 5.7, WARM)
        p.line("M0 1 L23 1", 4.4, LIGHT)
        p.line("M-22 15 L-22 -20 L18 -20", 2.1, LIGHT)
        p.glint(-21, -20, 6)


def boot(p, x, y, a, direction):
    with p.joint(x, y, a, direction, 1):
        p.body(
            "M-37 -90 Q-43 -58 -44 -23 Q-48 3 -19 3 L18 3 C86 5 88 -58 38 -41 Q17 -42 27 -86 Z",
            linear((-43, -31), (66, -23), "6169969f", "0b254d83", "46659986"),
            None,
        )
        p.feather(
            "M-37 -90 Q-44 -58 -44 -23 Q-48 3 -19 3 L18 3 C86 5 88 -58 38 -41 Q17 -42 27 -86",
            9,
            3.2,
            645,
            6.9,
            0,
            SILK,
            trim=False,
        )
        p.line("M-39 -10 Q34 17 70 -32", 2, COLD)
        p.feather("M-41 -15 Q-28 -48 18 -42", 11, 2.8, 91, 7, 0, COLD)
        p.feather("M-13 -73 Q36 -31 68 -20", 11, 2.1, 37, 7, 0, PEARL)
        p.feather("M36 -2 C121 -17 85 -93 65 -63 Q60 -51 74 -54", 8, 3.1, 46, 6, 0, SILK)
        p.body("M-47 -104 Q-16 -89 33 -103 L35 -80 Q-2 -64 -48 -82 Z", "4c649089", SILK, 3.3)
        p.feather("M-46 -104 Q-16 -89 33 -103", 8, 2.2, 7, 6.1, 0, PEARL)
        p.grains("M-43 -60 Q-38 30 49 0", 44, 432, 1.6)


def legs(p, dip, sway):
    for x, y, hip, k, side in [(440, 763, 450, 27, 1), (304, 774, 365, -14, -1)]:
        h = 568 + dip
        xh = hip + sway
        knee = (x * 0.44 + xh * 0.56 + k + dip * 0.9, 656 + dip * 0.43)
        p.body(
            curve((xh - 44, h), (knee[0] - 38, knee[1]), (x - 33, y - 43))
            .lineTo(x + 26, y - 45)
            .quadTo(knee[0] + 37, knee[1], xh + 54, h)
            .close(),
            linear((xh - 50, h), (xh + 45, h), GREY, SHADOW, GREY),
            None,
        )
        for d in [-1, 1]:
            edge = curve((xh + d * 50, h), (knee[0] + d * 38, knee[1]), (x + d * 27, y - 49))
            p.feather(edge, 10, 3.6, 56 + d, 7, 0, SILK)
        p.feather(curve((x + 1, y - 62), knee, (xh - 32, h + 21)), 13, 2, 38, 7, 0, PALE, 2)
        p.line(curve((x - 24, 676), (knee[0] + 2, 680), (x + 25, 666)), 2.8, SILK)
        boot(p, x, y, -0.044 if side > 0 else 0.11, side)


def scarf(p, t, fly):
    # Twisted collar, a loose end and three fraying trails in delayed motion.
    wave = 10 * sin(3.54 * t - 0.7) + 14.0 * fly
    tip = 23.0 * sin(3.54 * t - 1.82) - 29.0 * fly
    a = f"M366 397 C261 424 208 {502 + wave} 111 {448 + tip}"
    b = f"M374 434 C268 481 234 {522 + wave} 112 {449 + tip}"
    p.body(
        a + f" C234 {522 + wave} 268 481 374 434 Z",
        linear((149, 453), (350, 427), GREY, "7285af87", SHADOW),
        None,
    )
    p.feather(a, 13, 5.0, 434, 7, 0, SILK, 1)
    p.feather(b, 12, 4.0, 333, 7, 0, COLD, 1)
    for i, (x, y) in enumerate(
        [(237, 484), (211, 462), (170, 470), (132, 445), (83, 427), (132, 410), (91, 381)]
    ):
        stem = curve((325, 449), (213, 518 + wave), (157, 350 + tip * 0.75 + 16 * i), (x - 20, y + tip))
        p.feather(stem, 14, 3.2, i + 43, 7, 0, SILK if i % 2 == 0 else COLD, 1)
    p.feather(
        curve((239, 475), (179, 448 + wave), (108, 491 + tip), (135, 538 + tip)),
        18,
        4.2,
        861,
        8,
        0,
        PEARL,
        2,
    )
    for i in range(4):
        x = 261 + 26 * i
        y = 422 + wave * (4 - i) / 12 - 7 * i
        p.line(curve((x, y), (x + 12, y + 20), (x + 22, y + 31)), 3.8, PALE)
    p.body(
        "M380 342 Q422 308 481 347 L477 395 L364 408 Z",
        linear((393, 338), (405, 386), "43425edd", "726888ec"),
        PALE,
        2.0,
    )
    p.feather("M385 373 Q428 379 470 366", 13, 3, 124, 7, 0, PEARL, 2)
    collar = "M355 354 Q420 381 477 353 C507 355 529 391 491 415 Q423 454 343 428 Q325 387 355 354 Z"
    p.body(collar, linear((409, 370), (417, 446), "8993aecb", "1c3354ed", "39446abd"), PEARL, 3.2)
    with p.clip(collar):
        for i in range(7):
            x = 336 + i * 28
            p.line(curve((x, 366), (x + 26, 408), (x + 7, 446)), 14, "cfbfd059" if i % 2 else "344e7f54")
            p.feather(curve((x, 366), (x + 26, 408), (x + 7, 446)), 9.8, 2.2, i, 6, 0, SILK, 1)
        p.dust((337, 365, 180, 82), 447, 378, size=1.6)
    p.feather("M342 427 Q435 459 507 403", 11, 3.3, 424, 7.4, 0, SILK, 1)
    p.feather("M343 357 Q428 389 487 354", 10.0, 3.3, 214, 6.6, 0, PEARL)


def near_arm(p, q):
    with p.joint(360, 425, q["hip"]):
        p.body(
            "M14 -10 C-41 -4 -94 26 -82 95 Q-51 113 -15 88 Q-14 58 22 27 Z",
            radial(-40, 5, 102, "9f9fbd70", "11274cbe", "435587bb"),
            None,
        )
        p.feather("M10 -12 C-41 -4 -95 26 -82 95", 12, 3.6, 410, 7, 0, PEARL, 1)
        p.feather("M27 9 Q-15 47 -15 88", 13, 3.3, 18, 7, 0, PALE, 1)
        p.feather("M-67 81 Q-73 41 -13 21", 11, 2.9, 173, 7, 0, SILK)
        p.body("M-80 79 Q-41 57 -9 76 L-6 96 Q-38 82 -82 106 Z", SHADOW, PEARL, 3.1)
        p.feather("M-82 106 Q-38 82 -6 96", 8.2, 3.5, 54, 6, 0, SILK)
        with p.joint(-34, 96, -0.13):
            p.body(
                "M-20 2 C-49 51 8 74 19 36 L23 21 Q46 33 38 16 Q27 -10 -4 -6 Z",
                radial(8, 49, 45, "9bb4d9d9", "414b76ed", "fee0cce0"),
                PEARL,
                2.6,
            )
            p.feather("M-23 5 Q-34 53 -5 51", 7.4, 1.8, 357, 6, 0, PEARL)
            p.feather("M2 42 Q13 16 5 2", 8, 2.0, 541, 6, 0, PALE)
            p.grains("M-23 5 Q-34 53 -5 51", 37, 8, 1.37)


def sleeve(p, a, b, k):
    length = hypot(b[0] - a[0], b[1] - a[1])
    with p.joint(*a, atan2(b[1] - a[1], b[0] - a[0]), length / 92.0, 1):
        p.body(
            "M-14 -28 C18 -31 61 -20 92 -25 Q119 6 95 28 Q45 36 -21 28 Z",
            linear((22, -28), (24, 35), "8993b484", "162d53b5", "384366ac"),
            None,
        )
        p.feather("M-12 -27 Q43 -23 95 -25", 10, 3.1, 75 + k, 7, 0, SILK, 1, trim=False)
        p.feather("M-15 28 Q41 38 98 28", 9, 3.3, 13 + k, 6, 0, WARM, 1, trim=False)
        p.feather("M-9 19 C21 -3 72 -21 81 5 Q80 15 74 11", 12, 2.8, 23, 8, 0, PALE, 1)
        p.grains("M8 5 Q37 -16 81 -13", 37, 735, 1.22)
        if k:
            p.body(
                "M76 -29 Q69 6 80 39 L102 33 Q92 1 103 -32 Z",
                linear((90, -32), (94, 37), "8d9abae3", "243457f6", "787190e0"),
                SILK,
                3.8,
            )
            p.feather("M103 -32 Q92 -3 102 33", 9, 3.9, 353, 5, 0, PEARL)
            p.grains("M82 -26 Q77 -4 82 30", 48, 533, 1.38)


def mitten(p, angle, wrist, t):
    with p.joint(*wrist, angle):
        glove = "M3 -18 C11 -26 17 -31 28 -42 C45 -52 47 -35 31 -22 Q43 -24 79 -20 C110 -13 90 17 62 21 Q25 27 5 16 Z"
        p.body(glove, radial(30, 26, 54, "303b62f2", "8997bada", "f4d6c7f2", "fff5dffa"), SUGAR, 3.1)
        p.taper("M33 -18 Q39 -1 72 -2", 3.4, "8b6f85bb")
        p.taper("M44 -13 Q56 -7 86 -8", 2.3, "fff3ddc0")
        p.taper("M48 -2 Q53 4 85 3", 2.2, PEARL)
        p.feather("M8 13 Q68 36 91 -2", 6, 2.2, 297, 5, 0, SILK)
        p.feather("M7 -12 Q19 -28 35 -44", 6, 2.0, 7834, 5, 0, PALE)
        p.feather("M12 2 Q27 -11 53 13", 9, 1.8, 58, 7, 0, PALE)
        p.grains(glove, 75, 454, 1.35)
        p.glint(74, -20, 3.0 + 1.2 * sin(t * 6.0))


def pose(t):
    stretch = bump(t, 3.75, 0.22)
    dip = (
        23 * (1 - ease(3.36, 3.76, t))
        - 11 * stretch
        + 6 * bump(t, 3.99, 0.17)
        + 12 * bump(t, 5.96, 0.31)
    )
    dip += (
        -10 * bump(t, 6.51, 0.29)
        + 7 * bump(t, 13.93, 0.46)
        - 4 * bump(t, 14.55, 0.25)
        + 1.95 * sin(t * 4.09)
    )
    lean = keys(
        t,
        (3.3, -0.044),
        (3.8, 0.06),
        (4.28, -0.02),
        (4.7, -0.067),
        (5.55, 0.016),
        (5.98, 0.08),
        (6.48, -0.115),
        (7.32, -0.004),
        (8.76, 0.052),
        (9.6, 0.012),
        (11.2, -0.067),
        (12.34, -0.002),
        (13.3, -0.078),
        (14.12, 0.07),
        (14.61, -0.018),
        (15.0, 0.008),
    )
    lean += 0.009 * sin(3.8 * t)
    sway = 6 * sin(2.54 * t) + lean * 38
    root = (400 + sway, 504 + dip)

    def torso(x, y):
        return turn((x - 400, y - 504), lean, root)

    pivot = torso(435, 372)
    tilt = lean * 0.5 + keys(
        t,
        (3.37, 0.19),
        (3.85, -0.26),
        (4.35, -0.09),
        (4.77, -0.025),
        (5.37, 0.098),
        (5.98, 0.22),
        (6.67, -0.087),
        (7.28, -0.165),
        (8.07, -0.028),
        (8.74, -0.08),
        (9.47, 0.102),
        (10.71, -0.068),
        (11.68, -0.1),
        (12.24, 0.04),
        (12.69, -0.11),
        (13.36, -0.035),
        (13.84, 0.126),
        (14.33, 0.163),
        (14.7, -0.09),
        (15.0, -0.052),
    )
    tilt += 0.019 * sin(t * 3.1)
    swing = (
        0.17 * sin(3.1 * t)
        + 0.14 * sin(5.66 * t)
        + 0.5 * bump(t, 6.72, 0.33)
        - 0.47 * bump(t, 14.24, 0.26)
    )
    tip = (145 + 18.0 * swing, 320 + 14 * sin(3.64 * t) + 26 * tilt)
    prick = bump(t, 4.65, 0.13) + bump(t, 11.78, 0.21) + bump(t, 14.39, 0.14)
    shoulder = torso(471, 405)
    # Timing for the two elbow bones. First scoop, then flick the palm open.
    upper = keys(
        t,
        (3.36, 1.31),
        (4.13, 0.68),
        (4.65, 0.91),
        (5.53, 0.65),
        (6.04, 0.94),
        (6.5, -0.09),
        (7.32, 0.27),
        (9.0, 0.42),
        (10.59, 0.78),
        (11.8, 0.72),
        (12.47, 0.55),
        (13.75, 0.28),
        (14.33, 0.37),
        (14.55, 0.55),
        (15.0, 0.37),
    )
    lower = keys(
        t,
        (3.45, -0.77),
        (4.1, -1.32),
        (4.96, -0.61),
        (5.6, -1.18),
        (6.04, -1.26),
        (6.51, -0.68),
        (7.27, -0.52),
        (9.15, -0.62),
        (10.63, -0.18),
        (11.56, -0.35),
        (12.68, -0.7),
        (13.9, -0.37),
        (14.31, -0.45),
        (14.55, -0.53),
        (15.0, -0.43),
    )
    palm = keys(
        t,
        (3.3, -1.0),
        (3.88, -1.48),
        (4.45, -0.65),
        (5.3, -0.15),
        (5.97, -0.35),
        (6.51, -0.5),
        (6.92, -0.18),
        (8.95, -0.28),
        (10.73, 0.33),
        (11.86, 0.14),
        (13.64, -0.13),
        (14.7, -0.34),
    )
    elbow = turn((87, 0), upper, shoulder)
    wrist = turn((93, 0), lower, elbow)
    fingertip = turn((86, -9), palm, wrist)
    target = (ORIGIN[0] + UNIT * (fingertip[0] - 400), ORIGIN[1] + UNIT * (fingertip[1] - 786))
    hip = keys(
        t,
        (3.55, -0.15),
        (4.15, 0.24),
        (4.79, 0.016),
        (6.39, -0.211),
        (7.15, 0.066),
        (10.0, 0.144),
        (13.2, -0.075),
        (14.0, 0.02),
        (14.5, -0.29),
        (15.0, 0.017),
    )
    fly = bump(t, 3.94, 0.42) + 1.43 * bump(t, 6.78, 0.44) + bump(t, 14.59, 0.31)
    look = keys(
        t,
        (3.33, 0.83),
        (3.87, -0.94),
        (4.26, -0.91),
        (4.48, -0.06),
        (4.87, 0.03),
        (5.03, 0.91),
        (5.52, 0.8),
        (6.19, 0.61),
        (6.98, 0.95),
        (9.0, 0.94),
        (11.6, 0.99),
        (13.92, 0.46),
        (14.8, 0.64),
    )
    yaw = 0.58 * look - 0.34
    look_y = keys(
        t,
        (3.42, 1.0),
        (3.91, -0.74),
        (4.34, -0.74),
        (4.57, 0.25),
        (5.03, 0.08),
        (5.46, 0.74),
        (6.22, 0.84),
        (6.74, -0.69),
        (7.76, -0.92),
        (8.49, 0.11),
        (9.43, 0.34),
        (11.36, -0.51),
        (12.98, -0.54),
        (13.81, 0.95),
        (14.72, 0.97),
    )
    nod = look_y
    smile = keys(
        t,
        (3.4, 0.083),
        (4.0, 0.36),
        (4.47, 0.29),
        (4.82, 1.0),
        (5.56, 0.84),
        (6.0, 0.19),
        (6.64, 0.94),
        (8.4, 0.76),
        (10.92, 0.42),
        (11.93, 0.94),
        (13.55, 0.67),
        (14.42, 1.0),
    )
    laugh = keys(
        t,
        (3.74, 0.08),
        (4.17, 0.56),
        (4.64, 0.0),
        (5.02, 0.25),
        (5.96, 0.0),
        (6.64, 0.72),
        (7.46, 0.31),
        (8.94, 0.0),
        (11.02, 0.61),
        (12.0, 0.95),
        (12.63, 0.3),
        (13.68, 0.12),
        (14.32, 0.0),
        (14.7, 1.0),
        (15.0, 0.7),
    )
    brow = -6 * bump(t, 4.68, 0.26) - 5 * bump(t, 6.6, 0.55) - 6 * bump(t, 12.68, 0.28) + 3 * sin(3 * t)
    blink = ease(3.25, 3.62, t) * (
        1
        - max(
            [
                bump(t, c, w)
                for c, w in [
                    (4.36, 0.081),
                    (5.42, 0.069),
                    (6.22, 0.074),
                    (8.34, 0.068),
                    (10.1, 0.085),
                    (12.3, 0.083),
                    (14.28, 0.139),
                ]
            ]
        )
    )
    return locals()


def draw_pip(t):
    q = pose(t)
    p = Glass(PIP_BOX)
    with p.joint(*ORIGIN, 0, UNIT):
        p.c.translate(-400, -786)
        legs(p, q["dip"], q["sway"])
        with p.joint(*q["elbow"]):
            p.dot(0, 0, 30, "43507ca7")
            p.feather("M-28 12 Q-4 50 24 16", 7.4, 2.5, 917, 6, 0, SILK)
        sleeve(p, q["shoulder"], q["elbow"], 0)
        sleeve(p, q["elbow"], q["wrist"], 1)
        mitten(p, q["palm"], q["wrist"], t)
        with p.joint(*q["root"], q["lean"]):
            p.c.translate(-400, -504)
            suit(p)
            near_arm(p, q)
            scarf(p, t, q["fly"])
        with p.joint(*q["pivot"], q["tilt"]):
            p.c.translate(-435, -372)
            expression(p, q)
            cap(p, q)
            hair(p, q)
            ear(p, q)
    return p
