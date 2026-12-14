"""Continuous little landscape. u increases in the direction of travel, y away from the line."""

from atelier import *
from woods import snow, snowfield, Forest
from scipy import ndimage as ndi
from story import distance

LAKE = -6.55


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3.0 - 2.0 * t)


def gauss(x, w):
    return np.exp(-(x * x) / (w * w))


def here(u, y, dz=0):
    return v(-u, y, float(ground(u, y)) + dz)


def shore(u):
    return (
        122
        + 11 * np.sin(u * 0.037)
        + 14 * np.sin(u * 0.0188 - 1.3)
        - 53 * gauss(u - 351.0, 39)
        + 15 * gauss(u - 212, 56)
    )


def ground(u, y):
    x = u
    s = np.sin
    c = np.cos
    # A hillside rises behind the houses, dipping down to the water.
    coast = shore(u)
    quay = smooth(131.0, 174.0, x + 4 * s(y * 0.14))
    edge = 19.1 + 1.48 * s(x * 0.124) + 2.21 * s(x * 0.057 + 1.55) + 1.06 * s(x * 0.41)
    close = smooth(4.8, edge + 6.5, y)
    far = smooth(coast - 7.1, coast + 9, y)
    top = (
        0.54 * s(x * 0.22 + 1.3) * s(y * 0.3 - 0.14)
        + 0.76 * s(0.094 * x + 0.21 * y)
        + 0.16 * s(0.362 * x + 0.35 * y)
    )
    land = 0.09 + smooth(4, 16, y) * (0.19 + 0.37 * top) + smooth(16, 73, y) * (2.08 + 1.06 * top)
    land += smooth(37.0, 98.0, y) * (2.49 + 1.14 * c(x * 0.106) + 0.452 * s(x * 0.331 - y * 0.11))
    land += 2.6 * gauss(x - 105.0, 26.5) * gauss(y - 50.0, 25.0)
    inlet = (
        0.055
        + smooth(1.0, 12.0, y) * (0.4 * top)
        - 8.25 * close
        + far * (3.3 + smooth(coast + 1.0, coast + 28.0, y) * (4.0 + 1.0 * top))
    )
    bank = land * (1.0 - quay) + quay * inlet
    # The promontory, timber docks and sheltered cove beyond it.
    farfield = smooth(130, 176, x) * smooth(coast + 8.0, coast + 38.0, y)
    slope = -3.0 + (1.65 + top) * smooth(coast, coast + 22, y)
    slope += smooth(coast + 5.0, 218.0, y) * (
        10.0 + 1.0 * top + 3.2 * s(x * 0.052) + 7.6 * s(x * 0.022 + y * 0.024 - 2.65)
    )
    bank = bank * (1 - farfield) + slope * farfield
    hills = smooth(84.0, 176.0, y) * (1.0 - smooth(115.0, 151.0, u))
    bank += hills * (5.0 + 1.79 * top + 3.2 * s(0.048 * x + y * 0.029))
    bank += smooth(199.0, 310.0, y) * (9.0 + 6.0 * s(0.025 * x + 1.0) + 2.45 * s(0.07 * x + 0.058 * y))
    bank += smooth(1.4, 4.5, y) * (
        0.078 * s(x * 0.63 + 0.92 * y) * c(0.452 * y) + 0.17 * c(x * 0.38 - y * 0.11)
    )
    station = (1.0 - smooth(31.0, 43.0, x)) * (1.0 - smooth(19.0, 28.0, y))
    return bank * (1.0 - station) + station * (
        0.004 + 0.013 * s(x * 0.97 + y * 1.44) * c(y * 2.09) + 0.014 * s(y * 0.78 + x * 0.44)
    )


