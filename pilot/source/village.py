"""Norwegian timber houses, small-paned windows, snow pillows, beribboned wreaths."""

from atelier import *
from woods import snow, lights, needles
from country import here, ground, shore, LAKE
import json

COTTAGES = [
    # u, y, bearing, width, length, wall height, color, extra
    # Most windows face the train. Some houses turn away into side roads.
    (-7, 44.0, -24, 6.2, 9.0, 3.57, "b33521", ""),
    (5, 59.0, 32, 6.0, 8.0, 3.3, "8a321d", ""),
    (15, 49.0, -18, 7.0, 9.0, 3.3, "c39961", ""),
    (25, 48.0, -118, 6.5, 9.5, 3.68, "7a291d", ""),
    (33, 31.0, 7, 6.34, 8.4, 3.16, "b93d23", ""),
    (39, 52.0, -48, 5.4, 8.0, 3.0, "43636a", ""),
    (46, 25.0, -33, 7.5, 9.0, 3.55, "d29944", ""),
    (51, 48.0, -22, 7.5, 10.0, 3.95, "aa281d", ""),
    (59, 56.0, 19, 5.6, 8.1, 3.0, "bc8a37", ""),
    (61, 35.0, -61, 6.2, 9.0, 4.9, "336164", ""),
    (72, 49.0, -21, 6.0, 10.0, 3.2, "406371", ""),
    (73.7, 20.0, -21, 6.1, 8.2, 3.14, "9e291b", "star"),
    (87.2, 61.0, 26, 7.55, 13.0, 3.84, "e3ca94", "church"),
    (96.2, 28.0, 53, 5.5, 7.4, 3.58, "7e3d2c", ""),
    (107.5, 45.0, -31, 6.0, 9.0, 3.3, "a6261c", ""),
    (111, 22.0, -39, 6.0, 8.2, 3.4, "2a4350", "star"),
    (118, 54.0, 12, 7.0, 9.0, 3.5, "866639", ""),
    (129, 34.0, 12, 7.2, 8.7, 4.62, "bb3625", ""),
    (139, 50.0, -23, 6.37, 8.0, 3.45, "bd7521", ""),
    (148, 34.0, -32, 5.1, 8.2, 2.9, "97352a", ""),
    # Across the inlet.
    (173, 156.0, -22, 5.3, 7.3, 2.95, "994237", ""),
    (190, 165.0, 17, 6.3, 8.1, 3.11, "c28735", ""),
    (265, 131.0, 28, 7.0, 8.0, 3.42, "be3829", ""),
    (279, 121.0, -39, 6.2, 7.75, 3.0, "872c23", ""),
    (297, 101.0, 19, 5.2, 6.2, 3.15, "b04a2e", ""),
    # A trio of rorbuer on the headland.
    (325.5, 74.0, -58, 5.5, 8.0, 2.79, "6d301c", "quay"),
    (342.4, 64.3, -28, 6.6, 9.1, 3.19, "be361d", "quay"),
    (358.8, 69.4, 31, 5.35, 8.3, 2.96, "944329", "quay"),
    (395.0, 131.0, -31, 6.2, 7.3, 3.1, "b85c2b", ""),
]


def in_yard(x, y, extra=0):
    for u, q, a, w, l, h, col, kind in COTTAGES:
        if abs(x - u) > 15 + extra or not (q - 6 - extra < y < q + l + 5 + extra):
            continue
        theta = radians(a)
        side = (u - x) * cos(theta) + (y - q) * sin(theta)
        along = (y - q) * cos(theta) - (u - x) * sin(theta)
        if abs(side) < w * 0.5 + 1.04 + extra and -2.4 - extra < along < l + 1.0 + extra:
            return True
    return False


def pelt(col="f5dda7"):
    return wood(col, axis=2, scale=14)


