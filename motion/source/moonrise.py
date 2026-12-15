"""An evening shared with Mo i Rana. The train position and the sky clock
are independent, so a short shot does not restart the northern lights.
"""

from runpy import run_path

import av
import moderngl as gl
import numpy as np
from scipy.ndimage import gaussian_filter1d
from window_seat import ROOT, SOURCE, VX, VZ

PILOT = ROOT / "pilot/source/firmament.py"
CLOTH = SOURCE / "sets/curtains.png"
HEADROOM = SOURCE / "sets/headroom.png"
SKY = run_path(str(PILOT))
MOON = SKY["MOON"]
FOCAL = 1280 * 0.801
# Horizontal position of the key light is tied to the moon. Soft fill from
# the miniature stage lifts the key, shortening the shadows in the snow.
KEY = ((MOON[0] - 640) / FOCAL * 1.39, 1.39)

# Reference coordinates for the skyline at the quay. One world-space surface
# per fold, high ground at the back, a wooded headland nearest the railway.
# The gap in the west keeps the last light of dusk visible behind the moon.
RIDGES = (
    (
        9510,
        [
            (-260, 84),
            (-80, 113),
            (70, 148),
            (132, 192),
            (173, 178),
            (280, 232),
            (352, 217),
            (387, 222),
            (483, 159),
            (508, 174),
            (589, 133),
            (692, 192),
            (818, 111),
            (853, 122),
            (927, 84),
            (1089, 177),
            (1177, 137),
            (1251, 163),
            (1330, 142),
            (1580, 207),
        ],
    ),
    (
        6420,
        [
            (-260, 152),
            (-66, 141),
            (15, 178),
            (113, 228),
            (182, 203),
            (233, 238),
            (318, 251),
            (417, 211),
            (462, 219),
            (521, 202),
            (654, 133),
            (682, 149),
            (700, 142),
            (793, 181),
            (884, 130),
            (951, 181),
            (1027, 153),
            (1109, 135),
            (1274, 225),
            (1430, 135),
            (1580, 229),
        ],
    ),
    (
        4450,
        [
            (-260, 227),
            (54, 222),
            (141, 253),
            (213, 225),
            (328, 266),
            (395, 246),
            (433, 252),
            (587, 179),
            (658, 219),
            (693, 204),
            (734, 216),
            (825, 178),
            (894, 191),
            (1029, 137),
            (1120, 201),
            (1165, 191),
            (1251, 168),
            (1372, 232),
            (1590, 118),
        ],
    ),
    (
        3010,
        [
            (-340, 132),
            (-52, 183),
            (87, 240),
            (168, 265),
            (289, 272),
            (478, 236),
            (548, 219),
            (629, 253),
            (777, 206),
            (899, 254),
            (963, 232),
            (1089, 217),
            (1272, 181),
            (1401, 209),
            (1640, 231),
        ],
    ),
    (
        1610,
        [
            (-350, 196),
            (-48, 226),
            (98, 253),
            (164, 269),
            (306, 282),
            (524, 275),
            (680, 239),
            (753, 227),
            (969, 262),
            (1130, 240),
            (1256, 224),
            (1496, 275),
            (1730, 238),
        ],
    ),
)


