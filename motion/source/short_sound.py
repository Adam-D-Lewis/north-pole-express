"""Sound for the six-minute cut. All stems are uncompressed until delivery."""

from runpy import run_path

import numpy as np
import soundfile as sf
from bodo import START as PIER
from rails import PASSAGE
from short_route import CLOUD, END, EXIT, HARBOUR, MOUTH, SHORE
from window_seat import ROOT

RATE = 48_000
SOURCE = ROOT / "sound/source"
SMOOTH = PASSAGE["smooth"]
CROSSING = CLOUD - HARBOUR


def sample(t):
    return round(t * RATE)


def section(path, at, span):
    x, sr = sf.read(path, start=sample(at), frames=sample(span))
    if sr != RATE or x.shape != (sample(span), 2):
        raise ValueError(f"Wrong rate or duration in {path}")
    return x


def wheels(work):
    """Print both sides of the new tunnel on a shared, continuous bed.

    The two passages use the same wheel rates until after the pier. Keep
    the full recordings either side of the edits, including their pre-roll.
    """
    from last_stop import soundtrack

    print("Wheels, tunnel and flight", flush=True)
    folder = work / "wheels"
    folder.mkdir(exist_ok=True)
    PASSAGE["recording"](folder, rates=PASSAGE["ASCENT_RATES"])
    track = folder / "rolling.wav"
    joints = PASSAGE["render"](
        track,
        folder / "travel.wav",
        tunnels=(
            (MOUTH - SHORE, EXIT - SHORE),
            (PIER + MOUTH - HARBOUR, PIER + EXIT - HARBOUR),
        ),
        water=(*PASSAGE["WATER"][:2], (401.0, 515.0)),
        bridges=(),
    )
    bed, rate = sf.read(track)
    run_path(str(SOURCE / "latch.py"))["add_latches"](bed, joints)
    sf.write(track, bed, rate, subtype="PCM_24")
    del bed
    soundtrack(track, folder / "flight.wav", "B31")
    print("Tracks and engine complete", joints[1], flush=True)


def overlap(y, x, offset, start, end, shared=0.0):
    """Join on the global clock. Account for correlated wheels in the cloud."""
    a, b = sample(start), sample(end)
    t = np.arange(b - a) / RATE
    u = SMOOTH(t, 0, end - start)[:, None] * np.pi / 2
    left, right = np.cos(u), np.sin(u)
    src = a - sample(offset)
    count = min(len(x) - src, len(y) - a)
    if src < 0 or b - a > count:
        raise ValueError("Incomplete sound overlap")
    piece = x[src : src + count]
    y[a:b] = (left * y[a:b] + right * piece[: b - a]) / np.sqrt(
        1 + 2 * left * right * shared
    )
    y[b : a + count] = piece[b - a :]


def approach(t):
    """From the quick flight rhythm back to one wheel group per rail length.

    The first part is in phase with the B31 master. Under cover of the
    cloud the track spacing settles on B33's ordinary cruising interval.
    Keep the field recording moving *forward* as our train brakes.
    """
    from polar_track import pace
    from scipy.interpolate import PchipInterpolator
    from window_seat import SPEED

    rates = PASSAGE["ASCENT_RATES"]
    period = PchipInterpolator(*zip(*PASSAGE["PERIOD"]))
    speed = PchipInterpolator(*zip(*rates[2]))
    source = PIER + CROSSING
    give = 1.625
    clock = np.arange(give, max(give, t.max()) + 0.003, 0.001)
    # The rate of this recording varies by location. Integrate in short
    # pieces so a change of source cadence does not change the train speed.
    base = PASSAGE["path"](2, source + give, rates)
    slope = speed(source + clock)
    w = SMOOTH(clock, give, 8.3)
    f = pace(clock) / (1.462 * SPEED)
    x = base + clock - give
    for _ in range(5):
        dx = (1 - w) * slope + w * f * period(x)
        x = base + np.r_[0, np.cumsum((dx[1:] + dx[:-1]) * 0.0005)]
    y = np.interp(t, clock, x)
    before = t < give
    y[before] = PASSAGE["path"](2, source + t[before], rates)
    return y


