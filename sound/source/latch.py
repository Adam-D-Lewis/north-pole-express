"""B23. Bring out the window catch in the approved B22 excerpt.

    python sound/source/latch.py --output B23-review.mp4

Add the sound after calculating the carriage motion. The wheel recording and
the animated hinge share a clock, and the latch should never drive the camera.
"""

import argparse
import os
import subprocess
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

import numpy as np
import soundfile as sf

SOURCE = Path(__file__).resolve().parent
PICTURE = SOURCE.parents[1] / "motion/B22-a-little-sway.mp4"
RATE = 48000

# The three lowest resonances come from the sliding catch in Mo i Rana.
# The loose pin rings a little longer than the stop screwed into the wood.
# Each entry gives frequency in Hz, decay time in seconds and relative gain.
STOP = (
    (421, 0.014, 1),
    (786, 0.012, 0.63),
    (1274, 0.009, 0.70),
    (1823, 0.008, 0.37),
    (2690, 0.009, 0.37),
    (4496, 0.006, 0.11),
)
PIN = (
    (1362, 0.008, 0.44),
    (2276, 0.019, 0.57),
    (3008, 0.024, 0.45),
    (3757, 0.031, 0.44),
    (3823, 0.023, 0.26),
    (4933, 0.016, 0.35),
    (5991, 0.011, 0.21),
    (7132, 0.008, 0.14),
)


def add_latches(y, joints):
    """Mix only the contacts that the hinge actually makes, in ride time."""
    kit = run_path(str(SOURCE / "mix.py"))
    rng = np.random.default_rng(258)
    t = np.arange(round(0.19 * RATE)) / RATE
    envelope = kit["smooth"](t, 0, 0.00032) * kit["smooth"](t, 0.19, 0.155)

    def strike(tones, lo, hi, decay, noise, damping):
        # Contact point varies slightly on each rebound. Keep the same metal.
        body = sum(
            np.sin(t * 2 * np.pi * f + rng.uniform(-0.92, 0.92))
            * np.exp(-t / (life * damping))
            * gain
            * rng.uniform(0.74, 1.23)
            for f, life, gain in tones
        )
        snap = kit["unit"](kit["filt"](rng.normal(size=len(t)), lo, hi, order=2))
        return (body + snap * noise * np.exp(-t / decay)) * envelope

    for joint in joints:
        if not joint.latch:
            continue
        start = round(joint.latch[0] * RATE)
        offsets = [round(s * RATE) - start for s in joint.latch]
        dry = np.zeros(offsets[-1] + len(t) + round(0.011 * RATE))
        # Stop, pin, and the pin settling back into its socket.
        hits = [
            (0.021, 0.010, 0.0062, 0.0102),
            (0.018, 0.008, 0.005, 0.0073),
            (0.013, 0.0045, 0.003, 0.0048),
        ]
        for i, (pos, (stop, pin, tail, delay)) in enumerate(
            zip(offsets, hits, strict=True)
        ):
            dry[pos : pos + len(t)] += stop * strike(
                STOP, 510, 4800, 0.0047, 0.89, 1 - i * 0.065
            )
            tick = pos + round(0.0006 * RATE)
            dry[tick : tick + len(t)] += pin * strike(
                PIN, 1450, 7100, 0.0025, 0.74, 1.06 - i * 0.13
            )
            end = pos + round(delay * RATE)
            dry[end : end + len(t)] += tail * strike(PIN, 990, 6200, 0.0022, 0.91, 0.75)
        # Just left of centre. Use the short wall reflections from the opening.
        dry *= 0.90
        kit["layer"](y, dry, -0.078, start)
        wet = kit["filt"](dry, 288, 4500)
        for delay, pan, gain in [
            (0.0034, 0.83, 0.133),
            (0.0061, -0.88, -0.10),
            (0.011, 0.54, 0.086),
            (0.017, -0.62, 0.072),
            (0.025, 0.81, -0.046),
            (0.031, -0.74, 0.035),
            (0.047, 0.42, 0.022),
        ]:
            kit["layer"](y, wet * gain, pan, start + round(delay * RATE))


def render(path):
    """Rebuild the dry master before adding the close brass sound."""
    joints = run_path(str(SOURCE / "quiet.py"))["render"](path)
    y, rate = sf.read(path)
    if rate != RATE or y.shape != (60 * RATE, 2):
        raise ValueError("Expected the complete stereo quiet minute at 48 kHz")
    add_latches(y, joints)
    if not np.isfinite(y).all() or np.max(np.abs(y)) > 0.75:
        raise ValueError("Check the carriage mix before encoding")
    sf.write(path, y, rate, subtype="PCM_24")
    return joints


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".latch-", dir=args.output.parent) as tmp:
        track = Path(tmp) / "inside.wav"
        film = Path(tmp) / "film.mp4"
        render(track)
        # Match cabin.py's 12–24 second cut and fades. Copy the approved picture.
        fades = (
            "atrim=start=12:duration=12,asetpts=PTS-STARTPTS,"
            "afade=t=in:st=0:d=0.35,afade=t=out:st=11.2:d=0.8"
        )
        subprocess.run(
            [
                args.ffmpeg,
                "-nostdin",
                "-v",
                "error",
                "-i",
                str(PICTURE),
                "-i",
                str(track),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-c:v",
                "copy",
                "-af",
                fades,
                "-c:a",
                "aac",
                "-b:a",
                "256k",
                "-movflags",
                "+faststart",
                "-metadata",
                "title=North Pole Express | The brass latch",
                str(film),
            ],
            check=True,
        )
        film.replace(args.output)
    print(args.output)


if __name__ == "__main__":
    main()
