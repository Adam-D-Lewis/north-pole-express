"""Pip, drawn one pose at a time directly onto the cold pane."""

from crystal import *
from functools import lru_cache

BASE = pt(1032, 607)
PINCH = 48.775
CLENCH = 49.031


def bell(t, a, b, c, d):
    return ease(a, b, t) * ease(d, c, t)


def angles(t):
    wave = bell(t, 42.0, 42.54, 43.33, 43.72)
    magic = bell(t, 43.23, 43.78, 47.29, 47.8)
    hop = bump(t, 48.79, 0.21)
    surprise = bell(t, 48.73, 49.026, 49.51, 50.01)
    pat = bell(t, 49.27, 49.96, 50.44, 51.11)
    down = bell(t, 50.79, 51.41, 52.13, 52.66)
    smile = bell(t, 52.25, 52.84, 53.43, 53.96)
    vanish = ease(53.25, 54.28, t)
    lean = (
        0.055 * sin(t * 3.6)
        - 0.18 * magic
        + 0.115 * wave
        + 0.17 * surprise
        - 0.125 * pat
        - 0.205 * down
        + 0.152 * smile
    )
    offset = pt(
        0,
        -1.9 * sin(t * 4.53)
        + 0.8 * cos(t * 7.114)
        + 6.0 * down
        + 4.8 * bump(t, 49.138, 0.116)
        - 5.4 * hop,
    )
    ball = BASE + pt(2.0, -58.0) + offset
    torso = at(ball, lean)
    head = torso(0, -102)
    tilt = (
        lean * 0.72
        + 0.099 * sin(t * 4.35 - 0.24)
        + 0.21 * wave
        + 0.12 * surprise
        - 0.224 * pat
        - 0.284 * down
        + 0.162 * smile
    )
    return locals()


def cap(q, d):
    t = d["t"]
    c = d["head"]
    a = d["tilt"]
    h = at(c, a)
    # A little hook of wool drawn in frost, drooping towards the sketched fawn.
    end = h(-94 + 7 * sin(t * 4.6), -22 + 6.0 * sin(t * 6.39))
    freeze = bell(t, 48.20, 48.65, 49.08, 49.32)
    end = mix(end, pt(923, 413), freeze)
    end = mix(end, h(-62, -42 + 3.0 * cos(t * 29.0)), d["pat"] * 0.95)
    end += pt(9, -12) * bump(t, 49.26, 0.145)
    p = end + pt(2, -10)
    up = mix(h(-36, -84), p, 0.41) + pt(-2, -18)
    rim = [
        h(-34, -12),
        h(-39, -37),
        h(-52, -41),
        mix(h(-54, -49), p, 0.57) + pt(-1, -7),
        p,
        mix(p, up, 0.56) + pt(-8, -1),
        up,
        h(-25, -71),
        h(9, -64),
        h(29, -42),
        h(33, -18),
        h(27, -4),
        h(0, -17),
    ]
    q.island(rim, col(0.541, 0.063), 1.55, WHITE, 2.86, 142)
    q.fern([h(25, -27), h(13, -52), h(-19, -63), up + pt(-1, 6), p + pt(2, -9)], 5.0, 1.01, 3.8, 54)
    q.fern([h(-23, -28), h(-31, -48), h(-55, -55), mix(p, up, 0.66)], 3.6, 0.91, 3.3, 113)
    for i in range(3):
        q.line(
            [h(-21 + i * 12, -28), h(-25 + i * 11, -45), h(-34 + i * 8, -55), h(-42 + i * 9, -62)],
            0.73,
            LINEN,
            2.1,
        )
    q.fern([h(14, -36), h(1, -43), h(-24, -51), h(-43, -51)], 4.0, 0.92, 2.42, 62)
    q.flecks(h(-12, -46), (33.0, 11.0), 82, 31)
    return end


