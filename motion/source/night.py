"""Light on both sides of a moving train window.

The lens sees the original Mo i Rana sky toward the east, and a second
sector of the same wool sky toward the north. The virtual compartment is
a Cycles render. Its folded paper lamps move separately, in three dimensions.
"""

from functools import lru_cache
from math import cos, pi, sin, tan

import av
import moderngl as gl
import numpy as np
from moonrise import FOCAL, SKY, colour_texture
from rails import MOON, ODOMETER, PASSAGE, leg_at
from window_seat import SHUTTER, SOURCE, SPEED

ROOM = SOURCE / "sets/compartment.png"
HORIZON = 300.24
# Handle to bowl. Make room on the far pane for the lamps to meet.
PLOUGH = np.array(
    [
        [583, 253],
        [612, 220],
        [658, 219],
        [699, 242],
        [719, 296],
        [800, 294],
        [831, 236],
    ],
    float,
)
SUSPENDED = np.array(
    [
        [145, 231, 3.46, 24.0],
        [265, 196, 3.38, 26.0],
        [364, 263, 3.42, 20.0],
        [610, 213, 3.51, 22.0],
        [733, 265, 3.55, 31.0],
        [843, 196, 3.62, 22.0],
        [1168, 238, 3.77, 29.0],
    ],
    float,
)
# Once we reach the other side the same pattern is sewn into the night sky.
EXIT = 350.0
CONSTELLATION = (PLOUGH - [708, 248]) * 1.17 + [562, 86]


def celestial(xy, bearing):
    x = xy[:, 0] - 640.0
    lon = bearing + np.arctan(x / FOCAL)
    h = HORIZON + (xy[:, 1] - HORIZON) / np.hypot(1, x / FOCAL)
    return lon, h


@lru_cache(None)
def stars():
    """A cylindrical sky in the pilot's fibre, cloud and star materials."""
    rng = np.random.default_rng(138071)
    w, h = 4608, 416
    x = np.arange(w, dtype="f4")[None, :]
    y = np.arange(h, dtype="f4")[:, None]
    v = y / h * 352 - 12
    wool = SKY["fleecy"](rng, x, y, 1.18)
    field = SKY["field"]
    ink = field(rng, h, w, 52, 14) + 0.52 * field(rng, h, w, 8, 3)
    height = v + ink * 2.34 + 2.97 * wool
    base = SKY["grad"](
        height,
        [
            (-5, (0.006, 0.014, 0.058)),
            (66, (0.012, 0.026, 0.104)),
            (151, (0.029, 0.059, 0.18)),
            (209, (0.111, 0.101, 0.25)),
            (266, (0.298, 0.177, 0.30)),
            (329, (0.621, 0.274, 0.185)),
        ],
    )
    base *= np.maximum(0.58, 1.0 + 0.083 * wool + 0.041 * ink)[:, :, None]
    # A few combed wisps, each at a different height and angle.
    fine = field(rng, h, w, 69, 8) + field(rng, h, w, 9, 4) * 0.52
    for X, Y, angle, span, depth, strength in [
        (1040, 188, -0.037, 339, 13, 0.125),
        (1940, 104, 0.078, 351, 7, 0.079),
        (2320, 129, -0.112, 345, 9, 0.134),
        (1680, 194, 0.032, 495, 18, 0.088),
        (1450, 64, -0.043, 283, 5, 0.054),
        (940, 82, 0.061, 355, 6, 0.044),
    ]:
        line = (
            v
            - Y
            - (x - X) * angle
            + 3.4 * np.sin(0.021 * x)
            + 3.6 * fine
            + 2.11 * wool
            + ink * 1.4
        )
        streak = np.exp(-(((x - X) / span) ** 2) - (line / depth) ** 2)
        streak *= strength * np.maximum(0.0, 0.92 + 0.28 * fine + 0.16 * wool)
        base += streak[:, :, None] * np.array([0.443, 0.43, 0.54], dtype="f4")
    az, alt = celestial(CONSTELLATION, leg_at(EXIT).sky(EXIT))
    motif = np.stack(((az + 1.35) * w / 3.8, (alt + 12) * h / 352), axis=1)
    flare = SKY["flare"]
    for i in range(574):
        u, v = rng.uniform(0.0, w), rng.uniform(12, h * 0.71)
        if np.min(np.linalg.norm(motif - [u, v], axis=1)) < 26.0:
            continue
        r = rng.uniform(0.76, 1.5) if i < 37 else rng.uniform(0.36, 0.85)
        energy = rng.uniform(0.32, 1.46) * r**1.31 * (1.0 - 0.67 * v / (h * 0.81))
        flare(base, u, v, r, energy, (1.0, 0.844, 0.739))
    for j, (u, v) in enumerate(motif):
        flare(base, u, v, 1.77 if j in (0, 3, 6) else 1.55, 2.64, (1.0, 0.698, 0.321))
    return base


