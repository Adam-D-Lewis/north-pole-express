"""Two felt station hands at the sorting office. Animate with polar_exposure."""

from math import cos, pi, sin, sqrt, tau

from atelier import (
    Geo,
    O,
    Vector,
    Z,
    brass,
    color,
    empty,
    felt,
    glow,
    lamp,
    rx,
    ry,
    rz,
    v,
)
from polar_yard import lighting, parcel
from post_round import BEAT, STRIDE, boot, location, yaw
from reunion import blinking, bump, hold, soft


def materials(which):
    return {
        "coat": felt(("1b6144", "952735")[which]),
        "cuff": felt(("9e202b", "0c533c")[which]),
        "stripe": felt("fff1d2", scale=192),
        "hem": felt("eeb243"),
        "gilt": brass("eead38"),
        "hat": felt(("ab1725", "2f764e")[which]),
        "skin": color(f"Wooden face {which}", ("b77752", "f2b07c")[which], 0.617),
        "ear": color(f"Blush {which}", ("bd6241", "d86554")[which], 0.61),
        "hair": felt(("2a171d", "90401b")[which], scale=209),
        "iris": color("Bead", "181220", 0.212, coat=0.48),
        "dark": felt("381c25"),
        "mouth": felt("7d1825"),
        "boot": color("Waxed leather", "482632", 0.441, coat=0.213),
        "gold": glow("ffd990", 1.3),
        "spark": glow("fff5ce", 2.6),
        "glove": felt(("ab2134", "174431")[which]),
    }


def face(top, m, which):
    """Cheeks turned from one piece of painted wood, with spun curls above."""
    head = empty("Carved head", (0, -0.031, 0.463), top)
    g = Geo()
    g.ball((0, 0, 0), (0.192, 0.179, 0.193), m["skin"], 26)
    g.ball((0, -0.162, -0.027), (0.047, 0.049, 0.04), m["ear"], 16)
    g.ball((0, -0.168, -0.072), (0.047, 0.009, 0.029), m["dark"], 16)
    g.ball((0, -0.175, -0.086), (0.028, 0.006, 0.012), m["ear"], 12)
    g.ball((0, -0.175, -0.059), (0.03, 0.006, 0.009), m["stripe"], 13)
    for s in (-1, 1):
        g.ball(
            (s * 0.132, -0.128, -0.044),
            (0.047, 0.013, 0.027),
            m["ear"],
            14,
            r=rz(s * 0.683),
        )
        g.lathe(
            (s * 0.18, -0.007, -0.039),
            [
                (0, 0.039, 0.019),
                (0.052, 0.055, 0.034),
                (0.113, 0.032, 0.019),
                (0.16, 0.003, 0.002),
            ],
            m["skin"],
            13,
            sub=3,
            r=ry(s * 0.812),
        )
        g.ball(
            (s * 0.216, -0.027, 0.006),
            (0.022, 0.016, 0.046),
            m["ear"],
            15,
            r=ry(s * 0.824),
        )
        g.tube(
            [
                (s * 0.052, -0.168, 0.056),
                (s * 0.09, -0.143, 0.067),
                (s * 0.116, -0.13, 0.049),
            ],
            0.008,
            m["hair"],
            7,
            sub=5,
        )
        if not which:
            g.ball((s * 0.205, -0.023, -0.031), 0.014, m["gilt"], 10)
    for j in range(14):
        a = (j + 1) * tau / 14
        g.ball(
            (0.157 * sin(a), 0.15 * cos(a), 0.063 + 0.061 * cos(a + pi)),
            (0.063, 0.061, 0.073),
            m["hair"],
            14,
            lump=0.15,
            seed=j,
        )
    if not which:
        g.ball((0.023, -0.135, 0.107), (0.156, 0.06, 0.055), m["hair"], 18, r=ry(0.157))
    else:
        g.ball(
            (-0.077, -0.145, 0.093), (0.103, 0.046, 0.05), m["hair"], 18, r=ry(-0.278)
        )
    for j in range(6):
        g.ball(
            (
                0.1 - j * 0.038,
                -0.151 + 0.005 * abs(j - 3),
                0.103 - 0.012 * sin(j * 1.4),
            ),
            (0.041, 0.049, 0.043),
            m["hair"],
            14,
            seed=j,
            lump=0.139,
        )
    g.mesh("A smile from the station", head)
    eyes = []
    for s in (-1, 1):
        g = Geo()
        g.ball(O, (0.0226, 0.017, 0.034), m["iris"], 18)
        g.ball((-0.006, -0.016, 0.009), 0.007, m["spark"], 9)
        g.ball((0.008, -0.015, -0.01), 0.0039, m["gold"], 7)
        eyes.append(
            g.mesh("Black glass bead", head, (0.079 * s, -0.159, 0.006), rz(0.388 * s))
        )
    g = Geo()
    g.lathe(
        (0, 0, 0.116),
        [
            (0, 0.201, 0.199),
            (0.079, 0.202, 0.203, 0.004),
            (0.153, 0.163, 0.164, 0.018, 0.022),
            (0.241, 0.12, 0.112, 0.06, 0.051),
            (0.283, 0.082, 0.073, 0.132, 0.056),
            (0.288, 0.041, 0.054, 0.193, 0.06),
            (0.26, 0.022, 0.023, 0.257, 0.071),
        ],
        m["hat"],
        26,
        sub=4,
    )
    g.hoop((0, 0, 0.128), (0.201, 0.198), 0.039, m["stripe"], 32, 11)
    g.hoop((0, 0, 0.167), (0.208, 0.205), 0.009, m["hem"], 32, 7)
    g.hoop((0, 0, 0.194), (0.201, 0.204), 0.009, m["cuff"], 32, 8)
    g.star((-0.099, -0.214, 0.148), 0.049, 0.47, m["gilt"], 6, spin=0.19)
    g.ball((-0.099, -0.229, 0.148), 0.012, m["gold"], 8)
    for j in range(36):
        a = j * tau / 36
        g.ball(
            (0.201 * sin(a), 0.197 * cos(a), 0.13),
            (0.043, 0.043, 0.046),
            m["stripe"],
            9,
            lump=0.147,
            seed=j,
        )
    g.mesh("Felt stocking cap", head)
    g = Geo()
    g.rod(O, (0, 0, -0.061), 0.006, m["hem"], 8)
    g.ball((0, 0, -0.081), (0.062, 0.062, 0.061), m["gilt"], 16)
    g.hoop((0, 0, -0.082), 0.062, 0.005, m["hem"], 17, 7)
    g.ball((0, -0.053, -0.106), 0.012, m["dark"], 9)
    g.ball((-0.022, -0.059, -0.067), 0.009, m["spark"], 9)
    bell = g.mesh("Cap bell", head, (0.257, 0.068, 0.38))
    return head, eyes, bell


