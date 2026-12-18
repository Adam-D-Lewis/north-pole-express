"""B17. A standing reindeer calf on Pip's pane, in 1280 x 720 design units.

The same drawing makes the first frame of the isolated Wan take and the
crystalline figure in the window. All four legs are chains of rigid bones.
"""

from math import acos, atan2, copysign, hypot, sin, sqrt

import skia as sk
from fawn import DEER_BOX, POLL, head
from icework import (
    COLD,
    LIGHT,
    PALE,
    PEARL,
    SILK,
    Glass,
    bump,
    curve,
    ease,
    glide,
    linear,
    radial,
    turn,
)
from pip_performance import mitten

START = (715.0, 466.0)
HEAD = 0.446
FLOOR = 598.0


def plus(a, b):
    return a[0] + b[0], a[1] + b[1]


def minus(a, b):
    return a[0] - b[0], a[1] - b[1]


def along(a, b, u):
    return (a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1]))


def elbow(a, b, ab, bc, sign):
    """Intersection of two circles. A knee points forward, a hock backward."""
    dx, dy = minus(b, a)
    distance = hypot(dx, dy)
    if not abs(ab - bc) < distance < ab + bc + 1e-4:
        raise ValueError(f"Unreachable joint {a} {b} at {distance}, expected {ab} + {bc}")
    reach = (ab * ab - bc * bc + distance * distance) / (2 * distance)
    offset = sqrt(max(0, ab * ab - reach * reach)) * sign
    return (
        a[0] + (dx * reach + dy * offset) / distance,
        a[1] + (dy * reach - dx * offset) / distance,
    )


def velvet(p):
    """Two small, clean, branching antlers with a few tips of hoarfrost."""
    for i, (stem, width) in enumerate(
        [
            ("M-14 -1 C-7 -65 70 -64 65 -137", 12),
            ("M15 -54 Q-1 -68 9 -100", 6.4),
            ("M53 -95 Q87 -93 107 -118", 7.8),
            ("M6 9 C54 -67 163 -10 178 -117", 13.8),
            ("M85 -36 Q112 -45 113 -78", 8.5),
            ("M153 -63 Q193 -54 219 -90", 8.6),
        ]
    ):
        p.taper(stem, width, PEARL, 1.9)
        p.feather(stem, 11 if i in (0, 3) else 9, 2.8, 771 + i, 11, 0, SILK)
    for x, y in [(65, -137), (178, -117), (219, -90)]:
        p.dot(x, y, 2.6, LIGHT)


def limb(a, back, near, angle, foot, hoof):
    # Shoulder, elbow, carpus, fetlock, hoof. For the hind legs the
    # corresponding landmarks are the pelvis, stifle, hock, fetlock and hoof.
    upper, lower, cannon = (43, 50, 51) if back else (34, 45, 45)
    ankle = plus(foot, turn((3, -13), hoof))
    d = hypot(*minus(ankle, a))
    if d > upper + lower + cannon:
        raise ValueError(f"Overextended {back=} {near=} {d=} {a=} {foot=}")
    # Limit the elbow as the wrist opens, before the chain locks straight.
    axis = atan2(a[0] - ankle[0], ankle[1] - a[1])
    limit = acos(
        max(
            -1.0,
            min(1.0, (d * d + upper * upper - (lower + cannon - 0.004) ** 2) / (2 * d * upper)),
        )
    )
    delta = angle - axis
    # Ease into the last part of the range so the knee never snaps.
    if limit < abs(delta) + 0.05:
        offset = min(0.05, limit)
        u = max(0.0, abs(delta) - limit + offset)
        delta = copysign(limit - offset * offset / (offset + u) if offset else 0.0, delta)
    joint = plus(a, turn((0, upper), axis + delta))
    knee = elbow(joint, ankle, lower, cannon, 1 if back else -1)
    return (a, joint, knee, ankle, foot), hoof, near, back


