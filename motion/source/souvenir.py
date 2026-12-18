"""Expose the ticket and change focus as the carriage lights dissolve."""

from pathlib import Path

import cv2
import numpy as np
import OpenEXR
from reunion import soft
from short_route import SIZE, frame

FIRST = 73.5
CLEAR = 75.85
FADE = 78.86
BLACK = 79.875


def soften(a, blur):
    if blur < 0.23:
        return a
    return cv2.GaussianBlur(a, (0, 0), blur)


class Ticket:
    def __init__(self, folder):
        self.folder = Path(folder)
        w, h = SIZE
        y, x = np.mgrid[0:h, 0:w].astype("f")
        self.light = (
            1 - 0.162 * ((x / w * 2 - 1) ** 2 + 0.71 * (y / h * 2 - 1) ** 2) ** 1.45
        )[:, :, None]
        self.light = self.light * np.float32([0.976, 0.929, 1])
        self.dither = (
            np.random.default_rng(81).uniform(-0.39, 0.39, (h, w, 1)).astype("f")
        )

    def expose(self, n):
        with OpenEXR.File(str(self.folder / f"{n:04}.exr")) as file:
            rgb = file.channels()["RGBA"].pixels[:, :, :3].astype("f")
        w, h = SIZE
        light = rgb.copy()
        for k, b, scale in [(5, 0.79, 0.044), (25, 0.64, 0.061)]:
            low = cv2.resize(rgb, (w // k, h // k), interpolation=cv2.INTER_AREA)
            light += cv2.resize(np.maximum(low - b, 0), SIZE) * scale
        x = np.maximum(0, light * self.light)
        film = np.sqrt(
            np.clip((x * (2.51 * x + 0.048)) / (x * (2.43 * x + 0.6) + 0.162), 0, 1)
        )
        film *= 1.036 - 0.033 * film
        return np.minimum(
            (film + film * (1 - film) * 0.046) * 0.975
            + np.float32([0.022, 0.025, 0.043]),
            1,
        )

    def print(self, t, image):
        if t < FIRST:
            return image
        ticket = self.expose(frame(t))
        # Dissolve in light. The white points in the lamps and on the foil
        # should stay luminous as the old pane slips out of focus.
        if t < CLEAR:
            u = soft(t, FIRST, CLEAR)
            outgoing = (
                np.frombuffer(image, "u1").reshape(SIZE[1], SIZE[0], 3).astype("f")
                / 255
            )
            a = soften(outgoing**2, 11.2 * u * u)
            b = soften(ticket**2, 9.5 * (1 - u) ** 2)
            ticket = np.sqrt((1 - u) * a + u * b)
        fade = 1 - soft(t, FADE, BLACK)
        return np.clip(np.rint(255 * fade * ticket + self.dither), 0, 255).astype("u1")
