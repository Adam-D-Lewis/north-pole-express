"""Build the six-minute North Pole Express in lossless reels, then mux once.

Run from the repo root in the motion environment. The directory passed to
--work is temporary and can be kept for a later sound or picture revision.
"""

import argparse
import gc
import os
import shutil
import subprocess
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from time import monotonic

import numpy as np
from short_route import (
    CLEAR,
    CLOUD,
    END,
    FJORD,
    FLIGHT,
    FPS,
    HARBOUR,
    MEDIA,
    OPENING,
    PASSAGE,
    SHORE,
    SIZE,
    WATER,
    WOOD,
    frame,
    frames,
    source,
)
from winter_line import encode_section

CUTS = {
    "boarding": (0, WOOD),
    "firs": (WOOD, CLEAR),
    "fjord": (CLEAR, PASSAGE),
    "stars": (PASSAGE, WATER),
    "flight": (WATER, CLOUD),
    "clouds": (CLOUD, CLOUD + 14),
    "village": (CLOUD + 14, CLOUD + 28),
    "platform": (CLOUD + 28, CLOUD + 49),
    "wool": (CLOUD + 49, CLOUD + 68),
    "home": (CLOUD + 68, END),
}
EXPOSURES = {
    "yard": (96, 192, 1633),
    "elves": (80, 978, 1322),
    "cast": (144, 1356, 3648),
    "ticket": (112, 3528, 3840),
}


def prepare(args):
    """Use B33's approved brake and suspension reference and fabric library."""
    import all_aboard
    import departure
    from fabric_library import library_for
    from onward import extend_fabric
    from polar_track import cameras

    work = args.work
    start = work / "start"
    start.mkdir(exist_ok=True)
    rides = run_path(str(all_aboard.BOARDING))["carriage"](start, departure)
    original, poses, keys, eyes, brass = departure.controls(*rides, SIZE[0])
    seed, _, _ = library_for(original, SIZE[0])
    stock, indices, weights = library_for(poses, SIZE[0], seed)
    folder = extend_fabric(args, args.cache or work / "fabric", seed, stock)
    np.savez(
        work / "controls.npz", keys=keys, eyes=eyes, brass=brass, ix=indices, w=weights
    )
    np.save(work / "camera.npy", cameras(eyes))
    (work / "fabric.txt").write_text(str(folder.resolve()))
    all_aboard.soundtrack(start)


def exposure_command(args, part, folder):
    if not args.engine:
        raise ValueError("Set --engine to the B33 Python with bpy for the new platform")
    return [
        args.engine,
        Path(__file__).with_name("polar_exposure.py"),
        part,
        "--camera",
        args.work / "camera.npy",
        "--output",
        folder,
        "--samples",
        str(EXPOSURES[part][0]),
    ]


def bake(args, part):
    _, lo, hi = EXPOSURES[part]
    folder = args.work / "final" / part
    cmd = exposure_command(args, part, folder)
    # A long-lived Cycles process lost the beard material during the first
    # production run. Start with a fresh scene every five seconds of acting.
    length = 5 * FPS if part == "cast" else hi - lo
    for first in range(lo, hi, length):
        stop = min(hi, first + length)
        if part == "cast" and all(
            (folder / f"{n:04}.exr").is_file() for n in range(first, stop)
        ):
            continue
        subprocess.run(cmd + ["--range", str(first), str(stop)], check=True)


def covers(args):
    # Cabin and curtains always come from the takes. These angles carry the
    # virtual reflection, less than one pixel away from the instrumented eye.
    eyes = np.zeros((frame(WATER), 5))
    with np.load(args.work / "controls.npz") as d:
        eyes[frame(PASSAGE) :] = d["eyes"][frame(30) : frame(30 + WATER - PASSAGE)]
    for name, t in [(args.fjord_motion, SHORE), (args.flight_motion, HARBOUR)]:
        if name:
            with np.load(name) as d:
                eyes[frame(t) :] = d["eyes"][: frame(WATER - t)]
    return eyes


def sequence(args, name, span):
    first = args.boarding or OPENING
    if name == "boarding":
        yield from source(first, span)
    elif name == "firs":
        from short_pass import FirPass

        woods = FirPass(24)
        river = source(first, frames(WOOD, 90))
        fjord = source(FJORD, frames(0, CLEAR - SHORE))
        for n in span:
            a = next(river) if n < frame(90) else None
            b = next(fjord) if n >= frame(SHORE) else a
            yield woods.combine(n, b if a is None else a, b)
    elif name == "fjord":
        yield from source(FJORD, frames(CLEAR - SHORE, PASSAGE - SHORE))
    elif name == "stars":
        from short_pass import SevenStars

        tunnel = SevenStars(covers(args))
        coast = source(FJORD, frames(PASSAGE - SHORE, HARBOUR + 0.25 - SHORE))
        port = source(FLIGHT, frames(0, WATER - HARBOUR))
        for n in span:
            a = next(coast) if n < frame(HARBOUR + 0.25) else None
            b = next(port) if n >= frame(HARBOUR) else a
            yield tunnel.combine(n, b if a is None else a, b)
    elif name == "flight":
        yield from source(FLIGHT, frames(WATER - HARBOUR, CLOUD - HARBOUR))
    else:
        from homecoming import Home
        from polar_window import Arrival

        home = Home()
        cloth = Path((args.work / "fabric.txt").read_text().strip())
        ride = Arrival(
            args.work / "final", args.work / "controls.npz", cloth, ctx=home.ctx
        )
        if name == "home":
            from souvenir import Ticket

            ticket = Ticket(args.work / "final/ticket")
        for n in span:
            i = n - frame(CLOUD)
            if i < 76 * FPS:
                image = home.draw(ride.expose(i), i)
            else:
                image = None
            if name == "home":
                image = ticket.print(i / FPS, image)
            yield image


