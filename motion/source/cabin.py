"""B22. A small movement of the carriage at a joint in the rails.

From the repository root, in the motion environment:
    python motion/source/cabin.py --engine /path/to/bpy-python --output B22-review.mp4

The default cut covers 12 to 24 seconds of B21. The renderer uses the
complete minute for motion and sound so a late start has no settling frames.
"""

import argparse
import os
import shutil
import subprocess
from bisect import bisect_left
from hashlib import sha256
from math import cos, sin
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from time import monotonic

import av
import numpy as np
import soundfile as sf
from herd import Herd
from journey import Ride, texture
from suspension import RATE, catch, poses_and_keys, responses
from window_seat import FPS, ROOT, SHUTTER, SOURCE
from winter_line import SECONDS, design

SAMPLES = 64
SCALE = 3


def camera(height, pitch, roll):
    """World-to-view transform around the observer, after track translation."""
    c, s = cos(pitch), sin(pitch)
    u, v = cos(roll), sin(roll)
    m = np.eye(4, dtype="f4")
    m[:3, :3] = [[u, -v * c, v * s], [v, u * c, -u * s], [0, s, c]]
    m[:3, 3] = -height * m[:3, 1]
    return m


def frames_for(track, first, count, width, *, onward=False, passage=None):
    if passage is not None:
        joints = passage["render"](track)
        return sample_ride(track, first, count, width, joints, passage["LENGTH"], True)
    joints = run_path(str(ROOT / "sound/source/quiet.py"))["render"](
        track, onward=onward
    )
    return sample_ride(
        track, first, count, width, joints, 90 if onward else SECONDS, onward
    )


