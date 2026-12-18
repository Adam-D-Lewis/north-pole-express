"""B28 through B31. The crossing at 01:14:38 on the film clock.

Run from the project root. Share the Cycles and carriage cache with B25.
Only the review film leaves the scratch directory unless --cache is given.
"""

import argparse
import gc
import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

import av
import numpy as np
import soundfile as sf
from alignment import when
from bodo import FIRST, FPS, KINDLE, LENGTH, PROFILE, START, crossing
from cabin import film
from crystals import crystals, room
from engine import exhaust
from frost_pass import Frost
from journey import CLIMBS, HARBOUR
from moonrise import HEADROOM
from night import ROOM
from onward import CREDITS, picture_cache
from pip_harbour import RELEASE
from quayside import picture
from rails import PASSAGE, PROFILES
from scipy.signal import butter, sosfiltfilt
from silver_curve import END, GROW, Stroke
from through import carriage
from window_seat import ROOT
from winter_line import encode_section

TITLE = "The Last Stop on the Map"
TITLES = {
    "B28": TITLE,
    "B29": "The Starlight Rails",
    "B30": "Above the Clouds",
    "B31": "The Home Shore",
}
RATE = PASSAGE["RATE"]
FROST_FILES = (
    "last_stop.py",
    "glass.frag",
    "frost_pass.py",
    "pip_coat.py",
    "pip_frost.py",
    "pip_harbour.py",
    "silver_curve.py",
    "icework.py",
    "snowfall.py",
    "crystals.py",
)


def chimes(leg):
    """B19's struck glass and a few grains of ice, following the same moving seed."""
    rng = np.random.default_rng(192528)
    sound = np.zeros((RATE * LENGTH, 2))
    air, glass, tap = crystals(sound, RATE, rng)
    stroke = Stroke(leg)

    def pan(t):
        return 0.69 * (stroke.point(t)[0] - 640.0) / 640.0

    air(GROW, 2.61, 1430, 4970, 0.0017, 0.08, 0.14)
    tap(3.98, 0.08, 0.0128, 458)
    glass(4.91, 987.77, 0.0059, 0.072, 0.247)
    air(5.92, 1.39, 1920, 4230, 0.00137, 0.18, -0.06)
    glass(RELEASE, 1318.51, 0.0155, pan(RELEASE), 0.26)
    air(
        RELEASE - 0.08,
        END - RELEASE + 0.51,
        1030,
        4110,
        0.00216,
        pan(RELEASE),
        pan(END),
    )
    air(END - 0.13, KINDLE - END + 0.26, 1520, 5370, 0.00166, pan(END), pan(KINDLE))
    # Two small transfers of weight onto the frost.
    tap(9.37, 0.147, 0.0087, 640)
    tap(9.94, 0.089, 0.0069, 550)
    # Let the low wheel rhythm carry straight through the end of the pier.
    glass(KINDLE, 659.26, 0.0208, pan(KINDLE), 0.64)
    glass(KINDLE + 0.042, 1975.53, 0.0059, pan(KINDLE), 0.39)
    for _ in range(89):
        u = rng.random()
        t = RELEASE + u * (KINDLE - RELEASE)
        glass(
            t,
            rng.uniform(1450, 3790),
            rng.uniform(0.0012, 0.00484) * np.sin(np.pi * u),
            pan(t) + rng.normal(0, 0.043),
            rng.uniform(0.01, 0.057),
        )
    # A very faint return across the water. No melody or music bed.
    for _ in range(32):
        t = rng.uniform(11.6, 18.2)
        side = 0.58 * (stroke.melt(t) - 640) / 640
        glass(
            t,
            rng.choice([987.77, 1318.51, 1975.53, 2637.02]) * rng.uniform(0.994, 1.006),
            rng.uniform(0.00055, 0.00211),
            side,
            rng.uniform(0.078, 0.179),
        )
    air(18.94, 2.13, 1550, 4680, 0.00148, 0.1, 0.22)
    for _ in range(24):
        glass(
            rng.uniform(19.48, 20.65),
            rng.uniform(1900, 3900),
            rng.uniform(0.0008, 0.00246),
            rng.uniform(0.023, 0.18),
            rng.uniform(0.014, 0.049),
        )
    if leg.edition in CLIMBS:
        # The receding notes are a sympathetic ring in the glass. Follow
        # the image of the advancing light across the pane, down to its
        # last few grains, while the engine sound arrives from outside.
        from ascent import leading_edge

        def glint(t):
            at = START + t
            p = leg.sparks(leading_edge(at), -1)
            return 1.31 * (leg.project(p, at)[0] - 0.5)

        air(11.1, 2.37, 1060, 3260, 0.00117, glint(11.1), glint(13.47))
        air(12.51, 2.29, 2090, 4830, 0.00112, glint(12.51), glint(14.64))
        for t in rng.uniform(11.06, 14.49, 53):
            note = rng.choice([1318.51, 1975.53, 2637.02, 3322.44])
            glass(
                t,
                note * rng.uniform(0.986, 1.014),
                rng.uniform(0.00122, 0.00395),
                glint(t),
                rng.uniform(0.042, 0.163),
            )
        glass(14.51, 1975.53, 0.00356, glint(14.51), 0.29)
    return room(sound)