class Reel:
    w, h = SIZE

    def __init__(self, stream):
        self.stream = stream

    def render(self, _):
        picture = next(self.stream)
        if isinstance(picture, np.ndarray):
            picture = np.ascontiguousarray(picture)
        if memoryview(picture).nbytes != self.w * self.h * 3:
            raise ValueError("Unexpected frame length")
        return picture


def check_wool(rgba, file):
    """The lit, opaque miniatures have no patches of zero radiance."""
    points = rgba[::4, ::4].astype(np.float32)
    black = (points[..., 3] > 0.95) & (points[..., :3].max(axis=2) < 0.001)
    if not np.isfinite(points).all() or np.count_nonzero(black) > 16:
        raise ValueError(
            f"Unlit material or invalid pixels in {file}. Re-render the cast."
        )


def check_cast(file):
    import OpenEXR

    with OpenEXR.File(str(file)) as exposure:
        check_wool(exposure.channels()["RGBA"].pixels, file)


def restore_cast(args, files):
    """Rebuild only the suspect images, without reusing Cycles scene data."""
    print(f"Restoring cast materials in {len(files)} frames", flush=True)
    with TemporaryDirectory(dir=args.work) as scratch:
        cmd = exposure_command(args, "cast", Path(scratch))
        subprocess.run(cmd + ["--fresh", *(p.stem for p in files)], check=True)
        for file in files:
            replacement = Path(scratch) / file.name
            check_cast(replacement)
            replacement.replace(file)


def check_exposures(args, span):
    """Fail before starting an encode if one of its exposures is pending."""
    if span.start < frame(CLOUD):
        return
    folder = args.work / "final"
    missing_material = []
    first, last = span.start - frame(CLOUD), span.stop - frame(CLOUD)
    for part, (_, start, stop) in EXPOSURES.items():
        lo = max(first, start)
        hi = min(last, stop)
        if part == "yard":
            # The hall stays in place once the wheels have stopped.
            lo = min(lo, stop - 1)
        for n in range(lo, hi):
            file = folder / part / f"{n:04}.exr"
            if not file.is_file():
                raise FileNotFoundError(file)
            if part == "cast":
                try:
                    check_cast(file)
                except ValueError:
                    if not args.engine:
                        raise
                    missing_material.append(file)
    if missing_material:
        restore_cast(args, missing_material)


def picture(args, name):
    span = frames(*CUTS[name])
    check_exposures(args, span)
    file = args.work / f"{name}.mkv"
    ride = Reel(sequence(args, name, span))
    print(name, len(span), "frames", flush=True)
    encode_section(args.ffmpeg, ride, file, span, monotonic())
    ride.stream.close()
    gc.collect()


def audio(args):
    from short_sound import mix

    mix(args.work)


def wheels(args):
    from short_sound import wheels

    wheels(args.work)


def finish(args):
    from final_print import encode

    encode(args.ffmpeg, args.work, args.output, CUTS, args.bitrate)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--engine")
    p.add_argument("--cache", type=Path)
    p.add_argument(
        "--cpu", action="store_true", help="Use CPU for the reusable curtain exposures"
    )
    p.add_argument(
        "--ffmpeg", default=os.environ.get("FFMPEG") or shutil.which("ffmpeg")
    )
    p.add_argument(
        "--boarding", type=Path, help="B33's lossless opening.ffconcat, if available"
    )
    p.add_argument("--fjord-motion", type=Path, help="Optional cached B27 eye samples")
    p.add_argument("--flight-motion", type=Path, help="Optional cached B31 eye samples")
    p.add_argument(
        "--bitrate", type=int, default=1970, help="Two-pass video rate, kbit/s"
    )
    p.add_argument("--output", type=Path, default=MEDIA / "North-Pole-Express.mp4")
    steps = ["prepare", *EXPOSURES, *CUTS, "wheels", "audio", "finish"]
    p.add_argument("parts", nargs="*", help="Stages in order: " + ", ".join(steps))
    args = p.parse_args()
    if not args.ffmpeg:
        p.error("Install FFmpeg or supply --ffmpeg.")
    if any(name not in steps for name in args.parts):
        p.error("Choose one or more of " + ", ".join(steps))
    if {"firs", "fjord", "stars"}.intersection(args.parts or steps) and not FJORD.is_file():
        p.error(
            f"Missing local render {FJORD}. Follow 'Rebuilding B27' in North Pole Express.md first."
        )
    args.work.mkdir(parents=True, exist_ok=True)
    for part in args.parts or steps:
        if part in CUTS:
            picture(args, part)
        elif part in EXPOSURES:
            bake(args, part)
        else:
            {"prepare": prepare, "wheels": wheels, "audio": audio, "finish": finish}[
                part
            ](args)


if __name__ == "__main__":
    main()
