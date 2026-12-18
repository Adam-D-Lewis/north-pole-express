"""One clock for the six-minute journey. Cut points are frame boundaries."""

from pathlib import Path

import av

FPS = 48
SIZE = (1280, 720)
MEDIA = Path(__file__).resolve().parents[1]
OPENING = MEDIA / "B33-all-aboard.mp4"
FJORD = MEDIA / "B27-across-the-sound.mp4"
FLIGHT = MEDIA / "B31-the-home-shore.mp4"

WOOD = 83
FORK = 88
SHORE = 86
CLEAR = 93
PASSAGE = 172
MOUTH = 174.5
EXIT = 204.625
HARBOUR = 203.5
WATER = 207.5
CLOUD = 280
END = 360


def frame(t):
    return round(FPS * t)


def frames(a, b):
    return range(frame(a), frame(b))


def source(path, span):
    """Seek by source timestamps. Never round a fractional edit to a keyframe."""
    options = {"safe": "0"} if path.suffix == ".ffconcat" else {}
    with av.open(str(path), options=options) as stream:
        v = stream.streams.video[0]
        v.codec_context.thread_count = 5
        v.codec_context.thread_type = "AUTO"
        if v.average_rate != FPS:
            raise ValueError(f"Expected {FPS} frames per second in {path}")
        if span.start:
            stream.seek(int((span.start - 0.05) / FPS / v.time_base), stream=v)
        number = span.start
        for f in stream.decode(video=0):
            tick = round(f.time * FPS)
            if tick < span.start:
                continue
            if number != tick:
                raise ValueError(f"{path.name} expected frame {number}, found {tick}")
            if f.format.name == "gbrp":
                yield f.to_ndarray(format="rgb24")
            else:
                yield f.to_ndarray(
                    format="rgb24",
                    width=SIZE[0],
                    height=SIZE[1],
                    interpolation="LANCZOS",
                    src_colorspace="ITU709",
                )
            number += 1
            if number == span.stop:
                return
        if number != span.stop:
            raise EOFError(f"Short section in {path}")


def picture(path, t):
    return next(source(path, range(frame(t), frame(t) + 1)))