def pickup(x, sr, t):
    """Keep the recorded knocks bright until the last slow pairs take over."""
    from polar_track import pace

    read = approach(t) * sr
    ix = read.astype(int)
    a = x[ix] + (x[ix + 1] - x[ix]) * (read - ix)
    a *= SMOOTH(pace(t), 1.54, 5.89) ** 2.15
    return a


def underframe(kit):
    """The last few seconds of steel on steel, a sigh and the brass latch."""
    from departure import START
    from polar_track import STOP, last_joint

    rng = np.random.default_rng(337)
    rolling = kit["room"](kit["bed"](34, True, wheels=pickup))
    rolling *= 0.0468 / rolling[sample(2) : sample(19)].std()
    t = np.arange(len(rolling)) / RATE
    rolling *= (1 - SMOOTH(t, 22.18, STOP) ** 1.18)[:, None]
    y = np.zeros((sample(39), 2))
    y[: len(rolling)] = rolling
    # A pair passes under the seat at each of the measured suspension
    # contacts. The near wheel is second in this direction.
    for start, gap, level in [
        (26.36, 0.18, 0.036),
        (24.4, 0.21, 0.041),
        (22.4, 0.246, 0.047),
        (19.96, 0.32, 0.044),
        (17.25, 0.43, 0.043),
        (13.6, 0.65, 0.039),
    ]:
        at = STOP + START - start
        for dt, gain, pan in [(-gap, 0.77, 0.12), (0, 1, -0.11)]:
            tone = rng.uniform(0.96, 1.041)
            kit["click"](
                y,
                at + dt,
                pan,
                gain * level,
                [
                    (71 * tone, 0.083, 1.0),
                    (135 * tone, 0.07, 0.60),
                    (186 * tone, 0.047, 0.44),
                    (301, 0.035, 0.31),
                ],
                0.44,
                150,
                1000,
                0.04,
            )
    # Soft friction in the brake shoes. The two modes drift past each
    # other as the train takes the last few feet, then drop away.
    u = np.arange(sample(11)) / RATE
    touch = SMOOTH(u, 0, 5.218) * (1 - SMOOTH(u, 9.187, 10.76))
    for pan in (-0.762, 0.703):
        flutter = 0.63 + 0.27 * kit["rough"](u, 0.79) + 0.134 * kit["rough"](u, 0.174)
        rate = 284 - 9.7 * u + 24 * kit["rough"](u, 1.11)
        phase = 2 * np.pi * np.cumsum(rate) / RATE
        rub = 0.00195 * np.sin(phase) + 0.0011 * np.sin(phase * 2.514 + 0.55)
        rub += 0.0059 * kit["hiss"](len(u), 173, 482) + 0.0014 * kit["hiss"](
            len(u), 611, 1598
        )
        kit["add"](y, touch * flutter * rub, pan, 23.044)
    a = last_joint()
    run_path(str(SOURCE / "latch.py"))["add_latches"](y, [a])
    # The short shiver that follows the slack in the couplings.
    for offset, gain in [(-0.324, 0.051), (-0.122, 0.026), (0.09, 0.012)]:
        kit["click"](
            y,
            STOP + offset,
            0.061,
            gain,
            [(72, 0.097, 1), (122, 0.065, 0.46), (252, 0.033, 0.18)],
            0.32,
            96,
            738,
            0.037,
        )
    # Air hiss is behind the glass and partly masked by the wheel pair.
    u = np.arange(sample(4.75)) / RATE
    valve = (1 - np.exp(-5.62 * u)) * np.exp(-u / 0.983) * (1 - SMOOTH(u, 3.8, 4.75))
    noise = 0.014 * kit["hiss"](len(u), 187, 746) + 0.0068 * kit["hiss"](
        len(u), 620, 1690
    )
    noise += 0.00184 * kit["hiss"](len(u), 1590, 4230)
    kit["add"](y, valve * noise, -0.444, 32.805)
    return y


