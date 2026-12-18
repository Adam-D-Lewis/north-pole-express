"""One room, changing acoustics and two matched wheel edits.

The recording slows down and picks up speed again. Cue positions below are in
seconds from the start of the ten-minute film, never section-relative. Supply
the same passage intervals to the picture and the sound.
"""

from functools import partial
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, sosfilt

HERE = Path(__file__).resolve().parent
RATE = 48000
LENGTH = 600
CUTS = (230.76, 422.02)
STARTS = (7.15, 53.81, 3.50)
# Rate relative to the original. Slip each edit into a pair of overlapping
# rhythms. The first 90 seconds keep the timing of B24.
RATES = (
    (
        (0, 0.861),
        (90, 0.861),
        (119, 0.88),
        (148, 0.83),
        (155, 0.826),
        (168, 0.889),
        (182, 1.04),
        (204, 1.096),
        (230, 1.054),
    ),
    (
        (230, 0.819),
        (260, 0.855),
        (279, 0.875),
        (307, 0.937),
        (323, 0.996),
        (338, 1.005),
        (364, 0.898),
        (377, 0.856),
        (391, 0.946),
        (410, 1.061),
        (423, 1.081),
    ),
    (
        (423, 0.816),
        (438, 0.82),
        (465, 0.85),
        (509, 0.87),
        (535, 0.892),
        (547, 0.923),
        (574, 1.033),
        (591, 1.098),
        (600, 1.097),
    ),
)
# The third take begins under the last moorings. In B29 the locomotive
# opens up as the ice appears. Keep the original rate across the edit
# itself and change only the wheels, before adding the room and the knocks.
BODO_RATES = (
    *RATES[:2],
    (
        (423, 0.816),
        (423.1, 0.816),
        (429.5, 1.185),
        (466, 1.197),
        (491, 0.86),
        *RATES[2][3:],
    ),
)
# Follow the last of the timber piers on the same take. Let the wheels
# gather speed again as our own coach reaches the incline. There is open
# water where the ten-minute recording would have the next tunnel.
ASCENT_RATES = (
    *BODO_RATES[:2],
    (
        *BODO_RATES[2][:3],
        (455, 1.192),
        (469, 1.305),
        (495, 1.58),
        (511, 0.87),
        *RATES[2][4:],
    ),
)
# The local period of a full group of wheel hits in rail.ogg. Measured by
# autocorrelation of the smoothed 820–3470 Hz amplitude envelope.
PERIOD = (
    (0, 1.20),
    (15, 1.19),
    (40, 1.20),
    (60, 1.23),
    (80, 1.26),
    (96, 1.28),
    (114, 1.33),
    (126, 1.41),
    (138, 1.48),
    (150, 1.57),
    (166, 1.65),
    (175, 1.65),
    (186, 1.60),
    (201, 1.54),
    (218, 1.59),
    (234, 1.57),
    (241, 1.57),
)


def path(i, t, rates=RATES):
    x, y = zip(*rates[i])
    integral = PchipInterpolator(x, y).antiderivative()
    return STARTS[i] + integral(t) - integral(x[0])


def smooth(x, a, b):
    u = np.clip((x - a) / (b - a), 0.0, 1.0)
    return u * u * (3 - 2 * u)


def pace(t, rates=RATES):
    """Fraction of B24 speed for the camera and the flakes near the glass."""
    t = np.asarray(t, dtype=float)
    period = PchipInterpolator(*zip(*PERIOD))
    ratio = np.ones_like(t)
    for i, (a, b) in enumerate(zip((0, *CUTS), (*CUTS, LENGTH))):
        section = (t >= a - 4) & (t < b + 4)
        u = t[section]
        source = path(i, u, rates)
        rate = PchipInterpolator(*zip(*rates[i]))(u)
        velocity = 1.462 * rate / period(source)
        alpha = smooth(u, a - 4, a + 4) if i else smooth(u, 90, 113)
        ratio[section] += alpha * (velocity - ratio[section])
    return ratio


