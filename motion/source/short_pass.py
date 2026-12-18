"""Two continuous passages in the short film, from the same right-hand seat."""

import moderngl as gl
import night
import numpy as np
from cabin import camera
from journey import Ride, program_source, texture
from miniatures import Set, berry_bush, crossing, site, spruce, tall_fir
from polar_window import image
from reunion import bump, soft
from short_route import EXIT, FORK, MOUTH, SIZE, WOOD
from window_seat import FPS, QUAD, ROOT, SOURCE, SPEED, VIEWS, VX, VZ

TRUNK = 17.21
MID = FORK - WOOD


def snowbank(x, z):
    t, d = crossing(x, z)
    crown = np.exp(-(((t - MID) / 1.019) ** 2) - ((d - 17) / 4.813) ** 2)
    y = -12.47 + 8.91 * crown + 0.289 * np.cos(0.491 * x + 0.24 * z)
    return (
        y + 0.118 * np.sin(z * 1.493 + x * 0.831) + 0.062 * np.cos(2.46 * z - x * 1.731)
    )


def stand():
    """Fill the narrowest point of the cut with the same soft trees as B27."""
    world = Set("B21")
    world.landscape(snowbank, MID - 1.87, MID + 1.87, 25, 0.126)
    for i, (offset, d, h, r) in enumerate(
        (
            (-0.725, 19.58, 10.64, 2.33),
            (-0.328, 20.682, 14.74, 3.177),
            (0.037, 21.516, 15.627, 3.454),
            (0.447, 20.13, 13.944, 3.513),
            (0.823, 18.147, 10.819, 2.475),
            (0.379, 16.989, 10.527, 2.14),
            (-0.317, 15.39, 9.427, 2.224),
            (0, TRUNK, 14.128, 3.153),
        )
    ):
        x, _, z = site(MID + offset, d)
        at = site(MID + offset, d, float(snowbank(x, z)) - 0.149)
        if i in (2, 4, 6):
            spruce(world, at, h, r, 256 + i * 37, 0.817, 2)
        else:
            tall_fir(world, at, h, r, 256 + i * 37, 0.901)
    for i, (offset, d, h) in enumerate(((0.184, 14.96, 3.719), (-0.626, 16.46, 3.185))):
        x, _, z = site(MID + offset, d)
        berry_bush(
            world, site(MID + offset, d, float(snowbank(x, z)) - 0.11), h, 891 + i
        )
    return world


def pass_program(ctx, covered):
    shader = program_source("fjord.frag", "B27")
    shader = shader.replace(
        '#include "cocoa.glsl"', (SOURCE / "cocoa.glsl").read_text()
    )
    shader = shader.split("void main()")[0]
    if covered:
        shader += "#define UNDERGROUND\n"
    shader += (SOURCE / "short_pass.glsl").read_text()
    p = ctx.program(vertex_shader=QUAD, fragment_shader=shader)
    for slot, sampler in enumerate(
        ("plate", "land", "snow", "first", "second", "compartment", "ornaments")
    ):
        if sampler in p:
            p[sampler].value = slot
    p["passing"].value = 1
    p["size"].value = SIZE
    return p


class Frames:
    def __init__(self, ctx, covered):
        self.p = pass_program(ctx, covered)
        self.quad = ctx.vertex_array(self.p, [])
        self.base = [texture(ctx, SIZE, 3, "f1") for _ in range(2)]
        self.ctx = ctx
        self.out = ctx.simple_framebuffer(SIZE, 4, dtype="f1")
        self.plate = image(ctx, ROOT / "mockups" / VIEWS["B19"])

    def finish(self, t, a, b, mix):
        self.p["interiorMix"].value = mix
        self.p["time"].value = t
        self.plate.use(0)
        self.base[0].write(a)
        self.base[1].write(b)
        for i, frame in enumerate(self.base):
            frame.use(3 + i)
        self.out.use()
        self.ctx.enable_only(0)
        self.quad.render(vertices=3)
        return self.out.read(components=3, alignment=1)


class FirPass(Ride):
    """Cross on the leading edge of a single planted tree. Keep the sky still."""

    def __init__(self, samples):
        super().__init__(stand(), SIZE[0], samples, 10, edition="B21", extent=288)
        self.window = Frames(self.ctx, False)
        # Both approved takes already contain a sky, water and shore.
        self.evening.render = lambda _: None

    def composite(self, t):
        self.exposure.use(1)
        self.snow.tex.use(2)
        n = t - MID
        self.window.p["trunk"].value = 640 + 1025.28 * VX * n / (TRUNK - VZ * n)
        return self.window.finish(
            t + WOOD, self.river, self.sound, soft(n, -0.637, 0.648)
        )

    def combine(self, n, river, sound):
        self.river, self.sound = river, sound
        return self.render(n - WOOD * FPS)


