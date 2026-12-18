"""B16. A quiet translucent coat for the same articulated frost elf.

All seams, folds and highlights follow the B15 skeleton. The hem covers
the hips and each shin ends inside a fixed, opaque boot cuff.
"""

from math import atan2, degrees, sin

import skia as sk
from icework import (
    COLD,
    LIGHT,
    PALE,
    PEARL,
    SILK,
    Glass,
    curve,
    linear,
    path,
    radial,
    turn,
)
from pip_frost import ORIGIN, PIP_BOX, UNIT, ear, expression, hair, pompom, pose

SHADE = "142748ea"
RIM = "ffdfc9e9"
GLOW = "fff1d8b7"
COAT = "M349 402 C352 460 323 521 266 584 C345 633 477 625 548 575 C504 533 487 481 469 399 Z"


def cuff_color(a, b):
    return linear(a, b, "ffe7cce6", "b6c4dfeb", "657b9afc", "c8cfe2f1", "fff2dcff")


def legs(p, q):
    # The coat is translucent to the outside view. The construction lines of
    # the upper legs still end at the moving hem, even in the deepest lean.
    p.c.save()
    home = p.c.getTotalMatrix()
    p.c.translate(*q["root"])
    p.c.rotate(degrees(q["lean"]))
    p.c.translate(-400, -504)
    p.c.clipPath(path(COAT), sk.ClipOp.kDifference, True)
    p.c.setMatrix(home)
    for x, y, hip, side in ((449, 777, 449, 1), (318, 778, 362, -1)):
        # Orient the cuff and calf in the same boot coordinate system.
        # The end of the shin is 14 units inside the 28-unit folded cuff.
        angle = -0.038 if side == 1 else 0.095
        if "boots" in q:
            dx, dy, da = q["boots"][side]
            x, y, angle = x + dx, y + dy, angle + da
        upper = turn((hip - 400, 61), q["lean"], q["root"])
        with p.joint(x, y, angle, side, 1):
            u, v = turn((upper[0] - x, upper[1] - y), -angle)
            u *= side
            # Draw clipped trousers first. The calf narrows into the opening.
            knee = u * 0.53 + side * (4 + 0.26 * q["dip"])
            shin = curve((u - 40, v), (knee - 36, -154), (-33, -122), (-27, -91))
            shin.lineTo(27, -91).cubicTo(29, -127, knee + 30, -165, u + 42, v).close()
            p.body(
                shin,
                linear((-34, -144), (34, -154), "bed4e499", "122b4db2", "50628793", "a4b8d69e"),
                RIM,
                3.5,
            )
            p.taper(curve((23, -100), (knee + 23, -147), (u + 30, v + 13)), 3.3, COLD)
            p.body(
                "M-34 -89 Q-37 -59 -43 -23 Q-48 1 -26 3 Q36 8 62 -7 Q85 -21 76 -44 Q65 -30 44 -36 Q20 -43 31 -90 Z",
                linear((-30, -85), (-12, 12), "1b2f53ed", "395079b8", "728cb6b3", "293858de"),
                RIM,
                3.9,
            )
            p.taper("M-40 -10 Q22 4 63 -16 Q74 -21 75 -34", 3.4, PEARL)
            p.taper("M-30 -49 Q-24 -62 20 -53", 3.8, PALE)
            p.taper("M-33 -24 Q-26 -42 18 -40", 3.4, COLD)
            p.body(
                "M-42 -106 Q-3 -98 41 -107 L40 -80 Q1 -67 -43 -80 Z",
                cuff_color((-44, -84), (43, -84)),
                PEARL,
                3.2,
            )
            p.taper("M-39 -104 Q-4 -97 39 -105", 4.0, LIGHT)
    p.c.restore()


def coat(p):
    coat = COAT
    p.body(
        coat,
        linear((288, 487), (510, 527), "849abea9", "3a577c82", "27416888", "768db0a4", "d4cfcbc5"),
        RIM,
        3.8,
    )
    with p.clip(coat):
        p.taper("M291 603 Q327 585 356 520", 11.5, "dfddf167")
        p.taper("M379 620 Q404 574 404 526", 12.0, "1b2e563e")
        p.taper("M513 611 Q498 557 478 508", 12.0, PALE)
        p.line("M465 512 Q466 556 481 610", 3.2, PALE)
        p.body(
            "M253 550 C345 611 474 606 545 551 L562 588 Q454 673 243 614 Z",
            linear((276, 582), (525, 559), "ffeacbce", "b7bde1cb", "899cc5cb", "e3d7cde2"),
            PEARL,
            2.9,
        )
        p.line("M309 487 Q422 519 507 478", 8.0, "0c1e4265")
    p.line("M266 584 C345 633 477 625 548 575", 4.5, PEARL)
    p.body("M329 485 Q415 507 497 478 L508 506 Q414 538 314 514 Z", SHADE, SILK, 3.2)
    with p.joint(458, 501, -0.14):
        p.body("M-19 -17 L20 -17 L20 17 L-19 17 Z", "353751cc", PEARL, 5.0)
        p.line("M1 0 L19 0", 3.7, LIGHT)
    p.dot(444, 457, 9.6, radial(448, 452, 13, LIGHT, "fad7afb7", "725c78df"))
    p.dot(446, 453, 3.8, LIGHT)


