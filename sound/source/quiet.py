"""B20. A quiet window seat with events driven by the wheel recording.

Call render(path) to make the stereo master. All timing uses the clock in the
window renderer. The viaduct is across the water, so there is no crossing cue.
"""

from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from typing import NamedTuple

import numpy as np
import soundfile as sf
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, sosfilt


class Joint(NamedTuple):
    """One measured wheel impact and the times the loose brass makes contact."""

    at: float
    pan: float
    strength: float
    latch: tuple[float, ...]


LATCH = ((0.031, 0.012), (0.085, 0.006), (0.121, 0.0026))


def render(path, *, onward=False):
    """Write the stereo master and return its cues for the carriage animation."""
    kit = run_path(str(Path(__file__).with_name("mix.py")))
    # Use the uncompressed version of the steady ride and its original
    # recording. A fresh kit keeps the result independent of other renders.
    with TemporaryDirectory() as directory:
        kit["release"](True, Path(directory), continuous_seconds=90 if onward else None)
        y, rate = sf.read(Path(directory) / "travel.wav")
    seconds = 90 if onward else 60
    assert rate == 48000 and y.shape == (seconds * rate, 2)
    t = np.arange(len(y)) / rate
    smooth = kit["smooth"]
    add = kit["add"]
    click = kit["click"]
    rng = np.random.default_rng(2276)

    def band(x, lo, hi):
        return sosfilt(butter(3, [lo, hi], btype="bandpass", fs=rate, output="sos"), x)

    # Very small air changes at the lip of the inlet. A slight lift in the
    # side channel and rolled-off reflections when we are alongside the firs.
    water = smooth(t, 9.7, 16.2) * (1 - smooth(t, 40.1, 47.6))
    if onward:
        water += smooth(t, 62.7, 69.6) * (1 - smooth(t, 83.5, 89.7))
    trees = 1 - water
    mono = y.mean(axis=1)
    bright = band(mono, 825, 3300)
    for delay, pan, scale in [
        (0.069, 0.83, 0.14),
        (0.098, 0.6, 0.096),
        (0.123, -0.38, 0.058),
    ]:
        add(y, band(mono, 131, 1590) * (0.22 + 0.78 * trees) * scale, pan, delay)
    for side in (-0.86, 0.86):
        draft = (
            kit["hiss"](len(t), 250, 890) * 0.0017
            + kit["hiss"](len(t), 850, 3400) * 0.00062
        )
        draft *= (0.34 + 0.69 * water) * (0.84 + 0.19 * kit["rough"](t, 2.3))
        add(y, draft, side)
    # Locate the actual rail impacts in the finished travel mix, to within
    # five milliseconds. No extra rhythmic regularity over the source sound.
    level = gaussian_filter1d(np.std(bright.reshape(-1, 240), axis=1), 0.87)
    joints = []
    targets = [
        (5.17, -0.6, 0.024),
        (15.94, 0.54, 0.038),
        (31.51, 0.78, 0.027),
        (41.32, -0.61, 0.030),
        (47.66, 0.51, 0.037),
        (56.91, -0.59, 0.025),
    ]
    if onward:
        targets.extend([(68.55, 0.46, 0.026), (83.21, -0.62, 0.029)])
    for target, pan, volume in targets:
        i = round(target * 200)
        hit = (i - 47 + np.argmax(level[i - 47 : i + 47])) / 200
        key = rng.uniform(0.89, 1.12)
        click(
            y,
            hit + 0.008,
            pan,
            volume,
            [
                (96 * key, 0.062, 1),
                (199 * key, 0.052, 0.56),
                (365 * key, 0.036, 0.24),
                (883, 0.017, 0.11),
            ],
            0.28,
            102,
            1342,
            0.024,
        )
        # Use the same clock for the brass on the sill and its diminishing taps.
        # Leave the later joint under the grazing scene to the wood alone.
        taps = LATCH if target == 15.94 or (target == 47.66 and not onward) else ()
        joints.append(
            Joint(float(hit), pan, volume, tuple(float(hit + dt) for dt, _ in taps))
        )
        if taps:
            for dt, gain in taps:
                click(
                    y,
                    hit + dt,
                    0.59,
                    gain,
                    [(496, 0.045, 0.69), (987, 0.031, 0.57), (2382, 0.043, 0.15)],
                    0.17,
                    750,
                    3700,
                    0.005,
                )
        if target == 41.32:
            for dt, gain in [(0.02, 0.0087), (0.118, 0.0045)]:
                click(
                    y,
                    hit + dt,
                    -0.64,
                    gain,
                    [(791, 0.12, 0.65), (1714, 0.067, 0.22), (2802, 0.143, 0.15)],
                    0.14,
                    1400,
                    4200,
                    0.004,
                )
    # Broad early reflections, with no final limiter pumping on wheel pairs.
    y *= 0.96
    y *= (smooth(t, 0, 0.36) * (1.0 - smooth(t, seconds - 0.8, seconds)))[:, None]
    if not np.isfinite(y).all() or np.max(np.abs(y)) > 0.75:
        raise ValueError("Check the carriage mix before encoding")
    sf.write(path, y, rate, subtype="PCM_24")
    return joints