def mast(t):
    # Measured in B31's first two seconds. Retain the pitch of the ketch.
    dt = t - EXIT
    return 626.47 + 104.32 * dt + 0.61 * dt**2, 160.68 - 2.361 * dt


def lanterns(t, clock):
    lamps = night.paper(clock)
    if t < EXIT - 1.75:
        return lamps
    # One lamp stays behind and glides down onto the star on the ketch.
    # In this part of the flight the cords have all been released. Each
    # paper light still has two sides, sixteen folds and a moving vertex.
    assert lamps.shape[0] == 7 * 96
    after = soft(t, EXIT, EXIT + 0.488)
    if after == 1:
        return lamps[96:]
    where, z, *_ = night.flight(clock)
    mx, my = mast(t)
    dx, dy = where[0]
    y = dy + soft(t, EXIT - 1.75, EXIT) * (my - dy)
    x = dx + soft(t, EXIT - 0.961, EXIT) * (mx - dx)
    # The last part of its turn is tangent to the moving mast.
    x += (
        13.2
        * bump(t, EXIT - 0.444, 0.269)
        * soft(t, EXIT - 1.75, EXIT - 0.758)
        * (1 - soft(t, EXIT - 0.396, EXIT))
    )
    v = lamps[:96, :3]
    center = (
        np.array([(dx - 640) / night.FOCAL, (night.HORIZON - dy) / night.FOCAL, 1])
        * z[0]
    )
    v[:] = center + (v - center) * (1 - after)
    v[:, :2] += np.array([x - dx, dy - y]) * z[0] / night.FOCAL
    return lamps


class SevenStars(Frames):
    """Let 3D paper lamps escape into the reflection in one longer tunnel."""

    def __init__(self, eyes):
        ctx = gl.create_standalone_context(
            require=430, backend="egl", libegl="libEGL.so.1", libgl="libGL.so.1"
        )
        super().__init__(ctx, True)
        self.eyes = eyes
        self.p["bore"].value = 3
        self.p["arcade"].value = (0.0, 0.0, 0.0)
        self.p["speed"].value = SPEED
        self.room = image(ctx, night.ROOM)
        self.stage = ctx.program(
            vertex_shader=night.PAPER_VERT, fragment_shader=night.PAPER_FRAG
        )
        self.lanterns = texture(ctx, (2560, 1440))
        self.rack = ctx.framebuffer(
            [self.lanterns], depth_attachment=ctx.depth_renderbuffer(self.lanterns.size)
        )
        self.data = ctx.buffer(reserve=40960, dynamic=True)
        self.pleats = ctx.vertex_array(
            self.stage, [(self.data, "3f 4f 2f", "point", "ink", "fold")]
        )

    def combine(self, n, coast, port):
        t = n / FPS
        clock = 312 + (t - MOUTH) * (26 / (EXIT - MOUTH))
        # The moving seat travels at line speed. Stretch only the lantern performance.
        a = (MOUTH - t) * SPEED
        b = (EXIT - t) * SPEED
        alpha = soft(-a, -13, 0.8) * soft(b, -13, 0.8)
        self.p["portal"].value = (a, b, alpha)
        self.p["metres"].value = 1871.07 - a
        self.p["mast"].value = (
            *mast(t),
            0.81 * bump(t, EXIT + 0.043, 0.172) + 0.33 * bump(t, EXIT + 0.108, 0.509),
        )
        height, pitch, roll, head, tilt = self.eyes[n]
        self.p["rise"].value = height
        self.p["seat"].value = (head, tilt)
        self.p["observer"].write(camera(height, pitch, roll).T.copy())
        self.ctx.enable_only(gl.DEPTH_TEST)
        self.rack.use()
        self.rack.clear(depth=1.0)
        if clock < 341:
            lamps = lanterns(t, clock)
            self.data.write(lamps)
            self.pleats.render(vertices=len(lamps))
        self.lanterns.build_mipmaps()
        self.room.use(5)
        self.lanterns.use(6)
        return self.finish(clock, coast, port, soft(t, 203.496, 203.672))