def groundcloth():
    # Nonuniform spacing puts more vertices in the cotton within arm's reach.
    fields = [
        (-42, 425, 1.2, 22.0, 0.227, 0.132),
        (-66, 450, 22.0, 67.0, 0.384, 0.32),
        (-147, 491, 67.0, 171.0, 0.67, 0.61),
        (-245, 598, 171.0, 358.0, 1.0, 1.18),
    ]
    for j, (lo, hi, y0, y1, dx, dy) in enumerate(fields):
        x = np.linspace(-hi, -lo, round((hi - lo) / dx) + 1)
        y = np.linspace(y0, y1, round((y1 - y0) / dy) + 1)
        xx, yy = np.meshgrid(x, y)
        rng = np.random.default_rng(j + 3201)
        zz = ground(-xx, yy)
        noise = rng.standard_normal(xx.shape)
        fuzz = ndi.gaussian_filter(noise, 0.78)
        zz += (
            (fuzz * 0.91 + noise * 0.096)
            * (0.035 + (0.011 + 0.0024 * yy) * smooth(32, 56, -xx))
            * smooth(0.0, dy * 3.1, np.minimum(yy - y0, y1 - yy))
        )
        xx = np.concatenate([xx[:1], xx, xx[-1:]], axis=0)
        zz = np.concatenate([zz[:1] - 0.65, zz, zz[-1:] - 0.65], axis=0)
        yy = np.concatenate([yy[:1] - 0.29, yy, yy[-1:] + 0.29], axis=0)
        g = Geo()
        g.add(
            np.stack((xx, yy, zz), axis=-1).reshape(-1, 3).tolist(),
            net(len(x), len(y) + 2, False),
            snowfield(),
        )
        g.mesh("Cotton landscape %02d" % j)
        del g
        net.cache_clear()


def tide():
    m, n, p, ln = surfaced("Ripples, indigo silk")
    p.inputs["Metallic"].default_value = 0.928
    p.inputs["Base Color"].default_value = rgba("151c31")
    p.inputs["Roughness"].default_value = 0.089
    p.inputs["Coat Weight"].default_value = 0.041
    p.inputs["Coat Roughness"].default_value = 0.125
    p.inputs["Emission Color"].default_value = rgba("081e37")
    p.inputs["Emission Strength"].default_value = 0.27
    tex = n.new("ShaderNodeTexCoord").outputs["Object"]
    mult = n.new("ShaderNodeVectorMath")
    mult.operation = "MULTIPLY"
    mult.inputs[1].default_value = (0.235, 1.45, 0.2)
    ln(tex, mult.inputs[0])
    nn = n.new("ShaderNodeTexNoise")
    nn.inputs["Scale"].default_value = 1.36
    nn.inputs["Roughness"].default_value = 0.54
    nn.inputs["Detail"].default_value = 2.08
    nn.inputs["Distortion"].default_value = 0.24
    ln(mult.outputs[0], nn.inputs[0])
    bp = n.new("ShaderNodeBump")
    ln(nn.outputs[0], bp.inputs["Height"])
    bp.inputs["Strength"].default_value = 0.79
    bp.inputs["Distance"].default_value = 0.093
    ln(bp.outputs[0], p.inputs["Normal"])
    g = Geo()
    # At a grazing angle, this small displacement breaks up the amber reflections.
    x = np.linspace(-455.0, -97.0, 452)
    y = np.linspace(5.0, 178.0, 788)
    xx, yy = np.meshgrid(x, y)
    h = ndi.gaussian_filter(np.random.default_rng(22551).standard_normal(xx.shape), (0.79, 1.21))
    zz = LAKE + 0.055 * h + 0.004 * np.sin(6.0 * yy + 0.39 * xx + 0.47 * np.sin(xx + yy))
    g.add(np.stack((xx, yy, zz), axis=-1).reshape(-1, 3).tolist(), net(len(x), len(y), False), m)
    g.mesh("Ranfjord")
    net.cache_clear()


