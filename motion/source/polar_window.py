"""Keep the B33 seat, weather and lens through the last cloud and the stop."""

from math import pi

import av
import moderngl as gl
import numpy as np
from depot_pass import load_exposure
from journey import program_source, texture
from moonrise import SKY, colour_texture, curtains
from night import ROOM, stars
from onward import LibraryCabin
from polar_track import (
    END,
    FIRST,
    STILL,
    cameras,
    index,
    latch,
    pace,
    project,
    remaining,
)
from post_round import INTERVALS, shadows
from reunion import (
    ENTRANCE,
    FROST,
    LAST,
    NOSE,
    bump,
    calf,
    pane,
    santa,
    soft,
    wool,
)
from weather import Snow
from window_seat import ANGLE, FPS, QUAD, ROOT, SHUTTER, SOURCE, SPEED, VIEWS

SIZE = (1280, 720)
PORTERS = (int(INTERVALS[0][0] * FPS), round(INTERVALS[1][1] * FPS))
OVERLAP = 168
START_FLIGHT = 80 * FPS - OVERLAP


def image(ctx, path):
    with av.open(str(path)) as stream:
        pic = next(stream.decode(video=0))
        tex = texture(
            ctx,
            (pic.width, pic.height),
            3,
            "f1",
            pic.to_ndarray(format="rgb24").tobytes(),
        )
    tex.build_mipmaps()
    return tex


def arrive():
    """Decode only the last cloud of the approved flight, by frame number."""
    frames = []
    with av.open(str(ROOT / "motion/B31-the-home-shore.mp4")) as stream:
        v = stream.streams.video[0]
        stream.seek(int(START_FLIGHT / FPS / v.time_base), stream=v)
        for f in stream.decode(v):
            n = round(f.time * FPS)
            if n >= START_FLIGHT:
                assert n == START_FLIGHT + len(frames)
                frames.append(f.to_ndarray(format="rgb24"))
    assert len(frames) == OVERLAP
    return frames


class Lights:
    """Light the same three sets of filaments as the Mo i Rana sky."""

    def __init__(self, ctx):
        self.ctx = ctx
        self.light = ctx.program(
            vertex_shader=(SOURCE / "aurora.vert").read_text(),
            fragment_shader=(SOURCE / "aurora.frag").read_text(),
        )
        spectra = np.repeat(np.asarray(SKY["Sky"](1280).spectra, "f4"), 2, axis=1)
        self.veil = ctx.vertex_array(
            self.light, [(ctx.buffer(spectra), "1f", "filament")]
        )
        self.colours = texture(ctx, (2560, 528), 3)
        self.bands = ctx.framebuffer([self.colours])

    def render(self, t):
        ctx = self.ctx
        self.bands.use()
        self.bands.clear()
        ctx.enable_only(gl.BLEND)
        ctx.blend_func = gl.ONE, gl.ONE
        self.light["time"].value = 60 + t
        for i in range(3):
            self.veil.render(mode=gl.TRIANGLE_STRIP, vertices=8000, first=i * 8000)
        self.colours.build_mipmaps()
        ctx.enable_only(0)


def shader():
    source = program_source("fjord.frag", "B33")
    source = source.replace(
        '#include "cocoa.glsl"', (SOURCE / "cocoa.glsl").read_text()
    )
    source = source.replace("// Cloud bank", (SOURCE / "north.glsl").read_text())
    return source.replace(
        "result=vec4(color,1.);",
        """if(stopTime<1.23) {
            vec3 prior=texture(oldFlight,uv).rgb;
            color=mix(prior,color,brush(.0,1.23,stopTime));
        }
        result=vec4(color,1.);""",
    )


def breath(t, times):
    return min([t - at for at in times if t > at], default=-1.0)


def actors(program, t):
    if t < 33.95:
        program["noses"].value = (-1000.0,) * 4
        program["warmth"].value = (-1.0,) * 4
        program["tuft"].value = (0.0,) * 4
        return
    # Let exhaled vapour drift loose of the muzzle.
    a = breath(
        t, (34.58, 38.55, 42.16, 45.46, 49.64, 54.93, 59.9, 64.59, 65.42, 69.64, 73.7)
    )
    b = breath(
        t,
        (
            34.07,
            37.09,
            40.88,
            44.03,
            48.72,
            51.83,
            55.08,
            59.69,
            63.47,
            66.28,
            68.13,
            71.83,
        ),
    )
    man = pane(santa(t - max(0, a - 0.34)).breath())
    deer = pane(calf(t - max(0, b - 0.27)).at(NOSE))
    program["noses"].value = (*man, *deer)
    program["warmth"].value = (a, b, 0.0, 0.0)
    light = (
        0.28
        + 0.48 * bump(t, 35.72, 0.43)
        + 0.91 * bump(t, 43.12, 0.62)
        + 0.63 * bump(t, 49.07, 0.63)
        + 1.9 * bump(t, FROST, 0.44)
    )
    light *= soft(t, 34.29, 34.93) * (1.0 - soft(t, FROST, FROST + 0.68))
    program["tuft"].value = (*pane(wool(t)), light, 0.0)