def tail(p, q):
    # One unbroken piece with a fishtail cut. The free end follows the collar.
    t = q["t"]
    lift = 10 * sin(2.93 * t - 1.1) - 13.0 * q["fly"]
    tip = 439 + lift
    flap = (
        f"M372 385 C302 402 247 {tip + 24} 130 {tip - 4} "
        f"L152 {tip + 25} L123 {tip + 47} C254 {tip + 81} 315 458 382 428 Z"
    )
    p.body(
        flap,
        linear((200, tip - 12), (217, tip + 75), "9fb6d9dd", "516e97be", "2b426bd0", "c2cfe7ba"),
        RIM,
        3.9,
    )
    with p.clip(flap):
        p.taper(curve((143, tip + 3), (207, tip + 25), (255, tip + 13), (337, 411)), 6.0, GLOW)
        p.line(curve((177, tip - 4), (198, tip + 21), (169, tip + 64)), 8.4, "f4ddc9bf")
        p.line(curve((190, tip - 4), (210, tip + 24), (183, tip + 64)), 3.5, "f8e1d1b8")


def collar(p):
    p.body("M369 342 Q419 319 478 345 L478 394 L359 405 Z", SHADE, None)
    p.body(
        "M352 350 Q412 375 472 350 C510 349 523 394 492 413 Q426 449 348 426 Q314 396 352 350 Z",
        linear((420, 353), (441, 431), "ecdbcee6", "7986a7ed", "354d72fd", "858fadf4", "e8d5c9f9"),
        PEARL,
        3.5,
    )
    p.taper("M335 381 Q397 418 487 382", 4.8, PALE)
    p.taper("M481 355 Q502 384 470 421", 7.0, GLOW)
    p.taper("M350 420 Q385 433 449 421", 3.0, LIGHT)


def cap(p, q):
    x, y = q["tip"]
    arc = f"M464 156 C359 -21 89 45 {x} {y}"
    cap_shape = arc + " C181 171 222 160 302 151 Q216 197 276 309 L337 315 Q368 213 464 156 Z"
    p.body(
        cap_shape,
        linear((181, 79), (348, 274), "dddcdbaa", "7796bea4", "243f6588", "182d548e", "809fc698"),
        None,
    )
    p.line(arc, 4.9, RIM)
    p.feather(arc, 17, 2, 76, 13, 0, SILK, 1)
    p.taper(curve((x, y), (183, 161), (239, 154), (312, 147)), 3.2, PEARL)
    p.taper("M288 310 C213 191 334 101 442 143", 6.5, PEARL)
    p.feather("M287 293 Q264 188 361 169", 17, 3.5, 15, 12, 0, PALE, 1)
    p.taper("M319 304 C368 230 341 195 464 156", 5.3, SILK)
    p.feather("M404 125 C313 64 221 82 191 187", 20, 4.0, 6, 13, 0, PEARL, 1)
    pompom(p, x, y, q["t"], q["swing"])


def near_arm(p, q):
    with p.joint(360, 425, q["hip"]):
        p.body(
            "M7 -9 C-38 -5 -80 23 -76 88 L-20 86 Q-17 40 16 28",
            linear((-76, 29), (-13, 48), "ccd6e1c4", "5b7c9ac5", "2c4867e6"),
            None,
        )
        p.line("M7 -9 C-38 -5 -80 23 -76 88", 3.6, RIM)
        p.taper("M-20 86 Q-17 40 16 28", 4.0, PEARL)
        with p.joint(-38, 90, -0.13):
            p.body(
                "M-27 0 C-48 46 -6 72 13 48 Q20 38 20 24 Q45 38 36 15 Q22 -8 4 -7 Z",
                radial(15, 38, 48, "c6d1d9ec", "778bb1ea", "20365de0"),
                PEARL,
                3.6,
            )
            p.taper("M16 26 Q14 17 19 14", 3.0, PALE)
        p.body(
            "M-79 72 Q-45 57 -10 68 L-7 94 Q-47 87 -79 104 Z",
            cuff_color((-75, 70), (-9, 91)),
            PEARL,
            3.2,
        )


