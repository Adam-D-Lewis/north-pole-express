"""B24. One continuous passage from the fishing village to the lantern landing.

Run from the project root. Both camera and sound use the full 90-second clock.
    python motion/source/onward.py --engine /path/to/bpy-python \
        --cache /tmp/npe-ride --output B24-review.mp4
"""

import argparse
import os
import shutil
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import cv2
import numpy as np
from cabin import SCALE, Cabin, directory, film, frames_for, render_fabric
from fabric_library import library_for
from herd import TAKE, Herd
from journey import Ride
from moonrise import CLOTH, PILOT
from nervatnet import DURATION, PROFILE, design, ridges
from window_seat import FPS, ROOT, SOURCE, VIEWS
from winter_line import encode_section

CREDITS = (
    " Simplified, exaggerated silhouettes from DTM 50 – Historisk © Kartverket "
    "(https://kartkatalog.geonorge.no/metadata/uuid/e25d0104-0858-4d06-bba8-d154514c11d2), "
    "https://creativecommons.org/licenses/by/4.0/. "
    "Contains data under the Norwegian licence for Open Government Data (NLOD) "
    "distributed by Bane NOR SF. Banenettverk sampled for the viewpoint, "
    "https://data.norge.no/nlod/en/1.0."
)


class LibraryCabin(Cabin):
    """Blend only nearby lit exposures. Reuse each crop across the whole ride."""

    def __init__(self, keys, eyes, brass, folder, indices, weights, width):
        super().__init__(0, keys, eyes, brass, folder)
        self.indices, self.weights = indices, weights
        # Omit only a mip level the shader will never sample. Premultiply at
        # source resolution first so transparent fibres keep their colour.
        self.reduction = 2 if width * 2 <= 1672 * SCALE else 1
        self.lit = lru_cache(maxsize=384)(self.exposure)

    def exposure(self, number):
        rgba = super().pixels(number)
        if self.reduction == 1:
            return rgba
        return cv2.resize(rgba, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)

    def pixels(self, j):
        mix = None
        for number, weight in zip(self.indices[j], self.weights[j], strict=True):
            if not weight:
                continue
            rgba = self.lit(number)
            if weight == 1:
                return rgba
            if mix is None:
                mix = rgba.astype("f4") * np.float32(weight)
            else:
                cv2.addWeighted(rgba, weight, mix, 1.0, 0.0, dst=mix, dtype=cv2.CV_32F)
        return cv2.convertScaleAbs(mix)


def extend_fabric(args, cache, seed, stock):
    """Reuse the original B24 exposures in each new ride's cloth library."""
    old = directory(cache, seed)
    folder = directory(cache, stock)
    if old.is_dir() and old != folder:
        folder.mkdir(parents=True, exist_ok=True)
        for k in range(len(seed)):
            source = old / f"{k:05}.png"
            out = folder / source.name
            if source.is_file() and not out.exists():
                try:
                    out.hardlink_to(source)
                except OSError:
                    shutil.copyfile(source, out)
    return render_fabric(cache, stock, args.engine, args.cpu)


def picture_cache(cache, width, samples, seat, *, extra=(), exclude=()):
    """Include the derived motion in the key. An audio-only remix stays cheap."""
    key = sha256(str((width, samples, seat.folder.name)).encode())
    for values in (seat.keys, seat.eyes, seat.brass, seat.indices, seat.weights):
        key.update(values.tobytes())
    for path in sorted(SOURCE.iterdir()):
        if (
            path.suffix
            in {
                ".py",
                ".glsl",
                ".comp",
                ".vert",
                ".frag",
            }
            and not path.name.startswith("test_")
            and path.name not in exclude
        ):
            key.update(path.read_bytes())
    for path in (TAKE, PROFILE, CLOTH, PILOT, ROOT / "mockups" / VIEWS["B19"], *extra):
        key.update(path.read_bytes())
    path = cache / f"picture-{key.hexdigest()[:20]}"
    path.mkdir(parents=True, exist_ok=True)
    return path


def render(args, scratch):
    start = monotonic()
    track = scratch / "carriage.wav"
    poses, keys, eyes, brass = frames_for(
        track, 0, DURATION * FPS, args.width, onward=True
    )
    stock, indices, weights = library_for(poses, args.width)
    print(f"{len(keys)} key poses, {len(stock)} Cycles exposures", flush=True)
    cache = args.cache or scratch
    folder = render_fabric(cache, stock, args.engine, args.cpu)
    seat = LibraryCabin(keys, eyes, brass, folder, indices, weights, args.width)
    reel = picture_cache(cache, args.width, args.samples, seat)
    print("Lossless sections in", reel, flush=True)
    ride = None
    playlist = ["ffconcat version 1.0\n"]
    for second in range(0, DURATION, 6):
        stop = min(second + 6, DURATION)
        piece = reel / f"{second:04}.mkv"
        if not piece.exists():
            if ride is None:
                ride = Ride(
                    design(),
                    args.width,
                    args.samples,
                    DURATION,
                    Herd,
                    "B22",
                    seat,
                    ridges=ridges(),
                    extent=816,
                )
            encode_section(
                args.ffmpeg, ride, piece, range(second * FPS, stop * FPS), start
            )
        playlist.append(f"file '{piece.name}'\nduration {stop - second}\n")
    listing = reel / "ride.ffconcat"
    listing.write_text("".join(playlist))
    target = scratch / "film.mp4"
    film(
        args.ffmpeg,
        listing,
        track,
        target,
        0,
        DURATION,
        title="Nervatnet",
        credits=CREDITS,
        complete_mix=True,
    )
    target.replace(args.output)
    print(args.output, round(monotonic() - start, 2), "s elapsed", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--samples", type=int, default=56)
    parser.add_argument("--engine", help="Python executable with bpy 5.2.5")
    parser.add_argument(
        "--cache",
        type=Path,
        help="Reuse lit exposures and lossless six-second sections",
    )
    parser.add_argument("--cpu", action="store_true", help="Use the CPU for Cycles")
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
    with TemporaryDirectory(prefix=".onward-", dir=args.output.parent) as tmp:
        render(args, Path(tmp))


if __name__ == "__main__":
    main()