# Shoulder and hip displacement sampled from the Calf17 Wan take with
# pyramidal Lucas-Kanade tracking. Keep a rigid back. The timing below
# stretches the first curious look and makes room for the last nuzzle.
# Source frame, display time, shoulder dx/dy, pelvis dx/dy in window pixels.
BOUND = (
    (0, 11.74, 0, 0, 0, 0),
    (4, 11.99, -1, 2, -2, 1),
    (6, 12.14, -5, 3, -6, 2),
    (8, 12.28, -9, 12, -10, 5),
    (10, 12.41, -12, 15, -15, 9),
    (11, 12.48, -14, 15, -16, 11),
    (13, 12.60, -24, 0, -23, 17),
    (14, 12.66, -30, -15, -32, 20),
    (16, 12.78, -41, -37, -45, 13),
    (18, 12.90, -52, -50, -55, 1),
    (19, 12.96, -61, -43, -61, -8),
    (20, 13.02, -66, -37, -65, -14),
    (21, 13.08, -74, -15, -76, -21),
    (22, 13.14, -78, -4, -82, -21),
    (24, 13.26, -84, 15, -97, -18),
    (26, 13.38, -89, 19, -105, -11),
    (28, 13.50, -95, 21, -110, -3),
    (30, 13.62, -95, 21, -110, 5),
)


# Smooth tracking jitter before converting the two points to a rigid transform.
def motion_track(component):
    values = []
    for _, t, sx, sy, hx, hy in BOUND:
        v = ((sx + hx) * 0.5, (sy + hy) * 0.5, atan2(hy - sy, 102 + hx - sx) * 0.9)[component]
        values.append((t, v))
    return (
        [values[0]]
        + [
            (t, (values[i - 1][1] + 4 * v + values[i + 1][1]) / 6)
            for i, (t, v) in enumerate(values[1:-1], 1)
        ]
        + [values[-1]]
    )


TRAVEL, RISE, PITCH = [motion_track(k) for k in range(3)]


def stance(t):
    x = glide(t, *TRAVEL, (13.88, -100), (14.14, -103), (14.85, -99))
    y = glide(t, *RISE, (13.87, 2), (14.10, 5), (14.49, 2), (14.81, 0), (15.0, 1.2))
    pitch = glide(t, *PITCH, (13.87, -0.018), (14.15, -0.047), (14.72, 0.02), (15.0, 0))
    center = turn((-51, 0), pitch, (START[0] + 51 + x, START[1] + y))
    neck = glide(
        t,
        (11.41, -0.31),
        (11.83, -0.43),
        (12.05, -0.32),
        (12.41, -0.72),
        (12.57, -0.76),
        (12.83, -0.32),
        (12.97, -0.35),
        (13.14, -0.64),
        (13.42, -0.76),
        (13.71, -0.59),
        (14.08, -0.80),
        (14.34, -0.74),
        (14.85, -0.48),
        (15.0, -0.51),
    )
    tilt = glide(
        t,
        (11.41, -0.12),
        (11.85, -0.34),
        (12.05, -0.065),
        (12.48, -0.62),
        (12.75, -0.38),
        (12.93, -0.23),
        (13.19, -0.37),
        (13.46, -0.51),
        (13.71, -0.39),
        (14.04, -0.82),
        (14.36, -0.82),
        (14.81, -0.20),
        (15.0, -0.25),
    )
    blink = 1 - max(
        bump(t, 11.59, 0.078), bump(t, 12.48, 0.083), bump(t, 13.44, 0.066), bump(t, 14.16, 0.13)
    )
    twitch = (
        bump(t, 11.75, 0.22) * 0.33 * sin(19 * (t - 11.72))
        + 0.12 * bump(t, 12.53, 0.17)
        + 0.19 * bump(t, 12.92, 0.18)
        - 0.25 * bump(t, 13.43, 0.125)
        + 0.21 * bump(t, 14.61, 0.12)
    )
    tail = (
        0.24 * bump(t, 11.97, 0.43) * sin(14 * t)
        - 0.35 * bump(t, 12.54, 0.2)
        + 0.48 * bump(t, 13.35, 0.22)
        - 0.17 * bump(t, 14.58, 0.28)
    )
    return {
        "t": t,
        "center": center,
        "pitch": pitch,
        "neck": neck,
        "tilt": tilt,
        "blink": blink,
        "twitch": twitch,
        "tail": tail,
    }