def ranges():
    """A row of stuffed, stitched mountain silhouettes, built at full perspective."""
    rng = random.Random(1272)
    terrain = [
        (
            1230,
            [
                (870, 155, 410),
                (534, 210, 391),
                (310, 230, 370),
                (77, 181, 296),
                (-138, 246, 345),
                (-311, 202, 345),
                (-486, 148, 288),
                (-604, 127, 228),
                (-841, 141, 383),
                (-1074, 229, 392),
                (-1330, 194, 391),
            ],
        ),
        (
            717,
            [
                (557, 120, 254),
                (341, 134, 215),
                (198, 102, 173),
                (93, 127, 208),
                (-8, 108, 173),
                (-94, 148, 226),
                (-139, 132, 196),
                (-240, 112, 204),
                (-367, 76, 168),
                (-470, 62, 135),
                (-578, 76, 160),
                (-708, 113, 153),
                (-816, 130, 185),
            ],
        ),
        (
            410,
            [
                (310, 71, 165),
                (185, 60, 146),
                (74, 79, 167),
                (-31, 63, 136),
                (-103, 73, 174),
                (-212, 63, 162),
                (-290, 39, 136),
                (-380, 31, 115),
                (-471, 23, 118),
                (-585, 57, 128),
                (-694, 90, 173),
            ],
        ),
    ]
    for idx, (depth, profiles) in enumerate(terrain):
        s = depth / 900.0
        groundcolor = ["6679a6", "526896", "273f67"][idx]
        flank = felt(groundcolor, scale=0.325 / s, nap=0.16, grain=0.91)
        snowy = felt(
            ["afb9d6", "c9ceee", "a0adc9"][idx],
            name=f"Blanket {idx}",
            scale=0.454 / s,
            nap=0.31,
            grain=0.93,
        )
        yarn = felt(
            "ffebcb", name=f"Yarn {idx}", scale=1.21 / s, grain=0.38, nap=0.3, glow=0.42, emit="ffd19f"
        )
        for num, (x, h, r) in enumerate(profiles):
            y = depth + rng.uniform(-0.096, 0.11) * depth
            h *= 1.052
            seed = 82231 + num * 513 + idx * 887
            rgen = np.random.default_rng(seed)
            k = 181
            left = r * rng.uniform(0.75, 1.12)
            right = r * rng.uniform(0.77, 1.19)
            arg = np.linspace(-1, 1, k)

            def filt(rate, sz=k):
                q = ndi.gaussian_filter(rgen.standard_normal(sz), rate, mode="reflect")
                return q / (q.std() + 1e-4)

            height = h * (1.07 - 1.04 * abs(arg) ** rng.uniform(0.8, 1.13)) - 0.066 * h
            height += h * (0.041 * filt(7.2) + 0.011 * filt(2.6) + 0.006 * filt(0.94))
            height += h * (0.013 * filt(2.4)) * np.abs(arg)
            # The summit is a rounded pad. The fold overlaps the darker mountainside.
            xx = x + np.where(arg < 0, left, right) * arg
            yy = y + filt(10.0) * 6.54 * s + filt(2.4) * 1.02 * s
            tilt = rng.uniform(-0.15, 0.15) * r
            capdepth = (0.153 + 0.052 * np.sin(7 * arg + seed) + 0.016 * filt(4.1)) * h
            capdepth = np.maximum(capdepth, 9.43 * s)
            ridge = filt(3.0) * 12.2 * s + filt(1.0) * 2.64 * s
            bottom = (x + arg * r * 1.25 + tilt, y - 85.0 * s + filt(15.0) * 23 * s)
            zmin = -31 * s - 8
            g = Geo()
            rows = 42
            grid = []
            for j in range(rows):
                q = j / (rows - 1)
                t = q**1.22
                X1 = bottom[0] * (1.0 - q) + xx * q
                Y1 = bottom[1] * (1.0 - q) + yy * q + ridge * np.sin(q * pi) - s * 16 * np.sin(q * pi)
                z = zmin * (1.0 - t) + t * height
                shape = np.stack((X1, Y1, z), -1)
                grid.extend(shape.tolist())
            g.add(grid, net(k, rows, False), flank)

            def patch(f, up=0):
                zz = height - f * capdepth
                q = (np.maximum(0.002, (zz - zmin) / np.maximum(0.7, height - zmin))) ** (1.0 / 1.22)
                X1 = bottom[0] * (1.0 - q) + xx * q
                Y1 = bottom[1] * (1.0 - q) + yy * q + ridge * np.sin(q * pi) - s * 16 * np.sin(q * pi)
                return np.stack((X1, Y1, zz + up), -1)

            bottom_edge = patch(1)
            border = np.array(
                [
                    1.04,
                    1.08,
                    1.065,
                    1.0,
                    0.865,
                    0.69,
                    0.53,
                    0.38,
                    0.23,
                    0.13,
                    0.067,
                    0.016,
                    0.0,
                    0.026,
                    0.15,
                ]
            )
            grid = []
            for j, f in enumerate(border):
                a = patch(f).copy()
                a[:, 1] += (
                    s
                    * [
                        0.7,
                        -1.32,
                        -3.48,
                        -4.96,
                        -5.26,
                        -5.16,
                        -5.22,
                        -5.11,
                        -4.9,
                        -4.57,
                        -3.42,
                        -2.75,
                        -0.58,
                        2,
                        5.52,
                    ][j]
                )
                a[:, 2] += (
                    s
                    * [
                        -1.16,
                        -1.14,
                        -0.78,
                        0.33,
                        1.5,
                        1.38,
                        1.54,
                        1.67,
                        1.86,
                        2.46,
                        2.71,
                        2.54,
                        2.86,
                        1.91,
                        -0.52,
                    ][j]
                )
                grid.extend(a.tolist())
            g.add(grid, net(k, len(border), False), snowy)
            # A handsewn blanket stitch. Exact tangent varies with the edge.
            samples = int((left + right) / (8.75 * s))
            for f in np.linspace(0.06, 0.94, samples):
                i = int(f * (k - 1))
                rr = f * (k - 1) - i
                q = Vector(bottom_edge[i] * (1 - rr) + bottom_edge[i + 1] * rr)
                if q.z < s * 13:
                    continue
                tangent = Vector(bottom_edge[i + 2] - bottom_edge[i - 2])
                tangent.y = 0
                tangent.normalize()
                vv = v(-tangent.z, 0, tangent.x)
                shape = []
                L = rng.uniform(0.82, 1.2)
                for dx, dy, dz in [
                    (0, -1.9, -3.6),
                    (-0.18, -5.87, -2.09),
                    (0.21, -6.45, 0.43),
                    (0.16, -5.56, 2.82),
                    (0, 1.2, 4.68),
                ]:
                    shape.append(q + s * (vv * (dz * L) + tangent * dx + Y * dy))
                g.tube(shape, rng.uniform(0.76, 1.04) * s, yarn, 7, sub=2)
            g.mesh(f"Embroidered pass {idx + 1}.{num + 1}")


