"""One uninterrupted ten-minute journey in three editions.

Run from the project root. Repeating the command with the same cache resumes
at the first missing section. Only the final MP4 goes into the project.
"""

import argparse
import gc
import os
import shutil
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import alignment
from bends import CURVES, DECK, LINE, PANORAMA
from cabin import film, frames_for, sample_ride
from engine import exhaust
from fabric_library import library_for
from fox import TAKE as FOX
from journey import THROUGH, Ride
from moonrise import HEADROOM
from night import ROOM, Passage, Travel
from onward import CREDITS, LibraryCabin, extend_fabric, picture_cache
from rails import DURATION, LEGS, ODOMETER, PASSAGE, PROFILES
from route_sets import scenery
from suspension import rolling_ride
from window_seat import FPS, ROOT
from winter_line import encode_section

TITLES = {"B25": "The paper stars", "B26": "Around the bend", "B27": "Across the sound"}


def sections(leg):
    """Cover this leg once, in short sections on the absolute frame clock."""
    end = round(leg.end * FPS)
    for start in range(round(leg.first * FPS), end, 6 * FPS):
        yield range(start, min(start + 6 * FPS, end))


def controls(edition, track, scratch, width):
    if edition != "B27":
        return frames_for(track, 0, DURATION * FPS, width, passage=PASSAGE)
    # Keep the B25 suspension input sample for sample. Changing the
    # acoustics on the far side of the glass must not move the rider.
    PASSAGE["recording"](scratch)
    bed, drive = scratch / "travel.wav", scratch / "drive.wav"
    joints = PASSAGE["render"](drive, bed)
    PASSAGE["render"](
        track,
        bed,
        tunnels=alignment.TUNNELS,
        water=alignment.WATER,
        bridges=(*PASSAGE["BRIDGES"], (alignment.SEA_DECK, alignment.SEA_DECK + 1.1)),
    )
    return sample_ride(
        track, 0, DURATION * FPS, width, joints, DURATION, True, drive=drive
    )


def carriage(args, scratch, cache, *, rates=None, frames=None, acoustics=None):
    # Rebuild the B24 *coordinates*, so the artwork is identical with or
    # without a warm cache of its Cycles exposures.
    width = args.width
    original = frames_for(scratch / "onward.wav", 0, 90 * FPS, width, onward=True)
    seed, _, _ = library_for(original[0], width)
    track = scratch / "carriage.wav"
    print("Mixing the wheels and calculating the suspension", flush=True)
    first = 0
    if rates is None:
        poses, keys, eyes, brass = controls(args.edition, track, scratch, width)
    else:
        # Keep the suspension running through the lead-in, but only bake
        # the curtain poses actually used in a short change-of-speed test.
        PASSAGE["recording"](scratch, rates=rates)
        joints = PASSAGE["render"](track, scratch / "travel.wav", **(acoustics or {}))
        first, count = frames or (0, DURATION * FPS)
        poses, keys, eyes, brass = sample_ride(
            track, first, count, width, joints, DURATION, True
        )
    if args.edition == "B26":
        eyes = rolling_ride(eyes, ODOMETER, FPS)
        PASSAGE["crossings"](track, [exhaust(leg) for leg in CURVES.values()], DECK)
    if args.edition == "B27":
        PASSAGE["crossings"](
            track, [exhaust(leg) for leg in alignment.CURVES], alignment.DECK
        )
    stock, indices, weights = library_for(poses, width, seed)
    print(f"{len(keys)} poses, {len(stock)} Cycles exposures", flush=True)
    folder = extend_fabric(args, cache, seed, stock)
    seat = LibraryCabin(keys, eyes, brass, folder, indices, weights, width)
    seat.first = first
    # Keep the lit crops in CPU memory between set changes. Only the two
    # surrounding exposures ever need to be resident on the GPU.
    seat.lit = lru_cache(maxsize=min(len(stock), 1024 if seat.reduction == 2 else 256))(
        seat.exposure
    )
    return track, seat


def picture(args, cache, seat, start):
    revised = args.edition in ("B26", "B27")
    travel = Passage if revised else Travel
    route = {"B25": LEGS, "B26": LINE, "B27": alignment.LINE}[args.edition]
    reel = picture_cache(
        cache,
        args.width,
        args.samples,
        seat,
        extra=(
            ROOM,
            FOX,
            PROFILES,
            ROOT / "sound/source/passage.py",
            *((PANORAMA, HEADROOM) if revised else ()),
            *((alignment.CROSSING,) if args.edition == "B27" else ()),
        ),
    )
    print("Lossless sections in", reel, flush=True)
    playlist = ["ffconcat version 1.0\n"]
    for leg in route:
        ride = None
        for frames in sections(leg):
            piece = reel / f"{frames.start:05}.mkv"
            if not piece.exists():
                if ride is None:
                    print("Building", leg.name, flush=True)
                    world, cast = scenery(leg, args.edition)
                    seat.loaded.clear()
                    ride = Ride(
                        world,
                        args.width,
                        args.samples,
                        DURATION,
                        cast,
                        args.edition,
                        seat,
                        ridges=leg.ridges(),
                        travel=travel(leg),
                    )
                now = monotonic()
                encode_section(args.ffmpeg, ride, piece, frames, start)
                print(
                    f"{piece.name} {len(frames)} frames {monotonic() - now:.2f} s {piece.stat().st_size} bytes",
                    flush=True,
                )
            playlist.append(f"file '{piece.name}'\nduration {len(frames) / FPS:g}\n")
        if ride is not None:
            seat.loaded.clear()
            seat.textures.clear()
            ride.ctx.release()
            del ride, world
            gc.collect()
    listing = reel / "ride.ffconcat"
    listing.write_text("".join(playlist))
    return listing


def render(args, scratch):
    start = monotonic()
    cache = args.cache or scratch
    track, seat = carriage(args, scratch, cache)
    listing = picture(args, cache, seat, start)
    seat.lit.cache_clear()
    target = scratch / "film.mp4"
    print("Encoding the review cut", flush=True)
    film(
        args.ffmpeg,
        listing,
        track,
        target,
        0,
        DURATION,
        title=TITLES[args.edition],
        credits=CREDITS,
        complete_mix=True,
    )
    target.replace(args.output)
    print(args.output, round(monotonic() - start, 2), "s elapsed", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", choices=THROUGH, default="B25")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--samples", type=int, default=56)
    parser.add_argument("--engine", help="Python executable with bpy 5.2.5")
    parser.add_argument(
        "--cache", type=Path, help="Reuse lit exposures and lossless sections"
    )
    parser.add_argument("--cpu", action="store_true", help="Use CPU for Cycles")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    if args.samples < 1 or args.width < 320 or args.width % 32:
        parser.error(
            "Use a width divisible by 32 and at least 320, and a positive sample count"
        )
    if not shutil.which(args.ffmpeg):
        parser.error("Set --ffmpeg to an FFmpeg executable")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".through-", dir=args.output.parent) as tmp:
        render(args, Path(tmp))


if __name__ == "__main__":
    main()
