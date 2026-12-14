"""Light on water, steam, falling snow and reflections in the glass."""

from functools import lru_cache
from math import sin, cos, pi
import numpy as np
import cv2 as cv
from story import seat, distance, velocity, screen, FOCAL, HORIZON, W, S, ease, bump
from firmament import MOON, flare, field, glow, sat, color, wavelets as wavelets
from grade import blur, over, read
from rime import etch, frost

H = W * 9 // 16
F = W * FOCAL


def sky_glow(im, z, t, water):
    if t < 38.4:
        return
    # Project ripples back into river coordinates. Glints stay attached to wavelets.
    x0, y0 = round(104 * S), round(382 * S)
    patch = im[y0 : round(613 * S), x0 : round(628 * S)]
    hh, ww = patch.shape[:2]
    (sx, sy, sz), (pitch, roll, yaw) = seat(t)
    c = pitch - pi * 0.5
    Y, X = np.ogrid[y0 : y0 + hh, x0 : x0 + ww]
    X = X.astype("f4")
    Y = Y.astype("f4")
    dy = Y - H * HORIZON - c * F + roll * (X - W * 0.5)
    zz = z[y0 : y0 + hh, x0 : x0 + ww]
    yy = (sz + 6.55) * F / np.maximum(dy, 8.0)
    xx = (X - 0.5 * W - F * yaw) * yy / F
    mask = sat((0.049 - np.abs(zz / yy - 1.0)) / 0.032)
    mask *= sat((Y / S - 380.0) / 19.0)
    mask = blur(mask, 1.4)
    sx0 = ((xx + sx + 431.0) * 12.13 - 0.481 * t).astype("f4")
    sy0 = ((yy + sy) * 3.36 + 0.635 * t).astype("f4")
    caustic = cv.remap(water, sx0, sy0, cv.INTER_LINEAR, borderMode=cv.BORDER_WRAP)
    dx = (X - yaw * F) / S - MOON[0]
    edge = glow((dx + 21) / 142.0) * mask
    ripple = glow((dx + 13.0 * sin(t * 0.615) + 10.0 * caustic) / (39.0 + 0.22 * (Y / S - 390.0)))
    shine = np.maximum(0.0, caustic + 0.33) ** 3.12
    scatter = 0.008 * edge + 0.049 * ripple * mask + np.minimum(1.72, shine * 0.14) * ripple**1.41 * mask
    scatter = cv.GaussianBlur(scatter, (11, 3), 2.3, sigmaY=0.561)
    patch += scatter[:, :, None] * color([0.996, 0.64, 0.309])


def snow_field():
    rng = np.random.default_rng(730942)
    fields = []
    for y, top, rho in [(1.37, 6.0, 0.87), (6.0, 15.0, 0.283), (15.0, 26.0, 0.116), (26.0, 48.0, 0.054)]:
        n = round((top - y) * rho * 50 * 472)
        x = rng.uniform(-429, 43.0, n)
        d = rng.uniform(y, top, n)
        height = rng.uniform(-25.0, 25.0, n)
        r = rng.lognormal(np.log(0.011), 0.434, n).clip(0.0041, 0.035)
        speed = (rng.uniform(0.43, 1.19, n) + 0.218 * (r / 0.012 - 1.0)).clip(0.26, 1.5)
        alpha = rng.uniform(0.18, 0.81, n)
        ph = rng.uniform(0, 38.0, n)
        fields.append(np.stack((x, d, height, r, speed, alpha, ph), 1))
    a = np.concatenate(fields).astype("f4")
    return a[a[:, 0].argsort()]


