"""The approach to the water, between the gardens and the railway."""

from village import *
from woods import spruce


def rowan(g, p, h, seed):
    rng = random.Random(seed)
    u = rng.uniform
    c = Vector(p)
    bark = wood("58312b", axis=2)
    cap = snow()
    cranberry = color("Red berry", "b72012", rough=0.27, coat=0.27)

    def branch(a, vec, r, depth):
        q = a + vec
        k = a.lerp(q, 0.51) + v(u(-0.09, 0.08), u(-0.07, 0.09), u(-0.06, 0.05)) * vec.length
        g.tube([a, k, q], lambda t: r * (1.0 - t * 0.52), bark, 6)
        if depth <= 1 or rng.random() < 0.42:
            g.rod(k + Z * r * 0.81, q + Z * r * 0.49, 0.82 * r, cap, 6, 0.47 * r)
            g.ball(q + Z * r * 0.82, r * 1.72, cap, 7)
        if depth:
            for _ in range(2 if depth < 2 else 3):
                direction = (
                    vec.normalized() * 0.78 + v(u(-0.92, 0.92), u(-0.72, 0.72), u(-0.36, 0.72))
                ).normalized()
                branch(
                    k.lerp(q, u(0.34, 1.0)), direction * vec.length * u(0.47, 0.76), r * 0.674, depth - 1
                )
        elif rng.random() < 0.42:
            for j in range(rng.randrange(2, 5)):
                g.ball(q + r * v(u(-2.0, 2.0), u(-1.0, 1.0), u(-3.0, 0)), r * u(1.23, 2.65), cranberry, 7)

    for j in range(5):
        branch(c, v(u(-0.284, 0.284), u(-0.23, 0.24), u(0.22, 0.56)) * h, h * 0.023, 3)


def fence(g, a, b, seed=2, kind=0):
    rng = random.Random(seed)
    n = max(2, int(math.dist(a, b) / 1.91))
    posts = []
    col = wood("674437" if not kind else "405053", axis=2)
    rail = wood("815345" if not kind else "526268")
    for j in range(n + 1):
        u, y = [x + (w - x) * j / n for x, w in zip(a, b)]
        p = here(u, y, -0.16)
        top = p + Z * rng.uniform(1.14, 1.27) + X * rng.uniform(-0.044, 0.044)
        g.plank(p, top, 0.139, 0.147, col, 0.013)
        g.ball(top, (0.14, 0.119, 0.108), snow(), 9, lump=0.3, seed=j)
        posts.append(top)
        if len(posts) > 1:
            for k in (0.243, 0.624):
                q = posts[-2] - Z * k - Y * 0.093
                r = top - Z * k - Y * 0.093
                g.plank(q, r, 0.132, 0.078, rail, 0.013)
                crown(g, q + Z * 0.079, r + Z * 0.079, 0.094, seed + j, rough=0.6)
            if kind:
                for i in range(1, 8):
                    q = posts[-2].lerp(top, i / 8) - Y * 0.137
                    g.plank(q - Z * 0.94, q - Z * 0.013, 0.099, 0.047, col, 0.009)
                    g.ball(q, (0.071, 0.068, 0.053), snow(), 7)