def face(q, d):
    t = d["t"]
    s = d["surprise"]
    inspect = d["down"]
    wave = d["wave"]
    m = d["magic"]
    laugh = d["smile"]
    c = d["head"]
    a = d["tilt"]
    h = at(c, a)
    p0 = cap(q, d)
    # Scalloped ears and a double ice ridge along the right ear.
    for sig in [-1, 1]:
        b = at(h(25 * sig, 3), a, sig, 1.0)
        q.island(
            [b(-1, 1), b(13, -3), b(31, -8), b(21, 4), b(13, 13), b(3, 13)],
            col(0.61, 0.271),
            1.54,
            WHITE,
            2.0,
            74,
        )
        q.line([b(2, 7), b(11, 1), b(22, -4), b(15, 5), b(9, 9)], 1.0, HAZE)
        q.line([b(4, 13), b(15, 10), b(21, 4)], 1.0, LINEN, 1.56)
    outline = [
        h(-32, -4),
        h(-27, -18),
        h(-13, -29),
        h(12, -27),
        h(27, -18),
        h(32, -1),
        h(27, 12),
        h(19, 21),
        h(5, 27),
        h(-12, 26),
        h(-27, 19),
        h(-33, 10),
    ]
    q.island(outline, col(0.89, 0.254), 1.92, WHITE, 2.6, 15)
    q.ellipse(h(-5, 3), 27, 21, a, col(0.737, 0.417), 0.0)
    q.flecks(h(-1, 1), (30.0, 23.0), 241, 21, (TINT, HAZE, LINEN), (0.16, 0.62))
    for sgn in [-1, 1]:
        x = -5 + sgn * 16
        q.ellipse(h(x, 9), 7, 4.9, a, col(0.722, 0.69, 0.022, 0.118), 0.0)
        q.flecks(h(x, 9), (7.0, 4.0), 14, 21, (LINEN, WHITE), (0.3, 0.65))
    q.fern([h(29, 0), h(25, 11), h(11, 21), h(-6, 24), h(-22, 20)], 4.4, 1.03, 3.08, 28)
    # Soft translucent hatband, windswept fringe.
    q.island(
        [
            h(-34, -15),
            h(-31, -26),
            h(-14, -35),
            h(12, -33),
            h(29, -25),
            h(35, -6),
            h(29, 1),
            h(21, -13),
            h(7, -21),
            h(-13, -24),
        ],
        col(0.78, 0.144),
        1.82,
        ICE,
        2.3,
        137,
    )
    q.stitch([h(-33, -21), h(-13, -31), h(9, -29), h(23, -23), h(32, -8)], 14, 3.0, 0.97)
    for j in range(5):
        u = j * 7 - 27
        q.line([h(u + 11, -23), h(u, -23), h(u - 9, -19), h(u - 10, -13)], 1.33, ICE, 1.91, j)
    q.fern([h(16, -19), h(4, -27), h(-19, -26), h(-34, -24), h(-45, -32)], 5.3, 1.34, 3.06)
    q.line([h(17, -17), h(23, -6), h(21, 2), h(17, 7)], 1.39, LINEN, 2.0)
    watch = bell(t, 47.88, 48.52, 50.37, 51.06)
    blink = max(bump(t, u, 0.059) for u in (42.038, 43.348, 46.286, 48.959, 50.71, 52.373))
    for sig in [-1, 1]:
        close = max(blink, bump(t, 53.025, 0.13) if sig == 1 else 0.0)
        x = -6.1 + sig * 12.7
        # The cutouts let the indigo night show through.
        size = (1.0 - close) * (0.97 + 0.32 * s - 0.12 * inspect)
        p = h(x, -1 + 0.72 * sig)
        if size > 0.148:
            q.ellipse(p, 6.32, 5.9 * size, a, col(0.962, 0.701), 0.81, INK)
            eye = p + turn(a) @ pt(
                -0.55 - 1.68 * max(m, watch, inspect) + 1.81 * wave + 0.38 * laugh,
                1.49 * inspect - 1.58 * watch,
            )
            q.ellipse(eye, 3.79, 5.1 * size, a, NAVY, 0.0)
            q.dot(eye + pt(-1, -1.74 * size), 1.04, WHITE)
        top = [
            h(x - 6.3, 0.1 + sig * 0.7),
            h(x - 3, -4.6 * size + sig * 0.74),
            h(x + 2, -5.2 * size + sig * 0.69),
            h(x + 6.2, -0.11 + sig * 0.74),
        ]
        q.line(top, 1.26, NAVY)
        dy = 2.2 * sig * d["pat"] - 2.5 * s - 1.3 * watch - 1.4 * wave + 0.45 * inspect
        q.line([h(x - 5.1, -9.3 + dy), h(x - 0.8, -12.72 + dy), h(x + 5.0, -11.0 + dy)], 1.34, INK)
    q.ellipse(h(-8.5, 5.53), 4.41, 3.31, a + 0.18, FIRE, 0.92, WHITE)
    q.dot(h(-10.11, 4.37), 1.0, WHITE)
    startle = max(s, bump(t, 48.313, 0.19))
    if startle > 0.54:
        q.ellipse(h(-7.0, 14.64), 2.97, 4.26 * startle, a, NAVY, 0.68, LINEN)
    else:
        n = d["pat"] + inspect
        q.line(
            [
                h(-18, 11 + 5 * n),
                h(-14, 14.84 + 1.5 * n),
                h(-8.0, 16.35 - 3.0 * n),
                h(1.3, 15.67 - 3.0 * n),
                h(7.61, 11.71 + 2.0 * n),
            ],
            1.6,
            NAVY,
        )
        q.line(
            [h(-13.0, 17.12 - 1.4 * n), h(-6.0, 19.0 - 3.0 * n), h(0.33, 17.97 - 3.75 * n)], 1.0, LINEN
        )
        if laugh > 0.24:
            q.island([h(-18, 11), h(-9, 15), h(6.7, 11.7), h(-2, 19), h(-11, 18)], NAVY, 0.6, NAVY)
    return p0


