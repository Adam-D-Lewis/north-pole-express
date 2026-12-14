"""Scene-linear grading, optical diffusion and delivery transforms."""

import sys
from pathlib import Path
import OpenEXR as ex
import numpy as np
import cv2 as cv

cv.setNumThreads(6)


def read(path, depth=False):
    with ex.File(str(path)) as f:
        rgba = next(iter(f.channels(0).values())).pixels.astype("f4")
        if depth:
            z = f.channels(1)["ViewLayer.Depth.Z"].pixels.astype("f4")
            return rgba, z
        return rgba


def over(bg, fg):
    return fg[:, :, :3] + bg * (1.0 - fg[:, :, 3:])


def blur(img, r):
    return cv.GaussianBlur(img, (0, 0), r)


def halo(col):
    h, w = col.shape[:2]
    s = w / 1280
    src = np.minimum(np.maximum(col - 0.67, 0.0), 22.0)
    gl = np.zeros_like(src)
    for radius, k, f in [(2.2, 0.067, 1), (6.5, 0.058, 2), (18, 0.044, 4), (54, 0.032, 8)]:
        img = src if f == 1 else cv.resize(src, (w // f, h // f), interpolation=cv.INTER_AREA)
        res = blur(img, radius * s / f)
        gl += (res if f == 1 else cv.resize(res, (w, h))) * k
    return gl


def tone(img, expo=1.0, diff=1, vig=0.135):
    h, w = img.shape[:2]
    scene = np.maximum(0.0, img * expo)
    if diff:
        scene += halo(scene) * diff
    if vig:
        x = np.linspace(-1.0, 1.0, w, dtype="f4")
        y = np.linspace(-1.0, 1.0, h, dtype="f4")
        scene *= 1.0 - vig * ((x[None, :] ** 2 + 0.71 * y[:, None] ** 2) ** 1.45)[:, :, None]
    q = scene
    col = (q * (2.51 * q + 0.048)) / (q * (2.43 * q + 0.6) + 0.162)
    col = np.sqrt(np.maximum(col, 0.0))
    col = col * (1.036 - 0.033 * col)
    col = col * (1.0 - col) * 0.046 + col
    return np.minimum(1.0, col * 0.975 + np.array([0.022, 0.025, 0.043], dtype="f4"))


def picture(path, img, linear=True, **kwargs):
    if linear:
        img = tone(img[:, :, :3], **kwargs)
    pp = (np.clip(img[:, :, :3], 0.0, 1.0) * 255.0 + 0.5).astype("u1")[:, :, ::-1]
    cv.imwrite(str(path), pp, [cv.IMWRITE_JPEG_QUALITY, 96])


if __name__ == "__main__":
    src = read(sys.argv[1])
    print("rgba", src.shape, np.percentile(src[:, :, :3], [1, 25, 50, 85, 95, 99, 99.9, 100]))
    picture(sys.argv[2], src, expo=float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
