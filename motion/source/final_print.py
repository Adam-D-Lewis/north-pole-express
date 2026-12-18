"""Frame-exact, two-pass H.264 print from 48 fps RGB lossless reels."""

import os
import subprocess

from onward import CREDITS
from short_route import FPS, frame

TITLE = "North Pole Express"
PROGRAM = "A Christmas journey from Mo i Rana to the North Pole, in miniature."
CREDIT = (
    "Train wheels recorded by Ural-66, CC0. Edited and mixed for North Pole Express."
    + CREDITS
)
GRADE = (
    "settb=1/48000,setpts=N*1000,"
    "zscale=matrixin=gbr:matrix=709:rangein=full:range=limited:"
    "primariesin=709:primaries=709:transferin=709:transfer=709:"
    "filter=spline36:dither=ordered,format=yuv420p,setsar=1"
)

# Give the small faces and fine strokes of frost enough detail against
# moving snow. The busiest stretch passes the post office and sleigh.
PRIORITY = (
    (45, 74.75, 1.136),  # Pip draws the calf
    (74.75, 85.625, 1.05),
    (207.5, 222.5, 1.084),  # rails over the harbour
    (299.5, 306.5, 1.5),  # elves, letters and parcels
    (306.5, 312.5, 1.215),  # approach to the platform
    (314, 353.5, 1.07),  # return of the pom-pom
)


def compression(end):
    settings = (
        "rc-lookahead=168:qcomp=0.605:aq-mode=3:aq-strength=0.58:merange=36:trellis=2"
    )
    zones = [
        f"{frame(a)},{frame(min(b, end)) - 1},b={weight}"
        for a, b, weight in PRIORITY
        if a < end
    ]
    if zones:
        settings += ":zones=" + "/".join(zones)
    return settings


def splice(work, cuts, name="journey"):
    lines = ["ffconcat version 1.0"]
    end = 0
    for key, (lo, hi) in cuts.items():
        if lo != end or hi <= lo:
            raise ValueError(f"Gap or overlap before {key}")
        file = work / f"{key}.mkv"
        if not file.is_file():
            raise FileNotFoundError(file)
        lines.extend([f"file '{file.name}'", f"duration {hi - lo:g}"])
        end = hi
    manifest = work / (name + ".ffconcat")
    manifest.write_text("\n".join(lines) + "\n")
    return manifest, end


def encode(ff, work, output, cuts, rate, *, sound=True, preset="veryslow"):
    import av

    name = output.stem
    manifest, end = splice(work, cuts, name)
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = output.with_name("." + name + ".partial.mp4")
    for i in (1, 2):
        cmd = [
            ff,
            "-nostdin",
            "-loglevel",
            "warning",
            "-y",
            "-threads",
            "5",
            "-i",
            manifest,
        ]
        if i == 2 and sound:
            cmd += ["-i", work / "mix.wav"]
        cmd += [
            "-map",
            "0:v:0",
            "-vf",
            GRADE,
            "-r",
            str(FPS),
            "-fps_mode",
            "cfr",
            "-c:v",
            "libx264",
            "-preset",
            preset,
            "-b:v",
            f"{rate}k",
            "-profile:v",
            "high",
            "-level:v",
            "4.1",
            "-pix_fmt",
            "yuv420p",
            "-threads",
            "16",
            "-color_range",
            "tv",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-g",
            "192",
            "-keyint_min",
            "36",
            "-refs",
            "7",
            "-bf",
            "8",
            "-x264-params",
            compression(end),
            "-pass",
            str(i),
            "-passlogfile",
            str(work / (name + "-stats")),
            "-progress",
            str(work / f"{name}-pass{i}.txt"),
            "-stats_period",
            "5",
        ]
        if i == 1:
            cmd += ["-an", "-f", "null", os.devnull]
        else:
            if sound:
                cmd += [
                    "-map",
                    "1:a:0",
                    "-c:a",
                    "aac",
                    "-ar",
                    "48000",
                    "-ac",
                    "2",
                    "-b:a",
                    "224k",
                ]
            cmd += [
                "-movflags",
                "+faststart",
                "-video_track_timescale",
                "48000",
                "-metadata",
                f"title={TITLE}",
                "-metadata",
                f"description={PROGRAM}",
                "-metadata",
                f"comment={CREDIT}",
                staging,
            ]
        print(f"Encoding pass {i}, {end:g} seconds at {rate} kbit/s", flush=True)
        subprocess.run(cmd, check=True)
    with av.open(str(staging)) as movie:
        v = movie.streams.video[0]
        if (
            v.frames != frame(end)
            or v.duration * v.time_base != end
            or v.average_rate != FPS
        ):
            raise ValueError("Unexpected print duration or cadence")
        if sound:
            a = movie.streams.audio[0]
            if (
                abs(float(a.duration * a.time_base) - end) > 0.001
                or a.codec_context.sample_rate != 48000
            ):
                raise ValueError("Unexpected audio duration or sample rate")
    staging.replace(output)
    print(output.resolve(), output.stat().st_size, "bytes", flush=True)