def crown(g, p, d, rad, seed=194, level=0.45, rough=1.0):
    # A soft bead of snow deposited on a railing, ledge or bare branch.
    u = random.Random(seed).uniform
    a = Vector(p)
    b = Vector(d)
    delta = b - a
    n = max(2, int(delta.length / (rad * 1.67)))
    white = snow()
    path = [a.lerp(b, i / n) + Z * rad * u(0.046, 0.28) for i in range(n + 1)]
    g.tube(
        path,
        lambda t: (rad * (0.73 + 0.21 * sin(t * 7 + seed)), rad * level * (1 + 0.18 * sin(9 * t))),
        white,
        8,
        normal=Y,
    )
    for i in range(max(1, int(n * rough))):
        t = u(0.03, 0.97)
        q = a.lerp(b, t) + v(0.0, u(-0.22, 0.22) * rad, u(0.12, 0.4) * rad)
        g.ball(
            q,
            (rad * u(0.64, 1.56), rad * u(0.45, 0.97), rad * u(0.26, 1.0) * level),
            white,
            7,
            s=4,
            lump=0.14,
            seed=i * seed,
        )


def wreath(g, c, R, seed, ornaments=True, q=None):
    rng = random.Random(seed)
    u = rng.uniform
    c = Vector(c)
    m = needles()
    gold = brass("eba84f")
    blue = brass("2d6172")
    red = felt("b82123")
    pts = [c + v(dx, 0, dy) * R * 0.81 for dx, dy in angles(30)]
    g.tube(pts, R * 0.181, m[1], 7, loop=True)
    for i in range(86):
        a = i * 2.4
        rad = v(cos(a), 0, sin(a))
        t = v(sin(a), 0, -cos(a))
        p = c + rad * R * u(0.62, 0.99) - Y * R * u(0.00, 0.154)
        g.rod(
            p,
            p + (rad * u(-0.23, 0.23) + t * u(0.16, 0.38) - Y * 0.045) * R,
            R * 0.117,
            rng.choice(m),
            6,
            R * 0.023,
        )
        if i % 4 == 1:
            g.ball(p - Y * R * 0.13, R * u(0.058, 0.12), rng.choice([red, gold, red, blue]), 7)
        if ornaments and i % 9 == 0:
            g.ball(p - Y * R * 0.187, R * 0.05, rng.choice(lights()), 7)
    ctr = c + Z * R * 0.85 - Y * R * 0.22
    for s in [-1, 1]:
        g.ball(
            ctr + X * s * 0.218 * R + Z * 0.082 * R,
            (0.29 * R, 0.107 * R, 0.173 * R),
            red,
            9,
            r=ry(-s * 0.51),
        )
        g.box(
            ctr + v(0.104 * s, 0.093, -0.22) * R,
            (0.134 * R, 0.047 * R, 0.52 * R),
            red,
            0.007,
            r=ry(-s * 0.374),
        )
    g.ball(ctr - Y * R * 0.084, R * 0.128, red, 9)


def lit_pane(seed, night=False):
    rng = random.Random(seed)
    if night:
        return color("Cold reflections", "273955", rough=0.24, metal=0.38, coat=0.33)
    a = rng.choice([0, 1, 2, 3])
    col = ["ff9237", "ffad4b", "ffc46a", "ff8a28"][a]
    return color("Lit panes " + str(a), col, rough=0.37, emit=col, glow=[1.92, 2.13, 2.68, 1.4][a])


