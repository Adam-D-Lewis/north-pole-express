"""A backcloth of indigo wool, combed clouds, a little moon and auroral folds."""

import math

import cv2 as cv
import numpy as np

# One sky for Mo i Rana and the window renderer. Coordinates are at 1280 × 720.
MOON = (310.0, 112.0)


def field(rng, h, w, sx, sy=None, *, periodic=False):
    a, b = max(2, round(w / sx)), max(2, round(h / (sy or sx)))
    samples = rng.normal(0.0, 1.0, (b, a)).astype("f4")
    if periodic:
        # The moving seat can see across a tile boundary at any angle.
        # Interpolate across the far edge of the noise lattice itself.
        x, y = np.meshgrid(
            (np.arange(w, dtype="f4") + 0.5) * a / w - 0.5,
            (np.arange(h, dtype="f4") + 0.5) * b / h - 0.5,
        )
        return cv.remap(samples, x, y, cv.INTER_CUBIC, borderMode=cv.BORDER_WRAP)
    return cv.resize(samples, (w, h), interpolation=cv.INTER_CUBIC)


def wavelets(*, periodic=False):
    r = np.random.default_rng(4587)
    return sum(
        field(r, 1536, 1536, w, h, periodic=periodic) * s
        for w, h, s in [(3, 1, 0.536), (7, 1.91, 0.66), (16, 3.1, 0.42), (29, 4, 0.412)]
    )


def grad(t, slots):
    return np.stack(
        [np.interp(t, *zip(*[(z, c[i]) for z, c in slots])) for i in range(3)], axis=2
    ).astype("f4")


def lower(x):
    return np.maximum(0.0, x)


def sat(x):
    return np.clip(x, 0.0, 1.0)


def color(x):
    return np.asarray(x, "f4")


def glow(q):
    return np.exp(-q * q)


def noise_coord(rng, x, y, roughness, roughness_y):
    h, w = y.shape[0], x.shape[1]

    def f(a):
        return a * sum(field(rng, h, w, cell) * cell for cell in [42, 17, 7, 3, 1.42])

    return x + f(roughness), y + f(roughness_y)


def fleecy(rng, x, y, R):
    h, w = y.shape[0], x.shape[1]
    nx, ny = noise_coord(rng, x, y, 0.81, 0.26)
    wisp = field(rng, h, w, 35 * R, 1.23 * R)
    small = field(rng, h, w, 5 * R, 0.79 * R)
    return cv.remap(
        0.79 * wisp + 0.4 * small,
        nx.astype("f4"),
        ny.astype("f4"),
        cv.INTER_LINEAR,
        borderMode=cv.BORDER_REFLECT,
    )


def flare(bg, x, y, size, energy, c):
    r = round(max(2.4, size) * 5.5)
    l = max(0, int(x) - r)
    top = max(0, int(y) - r)
    b = bg[top : int(y) + r + 1, l : int(x) + r + 1]
    if b.size == 0:
        return
    v, u = np.ogrid[top : top + b.shape[0], l : l + b.shape[1]]
    xx = (u - x) / (size + 0.01)
    yy = (v - y) / (size + 0.01)
    d = xx * xx + yy * yy
    light = np.exp(-d * 0.94) + 0.14 * np.exp(-d * 0.117)
    if size > 0.55:
        light += 0.41 * np.exp(-d / 19.0 - abs(xx * yy) * 4.0) + 0.22 * np.exp(
            -d / 11.0 - abs(xx**2 - yy**2) * 1.8
        )
    b += color(c) * (energy * light)[:, :, None]