# Each foot has its own time of release and landing. The starting and ending
# coordinates are absolute points on the glass, independent of torso sway.
# (time, travel along the pane, lift above the frost, hoof angle, upper angle)
# Wan frames 11-30 provide the order of the footfalls and the asymmetry of
# the two forelegs. Key the feet explicitly where their silhouettes merge.
# Keep the toes in place during the push and stagger the four impacts.
FEET = {
    (False, True): (
        (11.82, 0, 0, 0, -0.40),
        (12.03, -10, 12, -0.34, -0.46),
        (12.25, -14, 0, 0, -0.51),
        (12.43, -14, 0, 0, -0.55),
        (12.62, -21, 59, -0.99, -0.06),
        (12.79, -63, 100, -0.52, 0.48),
        (12.90, -109, 103, -0.09, 0.85),
        (13.025, -126, 65, 0.24, 0.03),
        (13.15, -115, 24, 0.15, -0.23),
        (13.25, -100, 0, 0, -0.27),
        (13.45, -100, 0, 0, -0.81),
        (13.79, -100, 0, 0, -0.40),
    ),
    (False, False): (
        (12.23, 0, 0, 0, -0.689),
        (12.56, 0, 0, 0, -0.72),
        (12.75, -30, 53, -1.18, -0.33),
        (12.92, -106, 91, -0.84, 0.28),
        (13.04, -122, 64, -0.32, 0.10),
        (13.16, -105, 34, -0.18, -0.15),
        (13.31, -100, 0, 0, -0.5),
        (13.50, -100, 0, 0, -0.89),
        (13.8, -100, 0, 0, -0.689),
    ),
    (True, True): (
        (12.18, 0, 0, 0, 0.61),
        (12.55, 0, 0, 0, 0.83),
        (12.855, 0, 0, 0, -0.10),
        (13.03, 25, 34, -1.12, -0.36),
        (13.18, -9, 63, -1.09, 0.42),
        (13.32, -54, 53, -0.77, 0.83),
        (13.52, -100, 0, 0, 0.81),
        (13.81, -100, 0, 0, 0.61),
    ),
    (True, False): (
        (12.16, 0, 0, 0, 0.40),
        (12.52, 0, 0, 0, 0.52),
        (12.68, 0, 0, 0, -0.18),
        (12.82, 17, 16, -1.18, -0.55),
        (12.99, 35, 51, -1.05, -0.73),
        (13.145, -1, 71, -1.17, 0.06),
        (13.32, -65, 52, -0.89, 0.54),
        (13.535, -100, 0, 0, 0.61),
        (13.76, -100, 0, 0, 0.40),
    ),
}


def skeleton(t):
    q = stance(t)

    def point(u, v):
        return turn((u, v), q["pitch"], q["center"])

    q["throat"] = point(1, -12)
    # Solve the two neck and head angles for a nose touch, keeping the actual
    # skull size, the neck length and every hoof position unchanged.
    contact = ease(13.62, 14.03, t) * (1 - ease(14.29, 14.70, t))
    if contact:
        tip = plus(mitten(t), (3.3, -1.75))
        poll = elbow(q["throat"], tip, 75, HEAD * hypot(118, 41), -1)
        dx, dy = minus(poll, q["throat"])
        tilt = atan2(poll[1] - tip[1], poll[0] - tip[0]) - atan2(41, 118)
        q["neck"] += (atan2(dx, -dy) - q["neck"]) * contact
        q["tilt"] += (tilt - q["tilt"]) * contact
    q["poll"] = turn((0, -75), q["neck"], q["throat"])
    q["nose"] = turn((-118 * HEAD, -41 * HEAD), q["tilt"], q["poll"])
    limbs = []
    for near in (False, True):
        for back in (True, False):
            if back:
                root = point(102 if near else 110, -4)
                base = 81 if near else 133
            else:
                root = point(0 if near else 11, 0)
                base = -10 if near else 28
            track = FEET[back, near]
            x, height, hoof, angle = [
                glide(t, *[(row[0], row[j]) for row in track]) for j in range(1, 5)
            ]
            foot = (START[0] + base + x, FLOOR - (0 if near else 3) - height)
            limbs.append(limb(root, back, near, angle, foot, hoof))
    q["limbs"] = limbs
    return q