def window(g, c, W, H, seed, M=None, night=False, grand=False, star=False, detailed=True, station=False):
    # c is the centre of the pane. Local -Y faces the road.
    c = Vector(c)
    M = matrix(M)
    rng = random.Random(seed)
    u = rng.uniform
    cream = pelt()
    dark = wood("553120", axis=2)
    putty = wood("ae8454")
    thick = 0.105 if grand else 0.086

    def box(x, y, z, w, d, h, m, e=0):
        g.box(c + M @ v(x, y, z), (w, d, h), m, e, r=M)

    box(0, -0.03, 0, W + thick * 2.3, 0.085, H + thick * 2.41, dark)
    nx = 3 if grand or W > 1.2 else 2
    ny = 3 if H > 1.45 else 2
    box(0, -0.082, 0, W, 0.06, H, lit_pane(seed, night) if not station else glow("f88629", 0.912))
    if station:
        # Small back-lit details appear in silhouette in the waiting room.
        for i in range(31):
            px, py = u(-0.455, 0.455) * W, u(-0.412, -0.14) * H
            q = c + v(px, -0.124, py)
            g.ball(
                q,
                (0.055, 0.008, 0.062),
                rng.choice(["733516", "4c2a19", "432326", glow("ffb324", 1.41)]),
                8,
            )
        for j in range(16):
            q = c + v(u(-0.49, 0.49) * W, -0.12, u(-0.43, 0.49) * H)
            g.ball(q, (0.026, 0.008, 0.031), glow("ffc252", 3.7), 7)
        for j in [-1, 1]:
            box(0.31 * W * j, -0.106, 0, 0.071, 0.01, H, glow("ffba71", 0.95))
    for sign in [-1, 1]:
        box((W + thick) * 0.5 * sign, -0.109, 0, thick, 0.14, H + thick * 1.8, cream, 0.014)
        box((W - 0.035) * 0.5 * sign, -0.135, 0, 0.044, 0.065, H, putty)
        box(0, -0.113, (H + thick) * 0.5 * sign, W + thick * 2.5, 0.156, thick, cream, 0.014)
        box(0, -0.15, (H + thick * 2.33) * 0.5 * sign, W + thick * 3.0, 0.22, 0.062, cream, 0.012)
    width = 0.051 if grand else 0.047
    for i in range(1, nx):
        box(W * (i / nx - 0.5), -0.143, 0, width, 0.072, H, dark, 0.005)
    for i in range(1, ny):
        box(0, -0.145, H * (i / ny - 0.5), W, 0.069, width, dark, 0.005)
    if detailed:
        for i in range(1, nx):
            box(W * (i / nx - 0.5) + 0.004, -0.18, 0, width * 0.42, 0.014, H, putty)
        for i in range(1, ny):
            box(0, -0.182, H * (i / ny - 0.5) + 0.006, W, 0.018, width * 0.45, putty)
        for i in range(12):
            a = u(-0.45, 0.45) * W
            z = u(-0.49, 0.47) * H
            q = c + M @ v(a, -0.118, z)
            if not night:
                g.ball(q, (u(0.013, 0.041), 0.009, u(0.018, 0.088)), glow("ffb744", 3.3), 8, r=M)
        if not night:
            drape = color("Drawn calico", "b26127", 0.83, emit="d8792e", glow=0.52)
            for side in (-1, 1):
                for j in range(3):
                    x = (0.496 - 0.035 * j) * W * side
                    path = [
                        c + M @ v(x * (1 - a), -0.129 - 0.005 * (j % 2), z * H)
                        for a, z in [(0.0, -0.496), (-0.043, -0.1), (0.077, 0.31), (0.17, 0.493)]
                    ]
                    g.tube(path, 0.023 * W, drape, 7, sub=3)
    bearing = (M @ X).x
    if abs(bearing) > 0.7:
        p = c + M @ v(0, -0.189, -0.5 * H - 0.056)
        crown(g, p - M @ X * (W / 2 + 0.12), p + M @ X * (W / 2 + 0.12), 0.109, seed, rough=0.48)
        if grand:
            p = c + M @ v(0, -0.152, 0.5 * H + 0.14)
            crown(
                g, p - M @ X * (W / 2 + 0.14), p + M @ X * (W / 2 + 0.14), 0.112, seed + 134, rough=0.46
            )
    if star or (not night and grand and (not station or seed % 2 == 1)):
        p = c + M @ v(0.0, -0.224, H * 0.202)
        g.rod(p, p + Z * H * 0.299, 0.007, brass(), 6)
        g.star(p, H * 0.18, 0.396, glow("ffed97", 6.22), 8, 0.28, orient=M)
    if grand and not night:
        for j in range(4):
            p = c + M @ v(u(-W * 0.38, W * 0.38), -0.23, -H * 0.406)
            g.rod(p - Z * H * 0.071, p + Z * H * 0.023, 0.026, pelt("e6b989"), 7)
            g.ball(p + Z * 0.083, (0.022, 0.024, 0.05), glow("ffd171", 11.0), 9)


