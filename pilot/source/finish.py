"""Composite in linear light. Leave the grade, optical glow and fine grain to the end."""

from pathlib import Path
import os, sys, time, json, argparse
import numpy as np
import cv2 as cv
from functools import lru_cache
from story import W, FOCAL, HORIZON, FPS, screen, seat, bump, ease, distance
from grade import over, read, blur, tone, picture
from firmament import Sky, color, flare
from optics import snow_field, cloud_kernel, wavelets, glazing, sky_glow, steam, flakes, grain
from elf import perform

cv.setNumThreads(1)
H = W * 9 // 16


@lru_cache(1)
def static():
    return read("renders/0000.exr", True)


@lru_cache(1)
def porter(step):
    return read(f"stage/C{step:03d}.exr")


class Film:
    def __init__(self):
        self.sky = Sky(W)
        self.field = snow_field()
        self.ripple = wavelets()
        self.stove = json.loads(Path("cache/chimneys.json").read_text())
        self.marks = json.loads(Path("cache/lamp.json").read_text())
        self.smoke = [cloud_kernel(i * 759 + 112) for i in range(17)]
        self.grain = np.random.default_rng(1403).standard_normal((H + 120, W + 120), dtype="f4")

    def shot(self, n):
        n = int(n)
        t = n / FPS
        if n < 297:
            a, d = static()
            ext, z = a.copy(), d.copy()
            if t >= 10.0:
                sx, sy, sz = screen((0, 7.7, 1.745), t)
                m = cv.getRotationMatrix2D((W / 2, H * HORIZON), seat(t)[1][1] * 180 / np.pi, 1.0)
                m[:, 2] += (sx - W / 2, sy - H * HORIZON)
                ext = cv.warpAffine(ext, m, (W, H), borderMode=cv.BORDER_REPLICATE)
                z = cv.warpAffine(z, m, (W, H), flags=cv.INTER_NEAREST, borderMode=cv.BORDER_REPLICATE)
        else:
            ext, z = read(f"renders/{n:04d}.exr", True)
        # Atmospheric depth between the felt hills.
        depth = blur(np.minimum(z / 1200.0, 1.0), 1.65)
        weight = (1.0 - np.exp(-np.minimum(depth**0.94 * 1.09, 0.88))) * ext[:, :, 3]
        ext[:, :, :3] *= 1.0 - weight[:, :, None]
        ext[:, :, :3] += color([0.068, 0.112, 0.226]) * weight[:, :, None]
        img = over(self.sky.draw(t), ext)
        hand = None
        if 9 <= n // 2 <= 121:
            puppet = porter(n // 2)
            img = over(img, puppet)
            z[puppet[:, :, 3] > 0.34] = 2.9
            hand = self.marks[str(n // 2)][1]
        sky_glow(img, z, t, self.ripple)
        steam(img, z, t, self.stove, self.marks, self.smoke)
        flakes(img, z, t, self.field)
        img, window, ice = glazing(img, t, hand)
        perform(img, t)
        img = over(over(img, ice), window)
        out = tone(img, expo=0.972 - 0.053 * ease(16, 42, t), diff=1.14, vig=0.133)
        return grain(out, self.grain, n)


def batch(nums):
    film = Film()
    for j in nums:
        target = Path(f"frames/{j:04d}.png")
        if target.is_file():
            continue
        picture_name = target.with_name(f"{j:04d}.tmp.png")
        b = film.shot(j)
        cv.imwrite(str(picture_name), b[:, :, ::-1], [cv.IMWRITE_PNG_COMPRESSION, 1])
        picture_name.replace(target)
        if j % 29 == 0:
            print("Composited", j, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("times", type=float, nargs="*")
    parser.add_argument("--range", nargs=2, type=int)
    parser.add_argument("--jobs", type=int, default=6)
    args = parser.parse_args()
    if args.range:
        from concurrent.futures import ProcessPoolExecutor

        start, end = args.range
        spans = [s for s in np.array_split(np.arange(start, end), args.jobs) if len(s)]
        with ProcessPoolExecutor(args.jobs) as executor:
            list(executor.map(batch, spans))
    else:
        film = Film()
        for t in args.times:
            begin = time.time()
            b = film.shot(round(t * FPS))
            cv.imwrite(f"check/F{t:g}.jpg", b[:, :, ::-1], [cv.IMWRITE_JPEG_QUALITY, 97])
            print(t, round(time.time() - begin, 3))