def pompom(q, p, scale=1.0):
    q.ellipse(p, 10.72 * scale, 10.6 * scale, 0, BERRY, 1.2, PINK)
    rng = Random(7321)
    for j in range(52):
        a = j * 2.4
        d = pt(cos(a), sin(a)) * scale
        color = rng.choice([BERRY, BERRY, col(1, 0.021, 0.431), PINK, BERRY])
        q.stroke(
            [p + d * rng.uniform(1.0, 5.0), p + d * rng.uniform(8.0, 12.0)],
            rng.uniform(0.91, 1.35) * scale,
            color,
        )
    q.flecks(
        p + pt(-2, -3) * scale,
        (8 * scale, 7 * scale),
        22,
        52,
        (PINK, col(0.98, 0.19, 0.84), BERRY),
        (0.37, 0.89),
    )
    q.spark(p + pt(-4.28, -5.37) * scale, 3.26 * scale, WHITE)


def boot(q, p, signal, a=0):
    h = at(p, a, signal, 1.0)
    q.island(
        [
            h(-8, -23),
            h(10, -23),
            h(10, -12),
            h(16, -12),
            h(20, -17),
            h(25, -14),
            h(21, -4),
            h(12, 0),
            h(-8, 0),
            h(-11, -5),
        ],
        col(0.67, 0.11),
        1.64,
        ICE,
        2.0,
        11,
    )
    q.line([h(-10, -4), h(4, -3), h(15, -5), h(21, -9), h(22, -13)], 1.0, LINEN, 1.86, 17)
    q.island(
        [h(-11, -21), h(12, -20), h(13, -27), h(-12, -28)], col(0.69, 0.24), 1.3, ICE, 2.94, 314, False
    )
    q.stitch([h(-10, -23), h(10, -22)], 6, 2.0, 0.74)
    q.fern([h(2, -19), h(6, -11), h(16, -8)], 3.0, 0.78, 3.0, 31)


def feet(q, d):
    u = d["down"]
    s = d["surprise"]
    p = d["torso"]
    for sig in [1, -1]:
        foot = BASE + pt(sig * 21.0, -2.0)
        a = 0
        if sig < 0:
            foot += pt(-37, -32) * u + pt(-5, -12) * s + pt(-14, -8) * d["wave"]
            a = 0.72 * u + 0.158 * d["wave"]
        top = p(16.0 * sig, -1.0)
        bot = foot + turn(a) @ pt(0, -21)
        mid = (top + bot) * 0.5 - pt(9.2 * u if sig < 0 else 0, 0)
        q.island(
            [
                top - pt(14, 0),
                mid - pt(12, 0),
                bot - pt(8, 0),
                bot + pt(9, 0),
                mid + pt(12, 0),
                top + pt(14, 0),
            ],
            col(0.61, 0.082),
            1.27,
            LINEN,
            2.36,
            55,
        )
        q.fern([top, mid, bot], 6.0, 0.84, 3.6, 43)
        boot(q, foot, sig, a)


def coat(q, d):
    p = d["torso"]
    q.island(
        [
            p(-21, -65),
            p(-30, -42),
            p(-45, -10),
            p(-50, 1),
            p(-36, 6),
            p(-11, 9),
            p(10, 9),
            p(37, 7),
            p(51, 2),
            p(43, -12),
            p(33, -32),
            p(22, -62),
            p(5, -69),
        ],
        col(0.634, 0.041),
        1.81,
        ICE,
        2.9,
        64,
    )
    hem = [p(-48, -2), p(-33, 2), p(-12, 4), p(17, 4), p(37, 1.8), p(47, -1)]
    q.line(hem, 1.26, LINEN)
    q.stitch(hem, 18, 3.4, 1.0, ICE)
    q.fern([p(-9, -60), p(-11, -28), p(-18, 6)], 4.66, 1.14, 3.74, 19)
    for u in [-32, 3, 27]:
        q.fern([p(u, 1), p(u * 0.884, -9), p(u * 0.64, -21)], 5.96, 0.88, 3.3, 83 + u)
    q.fern([p(26, -31), p(22, -41), p(14, -51), p(10, -58)], 5.4, 0.93, 3.3)
    for z in [-46, -17]:
        x = -9 if z < -38 else -13
        q.ellipse(p(x, z), 4.23, 4.5, 0, DEEP, 1.12, ICE)
        q.spark(p(x, z), 3.47)
    q.island(
        [
            p(-34, -37),
            p(-19, -34),
            p(7, -32),
            p(33, -34),
            p(35, -26),
            p(17, -24),
            p(-8, -24),
            p(-36, -29),
        ],
        DARK,
        1.26,
        ICE,
        1.5,
        91,
    )
    q.island([p(-20, -38), p(-4, -37), p(-4, -24), p(-20, -25)], DARK, 1.95, WHITE, 0.0, 52, False)
    q.line([p(-22, -32), p(-13, -31)], 1.45, ICE)
    for x in (4, 13, 22):
        q.dot(p(x, -28), 0.89, LINEN)


