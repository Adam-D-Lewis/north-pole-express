"""The walnut window, brass turn catch and snow shelf on the outside of the carriage."""

from atelier import *
from story import screen

GLASS = 0.912
SILL = -0.291
PIP_Y = 1.019


def mould(g, inset, front, profile, m):
    pts = []
    for pad, depth in profile:
        r = 0.081 + pad + inset
        for sx, sz, start in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, pi * 1.5)):
            for i in range(17):
                a = start + i * pi / 32
                pts.append(v(sx * 0.448 + r * cos(a), depth + front, -0.006 + sz * 0.212 + r * sin(a)))
    # Clockwise as seen from outside, walk from the inner edge to the outer edge.
    g.rings(pts, 68, m, False, True)


def walnut():
    m, n, p, ln = surfaced("Polished French walnut")
    p.inputs["Roughness"].default_value = 0.39
    p.inputs["Coat Weight"].default_value = 0.37
    p.inputs["Coat Roughness"].default_value = 0.2
    tex = n.new("ShaderNodeTexCoord").outputs["Object"]
    mult = n.new("ShaderNodeVectorMath")
    mult.operation = "MULTIPLY"
    mult.inputs[1].default_value = (1.45, 18, 23)
    ln(tex, mult.inputs[0])
    no = n.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = 5.5
    no.inputs["Detail"].default_value = 4.3
    no.inputs["Distortion"].default_value = 0.54
    no.inputs["Roughness"].default_value = 0.71
    ln(mult.outputs[0], no.inputs[0])
    tone = ramp(
        n.new("ShaderNodeValToRGB"),
        [
            (0.14, "180c0d"),
            (0.83, "ac6642"),
            (0.38, "3c1511"),
            (0.47, "64250d"),
            (0.53, "472014"),
            (0.64, "8c4523"),
        ],
    )
    ln(no.outputs[0], tone.inputs[0])
    ln(tone.outputs[0], p.inputs[0])
    b = n.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = 0.16
    b.inputs["Distance"].default_value = 0.0006
    ln(no.outputs[0], b.inputs["Height"])
    ln(b.outputs[0], p.inputs["Normal"])
    return m


def brocade(g):
    velvet = color(
        "Cranberry velvet",
        "770521",
        rough=0.89,
        nap=0.38,
        grain=0.58,
        scale=415,
        mottled=("3b0313", "a20e2e"),
        stripe=(1, 1, 0.63),
    )
    trim = felt("a74138", scale=610, nap=0.22)
    thread = felt("cb843e", scale=540, nap=0.31)
    f = 113
    h = 115

    def fold(s, z):
        x = (
            -0.543
            + 0.112 * s
            + 0.019 * math.cos(4.35 * z + 1.5)
            + 0.006 * sin(12 * z + 2.0)
            + 0.005 * sin(6 * s + 1.75)
        )
        y = (
            0.733
            + 0.024 * cos(5.73 * pi * s + 0.35 * cos(6 * z))
            + 0.007 * sin(3.4 * pi * s)
            + 0.009 * sin(3.24 * z)
        )
        return v(x, y, z)

    pts = [fold(x / (f - 1), -0.343 + 0.695 * j / (h - 1)) for j in range(h) for x in range(f)]
    g.add(pts, net(f, h, False), velvet)
    for s, r, m in [
        (1, 0.0029, velvet),
        (0.958, 0.0018, trim),
        (0.939, 0.0007, trim),
        (0.832, 0.00083, trim),
    ]:
        g.tube([fold(s, z) - Y * 0.00063 for z in np.linspace(-0.342, 0.344, 101)], r, m, 7)
    for j in range(70):
        z = -0.342 + j * 0.0098
        g.tube([fold(0.938, z) - Y * 0.0011, fold(0.946, z + 0.0049) - Y * 0.00125], 0.00048, thread, 6)
        for s in [0.375, 0.705, 0.893]:
            if j % 3:
                continue
            center = fold(s, z)
            col = trim
            for ang in (0, pi / 4, pi / 2, -pi / 4):
                arm = v(sin(ang), 0, cos(ang)) * (0.0033 if abs(ang) == pi / 4 else 0.0049)
                center2 = center - Y * 0.00032
                g.rod(center2 - arm, center2 + arm, 0.00065, col, 5)