def roof(g, c, w, L, base, rise, seed, hang=0.38, thick=0.235, M=None, grand=False):
    # Build two padded wool roof slopes. c lies in the middle of the footprint.
    c = Vector(c) + Z * base
    M = matrix(M)
    r = w * 0.5
    theta = atan2(rise, r)
    side = r + hang
    overhang = hang * 0.97
    span = side / cos(theta)
    length = L + overhang * 2
    rng = random.Random(seed)
    u = rng.uniform
    cap = snow()
    cream = pelt()
    ridge = c + Z * rise
    fascia = wood("dbb985")
    slate = wood("352731")
    for sign in [-1, 1]:
        # Coordinates go up the roof from the outer fascia to the ridge.
        m = M @ ry(sign * theta)
        corner = ridge - m @ X * (0.0) + m @ X * sign * span
        centre = (corner + ridge) * 0.5
        g.box(centre, (span + 0.106, length, 0.217), slate, 0.039, r=m)
        for s in [-1, 1]:
            tip = centre + m @ Y * (length * 0.5 * s)
            g.box(tip - Z * 0.084, (span + 0.115, 0.16, 0.204), cream, 0.021, r=m)
            g.box(tip - Z * 0.147, (span + 0.129, 0.184, 0.053), fascia, 0.012, r=m)
            g.box(tip - Z * 0.001, (span + 0.081, 0.19, 0.037), cream, 0.005, r=m)
        g.box(corner - Z * 0.076, (0.171, length + 0.066, 0.208), fascia, 0.014, r=M)
        g.box(corner - Z * 0.023, (0.204, length + 0.066, 0.084), cream, 0.012, r=M)
        nx = 31 if grand else 16
        ny = max(16, round(length * (6.5 if grand else 2.21)))
        pts = []
        _ = u(-10, 10)  # Keep the established random sequence for this roof.
        for j in range(ny):
            v0 = j / (ny - 1)
            for i in range(nx):
                f = i / (nx - 1)
                a = (span + 0.143) * (f - 0.5)
                b = (length + 0.22) * (v0 - 0.5)
                e = min(1.0, min(i, j, nx - 1 - i, ny - 1 - j) * 0.74)
                z = 0.113 + thick * (
                    0.052
                    + 0.947 * e**0.38
                    + 0.044 * cos(a * 3 + b * 4)
                    + 0.040 * sin(a * 7 - b * 2)
                    + u(-0.117, 0.115)
                )
                pts.append(centre + m @ v(a + u(-0.035, 0.035), b + u(-0.046, 0.046), z))
        g.add(pts, net(nx, ny, False), cap)
        for j in range(ny):
            f = j / (ny - 1)
            p = corner + m @ v(sign * u(-0.085, 0.056), length * (f - 0.5), 0.111 + thick * 0.23)
            g.ball(p, (u(0.13, 0.28), u(0.18, 0.39), u(0.081, 0.217)), cap, 8, m, 4, lump=0.24, seed=j)
            if u(0, 1) < 0.43:
                q = p + m @ X * 0.121 * sign
                g.rod(q, q - Z * u(0.16, 0.54), u(0.024, 0.071), cap, 6, 0.003)
        for j in range(nx):
            p = centre + m @ v(span * (j / (nx - 1) - 0.5), -length * 0.5, 0.114 + thick * 0.37)
            g.ball(p, (u(0.12, 0.28), u(0.14, 0.226), u(0.105, 0.178)), cap, 8, m, 4, lump=0.18, seed=j)
            if u(0.0, 1.0) < (0.69 if grand else 0.33):
                q = p - m @ Y * u(0.129, 0.196)
                ice = color("Icicles", "becce6", rough=0.18, metal=0.22, coat=0.23)
                g.rod(q, q - Z * u(0.19, 0.68), u(0.021, 0.064), ice, 7, 0.004)
                for i in range(rng.randrange(3)):
                    q += m @ X * u(0.045, 0.11)
                    g.rod(q, q - Z * u(0.197, 0.39), u(0.019, 0.041), ice, 6, 0.002)
    g.tube(
        [
            ridge + M @ Y * z + Z * (0.12 + thick * 0.51 + 0.045 * sin(0.72 * z))
            for z in np.linspace(-0.514 * length, 0.514 * length, 24)
        ],
        0.177,
        cap,
        10,
    )


