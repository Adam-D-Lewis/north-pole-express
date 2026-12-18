"""Little sounds on opposite sides of the pane. No speech or music track."""

from math import pi
from runpy import run_path

import numpy as np
from crystals import crystals, room
from homecoming import BOW, PAT, yarn
from post_round import BEAT, STRIDE
from reunion import CLASP, CROWN, FPS, FROST, LIFT, PRESS, TAKE, TAPS, TOSS, calf, pane
from scipy.signal import find_peaks
from short_route import CLOUD, END, EXIT
from short_sound import RATE, SOURCE, sample


def voice(x):
    return 0.69 * (x - 640) / 640


def harness():
    """Only swing far enough to make contact on the four larger movements."""
    clock = np.arange(30 * FPS, 67 * FPS) / FPS
    angle = np.abs([calf(t).bell for t in clock])
    for i in find_peaks(angle, prominence=0.24, height=0.498, distance=8)[0]:
        t = clock[i]
        if 30 < t < 33 or 35 < t < 36.4 or 48 < t < 50.2 or 64.83 < t < 65.78:
            side = voice(pane(calf(t).head)[0])
            yield t + 0.013, side, min(1.0, angle[i] / 1.1)


def jingle(y, rng, at, side, level, *, close=False):
    """A hollow brass shell, its changing modes excited by a loose pellet."""
    n = sample(1.41 if close else 0.89)
    t = np.arange(n) / RATE
    pitch = rng.uniform(0.988, 1.012)
    # Unequal cuts in the bottom of the bell split its resonant modes.
    parts = [
        (963, 0.061, 0.129),
        (1348.1, 0.131, 0.163),
        (1392, 0.089, 0.201),
        (2187.4, 0.192, 0.41),
        (2207, 0.143, 0.327),
        (2647, 0.068, 0.204),
        (3179.4, 0.105, 0.232),
        (3971, 0.078, 0.184),
        (4514, 0.071, 0.116),
        (5560.5, 0.057, 0.108),
        (6018, 0.047, 0.083),
    ]
    mix = np.zeros(n)
    for hz, life, gain in parts:
        env = np.exp(-t / (life * (1.4 if close else 1.0)))
        a = 2 * pi * hz * pitch * t + rng.uniform(-pi, pi)
        w = gain * rng.uniform(0.71, 1.18) * env
        if not close:
            w *= 1 / (1 + (hz / 3910) ** 2.9)
        mix += w * np.sin(a)
    mix += 0.247 * np.exp(-t / 0.005) * rng.normal(size=n)
    mix *= level * (1 - np.exp(-t / 0.00039)) * np.minimum(1.0, (t[-1] - t) / 0.094)
    p = (side + 1) * pi / 4
    for k, delay, gain in [
        (0.0, 0, 1),
        (0.062, rng.uniform(0.009, 0.023), 0.414),
        (-0.078, 0.041, 0.171),
        (-0.06, 0.095, 0.093),
    ]:
        start = sample(at + delay)
        y[start : start + n] += gain * mix[:, None] * [np.cos(p + k), np.sin(p + k)]


def pavement(y, kit):
    """Muffled in the deep snow and heard through a closed window."""
    for at, width, weight, pan in [
        (35.97 + i * 0.696, 0.261, w, 0.29 + 0.038 * (-1) ** i)
        for i, w in enumerate((0.0032, 0.0051, 0.0056, 0.0039))
    ] + [
        (BEAT + STRIDE * 0.5 * i, 0.123, 0.00191, 0.07 + i * 0.183)
        for i in range(-2, 5)
    ]:
        t = np.arange(sample(width)) / RATE
        body = kit["hiss"](len(t), 97, 263) + 0.53 * kit["hiss"](len(t), 351, 921)
        crunch = 0.22 * kit["hiss"](len(t), 791, 1598) * (0.62 + 0.21 * np.sin(184 * t))
        loudness = np.sin(pi * t / width) ** 0.91 * np.exp(-1.056 * t / width)
        kit["add"](y, weight * loudness * (body + crunch), pan, at - 0.035)
        kit["click"](
            y,
            at,
            pan,
            1.62 * weight,
            [(98, 0.061, 1), (181, 0.047, 0.631)],
            0.313,
            97,
            581,
            0.029,
        )