class Sky:
    def __init__(self, w):
        h = w * 9 // 16
        k = self.k = w / 1280
        self.w = w
        self.h = h
        self.pad = p = round(12 * k)
        a = p * 2 + w
        b = p * 2 + round(361 * k)
        rng = np.random.default_rng(6173)
        X = np.arange(a, dtype="f4")[None, :]
        Y = np.arange(b, dtype="f4")[:, None]
        x, y = (X - p) / k, (Y - p) / k
        self.uv = X, Y
        self.x = x
        self.y = y
        self.shape = b, a
        fleece = fleecy(rng, X, Y, k)
        self.fleece = fleece
        ink = field(rng, b, a, 54 * k, 12 * k) + 0.52 * field(rng, b, a, 7 * k, 3 * k)
        depth = y + 13 * ink * 0.18 + 3.05 * fleece
        bg = grad(
            depth,
            [
                (0, (0.005, 0.015, 0.058)),
                (70, (0.009, 0.023, 0.095)),
                (146, (0.022, 0.043, 0.146)),
                (213, (0.101, 0.092, 0.213)),
                (286, (0.39, 0.186, 0.215)),
                (328, (0.7, 0.31, 0.147)),
            ],
        )
        dusk = glow((x - 350) / 365) * glow((y - 278 + ink * 3.5) / 54)
        bg += dusk[:, :, None] * color([0.485, 0.133, 0.019])
        bg *= np.maximum(0.6, 1.0 + 0.091 * fleece + 0.037 * ink)[:, :, None]
        self.stars = []
        for j in range(168):
            px, py = rng.uniform(14.0, 1260.0), rng.uniform(4.0, 232.0)
            if math.hypot(px - MOON[0], py - MOON[1]) < 39:
                continue
            radius = rng.uniform(0.28, 0.69)
            if j < 13:
                radius = rng.uniform(0.65, 1.36)
            energy = rng.uniform(0.38, 2.0) * radius**1.35 * (1.0 - 0.65 * py / 258.0)
            self.stars.append(
                (
                    px * k + p,
                    py * k + p,
                    max(0.36, radius * k),
                    energy,
                    rng.uniform(0, 6.28),
                    rng.uniform(0.5, 1.94),
                )
            )
        mx, my = MOON
        dx = x - mx
        dy = y - my
        cloud = field(rng, b, a, 48 * k, 7.8 * k) + field(rng, b, a, 11 * k, 5 * k) * 0.41
        n = (
            field(rng, b, a, 39 * k, 33 * k) * 3.6
            + field(rng, b, a, 16 * k) * 2.0
            + field(rng, b, a, 5 * k) * 0.89
        )
        line = y - 99.0 + 8 * np.sin(x * 0.017) + n + 1.86 * fleece
        light = (
            glow((x - 229.0) / 211.0) * glow((line + 23 + cloud) / 8) * 0.18
            + glow((x - 334) / 224.0) * glow((line - 57 + cloud * 3) / 9.0) * 0.235
        )
        light += glow((x - 309) / 195.0) * glow((line - 71 - cloud * 1.4) / 11.0) * 0.128
        light += glow((x - 220) / 362.0) * glow((line + 31 + cloud * 4) / 12.0) * 0.056
        light *= np.maximum(0.0, 0.81 + 0.31 * cloud + 0.25 * fleece)
        radius = math.hypot
        r = np.sqrt(dx * dx + dy * dy)
        bg += glow(r / 49.0)[:, :, None] * color([0.08, 0.051, 0.024]) + glow(r / 25.0)[
            :, :, None
        ] * color([0.185, 0.14, 0.063])
        rim = sat((21.5 - r) * k + 0.5)
        spots = (
            field(rng, b, a, 4.22 * k)
            + field(rng, b, a, 6.51 * k) * 0.71
            + field(rng, b, a, 1.34 * k) * 0.52
        )
        moon = (
            color([2.75, 1.72, 0.87])
            * (0.81 + glow((r - 20) / 1.3) * 0.31 + 0.11 * fleece + 0.141 * spots)[:, :, None]
        )
        bg = bg * (1.0 - rim[:, :, None]) + moon * rim[:, :, None]
        bg += light[:, :, None] * color([0.44, 0.43, 0.54]) * (1.0 + 2.0 * glow(r / 72.0))[:, :, None]
        self.base = bg
        self.thread = field(rng, 226, 1312, 28.0, 1.1)
        self.spectra = []
        for j in range(3):
            self.spectra.append(
                1.0
                + 0.158 * field(rng, 4, 4000, 19.0)[0]
                + 0.146 * field(rng, 4, 4000, 2.6)[0]
                + 0.05 * rng.normal(0, 1, 4000).astype("f4")
            )

    def aurora(self, bg, t):
        from grade import blur

        # Trace the lower lip in separate folds. The curtains lighten where they overlap.
        p = self.pad
        s = self.k
        for layer in range(3):
            q = np.linspace(0.0, 1.0, 4000, dtype="f4")
            a = q * 22.8 + 0.082 * t + 0.33 * layer
            x = (
                455.0
                + 918.0 * q
                + 29.0 * np.sin(a * 1.22)
                + 11.4 * np.cos(a * 2.3)
                + 8.1 * np.sin(a * 3.5 - 0.091 * t)
                - 31 * layer
            )
            y = (
                169.0
                - 222 * q**0.73
                + 10.2 * np.sin(a + 0.44)
                + 6.05 * np.sin(a * 2.6 + 0.14 * t)
                + 2.38 * np.sin(a * 5.6 - 0.154 * t)
                - layer * 18.0
            )
            h = 31.0 + 47.0 * q + 15.0 * np.cos(q * 14.8 - 0.34 * t) + 4.0 * np.sin(q * 64.0 - 0.2 * t)
            pulse = 0.7 + 0.25 * np.sin(19 * q - 0.24 * t) + 0.104 * np.sin(q * 9 + 0.56 * t)
            opacity = (
                np.minimum(1.0, q * 8.26)
                * np.minimum(1.0, (1.0 - q) * 5.0)
                * pulse
                * (0.89 + 0.31 * math.cos(0.14 * t - 1.16))
            )
            opacity *= self.spectra[layer] * [0.95, 0.49, 0.194][layer]
            hh = min(round(220 * s), bg.shape[0])
            ww = bg.shape[1]
            rays = np.zeros((hh, ww), np.float32)
            k = np.arange(-3.0, 111.0, 1 / s, dtype="f4")[:, None]
            dx = np.rint((x[None, :] + k * (0.35 + 0.13 * np.sin(0.85 * a))) * s + p).astype(np.int32)
            dy = np.rint((y[None, :] - k) * s + p).astype(np.int32)
            z = np.abs(k) / h
            amp = (
                (0.21 * glow((k - 0.56) / 1.33) + 0.43 * glow(z * 2.01) + 0.31 * np.exp(-z * 2.09))
                * (0.74 + 0.25 * np.cos(k * 0.2))
                * sat((k + 3) * 0.27)
                * opacity
            )
            yes = (dx >= 0) & (dx < ww) & (dy >= 0) & (dy < hh)
            np.add.at(rays, (dy[yes], dx[yes]), (amp[yes] * (0.231 * s)))
            trace = blur(np.minimum(1.223, rays), 0.82 * s)
            soft = blur(trace, 5.5 * s)
            bg[:hh] += (trace * (1.0 + self.fleece[:hh] * 0.073) + soft * 0.44)[:, :, None] * color(
                [0.075, 0.354, 0.173] if layer == 0 else [0.049, 0.21, 0.213]
            )
        return bg

    def draw(self, t):
        from story import FOCAL, seat

        z = self.base.copy()
        for x, y, r, e, ph, omega in self.stars:
            flare(
                z,
                x,
                y,
                r,
                e * (0.85 + 0.27 * math.sin(t * omega + ph) + 0.084 * math.cos(t * omega * 0.28 + ph)),
                (1.0, 0.824, 0.68),
            )
        self.aurora(z, t)
        p = self.pad
        X, Y = self.uv
        pitch, roll, yaw = seat(t)[1]
        pitch -= math.pi / 2
        ax = X - FOCAL * self.w * yaw - (0.456 * self.h - Y) * roll
        ay = Y - FOCAL * self.w * pitch + (X - 0.50 * self.w) * roll
        zz = cv.remap(z, ax[p:-p, p:-p], ay[p:-p, p:-p], cv.INTER_LINEAR)
        return cv.copyMakeBorder(zz, 0, self.h - zz.shape[0], 0, 0, cv.BORDER_REPLICATE)