def forest_land(f):
    rng = random.Random(4821)
    u = rng.uniform
    # A sparse outer forest and thicker, close-set treelines against the ridge.
    for j in range(27):
        y0 = 62.0 + j * 5.925
        x = -0.67 * y0 - 17.0
        while x < 382.0 + 0.7 * y0:
            x += u(1.01, 3.16) + 0.005 * y0
            y = y0 + u(-6.8, 6.8)
            if x > 130 and y < shore(x) + 1.0:
                continue
            from village import in_yard

            if in_yard(x, y, 1.02):
                continue
            z = float(ground(x, y))
            if z < LAKE + 1.25:
                continue
            k = u(-0.22, 0.99)
            if k < -0.144 + 0.15 * math.sin(x * 0.12 + y * 0.17):
                continue
            frac = 0.2 + 0.41 * (1 + sin(x * 0.124 - y * 0.13))
            h = u(2.92, 6.1) + 1.94 * frac + 1.04 * sin(x * 0.042 - y * 0.046)
            if x < 130 and y < 100:
                h *= 0.81
            if y > 185:
                h *= 1.18
            f.plant(
                (-x, y, z - 0.45),
                h,
                rng.getrandbits(27),
                lod=1 if y < 96.0 else 2 if y < 177.0 else 3,
                wide=u(0.62, 1.04),
            )


def scenery():
    ranges()
    groundcloth()
    tide()
    f = Forest()
    forest_land(f)
    return f


def lighting():
    base_light("819ada", 0.338)
    lamp("Peach sky", (-16.0, 6.25, 6.7), 2.98, 0.162, "ffc188", kind="SUN", at=(0.0, 1.0, 0.0))
    lamp("Soft blue fill", (6.0, -4.0, 7.0), 0.33, 0.46, "a6c0fa", kind="SUN", at=(0.0, 1.0, 0.0))