def ridge(layer, depth, peaks, *, at=21, panorama=False):
    """A soft surface with its own crown, cap depth, seam and foothills.

    The mesh coordinates are in metres. The fabric coordinates are in stitch
    units, independent of output resolution and carriage movement.
    """
    rng = np.random.default_rng(3147 + 43 * layer)
    xx, yy = np.array(peaks).T
    x = np.arange(xx[0], xx[-1], 0.64)

    def variation(sigma):
        n = gaussian_filter1d(rng.normal(size=len(x)), sigma)
        return n / n.std()

    far = layer <= 2
    y = gaussian_filter1d(np.interp(x, xx, yy), 4.1 if far else 21.0)
    y += (1.0 if far else 0.64) * (
        4.3 * variation(21) + 1.65 * variation(6) + 0.61 * variation(1.46)
    )
    rise = 300.24 - y
    if layer == 4:
        rise -= 8.1
    q = np.linspace(0.0, 1, 68 if far else 43)[:, None]
    cap = np.clip(
        [0.126, 0.112, 0.082, 0.12, 0.05][layer] * rise
        + 3.1 * variation(39)
        + 1.56 * variation(12)
        + 0.52 * variation(1.8),
        4,
        30,
    )
    along = np.cumsum(np.hypot(0.64, np.gradient(gaussian_filter1d(y, 3))))
    along += 0.39 * variation(13)
    # A ridge winds in and out of the view. Each fold falls diagonally toward
    # the shoreline. Its footprint is wider than its summit.
    fold = 19 * variation(66) + 4 * variation(13) + 1.9 * variation(3)
    drift = 17 * variation(126) + 6 * variation(37)
    unit = depth / FOCAL
    across = x[None, :] - 640 + q * drift[None, :] * 0.36
    height = rise * (1 - q**1.18) - 25 * q
    thickness = 10 * variation(108) + np.sin(q * 2.87) * fold * 0.54 - q * 87
    z = depth + thickness * unit
    if panorama:
        angle = across / FOCAL
        p = np.stack((z * np.sin(angle), height * unit, z * np.cos(angle)), -1)
    else:
        p = np.stack((across * unit - VX * at, height * unit, z + VZ * at), -1)
    d = rise - height
    # Smooth the normals at the scale of the felt. Keep irregularities in
    # the silhouette and light the actual raised crests.
    soft = gaussian_filter1d(p, 5, axis=1)
    normals = np.cross(np.gradient(soft, axis=1), np.gradient(soft, axis=0))
    normals /= np.maximum(1e-6, np.linalg.norm(normals, axis=-1, keepdims=True))
    ink = np.stack(np.broadcast_arrays(across + 640, height, d, cap, along, layer), -1)
    buf = np.concatenate([p, normals, ink], -1).astype("f4")
    ix = np.arange(height.size, dtype="i4").reshape(height.shape)[:-1, :-1, None]
    n = len(x)
    triangles = ix + np.array([0, 1, n, 1, n + 1, n], dtype="i4")
    return buf, triangles


def tree_line(front):
    """Plant each tree on the uneven hill, leaving clearings in the snow."""
    r = np.random.default_rng(15573)
    i = r.integers(0, len(front) - 1, 11500)
    j = r.integers(0, front.shape[1], len(i))
    roots = front[i, j, :3].copy()
    x = roots[:, 0]
    y = roots[:, 1]
    gap = (
        0.59
        + 0.27 * np.cos(0.021 * x + 0.092 * y)
        + 0.22 * np.sin(0.063 * x)
        + 0.14 * np.cos(0.006 * x + 0.211 * y)
    )
    keep = (y > -9) & (r.random(len(i)) < gap)
    roots = roots[keep]
    roots[:, 1] -= 0.78
    h = r.uniform(8.5, 29.0, len(roots)) * (0.91 + 0.19 * np.sin(roots[:, 0] * 0.073))
    # The cast shadows run down the hillside away from the moon. The far
    # slope uses the spare seam coordinate for a soft contact shadow.
    occlusion = np.zeros(front.shape[:2], dtype="f4")
    np.add.at(occlusion, (i[keep], j[keep]), h / 16.0)

    def soft(a, b, offset):
        field = gaussian_filter1d(occlusion, a, axis=0)
        return gaussian_filter1d(np.roll(field, offset, 1), b, axis=1)

    front[:, :, 10] = np.exp(-14.4 * soft(1.44, 3.46, 1) - 24.3 * soft(2.63, 6.1, 4))
    rads = r.uniform(0.166, 0.291, len(roots)) * h
    trees = np.column_stack([roots, h, rads, r.random(len(roots))])
    return trees.astype("f4")


def colour_texture(ctx, image):
    data = np.ascontiguousarray(image, dtype=np.float16)
    tex = ctx.texture(data.shape[1::-1], data.shape[2], data, dtype="f2")
    tex.repeat_x = tex.repeat_y = False
    tex.build_mipmaps()
    return tex


def curtains(extended):
    """Premultiply before filtering and joining the two Cycles crops."""

    def load(path):
        with av.open(str(path)) as f:
            rgba = next(f.decode(video=0)).to_ndarray(format="rgba").astype("f4") / 255
        rgba[:, :, :3] *= rgba[:, :, 3:]
        return rgba

    main = load(CLOTH)
    if not extended:
        return main
    top = load(HEADROOM)
    if top.shape != (60, 960, 4) or main.shape != (2832, 960, 4):
        raise ValueError("Unexpected dimensions for upper curtain exposures")
    alpha = np.linspace(1, 0, 12, dtype="f4")[:, None, None]
    main[:12] += alpha * (top[48:] - main[:12])
    return np.vstack((top[:48], main))


