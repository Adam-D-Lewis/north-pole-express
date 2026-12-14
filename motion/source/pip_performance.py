"""B17's selected acting take, from the Pip17 Wan plate.

Use render.py Pip17 and then pip_performance.py --bake DEST.mkv to retime
the take. The selected RGBA layer is bundled so the window can be rendered
with no model cache. The boot line never moves off its branch.
"""

from argparse import ArgumentParser
from functools import lru_cache
from pathlib import Path

import av
import numpy as np
import skia as sk
from icework import Glass, ease, glide
from pip_coat import beanie, draw_pip
from pip_frost import PIP_BOX, pose

LAYER = Path(__file__).with_name("performances") / "Pip17.mkv"
START = 11.50
RATE = 24
# Display time, fractional source frame. Shorten the closed-eye hold in the
# original take, keeping the lift of the hand, scarf follow-through and laugh.
TIMES = (
    (START, 0),
    (11.65, 0.35),
    (11.87, 3.6),
    (12.04, 9),
    (12.22, 15.2),
    (12.45, 18.3),
    (12.96, 21),
    (13.37, 24.8),
    (13.81, 27.5),
    (14.09, 30),
    (14.38, 33.7),
    (14.96, 40),
)


def source_frame(t):
    return glide(t, *TIMES)


def mitten(t):
    """Top of the moving mitten, tracked on the actual take in plate pixels."""
    if t < START:
        return pose(t)["target"]
    u = source_frame(t)
    x = np.interp(
        u,
        [0, 2, 8, 10, 16, 20, 22, 24, 26, 28, 40],
        [384, 385, 384, 383, 383, 385, 385, 386, 386, 385, 385],
    )
    y = np.interp(
        u,
        np.arange(0, 41, 2),
        [
            266,
            252,
            242,
            234,
            229,
            226,
            226,
            226,
            228,
            232,
            237,
            243,
            249,
            255,
            261,
            264,
            267,
            268,
            269,
            269,
            269,
        ],
    )
    return 202 + x / 1.28, 258 + y / 1.28


def cutout(picture):
    """Recover soft translucent edges and dark interiors from a black plate."""
    import cv2 as cv

    value = picture.max(axis=2)
    core = (value > 0.133).astype(np.uint8)
    # Preserve the shaded coat, eyes and hat, including their darkest pixels.
    inside = cv.morphologyEx(core, cv.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    cv.floodFill(inside, None, (0, 0), 2)
    density = cv.GaussianBlur((inside != 2).astype("f4"), (5, 5), 0.86)
    alpha = np.maximum(value, 0.82 * density + 0.13 * value)
    alpha *= np.clip((value - 0.022) / 0.071, 0.0, 1.0) + (value < 0.093) * density * np.clip(
        (0.093 - value) / 0.071, 0.0, 1.0
    )
    alpha = np.clip(alpha, 0.0, 1.0)
    rgb = picture / np.maximum(0.001, alpha[:, :, None])
    rgba = np.dstack((rgb, alpha))
    rgba[alpha < 0.012] = 0.0
    return (np.clip(rgba, 0.0, 1.0) * 255 + 0.5).astype(np.uint8)


def bake(dst):
    import subprocess

    import torch
    from finish import interpolate, loadmodel, readrender
    from render import BASE, FFMPEG, get_shot

    take = get_shot("Pip17")
    src = BASE / "out" / (take["id"] + ".mkv")
    at = torch.tensor([source_frame(START + i / RATE) for i in range(84)], dtype=torch.float32)
    with torch.inference_mode():
        video = readrender(src)
        assert video.shape == (41, 3, 512, 448)
        frames = interpolate(video, loadmodel(), at).permute(0, 2, 3, 1).numpy()
    dst.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(FFMPEG),
        "-nostdin",
        "-v",
        "error",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-s",
        "448x512",
        "-framerate",
        str(RATE),
        "-i",
        "-",
        "-pix_fmt",
        "bgra",
        "-c:v",
        "ffv1",
        "-level",
        "3",
        "-slicecrc",
        "1",
        "-metadata",
        "title=Pip's reaction | " + take["id"],
        str(dst),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
        for pic in frames:
            proc.stdin.write(cutout(pic).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Could not encode the RGBA performance")
    print(dst, dst.stat().st_size)


@lru_cache(1)
def selected():
    with av.open(str(LAYER)) as take:
        images = [
            sk.Image.fromarray(
                f.to_ndarray(format="rgba"),
                colorType=sk.kRGBA_8888_ColorType,
                alphaType=sk.kUnpremul_AlphaType,
                copy=True,
            )
            for f in take.decode(video=0)
        ]
    assert len(images) == 84
    return images


def draw(t):
    if t <= START:
        return draw_pip(t, hat=beanie)
    i = min(83, round((t - START) * RATE))
    p = Glass(PIP_BOX)
    p.c.drawImageRect(
        selected()[i],
        sk.Rect.MakeXYWH(202, 258, 350, 400),
        sk.SamplingOptions(sk.CubicResampler.Mitchell()),
    )
    if i < 4:
        held = draw_pip(START, hat=beanie)
        u = ease(0, 4, i)
        p.data[:] = np.rint(held.data * (1 - u) + p.data * u).astype("uint8")
    return p


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--bake", type=Path, required=True)
    bake(parser.parse_args().bake)
