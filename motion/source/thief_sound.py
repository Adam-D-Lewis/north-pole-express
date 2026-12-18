"""B32. Two knocks, ice, four little feet, and a thread giving way."""

from math import pi

import numpy as np
import soundfile as sf
from crystals import crystals, room
from frost_calf import START
from little_bow import LAND, PAT
from snowfall import trajectory
from theft import LEAD, OFFSET, TAPS
from turn_and_trot import FEET, PLUCK, STANCE, STEP, TROT, distance

RATE = 48_000


def pan(x):
    return 0.69 * (x + OFFSET - 640) / 640


def pluck(detail, at, side):
    """A short fall in pitch as the tension in the yarn gives out."""
    n = round(RATE * at)
    t = np.arange(round(0.26 * RATE)) / RATE
    phase = 2 * pi * (484 * t + 520 * 0.014 * (1 - np.exp(-t / 0.014)))
    env = (1 - np.exp(-t * 1620)) * np.exp(-t / 0.047)
    snap = (
        0.041
        * env
        * (np.sin(phase) + 0.26 * np.sin(2.04 * phase + 0.93) * np.exp(-t / 0.021))
    )
    angle = (side + 1) * pi / 4
    detail[n : n + len(t)] += snap[:, None] * np.array([np.cos(angle), np.sin(angle)])


def effects(length):
    detail = np.zeros((length * RATE, 2))
    rng = np.random.default_rng(1732)
    air, glass, tap = crystals(detail, RATE, rng)
    for i, at in enumerate(TAPS):
        side = pan(383 + i * 7)
        tap(at, side, 0.043 - 0.012 * i, 638 + 12 * i)
        glass(at, 273, 0.015, side, 0.036)
    air(LEAD + 0.42, 0.55, 650, 3000, 0.0037, pan(340), pan(425))
    for a, span, x, end, level in [
        (1.06, 2.38, 359, 432, 0.0021),
        (5.77, 3.46, 470, 715, 0.00165),
        (9.06, 2.29, 715, 802, 0.00184),
        (17.94, 2.13, 773, 1025, 0.00157),
        (24.81, 1.23, 460, 368, 0.00195),
    ]:
        air(LEAD + a, span, 1480, 5100, level, pan(x), pan(end))
        for _ in range(round(17 * span)):
            u = rng.uniform()
            t = a + u * span
            pos = trajectory(t, START)[0] if a == 5.77 else x + (end - x) * u
            glass(
                LEAD + t,
                rng.uniform(1480, 3950),
                rng.uniform(0.0008, 0.0053) * np.sin(u * pi),
                pan(pos) + rng.normal(0, 0.05),
                rng.uniform(0.01, 0.047),
            )
    glass(LEAD + 6.12, 1318.51, 0.016, pan(470), 0.30)
    glass(LEAD + 9.06, 987.77, 0.015, pan(715), 0.41)
    # B17's near hoof tests the ice. The landing runs from forefeet to hind feet.
    for t, x, hz, vol in (
        (12.25, 705, 804, 0.016),
        (12.85, 797, 532, 0.012),
        (13.25, 605, 592, 0.021),
        (13.53, 696, 488, 0.016),
    ):
        tap(LEAD + t, pan(x), vol, hz)
    glass(LEAD + 14.09, 659.26, 0.022, pan(533), 0.54)
    glass(LEAD + 14.135, 1975.53, 0.006, pan(533), 0.36)
    # Two barely audible pairs of steps while Pip bows.
    for back, _, _, toe, _, plant, _, down in FEET:
        tap(LEAD + plant, pan(toe), 0.0063 if back else 0.0081, 493 if back else 592)
        tap(
            LEAD + down,
            pan(661 if back else 766),
            0.0092 if back else 0.0141,
            510 if back else 701,
        )

    air(LEAD + 16.66, 0.37, 770, 2930, 0.0036, pan(508), pan(532))
    air(LEAD + PLUCK - 0.008, 0.041, 1010, 5890, 0.008, pan(527), pan(530))
    pluck(detail, LEAD + PLUCK, pan(531))
    glass(LEAD + PLUCK + 0.019, 1975.53, 0.009, pan(537), 0.186)
    air(LEAD + 17.99, 0.84, 738, 2560, 0.0024, pan(574), pan(797))
    for i in range(4):
        t = TROT + STEP * (i + 1)
        at = LEAD + t - STANCE * 0.5
        x = distance(t)
        tap(at, pan(x + 43), 0.0142 - 0.0017 * i, 594 + 19 * (i % 2))
        tap(at + 0.009, pan(x - 51), 0.0086 - 0.0011 * i, 501)
    # The wool pats are duller and much closer together than the opening knocks.
    for i, t in enumerate(PAT):
        air(LEAD + t - 0.021, 0.068, 317, 2160, 0.0068, pan(291), pan(306))
        glass(LEAD + t, 328 + 27 * i, 0.015, pan(310), 0.029)
    tap(LEAD + LAND, pan(420), 0.011, 478)
    return room(detail)


def soundtrack(track, target, start, length):
    bed, rate = sf.read(track, start=start * RATE, frames=length * RATE)
    if rate != RATE or bed.shape != (length * RATE, 2):
        raise ValueError("Expected a 48 kHz stereo carriage recording")
    mix = bed + effects(length)
    if not np.isfinite(mix).all() or np.max(np.abs(mix)) > 0.9:
        raise ValueError("Check the carriage and ice levels")
    sf.write(target, mix, rate, subtype="PCM_24")
