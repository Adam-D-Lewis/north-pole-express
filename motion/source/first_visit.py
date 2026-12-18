"""B32. The Pom-Pom Thief. Run from the project root with the B24 environment.

The clock in this file starts two seconds before Pip arrives. Keep the
exterior lossless until the frost, glass and stereo effects are ready.
"""

import argparse
import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import av
from cabin import film, frames_for, render_fabric
from fabric_library import library_for
from journey import Ride
from onward import CREDITS, LibraryCabin, picture_cache
from rana import PROFILE, design, ridges
from window_seat import FPS
from winter_line import encode_section

TITLE = "The Pom-Pom Thief"
START = 45
LENGTH = 30
FIRST = START * FPS
FRAMES = LENGTH * FPS
PERFORMANCE = (
    "first_visit.py",
    "theft.py",
    "stolen_wool.py",
    "little_bow.py",
    "turn_and_trot.py",
    "calf_turn.py",
    "thief_sound.py",
    "frost_pass.py",
    "glass.frag",
    "icework.py",
    "snowfall.py",
    "pip_coat.py",
    "pip_frost.py",
    "pip_performance.py",
    "frost_calf.py",
    "fawn.py",
    "crystals.py",
)


def carriage(args, scratch, cache):
    # Drive the carriage from the steady ride first. The two taps, hooves
    # and wool have no influence on suspension, latch or curtains.
    track = scratch / "carriage.wav"
    poses, keys, eyes, brass = frames_for(track, 0, 90 * FPS, args.width, onward=True)
    stock, indices, weights = library_for(poses, args.width)
    folder = render_fabric(cache, stock, args.engine, args.cpu)
    seat = LibraryCabin(keys, eyes, brass, folder, indices, weights, args.width)
    seat.first = -FIRST
    return track, seat


def clean(args, seat, cache, start):
    folder = picture_cache(
        cache, args.width, args.samples, seat, extra=(PROFILE,), exclude=PERFORMANCE
    )
    plate = folder / f"rana-{FIRST}-{FRAMES}.mkv"
    if not plate.exists():
        ride = Ride(
            design(),
            args.width,
            args.samples,
            LENGTH,
            edition="B22",
            cabin=seat,
            ridges=ridges(),
        )
        encode_section(args.ffmpeg, ride, plate, range(FRAMES), start)
        ride.ctx.release()
    return plate


def glass(ff, plate, eyes, width, reel, start):
    from theft import Window

    with av.open(str(plate)) as reader:
        stream = reader.streams.video[0]
        stream.codec_context.thread_type = "AUTO"
        if (stream.codec_context.width, stream.codec_context.height) != (
            width,
            width * 9 // 16,
        ):
            raise ValueError("River pass and window dimensions differ")
        frames = reader.decode(video=0)
        window = Window(width, eyes, frames)
        encode_section(ff, window, reel, range(FRAMES), start)
        window.ctx.release()
        if next(frames, None) is not None:
            raise ValueError("Extra frames in the river pass")


def render(args, scratch):
    from thief_sound import soundtrack

    start = monotonic()
    cache = args.cache or scratch
    track, seat = carriage(args, scratch, cache)
    plate = clean(args, seat, cache, start)
    print("Frost over", plate, flush=True)
    eyes = seat.eyes[FIRST : FIRST + FRAMES]
    seat.lit.cache_clear()
    mix = scratch / "sound.wav"
    soundtrack(track, mix, START, LENGTH)
    reel = scratch / "frost.mkv"
    glass(args.ffmpeg, plate, eyes, args.width, reel, start)
    target = scratch / "film.mp4"
    film(args.ffmpeg, reel, mix, target, 0, LENGTH, title=TITLE, credits=CREDITS)
    target.replace(args.output)
    print(args.output, round(monotonic() - start, 2), "s elapsed", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--samples", type=int, default=96)
    p.add_argument("--engine", help="Python executable with bpy 5.2.5")
    p.add_argument("--cache", type=Path, help="Reuse B24 curtains and the clean river")
    p.add_argument("--cpu", action="store_true", help="Use CPU for Cycles")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    args = p.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    if args.width < 320 or args.width % 32 or args.samples < 1:
        p.error(
            "Width must be a multiple of 32 and at least 320. Use a positive sample count."
        )
    if not shutil.which(args.ffmpeg):
        p.error("Set --ffmpeg to an FFmpeg executable")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".rana-", dir=args.output.parent) as d:
        render(args, Path(d))


if __name__ == "__main__":
    main()