def scarf(q, d):
    p = d["torso"]
    t = d["t"]
    sway = 7.0 * sin(t * 6.79) + 3.0 * sin(t * 10.0)
    path = [p(-7, -67), p(28, -64), p(58, -51 + sway * 0.6), p(87, -48 + sway)]
    q.island(
        [v - pt(0, 10) for v in path] + [v + pt(0, 8) for v in path[::-1]],
        col(0.69, 0.152),
        1.31,
        ICE,
        3.0,
        62,
    )
    for j in range(5):
        start = path[-1] + pt(-2, j * 4.0 - 9.0)
        q.fern(
            [
                start,
                start + pt(14, 3.1 * (j - 2)),
                start + pt(28 + 6 * cos(j * 5), 8.6 * (j - 2) + 5 * sin(j * 0.976 + t * 8.1)),
            ],
            5.0,
            0.83,
            3.0,
            j * 5,
        )
    q.stitch(path, 11, 8.8, 1.6, LINEN)
    q.stitch([k + pt(2.0, 0) for k in path], 11, 6.04, 0.71, HAZE)
    q.island(
        [p(-25, -81), p(-31, -73), p(-23, -62), p(1, -56), p(28, -58), p(35, -68), p(26, -78), p(3, -73)],
        col(0.831, 0.18),
        1.89,
        ICE,
        3.0,
        517,
    )
    q.fern([p(-24, -74), p(-12, -67), p(1, -65), p(19, -65), p(33, -70)], 6.19, 1.0, 3.27, 8)
    q.stitch([p(-27, -70), p(0, -65), p(26, -67)], 6, 7.0, 2.0, LINEN)


def mitten(q, elbow, fist, theta, side):
    h = at(fist, theta, -side, 1.0)
    q.island(
        [
            h(-7, 6),
            h(-11, -3),
            h(-8, -14),
            h(0, -17),
            h(7, -9),
            h(8, -2),
            h(14, -5),
            h(15, 1),
            h(9, 9),
            h(3, 11),
        ],
        col(0.682, 0.099),
        1.53,
        WHITE,
        2.8,
        242,
    )
    q.fern([h(-1, 7), h(-2, -2), h(-3, -11)], 4.14, 0.88, 2.85, 27)
    q.line([h(11, -4), h(8, 0), h(6, 6)], 0.93, LINEN)


def arm(q, shoulder, elbow, wrist, hand, angle, sig):
    a = unit(elbow - shoulder)
    b = unit(wrist - elbow)
    t = unit(a + b)
    va = left(a) * 13.0
    vb = left(b) * 9.9
    vm = left(t) * 12.0
    q.island(
        [shoulder + va, elbow + vm, wrist + vb, wrist - vb, elbow - vm, shoulder - va],
        col(0.64, 0.079),
        1.4,
        ICE,
        2.63,
        533,
    )
    q.fern([shoulder, elbow, wrist], 5.82, 0.91, 3.32, 74)
    q.island(
        [wrist + vb * 1.28, wrist + vb * 1.24 - b * 10, wrist - vb * 1.24 - b * 10, wrist - vb * 1.28],
        col(0.73, 0.266),
        1.26,
        ICE,
        2.37,
        442,
        False,
    )
    q.stitch([wrist + vb * 1.2 - b * 6, wrist - vb * 1.2 - b * 6], 6, 3.42, 0.86)
    mitten(q, elbow, hand, angle, sig)