def chimney(g, c, height, seed, wide=0.54):
    c = Vector(c)
    clay = wood("893822")
    linen = wood("e8bc8d")
    rng = random.Random(seed)
    for j in range(8):
        g.box(
            c + Z * height * ((j + 0.5) / 8.0),
            (wide, wide * 1.23, height * 0.1254),
            rng.choice([clay, "763322", "8c4c3b"]),
            0.016,
        )
        g.box(c + Z * height * (j / 8.0), (wide, wide * 1.23, 0.021), "af8464", 0.002)
    top = c + Z * height
    g.box(top, (wide * 1.27, wide * 1.61, 0.171), "693025", 0.037)
    g.box(top + Z * 0.122, (wide * 1.25, wide * 1.59, 0.113), linen, 0.017)
    g.ball(top + Z * 0.175, (wide * 0.763, wide * 0.81, 0.143), snow(), 13, lump=0.23, seed=seed)
    return top + Z * 0.265


def shell(g, width, length, h, rise, col, seed, grand=False):
    u = random.Random(seed).uniform
    a = width * 0.5
    L = length
    tone = wood(col, axis=2)
    frame = pelt()
    stone = wood("554448")
    g.box((0, L * 0.5, (h - 1.13) * 0.5), (width - 0.044, L - 0.035, h + 1.13), tone)
    g.box((0, L * 0.5, -0.509), (width + 0.055, L + 0.03, 1.37), stone, 0.032)
    g.box((0, L * 0.5, 0.2), (width + 0.088, L + 0.085, 0.101), wood("b99567"), 0.017)
    n = int(width / (0.186 if grand else 0.24))
    for i in range(n):
        x = ((i + 0.5) / n - 0.5) * width
        e = h + rise * (1.0 - abs(x) / a)
        g.box((x, 0, (0.142 + e) * 0.5), (width / n * 0.979, u(0.062, 0.086), e - 0.116), tone, 0.008)
        if grand or i % 2 == 0:
            g.box((x + 0.5 * width / n, -0.051, (0.139 + e) * 0.5), (0.036, 0.049, e - 0.15), tone, 0.007)
    g.add(
        [(-a, 0, h), (a, 0, h), (0, 0, h + rise), (-a, L, h), (a, L, h), (0, L, h + rise)],
        [(0, 1, 2), (4, 3, 5), (2, 1, 4, 5), (0, 2, 5, 3), (3, 4, 1, 0)],
        tone,
        False,
    )
    for s in [-1, 1]:
        x = s * a
        g.box((x, L * 0.5, h * 0.5), (0.08, L, h), tone)
        m = int(L / 0.28)
        for i in range(m):
            y = (i + 0.5) * L / m
            g.box((x, y, 0.51 * h), (0.117, 0.045, h * 0.96), tone)
        for y in (0.0, L):
            g.box((x, y, h * 0.5), (0.171, 0.199, h + 0.066), frame, 0.013)
        g.box((s * a, L * 0.5, h - 0.134), (0.179, L + 0.063, 0.163), frame, 0.016)
    g.box((0.0, -0.03, h - 0.05), (width + 0.034, 0.144, 0.116), frame, 0.009)