PAPER_VERT = """#version 430 core
in vec3 point;
in vec4 ink;
in vec2 fold;
out vec4 col;
out vec2 uv;
void main(){
    float z=point.z;
    vec2 center=vec2(0.,-.166);
    gl_Position=vec4(center*z+point.xy*vec2(1.602,-2.848),z-1.,z);
    col=ink;
    uv=fold;
}
"""
PAPER_FRAG = """#version 430 core
in vec4 col;
in vec2 uv;
out vec4 color;
void main(){
    vec3 light=col.rgb;
    if (uv.x>-.5){
        float heat=exp(-5.*uv.x*uv.x);
        float holes=1.-smoothstep(.043,.084,length(vec2(fract(uv.x*4.62)-.5,uv.y*1.21)));
        float edge=1.-smoothstep(.01,.115,abs(uv.y));
        light+=vec3(1.,.72,.34)*(.62*heat+.36*holes+.151*edge);
        light*=1.-.24*smoothstep(.81,1.,uv.x);
    }
    color=vec4(light,col.a);
}
"""


def flight(t):
    """Let the outside ornaments trail the inner ones as they draw together."""
    smooth = PASSAGE["smooth"]
    left = np.arange(7) * 0.407
    release = smooth(t, 314.0 + left, 316.0 + left)
    delay = np.array([0.72, 0.36, 0.0, 0.19, 0.28, 0.41, 0.77])
    fly = smooth(t, 316.6 + delay, 327.3 + delay * 0.74)
    ascend = smooth(t, 333.0 + 0.31 * left, 341.0 + 0.36 * left)
    where = SUSPENDED[:, :2] + (PLOUGH - SUSPENDED[:, :2]) * fly[:, None]
    j = np.arange(7, dtype=float)
    arc = 4 * fly * (1 - fly)
    where[:, 0] += (1.04 + 1.39 * release) * np.sin(
        0.95 * t + 0.51 * j
    ) + arc * 21 * np.cos(0.29 * j + t * 0.57)
    where[:, 1] += (0.3 + 1.61 * release) * np.sin(1.11 * t + j) - ascend * 162
    where[:, 1] += arc * (59.0 + 25 * np.sin(1.08 * j + t * 0.58))
    z = SUSPENDED[:, 2] - 0.24 * fly - arc * (0.64 + 0.32 * np.cos(t * 0.59 + 2 * j))
    size = SUSPENDED[:, 3] * (1.0 - 0.331 * fly)
    return where, z, size, release, arc