class Evening:
    """The mountains cover only the lower half of a separate evening sky."""

    def __init__(
        self,
        ctx,
        width,
        view,
        *,
        ridges=None,
        at=21,
        panorama=False,
        periodic_water=False,
        extended=False,
    ):
        self.ctx = ctx
        # Retain the pilot's cloud shapes and stars even on a higher resolution
        # render. The old camera roll and pitch belong to the station shot.
        sky = SKY["Sky"](1280)
        for x, y, r, amp, phi, speed in sky.stars:
            SKY["flare"](sky.base, x, y, r, amp * 0.91, (1, 0.824, 0.68))
        p = sky.pad
        self.heavens = colour_texture(ctx, sky.base[p : p + 360, p : p + 1280])
        waves = SKY["wavelets"](periodic=periodic_water)
        self.water = colour_texture(ctx, waves[:, :, None])
        self.water.repeat_x = self.water.repeat_y = True
        self.water.anisotropy = 8.0
        self.curtains = colour_texture(ctx, curtains(extended))
        for sampler, unit in [
            ("evening", 6),
            ("surface", 11),
            ("textile", 12),
            ("lightsNorth", 13),
        ]:
            view[sampler].value = unit
        view["moonPosition"].value = MOON
        self.hills = hills = ctx.program(
            vertex_shader=(SOURCE / "ridges.vert").read_text(),
            fragment_shader=(SOURCE / "ridges.frag").read_text(),
        )
        hills["ride"].value = (VX, -VZ)
        self.meshes = []
        for i, (distance, peaks) in enumerate(RIDGES if ridges is None else ridges):
            vertices, indices = ridge(i, distance, peaks, at=at, panorama=panorama)
            if i == 4:
                trees = tree_line(vertices)
            self.meshes.append(
                ctx.vertex_array(
                    hills,
                    [
                        (
                            ctx.buffer(vertices),
                            "3f 3f 4f 2f",
                            "position",
                            "normal",
                            "fold",
                            "seam",
                        )
                    ],
                    index_buffer=ctx.buffer(indices),
                )
            )
        self.tree_count = len(trees)
        self.wood = ctx.program(
            vertex_shader=(SOURCE / "woodland.vert").read_text(),
            fragment_shader=(SOURCE / "woodland.frag").read_text(),
        )
        self.wood["ride"].value = (VX, -VZ)
        self.woodland = ctx.vertex_array(
            self.wood, [(ctx.buffer(trees), "3f 3f /i", "root", "tree")]
        )
        w = max(2304, min(4480, width * 2))
        self.relief = ctx.texture((w, w * 9 // 32), 4, dtype="f1")
        self.relief.repeat_x = self.relief.repeat_y = False
        self.land = ctx.framebuffer(
            [self.relief], ctx.depth_renderbuffer(self.relief.size)
        )
        # Each ribbon uses the same sampled filaments as the Mo i Rana sky.
        self.light = ctx.program(
            vertex_shader=(SOURCE / "aurora.vert").read_text(),
            fragment_shader=(SOURCE / "aurora.frag").read_text(),
        )
        spectra = np.repeat(np.asarray(sky.spectra, "f4"), 2, axis=1)
        self.veil = ctx.vertex_array(
            self.light, [(ctx.buffer(spectra), "1f", "filament")]
        )
        self.colours = ctx.texture((2560, 528), 3, dtype="f2")
        self.colours.repeat_x = self.colours.repeat_y = False
        self.bands = ctx.framebuffer([self.colours])

    def render(self, t):
        ctx = self.ctx
        self.land.use()
        self.land.clear(depth=1.0)
        ctx.enable_only(gl.DEPTH_TEST)
        self.hills["time"].value = t
        for m in reversed(self.meshes):
            m.render()
        self.wood["time"].value = t
        self.woodland.render(vertices=7 * 18, instances=self.tree_count)
        self.relief.build_mipmaps()
        self.bands.use()
        self.bands.clear()
        ctx.enable_only(gl.BLEND)
        ctx.blend_func = gl.ONE, gl.ONE
        self.light["time"].value = 60 + t
        for i in range(3):
            self.veil.render(mode=gl.TRIANGLE_STRIP, vertices=8000, first=i * 8000)
        self.colours.build_mipmaps()
        ctx.enable_only(0)
        self.relief.use(5)
        self.heavens.use(6)
        self.water.use(11)
        self.curtains.use(12)
        self.colours.use(13)