def at_rest(kit):
    """The B33 room scale. Sky and train outside, warm timber inside."""
    n = sample(END - CLOUD)
    y = np.zeros((n, 2))
    t = np.arange(n) / RATE

    def wind(lo, hi, gain):
        return kit["hiss"](n, lo, hi) * gain

    kit["add"](y, wind(42, 119, 0.0102) * (0.99 + 0.137 * kit["rough"](t, 2.31)))
    for side in (-0.799, 0.799):
        breath = 1 + 0.24 * kit["rough"](t, 3.216) + 0.081 * kit["rough"](t, 0.701)
        fan = (
            wind(74, 212, 0.00864) + wind(271, 650, 0.00214) + wind(1140, 3610, 0.00056)
        )
        kit["add"](y, fan * breath, side)
        gust = (
            wind(145, 370, 0.0036) + wind(478, 892, 0.00193) + wind(997, 3562, 0.00088)
        )
        gust *= 0.84 + 0.33 * kit["rough"](t, 2.83) + 0.136 * kit["rough"](t, 0.675)
        kit["add"](y, gust, side * 0.78)
    # Distant valve on the engine, in the direction of the front coaches.
    for at, life, gain in [
        (36.157, 2.7, 0.00252),
        (46.18, 1.84, 0.00185),
        (58.964, 1.93, 0.00124),
        (67.135, 2.17, 0.00163),
    ]:
        u = np.arange(sample(life * 3)) / RATE
        wind0 = gain * (
            kit["hiss"](len(u), 162, 631) + 0.39 * kit["hiss"](len(u), 685, 1487)
        )
        kit["add"](
            y,
            wind0
            * SMOOTH(u, 0, 0.42)
            * np.exp(-u / life)
            * (1 - SMOOTH(u, 2 * life, 3 * life)),
            -0.55,
            at,
        )
    y = kit["room"](y)
    y *= SMOOTH(t, 19.92, 32.81)[:, None]
    return y


def glass_bed(y):
    """A low pass as the window whitens, then clear again above the snow."""
    from scipy.signal import butter, sosfiltfilt

    piece = y[sample(CLOUD - 3) : sample(CLOUD + 12)]
    t = np.arange(len(piece)) / RATE - 3
    high = butter(2, 1480, fs=RATE, btype="highpass", output="sos")
    w = SMOOTH(t, -2.13, 3.34) * (1 - SMOOTH(t, 4.6, 9.44))
    piece -= 0.303 * w[:, None] * sosfiltfilt(high, piece, axis=0)


def journey(work):
    folder = work / "wheels"
    y = np.zeros((sample(END), 2))
    y[: sample(90)] = section(work / "start/sound.wav", 0, 90)
    # Coincident source transients at 88.420 and 201.265 s make both
    # joins without splitting an axle pair or cutting through the fade.
    coast = section(folder / "rolling.wav", 0, 120)
    overlap(y, coast, SHORE, 87.551, 88.387)
    port = section(folder / "rolling.wav", PIER - 6, 86)
    port[sample(6) :] = section(folder / "flight.wav", 0, 80)
    overlap(y, port, HARBOUR - 6, 200.674, 201.687)
    kit = run_path(str(SOURCE / "mix.py"))
    slow = underframe(kit)
    still = at_rest(kit)
    still[: len(slow)] += slow
    overlap(y, still, CLOUD, 0.125 + CLOUD, 1.59375 + CLOUD, shared=0.267)
    glass_bed(y)
    return y


def mix(work):
    from arrival_sound import ambience

    print("Mixing the arrival and the window", flush=True)
    y = journey(work) + ambience()
    # Fade the outside gently while the ticket is in focus.
    end = y[-sample(6) :]
    t = np.arange(len(end)) / RATE
    end *= (1 - SMOOTH(t, 2.48, 5.94))[:, None]
    if not np.isfinite(y).all() or np.abs(y).max() > 0.75:
        raise ValueError("Unexpected short film sound levels")
    sf.write(work / "mix.wav", y, RATE, subtype="PCM_24")
    print("Stereo 48 kHz", len(y), "samples, peak", np.max(np.abs(y)), flush=True)