def point_to(d):
    t = d["t"]
    h = d["torso"]
    a = -0.157
    p = h(-45, -21)
    w = d["wave"]
    m = d["magic"]
    p = mix(p, d["head"] + pt(-65 + 10.0 * sin(10.4 * t), -4.0 + 12 * cos(8.3 * t)), w)
    a = (-pi * 0.814) * (1.0 - w) + (-0.24 + 0.484 * sin(10.4 * t)) * w
    e = (t - 43.61) / 2.77
    theta = clamp(e) * tau * 1.52
    draw = pt(942 + 15.0 * cos(theta), 504.0 + 36.0 * sin(theta))
    p = mix(p, draw, m)
    a = a * (1.0 - m) + (-1.145 + 0.186 * cos(theta)) * m
    tap = sum(bump(t, u, 0.084) for u in [46.9, 47.17])
    p = mix(p, pt(932.0 - 14.0 * tap, 509.0 + 1.82 * cos(t * 6.1)), bell(t, 46.1, 46.59, 47.38, 47.86))
    p = mix(p, d["head"] + pt(-56, -7), d["surprise"])
    a = a * (1.0 - d["surprise"]) - 0.34 * d["surprise"]
    pat = d["pat"]
    p = mix(p, d["head"] + pt(-54, -41.0 + 5.0 * sin(t * 26.0)), pat)
    a = a * (1.0 - pat) - 0.27 * pat
    p = mix(p, h(-64, -39), d["down"])
    p = mix(p, d["head"] + pt(-58, 7), d["smile"])
    a = a * (1.0 - d["smile"]) - 0.43 * d["smile"]
    return p, a


def draw_pip(q, t):
    d = angles(t)
    p = d["torso"]
    hand, a = point_to(d)
    wrist = hand + turn(a) @ pt(0, 11.7)
    shoulder = p(-21, -59)
    elbow = (shoulder + wrist) * 0.5 + pt(-6, 12)
    elbow = mix(elbow, d["head"] + pt(-55, 48), d["pat"])
    feet(q, d)
    coat(q, d)
    arm(q, shoulder, elbow, wrist, hand, a, -1)
    arm2 = bell(t, 48.799, 49.079, 49.35, 49.87)
    b = p(36, -20)
    b = mix(b, d["head"] + pt(48, 27), arm2)
    a2 = pi + 0.597
    a2 = a2 * (1.0 - arm2) + 6.51 * arm2
    soft = d["smile"] * 0.75 + d["vanish"]
    b = mix(b, p(64, -63), min(1.0, soft))
    a2 += 1.51 * soft
    arm(q, p(18, -56), p(51 + 9 * arm2, -42), b + turn(a2) @ pt(0, 10), b, a2, 1)
    scarf(q, d)
    pom = face(q, d)
    if t <= PINCH:
        pompom(q, pom)
    return hand + turn(a) @ pt(0, -16)


def fawn_state(t):
    grab = bell(t, 48.41, 48.77, 49.02, 49.55)
    flex = bump(t, 48.386, 0.115) + bump(t, 49.56, 0.126)
    faceleft = ease(49.69, 50.068, t)
    run = ease(49.912, 50.423, t)
    rhythm = 2.079 * (t - 50.033)
    pulse = sin(pi * rhythm) ** 2
    reach = bell(t, 47.321, 47.78, 48.441, 48.82)
    x = 840.0 + 31 * grab + 13.0 * ease(48.85, 49.588, t)
    x -= max(0.0, t - 50.04) * 255.62 * ease(49.915, 50.714, t)
    y = 605.0 - 75.0 * grab + 12.9 * flex - run * (29.0 * pulse + 0.81)
    y -= 2.61 * reach
    spin = 1.0 - 2 * faceleft
    sign = 1.0 if spin >= 0 else -1.0
    spread = sign * (0.264 + 0.736 * abs(spin))
    body_rotation = sign * (-0.449 * grab - 0.096 * reach + run * 0.142 * sin(tau * rhythm - 0.585))
    root = pt(x, y - 53.0)
    body = at(root, body_rotation, spread, 1.0)
    head = body(36, -46)
    head += pt(sign * 4.0, -13.0) * reach + pt(0, 2.81 * flex)
    head += pt(-8.0, 3.0) * bump(t, 47.19, 0.112)
    target = pt(904, 428)
    head = mix(head, target, grab)
    headangle = sign * (-0.294 * reach - 0.962 * grab + 0.141 * run * sin(tau * rhythm - 0.69))
    headangle += sign * (0.246 * bump(t, 47.47, 0.117) - 0.133 * bump(t, 47.87, 0.144))
    frontness = 1.0 - ease(0.08, 0.77, abs(spin))
    head[0] = root[0] + (head[0] - root[0]) * (1.0 - frontness * 0.7)
    h = at(head, headangle, sign * (0.84 + 0.16 * abs(spin)), 1.0)
    tip = h(29, 7.5)
    pom = mix(h(32, 15.5), pt(923.0, 413.0), grab)
    pom = mix(pom, head + pt(spin * 15, 19), frontness)
    return locals()