def coat(root, m):
    body = empty("Felt coat", parent=root)
    g = Geo()
    g.lathe(
        O,
        [
            (-0.111, 0.173, 0.139),
            (-0.09, 0.204, 0.168),
            (0.056, 0.174, 0.165),
            (0.215, 0.154, 0.133),
            (0.272, 0.118, 0.107),
            (0.32, 0.063, 0.071),
        ],
        m["coat"],
        22,
        sub=3,
    )
    g.hoop((0, 0, -0.086), (0.199, 0.166), 0.018, m["hem"], 22, 7)
    g.hoop((0, 0, 0.035), (0.185, 0.167), 0.023, m["boot"], 22, 7)
    g.box((0, -0.184, 0.035), (0.086, 0.018, 0.067), m["gilt"], 0.007)
    g.box((0, -0.196, 0.035), (0.058, 0.006, 0.037), m["boot"], 0.005)
    for j in range(3):
        g.ball((0, -0.161 + 0.012 * j, 0.101 + 0.048 * j), 0.014, m["gilt"], 12)
    for j in range(2):
        g.hoop(
            (0, 0, 0.27 + 0.035 * j),
            (0.145, 0.133),
            0.039,
            m["cuff"],
            22,
            9,
            rot=ry(0.147 * j),
        )
    g.box((0.086, -0.145, 0.21), (0.068, 0.053, 0.243), m["cuff"], 0.011, r=ry(-0.31))
    for z in (0.123, 0.15):
        g.box((0.108, -0.174, z), (0.074, 0.013, 0.014), m["hem"], 0.004, r=ry(-0.31))
    g.mesh("Wool and brass", body)
    return body


def legs(root, m, s):
    g = Geo()
    g.ball((0, 0.023, 0.064), (0.079, 0.086, 0.072), m["boot"], 14)
    g.ball((0, -0.05, 0.057), (0.089, 0.142, 0.06), m["boot"], 17)
    g.tube(
        [(0, -0.11, 0.061), (0, -0.178, 0.066), (0, -0.212, 0.084), (0, -0.223, 0.126)],
        lambda u: 0.06 - 0.049 * u,
        m["boot"],
        12,
        sub=4,
    )
    g.ball((0, -0.219, 0.134), 0.021, m["gilt"], 12)
    g.ball((0, -0.04, 0.012), (0.079, 0.138, 0.014), m["dark"], 17)
    g.hoop((0, 0, 0.127), 0.07, 0.019, m["cuff"], 17, 8)
    shoe = g.mesh("Curled toe", root)
    g = Geo()
    g.rod(O, Z, 0.057, m["stripe"], 12)
    for j in range(3):
        g.rod(Z * (j / 3), Z * (j / 3 + 0.157), 0.059, m["cuff"], 12)
    shin = g.mesh("Striped stocking", root)
    g = Geo()
    g.rod(O, Z, 0.064, m["coat"], 13)
    thigh = g.mesh("Leg", root)
    g = Geo()
    g.ball(O, 0.063, m["cuff"], 15)
    knee = g.mesh("Knee", root)
    return shoe, shin, knee, thigh