def paper(t):
    """Seven pleated paper lights viewed in the reflection, then untethered."""
    where, z, size, release, arc = flight(t)
    # Distinct front and back pyramids, with each valley a crease.
    n = np.arange(16)
    a = n * pi / 8 + pi / 2
    reach = np.where(n % 2, 0.401, 1.0)
    rim = np.stack(
        [reach * np.cos(a), reach * np.sin(a), np.where(n % 2, 0.099, 0.0)], -1
    )
    p = np.stack(
        (np.tile([0, 0, 0.38], (16, 1)), rim, np.roll(rim, -1, axis=0)), axis=1
    )
    rows = []
    for k in range(7):
        if t > 341:
            break
        x, y = where[k]
        sway = 0.211 * sin(t * 0.67 + k * 2.1)
        yaw = sway + 0.19 + 0.973 * arc[k] * sin(1.3 * t + k)
        twist = 0.04 * sin(1.18 * t + 2.18 * k) + release[k] * (
            0.69 * k + 0.271 * (t - 315.3 - 0.407 * k)
        )
        u, v = cos(yaw), sin(yaw)
        c, s = cos(twist), sin(twist)
        rot = np.array([[c * u, -s * u, v], [s, c, 0], [-c * v, s * v, u]])
        center = np.array([(x - 640) / FOCAL, (HORIZON - y) / FOCAL, 1]) * z[k]
        r = size[k] * SUSPENDED[k, 2] / FOCAL
        if release[k] < 1.0:
            a1 = center + np.array([0, r, 0])
            b = center + [
                0.0,
                r + (y - 94 - size[k]) * z[k] / FOCAL * (1.0 - release[k]),
                0.0,
            ]
            dx = np.array([0.0014, 0, 0])
            for pt in (a1 - dx, b + dx, b - dx, a1 - dx, a1 + dx, b + dx):
                rows.append((*pt, 0.696, 0.44, 0.171, 1.0, -2.0, -2.0))
        for side in (1, -1):
            xyz = (p * np.array([1.0, 1.0, side])) @ rot.T
            for i, tr in enumerate(xyz):
                face = np.cross(tr[1] - tr[0], tr[2] - tr[0]) * side
                face /= np.linalg.norm(face)
                intensity = 0.74 + 0.38 * np.dot(face, [-0.72, 0.62, 0.24])
                tint = np.array([1.7, 0.902, 0.272]) * intensity
                if i % 2:
                    tint *= np.array([0.797, 0.602, 0.412])
                falloff = (1, 0.42, 0.0) if i % 2 else (1, 0.0, 0.42)
                for corner, pt in enumerate(tr * r + center):
                    u = 0.0 if not corner else (1.0 - falloff[corner])
                    rows.append(
                        (*pt, *tint, 1.0, u, float(falloff[corner] if corner else 0.0))
                    )
    return np.array(rows, dtype="f4")


def limits(t, spans, odometer=ODOMETER):
    """Entry and exit distances in metres. Fade early reflections over 13 m."""
    a, b = min(spans, key=lambda pair: max(pair[0] - t, t - pair[1]))
    dist = odometer(np.array([a, b])) - odometer(t)
    begin, end = dist
    k = PASSAGE["smooth"](begin, 13.0, -0.8) * PASSAGE["smooth"](end, -13.0, 0.8)
    return np.array([begin, end, k])