def draw_fawn(q, t):
    d = fawn_state(t)
    p = d["body"]
    h = d["h"]
    t = d["t"]
    stride = d["rhythm"] * tau
    run = d["run"]
    s = d["sign"]
    leap = d["grab"]
    flex = d["flex"]
    # Offset left and right legs with a slight delay between fore and hind hooves.
    for side in [-1, 1]:
        for front in [-1, 1]:
            phi = stride + (pi if side == -1 else 0) + (-0.671 if front == 1 else 0.0)
            walk = -run * cos(phi)
            lift = run * max(0, sin(phi))
            a, dz = front * 22.0 + side * 5.6, 5.3
            base = p(a, dz)
            foot = p(
                a + front * 2 + walk * 26.0 + front * leap * 14.0 - 6 * lift,
                51.0 - 10 * flex - 13 * lift - 17 * leap,
            )
            knee = mix(base, foot, 0.51) + pt(-s * front * (3.6 + 6 * lift + 5 * leap), -3.7 * lift)
            ring = pt(5.0, 0.0)
            q.island(
                [
                    base - ring * 1.57,
                    knee - ring * 0.91,
                    foot - ring * 0.74,
                    foot + ring * 0.66,
                    knee + ring * 0.67,
                    base + ring * 1.53,
                ],
                col(0.823, 0.092 if side > 0 else 0.032),
                1.21,
                ICE if side == 1 else HAZE,
                1.84,
                front * 29 + side,
            )
            q.line([foot - ring * 0.67 - pt(0, 4.73), foot + ring * 0.67 - pt(0, 4.25)], 1.12, LINEN)
            q.ellipse(foot + pt(s * 1.6, 0), 4.96, 2.63, 0.06 * walk, col(0.84, 0.26), 1.11, ICE)
            q.fern([base, knee, foot - pt(0, 5.76)], 2.75, 0.79, 2.96)
    tail = p(-33, -5.0)
    q.island(
        [tail, p(-44, -13), p(-48, -24 - 2 * cos(t * 12)), p(-32, -19), p(-26, -12)],
        col(0.82, 0.28),
        1.56,
        WHITE,
        3.0,
        73,
    )
    q.fern([p(-29, -9), p(-44, -19)], 3.0)
    # Neck and body, cut out of one crystal.
    q.island(
        [
            p(-34, 4),
            p(-31, -13),
            p(-21, -21),
            p(5, -20),
            p(16, -25),
            h(-12, -2),
            h(6, 5),
            p(37, -24),
            p(35, 0),
            p(26, 14),
            p(17, 16),
            p(-9, 15),
            p(-22, 19),
        ],
        col(0.733, 0.088),
        1.83,
        ICE,
        2.35,
        418,
    )
    for i in range(4):
        q.fern(
            [p(-32 + i * 15, 1.45), p(-23 + i * 15, -4.5), p(-18 + i * 15, -15.4)],
            3.54,
            0.84,
            2.5,
            63 + i,
        )
    q.fern([p(-25, 9.8), p(-4, 10.0), p(16, 9.0), p(27, 2.0), h(2, 8)], 4.66, 1.13, 2.61)
    for j in range(6):
        q.dot(p(-22 + 5 * j, -8.0 + 3.3 * cos(j * 2.94)), 1.33 if j % 2 else 1.77, WHITE)
    q.line([p(17, -27), p(23, -21), p(36, -17)], 2.01, WHITE, 1.81)
    q.ellipse(p(33, -13), 3.16, 3.8, 0.0, col(1.0, 0.76, 0.0, 0.46), 0.87, ICE)
    if abs(d["spin"]) < 0.715:
        # The fawn faces us briefly as it turns on the glass.
        M = at(d["head"])
        for sign in [-1, 1]:
            a = at(M(sign * 8, -9), 0.0, sign, 1.0)
            q.fern([a(0, 0), a(7, -9), a(14, -24), a(12, -33)], 2.55, 1.81, 2.61, 14)
            q.line([a(0, 0), a(3, -13), a(1, -21)], 1.89, WHITE, 1.76)
            q.line([a(11, -17), a(21, -23), a(22, -27)], 1.65, WHITE, 1.78)
            q.island([a(2, 4), a(22, -1), a(18, 7), a(5, 9)], col(0.78, 0.21), 1.39, LINEN, 2.15)
        q.ellipse(d["head"], 17.0, 18.0, 0, col(0.872, 0.3), 1.56, WHITE)
        for sign in [-1, 1]:
            q.ellipse(M(sign * 8.0, -3), 3.0, 4.5, 0, NAVY, 0.88, WHITE)
            q.dot(M(sign * 8.4, -4.04), 1.0, WHITE)
        q.ellipse(M(d["spin"] * 9.0, 6.0), 5.84, 4.0, 0, NAVY, 1.1, WHITE)
        pompom(q, d["pom"])
        return d
    for sig in [-1, 1]:
        off = 16 if sig > 0 else 0

        def f(x, y):
            return h(x + off, y + (-4.14 if sig > 0 else 0))

        q.fern([f(-5, -10), f(-16, -19), f(-22, -32), f(-26, -41)], 2.37, 1.82, 2.28)
        q.line([f(-20, -27), f(-32, -30), f(-39, -41)], 1.74, ICE, 2.29)
        q.line([f(-12, -17), f(-12, -28), f(-14, -34)], 1.86, ICE, 1.98)
        q.line([f(-32, -31), f(-33, -38)], 1.33, ICE, 1.96)
    q.island(
        [h(-9, 0), h(-25, -4.0), h(-31, -16.0 - 2.27 * sin(9 * t)), h(-17, -14), h(-8, -7)],
        col(0.772, 0.114),
        1.46,
        WHITE,
        2.4,
        237,
    )
    q.fern([h(-11, -3), h(-26, -12)], 2.8, 0.89, 2.45)
    q.island(
        [
            h(-17, -5),
            h(-7, -16),
            h(9, -16),
            h(18, -4),
            h(26, 1),
            h(25, 9),
            h(17, 14),
            h(0, 16),
            h(-13, 11),
        ],
        col(0.791, 0.29),
        1.74,
        ICE,
        2.0,
        171,
    )
    q.flecks(h(1, 4), (14.0, 9.0), 44, 65, (ICE, HAZE, LINEN), (0.26, 0.53))
    q.line([h(11, 7), h(16, 10), h(23, 8)], 1.38, INK)
    q.ellipse(h(25, 4), 5.86, 4.2, d["headangle"], NAVY, 1.13, WHITE)
    q.dot(h(26.0, 2.41), 1.02)
    blink = max(bump(t, u, 0.074) for u in (47.38, 48.835, 50.03, 51.343))
    if blink < 0.83:
        q.ellipse(h(5, -3), 4.63, 6.26 * (1.0 - blink), d["headangle"], NAVY, 1.04, ICE)
        q.dot(h(6, -5.21), 1.46, WHITE)
    else:
        q.line([h(-0.18, -3), h(5, -0.82), h(9, -2)], 1.3, NAVY)
    q.line([h(-0.51, -10), h(5, -11.61), h(9, -10)], 1.14, INK)
    if t > PINCH:
        pompom(q, d["pom"])
    return d


