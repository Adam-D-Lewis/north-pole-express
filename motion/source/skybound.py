"""B19. A crystal from the nuzzle flies up into the northern lights."""

import math
import subprocess
from pathlib import Path

import av
import moderngl as gl
import numpy as np
from frost_calf import skeleton
from icework import ease

ROOT = Path(__file__).resolve().parents[2]
CONTACT = skeleton(14.09)["nose"]


class Skybound:
    def __init__(self, frost, view):
        self.frost = frost
        c = frost.ctx
        self.sky_light = c.texture((1280, 720), 3)
        self.sky_light.repeat_x = self.sky_light.repeat_y = False
        self.sky_light.build_mipmaps()
        view["spirit"].value = 6
        with av.open(str(ROOT / "motion/B18/prime.mp4")) as f:
            self.frames = [
                im.to_ndarray(format="rgb24").tobytes()
                for im in f.decode(video=0)
                if im.pts * im.time_base < 3.5
            ]
        self.last = -1
        self.sparks = Comets(c, frost.size)

    def sky(self, t):
        i = round(30 * (0.79 + 2.1 * ease(22.14, 28.27, t)))
        if i != self.last:
            self.sky_light.write(self.frames[i])
            self.sky_light.build_mipmaps()
            self.last = i
        self.sky_light.use(6)

    def render(self, n, frame):
        t = n / 48
        a = t - 6.0
        if 1 <= a < 17.1:
            self.frost.program["thaw"].value = max(0.0, a - 14.34)
            self.frost.render(min(round(a * 48), 718), frame)
            frame = self.frost.composite
        if 20 < t < 28.7:
            self.sparks.draw(t, frame)
        return frame.read(components=3, alignment=1)


