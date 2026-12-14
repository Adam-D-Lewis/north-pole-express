"""A moonlit run above the water. Render a short 48 fps study on an EGL GPU.

Use the same environment and FFmpeg as the motion studies. No model download.
    python motion/source/window_seat.py --output motion/B8-quiet-window.mp4
    python motion/source/window_seat.py --view B12 --output motion/B12-passing-the-island.mp4
    python motion/source/window_seat.py --view B15 --output motion/B15-Pips-first-snowflake.mp4
    python motion/source/window_seat.py --view B17 --output motion/B17-the-little-hop.mp4
The cabin stays fixed. All passing objects have
world coordinates in metres. Camera space is right, up, forward into the view.
"""

import argparse
import math
import os
import shutil
import subprocess
import time
from pathlib import Path

import av
import moderngl as gl
import numpy as np
from bank import sphere, stick
from firs import Firs
from skerry import ORIGIN, Islet
from weather import Snow

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[1]
FPS, SECONDS, SHUTTER = 48, 8, 1 / 96
SPEED, ANGLE = 6.18, 1.445
VX, VZ = SPEED * math.sin(ANGLE), SPEED * math.cos(ANGLE)
VIEWS = {
    "B19": "B14-vertical-curtain.png",
    "B8": "B8-quiet-window.png",
    "B12": "B12-window-margin.png",
    "B13": "B13-matching-curtain.png",
    "B14": "B14-vertical-curtain.png",
    "B15": "B14-vertical-curtain.png",
    "B16": "B14-vertical-curtain.png",
    "B17": "B14-vertical-curtain.png",
}


def bank_depth(t, z):
    """Distance below the observer to the snow. The slope drops away at the inlet."""
    hummock = (
        0.28 * np.sin(3.8 * t + 0.8 * z)
        + 0.18 * np.sin(1.31 * z - 4.2 * t)
        + 0.12 * np.sin(0.8 * z + 8.2 * t)
    )
    clumps = 0.035 * np.sin(15.8 * t + 6 * z) + 0.055 * np.sin(11.1 * t - 3.5 * z)
    inlet = 2.7 * np.exp(-(((t - 2.53) / 1.55) ** 2)) + 1.95 * np.exp(
        -(((t - 8.34) / 1.37) ** 2)
    )
    rise = 1.0 * np.exp(-(((z - 20.4) / 5.5) ** 2)) + 0.48 * np.exp(
        -(((z - 14.5) / 2.6) ** 2)
    )
    return (
        z * 0.361
        + 0.15
        + inlet
        - rise
        + hummock
        + clumps
        + 0.038 * np.maximum(0.0, z - 24.0) ** 2
    )


def slope(seconds, open_water=False, journey=False):
    times = np.linspace(-4.5, 12.5, 875)
    step = times[1] - times[0]
    if seconds > SECONDS:
        times = np.r_[times, np.arange(12.5 + step, seconds + 4.5 + step, step)]
    t, z = np.meshgrid(times, np.linspace(9.5, 33.0, 229))
    depth = bank_depth(t, z)
    if open_water:
        depth += bay(t)
        if journey:
            u = np.clip((t - 21.3) / 4.1, 0.0, 1.0)
            depth -= bay(t) * u * u * (3.0 - 2.0 * u)
    xyz = np.stack((-VX * t, -depth, z + VZ * t), axis=-1)
    up = np.cross(np.gradient(xyz, axis=1), np.gradient(xyz, axis=0))
    up /= np.linalg.norm(up, axis=2, keepdims=True)
    k = np.arange(t.size).reshape(t.shape)[:-1, :-1].reshape(-1, 1)
    stride = t.shape[1]
    ix = k + np.array([0, 1, stride, 1, stride + 1, stride])
    return np.concatenate((xyz, up), axis=-1).astype("f4"), ix.astype("i4")


def bay(t):
    """Falling away from the treeline onto a stretch of open coast."""
    u = np.clip((t - 1.0) / 3.2, 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u) * (3.8 + 1.08 * np.sin(t * 1.57))