def sample_ride(
    track, first, count, width, joints, duration, brass_sound, *, drive=None
):
    data, rate = sf.read(drive or track)
    if rate != 48000 or data.shape != (duration * rate, 2):
        raise ValueError("Expected the complete stereo carriage recording")
    _, eyes, fabric = responses(data, joints)
    if brass_sound:
        # Only the wheels drive the suspension. Mix the close brass afterwards.
        if drive is not None:
            del data
            data, rate = sf.read(track)
            if rate != 48000 or data.shape != (duration * rate, 2):
                raise ValueError("Expected the complete stereo carriage recording")
        run_path(str(ROOT / "sound/source/latch.py"))["add_latches"](data, joints)
        if not np.isfinite(data).all() or np.max(np.abs(data)) > 0.75:
            raise ValueError("Check the carriage mix before encoding")
        sf.write(track, data, rate, subtype="PCM_24")
    frames = np.arange(first, first + count)
    # The hinge can move appreciably even within the half-frame shutter.
    times = frames[:, None] / FPS + SHUTTER * (np.arange(5) - 2) / 5
    brass = catch(times, joints)
    indices = frames * (RATE // FPS)
    poses, keys = poses_and_keys(fabric[indices], width)
    return poses, keys, eyes[indices], brass


def directory(cache, poses):
    h = sha256(poses.tobytes())
    h.update(str((SAMPLES, SCALE)).encode())
    for name in ("drapery.py", "curtain_rig.py"):
        h.update((SOURCE / name).read_bytes())
    return cache / h.hexdigest()[:20]


def render_fabric(cache, poses, engine, cpu):
    folder = directory(cache, poses)
    folder.mkdir(parents=True, exist_ok=True)
    if all((folder / f"{k:05}.png").is_file() for k in range(len(poses))):
        return folder
    if not engine:
        raise ValueError("Use --engine to supply the Python executable with bpy 5.2.5")
    motion = folder / "angles.npy"
    np.save(motion, poses)
    cmd = [
        engine,
        str(SOURCE / "curtain_rig.py"),
        "--motion",
        str(motion),
        "--output",
        str(folder),
        "--samples",
        str(SAMPLES),
        "--scale",
        str(SCALE),
    ]
    if cpu:
        cmd.append("--cpu")
    subprocess.run(cmd, check=True)
    return folder


class Cabin:
    """Keep just the two fabric exposures surrounding the requested time."""

    reduction = 1

    def __init__(self, first, keys, eyes, brass, folder):
        self.first = first
        self.keys = keys
        self.eyes = eyes
        self.brass = brass
        self.folder = folder
        self.loaded = {}

    def install(self, ctx, view):
        size = (320 * SCALE // self.reduction, 544 * SCALE // self.reduction)
        self.textures = [texture(ctx, size, 4, "f1") for _ in range(2)]
        view["drapeA"].value = 14
        view["drapeB"].value = 15

    def pixels(self, j):
        with av.open(str(self.folder / f"{j:05}.png")) as stream:
            frame = next(stream.decode(video=0))
            rgba = frame.to_ndarray(format="rgba")
        if rgba.shape[:2] != (544 * SCALE, 320 * SCALE):
            raise ValueError("Unexpected Cycles crop")
        # Premultiply before filtering across loose yarn and the jamb.
        rgba[:, :, :3] = (
            (rgba[:, :, :3].astype("u2") * rgba[:, :, 3:] + 127) // 255
        ).astype("u1")
        return rgba

    def expose(self, ride, n):
        i = n - self.first
        height, pitch, roll, head, tilt = self.eyes[i]
        m = camera(height, pitch, roll).T.copy()
        for program in (ride.view, ride.scenery, ride.smoke):
            program["observer"].write(m)
        if ride.artists is not None:
            ride.artists.p["observer"].write(m)
        ride.scenery["rise"].value = height
        view = ride.view
        view["rise"].value = height
        view["seat"].value = (head, tilt)
        view["hinge"].value = self.brass[i].tolist()
        k = bisect_left(self.keys, i)
        a = max(0, k - 1)
        mix = (i - self.keys[a]) / max(1, self.keys[k] - self.keys[a])
        view["exposureMix"].value = mix
        self.loaded = {j: tex for j, tex in self.loaded.items() if j in (a, k)}
        for j, unit in [(a, 14), (k, 15)]:
            if j not in self.loaded:
                tex = next(t for t in self.textures if t not in self.loaded.values())
                tex.write(self.pixels(j).tobytes())
                tex.build_mipmaps()
                self.loaded[j] = tex
            self.loaded[j].use(unit)


def film(
    ff,
    source,
    track,
    output,
    start,
    duration,
    *,
    title="A little sway",
    credits="",
    complete_mix=False,
):
    fades = (
        f"atrim=start={start}:duration={duration},asetpts=PTS-STARTPTS,"
        f"afade=t=in:st=0:d=0.35,afade=t=out:st={duration - 0.8}:d=0.8"
    )
    video = (
        f"setpts=N/({FPS}*TB),"
        "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,"
        "format=yuv420p,setsar=1,"
        "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"
    )
    subprocess.run(
        [
            ff,
            "-nostdin",
            "-v",
            "error",
            *(["-f", "concat"] if source.suffix == ".ffconcat" else []),
            "-i",
            str(source),
            "-i",
            str(track),
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-vf",
            video,
            *([] if complete_mix else ["-af", fades]),
            "-r",
            str(FPS),
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-crf",
            "12",
            "-g",
            str(FPS * 2),
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_range",
            "tv",
            "-x264-params",
            "aq-mode=3:aq-strength=0.86:ipratio=1.16:pbratio=1.17",
            "-preset",
            "medium",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-movflags",
            "+faststart",
            "-metadata",
            f"title=North Pole Express | {title}",
            "-metadata",
            "comment=Train wheels recorded by Ural-66, CC0. Edited and mixed for North Pole Express."
            + credits,
            str(output),
        ],
        check=True,
    )


def render(args, folder):
    first, count = args.start * FPS, args.duration * FPS
    track = folder / "inside.wav"
    poses, keys, eyes, brass = frames_for(track, first, count, args.width)
    cache = args.cache or folder
    sheets = render_fabric(cache, poses, args.engine, args.cpu)
    print(len(poses), "Cycles poses in", sheets, flush=True)
    seat = Cabin(first, keys, eyes, brass, sheets)
    start = monotonic()
    ride = Ride(design("B21"), args.width, args.samples, SECONDS, Herd, "B22", seat)
    piece = folder / "picture.mkv"
    cmd = [
        args.ffmpeg,
        "-nostdin",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-video_size",
        f"{ride.w}x{ride.h}",
        "-framerate",
        str(FPS),
        "-i",
        "-",
        "-c:v",
        "libx264rgb",
        "-crf",
        "0",
        "-preset",
        "ultrafast",
        "-threads",
        "6",
        "-g",
        str(FPS * 2),
        str(piece),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        try:
            for i in range(count):
                proc.stdin.write(ride.render(first + i))
                if (i + 1) % FPS == 0:
                    print(
                        (i + 1) // FPS,
                        "s of picture at",
                        round(monotonic() - start, 1),
                        flush=True,
                    )
        finally:
            proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Could not encode the picture")
    target = folder / "film.mp4"
    film(args.ffmpeg, piece, track, target, args.start, args.duration)
    target.replace(args.output)
    print(args.output, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--start", type=int, default=12)
    p.add_argument("--duration", type=int, default=12)
    p.add_argument("--width", type=int, default=1920)
    p.add_argument("--samples", type=int, default=56)
    p.add_argument(
        "--cache", type=Path, help="Store and resume the Cycles exposures here"
    )
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--engine", help="Python executable with bpy 5.2.5")
    p.add_argument("--cpu", action="store_true", help="Use the CPU for the Cycles pass")
    p.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    args = p.parse_args()
    if args.output.exists():
        raise FileExistsError(args.output)
    if not shutil.which(args.ffmpeg):
        p.error("Set --ffmpeg to an FFmpeg executable")
    if args.start < 0 or args.duration < 2 or args.start + args.duration > SECONDS:
        p.error("Choose at least two seconds within the minute")
    if args.samples < 1 or args.width < 320 or args.width % 32:
        p.error(
            "Use a width divisible by 32 and at least 320, and a positive sample count"
        )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".cabin-", dir=args.output.parent) as tmp:
        render(args, Path(tmp))


if __name__ == "__main__":
    main()