def lock(g, move=0.0):
    # Oval backplate with aged edges, slotted screws and a small rotating thumbpiece.
    b = brass("d79952")
    d = brass("956033")
    black = brass("3c1d13")
    rim = brass("ebb972")
    c = v(0.002, 0.822, -0.2815)
    g.box(c, (0.123, 0.009, 0.023), black, 0.003, n=3)
    g.box(c - Y * 0.003, (0.116, 0.009, 0.021), d, 0.0024, n=2)
    for i in (-1, 1):
        q = c + X * (0.058 * i)
        g.rod(q + Y * 0.003, q - Y * 0.0048, 0.0119, d, 29)
        g.rod(q - Y * 0.0048, q - Y * 0.0076, 0.0108, b, 29)
        g.ball(q - Y * 0.008, (0.0056, 0.0019, 0.0056), black, 24)
        g.ball(q - Y * 0.009, (0.00435, 0.0023, 0.00435), rim, 24)
        g.box(q - Y * 0.0112, (0.007, 0.00053, 0.00081), "37211e", 0.00014, r=ry(i * 0.7 - 0.22))
        g.box(c + v(0.04 * i, -0.009, 0), (0.002, 0.002, 0.021), b, 0.0008, n=2)
    p = c - Y * 0.011
    g.box(p, (0.046, 0.017, 0.034), black, 0.004, n=3)
    g.box(p - Y * 0.002, (0.041, 0.018, 0.032), b, 0.0045, n=3)
    g.box(p - Y * 0.012, (0.035, 0.007, 0.023), d, 0.003, n=3)
    for i in (-1, 1):
        q = p + v(0.016 * i, -0.016, 0.004)
        g.ball(q, (0.0041, 0.005, 0.0053), b, 18)
        g.rod(q - X * 0.004, q + X * 0.004, 0.0035, d, 16)
    a = p + v(0, -0.018, 0.004 + move)
    g.rod(a - X * 0.015, a + X * 0.015, 0.004, b, 26)
    g.box(a + v(0, -0.007, -0.004), (0.026, 0.017, 0.009), b, 0.0033, n=3)
    g.box(a + v(0, -0.015, -0.008), (0.033, 0.007, 0.01), rim, 0.0027, n=3)
    g.box(a + v(0, -0.016, -0.012), (0.032, 0.004, 0.0025), black, 0.00083, n=2)


def frame():
    g = Geo()
    w = walnut()
    a = brass("ca8647")
    dark = brass("603720")
    mould(
        g,
        0.0,
        0.898,
        [(0.0, 0.017), (-0.001, 0.005), (0.001, 0.001), (0.004, 0), (0.005, 0.006), (0.004, 0.016)],
        dark,
    )
    mould(
        g, 0.002, 0.895, [(0, 0), (0.0015, -0.004), (0.004, -0.005), (0.005, -0.003), (0.005, 0.004)], a
    )
    mould(
        g,
        0.005,
        0.89,
        [
            (0, 0.01),
            (0.001, 0),
            (0.005, -0.007),
            (0.006, -0.014),
            (0.009, -0.017),
            (0.011, -0.019),
            (0.014, -0.024),
            (0.017, -0.038),
            (0.017, -0.042),
            (0.02, -0.046),
            (0.026, -0.047),
            (0.029, -0.05),
            (0.031, -0.053),
            (0.033, -0.058),
            (0.034, -0.067),
            (0.036, -0.071),
            (0.04, -0.074),
            (0.045, -0.075),
            (0.048, -0.075),
            (0.051, -0.073),
            (0.052, -0.07),
            (0.053, -0.063),
            (0.058, -0.061),
            (0.25, -0.061),
            (0.25, 0.017),
        ],
        w,
    )
    mould(
        g, 0.025, 0.844, [(0, 0.004), (0.0002, 0), (0.0012, -0.0021), (0.003, -0.002), (0.0036, 0.003)], a
    )
    mould(g, 0.048, 0.816, [(0, 0.002), (0.001, -0.002), (0.002, -0.003), (0.0027, 0.001)], a)
    lock(g)
    brocade(g)
    ob = g.mesh("Velvet, beaded walnut and brass", loc=(0, 0, EYE))
    return ob