def hoofprint(p, chain, front=0.0):
    (a, b, k, h, f), angle, near, back = chain
    if front:
        # A folded knee is largely hidden when seen end-on. Run its
        # contour along the tendon to the visible part of the shin.
        b = along(b, (b[0], a[1] + 0.32 * (h[1] - a[1])), front)
        k = along(k, (k[0], a[1] + 0.57 * (h[1] - a[1])), front)

    def border(side):
        # Analytic normals keep the limb the same width through the bend.
        points = [a, b, k, h]
        widths = (23, 14, 6.2, 4.6) if back else (15, 10, 5.4, 4.3)
        result = []
        for i, pt in enumerate(points):
            dx, dy = minus(points[min(3, i + 1)], points[max(0, i - 1)])
            # When a folded knee points at the camera its projected bone
            # can double back. Keep the long edges of the shin apart.
            w = side * widths[i] * (1 - front * (0.75, 0.33, 0.12, 0.0)[i])
            u = w / hypot(dx, dy)
            result.append(plus(pt, along((u * dy, -u * dx), (w, 0), front)))
        return result

    left, right = border(-1), border(1)

    def edge(pts):
        a, b, k, h = pts
        s = curve(a, along(a, b, 0.6))
        s.quadTo(*b, *along(b, k, 0.44)).lineTo(*along(b, k, 0.82))
        s.quadTo(*k, *along(k, h, 0.22)).quadTo(*along(k, h, 0.71), *h)
        return s

    path_l, path_r = edge(left), edge(right)
    area = (
        sk.Path()
        .addPath(path_l)
        .addPath(sk.Path().reverseAddPath(path_r), sk.Path.kExtend_AddPathMode)
        .close()
    )
    light = PEARL if near else "a5bfdfee"
    p.body(
        area,
        linear(
            a,
            h,
            *(
                ("4c5f8c00", "a4b5cec9", "526b95cb", "b6c2cddb")
                if near
                else ("394666c8", "32476bda", "577396c6", "809ab7dc")
            ),
        ),
        None,
    )
    for contour in (path_l, path_r):
        p.line(
            contour, 1.72 if near else 1.43, linear(a, along(b, k, 0.57), "fff5dc00", light, light)
        )
    if near:
        p.taper(curve(plus(b, (-2, 0)), along(b, k, 0.52), plus(k, (-2, 0))), 1.7, COLD)
        p.taper(curve(plus(k, (-2, 3)), plus(h, (-1, 0))), 1.48, PALE)
    with p.joint(*f, angle):
        p.body(
            "M-2 -15 Q4 -18 8 -13 L7 -4 Q4 1 -10 0 Q-13 -4 -2 -15 Z",
            linear((-5, -13), (5, -1), "dbcabd", "495773", "23314c"),
            light,
            1.48,
        )
        p.taper("M-4 -2 L2 -11", 1.44, SILK)


