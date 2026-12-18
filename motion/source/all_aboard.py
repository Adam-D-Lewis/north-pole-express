"""B33. From the lantern on the platform to Pip's first river crossing.

    python motion/source/all_aboard.py --engine /path/to/bpy-python \
        --cache /tmp/npe-ride --output motion/B33-all-aboard.mp4

The wheels, projection, sky and actors use one 90-second timeline. All
intermediate pictures stay lossless until the final 48 fps film is assembled.
"""

import argparse
import os
import shutil
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from time import monotonic

import departure
import depot_pass
import first_visit
import mill_road
import numpy as np
import rana
import soundfile as sf
from cabin import film
from fabric_library import library_for
from journey import Ride
from moonrise import HEADROOM
from onward import CREDITS, extend_fabric, picture_cache
from window_seat import FPS, ROOT, SOURCE
from winter_line import encode_section

TITLE = "All Aboard"
BOARDING = ROOT / "sound/source/boarding.py"
# Short cache sections at the station where the Cycles exposures are expensive.
# The middle reel is the full B32 performance with its original local clock.
STOPS = (
    0,
    12,
    20,
    30,
    first_visit.START,
    first_visit.START + first_visit.LENGTH,
    departure.LENGTH,
)


def sections():
    for a, b in pairwise(STOPS):
        yield range(a * FPS, b * FPS)


def carriage(args, scratch, cache):
    print("Timing the wheels, carriage and cloth", flush=True)
    rides = run_path(str(BOARDING))["carriage"](scratch, departure)
    original, poses, keys, eyes, brass = departure.controls(*rides, args.width)
    seed, _, _ = library_for(original, args.width)
    stock, indices, weights = library_for(poses, args.width, seed)
    print(f"{len(stock)} Cycles exposures, including {len(seed)} from B24", flush=True)
    folder = extend_fabric(args, cache, seed, stock)
    seat = depot_pass.WindowSeat(
        keys, eyes, brass, folder, indices, weights, args.width
    )
    seat.actor = depot_pass.exposures(args, cache)
    seat.hall = depot_pass.exposures(args, cache, depot_pass.cameras(eyes))
    return seat


def soundtrack(scratch):
    from thief_sound import RATE, effects

    track = scratch / "sound.wav"
    mix, rate = sf.read(scratch / "carriage.wav")
    if rate != RATE or mix.shape != (departure.LENGTH * RATE, 2):
        raise ValueError("Expected a full stereo departure at 48 kHz")
    start = first_visit.START * RATE
    mix[start : start + first_visit.LENGTH * RATE] += effects(first_visit.LENGTH)
    if not np.isfinite(mix).all() or np.max(np.abs(mix)) > 0.9:
        raise ValueError("Check the carriage and frost before encoding")
    sf.write(track, mix, RATE, subtype="PCM_24")
    return track


def scenery(args, seat):
    world = mill_road.design()
    depot_pass.stack(world, seat.hall)
    return Ride(
        world,
        args.width,
        args.samples,
        departure.LENGTH,
        edition="B33",
        cabin=seat,
        ridges=rana.ridges(),
    )


def reels(args, cache, seat):
    # Include the workshop model and camera hashes even if their light
    # positions happen to stay the same. Keep the frost independently editable.
    signature = sha256((seat.hall.name + seat.actor.name).encode()).hexdigest()[:16]
    folder = (
        picture_cache(
            cache,
            args.width,
            args.samples,
            seat,
            extra=(rana.PROFILE, HEADROOM, departure.PILOT),
            exclude=first_visit.PERFORMANCE,
        )
        / signature
    )
    folder.mkdir(exist_ok=True)
    return {r: folder / f"window-{r.start}-{r.stop}.mkv" for r in sections()}


def picture(args, cache, seat, start):
    pieces = reels(args, cache, seat)
    ride = None
    for frames, path in pieces.items():
        if path.exists():
            continue
        if ride is None:
            ride = scenery(args, seat)
        encode_section(args.ffmpeg, ride, path, frames, start)
    if ride is not None:
        seat.loaded.clear()
        seat.textures.clear()
        ride.ctx.release()
    seat.lit.cache_clear()

    begin = first_visit.FIRST
    visit = range(begin, begin + first_visit.FRAMES)
    plate = pieces[visit]
    h = sha256()
    for name in first_visit.PERFORMANCE:
        if name != "thief_sound.py":
            h.update((SOURCE / name).read_bytes())
    frost = plate.with_name(f"frost-{h.hexdigest()[:16]}.mkv")
    if not frost.exists():
        print("Pip on the glass at 45 seconds", flush=True)
        first_visit.glass(
            args.ffmpeg,
            plate,
            seat.eyes[visit.start : visit.stop],
            args.width,
            frost,
            start,
        )
    pieces[visit] = frost
    listing = plate.with_name("opening.ffconcat")
    listing.write_text(
        "ffconcat version 1.0\n"
        + "".join(
            f"file '{path.name}'\nduration {len(r) / FPS:g}\n"
            for r, path in pieces.items()
        )
    )
    return listing


def render(args, scratch):
    start = monotonic()
    cache = args.cache or scratch
    seat = carriage(args, scratch, cache)
    mix = soundtrack(scratch)
    listing = picture(args, cache, seat, start)
    target = scratch / "film.mp4"
    film(
        args.ffmpeg,
        listing,
        mix,
        target,
        0,
        departure.LENGTH,
        title=TITLE,
        credits=CREDITS,
        complete_mix=True,
    )
    target.replace(args.output)
    print(args.output, round(monotonic() - start, 2), "s elapsed", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--engine", help="Python executable with bpy 5.2.5")
    p.add_argument(
        "--cache", type=Path, help="Reuse Cycles exposures and lossless picture"
    )
    p.add_argument("--cpu", action="store_true", help="Use CPU for Cycles")
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--samples", type=int, default=96)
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
    with TemporaryDirectory(prefix=".opening-", dir=args.output.parent) as d:
        render(args, Path(d))


if __name__ == "__main__":
    main()