class Arrival:
    """Composite linear-light miniatures under the original glass and cloth."""

    artists = None

    def __init__(
        self, frames, controls, fabric, *, cast_width=1280, elf_width=1280, ctx=None
    ):
        self.frames = frames
        self.cast = frames / "cast"
        self.porters = frames / "elves"
        self.chimneys = np.load(frames / "yard/chimneys.npy")
        self.last = -1
        self.flight = []
        with np.load(controls) as data:
            self.camera = cameras(data["eyes"])
            self.seat = LibraryCabin(
                data["keys"],
                data["eyes"],
                latch(len(data["eyes"])),
                fabric,
                data["ix"],
                data["w"],
                SIZE[0],
            )
        c = self.ctx = ctx or gl.create_standalone_context(
            require=430, backend="egl", libegl="libEGL.so.1", libgl="libGL.so.1"
        )
        p = self.view = self.scenery = self.smoke = c.program(
            vertex_shader=QUAD, fragment_shader=shader()
        )
        self.quad = c.vertex_array(p, [])
        self.final = c.simple_framebuffer(SIZE, components=4, dtype="f1")
        self.seat.install(c, p)
        self.lights = Lights(c)
        snow = self.snow = Snow(
            *SIZE,
            "B2",
            seed=9119,
            density=1.23,
            amt=1.68,
            angle=pi / 2 - ANGLE,
            train=SPEED,
            window=False,
            existing=c,
            near=5.6,
            duration=END,
            from_rest=True,
        )
        snow.p["exposure"].value = SHUTTER
        rng = np.random.default_rng(28135)
        mist = c.texture3d(
            (64, 64, 64),
            4,
            rng.integers(0, 256, size=(64, 64, 64, 4), dtype="u1").tobytes(),
        )
        self.tex = {
            "plate": image(c, ROOT / "mockups" / VIEWS["B19"]),
            "land": texture(c, (1, 1), 4, "f1", bytes(4)),
            "snow": snow.tex,
            "hall": texture(c, SIZE),
            "puppet": texture(c, (cast_width, cast_width * 9 // 16)),
            "porters": texture(c, (elf_width, elf_width * 9 // 16)),
            "panorama": colour_texture(c, stars()),
            "lightsNorth": self.lights.colours,
            "alcove": image(c, ROOM),
            "mist": mist,
            "textile": colour_texture(c, curtains(True)),
            "oldFlight": texture(c, SIZE, 3, "f1"),
        }
        for unit, name in enumerate(self.tex):
            if name in p:
                p[name].value = unit
        p["station"].value = (0.0,) * 4
        p["passing"].value = 1
        p["size"].value = SIZE

    def weather(self, t):
        c, snow = self.ctx, self.snow
        snow.p["time"].value = t
        snow.p["extraTravel"].value = (
            float(remaining(0) - remaining(t)) - SPEED * t,
            float(pace(t)) - SPEED,
        )
        snow.p["lamplight"].value = 0.58 + 0.42 * soft(t, 12, 24)
        snow.p["amt"].value = soft(t, 5.26, 8.75) * (1.21 + 0.65 * soft(t, 26, 34))
        c.enable_only(gl.BLEND)
        c.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
        snow.color.use()
        snow.color.clear()
        snow.vao.render(mode=gl.TRIANGLE_STRIP, vertices=4, instances=snow.n)
        c.enable_only(0)

    def fires(self, n):
        camera = self.camera[n]
        roof = self.chimneys
        depth = (roof[:, :3] - camera[:, 3]) @ -camera[:, 2]
        points = np.zeros((12, 4), dtype="f4")
        points[: len(roof), :2] = project(roof[:, :3], camera)
        points[: len(roof), 2] = (
            1025.28 * roof[:, 3] / np.maximum(depth, 0.1) * (depth > 1)
        )
        points[: len(roof), 3] = 37.198 * np.arange(len(roof))
        self.view["flues"].write(points)

    def expose(self, n):
        p = self.view
        t = n / FPS
        self.seat.expose(self, index(n))
        p["time"].value = t + 56.756
        p["stopTime"].value = t
        self.lights.render(t)
        self.weather(t)
        num = min(STILL, max(FIRST, n))
        if num != self.last:
            load_exposure(self.tex["hall"], self.frames / "yard", num)
            self.fires(num)
            self.last = num
        if n < OVERLAP:
            if not self.flight:
                self.flight = arrive()
            self.tex["oldFlight"].write(self.flight[n])
        who = 0
        if self.porters and PORTERS[0] <= n < PORTERS[1]:
            who |= 1
            p["soles"].write(shadows(t, self.camera[num]))
            load_exposure(self.tex["porters"], self.porters, n)
        if self.cast and ENTRANCE <= n < LAST:
            who |= 2
            load_exposure(self.tex["puppet"], self.cast, n)
            actors(p, t)
        p["people"].value = who
        self.final.use()
        self.ctx.enable_only(0)
        for unit, tex in enumerate(self.tex.values()):
            tex.use(unit)
        self.quad.render(vertices=3)
        return self.final.read(components=3, alignment=1)