def flakes(img, z, t, field):
    (sx, sy, sz), (pitch, roll, yaw) = seat(t)
    l, r = np.searchsorted(field[:, 0], [sx - 56, sx + 45])
    x, depth, height, rf, speed, amt, ph = field[l:r].T
    h = (height - speed * t + 25) % 50 - 25.0
    q = t * (0.9 + 0.71 * speed) + ph
    gust = 0.103 + 0.251 * np.sin(ph * 0.5 + depth * 0.138)
    x = x - sx + gust * t + 0.175 * np.cos(q) + 0.037 * np.sin(q * 2.89)
    y = depth - sy + 0.124 * np.sin(0.83 * q)
    h = h + 0.143 * np.sin(0.79 * q) + 0.031 * np.cos(3.14 * q)
    px = F * (x / y + yaw - roll * h / y) + 0.5 * W
    py = F * (-h / y + (pitch - pi * 0.5) - roll * x / y) + HORIZON * H
    good = (
        (px > -52)
        & (px < W + 52)
        & (py > -8)
        & (py < H + 8)
        & (h > -1.79 - np.maximum(0.0, y - 11) * 0.45)
    )
    px, py, y, rf, speed, amt, ph, h, q, gust = [
        a[good] for a in [px, py, y, rf, speed, amt, ph, h, q, gust]
    ]
    fog = np.zeros((H, W), "u1")
    wx = velocity(t)
    focus = 0.57 + np.minimum(4.7, 13.0 * np.abs(1.0 / y - 1.0 / 16.0))
    sig = np.minimum(6.0 * S, (0.62 * focus * S + 0.65 * rf * F / y))
    du = (wx + gust - 0.163 * np.sin(q) * (0.9 + 0.71 * speed)) * F / y * 0.024
    dv = (speed - 0.185 * np.cos(0.79 * q)) * F / y * 0.024
    light = 0.791 + 0.175 * np.sin(q) + 0.049 * np.cos(7 * t + ph)
    lum = amt * light * np.sqrt(sig / (sig + 0.62 * np.hypot(du, dv)))
    lum *= sat((y - 1.32) * 0.55) * sat((51.0 - y) / 16.0) * (0.64 + 0.36 * sat(y / 7.1))
    lum *= 1.0 - 0.46 * sat((y - 15) / 23.0)
    moving = ease(0.27, 8.91, wx)
    lum *= 0.817 * (1.0 - moving * 0.574) * (1.0 - moving * 0.625 * sat((19.0 - y) / 12.0))
    du *= 1.0 - 0.446 * moving
    dv *= 1.0 - 0.446 * moving
    px0 = (16 * (px - du * 0.5)).astype("i4")
    px1 = (16 * (px + du * 0.5)).astype("i4")
    py0 = (16 * (py - dv * 0.5)).astype("i4")
    py1 = (16 * (py + dv * 0.5)).astype("i4")
    alpha = np.clip(255 * lum, 0, 254).astype("i4")
    width = np.rint(sig * (1.175 - 0.263 * moving)).clip(1, 8).astype("i4")
    idx = py.astype("i4").clip(0, H - 1), px.astype("i4").clip(0, W - 1)
    alive = (y < z[idx]) & (alpha > 4)
    for a, b, c, d, e, f in zip(*(u[alive].tolist() for u in [px0, py0, px1, py1, alpha, width])):
        cv.line(fog, (a, b), (c, d), e, f, cv.LINE_AA, 4)
    opacity = (cv.GaussianBlur(fog, (7, 7), (0.793 + 0.25 * moving) * S).astype("f4") / 255.0)[:, :, None]
    tint = color([1.235, 1.016, 0.911]) + ease(14, 22, t) * color([-0.344, -0.086, 0.179])
    img += opacity * (tint - img)


def cloud_kernel(seed):
    r = np.random.default_rng(seed)
    y, x = np.mgrid[-1.0:1.0:97j, -1.0:1.0:97j]
    v = np.maximum(0.0, 1.0 - x * x - y * y) ** 1.537
    return np.maximum(
        0.0,
        v
        * (
            0.74
            + 0.16 * field(r, 97, 97, 16)
            + 0.163 * field(r, 97, 97, 8, 6)
            + 0.095 * field(r, 97, 97, 4)
        ),
    ).astype("f4")