class Lakeside(Firs):
    """Every tree and twig is rooted in the same bank, with a slightly different viewing distance."""

    def plant(self):
        self.clusters = []
        for t, z, tip, radius, lean in [
            (-1.70, 20.8, -0.85, 1.83, -0.19),
            (-0.32, 25.7, 3.75, 1.09, 0.13),
            (0.11, 22.3, 1.76, 1.62, -0.08),
            (0.72, 24.2, 4.67, 1.02, 0.07),
            (5.11, 25.7, 3.21, 1.2, 0.015),
            (5.54, 20.5, -1.78, 2.29, 0.09),
            (6.38, 23.4, 1.92, 1.55, -0.08),
            (6.67, 27.5, 4.23, 1.1, 0.15),
            (10.23, 23.1, 1.82, 1.3, 0.11),
        ]:
            height = float(bank_depth(t, z)) - tip + 0.38
            self.conifer(t, z, tip, height, radius, lean, full=1.24, snow=0.86)
            self.save_group(t, z, 2.25 * radius)
        for t, z, h, r in [
            (0.75, 14.55, 1.9, 0.52),
            (1.13, 15.4, 1.53, 0.35),
            (3.96, 14.86, 2.94, 0.81),
            (4.41, 15.05, 2.24, 0.73),
            (6.68, 17.52, 1.77, 0.27),
            (7.16, 19.0, 2.25, 0.57),
        ]:
            tip = float(bank_depth(t, z)) - h + 0.18
            self.bush(t, z, tip, h, 0.83, 6, r, 0.77)
            self.save_group(t, z, 2.8)
        # Gentle irregular pillows of snow along the skyline of the bank.
        for _ in range(380):
            t, z = self.r.uniform(-3.5, 11.6), self.r.uniform(12.0, 25.0)
            radius = self.r.uniform(0.095, 0.68)
            p = np.array([-VX * t, -bank_depth(t, z) - 0.19 * radius, z + VZ * t])
            self.ball(
                p,
                (radius * 1.28, radius * self.r.uniform(0.46, 0.87), radius * 1.15),
                2,
            )
        self.save_group(4.0, 20.0, 100.0)

    def save_group(self, t, z, r):
        self.clusters.append((t, z, r, self.rods, self.spheres))
        self.rods, self.spheres = [], []


class OpenWater(Lakeside):
    def plant(self):
        self.clusters = []
        for t, z, tip, radius in [
            (-1.62, 25.0, 1.2, 1.38),
            (-0.63, 25.6, 3.62, 1.45),
            (0.04, 21.6, -0.4, 2.0),
            (0.68, 23.2, 2.09, 1.56),
            (1.39, 24.7, 4.42, 1.45),
            (1.96, 25.1, 5.04, 0.96),
        ]:
            h = float(bank_depth(t, z) + bay(t)) - tip + 0.35
            self.conifer(
                t, z, tip, h, radius, self.r.uniform(-0.11, 0.11), full=1.24, snow=0.86
            )
            self.save_group(t, z, radius * 2.25)
        for t, z, h in [(0.8, 16.0, 2.41), (1.1, 17.9, 2.4), (1.17, 15.0, 1.9)]:
            tip = float(bank_depth(t, z) + bay(t)) - h
            self.bush(t, z, tip, h + 0.23, 0.92, 7, 0.44, 0.85)
            self.save_group(t, z, 3.0)


QUAD = """#version 430 core
void main(){gl_Position=vec4(vec2((gl_VertexID&1)*4-1,(gl_VertexID>>1)*4-1),0.,1.);}
"""
AVERAGE = """#version 430 core
uniform sampler2D singleView;
uniform float weight;
out vec4 color;
void main(){color=texelFetch(singleView,ivec2(gl_FragCoord.xy),0)*weight;}
"""