class Comets:
    def __init__(self, c, size):
        self.c = c
        p = c.program(
            vertex_shader="""#version 430
            in vec4 pt;
            in vec4 pigment;
            out vec2 uv;
            out vec4 tint;
            void main(){
             uv=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
             tint=pigment;
             gl_Position=vec4((pt.xy+pt.zw*uv)/vec2(640.,360.)-1.,0.,1.);
            }""",
            fragment_shader="""#version 430
            in vec2 uv;
            in vec4 tint;
            out vec4 outColor;
            void main(){
             float d=dot(uv,uv);
             float star=exp(-abs(uv.x*uv.y)*180.-d*4.);
             float point=.23*exp(-d*5.)+.65*exp(-d*83.);
             outColor=vec4(tint.rgb*(point+star*tint.a),0.);
            }""",
        )
        self.buf = c.buffer(reserve=4096 * 32)
        self.vao = c.vertex_array(p, [(self.buf, "4f 4f /i", "pt", "pigment")])
        rng = np.random.default_rng(25019)
        self.lives = rng.uniform(0.45, 1.98, 1200)
        self.born = rng.uniform(20.1, 26.95, 1200)
        self.speed = rng.normal(0, 1, (1200, 2))
        self.radius = rng.uniform(2.2, 7.4, 1200)
        self.phi = rng.uniform(0, 6.28, 1200)
        self.trail = self.path(self.born)
        # Silver filings lift off the ice at the contact, from the head and hat.
        self.dust = rng.normal(0, 1, (520, 2)) * [49, 64] + np.where(
            rng.random((520, 1)) < 0.51, [376, 453], [613, 465]
        )
        self.rise = rng.uniform(20.5, 21.58, 520)
        self.bias = rng.uniform(-1, 1, 520)

    def path(self, t):
        u = np.clip((t - 20.1) / 3.58, 0, 1)
        x = CONTACT[0] + 294 * u + 74 * np.sin(2 * np.pi * u) * np.sin(np.pi * u)
        y = CONTACT[1] - 321 * u - 56 * np.sin(2 * np.pi * u) * np.sin(np.pi * u)
        v = np.clip((t - 24.27) / 2.13, 0, 1)
        v = v * v * (3 - 2 * v)
        return np.column_stack((x - 398 * v, y - 38 * np.sin(np.pi * v)))

    def draw(self, t, frame):
        c = self.c
        age = (t - self.born) / self.lives
        m = (age > 0) & (age < 1)
        u = age[m]
        xy = self.trail[m] + (u[:, None] ** 0.8) * self.speed[m] * [25, 29]
        xy[:, 1] += 44 * u**2
        r = self.radius[m]
        f = 1.32 * (1.0 - u) ** 1.22 * (0.65 + 0.35 * np.cos(13 * t + self.phi[m]))
        f *= np.where(self.born[m] > 23.5, 0.56, 1.0)
        rgb = f[:, None] * [0.74, 0.91, 1.0]
        a = np.column_stack((xy, r, r, rgb, (r > 6.8) * 0.8))
        intensity = ease(20.05, 20.31, t) * (1 - ease(23.11, 23.79, t))
        if intensity:
            x, y = self.path(np.array([t]))[0]
            a = np.vstack(
                (
                    a,
                    [x, y, 22, 27, intensity, intensity * 0.88, intensity * 0.61, 1.0],
                    [
                        x,
                        y,
                        62,
                        62,
                        0.49 * intensity,
                        0.69 * intensity,
                        0.87 * intensity,
                        0.0,
                    ],
                )
            )
        v = (t - self.rise) / 1.47
        visible = (v > 0) & (v < 1)
        if visible.any():
            w = v[visible, None]
            drift = self.bias[visible]
            pos = self.dust[visible] * (1 - w * w) + w * w * self.path(
                np.array([t - 0.18])
            )
            pos[:, 1] -= 106 * np.sin(np.pi * w[:, 0])
            pos[:, 0] += 39 * np.sin(7 * w[:, 0] + drift * 3)
            power = np.sin(np.pi * w) * (0.17 + 0.76 * drift[:, None] ** 2)
            rad = 2.1 + drift**2 * 4
            a = np.vstack(
                (
                    a,
                    np.column_stack(
                        (pos, rad, rad, power * [0.83, 0.94, 1.0], drift**4)
                    ),
                )
            )
        if not len(a):
            return
        self.buf.write(a.astype("f4").tobytes())
        frame.use()
        c.enable_only(gl.BLEND)
        c.blend_func = gl.ONE, gl.ONE
        self.vao.render(mode=gl.TRIANGLE_STRIP, vertices=4, instances=len(a))