def groves(f):
    rng = random.Random(671112)
    r = rng.uniform
    # Groves are planted in gaps between the cottages.
    for j in range(274):
        u = r(-17, 155)
        y = r(29.0, 64.0)
        if in_yard(u, y, 1.18) or (77 < u < 94 and y < 59):
            continue
        z = ground(u, y)
        if z < LAKE + 1.0:
            continue
        f.plant((-u, y, z - 0.29), r(2.51, 7.8), j * 527, 1, r(0.67, 1.08))
    for u, y, h in [
        (4, 23, 5.6),
        (6.2, 28, 4.6),
        (9, 21, 4.3),
        (11, 26.5, 6.9),
        (17, 23.4, 5.8),
        (20, 21, 3.6),
        (22, 25, 4.6),
        (26, 22, 5.66),
        (27.5, 18, 3.66),
        (35, 19, 3.55),
        (37, 21, 6.68),
        (38, 17, 2.27),
        (42, 24, 4.0),
        (51, 21.0, 4.9),
        (53, 15, 2.86),
        (54, 24, 5.1),
        (55, 25, 6.8),
        (56.7, 20, 2.62),
        (64, 18, 2.6),
        (66, 25, 5.2),
        (69, 32, 6.7),
        (78, 21, 3.9),
        (79, 23, 6.6),
        (85, 29, 4.1),
        (88, 34, 4.2),
        (95, 18, 1.39),
        (102, 25, 6.71),
        (103.7, 21, 4.75),
        (106, 16, 3.0),
        (117, 28, 4.34),
        (120, 19, 5.68),
        (123, 21, 3.55),
        (128, 16, 2.11),
        (135, 25, 5.94),
        (137, 29, 6.31),
        (140, 19, 4.37),
        (142, 17, 2.68),
        (144, 21, 5.53),
        (148, 16, 4.6),
        (149.5, 18, 6.7),
        (153, 16, 4.6),
        (155, 18, 4.6),
        (157, 17, 2.6),
        (163, 13, 2.18),
        (172, 14, 2.49),
        (177, 16, 2.6),
        (188, 15, 1.61),
        (210, 18, 1.37),
        (291, 15, 2.4),
        (311, 15, 3.6),
        (316, 13, 3.8),
        (318, 17, 5.0),
        (325, 14, 2.65),
        (339, 19, 3.1),
        (366, 18, 3.46),
        (376, 14, 2.91),
        (381, 14, 3.15),
    ]:
        f.plant(here(u, y, -0.1), h, rng.randrange(802918), 0 if y < 23 else 1, r(0.62, 1.115))
    for i in range(71):
        u = r(139.0, 163.0)
        y = r(26.0, 77.0)
        z = float(ground(u, y))
        if z > LAKE + 0.61 and not in_yard(u, y, 0.95):
            f.plant((-u, y, z - 0.238), r(2.1, 6.72), rng.randrange(809214), 1, r(0.61, 1.07))
    # A ragged shoreline breaks up the reflected lights.
    g = Geo()
    for i in range(704):
        u = r(169, 421)
        y = shore(u) + r(-2.5, 2.5)
        h = r(0.37, 1.477)
        p = v(-u, y, LAKE - 0.085)
        g.ball(p, (h * 1.53, h * 1.17, h * 0.61), "38374a", 9, lump=0.27, seed=i)
        g.ball(p + Z * h * 0.276, (h * 1.48, h * 1.13, h * 0.58), snow(), 9, lump=0.25, seed=i + 8)
    g.mesh("Drifts on the waterline")
    g = Geo()
    for i, (a, b) in enumerate(
        [
            ((29, 14), (50, 11.5)),
            ((58, 13.7), (75, 15)),
            ((83, 19), (99, 16)),
            ((115, 17), (127, 13)),
            ((133, 14.0), (149, 10.0)),
        ]
    ):
        fence(g, a, b, i + 541)
    g.mesh("Split rail fences")
    for num, (a, b) in enumerate([(31, 78), (78, 121), (121, 154), (154, 196), (290, 342), (343, 390)]):
        g = Geo()
        for j in range(7):
            u = r(a, b)
            y = r(9.1, 15.3)
            rowan(g, here(u, y, -0.11), r(1.0, 1.97), rng.randrange(100012))
        for i in range(285):
            u = r(a, b)
            y = r(6.81, 20.8)
            size = r(0.155, 0.87)
            p = here(u, y, -size * 0.131)
            g.ball(
                p, (size * r(0.74, 1.9), size * 0.71, size * r(0.2, 0.56)), snow(), 9, lump=0.225, seed=i
            )
        g.mesh("Wild berries in the drifts")


def build(forest):
    plumes = []
    houses(plumes)
    groves(forest)
    if not os.getenv("NPE_COUNTRY_ONLY"):
        from platform_set import depot

        depot(forest, plumes)
    Path("cache/chimneys.json").write_text(json.dumps(plumes))