def cloud_sound(bed):
    """Soften just the high air as the cabin reflection fills the pane."""
    start = 59 * RATE
    section = bed[start : 73 * RATE]
    t = 59 + np.arange(len(section)) / RATE
    ease = PASSAGE["smooth"]
    veil = ease(t, 60.7, 64.9) * (1 - ease(t, 66.9, 71.5))
    high = butter(2, 1580, fs=RATE, btype="highpass", output="sos")
    # Keep the low wheel rhythm and all of its transients in sync.
    section -= 0.22 * veil[:, None] * sosfiltfilt(high, section, axis=0)


def soundtrack(track, target, edition="B28"):
    leg = crossing(edition)
    duration = leg.end - START
    deck = {}
    if edition in CLIMBS:
        deck = {"deck": when(leg.edge - 90, leg.odometer), "deck_end": leg.arrival}
    PASSAGE["crossings"](track, [exhaust(leg, cutoff=leg.end + 3.0)], **deck)
    bed, rate = sf.read(track, start=START * RATE, frames=duration * RATE)
    if rate != RATE or bed.shape != (RATE * duration, 2):
        raise ValueError("Expected a 48 kHz stereo carriage recording")
    mix = bed
    mix[: LENGTH * RATE] += chimes(leg)
    if edition in CLIMBS:
        cloud_sound(mix)
    if not np.isfinite(mix).all() or np.max(np.abs(mix)) > 0.9:
        raise ValueError("Check the carriage and ice levels")
    sf.write(target, mix, rate, subtype="PCM_24")


def clean(args, seat, cache, start):
    # Retakes of the gesture or the sound reuse every single scene exposure.
    folder = picture_cache(
        cache,
        args.width,
        args.samples,
        seat,
        extra=(PROFILE, PROFILES, HEADROOM, ROOM, ROOT / "sound/source/passage.py"),
        exclude=FROST_FILES,
    )
    name = {
        "B28": "bodo",
        "B29": "rails",
        "B30": "ascent",
        "B31": "home-shore",
    }[args.edition]
    plate = folder / (name + ".mkv")
    if not plate.is_file():
        ride = picture(seat, args.width, args.samples, args.edition)
        end = ride.travel.leg.end * FPS
        encode_section(args.ffmpeg, ride, plate, range(FIRST, end), start)
    return plate


def frost(ff, plate, eyes, width, reel, start, edition="B28"):
    with av.open(str(plate)) as reader:
        stream = reader.streams.video[0]
        stream.codec_context.thread_type = "AUTO"
        frames = reader.decode(video=0)

        class OnGlass(Frost):
            def render(self, n):
                frame = next(frames)
                if (frame.width, frame.height) != (self.w, self.h):
                    raise ValueError("Clean plate and glass need the same dimensions")
                rgb = frame.to_ndarray(format="rgb24")
                return self.mix(n, rgb.tobytes())

        encode_section(ff, OnGlass(width, eyes, edition), reel, range(len(eyes)), start)
        if next(frames, None) is not None:
            raise ValueError("Unexpected extra frames in the clean plate")


def render(args, scratch):
    start = monotonic()
    cache = args.cache or scratch
    leg = crossing(args.edition)
    duration = leg.end - START
    rates = PASSAGE["BODO_RATES"] if args.edition == "B29" else None
    acoustics = None
    if args.edition in CLIMBS:
        rates, acoustics = PASSAGE["ASCENT_RATES"], PASSAGE["OPEN_WATER"]
    track, seat = carriage(
        args,
        scratch,
        cache,
        rates=rates,
        frames=(FIRST, duration * FPS),
        acoustics=acoustics,
    )
    plate = clean(args, seat, cache, start)
    eyes = seat.eyes[FIRST - seat.first : FIRST - seat.first + duration * FPS]
    seat.lit.cache_clear()
    del seat
    gc.collect()
    print("Frost over", plate, flush=True)
    mix, reel, target = (
        scratch / "sound.wav",
        scratch / "frost.mkv",
        scratch / "film.mp4",
    )
    soundtrack(track, mix, args.edition)
    frost(args.ffmpeg, plate, eyes, args.width, reel, start, args.edition)
    film(
        args.ffmpeg,
        reel,
        mix,
        target,
        0,
        duration,
        title=TITLES[args.edition],
        credits=CREDITS,
    )
    target.replace(args.output)
    print(args.output, round(monotonic() - start, 2), "s elapsed", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", choices=HARBOUR, default="B28")
    parser.add_argument("--width", type=int, default=1280)
    parser.add_argument("--samples", type=int, default=56)
    parser.add_argument("--engine", help="Python executable with bpy 5.2.5")
    parser.add_argument(
        "--cache", type=Path, help="Reuse lit cloth and clean harbour exposures"
    )
    parser.add_argument("--cpu", action="store_true", help="Use CPU for Cycles")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    args = parser.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    if args.width < 320 or args.width % 32 or args.samples < 1:
        parser.error(
            "Width must be a multiple of 32 and at least 320. Use a positive sample count."
        )
    if not shutil.which(args.ffmpeg):
        parser.error("Set --ffmpeg to an FFmpeg executable")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".bodo-", dir=args.output.parent) as tmp:
        render(args, Path(tmp))


if __name__ == "__main__":
    main()