def wheels(x, sr, t, *, rates=RATES):
    # The offsets minimize disagreement of the wheel envelopes in three
    # bands around each cut. Match the levels before the equal-power blend.
    y = np.zeros_like(t)
    overlap = 1.18
    # Normalise over several wheel groups, preserving individual dynamics.
    level = np.sqrt((x[: 240 * sr].reshape(-1, 441) ** 2).mean(axis=1))
    scale = gaussian_filter1d(level, 260)
    scale = (0.18 / np.maximum(scale, 0.09)) ** 0.82
    times = np.arange(len(scale)) * 0.01
    for i, (a, b) in enumerate(zip((0, *CUTS), (*CUTS, LENGTH))):
        start = max(0, round((a - overlap) * RATE))
        end = min(len(t), round((b + overlap) * RATE))
        for j in range(start, end, 10 * RATE):
            k = min(j + 10 * RATE, end)
            u = t[j:k]
            at = path(i, u, rates)
            f = at * sr
            ix = f.astype(int)
            if ix[0] < 0 or ix[-1] + 1 >= len(x):
                raise ValueError("Edit outside the field recording")
            gain = np.interp(at, times, scale)
            if i:
                gain *= np.sin(0.5 * np.pi * smooth(u, a - overlap, a + overlap))
            if i < 2:
                gain *= np.cos(0.5 * np.pi * smooth(u, b - overlap, b + overlap))
            y[j:k] += gain * (x[ix] + (x[ix + 1] - x[ix]) * (f - ix))
    return y


def recording(folder, *, rates=RATES):
    """Print the full-length B20 room and underframe to a 24-bit intermediate."""
    kit = run_path(str(HERE / "mix.py"))
    kit["release"](
        True, folder, continuous_seconds=LENGTH, wheels=partial(wheels, rates=rates)
    )


# The visible masonry and the returning wheel sound share these times.
# Short cuts and two snow galleries never go fully dark. The longer
# passage is open at each end beneath sheltering arches.
TUNNELS = (
    (90.0, 96.1),
    (111.9, 120.6),
    (273.3, 279.5),
    (312.0, 338.0),
    (397.5, 405.0),
    (447.25, 450.1),
    (549.8, 552.6),
)
GALLERIES = ((246.5, 250.3), (258.3, 260.2), (304.3, 312.25), (337.75, 345.8))
WATER = (
    (9.7, 47.6),
    (62.7, 89.7),
    (94.8, 112.8),
    (342.0, 359.0),
    (365.0, 388.7),
    (401.0, 449.0),
    (552.0, 592.0),
)
BRIDGES = (
    (97.3, 98.2),
    (165.7, 166.5),
    (380.4, 381.35),
    (419.5, 420.3),
    (593.5, 594.4),
)
OPEN_WATER = {"tunnels": TUNNELS[:5], "water": (*WATER[:5], (401.0, 512.0))}


def envelope(t, spans, ease):
    y = np.zeros_like(t)
    for a, b in spans:
        i, j = np.searchsorted(t, (a - ease, b + ease))
        u = t[i:j]
        y[i:j] = np.maximum(
            y[i:j], smooth(u, a - ease, a + ease) * smooth(u, b + ease, b - ease)
        )
    return y