def outer_arm(p, q):
    a, elbow, b = q["shoulder"], q["elbow"], q["wrist"]
    # A continuous sleeve fitted to two bones. One rounded elbow, no crossing seams.
    dx, dy = b[0] - elbow[0], b[1] - elbow[1]
    angle = atan2(dy, dx)
    cuff = turn((-8, 0), angle, b)
    line = curve(a, elbow, cuff)
    p.line(line, 61, RIM)
    p.line(line, 54, linear(a, b, "314b6aff", "486486f2", "6789a7ed"))
    p.taper(curve(a, elbow, cuff), 13, "ced6ed44")
    with p.joint(*b, q["palm"]):
        glove = "M-4 -18 Q7 -16 27 -41 C43 -51 48 -35 31 -21 C63 -22 94 -29 94 -6 Q90 32 3 17 Z"
        p.body(
            glove, radial(29, 32, 62, "2e4167f8", "7a95b9ed", "fbe7d2ef", "fff2deff"), PEARL, 3.4
        )
        p.taper("M33 -20 Q40 -5 68 -4", 3.6, "626581d5")
        p.taper("M25 14 Q67 25 88 0", 3.0, PALE)
    with p.joint(*b, angle):
        p.body(
            "M-22 -34 Q-29 0 -20 35 L8 33 Q-1 1 9 -33 Z", cuff_color((0, -32), (0, 32)), PEARL, 3.2
        )


def gathering(q):
    """The point where the knit gathers, in head coordinates."""
    x = 245 + 9 * q["swing"] + 12 * q["tilt"]
    y = 107 + 4 * sin(3.64 * q["t"]) - 8 * q["tilt"]
    return x, y


def beanie(p, q, *, bobble=True):
    """One continuous knit crown. The pom follows the soft gathered seam."""
    x, y = gathering(q)
    crown = (
        f"M279 300 C242 276 219 229 226 186 C229 158 236 132 {x} {y} "
        "C284 78 386 57 454 150 Q343 178 321 285 Z"
    )
    p.body(
        crown,
        radial(269, 118, 181, "eeded2cc", "90a6c9c7", "526e94b6", "1b3353db", "7484b5ac"),
        RIM,
        4.2,
    )
    with p.clip(crown):
        # Broad, softly tapered gathers meet at the pom. A few crystals catch
        # the light along the upper contour, leaving the larger shape clear.
        p.taper(curve((x, y), (235, 157), (245, 211), (280, 270)), 16, "3e547576")
        p.taper(curve((x + 2, y), (277, 134), (294, 164), (299, 226)), 12, "f4f0ef60")
        p.taper(curve((x + 7, y), (310, 96), (345, 128), (375, 173)), 13, "4f61895d")
        p.taper(curve((x + 6, y), (342, 73), (392, 118), (412, 160)), 8, "fff3dc82")
        p.feather(curve((x, y), (264, 138), (256, 182), (283, 236)), 11, 3.5, 96, 11, 0, PALE)
        p.feather(curve((x, y), (295, 112), (325, 143), (334, 184)), 13, 3.8, 46, 10, 0, SILK, 1)
        p.dust((220, 78, 239, 187), 602, 676, size=1.6)
    p.feather(curve((x, y), (284, 78), (386, 57), (454, 150)), 11, 3.7, 146, 9, -1, PEARL, 1)
    p.feather("M228 164 Q210 243 278 297", 9, 2, 123, 10, 0, PALE)
    # Turned-up ribbing follows the curve of the forehead and tucks behind the ear.
    brim = (
        "M273 310 C245 246 303 141 420 135 Q465 131 473 169 "
        "C393 178 361 219 336 309 Q302 330 273 310 Z"
    )
    p.body(
        brim,
        linear((323, 161), (367, 218), "fff0d7fd", "acb8cde6", "7d92b5ed", "415779f9", "eeded4e4"),
        PEARL,
        4.5,
    )
    with p.clip(brim):
        for a, b, c in [
            ((254, 295), (286, 270), (343, 283)),
            ((256, 264), (291, 239), (350, 260)),
            ((270, 225), (309, 208), (359, 242)),
            ((289, 193), (324, 187), (371, 228)),
            ((316, 166), (356, 173), (383, 213)),
            ((346, 145), (382, 151), (396, 201)),
            ((377, 129), (407, 145), (414, 193)),
            ((407, 126), (438, 149), (437, 183)),
        ]:
            p.line(curve(a, b, c), 6.0, "182b4b56")
            p.taper(curve(a, (b[0] + 5, b[1] - 9), c), 6.0, "fff9e5ad", 1.0)
    p.taper("M273 309 C249 230 319 146 423 135", 5.7, LIGHT)
    if bobble:
        pompom(p, x, y, q["t"], q["swing"])


def dress(p, q, hat):
    """Paint in puppet coordinates. The caller places the boots on the pane."""
    legs(p, q)
    outer_arm(p, q)
    with p.joint(*q["root"], q["lean"]):
        p.c.translate(-400, -504)
        tail(p, q)
        coat(p)
        near_arm(p, q)
        collar(p)
    with p.joint(*q["pivot"], q["tilt"]):
        p.c.translate(-435, -372)
        expression(p, q)
        hat(p, q)
        hair(p, q)
        ear(p, q)


def draw_pip(t, *, hat=cap, performance=pose):
    p = Glass(PIP_BOX)
    q = performance(t)
    with p.joint(*ORIGIN, 0, UNIT):
        p.c.translate(-400, -786)
        dress(p, q, hat)
    return p