def crystal_return(s, rng):
    """Echo B33's knocks and twin pats, then run the yarn sound in reverse pitch."""
    air, glass, tap = crystals(s, RATE, rng)
    side = voice(553)
    for i, at in enumerate(TAPS):
        tap(at, side, 0.032 - 0.008 * i, 638 + 12 * i)
        glass(at, 273, 0.012, side, 0.035)
    air(38.562, 1.856, 1360, 4910, 0.001826, -0.19, 0.046)
    for i, t in enumerate(PAT):
        air(t - 0.022, 0.071, 317, 2160, 0.0059, voice(483), voice(505))
        glass(t, 328 + 27 * i, 0.0118, voice(488), 0.033)
    tap(42.171, voice(573), 0.0064, 478)
    # Felt brushes fleece. A small thump on the outer glass becomes the
    # same two notes we heard on the other side of the fjord.
    air(LIFT - 0.128, 0.477, 490, 2070, 0.00193, -0.14, -0.06)
    air(PRESS - 0.261, 0.483, 387, 1394, 0.00285, 0.127, 0.043)
    tap(PRESS, 0.044, 0.0072, 274)
    air(52.21, 1.424, 1148, 4800, 0.00252, 0.12, -0.06)
    glass(FROST, 659.26, 0.0208, 0.041, 0.523)
    glass(FROST + 0.042, 1975.53, 0.0054, 0.055, 0.397)
    tap(TAKE, 0.036, 0.0063, 481)
    for _ in range(23):
        dt = rng.uniform(-0.48, 0.85)
        glass(
            FROST + dt,
            rng.uniform(1400, 3770),
            0.00237 * rng.uniform(0.32, 1.0),
            0.034 + 0.046 * np.cos(dt * 11.73),
            rng.uniform(0.015, 0.073),
        )
    # One little hop. Follow the tuft through its actual arc, including
    # the catch, so the two sides agree if the throw is retimed.
    air(TOSS - 0.138, CROWN - TOSS + 0.35, 915, 4020, 0.00261, 0.038, -0.167)
    for i in range(44):
        u = rng.uniform()
        t = TOSS + (CROWN - TOSS) * u
        p = voice(yarn(t)[0][0])
        glass(
            t,
            rng.uniform(1570, 3110),
            rng.uniform(0.0008, 0.0041) * np.sin(pi * u),
            p + rng.normal(0, 0.034),
            rng.uniform(0.015, 0.049),
        )
    tap(56.875, side, 0.0097, 561)
    side = voice(yarn(CROWN)[0][0])
    air(CROWN - 0.019, 0.068, 601, 3660, 0.0051, side, side)
    i = sample(CROWN)
    t = np.arange(sample(0.28)) / RATE
    q = 2 * pi * (691 * t - 324 * 0.019 * (1 - np.exp(-t / 0.019)))
    wave = (
        0.0196
        * (1 - np.exp(-1410 * t))
        * np.exp(-t / 0.057)
        * (np.sin(q) + 0.19 * np.sin(2.05 * q))
    )
    a = (side + 1) * pi / 4
    s[i : i + len(wave)] += wave[:, None] * [np.cos(a), np.sin(a)]
    glass(CROWN + 0.032, 1318.51, 0.0124, side, 0.423)
    glass(CROWN + 0.106, 1975.53, 0.0048, side, 0.27)
    air(BOW - 0.531, 0.684, 731, 2512, 0.00143, -0.05, -0.176)
    air(CLASP - 0.058, 0.114, 312, 2175, 0.0053, side, side)
    glass(CLASP, 337, 0.0107, side, 0.033)
    glass(CLASP + 0.023, 384, 0.0064, side, 0.018)