def soundtrack(path, ff):
    """Stereo carriage, struck glass, dry crystals and a breath of wind."""
    import soundfile as sf
    from scipy.signal import butter, sosfilt

    rate = 48000
    rng = np.random.default_rng(192512)
    raw = subprocess.check_output(
        [
            str(ff),
            "-v",
            "error",
            "-i",
            str(ROOT / "sound/travel.mp3"),
            "-ss",
            "13",
            "-t",
            "30",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-f",
            "f32le",
            "-",
        ]
    )
    bed = np.frombuffer(raw, "<f4").reshape(-1, 2).astype(float)
    assert len(bed) == 30 * rate
    detail = np.zeros_like(bed)

    def put(at, wave, pan):
        i = round(at * rate)
        angle = (np.clip(pan, -1, 1) + 1) * np.pi / 4
        detail[i : i + len(wave), 0] += wave * np.cos(angle)
        detail[i : i + len(wave), 1] += wave * np.sin(angle)

    def air(at, seconds, low, high, vol, start, end):
        t = np.arange(round(seconds * rate)) / rate
        wind = sosfilt(
            butter(3, [low, high], btype="bandpass", fs=rate, output="sos"),
            rng.normal(size=len(t)),
        )
        wind *= vol / np.std(wind) * np.sin(np.pi * t / seconds) ** 1.65
        put(at, wind, start + (end - start) * t / seconds)

    def glass(at, hz, vol, pan, life):
        t = np.arange(int(rate * 5 * life)) / rate
        wave = sum(
            gain * np.sin(2 * np.pi * hz * mul * t) * np.exp(-decay * t / life)
            for mul, gain, decay in [
                (1, 0.77, 1),
                (1.002, 0.21, 1.4),
                (2.67, 0.23, 2.3),
                (4.18, 0.088, 3.1),
            ]
        )
        put(at, wave * vol * (1 - np.exp(-1500 * t)), pan)

    def tap(at, pan, vol, base):
        glass(at, base, vol, pan, 0.048)
        glass(at, base * 2.77, 0.47 * vol, pan, 0.075)
        air(at, 0.018, 310, 3440, 0.29 * vol, pan, pan)

    # Soft woodwork and a momentary rattle over two track joints.
    for when, side in [(3.27, -0.65), (27.83, 0.68)]:
        for dt, loud in [(0, 0.043), (0.126, 0.023)]:
            tap(when + dt, side, loud, 97)
            tap(when + dt + 0.021, side, loud * 0.18, 571)
    tap(6.58, -0.41, 0.048, 458)
    tap(6.89, -0.39, 0.031, 476)
    for at, span, pan, to in [
        (7.12, 2.66, -0.5, -0.39),
        (11.95, 3.12, -0.27, 0.16),
        (15, 2.09, 0.15, 0.21),
        (20.23, 3.55, -0.24, 0.33),
    ]:
        air(at, span, 1480, 5100, 0.0025, pan, to)
        for _ in range(50):
            u = rng.uniform()
            glass(
                at + u * span,
                rng.uniform(1480, 4220),
                rng.uniform(0.0008, 0.006) * math.sin(u * math.pi),
                pan + (to - pan) * u + rng.normal(0, 0.06),
                rng.uniform(0.009, 0.044),
            )
    # Ice release, hoof testing the surface, push-off and staggered touchdown.
    glass(12.04, 1318.51, 0.019, -0.24, 0.31)
    glass(15.03, 987.77, 0.016, 0.15, 0.44)
    for at, pan, hz, vol in [
        (18.25, 0.10, 804, 0.018),
        (18.85, 0.21, 532, 0.014),
        (19.25, -0.04, 592, 0.025),
        (19.53, 0.09, 488, 0.017),
    ]:
        tap(at, pan, vol, hz)
    glass(20.09, 659.26, 0.028, -0.20, 0.61)
    glass(20.135, 1975.53, 0.008, -0.18, 0.49)
    air(20.22, 4.38, 430, 1910, 0.0036, -0.26, 0.29)
    air(23.9, 3.95, 530, 2430, 0.0031, 0.38, -0.47)
    for i in range(33):
        u = rng.uniform()
        glass(
            23.2 + u * 3.85,
            rng.choice([987.77, 1318.51, 1975.53, 2637.02]) * rng.uniform(0.994, 1.006),
            rng.uniform(0.001, 0.004),
            0.4 - 0.88 * u,
            0.1 + rng.uniform(0, 0.1),
        )
    # Short reflections from timber and a quieter opposite wall.
    out = detail.copy()
    for ms, vol in [(12, 0.16), (29, 0.1), (48, 0.094), (76, 0.053), (118, 0.037)]:
        delay = ms * 48
        out[delay:] += detail[:-delay, ::-1] * vol
    time = np.arange(len(bed)) / rate
    mix = bed * (0.95 - 0.075 * np.exp(-(((time - 20) / 3) ** 2)))[:, None] + out
    mix *= (
        np.sin(np.pi / 2 * np.clip(np.minimum(time / 0.48, (30 - time) / 1.1), 0, 1))[
            :, None
        ]
        ** 2
    )
    assert np.max(np.abs(mix)) < 0.95
    sf.write(path, mix, rate, subtype="PCM_24")