@lru_cache(24)
def puppet_frame(t):
    q = Strokes((801, 293, 439, 366), 4)
    tip = draw_pip(q, t)
    return q.rgba(), q.rect, tip


@lru_cache(24)
def deer_frame(t):
    d = fawn_state(t)
    q = Strokes((int(d["x"]) - 142, 305, 295, 349), 4)
    draw_fawn(q, t)
    return q.rgba(), q.rect


@lru_cache(1)
def fern_ledge():
    q = Strokes((26, 492, 1221, 186), 3)
    p = [
        (57, 570),
        (135, 604),
        (268, 611),
        (460, 606),
        (631, 613),
        (787, 605),
        (946, 611),
        (1068, 607),
        (1151, 597),
        (1193, 552),
        (1184, 522),
        (1163, 520),
        (1154, 532),
        (1159, 539),
        (1166, 534),
    ]
    q.fern(p, 9.2, 1.31, 3.31, 862)
    q.fern(
        [(1121, 604), (1163, 584), (1166, 558), (1153, 553), (1141, 560), (1144, 570), (1152, 568)],
        8.0,
        1.16,
        3.73,
        413,
    )
    q.fern([(1115, 605), (1182, 613), (1213, 590)], 10.0, 1.32, 3.14, 71)
    q.fern([(135, 608), (102, 583), (99, 546), (119, 527), (132, 535), (123, 544)], 8.0, 1.14, 3.58, 31)
    for i in range(10):
        x = 131 + 100 * i
        q.fern([(x, 608), (x + 15, 617), (x + 34, 618), (x + 47, 611)], 4.12, 0.79, 3.2, i)
    return q.rgba(), q.rect


def sparkle(q, p, phase, rng, power=1):
    q.spark(p, (1.0 + 2.26 * sin(phase) ** 2) * power)
    q.dot(p, 0.82 * power)
    for i in range(8):
        d = rng.uniform(0.0, tau)
        q.dot(
            p + rng.uniform(1, 11) * pt(sin(d), cos(d)),
            rng.uniform(0.23, 0.92),
            rng.choice([HAZE, ICE, LINEN]),
        )


def sparkle_cloud(bg, c, t, strength, radius=23, seed=12):
    if strength <= 0:
        return
    q = Strokes((round(c[0]) - 100, round(c[1]) - 96, 202, 201), 2)
    rng = Random(seed)
    for i in range(33):
        a = rng.random() * tau
        b = (t * 1.8 + rng.random()) % 1
        p = c + pt(cos(a), sin(a)) * (radius * b) + pt(0, 9.1 * b * b)
        r = (1 - b) ** 0.62 * rng.uniform(0.42, 1.93)
        if i % 6 == 0:
            q.spark(p, r * 2.14)
        else:
            q.dot(p, max(0.16, r * 0.667))
    lay(bg, q.rgba(), q.rect, strength, 0.42)