def barrel(p, q, front=0.0):
    with p.joint(*q["center"], q["pitch"]):
        with p.joint(125 - 73 * front, -20 + 11 * front, q["tail"], 1 - 0.82 * front):
            p.body(
                "M-9 1 C9 -8 15 -3 21 -21 Q32 -1 5 12 Z",
                radial(16, -12, 22, "fff2db", "c5cde1cc", "65789feb"),
                SILK,
                1.78,
            )
            p.taper("M2 4 Q17 1 21 -17", 2.2, LIGHT)
        side = (
            "M-19 -15 C-45 25 -10 47 31 38 C67 30 63 19 99 35 "
            "Q123 49 133 12 C144 -24 116 -40 82 -35 C45 -30 38 -29 23 -33 C4 -33 2 -10 -19 -15 Z"
        )
        p.body(
            side,
            linear((49, -35), (57, 40), "c4d1e4e1", "617da5cd", "2e4a70ae", "849ac5cc", "e0d8d1d6"),
            None,
        )
        with p.clip(side):
            p.oval(98, 14, 58, 52, radial(103, 19, 48, "506389da", "6786b045", "b1bad700"))
            p.taper("M14 -28 C78 -8 112 -60 137 -2", 10, "effaff73")
            p.taper("M-6 34 C53 44 71 4 97 33", 6, PALE)
            for i, (x, y, r) in enumerate(
                [
                    (31, -12, 2.9),
                    (45, -7, 2.25),
                    (59, -13, 3.6),
                    (69, -4, 2.0),
                    (76, -18, 2.57),
                    (91, -15, 2.0),
                ]
            ):
                p.oval(x, y, r * 1.12, r * 0.8, "fff6e5d7")
            p.dust((-19, -34, 149, 74), 480, 976, size=0.64)
        p.feather(
            "M23 -33 C48 -22 80 -44 108 -34 Q143 -25 133 12",
            5.8,
            2.1,
            481,
            6.3,
            0,
            PEARL,
            trim=False,
        )
        p.taper("M-24 17 C-4 63 63 21 90 31", 2.2, PEARL, 0.5)
        p.taper("M132 15 Q137 -17 111 -25", 2.4, LIGHT)
        p.feather("M18 24 C37 22 45 7 52 5 Q64 2 62 9", 7.5, 1.7, 223, 5.5, 0, PALE, 1)
        p.taper("M97 23 C77 23 72 3 96 -3", 1.7, "fbecddd2")


def neck(p, q, front_view=0.0):
    # Both sides of the neck are tangent to the moving skull and shoulder.
    a, b = q["poll"], q["throat"]
    left = turn((-18, 4), q["neck"], a)
    right = turn((20, -2), q["neck"], a)
    breast = turn((-20, 25), q["pitch"], q["center"])
    shoulder = turn((23, -33), q["pitch"], q["center"])
    near_edge = turn((-45, -11), q["pitch"], b)
    far_edge = turn((13, -38), q["pitch"], b)
    if front_view:
        # Round the breast toward the camera, keeping a single pair of
        # edges attached to the moving jaw through the whole turn.
        center = q["center"]
        breast = along(breast, plus(center, (-18, 25)), front_view)
        shoulder = along(shoulder, plus(center, (18, 25)), front_view)
        near_edge = along(near_edge, plus(center, (-40, 0)), front_view)
        far_edge = along(far_edge, plus(center, (40, 0)), front_view)
    front = curve(left, turn((-18, 26), q["neck"], a), near_edge, breast)
    back = curve(right, turn((17, 31), q["neck"], a), far_edge, shoulder)
    form = sk.Path().addPath(front)
    form.quadTo(*plus(b, (14 * (1 - front_view), 63)), *shoulder)
    form.addPath(sk.Path().reverseAddPath(back), sk.Path.kExtend_AddPathMode).close()
    # The shoulder curves down into the barrel under the fringe.
    neck_fill = linear(left, plus(right, (15, 5)), "f4e5ceec", "9eb4d6ee", "455d85de", "455e86bf")
    p.body(form, neck_fill, None)
    p.feather(front, 8.6, 2.5, 54, 5.2, 1, PEARL, trim=False)
    p.line(back, 1.82, SILK)
    if front_view:
        p.feather(back, 8.6 * front_view, 2.3 * front_view, 54, 5.2, -1, PEARL, trim=False)
    with p.clip(form):
        p.taper(
            curve(left, plus(left, (3, 32)), plus(b, (-36 + 32 * front_view, -6)), breast),
            7.8,
            "fff1d8b6",
        )
        p.feather(
            curve(plus(a, (2, 11)), plus(a, (12, 27)), plus(b, (-25, -4)), plus(b, (-7, 37))),
            8.4,
            1.9,
            880,
            6,
            0,
            "ffecdfc2",
            1,
        )


def trunk(p, q):
    barrel(p, q)
    neck(p, q)
    with p.joint(*q["poll"], q["tilt"], HEAD):
        p.c.translate(-POLL[0], -POLL[1])
        head(p, q, antlers=velvet)


def draw(t):
    q = skeleton(t)
    p = Glass(DEER_BOX)
    for chain in q["limbs"][:2]:
        hoofprint(p, chain)
    trunk(p, q)
    for chain in q["limbs"][2:]:
        hoofprint(p, chain)
    return p