def strikes(y, kit, level):
    """Snap the animated impulses to the actual rail clacks (5 ms steps)."""
    q = run_path(str(HERE / "quiet.py"))
    click = kit["click"]
    rng = np.random.default_rng(2276)
    joints = []
    # Wait a minute or more between hinges. Reserve the sharper bumps for
    # crossing the bridge decks and the catch near the clock tower.
    brass = (15.94, 165.96, 380.68, 550.8)
    ceramic = (41.32, 201.7, 419.7)
    cues = [
        (5.17, -0.60, 0.024),
        (15.94, 0.54, 0.038),
        (31.51, 0.78, 0.027),
        (41.32, -0.61, 0.030),
        (47.66, 0.51, 0.037),
        (56.91, -0.59, 0.025),
        (68.55, 0.46, 0.026),
        (83.21, -0.62, 0.029),
    ]
    for at in (
        97.68,
        113.1,
        131.9,
        146.24,
        165.96,
        181.7,
        201.7,
        214.13,
        229.03,
        245.76,
        253.3,
        267.95,
        287.63,
        304.83,
        318.15,
        339.85,
        352.8,
        370.2,
        380.68,
        400.81,
        419.7,
        434.1,
        452.5,
        474.4,
        481.98,
        494.26,
        516.8,
        529.18,
        539.69,
        550.8,
        573.4,
        593.8,
    ):
        pan = rng.choice([-1, 1]) * rng.uniform(0.42, 0.82)
        energy = 0.038 if at in brass else rng.uniform(0.020, 0.0325)
        cues.append((at, float(pan), energy))
    for target, pan, strength in cues:
        span = 47 if target < 90 else (83 if target in brass else 126)
        i = round(target * 200)
        hit = (i - span + np.argmax(level[i - span : i + span])) / 200
        taps = q["LATCH"] if target in brass else ()
        joints.append(
            q["contact"](
                y,
                click,
                hit,
                pan,
                strength,
                rng.uniform(0.89, 1.12),
                taps,
                target in ceramic,
            )
        )
    return joints


def band(x, lo, hi):
    return sosfilt(butter(3, [lo, hi], btype="bandpass", fs=RATE, output="sos"), x)


def render(path, bed=None, *, tunnels=TUNNELS, water=WATER, bridges=BRIDGES):
    """Print a dry stereo master. Add the close latch after simulating motion."""
    kit = run_path(str(HERE / "mix.py"))
    if bed is None:
        with TemporaryDirectory() as directory:
            recording(Path(directory))
            return render(
                path,
                Path(directory) / "travel.wav",
                tunnels=tunnels,
                water=water,
                bridges=bridges,
            )
    y, rate = sf.read(bed)
    if y.shape != (LENGTH * RATE, 2) or rate != RATE:
        raise ValueError("Expected the full-length 48 kHz stereo carriage bed")

    # Slow room changes can be evaluated once per millisecond.
    t = np.arange(LENGTH * 1000) / 1000
    cut = envelope(t, tunnels, 0.94)
    cover = envelope(t, GALLERIES, 0.83) * (1.0 - cut)
    lake = envelope(t, water, 3.51) * (1.0 - cut)
    span = envelope(t, bridges, 0.46)
    add = kit["add"]
    mono = y.mean(axis=1)
    bright = band(mono, 825, 3300)
    level = gaussian_filter1d(np.std(bright.reshape(-1, 240), axis=1), 0.87)
    del bright

    # One set of early reflections. As an arch passes overhead the later
    # arrivals are closer, darker, and weighted toward the pane on our right.
    def stretch(v):
        return np.repeat(v, 48)

    reflected = band(mono, 131, 1590) * stretch(1.0 - 0.78 * lake - 0.54 * cut)
    for delay, pan, scale in [
        (0.069, 0.83, 0.14),
        (0.098, 0.60, 0.096),
        (0.123, -0.38, 0.058),
    ]:
        add(y, reflected * scale, pan, delay)
    del reflected
    # Train on steel, then back on ballast. Keep the lower octave restrained.
    add(y, band(mono, 62, 183) * stretch(span * 0.16), 0.23, 0.021)
    tunnelled = band(mono, 87, 1270) * stretch(cut + 0.49 * cover)
    for delay, pan, scale in [
        (0.0168, 0.91, 0.175),
        (0.0275, -0.81, 0.124),
        (0.045, 0.65, -0.101),
        (0.0672, -0.47, 0.084),
        (0.089, 0.42, 0.066),
        (0.123, 0.92, 0.049),
        (0.155, -0.65, -0.035),
        (0.203, 0.63, 0.028),
    ]:
        add(y, tunnelled * scale, pan, delay)
    del tunnelled
    y *= stretch(1.0 - 0.058 * cut - 0.02 * cover)[:, None]
    for side in (-0.86, 0.86):
        draft = (
            kit["hiss"](len(y), 250, 890) * 0.0017
            + kit["hiss"](len(y), 850, 3400) * 0.00062
        )
        draft *= stretch(
            (0.34 + 0.69 * lake + 0.18 * cover) * (0.84 + 0.19 * kit["rough"](t, 2.3))
        )
        add(y, draft, side)
    del draft
    joints = strikes(y, kit, level)
    y *= 0.96
    for count, end in [(0.43, False), (1.7, True)]:
        ramp = np.linspace(0.0, 1.0, round(RATE * count))
        ramp = smooth(ramp, 0, 1)[:, None]
        if end:
            y[-len(ramp) :] *= ramp[::-1]
        else:
            y[: len(ramp)] *= ramp
    if not np.isfinite(y).all() or np.max(abs(y)) > 0.75:
        raise ValueError("Check the carriage levels")
    sf.write(path, y, RATE, subtype="PCM_24")
    return joints