def ambience():
    kit = run_path(str(SOURCE / "mix.py"))
    rng = np.random.default_rng(62512)
    # The floating paper lanterns stay quiet. A single point on the
    # boat's mast catches the light as we come out of the tunnel.
    sound = np.zeros((sample(END), 2))
    answer = whistle()
    a = sample(6.596)
    sound[a : a + len(answer)] += answer
    answer = np.zeros((sample(4), 2))
    _, glass, _ = crystals(answer, RATE, rng)
    glass(0.451, 987.77, 0.0089, -0.017, 0.382)
    glass(0.491, 1975.53, 0.00378, -0.009, 0.246)
    a = sample(EXIT - 0.451)
    sound[a : a + len(answer)] = room(answer)

    outer = np.zeros((sample(END - CLOUD), 2))
    pavement(outer, kit)
    for at, side, force in harness():
        level = 0.0183 * force**1.47 * rng.uniform(0.81, 1.17)
        jingle(outer, rng, at, side, level)
        if force > 0.64:
            jingle(
                outer,
                rng,
                at + rng.uniform(0.046, 0.097),
                side,
                level * rng.uniform(0.21, 0.46),
            )
    air, glass, _ = crystals(outer, RATE, rng)
    # A pair of little sniffs and a warm breath on the cold pane.
    for t in (63.12, 63.51):
        air(t - 0.159, 0.245, 251, 901, 0.00459, -0.171, -0.236)
        air(t - 0.078, 0.116, 1030, 2130, 0.00208, -0.221, -0.224)
    air(63.654, 0.58, 141, 658, 0.00186, -0.234, -0.154)
    # End on the little bell from the harness. Let it ring into the room.
    jingle(outer, rng, 75.669, 0.385, 0.0135, close=True)
    jingle(outer, rng, 75.818, 0.385, 0.0052, close=True)
    glass(75.746, 659.26, 0.0091, 0.193, 0.781)
    glass(75.902, 1318.51, 0.0042, 0.184, 0.719)
    inner = np.zeros_like(outer)
    crystal_return(inner, rng)
    sound[sample(CLOUD) :] += room(outer) + room(inner)
    return sound


def whistle():
    """A short answer from well ahead of the carriage in Mo i Rana.

    Slightly unequal pipes come up to pressure at different times. The
    upper partials break up first as the valve closes. Snow, distance and
    two panes of glass take most of the edge off the whistle.
    """
    from scipy.signal import oaconvolve

    kit = run_path(str(SOURCE / "mix.py"))
    smooth = kit["smooth"]
    rng = np.random.default_rng(710)
    out = np.zeros((sample(5), 2))
    y = np.zeros(sample(3))
    t = np.arange(len(y)) / RATE
    air = kit["hiss"](len(t), 33, 117)
    # Common pressure tremor and slightly different slot widths.
    heat = 0.967 + 0.023 * np.sin(t * 4.54) + 0.017 * kit["rough"](t, 0.097)
    heat += 0.021 * kit["hiss"](len(t), 4.5, 17)
    force = smooth(t, 0.018, 0.229) * (1 - smooth(t, 1.094, 1.613)) * heat
    pipes = [
        (258.9, 0.61, 0.062),
        (329.1, 0.819, 0.027),
        (389.9, 0.998, 0),
        (522.9, 0.432, 0.076),
        (660.9, 0.193, 0.089),
    ]
    for k, (hz, amt, start) in enumerate(pipes):
        pressure = np.interp(t - start, t, force)
        pitch = hz * (
            0.913 + 0.089 * pressure + 0.004 * kit["rough"](t, 0.073) + 0.0032 * air
        )
        phase = np.cumsum(2 * pi * pitch / RATE)
        pulse = (1 + 0.052 * kit["rough"](t, 0.081) + 0.0079 * air) * pressure
        jitter = 0.062 * kit["hiss"](len(t), 24, 192)
        for order, weight in [(1, 1), (2, 0.096), (3, 0.231), (4, 0.046), (5, 0.055)]:
            gain = (
                amt
                * weight
                * pulse
                * np.clip(pressure, 0, 1) ** (0.081 * order + 0.04 * k)
            )
            y += gain * np.sin(order * (phase + jitter) + rng.uniform(0, 2 * pi))
    y += (
        0.263 * kit["hiss"](len(t), 285, 971) + 0.112 * kit["hiss"](len(t), 741, 2146)
    ) * force
    y += (
        0.105
        * kit["hiss"](len(t), 136, 719)
        * smooth(t, 0, 0.061)
        * (1 - smooth(t, 1.425, 1.934))
    )
    y = kit["filt"](y, 127, 1790, 2)
    y *= 0.0116 / np.std(y[: sample(1.65)])
    kit["add"](out, y, -0.445, 0.125)
    for dt, pan, gain in [
        (0.138, 0.48, 0.279),
        (0.242, 0.27, 0.141),
        (0.439, -0.46, 0.114),
    ]:
        kit["add"](out, y * gain, pan, 0.125 + dt)
    for channel in [0, 1]:
        d = np.arange(sample(1.879)) / RATE
        tail = (1 - np.exp(-d / 0.115)) * np.exp(-d / 0.348)
        echo = oaconvolve(y, rng.normal(size=len(d)) * 0.0061 * tail)
        out[sample(0.114) : sample(0.114) + len(echo), channel] += echo
    return room(out)