def door(g, x, h, seed, col="234137", y=0.0, kind="home"):
    dark = wood(col, axis=2)
    cream = pelt()
    gold = brass("d3a464")
    w = h * 0.46
    c = v(x, y - 0.121, h * 0.5 + 0.146)
    g.box(c + Y * 0.034, (w + 0.212, 0.164, h + 0.189), cream, 0.015)
    g.box(c, (w, 0.159, h), dark, 0.016)
    for i in (-1, 1):
        g.box(
            c + v(i * w * 0.227, -0.084, -h * 0.226),
            (0.34 * w, 0.06, h * 0.403),
            wood("1d332d", axis=2),
            0.021,
        )
    window(g, c + v(0, -0.038, h * 0.246), w * 0.75, 0.293 * h, seed, detailed=False)
    g.ball(c + v(w * 0.355, -0.111, 0.0), 0.047, gold, 11)
    g.box(c + v(0, -0.281, -0.5 * h), (w + 0.41, 0.544, 0.18), wood("8a684a"), 0.016)
    g.box(c + v(0, -0.573, -0.5 * h - 0.085), (w + 0.63, 0.26, 0.16), wood("8a684a"), 0.016)
    if kind == "home":
        wreath(g, c - Y * 0.12 + Z * 0.012, 0.303, seed, False)
    crown(g, c + v(-w * 0.6, -0.128, h * 0.545), c + v(w * 0.6, -0.128, h * 0.545), 0.17, seed)


def steeple(g, height, seed):
    # A warm, narrow clock tower, with a hand-cut star above the needle.
    c = v(0.0, 2.0, height - 1.48)
    g.box(c, (2.13, 2.6, 6.67), pelt("e5d4ab"), 0.085)
    for s in [-1, 1]:
        for t in [-1, 1]:
            g.box(c + v(s, 1.23 * t, 0), (0.21, 0.22, 6.92), pelt("92221d"), 0.022)
    for i in range(4):
        M = rz(i * pi / 2)
        q = c - M @ Y * (1.39 if not i % 2 else 1.14)
        window(g, q + Z * 0.068, 0.82, 1.823, seed, M=M)
        g.rod(q + Z * 2.0 - M @ Y * 0.103, q + Z * 2.0 - M @ Y * 0.201, 0.715, brass("704a29"), 24)
        q += Z * 2.0 - M @ Y * 0.211
        g.rod(q, q - M @ Y * 0.05, 0.571, glow("ffd38b", 1.91), 24)
        g.rod(q - M @ Y * 0.083, q + Z * 0.327 - M @ X * 0.214 - M @ Y * 0.083, 0.045, "523328", 6)
        g.rod(q - M @ Y * 0.083, q + M @ X * 0.324 - M @ Y * 0.083, 0.045, "523328", 6)
    for i in range(3):
        g.box(
            c + Z * (3.26 + i * 0.165),
            (2.44 + 0.39 * i, 2.71 + 0.39 * i, 0.208),
            [pelt("a33324"), pelt("643622"), snow()][i],
            0.075,
        )
    q = c + Z * 3.55
    g.lathe(
        q,
        [(0.0, 2.14, 2.27), (0.78, 1.11), (1.66, 0.64), (4.85, 0.11), (5.24, 0.018)],
        wood("203747", axis=2),
        8,
        r=rz(pi / 8),
    )
    for i in range(8):
        r = rz(pi / 8 + i * tau / 8) @ X
        pts = [
            q + r * k + Z * z
            for k, z in [(2.16, 0.15), (1.12, 0.85), (0.66, 1.672), (0.111, 4.88), (0.013, 5.24)]
        ]
        g.tube(pts, lambda t: 0.09 - 0.062 * t, snow(), 6)
    g.star(q + Z * 5.49, 0.635, 0.39, glow("ffbd59", 5.63), 8, 0.27)


