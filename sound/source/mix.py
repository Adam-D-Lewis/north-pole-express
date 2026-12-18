"""Sound study for North Pole Express. Uses the CC0 Ural-66 rail recording plus original synthesized layers."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import scipy.signal as sig
import soundfile as sf
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d

rate = 48000
SOURCE = Path(__file__).resolve().with_name("rail.ogg")
rng = np.random.default_rng(46478)


def unit(q):
    return q / max(np.std(q), 1e-8)


def pk(q):
    return q / max(np.max(abs(q)), 1e-8)


def smooth(x, lo, hi):
    u = np.clip((x - lo) / (hi - lo), 0, 1)
    return (3 - 2 * u) * u * u


def rough(t, span):
    points = np.arange(-span, t[-1] + 2 * span, span)
    return CubicSpline(points, rng.uniform(-1, 1, points.size))(t)


def filt(x, lo=20, hi=17000, order=3):
    return sig.sosfilt(sig.butter(order, [lo, hi], btype="bandpass", output="sos", fs=rate), x)


def hiss(n, lo, hi):
    return unit(filt(rng.standard_normal(n), lo, hi))


def ring(t, hz, k, phase=0):
    return np.exp(-t / k) * np.sin(2 * np.pi * hz * t + phase)


def layer(y, x, pan=0, start=0):
    if start < 0:
        x = x[-start:]
        start = 0
    n = min(len(x), len(y) - start)
    if n > 0:
        y[start : start + n, 0] += x[:n] * np.sqrt(1 - pan)
        y[start : start + n, 1] += x[:n] * np.sqrt(1 + pan)


def add(y, x, pan=0, when=0):
    layer(y, x, pan=pan, start=round(when * rate))


def click(y, when, pan, level, tones, roughness, lo, hi, decay):
    local = np.arange(0, min(1, max(max(v[1] for v in tones), decay) * 8), 1 / rate)
    a = sum(ring(local, f, d) * k for f, d, k in tones)
    noise = hiss(len(local), lo, hi)
    mix = (a + noise * roughness * np.exp(-local / decay)) * smooth(
        local, 0, min(0.0012, decay * 0.55)
    )
    add(y, pk(mix) * level, pan, when)


def bed(secs, moving, *, wheels=None):
    n = secs * rate
    t = np.arange(n) / rate
    y = np.zeros((n, 2))
    begin = 12.4
    motion = smooth(t, begin, begin + 18) ** 0.45 if not moving else np.ones_like(t)
    # The stationary carriage breathes quietly. A few little shifts of air move across the room.
    for pan in [-0.82, 0.82]:
        soft = hiss(n, 74, 212) * 0.085 + hiss(n, 270, 650) * 0.018 + hiss(n, 1100, 3800) * 0.004
        soft *= 1 + 0.21 * rough(t, 4.5) + 0.08 * rough(t, 0.84)
        add(y, soft, pan)
    add(y, hiss(n, 45, 119) * 0.105)
    for pan in [-0.65, 0.65]:
        window = hiss(n, 145, 370) * 0.028 + hiss(n, 480, 890) * 0.018 + hiss(n, 1000, 3800) * 0.008
        window *= 0.84 + 0.32 * rough(t, 3.0) + 0.14 * rough(t, 0.6)
        add(y, window * (1 - 0.47 * motion), pan)
    # Weight on the underframe and the low whir audible through the floor of an old wooden carriage.
    sway = 1 + 0.13 * rough(t, 3.65) + 0.055 * rough(t, 0.74)
    add(
        y,
        (0.28 * hiss(n, 38, 94) + 0.18 * hiss(n, 76, 148) + 0.093 * hiss(n, 129, 204))
        * sway
        * motion,
    )
    for pan in [-0.9, 0.9]:
        side = (
            0.09 * hiss(n, 70, 124)
            + 0.047 * hiss(n, 143, 250)
            + 0.026 * hiss(n, 310, 890)
            + 0.009 * hiss(n, 1010, 2700)
        )
        add(y, side * (1 + 0.16 * rough(t, 2.1) + 0.06 * rough(t, 0.5)) * motion, pan)
    add(
        y,
        0.04
        * np.sin(np.cumsum(2 * np.pi / rate * (45 + 14 * motion + 0.6 * rough(t, 1.4))))
        * (0.50 + 0.42 * rough(t, 4.1)),
    )
    # A single continuous stretch of wheel sound. The starting section accelerates into the normal pace.
    data = SOURCE.read_bytes()
    assert (
        hashlib.sha256(data).hexdigest()
        == "3319448a22e30ee1ca36a4c5ef98e14e062077b1c985ce166e80ebf6a0df30b5"
    )
    x, sr = sf.read(SOURCE)
    if wheels is not None:
        v = wheels(x, sr, t)
        srcgain = 1.0
    else:
        if moving:
            path = 7.15 + 0.861 * t
            srcgain = np.ones_like(t)
        else:
            velocity = 0.46 + 0.43 * smooth(t, 12, 31)
            path = 142.6 + np.cumsum(velocity) / rate
            srcgain = smooth(t, 13.3, 28) ** 0.73
        ix = path * sr
        i = ix.astype(int)
        v = x[i] + (x[i + 1] - x[i]) * (ix - i)
        del ix, i
    softened = filt(v, 58, 4200)
    # Keep the high double rhythm clear of the speaker's register but reduce mid-frequency boxiness.
    for center, q, strength in (
        [(471, 4, 0.46), (238, 7, 0.18)] if moving else [(544, 5, 0.34), (305, 5, 0.20)]
    ):
        b, a = sig.iirnotch(center, q, fs=rate)
        softened = (1 - strength) * softened + strength * sig.lfilter(b, a, softened)
    tone = 0.47 * softened + 0.69 * sig.sosfiltfilt(
        sig.butter(2, 210, fs=rate, btype="lowpass", output="sos"), softened
    )
    tone += 0.20 * sig.sosfiltfilt(
        sig.butter(2, 1200, fs=rate, btype="highpass", output="sos"), softened
    )
    env = np.interp(
        t, t[::480], gaussian_filter1d(np.sqrt((tone.reshape(-1, 480) ** 2).mean(axis=1)), 110)
    )
    tone = unit(tone / (env + 1e-4) ** 0.58) * srcgain
    # Short sidewall reflections with different paths on each side of the compartment.
    add(y, (0.273 if moving else 0.298) * tone, -0.04)
    for at, scale, pan in [
        (0.0076, 0.058, 0.89),
        (0.0122, 0.053, -0.93),
        (0.0212, -0.031, 0.65),
        (0.031, 0.028, -0.85),
        (0.0471, 0.021, 0.5),
    ]:
        add(y, filt(tone, 140, 2150) * scale, pan, at)
    # A muted wood-and-steel response reinforces actual paired impacts in the recording.
    top = filt(tone, 1000, 2700)
    env = np.sqrt(np.mean(top.reshape(-1, 240) ** 2, axis=1))
    guide = gaussian_filter1d(env, 1.7)
    hits, _ = sig.find_peaks(guide, distance=19, prominence=0.16 if moving else 0.13)
    for h in hits:
        when = h * 0.005
        scale = float(np.clip(guide[h] * 1.76, 0.24, 1.2))
        rnd = rng.uniform(0.965, 1.035)
        click(
            y,
            when,
            rng.uniform(-0.25, 0.25),
            (0.938 if moving else 1.01) * scale,
            [
                (82 * rnd, 0.065, 0.84),
                (121 * rnd, 0.043, 0.53),
                (204 * rnd, 0.028, 0.35),
                (455 * rnd, 0.015, 0.19),
            ],
            0.46,
            85,
            615,
            0.027,
        )
    # Small undercarriage impacts just as the train leaves, before the recording rises.
    if not moving:
        for start, gap, gain in [
            (13.6, 0.65, 0.45),
            (17.25, 0.43, 0.53),
            (19.96, 0.32, 0.56),
            (22.4, 0.246, 0.68),
            (24.4, 0.21, 0.60),
            (26.36, 0.18, 0.47),
        ]:
            for dt in [0, gap]:
                click(
                    y,
                    start + dt,
                    rng.uniform(-0.58, 0.25),
                    gain,
                    [(71, 0.083, 1), (135, 0.07, 0.6), (186, 0.047, 0.44), (301, 0.035, 0.31)],
                    0.44,
                    150,
                    1000,
                    0.04,
                )
    return y


def foyer(y, *, taps=True):
    # Boots, a gentle door close and a sliding catch before departure.
    for k, at in enumerate(
        [0.95, 1.63, 2.275, 2.90, 8.36, 8.945, 9.54, 28.8, 29.77, 33.66, 34.335, 35.2]
    ):
        p = (
            -0.70 + 0.2 * k
            if k < 4
            else (-0.21 + 0.15 * (k - 4) if k < 7 else 0.72 - 0.09 * (k - 7))
        )
        rnd = rng.uniform(0.74, 1.06)
        click(
            y,
            at,
            p,
            rnd * (0.37 if k < 7 else 0.67),
            [(83, 0.083, 0.67), (132, 0.048, 0.6), (222, 0.054, 0.31)],
            0.54,
            101,
            1000,
            0.045,
        )
        click(
            y,
            at + rng.uniform(0.085, 0.126),
            p,
            0.147 * rnd,
            [(184, 0.018, 0.42)],
            0.56,
            91,
            725,
            0.032,
        )
    click(
        y,
        10.14,
        0.54,
        1.28,
        [
            (62, 0.118, 0.87),
            (96, 0.102, 0.47),
            (155, 0.07, 0.44),
            (210, 0.060, 0.31),
            (330, 0.054, 0.3),
        ],
        0.35,
        104,
        830,
        0.048,
    )
    for at, vol in [(10.20, 0.54), (10.238, 0.29), (10.66, 0.46)]:
        click(
            y,
            at,
            0.57,
            vol,
            [(421, 0.023, 1), (786, 0.021, 0.76), (1274, 0.013, 0.28)],
            0.54,
            410,
            2323,
            0.032,
        )
    t = np.arange(rate * 7) / rate
    release = smooth(t, 0, 0.45) * np.exp(-t / 2.5) * (1 - smooth(t, 4.7, 7))
    steam = (
        hiss(len(t), 300, 1200) * 0.061
        + hiss(len(t), 630, 3500) * 0.044
        + hiss(len(t), 105, 520) * 0.092
    )
    add(y, steam * release * (1 + 0.24 * rough(t, 0.25)), -0.46, 10.91)
    # Close paper and the punch, then the soft metallic release of its spring.
    for at, level, span in [
        (36.84, 0.067, 0.27),
        (37.155, 0.043, 0.184),
        (37.82, 0.046, 0.18),
        (38.62, 0.052, 0.375),
    ]:
        t = np.arange(round(span * rate)) / rate
        rustle = hiss(len(t), 480, 3670) * (1 + 0.58 * rough(t, 0.012))
        add(y, rustle * level * np.sin(t / span * np.pi) ** 2, 0.36, at)
    for at, lv, d in [
        (37.345, 0.65, 1.2),
        (37.436, 2.8, 1),
        (37.448, 1.33, 0.9),
        (37.56, 0.94, 1.26),
        (37.583, 0.43, 1.09),
    ]:
        click(
            y,
            at,
            0.31,
            lv,
            [
                (386 * d, 0.03, 0.79),
                (1163 * d, 0.016, 0.88),
                (2148 * d, 0.022, 0.51),
                (3291 * d, 0.032, 0.41),
                (4811 * d, 0.012, 0.35),
            ],
            1.28,
            440,
            7400,
            0.0068,
        )
    # Two tentative taps on the glass as Pip arrives.
    if not taps:
        return
    for at, level in [(46.9, 0.96), (47.17, 0.72)]:
        click(
            y,
            at,
            -0.5,
            level,
            [(273, 0.029, 0.49), (638, 0.035, 0.72), (1125, 0.032, 0.5), (2279, 0.047, 0.13)],
            0.48,
            460,
            2150,
            0.011,
        )


def room(y):
    # Soft carriage reflections of the small details. High-pass to avoid boomy bass.
    o = y.copy()
    for j in (0, 1):
        impulse = np.zeros(int(0.35 * rate))
        for delay in [0.0034, 0.0061, 0.011, 0.017, 0.025, 0.031, 0.047]:
            impulse[int((delay + rng.uniform(0, 0.001)) * rate)] = rng.uniform(-0.09, 0.09)
        tt = np.arange(len(impulse)) / rate
        impulse = impulse + np.exp(-tt / 0.067) * rng.normal(0, 0.004, len(tt)) * smooth(
            tt, 0, 0.013
        )
        o[:, j] += sig.oaconvolve(impulse, filt(y[:, j], 96, 5200), mode="full")[: len(y)]
        o[:, j] = filt(o[:, j], 34, 7800, 2)
    return o


def opening_levels(t):
    """Additional breathing room for the three spoken cues."""
    vol = 1.08 + 0.68 * (1 - smooth(t, 11, 23))
    for start, end, db in [(3.8, 8.4, -1.7), (19.7, 28.1, -2.9), (37.8, 43.3, -3.6)]:
        vol *= 1 - (1 - 10 ** (db / 20)) * smooth(t, start - 0.7, start + 0.2) * (
            1 - smooth(t, end, end + 1.1)
        )
    return vol


def release(moving, output_dir, *, continuous_seconds=None, wheels=None):
    """Keep one unbroken take for a longer ride, or make the original sketches."""
    if continuous_seconds is not None:
        if not moving or not (30 <= continuous_seconds <= 260 or wheels is not None):
            raise ValueError("Choose 30–260 seconds of the moving carriage recording")
        seconds = continuous_seconds
    else:
        seconds = 66 if moving else 60
    y = bed(seconds, moving, wheels=wheels)
    if not moving:
        foyer(y)
    t = np.arange(len(y)) / rate
    o = room(y)
    gain = 0.048 / np.sqrt(np.mean(o[int(rate * 25) :] ** 2))
    o *= gain
    if not moving:
        o *= opening_levels(t)[:, None]
        o *= ((0.15 + 0.85 * smooth(t, 0.0, 1.12)) * (1 - smooth(t, 57.1, 60)))[:, None]
    elif continuous_seconds is None:
        # Equal power overlap at matching rail joints to keep the long interior ambience seamless.
        targ = round(rate * 60)
        ramp = np.linspace(0, np.pi / 2, len(o) - targ)[:, None]
        o[: len(ramp)] = o[: len(ramp)] * np.sin(ramp) + o[targ:] * np.cos(ramp)
        o = o[:targ]
    print(
        "travel" if moving else "opening",
        "max",
        abs(o).max(),
        "rms",
        np.std(o),
        "20-ms crest maximum",
        np.max(np.std(o.reshape(-1, 960, 2), axis=1)),
        flush=True,
    )
    sf.write(output_dir / ("travel.wav" if moving else "opening.wav"), o, rate, subtype="PCM_24")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Rebuild both one-minute stereo studies in 24-bit WAV format."
    )
    parser.add_argument("output_dir", type=Path, help="Folder to receive the two WAV files")
    out = parser.parse_args().output_dir
    out.mkdir(exist_ok=True, parents=True)
    for moving in (True, False):
        release(moving, out)