def shelf():
    g = Geo()
    pine = wood("174137", rough=0.43, coat=0.2, scale=96)
    snow = felt("dbe6f9", "Snow on the ledge", scale=476, grain=0.66)
    fresh = felt("f5f5f6", "Sparkling crust", scale=720, grain=0.58)
    g.box((0, 1.008, -0.33), (1.18, 0.199, 0.052), pine, 0.008, n=3)
    g.box((0, 1.072, -0.312), (1.10, 0.023, 0.024), pine, 0.0027, n=2)
    g.box((0, 1.082, -0.296), (1.109, 0.015, 0.0095), brass("cd954f"), 0.00167, n=2)
    g.box((0, 0.93, -0.295), (1.10, 0.012, 0.011), brass("daab68"), 0.0022, n=2)
    rng = random.Random(447)
    # Snow is flattened near the glass, banked up in the corners.
    h = 46
    w = 284

    def drift(x, y):
        b = 0.0026 * cos(37 * x + 33 * y) * sin(42 * y + 9 * x)
        f = ease(0.95, 1.06, y) * (0.52 + 0.48 * sin(26 * x + 0.85))
        return (
            SILL
            + 0.0012 * sin(57 * x - 39 * y)
            + b
            + 0.019 * f * ease(0.32, 0.546, abs(x))
            - 0.005 * ease(0.978, 0.935, y)
            - 0.005 * ease(1.045, 1.073, y)
            + 0.004 * ease(1.035, 1.079, y) * sin(32 * x + 2.0)
            + rng.uniform(-0.00087, 0.00087)
        )

    pts = []
    for j in range(h):
        y = 0.936 + 0.136 * j / (h - 1)
        for i in range(w):
            x = -0.549 + 1.098 * i / (w - 1)
            pts.append((x, y, drift(x, y)))
    g.add(pts, net(w, h, False), snow)
    for i in range(520):
        x = rng.uniform(-0.543, 0.543)
        y = rng.uniform(1.069, 1.083)
        h0 = (
            SILL
            - 0.008
            + 0.0047 * sin(32 * x + 2.0)
            + 0.0029 * cos(66 * x)
            + max(0.0, abs(x) - 0.312) * 0.037
        )
        r = rng.uniform(0.003, 0.012)
        g.ball((x, y, h0), (r * 1.67, r * 1.5, r * 0.78), fresh, n=7, lump=0.21, seed=i)
    for i in range(780):
        x = rng.uniform(-0.548, 0.548)
        y = rng.uniform(0.951, 1.066)
        r = rng.uniform(0.0007, 0.004)
        if abs(x) > 0.459:
            r *= 2.12
        g.ball((x, y, drift(x, y) - r * 0.5), (r * 1.25, r * 0.76, r), fresh, n=6, lump=0.26, seed=i)
    for i in range(140):
        x = rng.uniform(-0.53, 0.53)
        y = rng.uniform(0.945, 1.08)
        g.ball((x, y, drift(x, y) + 0.00054), 0.00065, glow("ffddb3", 0.75), n=5)
    return g.mesh("Snow shelf outside the glass", loc=(0, 0, EYE))


def light_box(inside=False):
    if inside:
        base_light("e49565", 0.15)
        lamp(
            "Compartment sconces",
            (-0.55, 0.34, EYE + 0.19),
            2.9,
            0.23,
            "ffbe77",
            "AREA",
            (0, 0.82, EYE - 0.08),
            rect=0.125,
        )
        lamp(
            "Opposite reading light",
            (0.46, 0.43, EYE + 0.19),
            1.25,
            0.11,
            "ffb86c",
            "AREA",
            (0.23, 0.8, EYE - 0.22),
            rect=0.3,
        )
        lamp(
            "Dining car trim",
            (-0.21, 0.18, EYE - 0.18),
            0.58,
            0.56,
            "ffd896",
            "AREA",
            (0, 0.84, EYE - 0.3),
            rect=0.055,
        )
        lamp(
            "Sky light",
            (0, 1.18, EYE + 0.12),
            1.66,
            0.65,
            "ebbea3",
            "AREA",
            (0, 0.86, EYE - 0.25),
            rect=0.45,
        )
    else:
        base_light("84a1ea", 0.328)
        lamp("Winter sky", (-0.75, 1.52, EYE + 0.47), 5.7, 0.43, "96aefd", "AREA", (0, 1, EYE - 0.23))
        lamp(
            "Lamp on the wall",
            (0.59, 0.55, EYE + 0.095),
            2.2,
            0.18,
            "ff973a",
            "AREA",
            (0.28, 1, EYE - 0.17),
        )
        lamp(
            "Left lamp",
            (-0.54, 0.79, EYE - 0.11),
            0.7,
            0.13,
            "fda551",
            "AREA",
            (-0.24, 0.99, EYE - 0.245),
        )
        lamp(
            "Carriage interior",
            (0.0, 0.29, EYE - 0.06),
            0.87,
            0.42,
            "ffcf9b",
            "AREA",
            (0.31, 0.93, EYE - 0.14),
            rect=0.16,
        )


if __name__ == "__main__":
    import sys

    w, s = map(int, sys.argv[1:3])
    for interior in (True, False):
        sc, c = setup(w, s, alpha=True)
        light_box(interior)
        if interior:
            frame()
        else:
            shelf()
        save(sys.argv[3] + ("/frame.exr" if interior else "/shelf.exr"))