def perform(bg, t):
    if t < 40.39 or t > 55.9:
        return
    # On twos for the character, the rime itself grows continuously.
    stamp = np.floor(t * 12 + 0.0001) / 12
    run_t = stamp if t < 49.667 else t
    ledge, rect = fern_ledge()
    yy, xx = np.ogrid[492:678, 26:1247]
    start = 1220.0 - 489.0 * ease(40.46, 42.263, t) - 744.0 * ease(49.71, 53.236, t)
    active = ease(40.42, 41.16, t) * ease(55.83, 53.66, t)
    tail = 703.0 * ease(50.52, 54.25, t)
    opacity = np.clip((xx - start + 0.14 * (yy - 600.0)) / 36.0, 0, 1) * active
    opacity *= np.clip((xx - tail + 211) / 119, 0, 1)
    lay(bg, ledge, rect, opacity.astype("f4"), 0.083)
    telf = stamp
    if 40.707 < t < 54.64:
        elf, reg, tip = puppet_frame(float(telf))
        x, y, w, h = reg
        Y, X = np.ogrid[y : y + h, x : x + w]
        phase = 1.0 - ease(40.81, 42.197, t) + ease(53.47, 54.627, t)
        edge = 332.0 + phase * 314.0 + 9.0 * np.cos(X * 0.145) + 4.0 * np.sin(X * 0.077 + Y * 0.12)
        growth = np.clip((Y - edge + 11.0) / 19.0, 0.0, 1.0)
        if phase > 0:
            ice = np.abs(edge - Y) < 3.0
            if S != 1.0:
                x, y, w, h = [round(u * S) for u in reg]
                ice = cv.resize(ice.astype("f4"), (w, h))
            line = (ice * elf[:, :, 3] * 0.58).astype("f4")
            bg[y : y + h, x : x + w] += line[:, :, None] * np.array([2.0, 1.41, 0.76], "f4")
        lay(bg, elf, reg, growth.astype("f4"), 0.139)
        sparkle_cloud(bg, pt(998, 402), t, bump(t, 42.04, 0.235), 51)
        sparkle_cloud(bg, tip, t, bell(t, 43.29, 43.77, 46.51, 46.93), 31)
    if 43.476 < t < 53.717:
        deer, reg = deer_frame(float(run_t))
        x, y, w, h = reg
        Y, X = np.ogrid[y : y + h, x : x + w]
        prog = ease(43.53, 46.73, t)
        # Grow the sketch from its hooves up to the final tips of the antlers.
        head = 622.0 - prog * 202.0
        height = Y + 5.1 * np.sin(0.128 * X) + 12.0 * np.sin(0.039 * X) - 0.030 * np.abs(X - 836.0)
        ink = np.clip((height - head) / 11.0, 0.0, 1.0).astype("f4") if t < 46.8 else 1.0
        lay(bg, deer, reg, ink, 0.194)
        if t < 46.86:
            q = Strokes((719, 349, 368, 320), 3)
            end = pt(843 + 42.0 * sin(prog * 15.8), head + 3.0)
            arc = curve([tip, tip + pt(-24, -11), mix(tip, end, 0.61) + pt(1.0, -18.0), end])
            q.stroke(arc, 0.88, HAZE)
            rng = Random(83931)
            for n in range(41):
                pp = arc[int((n / 42.0 + t * 1.747) % 1 * len(arc))]
                r = 0.33 + 0.86 * (0.5 + 0.5 * cos(n * 33.4 + t * 15.77))
                pp = pp + pt(rng.uniform(-3, 3), rng.uniform(-3, 3))
                if n % 8 == 0:
                    q.spark(pp, r * 2.24)
                else:
                    q.dot(pp, r * 0.72)
            lay(bg, q.rgba(), q.rect, bell(t, 43.49, 43.77, 46.39, 46.784), 0.337)
            sparkle_cloud(bg, end, t, bell(t, 43.45, 43.81, 46.22, 46.81), 24, 17)
        for beat in [46.90, 47.17]:
            sparkle_cloud(bg, pt(875.0, 501.0), t, bump(t, beat, 0.089), 34, 256)
        sparkle_cloud(bg, pt(920.0, 417.0), t, bump(t, 48.92, 0.205), 38, 114)
        if t > 50.06:
            d = fawn_state(t)
            sparkle_cloud(bg, pt(d["x"] + 49, 585), t, ease(50.06, 50.36, t) * 0.75, 46, 153)
    sparkle_cloud(bg, pt(1082, 569), t, bump(t, 54.364, 0.281), 68, 441)
