"""Train and effects by default, with an optional conductor mix. Audio is 48 kHz stereo.
Reuses the project's earlier sound design and Ural-66's CC0 carriage recording.
The short rehearsal voice files can be replaced by seven mono recordings.
"""

import argparse
import sys, os
import numpy as np
import soundfile as sf
import scipy.signal as sig
from pathlib import Path
from math import pi

project = Path(os.getenv("NPE_PROJECT", Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(project / "sound" / "source"))
import mix as rail

R = 48000
rng = np.random.default_rng(528746)
T = np.arange(60 * R) / R


def clock(n):
    return np.arange(round(n * R)) / R


def norm(y):
    return y / max(0.00000001, np.std(y))


def band(y, a, b, k=2):
    return sig.sosfilt(sig.butter(k, [a, b], btype="bandpass", fs=R, output="sos"), y)


def add(y, x, at, p=0.0):
    rail.add(y, x, p, at)


def envelope(t, a, b):
    return rail.smooth(t, a, b)


def room(x, span, early, damp=0.064):
    impulse = np.zeros(round(R * span))
    t = np.arange(len(impulse)) / R
    tail = norm(band(rng.normal(size=len(t)), 136, 3820))
    impulse = tail * envelope(t, early, early * 2.1) * np.exp(-t / (span * 0.168))
    impulse /= np.linalg.norm(impulse)
    for i in range(8):
        dt = early * (1.24 + 0.212 * i) + rng.uniform(-0.003, 0.004)
        impulse[int(dt * R)] += rng.uniform(-0.7, 0.67) * np.exp(-dt / damp)
    return sig.oaconvolve(x, impulse)


def chime(target, t0, f, a, p, tail=0.52, bright=0.36):
    t = clock(tail * 5.12)
    o = np.zeros(len(t))
    for ratio, am, life in [
        (1.0, 1.0, 1.0),
        (1.0036, 0.41, 0.818),
        (2.0107, bright, 0.468),
        (2.782, 0.177, 0.237),
        (4.128, 0.086, 0.171),
    ]:
        o += am * np.sin(2 * pi * f * ratio * t + rng.uniform(-0.7, 0.7)) * np.exp(-t / (tail * life))
    o *= envelope(t, 0.0, 0.0174) * envelope(t, tail * 5.12, tail * 4.21)
    add(target, o * a, t0, p)
    add(target, room(o, tail * 1.51, 0.009) * a * 0.228, t0, -p * 0.48)


def studio():
    if not Path("audio/opening.wav").exists():
        original = rail.click

        def click(y, when, pan, *args):
            if 46.88 < when < 47.19:
                pan = 0.442
            original(y, when, pan, *args)

        rail.click = click
        rail.release(True, Path("audio"))
        rail.release(False, Path("audio"))
        rail.click = original
    y, sf_rate = sf.read("audio/opening.wav")
    assert sf_rate == R and y.shape == (60 * R, 2)
    # The distant station bell and an answering harmonic, gently damped by the glass.
    chime(y, 1.693, 523.248, 0.0154, 0.292, 0.801, 0.184)
    chime(y, 2.436, 783.96, 0.0087, 0.315, 0.655, 0.141)
    chime(y, 10.852, 523.248, 0.0125, 0.39, 1.19, 0.184)
    # A quartz-like sound grows with the fern. No continuous score.
    magic = np.zeros_like(y)
    for a, hz, level, pan, rt in [
        (40.827, 1046.5, 0.0086, 0.616, 0.62),
        (41.224, 1571.0, 0.0057, 0.49, 0.68),
        (41.903, 2093.0, 0.0067, 0.51, 0.57),
        (42.249, 1318.5, 0.0135, 0.52, 0.571),
        (43.707, 1174.67, 0.00712, 0.396, 0.484),
        (44.208, 1568.0, 0.0064, 0.304, 0.34),
        (45.048, 1760.0, 0.0064, 0.281, 0.42),
        (45.642, 2349.3, 0.0054, 0.252, 0.56),
        (46.221, 1975.53, 0.0066, 0.325, 0.42),
        (47.268, 1318.5, 0.016, 0.353, 0.615),
        (47.406, 2093.0, 0.0075, 0.339, 0.61),
        (48.818, 987.77, 0.026, 0.313, 0.334),
        (48.904, 1975.53, 0.013, 0.336, 0.427),
        (49.547, 1318.5, 0.0076, 0.314, 0.198),
        (51.514, 1760, 0.0047, 0.551, 0.31),
        (53.077, 2093.0, 0.01, 0.489, 0.552),
        (53.459, 1568.0, 0.007, 0.51, 0.77),
        (54.188, 1046.5, 0.009, 0.546, 1.16),
    ]:
        chime(magic, a, hz, level, pan, rt)
    for j in range(12):
        # Hoofbeats in two pairs. They cross the stereo image with the pom-pom.
        t0 = 50.11 + j / 4.14
        pan = 0.31 - j * 0.098
        for k in range(2):
            at = t0 + k * 0.063
            f = 874.0 + 62.0 * k + 23.0 * (j % 2)
            t = clock(0.169)
            taps = (
                np.sin(t * 2 * pi * f) * 0.71
                + np.sin(t * 2 * pi * f * 2.377) * 0.37
                + 0.67 * norm(band(rng.normal(size=len(t)), 877, 5218))
            )
            taps *= np.exp(-t / 0.021) * envelope(t, 0, 0.002)
            add(magic, taps * (0.031 if k == 0 else 0.019), at, pan)
    for a, span, p, amp in [
        (41.026, 1.314, 0.622, 0.0036),
        (43.62, 2.54, 0.36, 0.0026),
        (48.6, 0.49, 0.385, 0.0035),
        (53.614, 0.763, 0.66, 0.0032),
    ]:
        t = clock(span)
        soft = norm(band(rng.normal(size=len(t)), 2580, 6731))
        add(magic, amp * soft * (0.72 + 0.34 * np.cos(12 * t)) * np.sin(pi * t / span) ** 2, a, p)
    y += magic
    return y


def conductor():
    bus = np.zeros((60 * R, 2))
    timings = [
        (4.008, -0.301, 0.065),
        (5.782, -0.282, 0.0655),
        (20.08, 0.12, 0.073),
        (22.109, 0.13, 0.073),
        (25.459, 0.14, 0.074),
        (38.061, 0.345, 0.066),
        (39.247, 0.341, 0.068),
    ]
    for j, (at, p, level) in enumerate(timings):
        data = Path(__file__).parent / "voice" / f"line{j}.wav"
        if not data.exists():
            data = Path("audio") / data.name
        x, r = sf.read(data)
        if x.ndim == 2:
            x = x.mean(1)
        # Slow tape speed adds a little weight to the synthetic guide.
        x = sig.resample_poly(x, round(R * 1.049), r)
        x = band(x, 102 if j < 5 else 84, 3690 if j < 2 else 5150 if j < 5 else 9471, 2)
        x += band(x, 148.0, 418.0) * 0.265
        x = norm(x)
        x = norm(np.tanh(0.436 * x))
        x *= level
        x[:280] *= np.linspace(0, 1, 280)
        x[-760:] *= np.linspace(1, 0, 760)
        add(bus, x, at, p)
        span, early, amount = [(0.981, 0.041, 0.198), (0.533, 0.013, 0.175), (0.351, 0.011, 0.088)][
            0 if j < 2 else 1 if j < 5 else 2
        ]
        for k in range(2):
            q = room(x, span, early)
            q *= amount
            bus[round(R * at) : round(R * at) + len(q), k] += q
    return bus


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-conductor", action="store_true")
    args = parser.parse_args()
    y = studio()
    mixes = [("ambience", y)]
    if args.with_conductor:
        mixes.append(("rehearsal", y + conductor()))
    for name, track in mixes:
        o = np.tanh(1.141 * track)
        print(name, np.round(np.std(o), 4), np.max(abs(o)))
        sf.write("audio/" + name + ".wav", o, R, subtype="PCM_24")
