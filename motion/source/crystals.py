"""B19 and B28. Small sounds made on the inner face of the window."""

import numpy as np
from scipy.signal import butter, sosfilt


def crystals(detail, rate, rng):
    """Place a glass strike or a little filtered air into a stereo stem."""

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

    return air, glass, tap


def room(detail):
    """Short reflections from timber and a quieter opposite wall at 48 kHz."""
    out = detail.copy()
    for ms, vol in [(12, 0.16), (29, 0.1), (48, 0.094), (76, 0.053), (118, 0.037)]:
        delay = ms * 48
        out[delay:] += detail[:-delay, ::-1] * vol
    return out