def place_segment(obj, a, b):
    d = b - a
    obj.location = a
    obj.scale.z = d.length
    obj.rotation_euler = d.to_track_quat("Z", "Y").to_euler()


def on_foot(which, t, s, parts, bob, roll):
    shoe, shin, knee, thigh = parts
    p, pitch = boot(which, t, s)
    shoe.location = p
    shoe.rotation_euler = (rx(pitch) @ rz(0.107 * s)).to_euler()
    a = Vector(p) + rx(pitch) @ Z * 0.102
    b = v(s * 0.104 + roll, 0, 0.396 + bob)
    d = b - a
    width = sqrt(max(0.0003, 0.181**2 - (d.length * 0.5) ** 2))
    c = (a + b) * 0.5 + v(0, -d.z, d.y).normalized() * width
    knee.location = c
    place_segment(shin, a, c)
    place_segment(thigh, c, b)


def sleeve(body, m, s, which):
    g = Geo()
    g.ball(O, 0.071, m["coat"], 16)
    g.tube(
        [O, (0, -0.088, -0.101), (0, -0.154, -0.141), (0, -0.287, -0.112)],
        lambda t: 0.073 - 0.011 * t,
        m["coat"],
        12,
        sub=5,
    )
    g.hoop((0, -0.272, -0.118), 0.06, 0.022, m["stripe"], 18, 8, rot=rx(1.35))
    g.ball((0, -0.342, -0.098), (0.067, 0.081, 0.074), m["glove"], 15)
    g.ball((-0.031 * s, -0.34, -0.044), (0.037, 0.049, 0.034), m["glove"], 12)
    if not which and s > 0:
        p = v(0, -0.46, -0.115)
        # Cream envelope with flap, a stamp and a red wax seal.
        g.box(p, (0.287, 0.192, 0.018), m["stripe"], 0.008)
        g.tube(
            [
                p + v(x, y, -0.013)
                for x, y in [(-0.128, -0.083), (0, 0.023), (0.128, -0.083)]
            ],
            0.006,
            m["gilt"],
            7,
        )
        g.ball(p + v(0, 0.018, -0.015), (0.03, 0.03, 0.009), m["hat"], 12)
        g.box(p + v(0.097, 0.062, -0.014), (0.041, 0.043, 0.011), m["hat"], 0.004)
        g.star(
            p + v(0.097, 0.062, -0.022), 0.014, 0.49, m["stripe"], 6, orient=rx(pi / 2)
        )
    return g.mesh("Mittens", body, (s * 0.155, -0.019, 0.204))


def boxes(body):
    g = Geo()
    parcel(g, (0, 0, 0.127), (0.435, 0.373, 0.254), 607)
    parcel(g, (0.013, 0, 0.354), (0.361, 0.32, 0.208), 608)
    base = g.mesh("Sleigh freight", body, (0, -0.39, 0.037))
    g = Geo()
    parcel(g, (-0.023, 0.012, 0.125), (0.356, 0.29, 0.243), 614)
    parcel(g, (-0.009, 0, 0.324), (0.213, 0.211, 0.162), 611)
    return base, g.mesh("The wobbly one", base, (0, 0, 0.477))