def whiff(canvas, z, p, R, alpha, noise):
    cx, cy, d = p
    if cx < -R or cy < -R or cx > W + R or cy > H + R or R < 1.41 or alpha < 0.005:
        return
    r = int(np.ceil(R))
    x0 = max(0, int(cx) - r)
    y0 = max(0, int(cy) - r)
    x1 = min(W, int(cx) + r + 1)
    y1 = min(H, int(cy) + r + 1)
    if x1 <= x0 or y1 <= y0:
        return
    kernel = cv.warpAffine(
        noise,
        np.array([[R / 48.0, 0.0, cx - x0 - R], [0.0, R / 48.0, cy - y0 - R]], "f4"),
        (x1 - x0, y1 - y0),
        flags=cv.INTER_LINEAR,
    )
    a = kernel * alpha * (z[y0:y1, x0:x1] > d * 0.957)
    patch = canvas[y0:y1, x0:x1]
    patch += (1.0 - patch) * a


def steam(img, z, t, vents, actor, puffs):
    fog = np.zeros((H, W), "f4")
    for ii, ((x, y, h), size) in enumerate(vents):
        if abs(x + distance(t)) > y * 0.674 + 5:
            continue
        tm = t + ii * 12.72
        for i in range(17):
            idx = int(tm * 3.15) - i
            a = tm - idx / 3.15
            ph = idx * 2.401
            dx = (0.446 + 0.17 * sin(ph)) * a + 0.117 * sin(2.0 * a + ph)
            dz = a * 0.86 + 0.18 * sin(a * 1.774 + ph)
            p = screen((x + dx * size, y + 0.074 * cos(ph) * a, h + dz * size), t)
            whiff(
                fog,
                z,
                p,
                (0.192 + 0.261 * a) * size * F / p[2],
                0.362 * ease(5.24, 0.15, a) * ease(0.0, 0.33, a),
                puffs[idx % 17],
            )
    if t < 8.74:
        for i in range(11):
            j = int(t * 12) - i
            if str(j) not in actor:
                continue
            origin, light, amp = actor[str(j)]
            if not amp:
                continue
            a = t - j / 12.0
            p = screen(
                (
                    origin[0] + a * 0.631,
                    origin[1] + 0.19 * a,
                    origin[2] + a * 0.31 + 0.021 * sin(j * 0.976),
                ),
                t,
            )
            whiff(
                fog,
                z,
                p,
                (0.024 + 0.195 * a) * F / p[2],
                0.187 * amp * ease(0.86, 0.11, a) * ease(0.0, 0.105, a),
                puffs[j % 17],
            )
    if 10.94 < t < 17.36:
        for j in range(49):
            a = t - 10.94 - j * 0.066
            if a < 0 or a > 3.7:
                continue
            y = 3.719 + 0.884 * sin(j * 11.214)
            p = screen(
                (-3.8 + 1.71 * a + 0.774 * sin(j * 1.294), y, -0.09 + 0.643 * a + 0.244 * cos(j * 3.71)),
                t,
            )
            whiff(fog, z, p, (0.31 + 0.53 * a) * F / y, 0.061 * ease(3.72, 1.26, a), puffs[j % 17])
    if np.max(fog) > 0.001:
        fog = cv.GaussianBlur(fog, (5, 5), 1.12)
        img += fog[:, :, None] * (
            color([0.83, 0.631, 0.526] if t < 16.75 else [0.671, 0.611, 0.68]) - img
        )