class Window:
    def __init__(self, width, samples, view="B8"):
        self.passing = view != "B8"
        self.journey = view == "B19"
        pip = self.journey or view in ("B15", "B16", "B17")
        self.seconds = (
            30 if self.journey else 15 if pip else 12 if self.passing else SECONDS
        )
        self.w, self.h = width, width * 9 // 16
        size = (self.w, self.h)
        c = self.ctx = gl.create_standalone_context(
            require=430, backend="egl", libegl="libEGL.so.1", libgl="libGL.so.1"
        )
        print(c.info["GL_RENDERER"], size, samples, "samples", flush=True)
        self.samples = samples
        self.terrain = c.program(
            vertex_shader=(SOURCE / "lakeside.vert").read_text(),
            fragment_shader=(SOURCE / "lakeside.frag").read_text(),
        )
        p = self.terrain
        p["motion"].value = (VX, 0.0, -VZ)
        p["size"].value = size
        p["sunMap"].value = 3
        self.items = []
        self.snow = Snow(
            *size,
            "B2",
            seed=8631,
            density=1.06,
            amt=1.39,
            angle=math.pi / 2 - ANGLE,
            train=SPEED,
            window=False,
            existing=c,
            near=5.1,
            stretch=self.journey,
        )
        self.snow.p["exposure"].value = SHUTTER

        def buffer_pair(geo):
            return tuple(c.buffer(x.tobytes()) for x in geo)

        self.base, self.base_ix = buffer_pair(slope(self.seconds, pip, self.journey))
        base = c.vertex_array(
            p, [(self.base, "3f 3f", "mesh", "norm")], index_buffer=self.base_ix
        )
        self.items.append((2, base, 1, 0.0, 0.0, 200.0))
        shapes = [buffer_pair(stick(6)), buffer_pair(sphere(7, 5))]
        grove = (OpenWater if pip else Lakeside)(
            "B2", seed=70041, train=SPEED, direction=1, angle=ANGLE
        )
        if self.journey:
            # Snowy headland at the far end of the bay.
            for at, z, top, r in [
                (26.8, 27, 5.4, 1.2),
                (27.38, 25, 3.5, 1.25),
                (27.85, 26, 4.7, 1.6),
                (28.9, 23, 1.15, 1.6),
                (29.59, 25, 2.3, 1.5),
                (30.13, 26, 0.12, 1.9),
                (30.8, 23, 3.3, 1.28),
                (31.4, 22, 2.5, 1.42),
            ]:
                h = float(bank_depth(at, z)) - top + 0.5
                grove.conifer(at, z, top, h, r, grove.r.uniform(-0.16, 0.16), full=1.17)
                grove.save_group(at, z, r * 2.4)
        isle = Islet("B2", seed=17123, train=SPEED, direction=1, angle=ANGLE)
        center, scale = ORIGIN, 1.0
        if self.passing:
            center, scale = np.array([26.0 if pip else -10.0, ORIGIN[1], 90.0]), 0.63
            if self.journey:
                center, scale = np.array([-14.0, ORIGIN[1], 76.0]), 0.98
            isle.place(center, scale)
        grove.clusters.append((4.0, center[2], 100.0, isle.rods, isle.spheres))
        p["islandOrigin"].value = tuple(center)
        p["islandScale"].value = scale
        p["waterY"].value = float(ORIGIN[1])
        for t, z, r, sticks, balls in grove.clusters:
            for mode, instances in enumerate([sticks, balls]):
                if not len(instances):
                    continue
                obj, ix = shapes[mode]
                offsets = c.buffer(np.array(instances, "f4").tobytes())
                draw = c.vertex_array(
                    p,
                    [
                        (obj, "3f 3f", "mesh", "norm"),
                        (offsets, "3f 3f 4f /i", "root", "tip", "params"),
                    ],
                    index_buffer=ix,
                )
                self.items.append((mode, draw, len(instances), t, z, r))
        self.shadow = c.depth_texture((4096, 3072))
        self.shadow.repeat_x = self.shadow.repeat_y = False
        self.shadow.compare_func = "<="
        self.shadows = c.framebuffer(depth_attachment=self.shadow)
        self.shadows.use()
        c.enable_only(gl.DEPTH_TEST)
        self.shadows.clear(depth=1.0)
        p["fromSun"].value = 1
        self.draw(0.0, True)
        p["fromSun"].value = 0
        self.shadow.use(3)
        self.mirror = c.texture(size, 4, dtype="f1")
        self.reflected = c.framebuffer(
            [self.mirror], depth_attachment=c.depth_renderbuffer(size)
        )
        self.layer = c.texture(size, 4, dtype="f1")
        self.frame = c.framebuffer(
            [self.layer], depth_attachment=c.depth_renderbuffer(size)
        )
        self.exposure = c.texture(size, 4, dtype="f2")
        self.accumulator = c.framebuffer([self.exposure])
        self.island = c.texture(size, 4, dtype="f2")
        self.midground = c.framebuffer([self.island])
        ap = c.program(vertex_shader=QUAD, fragment_shader=AVERAGE)
        ap["singleView"].value = 0
        self.average = ap
        self.add = c.vertex_array(ap, [])
        with av.open(str(ROOT / "mockups" / VIEWS[view])) as data:
            artwork = next(data.decode(video=0))
            self.matte = c.texture(
                (artwork.width, artwork.height),
                3,
                artwork.to_ndarray(format="rgb24").tobytes(),
                alignment=1,
            )
        self.matte.repeat_x = self.matte.repeat_y = False
        self.matte.build_mipmaps()
        self.matte.filter = gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR
        self.relief = c.texture(size, 4, dtype="f1")
        self.landscape = c.framebuffer([self.relief])
        self.landscape.clear(0, 0, 0, 0)
        if self.passing:
            self.shore = c.program(
                vertex_shader=(SOURCE / "shoreline.vert").read_text(),
                fragment_shader=(SOURCE / "shoreline.frag").read_text(),
            )
            self.shore["ride"].value = (VX, -VZ)
            self.shore["plate"].value = 0
            self.shore["grid"].value = (400, 128)
            self.backdrop = c.vertex_array(self.shore, [])
        view_shader = (
            (SOURCE / "fjord.frag")
            .read_text()
            .replace('#include "cocoa.glsl"', (SOURCE / "cocoa.glsl").read_text())
        )
        if self.journey:
            view_shader = view_shader.replace(
                "#version 430 core", "#version 430 core\n#define B19"
            )
        self.view = c.program(vertex_shader=QUAD, fragment_shader=view_shader)
        for slot, u in enumerate(
            ["plate", "land", "snow", "reflection", "isle", "relief"]
        ):
            self.view[u].value = slot
        self.view["passing"].value = int(self.passing)
        self.view["chimney"].value = tuple(
            center + scale * np.array([-1.0, 7.38, -0.6])
        )
        self.view["lamps"].write(np.array(isle.bulbs, "f4").tobytes())
        self.view["size"].value = size
        self.view["ride"].value = (VX, -VZ)
        self.quad = c.vertex_array(self.view, [])
        self.final = c.simple_framebuffer(size, 4, dtype="f1")
        self.frost = None
        if pip:
            from snowfall import Frost

            self.frost = Frost(c, size, "B17" if self.journey else view)
            if self.journey:
                from skybound import Skybound

                self.frost = Skybound(self.frost, self.view)

    def draw(self, t, all_groups=False, mid=False):
        for mode, batch, count, when, z, pad in self.items:
            if mid != (z > 65):
                continue
            if (
                not all_groups
                and abs((t - when) * VX) > 0.64 * (z - (t - when) * VZ) + pad
            ):
                continue
            self.terrain["shape"].value = mode
            batch.render(instances=count)

    def render(self, n):
        t = n / FPS
        c = self.ctx
        self.accumulator.clear(0, 0, 0, 0)
        self.midground.clear(0, 0, 0, 0)
        self.shadow.use(3)
        self.reflected.use()
        self.reflected.clear(0, 0, 0, 0, depth=1.0)
        c.enable_only(gl.DEPTH_TEST)
        p = self.terrain
        p["time"].value = t
        p["mirrored"].value = 1
        p["lens"].value = (0.0, 0.0)
        p["jitter"].value = (0.0, 0.0)
        self.draw(t, mid=True)
        p["mirrored"].value = 0
        self.integrate(t, self.accumulator, self.samples, False)
        self.integrate(t, self.midground, min(self.samples, 16), True)
        self.snow.p["time"].value = t
        c.enable_only(gl.BLEND)
        c.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
        self.snow.color.use()
        self.snow.color.clear(0, 0, 0, 0)
        self.snow.vao.render(mode=gl.TRIANGLE_STRIP, vertices=4, instances=self.snow.n)
        c.enable_only(0)
        self.matte.use(0)
        if self.passing:
            self.landscape.use()
            self.landscape.clear(0, 0, 0, 0)
            self.shore["time"].value = t
            self.backdrop.render(vertices=6 * 400 * 128)
        self.final.use()
        self.view["time"].value = t
        self.exposure.use(1)
        self.snow.tex.use(2)
        self.mirror.use(3)
        self.island.use(4)
        self.relief.use(5)
        if self.journey:
            self.frost.sky(t)
        self.quad.render(vertices=3)
        if self.frost:
            return self.frost.render(n, self.final)
        return self.final.read(components=3, alignment=1)

    def integrate(self, t, framebuffer, count, mid):
        c = self.ctx
        self.average["weight"].value = 1.0 / count
        for j in range(count):
            moment = t + SHUTTER * ((j + 0.5) / count - 0.5)
            angle = j * 2.399963
            r = math.sqrt((0.168 + 0.75487766 * j) % 1)
            p = self.terrain
            p["time"].value = moment
            p["lens"].value = (r * math.cos(angle), r * math.sin(angle))
            p["jitter"].value = (
                (0.31 + 0.56984 * j) % 1 - 0.5,
                (0.143 + 0.819172 * j) % 1 - 0.5,
            )
            self.frame.use()
            self.frame.clear(0, 0, 0, 0, depth=1.0)
            c.enable_only(gl.DEPTH_TEST)
            self.draw(moment, mid=mid)
            framebuffer.use()
            c.enable_only(gl.BLEND)
            c.blend_func = gl.ONE, gl.ONE
            self.layer.use(0)
            self.add.render(vertices=3)


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--output", type=Path, required=True)
    a.add_argument("--view", choices=VIEWS, default="B8")
    a.add_argument("--width", type=int, default=1280)
    a.add_argument("--samples", type=int, default=56)
    a.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    a.add_argument(
        "--inspect",
        nargs="+",
        type=float,
        help="Render only these times to a scratch video",
    )
    args = a.parse_args()
    dst = args.output.resolve()
    if dst.exists():
        raise FileExistsError(dst)
    ff = shutil.which(args.ffmpeg)
    if not ff:
        raise FileNotFoundError(args.ffmpeg)
    dst.parent.mkdir(exist_ok=True, parents=True)
    start = time.monotonic()
    shot = Window(args.width, args.samples, args.view)
    indices = (
        [round(t * FPS) for t in args.inspect]
        if args.inspect
        else range(shot.seconds * FPS)
    )
    cmd = [
        ff,
        "-v",
        "error",
        "-nostdin",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-video_size",
        f"{shot.w}x{shot.h}",
        "-framerate",
        str(FPS),
        "-i",
        "-",
    ]
    if not args.inspect and args.view == "B19":
        from skybound import soundtrack

        track = dst.with_suffix(".mix.wav")
        if track.exists():
            raise FileExistsError(track)
        soundtrack(track, ff)
        cmd += [
            "-i",
            str(track),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
        ]
    elif not args.inspect:
        cmd += [
            "-ss",
            "28",
            "-t",
            str(shot.seconds),
            "-i",
            str(ROOT / "sound/travel.mp3"),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:a",
            "aac",
            "-b:a",
            "224k",
            "-af",
            f"afade=t=in:st=0:d=0.2,afade=t=out:st={shot.seconds - 0.35}:d=0.35",
        ]
    tmp = dst.with_suffix(".part.mp4")
    print("Ready", round(time.monotonic() - start, 2), flush=True)
    cmd += [
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p,setsar=1",
        "-colorspace",
        "bt709",
        "-color_trc",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_range",
        "tv",
        "-c:v",
        "libx264",
        "-crf",
        "13",
        "-profile:v",
        "high",
        "-preset",
        "medium",
        "-g",
        "96",
        "-movflags",
        "+faststart",
        "-metadata",
        "title=North Pole Express | "
        + (
            "Skybound"
            if args.view == "B19"
            else "The little hop"
            if args.view == "B17"
            else "Pip's first snowflake"
            if shot.frost
            else "The window seat"
        ),
        "-metadata",
        "comment=Train recording by Ural-66 (CC0).",
        str(tmp),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as child:
        try:
            for i, n in enumerate(indices):
                child.stdin.write(shot.render(n))
                if i % 24 == 0:
                    print(
                        i + 1,
                        "/",
                        len(indices),
                        round(time.monotonic() - start, 2),
                        "s",
                        flush=True,
                    )
        finally:
            child.stdin.close()
        if child.wait():
            raise RuntimeError("FFmpeg encode failed")
    tmp.replace(dst)
    if not args.inspect and args.view == "B19":
        track.unlink()
    print(dst, round(time.monotonic() - start, 2), "s", flush=True)


if __name__ == "__main__":
    main()
