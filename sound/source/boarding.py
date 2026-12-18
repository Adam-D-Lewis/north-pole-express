"""B33. Join the platform room tone to the steady recording by wheel position."""

from pathlib import Path
from runpy import run_path

import numpy as np
import soundfile as sf

SOURCE = Path(__file__).resolve().parent
RATE = 48000


def pickup(clock, x, sr, t):
    """Read the same part of the recording at the same track position as B24."""
    secs = clock.RIVER + clock.position(t)
    index = (7.15 + 0.861 * secs) * sr
    whole = index.astype(int)
    wheel = x[whole] + (x[whole + 1] - x[whole]) * (index - whole)
    # At walking pace the separate undercarriage pairs carry the rhythm.
    # Let the location recording come through as it reaches a natural pitch.
    v = np.clip((clock.velocity(t) - 1.55) / 4.35, 0, 1)
    return wheel * (v * v * (3 - 2 * v)) ** 2


def carriage(scratch, clock):
    """Return the reference and departure controls separately from the mix."""
    quiet = run_path(str(SOURCE / "quiet.py"))
    take = scratch / "onward.wav"
    joints = quiet["render"](take, onward=True)
    steady, rate = sf.read(take)
    if steady.shape != (clock.LENGTH * RATE, 2) or rate != RATE:
        raise ValueError("Expected the complete stereo B24 wheel recording")
    kit = run_path(str(SOURCE / "mix.py"))
    smooth = kit["smooth"]
    t = np.arange(len(steady)) / RATE
    run = kit["bed"](
        clock.SETTLED + 3, False, wheels=lambda x, sr, t: pickup(clock, x, sr, t)
    )
    # Both readings of the wheels are in phase throughout this blend.
    # Bring in the long ride's room reflections before its next strong joint.
    k = len(run)
    blend = smooth(t[:k], clock.CRUISE, clock.SETTLED)[:, None]
    gain = np.std(steady[clock.CRUISE * RATE : k]) / np.std(run[clock.CRUISE * RATE :])
    drive = steady.copy()
    drive[:k] = run * gain * (1 - blend) + steady[:k] * blend
    # The latch flicks once on the first wheel pair after the coupling pulls.
    early = [
        quiet["Joint"](
            at,
            side,
            strength,
            tuple(at + dt for dt, _ in quiet["LATCH"]) if i == 0 else (),
        )
        for i, (at, side, strength) in enumerate(
            [
                (13.6, 0.41, 0.030),
                (17.25, -0.47, 0.022),
                (19.96, 0.34, 0.024),
                (22.4, -0.32, 0.018),
                (24.4, 0.39, 0.021),
                (26.36, -0.36, 0.018),
            ]
        )
    ]
    contacts = early + [j for j in joints if j.at >= clock.SETTLED]
    # Keep the boots, catch, paper and punch out of the suspension. The
    # two knocks on the pane belong to the later performance on the glass.
    mix = steady.copy()
    mix[:k] = kit["room"](run) * gain * (1 - blend) + steady[:k] * blend
    detail = np.zeros((41 * RATE, 2))
    kit["foyer"](detail, taps=False)
    mix[: len(detail)] += gain * kit["room"](detail)
    mix *= (kit["opening_levels"](t) / 1.08)[:, None]
    run_path(str(SOURCE / "latch.py"))["add_latches"](mix, contacts)
    mix[:RATE] *= smooth(t[:RATE], 0, 0.74)[:, None]
    if not np.isfinite(mix).all() or np.max(np.abs(mix)) > 0.75:
        raise ValueError("Check the carriage mix before encoding")
    sf.write(scratch / "carriage.wav", mix, RATE, subtype="PCM_24")
    return (steady, joints), (drive, contacts)
