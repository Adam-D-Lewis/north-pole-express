"""Spruce models, flocked branches, tiny needles and hand-strung lights."""

from atelier import *


def snow():
    return color("Wool batting", "e3eafb", rough=0.86, nap=0.25, grain=0.625, scale=51, mottled=0.3)


def snowfield():
    m = color("Felt snowbanks", "dae5fb", rough=0.84, nap=0.28, grain=0.82, scale=18, mottled=0.41)
    return m


def needles():
    return [felt(c, scale=69, nap=0.12) for c in ["142938", "1d383d", "24443e", "2c504b"]]


def lights():
    return [glow("ffad38", 7.6), glow("ffcd6e", 9), glow("ffdd8f", 13), glow("ffad47", 10)]


def spruce(g, pos, h, seed, lod=1, width=1.0, frost=0.80, decor=False, stem=0.085):
    p = Vector(pos)
    rng = random.Random(seed)
    u = rng.uniform
    big = lod == 0
    mini = lod >= 2
    bark = wood("4c322d", axis=2)
    spruce = needles()
    white = snow()
    lt = lights() if decor else []
    a = h / (4.9 if not decor else 4.5)
    r = width * h * u(0.205, 0.246) if not decor else h * 0.282
    center = p + v(u(-0.011, 0.011) * h, u(-0.009, 0.009) * h, h)
    g.rod(p, center - Z * (0.024 * h), h * 0.024, bark, 12 if big else 7, h * 0.0022)
    count = (19 if big else 15 if not mini else 13) + rng.randrange(4)
    if lod >= 3:
        count = 9
    if decor:
        count = 20
    alpha = u(-3.14, 3.14)

    def radial(t):
        return r * (0.042 + 1.07 * t**0.88) * (1.17 if decor else 1.0)

    if lod >= 3:
        n = 7
        pts = []
        for i in range(8):
            s = i / 7
            rr = r * 0.62 * (1 - s) ** 1.07
            z = stem + s * (0.999 - stem)
            base = p.lerp(center, z)
            for x, y in angles(n):
                pts.append(base + v(x * rr, y * rr, u(-0.024, 0.024) * h))
        g.rings(pts, n, spruce[0])
    for j in range(count):
        t = (j + u(0.36, 0.77)) / count * (0.94 - stem)
        base = center.lerp(p, t)
        phase = alpha + j * 2.398356
        branches = int((6 if big else 5 if not mini else 4) + 4 * t) + rng.randint(0, 1)
        if lod >= 3:
            branches = 4
        if decor:
            branches += 2
        for k in range(branches):
            theta = phase + (k + u(-0.18, 0.18)) * tau / branches
            radial_d = v(cos(theta), sin(theta), 0)
            side = v(-sin(theta), cos(theta), 0)
            size = radial(t) * u(0.72, 1.22)
            base2 = base + Z * u(-0.018, 0.018) * h
            droop = u(0.23, 0.68) - 0.08 * float(decor)
            curl = u(0.068, 0.218)

            def along(s, d=radial_d, L=size, b=base2, f=droop, k=curl):
                return b + d * (L * s) + Z * L * (k * s**4 - f * s)

            tip = along(1.0)
            shade = spruce[rng.randint(0, 2)]
            blanket = rng.random() < frost * (1.08 if t < 0.2 else 0.98)
            if mini:
                w = a * (0.117 + 0.213 * t) * (0.89 if lod == 2 else 1.14)
                elev = math.atan2(tip.z - base2.z, size)
                m = rz(theta) @ ry(-elev)
                if lod == 2:
                    g.ball(along(0.48), (size * 0.63, w, w * 0.8), shade, 6, m, 4)
                    if blanket:
                        g.ball(
                            along(0.47) + Z * w * 0.52, (size * 0.64, w * 0.99, w * 0.64), white, 6, m, 4
                        )
                else:
                    g.rod(base2 - Z * w * 0.4, tip, w * 1.2, shade, 5, w * 0.56)
                    if blanket:
                        g.rod(base2 + Z * w * 0.76, tip + Z * w * 0.38, w * 0.88, white, 5, w * 0.41)
                continue
            q0 = along(0.11)
            sz = a * (0.105 + t * 0.142) * u(0.73, 1.36) * (1.14 if lod else 0.95)
            mid = along(0.60)
            outer = along(0.98)
            g.tube(
                [base2, mid, outer, along(1.1)],
                lambda f, w=sz: (w * (1.0 - f**3) * 1.15, w * (1.0 - f**3) * 0.75),
                shade,
                6,
                normal=side,
            )
            if blanket:
                g.tube(
                    [
                        q0 + Z * 0.62 * sz,
                        along(0.38) + Z * 0.7 * sz,
                        mid + Z * 0.65 * sz,
                        outer + Z * 0.48 * sz,
                    ],
                    lambda f, w=sz: (w * (1.18 - 0.63 * f**3), w * (0.85 - 0.46 * f**3)),
                    white,
                    7,
                    normal=side,
                )
            if lod == 1:
                for k2 in range(2):
                    side2 = side * sz * (-1 if k2 else 1)
                    s = u(0.27, 0.75)
                    mid2 = along(s)
                    m2 = mid2 + side2 * 1.3 + radial_d * sz * 0.64
                    g.rod(mid2, m2 - Z * sz * 0.38, sz * 0.77, shade, 5, sz * 0.16)
                    if blanket:
                        g.ball(m2 + Z * sz * 0.32, (sz * 0.86, sz * 0.91, sz * 0.6), white, 5, s=3)
                continue
            twigs = int(2 + 3.0 * t)
            for branch in range(twigs):
                s = 0.115 + branch / twigs * 0.82
                start = along(s)
                for sign in (-1, 1):
                    L = sz * u(0.96, 2.12) * (1.36 - 0.4 * s)
                    d = (
                        side * sign * u(0.45, 1.0) + radial_d * u(0.47, 1.25) + Z * u(-0.48, 0.28)
                    ).normalized()
                    base3 = start + d * L * 0.56
                    q = start + d * L
                    rad = sz * u(0.31, 0.52)
                    g.rod(start, q, rad, shade, 5, rad * 0.17)
                    for j2 in range(4):
                        vec = d * u(0.38, 1.19) + v(u(-0.65, 0.65), u(-0.65, 0.65), u(-0.93, 0.84))
                        b = start.lerp(q, u(0.3, 1.0))
                        g.rod(
                            b, b + vec * rad * u(0.68, 1.34), rad * 0.23, rng.choice(spruce), 4, 0.00027
                        )
                    if blanket and rng.random() < 0.90:
                        bulge = base3 + Z * rad * 1.03
                        g.ball(
                            bulge,
                            (rad * 1.82, rad * 1.49, rad * u(1.02, 1.76)),
                            white,
                            7,
                            s=4,
                            lump=0.14,
                            seed=seed * s,
                        )
            if blanket:
                g.ball(
                    outer + Z * sz * 0.39,
                    (sz * 0.82, sz * 0.77, sz * 0.73),
                    white,
                    7,
                    s=4,
                    lump=0.21,
                    seed=q.z,
                )
            if decor:
                for kk in range(7):
                    tc = along(0.32 + kk * 0.097)
                    sidev = side * u(-1.25, 1.25) + radial_d * u(0.23, 1.11) + Z * u(-0.71, 0.55)
                    leaf = tc + sidev * sz * 1.18
                    g.rod(tc, leaf, sz * 0.26, rng.choice(spruce), 5, sz * 0.11)
                    for _ in range(7):
                        a1 = tc.lerp(leaf, u(0.25, 1.0))
                        f = sidev * 0.74 + v(u(-0.83, 0.82), u(-0.81, 0.83), u(-0.54, 0.87))
                        g.rod(a1, a1 + f * sz * u(0.22, 0.54), sz * 0.058, rng.choice(spruce), 4, 0.0003)
            for needle in range(7):
                a1 = along(u(0.84, 1.02))
                f = radial_d + v(u(-0.77, 0.77), u(-0.77, 0.77), u(-0.51, 1.0))
                g.rod(a1, a1 + f * sz * u(0.43, 0.82), sz * 0.092, rng.choice(spruce), 4, 0.0002)
    if not mini:
        g.rod(center - Z * h * 0.1, center + Z * a * 0.064, 0.043 * a, spruce[1], 8, 0.006 * a)
        for i in range(14):
            theta = i * 2.4
            q = center - Z * (a * i * 0.019)
            t1 = q + v(sin(theta) * 0.088, cos(theta) * 0.088, 0.133) * a
            g.rod(q, t1, 0.02 * a, spruce[1], 6, 0.001 * a)
        g.ball(center, (0.069 * a, 0.071 * a, 0.12 * a), white, 8, lump=0.25)
    if decor:
        ornament = [
            brass("e9a73f"),
            color("Ruby baubles", "a71514", 0.22, 0.34, coat=0.5),
            color("Blue baubles", "2e5763", 0.23, 0.51, coat=0.48),
        ]
        cable = brass("533616")
        pts = []
        last = None
        count = 0
        for i in range(496):
            f = i / 495
            phi = f * 2 * pi * 7.48 + 1.1
            d = 0.075 + f * 0.82
            rr = radial(d) * 1.008 + 0.059 * a
            q = center.lerp(p, d) + v(sin(phi) * rr, cos(phi) * rr, a * 0.049 * sin(phi * 3.8))
            pts.append(q)
            if not last or (q - last).length > 0.162 * a:
                g.ball(q, 0.033 * a, rng.choice(lt), 9)
                last = q
                count += 1
                if count % 2 == 0:
                    g.rod(q, q - Z * 0.064 * a, 0.006 * a, cable, 4)
                    g.ball(q - Z * 0.092 * a, 0.08 * a, rng.choice(ornament), 11)
        g.tube(pts, 0.0065 * a, cable, 4)
        g.star(center + Z * 0.228 * a, 0.321 * a, 0.46, brass("ffd785"), 5, 0.35)
        g.star(center + Z * 0.229 * a - Y * 0.064 * a, 0.249 * a, 0.48, glow("ffca5c", 4), 5, 0.33)