class Helper:
    def __init__(self, which):
        self.which = which
        self.root = root = empty("The postie" if not which else "Special delivery")
        m = materials(which)
        self.body = coat(root, m)
        self.head, self.eyes, self.bell = face(self.body, m, which)
        self.foot = {s: legs(root, m, s) for s in (-1, 1)}
        self.arms = {s: sleeve(self.body, m, s, which) for s in (-1, 1)}
        if which:
            self.tower = boxes(self.body)

    def act(self, t):
        w = self.which
        self.root.location = location(w, t)
        self.root.rotation_euler.z = yaw(w)
        if w == 0:
            waving = hold(t, 20.767, 21.388, 22.697, 23.144)
            beat = (t - 21.36) * 9.752
            bob = 0.012 * sin(beat + 0.411) * waving + 0.049 * bump(t, 21.364, 0.163)
            roll = 0.016 * cos(4.358 * t)
            self.body.rotation_euler = (
                0.01,
                0.083 * sin(beat + 0.52) * waving,
                0.034 * cos(3.12 * t),
            )
            self.arms[-1].rotation_euler.x = 0.848 - 0.19 * waving
            self.arms[-1].rotation_euler.z = -0.422
            self.arms[1].rotation_euler = (
                ry(0.277 + 0.499 * sin(beat) * waving)
                @ rx(-1.343 * waving + 0.437 * (1 - waving))
                @ rz(0.254)
            ).to_euler()
            self.head.rotation_euler = (
                -0.132 - 0.174 * waving,
                -0.112 * cos(beat * 0.5),
                0.709 - 1.081 * soft(t, 20.675, 22.814),
            )
            self.bell.rotation_euler.y = 0.617 * sin(beat - 0.823) * waving
            blink = blinking(t, (21.14, 22.403), 0.047)
        else:
            beat = (t - BEAT) * tau / STRIDE
            bob = 0.016 * cos(2 * beat - 0.519) + 0.041 * bump(t, 24.617, 0.197)
            roll = 0.046 * sin(beat)
            look = hold(t, 23.458, 24.376, 25.58, 26.414)
            self.body.rotation_euler = (
                0.144 + 0.047 * sin(beat * 2),
                0.051 * cos(beat),
                0.107,
            )
            self.head.rotation_euler = (
                -0.339 + 0.037 * cos(beat),
                -0.143 * look,
                0.233 + 1.12 * look - 0.197 * soft(t, 24.296, 25.53),
            )
            self.head.location.x = -0.043 * look
            self.bell.rotation_euler.x = 0.336 * sin(beat - 0.252)
            self.bell.rotation_euler.y = 0.27 * cos(beat - 1.04)
            for s, arm in self.arms.items():
                arm.rotation_euler = (0.051, 0.08 * s, 0.193 * s)
            stack, top = self.tower
            stack.rotation_euler = (
                -0.093 + 0.068 * sin(beat * 2 - 0.72),
                0.073 * cos(beat - 0.37),
                0,
            )
            top.rotation_euler = (
                0.153 * cos(beat * 2 - 0.93) + 0.224 * bump(t, 24.83, 0.211),
                -0.127 * sin(beat - 0.89),
                0.117 * sin(beat - 0.86),
            )
            blink = blinking(t, (23.664, 25.443, 26.862), 0.063)
        for eye in self.eyes:
            eye.scale.z = max(0.077, 1 - blink)
        self.body.location = (roll, 0, 0.451 + bob)
        for s in (-1, 1):
            on_foot(w, t, s, self.foot[s], bob, roll)


def foreground_post():
    """The parcel stack comes into view just behind the near gaslight."""
    import bpy
    from platform_set import light_standard

    # Use the actual shaft, rings and snow cap in the camera rays. Its
    # light is already in the yard. Keep the helpers' lighting unchanged.
    before = set(bpy.data.objects)
    g = Geo()
    light_standard(g, (16.25, 8.063, 0.042))
    for ob in set(bpy.data.objects) - before:
        if ob.type == "LIGHT":
            bpy.data.objects.remove(ob, do_unlink=True)
    post = g.mesh("Passing behind the lamppost")
    post.is_holdout = True
    post.visible_shadow = False
    post.visible_diffuse = False
    post.visible_glossy = False
    post.visible_transmission = False
    return post


def helpers():
    lighting()
    lamp(
        "Passing windows",
        (13.818, 5.782, 1.632),
        97,
        2.15,
        "ffe9d7",
        "AREA",
        at=(14.09, 8.66, 0.91),
    )
    lamp(
        "Passing windows",
        (25.966, 6.614, 1.548),
        54,
        2.13,
        "ffeac9",
        "AREA",
        at=(25.4, 8.84, 0.84),
    )
    lamp(
        "Post room spill",
        (24.747, 7.33, 2.26),
        76,
        1.328,
        "ffb476",
        "AREA",
        at=(25.62, 8.96, 0.679),
    )
    lamp(
        "Sleigh spill",
        (13.289, 6.589, 2.697),
        89,
        1.889,
        "ffc376",
        "AREA",
        at=(14.21, 8.57, 0.768),
    )
    lamp("The bright sled", (15.926, 9.29, 2.27), 67, 1.35, "ffce8a")
    lamp("Shop light", (26.219, 10.787, 2.184), 89, 1.486, "ffc06f")
    staff = [Helper(0), Helper(1)]
    post = foreground_post()

    def animate(t):
        # Once the outlines have separated, avoid spending samples on it.
        post.hide_render = not 22.5 <= t <= 23.25
        for helper in staff:
            helper.act(t)

    return animate
