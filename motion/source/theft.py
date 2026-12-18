"""B32. Time the three performers on the inside face of the glass."""

from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

import little_bow as pip
import stolen_wool as wool
import turn_and_trot as calf
from frost_calf import START
from frost_pass import Pane
from icework import COLD, PEARL, SILK, Glass, bump, ease, radial
from snowfall import flowers, glimmer, magic
from window_seat import FPS

LEAD = 2
TAPS = (1.90, 2.17)
OFFSET = 110
FERNS = (113, 490, 1024, 202)
SPARKS = (161, 212, 977, 460)


def path(t):
    """Grow from the first hoof prints, just ahead of the calf's return."""
    p = flowers(t, grounded=True, box=FERNS)
    for i, (a, b, branch, h, w) in enumerate(
        (
            (
                13.94,
                15.15,
                "M655 601 C614 590 601 605 561 599 Q546 598 550 583",
                9,
                1.74,
            ),
            (
                14.45,
                15.61,
                "M630 605 C644 597 672 594 694 599 Q733 607 766 600",
                8,
                1.38,
            ),
            (
                17.78,
                19.51,
                "M747 598 C797 605 855 592 921 599 C981 605 1031 590 1093 601",
                12,
                2.6,
            ),
            (
                18.39,
                19.49,
                "M860 598 C885 552 923 549 918 573 Q917 580 909 575",
                10,
                1.96,
            ),
            (
                18.49,
                19.55,
                "M875 600 C934 634 919 664 983 659 Q1029 652 1005 639 Q994 635 992 644",
                10,
                2.05,
            ),
            (18.85, 19.83, "M919 598 Q990 598 998 556 Q1008 530 1022 546", 9, 1.6),
            (
                18.95,
                19.87,
                "M942 601 Q932 620 979 616 C1004 615 1060 678 1094 622",
                11,
                1.85,
            ),
            (19.14, 20.02, "M980 593 Q1017 599 1042 576 Q1064 557 1051 548", 8, 1.58),
            (19.40, 20.1, "M1032 598 C1052 614 1092 611 1107 604", 9, 1.39),
        )
    ):
        if t > a:
            p.feather(
                branch,
                h * 0.86,
                w * 0.8,
                905 + i,
                h * 0.48,
                0,
                SILK if i % 2 else PEARL,
                int(h >= 11),
                grow=ease(a, b, t),
                shine=0.24,
            )
    return p


def knock(p, seconds):
    """Light catches the two taps before a tiny patch clears on the pane."""
    for i, at in enumerate(TAPS):
        u = (seconds - at) / 0.32
        if 0 <= u < 1:
            x, y = 383 + 7 * i, 523 - 8 * i
            glimmer(p, x, y, 2.33, (1 - u) ** 2)
            for j in range(6):
                a = tau * j / 6 + i
                r = 4 + 15 * u
                glimmer(p, x + cos(a) * r, y + sin(a) * r, 0.92, 0.7 * sin(pi * u))
    with p.joint(382, 510, -0.2):
        s = ease(1.92, 2.32, seconds) * (1 - ease(2.49, 2.99, seconds))
        color = "deebff"
        fog = radial(
            0,
            0,
            74,
            color + f"{round(37 * s):02x}",
            color + f"{round(20 * s):02x}",
            color + "00",
        )
        p.dot(0, 0, 74, fog)
        f = ease(2.46, 2.95, seconds)
        for i in range(3):
            p.feather(
                f"M{-49 + 5 * i} {25 + 5 * i} Q-13 -49 {53 - 4 * i} {-20 + 3 * i}",
                4 * s,
                1.2 * s,
                779 + i,
                7,
                0,
                COLD,
                0,
                grow=f,
                shine=0.06,
            )


def flecks(p, t, at, x, y, count, width, rise, life, warm=False):
    if not at <= t <= at + life + 0.052:
        return
    rng = Random(round(at * FPS))
    for _ in range(count):
        u = (t - at - rng.uniform(0, 0.052)) / rng.uniform(life * 0.64, life)
        dx = rng.uniform(-width, width)
        dy = rng.uniform(0.14, 1) * rise
        r = rng.uniform(0.42, 1.46)
        if 0 < u < 1:
            glimmer(
                p,
                x + dx * u,
                y - dy * 4 * u * (1 - u) + 11 * u * u,
                r,
                0.93 * sin(pi * u),
                warm,
            )