def cottage(info, seed, plumes):
    u, y, a, w, L, h, col, kind = info
    rng = random.Random(seed)
    h0 = float(ground(u, y))
    if kind == "quay":
        h0 = LAKE + 0.9
    m = rz(radians(a))
    origin = v(-u, y, h0 - 0.067)
    g = Geo()
    rise = w * rng.uniform(0.345, 0.475)
    shell(g, w, L, h, rise, col, seed)
    roof(g, (0, L * 0.5, 0), w, L, h, rise, seed, hang=0.44, thick=rng.uniform(0.194, 0.32))
    if kind == "church":
        steeple(g, h + rise - 0.41, seed)
    else:
        z = h + rise - 0.64
        out = chimney(g, v(-w * 0.248, L * 0.667, z - 1.66), 2.86, seed, 0.55)
        if y < 79.0 and (seed % 3 != 0 or kind == "quay"):
            plumes.append((list(origin + m @ out), rng.uniform(0.84, 1.56)))
    door(g, 0, 2.21, seed)
    lit = []
    for i in (-1, 1):
        q = v(w * 0.31 * i, 0.0, 1.72)
        window(
            g,
            q,
            1.015 if kind != "church" else 0.784,
            1.36 if kind != "church" else 1.96,
            seed + i,
            grand=(y < 24.0),
            star=kind == "star" and i < 0,
            detailed=y < 57.0,
        )
        if seed % 3 != 0 and kind != "church":
            for sign in [-1, 1]:
                shutter = wood(["2f4a44", "73251c", "26343b"][seed % 3], axis=2)
                g.box(q + v(sign * 0.81, -0.091, 0), (0.38, 0.092, 1.42), shutter, 0.011)
                for z in [-0.46, 0.46]:
                    g.box(q + v(sign * 0.81, -0.136, z), (0.36, 0.047, 0.075), wood("805038"), 0.012)
        if h > 4.2:
            window(g, q + Z * 1.91, 0.86, 1.05, seed + i + 35, detailed=False)
        lit.append(q - Y * 0.73)
        for j in range(3):
            q = v(i * w * 0.5, (j + 0.5) * L / 3.0, 1.72)
            out = rng.random() < 0.32
            window(g, q, 0.965, 1.206, seed + i + j + 544, M=rz(i * pi / 2), night=out, detailed=y < 39.0)
            if j == 0 and not out:
                lit.append(q + X * i * 0.735)
    if kind != "church":
        if seed % 4 == 0:
            p = v(0, -0.107, h + rise * 0.34)
            for i, (r, mat) in enumerate(
                [(0.541, pelt()), (0.459, "67472c"), (0.382, lit_pane(seed + 12))]
            ):
                g.rod(p - Y * 0.051 * i, p - Y * 0.051 * (i + 1), r, mat, 24)
            g.star(p - Y * 0.18, 0.341, 0.319, glow("ffe794", 4.8), 8)
        elif seed % 4 == 2:
            for j in (-1, 1):
                window(
                    g,
                    v(j * 0.48, 0, h + rise * 0.27),
                    0.605,
                    0.79,
                    seed + 17 + j,
                    night=j < 0,
                    detailed=False,
                )
        else:
            window(
                g,
                v(0.0, 0.0, h + rise * 0.29),
                0.763,
                0.871,
                seed + 161,
                star=kind in ("quay", "star"),
                detailed=False,
            )
        lit.append(v(0.0, -0.72, h + rise * 0.26))
    for i in (-1, 1):
        for j in range(5):
            g.box((w * 0.501 * i, L * (j + 0.5) / 5.0, 0.108), (0.093, 0.096, 0.71), pelt(), 0.01)
    if y < 60 and (seed % 2 or kind == "church"):
        roof(g, (0, -0.632, 0), 2.23, 1.37, 2.79, 0.76, seed + 61, hang=0.165, thick=0.153)
        for i in (-1, 1):
            g.box((i * 0.92, -1.19, 1.38), (0.131, 0.136, 2.73), pelt(), 0.016)
            g.rod((i * 0.92, -1.19, 2.0), (i * 0.92, -0.49, 2.71), 0.047, pelt(), 7)
        g.box((0, -0.718, 0.062), (2.17, 1.46, 0.171), wood("ae7245"), 0.033)
    if kind == "quay":
        deck = wood("472a20")
        g.box((0, -0.96, -0.034), (w + 0.51, 2.73, 0.23), deck, 0.043)
        for i in range(6):
            p = v(((i + 0.5) / 6 - 0.5) * w, -2.12, 0.0)
            g.rod(p - Z * 2.0, p + Z * 0.082, 0.108, deck, 9)
            g.rod(p - Z * 0.405, p + X * 0.43, 0.07, deck, 8)
        for sign in [-1, 1]:
            p = v(sign * w * 0.47, -1.71, 0.0)
            g.rod(p, p + Z * 0.73, 0.077, deck, 9)
            g.rod(p + Z * 0.71, p + Z * 0.71 + Y * 1.78, 0.063, deck, 9)
            g.ball(p + Z * 0.76, (0.154, 0.16, 0.112), snow(), 8)
        crown(g, v(-0.5 * w, -2.14, 0.08), v(0.5 * w, -2.14, 0.08), 0.174, seed)
    if (y < 38.0 and seed % 3 != 0) or u == 342.4 or kind == "church":
        pts = []
        fairy = lights()
        for i in range(49):
            s = i / 48.0
            q = v(
                (s - 0.5) * w * 1.014,
                -0.42,
                h + rise * (1.0 - abs(s - 0.5) * 2.0) - 0.152 - 0.136 * abs(sin(4 * pi * s)),
            )
            pts.append(q)
            if i % 2 == 0:
                g.ball(q - Z * 0.026, 0.036 if y < 40 else 0.055, rng.choice(fairy), 7)
        g.tube(pts, 0.011, "3b3024", 5)
    g.mesh("Clock chapel" if kind == "church" else "Painted cottage", loc=origin, r=m)
    if y < 91.0 or kind == "quay":
        for k, pt in enumerate(lit):
            lamp("Candlelight", origin + m @ pt, 43.0 if k < 2 else 30.0, 0.639, "ff963e")
        if kind == "quay" or y < 37.0:
            lamp("Door step", origin + m @ v(0, -1.75, 1.5), 91.0, 1.26, "ffac57")
            lamp("Garland", origin + m @ v(0, -1.1, h + 0.43), 78.0, 1.21, "ffaa44")
        if kind == "church":
            lamp("Belfry", origin + m @ v(0.14, -0.64, h + rise + 1.44), 188.0, 1.31, "ffac53")