@lru_cache(1)
def reflections():
    a = np.zeros((720, 1280, 3), "f4")
    # The perforated paper star hanging over the opposite seat, reflected in the pane.
    x, y = 1101.0, 85.0
    q = color([1.0, 0.402, 0.085])
    cv.line(a, (1101, 0), (1101, 86), (0.033, 0.008, 0.006), 1)
    for i in range(16):

        def p(j):
            r = 50 if j % 2 == 0 else 15.0
            return (round(x + sin(pi * j / 8) * r), round(y + cos(pi * j / 8) * r))

        c = q * (0.061 if i % 2 == 0 else 0.037)
        cv.fillConvexPoly(a, np.array([(x, y), p(i), p(i + 1)], "i4"), tuple(map(float, c)))
    flare(a, x, y, 2.41, 0.89, q)
    for j in range(5):
        px, py = 982.0 - j * 67.0, 106.0 + j * 7.0
        value = tuple(map(float, q * 0.056 * (1.0 - j * 0.154)))
        for k in range(3):
            cv.rectangle(
                a, (int(px + 6 * k), int(py - 9)), (int(px + 6 * k) + 3, int(py + 10)), value, -1
            )
        flare(a, px + 8, py, 2.93, 0.09, q)
    a = blur(a, 2.11) + blur(a, 13.14) * 1.72
    return a if S == 1 else cv.resize(a, (W, H))


@lru_cache(1)
def glass():
    frame = read("check/frame.exr")
    shelf = read("check/shelf.exr")
    crystals = frost(etch(W))
    crystals *= 0.859
    return frame, shelf, crystals


def glazing(img, t, hand=None):
    frame, shelf, crystals = glass()
    front = frame.copy()
    ledge = shelf.copy()
    frost_layer = crystals.copy()
    x = np.arange(W, dtype="f4") / S
    warm = color([1.0, 0.357, 0.108])
    p = distance(t)
    beam = 0.0
    for u in [3.46, 13.69, 24.53, 32.0]:
        beam = beam + glow((p - u) / 3.4) * glow((x - 640.0 - (p - u) * 224) / 278.0)
    # Snow picks up a warm pool as each lamp goes past.
    pulse = warm * (beam[:, None] * 0.74)
    if hand is not None:
        px, py, z = screen(hand, t, 1280)
        pulse += warm * (glow((x - px) / 125.0) * 0.36 * ease(691, 507, py))[:, None]
    cool = ease(12.2, 32.7, t)
    glint = 0.021 * sin(5.71 * t) + 0.031 * cos(1.71 * t)
    ledge[round(564 * S) :, :, :3] *= (
        np.array([0.84, 0.826, 0.891], "f4") - cool * color([0.41, 0.336, 0.229]) + pulse
    )[None, :, :]
    front[:, :, :3] *= (0.934 + glint + beam[:, None] * warm * 0.512)[None, :, :]
    frost_layer[:, :, :3] *= (0.783 + glint + pulse * 0.62)[None, :, :]
    # A brass thumbpiece shakes just after the door latches.
    if 10.0 < t < 10.95:
        amount = 2.31 * bump(t, 10.21, 0.126) * sin((t - 10.125) * 42.1) + 0.672 * bump(
            t, 10.67, 0.12
        ) * sin((t - 10.634) * 31.2)
        p = front[round(667 * S) : round(719 * S), round(613 * S) : round(674 * S)]
        yy, xx = np.mgrid[: p.shape[0], : p.shape[1]].astype("f4")
        shape = glow((xx / S - 30) / 21.0) * glow((yy / S - 29) / 16.0) * S
        p[:] = cv.remap(p, xx, yy + shape * amount, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
        flare(front[:, :, :3], 654 * S, (693 + amount) * S, 1.04 * S, 0.81 * abs(amount), warm)
    img = over(img, ledge)
    # Faint ghost of the warm compartment, visible best against dark sky.
    img += reflections() * (0.34 + 0.66 * ease(17.0, 41.0, t) + 0.035 * sin(3.63 * t))
    return img, front, frost_layer


def grain(pic, tex, n):
    h, w = pic.shape[:2]
    f = tex[n * 37 % 115 : n * 37 % 115 + h, n * 125 % 119 : n * 125 % 119 + w]
    pic += (0.0026 * f)[:, :, None]
    return (np.clip(pic, 0.0, 1.0) * 255.0 + 0.5).astype("u1")