def sparks(seconds):
    t = seconds - LEAD
    if 1 < t < 14.93:
        return magic(t, seed=START, grounded=True, box=SPARKS)
    p = Glass(SPARKS, 2)
    if t <= 1:
        knock(p, seconds)
    if 16.84 < t < 17.95:
        x, y = wool.yarn(calf.PLUCK)[0]
        glimmer(p, x - 5, y - 6, 2.86, bump(t, calf.PLUCK, 0.065), True)
        flecks(p, t, calf.PLUCK, x - 6, y, 14, 32, 24, 0.62, True)
    if 18 < t < 21.5:
        flecks(p, t, 18.13, 701, 596, 16, 34, 32, 0.65)
        flecks(p, t, 18.76, 767, 596, 16, 34, 30, 0.62)
        for i in range(4):
            at = calf.TROT + (i + 1) * calf.STEP - calf.STANCE * 0.5
            x = calf.distance(at + calf.STANCE * 0.5)
            for d in (-47, 49):
                flecks(p, t, at, x + d, 597, 7, 23, 19, 0.43)
    if 24 < t < 24.92:
        flecks(p, t, pip.LAND, 415, 616, 13, 34, 27, 0.56)
    if t > 24.8:
        rng = Random(2203)
        for _ in range(105):
            x, y = rng.gauss(382, 46), rng.uniform(324, 614)
            at = 24.88 + 0.0017 * (y - 332) + rng.uniform(-0.16, 0.23)
            u = (t - at) / rng.uniform(0.25, 0.56)
            r = rng.uniform(0.44, 1.12)
            if 0 < u < 1:
                glimmer(p, x + 14 * u, y - 8 * u + 27 * u * u, r, 0.8 * sin(pi * u))
    return p


def exposures(n):
    """The red wool must always have the same exposure as its owner."""
    t = n / FPS
    on_twos = n - n % 2
    actor = n if 5.3 <= t < 7.2 or 12.25 <= t < 14.88 or 15.5 <= t < 24.84 else on_twos
    deer = 504 if t < 11.25 else n if 12.25 <= t < 14.88 or t >= 15.5 else on_twos
    return (
        actor if 2.04 <= t < 26 else -1,
        deer if 8.87 <= t < calf.EXIT else -1,
        (actor if t < calf.TOUCH else deer) if 2.04 <= t < calf.EXIT else -1,
    )


class Window(Pane):
    def __init__(self, width, eyes, frames):
        layers = [
            ("ferns", FERNS, 3),
            ("pip", pip.BOX, 3),
            ("fawn", calf.BOX, 3),
            ("wool", wool.BOX, 3),
            ("spell", SPARKS, 2),
        ]
        source = Path(__file__).with_name("glass.frag").read_text()
        source = source.replace("#version 430 core", "#version 430 core\n#define B32")
        super().__init__(width, eyes, source, layers)
        self.frames = frames
        self.p["origin"].value = START
        self.p["offsetX"].value = OFFSET

    def render(self, n):
        rgb = next(self.frames).to_ndarray(format="rgb24").tobytes()
        return self.mix(n, rgb)

    def mix(self, n, rgb):
        tick = n - LEAD * FPS
        t = tick / FPS
        if n < TAPS[0] * FPS or t >= 26.1:
            return rgb
        actor, deer, ball = exposures(tick)
        self.update("pip", actor, pip.draw)
        self.update("fawn", deer, calf.draw)
        self.update("wool", ball, wool.draw)
        # The next fork waits until the cast. Keep a single exposure on holds.
        j = min(tick, round(20.1 * FPS)) if t >= 1 else -1
        for a, b in ((5, 9.06), (12.2, 13.94), (15.7, 17.78)):
            if a <= t < b:
                j = round(a * FPS)
        self.update("ferns", j, path)
        self.update(
            "spell",
            n if t < 4.31 or 5.32 < t < 14.93 or 16.84 < t < 21.5 or t >= 24 else -1,
            sparks,
        )
        return self.expose(rgb, n, t)