class Travel:
    def __init__(self, leg):
        self.leg = leg
        self.tunnels = getattr(leg, "tunnels", PASSAGE["TUNNELS"])

    def covered(self, panel):
        return panel[0] < -4.8 and panel[1] > 7.1

    def install(self, ride):
        view = ride.view
        c = ride.ctx
        for p in (ride.evening.hills, ride.evening.wood):
            p["ride"].value = (0, 0)
        self.sky = colour_texture(c, stars())
        with av.open(str(ROOM)) as f:
            pic = next(f.decode(video=0)).to_ndarray(format="rgb24")
        self.room = c.texture(pic.shape[1::-1], 3, pic.tobytes())
        self.room.repeat_x = self.room.repeat_y = False
        self.room.build_mipmaps()
        self.stage = c.program(vertex_shader=PAPER_VERT, fragment_shader=PAPER_FRAG)
        self.lanterns = c.texture((2560, 1440), 4, dtype="f2")
        self.lanterns.repeat_x = self.lanterns.repeat_y = False
        self.rack = c.framebuffer(
            [self.lanterns], depth_attachment=c.depth_renderbuffer(self.lanterns.size)
        )
        self.data = c.buffer(reserve=40960, dynamic=True)
        self.pleats = c.vertex_array(
            self.stage, [(self.data, "3f 4f 2f", "point", "ink", "fold")]
        )
        view["canopy"].value = 16
        view["compartment"].value = 17
        view["ornaments"].value = 18
        self.subframe = SHUTTER * ((np.arange(ride.samples) + 0.5) / ride.samples - 0.5)
        self.clear = False

    def prepare(self, ride, t):
        v = ride.view
        direction = self.leg.sky(t)
        v["bearing"].value = direction
        delta = MOON - direction
        v["moonPosition"].value = (
            640 + FOCAL * tan(max(-1.32, min(1.32, delta))),
            112.0,
        )
        odometer = self.leg.odometer
        self.snow_time = float(ODOMETER(t)) / SPEED
        v["metres"].value = float(odometer(t))
        v["speed"].value = float(odometer(t, nu=1))
        panel = limits(t, self.tunnels, odometer)
        shelter = limits(t, PASSAGE["GALLERIES"], odometer)
        v["portal"].value = panel.tolist()
        v["arcade"].value = shelter.tolist()
        if panel[2] > 0 or shelter[2] > 0 or not self.clear:
            self.rack.use()
            self.rack.clear(depth=1.0)
            self.clear = True
            if t < 341 and (panel[2] > 0 or shelter[2] > 0):
                ride.ctx.enable_only(gl.DEPTH_TEST)
                lamps = paper(t)
                self.data.write(lamps)
                self.pleats.render(vertices=len(lamps))
                self.clear = False
            self.lanterns.build_mipmaps()
        # A covered change of scenery must give the very same pixels when
        # approached from either set. Keep rendering until every ray is blocked.
        if self.covered(panel):
            return True
        pose = self.leg.pose(t).tolist()
        self.shutter = self.leg.pose(t + self.subframe).tolist()
        for program in (
            ride.scenery,
            ride.smoke,
            ride.evening.hills,
            ride.evening.wood,
            v,
        ):
            program["course"].value = pose
        # A single snow field over the full clock. Thin the falls over water.
        strength = np.interp(
            t,
            [
                0,
                90,
                123,
                160,
                205,
                229,
                268,
                306,
                356,
                379,
                410,
                440,
                467,
                505,
                532,
                585,
                600,
            ],
            [
                1.0,
                1.0,
                0.92,
                1.28,
                0.67,
                0.58,
                1.37,
                1.48,
                0.81,
                0.67,
                0.61,
                1.14,
                1.29,
                0.59,
                0.72,
                1.14,
                1.31,
            ],
        )
        ride.snow.p["amt"].value = 1.48 * strength
        return False

    def bind(self, ride):
        ride.evening.curtains.use(12)
        self.sky.use(16)
        self.room.use(17)
        self.lanterns.use(18)


class Passage(Travel):
    """B26. Finish each bore in local materials, in distance along the line."""

    def install(self, ride):
        from panels import boards

        super().install(ride)
        pixels = boards()
        self.paint = ride.ctx.texture(pixels.shape[1::-1], 3, pixels.tobytes())
        self.paint.repeat_x = self.paint.repeat_y = False
        self.paint.build_mipmaps()
        ride.view["painted"].value = 19

    def covered(self, panel):
        # The two decorated chambers have recessed walls. Keep drawing
        # the approach until even the far corner has passed the opening.
        return panel[0] < -5.4 and panel[1] > 9.4

    def prepare(self, ride, t):
        spans = self.tunnels
        bore = min(
            range(len(spans)), key=lambda i: max(spans[i][0] - t, t - spans[i][1])
        )
        ride.view["bore"].value = bore
        return super().prepare(ride, t)

    def bind(self, ride):
        super().bind(ride)
        self.paint.use(19)