class Forest:
    def __init__(self):
        self.models = {}

    def plant(self, p, height, seed, lod=1, wide=1, turn=None):
        n = [7, 9, 10, 8][lod]
        rng = random.Random(seed + 34)
        idx = seed % n
        key = lod, idx
        if key not in self.models:
            g = Geo()
            spruce(
                g,
                O,
                5.0,
                126 + idx * 37 + lod * 637,
                lod,
                width=rng.uniform(0.82, 1.12),
                frost=rng.uniform(0.46, 0.9),
            )
            self.models[key] = g.mesh(f"Spruce pattern {lod}.{idx}", loc=(0, 0, -500))
        a = height / 5.0
        return instances(
            self.models[key],
            "Fir",
            p,
            rng.uniform(0, tau) if turn is None else turn,
            (a * wide, a * wide, a),
        )


if __name__ == "__main__":
    sc, c = setup(1088, 32, alpha=False)
    base_light("94aee8", 0.56)
    lamp("Rim", (-9, 6, 5), 2.0, 0.23, "ffba83", kind="SUN", at=(0, 1, 0))
    bg = Geo()
    bg.box((0, 20, -0.065), (180, 92, 0.18), snowfield())
    bg.mesh("ground")
    f = Forest()
    for i, lod in enumerate((0, 1, 2, 3)):
        f.plant((i * 3.35 - 5, 10, 0.0), 3.93, seed=8198 + i, lod=lod)
    g = Geo()
    spruce(g, (-1.0, 6.0, 0), 3.12, 609, 0, decor=True, frost=0.28)
    g.mesh("Xmas")
    lamp("Tree light", (-0.58, 5, 1.3), 42, 0.69)
    save("check/trees.exr")