def crossings(path, engines, deck=None, *, deck_end=None):
    """Place quiet exhaust across the valley after deriving the ride.

    The far engine must never fire a local bump detector. Add it to the
    completed cabin mix, preserving every sample outside these intervals.
    """
    rng = np.random.default_rng(80532)
    with sf.SoundFile(path, "r+") as master:
        if (master.samplerate, master.channels, len(master)) != (
            RATE,
            2,
            RATE * LENGTH,
        ):
            raise ValueError("Expected the full 48 kHz carriage master")

        def write(i, samples):
            if not np.isfinite(samples).all() or np.max(abs(samples)) > 0.75:
                raise ValueError("Check the passing engine levels")
            master.seek(i)
            master.write(samples)

        def hiss(n, lo, hi):
            filtered = band(rng.normal(size=n), lo, hi)
            return filtered / filtered.std()

        for emitted, arrival, turns, cutoff in engines:
            i = round(emitted[0] * RATE)
            master.seek(i)
            y = master.read(round(emitted[-1] * RATE) - i)
            t = (i + np.arange(len(y))) / RATE
            # Four soft beats per revolution of the main drivers. Vary
            # their colour a little on each stroke. The first returns come
            # from the far bank, then the much closer carriage wall.
            phase = 4 * np.interp(t, arrival, turns)
            pulse = phase - np.floor(phase)
            breath = (1.0 - np.exp(-pulse * 13)) * np.exp(-pulse * 4.06)
            breath *= (
                0.83
                + 0.09 * np.sin(0.5 * np.pi * phase)
                + 0.12 * np.cos(np.pi * phase)
                + 0.081 * np.sin(3.1 * t)
            )

            n = len(t)
            source = (
                0.72 * hiss(n, 95, 309)
                + 0.61 * hiss(n, 255, 811)
                + 0.25 * hiss(n, 782, 1636)
            ) * breath
            source = band(source, 80.0, 1321.0)
            source += 0.26 * np.roll(source, 3547) + 0.17 * np.roll(source, 5936)
            level = smooth(t, emitted[0] + 2.0, emitted[0] + 14.0) * smooth(
                t, cutoff + 0.22, cutoff - 1.08
            )
            layer = source * level
            y[:, 1] += layer * 0.0312
            y[:, 0] += (
                0.82 * np.roll(layer, 19) + 0.16 * np.roll(layer, 1253)
            ) * 0.0267
            write(i, y)

        # A low wooden resonance from the timbers under our own wheels.
        if deck is None:
            return
        end = TUNNELS[2][0] if deck_end is None else deck_end
        i = round((deck - 1) * RATE)
        master.seek(i)
        y = master.read(round((end + 1) * RATE) - i)
        t = (i + np.arange(len(y))) / RATE
        level = smooth(t, deck - 0.5, deck + 0.5) * smooth(t, end + 0.16, end - 0.5)
        bass = band(y.mean(axis=1), 65.0, 167.0)
        y += (0.112 * np.roll(bass, 992) - 0.062 * np.roll(bass, 1854))[
            :, None
        ] * level[:, None]
        write(i, y)