def dock(u, y, length, theta):
    g = Geo()
    m = wood("6a4837", axis=1)
    th = wood("472d1e", axis=2)
    cap = snow()
    a = rz(radians(theta))
    origin = v(-u, y, LAKE + 0.52)
    g.box((0, -length * 0.5, -0.039), (2.06, length, 0.207), m, 0.025)
    n = math.ceil(length / 2.2)
    for s in [-1, 1]:
        for j in range(n + 1):
            x = s * 1.027
            q = v(x, -length * j / n, 0.0)
            g.rod(q - Z * 1.46, q + Z * 0.671, 0.118, th, 9)
            g.ball(q + Z * 0.673, (0.172, 0.161, 0.138), cap, 8)
            if j < n:
                g.rod(q - Z * 0.723, q - Y * (length / n), 0.083, th, 7)
                g.tube(
                    [
                        q + Z * 0.515,
                        q - Y * (0.5 * length / n) + Z * 0.344,
                        q - Y * (length / n) + Z * 0.515,
                    ],
                    0.023,
                    "926237",
                    6,
                    sub=3,
                )
            if j == n:
                g.rod(q + Z * 0.725, q + Z * 1.271, 0.076, th, 8)
                g.ball(q + Z * 1.268, (0.142, 0.142, 0.201), glow("ffbb59", 7.0), 9)
                g.ball(q + Z * 1.448, (0.185, 0.185, 0.081), m, 8)
                lamp("Jetty lamp", origin + a @ (q + Z * 1.26), 42.0, 0.245, "ffb148")
    g.box((0, -length * 0.5, 0.095), (2.037, length, 0.144), cap, 0.068)
    g.mesh("Mooring walk", loc=origin, r=a)


def houses(plumes):
    for j, info in enumerate(COTTAGES):
        cottage(info, j * 307 + 479118, plumes)
    dock(332.8, 67.0, 13.0, -17)
    dock(351.9, 66.0, 20.0, 11)
    dock(356.0, 68.0, 12.0, 45)
