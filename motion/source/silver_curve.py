"""The spell on the pane at Bodø. The coach lights take over the drawing.

Keep the drawing still on the glass after it grows. Only its leading edge,
the flying ice and the patches that melt into moving lamps should travel.
"""

from itertools import pairwise
from math import cos, exp, hypot, pi, sin
from random import Random

import numpy as np
import skia as sk
from bends import RAILHEAD
from bodo import KINDLE, START
from icework import (
    COLD,
    PALE,
    PEARL,
    SILK,
    Glass,
    bump,
    clamp,
    curve,
    ease,
    radial,
)
from journey import CLIMBS
from miniatures import WATER
from pip_harbour import BOOTS, RELEASE, pose
from scipy.interpolate import CubicHermiteSpline, CubicSpline, PchipInterpolator
from snowfall import glimmer, snowflake

FERNS = (478, 506, 510, 194)
RIBBON = (64, 335, 497, 236)
CRYSTALS = (50, 208, 910, 480)
GROW = 3.125
TRACE, END = 8.125, 9.5
NEAR, FAR = 115.0, 460.0


def branch(t):
    """Frost growing up from the edge of the pane, under both pairs of footprints."""
    p = Glass(FERNS)
    stems = [
        (
            GROW,
            4.23,
            "M646 670 C648 629 684 618 698 626 C730 643 761 667 833 662",
            11,
            2.5,
        ),
        (
            3.52,
            4.26,
            "M669 630 C654 630 630 619 607 623 C567 630 567 586 588 590 Q599 595 588 600",
            10,
            2.25,
        ),
        (3.71, 4.74, "M611 623 C571 635 559 612 552 610 Q530 604 521 615", 9, 1.9),
        (
            3.66,
            4.55,
            "M677 626 C735 626 776 625 803 626 Q847 630 851 595 Q852 578 841 582 Q833 588 841 593",
            12,
            2.43,
        ),
        (3.91, 5.36, "M715 634 C793 654 889 631 878 587 Q870 557 892 544", 12, 2.12),
        (3.95, 5.43, "M782 643 Q840 650 876 668 C902 679 922 677 941 660", 9, 2.1),
        (4.09, 5.03, "M823 625 Q865 625 883 641 Q895 653 922 648", 11, 1.74),
        (4.26, 4.97, "M871 632 Q904 639 920 614", 8, 1.26),
        (4.26, 5.53, "M879 589 Q879 555 858 545 Q846 538 851 525", 11, 1.87),
        (4.32, 5.91, "M879 595 C903 591 915 582 929 569 Q940 558 947 573", 9, 1.29),
        (4.74, 5.18, "M881 587 Q889 579 897 570", 9, 1.43),
        (4.31, 5.46, "M581 622 C561 600 576 560 558 553 Q547 550 542 564", 10, 1.42),
        (4.01, 5.14, "M650 626 Q621 650 580 639 Q546 630 530 648", 10, 1.84),
        (4.69, 5.58, "M638 635 Q609 649 599 658", 7, 0.97),
        (4.77, 5.68, "M570 580 C557 569 543 585 532 582 Q519 577 519 562", 8, 1.64),
        (4.33, 5.54, "M756 646 C806 655 813 679 847 680", 9, 1.7),
    ]
    for i, (start, end, s, h, w) in enumerate(stems):
        if t > start:
            p.feather(
                s,
                h * 0.89,
                w * 0.83,
                687 + i,
                h * 0.5,
                0,
                [PEARL, PALE, SILK][i % 3],
                int(h > 10),
                grow=ease(start, end, t),
                shine=0.21,
            )
    # A fine, almost level vein contacts the soles, even during the step.
    x = 641 + 173 * ease(3.62, 4.52, t)
    if x > 641:
        p.line(curve((641, BOOTS), (x, BOOTS)), 1.21, "fff3e3c4")
    return p


def window(leg, t, coach, along=0.0):
    """The image of a lit pane in still water, before ripple and head motion."""
    x, z, u, v = leg.stock(t)[coach]
    y = RAILHEAD + 3.269
    if leg.edition in CLIMBS:
        along, y = leg.mounted(leg.vertical(t)[coach], along, 3.269)
    point = (
        x + v * 1.724 + u * along,
        2 * WATER - y,
        z - u * 1.724 + v * along,
    )
    return leg.project(point, t) * [1280, 720]


class PierFlight:
    """Leave the slanted pane, curve away over the water and land on the pier."""

    def __init__(self, stroke):
        self.leg = leg = stroke.leg
        self.target = leg.at_rail(leg.edge)

        # Lift key poses into the set along the actual lens rays. Depth is
        # in metres. Interpolate and emit the trail in world space.
        def world(time, x, y, depth):
            cx, cz, yaw = leg.path(START + time)
            u = (x - 640) * depth / (0.801 * 1280)
            return np.array(
                [
                    cx + cos(yaw) * u + sin(yaw) * depth,
                    (0.417 * 720 - y) * depth / (0.801 * 1280),
                    cz - sin(yaw) * u + cos(yaw) * depth,
                ]
            )

        def glass(x):
            return 0.96 / (1 + 0.224 * (x - 640) / 1280)

        self.near = glass(NEAR)

        def departure(t):
            x = float(stroke.sweep(t))
            return world(t, x, stroke.y(x), glass(x))

        # Inherit both the sweep of the tip and the speed of our coach.
        dt = 0.0001
        velocity = (departure(END + dt) - departure(END - dt)) / (2 * dt)
        poses = [
            (9.62, 99, 505, 1.099),
            (9.751, 111, 471, 1.52),
            (9.89, 152, 423, 3.38),
            (10.005, 182, 388, 8.67),
            (10.146, 179, 352, 29.0),
            (10.29, 157, 329.2, 78.0),
            (10.4, 144, 318.7, 137.0),
        ]
        self.path = CubicSpline(
            [END, *(p[0] for p in poses), KINDLE],
            [departure(END), *(world(*p) for p in poses), self.target],
            bc_type=((1, velocity), "natural"),
        )

    @staticmethod
    def depth(point, camera):
        cx, cz, yaw = camera
        return sin(yaw) * (point[0] - cx) + cos(yaw) * (point[2] - cz)

    def project(self, t, born=None):
        """Screen position and angular scale from the moving passenger."""
        when = START + t
        point = self.path(min(t if born is None else born, KINDLE))
        camera = self.leg.path(when)
        if born is not None:
            # Particles close to the glass are carried in the slipstream.
            # The pier and the farthest dust stay behind as we pass.
            origin = self.leg.path(START + born)
            away = max(0.0, self.depth(point, origin) - self.near)
            point[::2] += (camera[:2] - origin[:2]) * exp(-0.026 * away * (t - born))
        return self.leg.project(point, when) * [1280, 720], self.near / self.depth(
            point, camera
        )

    def draw(self, p, t):
        (x, y), size = self.project(t)
        if t < KINDLE:
            # Once the arms are subpixel, only the light remains visible.
            snowflake(p, x, y, t, 0.73 * size)
            r = hypot(2.7 * size, 0.86 + 0.58 * size**0.28)
            p.dot(x, y, 5 * r, radial(x, y, 5 * r, "fffae194", "b3e0ff42", "83bfff00"))
            p.dot(x, y, r, "ffffef")
            p.glint(x, y, 2.72 * r, "fff8e2e4")
            return
        age = t - KINDLE
        if age >= 0.22:
            return
        # A small catch of light on the moving pile, only after contact.
        pulse = 1 - ease(0.03, 0.22, age)
        radius = 4.0 + 5.3 * ease(0, 0.045, age)
        p.dot(
            x,
            y,
            radius,
            radial(
                x,
                y,
                radius,
                "fcfefc" + f"{round(170 * pulse):02x}",
                "92ccff" + f"{round(66 * pulse):02x}",
                "83c4ff00",
            ),
        )
        p.glint(x, y, 2.15 * pulse, "fff9e5")


class Stroke:
    def __init__(self, leg):
        self.leg = leg
        # Trace the reflection in the opposite direction to the approaching train.
        # The last few centimetres at either end curl away like a tendril.
        t = leg.reveal
        anchors = np.array([window(leg, t, i) for i in (7, 6, 5, 4, 3, 2)])
        self.glints = anchors
        self.level = PchipInterpolator(*anchors.T)
        self.origin = np.array(pose(RELEASE)["seed"])
        # Carry the last outward velocity into the free flight. Waiting
        # for the highest point would let the hand pull the seed back.
        h = 0.001
        before = np.array(pose(RELEASE - h)["seed"])
        after = np.array(pose(RELEASE + h)["seed"])
        velocity = (after - before) / (2 * h)
        self.strike = leg.project(leg.at_rail(leg.edge), START + KINDLE) * [1280, 720]
        self.lift = CubicHermiteSpline(
            [RELEASE, 7.71, TRACE],
            [self.origin, (533, 393), (FAR, self.y(FAR))],
            [velocity, (-142, 0), (-168, -168 * self.slope(FAR))],
        )
        self.sweep = CubicHermiteSpline([TRACE, END], [FAR, NEAR], [-168, -197])
        self.flight = PierFlight(self) if leg.edition != "B28" else None
        if self.flight is not None:
            return
        # Keep the original B28 curl in two dimensions.
        self.rise = CubicHermiteSpline(
            [END, 9.76, 10.06, 10.28, KINDLE],
            [(NEAR, self.y(NEAR)), (102, 477), (162, 438), (173, 367), self.strike],
            [
                (-197, -197 * self.slope(NEAR)),
                (112, -150),
                (183, -226),
                (-77, -296),
                (-161, -130),
            ],
        )

    def y(self, x):
        if self.leg.edition != "B28":
            # Keep the windows near the middle of a shallow S in the frost.
            return (
                float(self.level(x))
                + 4.0
                + 14 * bump(x, 90, 72)
                - 8 * bump(x, 202, 66)
                + 6 * bump(x, 322, 68)
                - 5 * bump(x, 438, 53)
            )
        return float(self.level(x)) + 6.9 + 10 * bump(x, 106, 66) - 6 * bump(x, 423, 65)

    def slope(self, x):
        return (self.y(x + 0.1) - self.y(x - 0.1)) * 5

    def point(self, t):
        if t <= RELEASE:
            return np.asarray(pose(t)["seed"])
        if t < TRACE:
            return self.lift(t)
        if t < END:
            x = float(self.sweep(t))
            return np.array([x, self.y(x)])
        if self.flight is not None:
            return self.flight.project(t)[0]
        return self.rise(min(t, KINDLE))

    def melt(self, t):
        # The first two-thirds change as the first coach passes. The cab
        # window carries the light on, and the last crystal winks out.
        world = min(self.leg.reveal, START + max(11.0, t))
        a = window(self.leg, world, 2, 7.295)[0]
        cab = window(self.leg, world, 0, -5.6)[0]
        # Reach the last glint before the bend carries us back to the left.
        finish = self.leg.reveal - START
        k = ease(finish - 3.7, finish - 0.88, t)
        return float(a * (1.0 - k) + cab * k) + 150.0 * ease(
            finish - 1.37, finish + 0.1, t
        )

    def ribbon(self):
        """The complete drawing on the pane, before the moving reveal."""
        if self.leg.edition != "B28":
            return self.railway()
        p = Glass(RIBBON)
        # Interpolate with Hermite handles so the tip lands on exactly the
        # same curved stem the shader is about to reveal.
        xs = np.linspace(FAR, NEAR, 17)
        stem = sk.Path().moveTo(FAR, self.y(FAR))
        for start, end in pairwise(xs):
            length = (end - start) / 3
            stem.cubicTo(
                start + length,
                self.y(start) + length * self.slope(start),
                end - length,
                self.y(end) - length * self.slope(end),
                end,
                self.y(end),
            )
        p.line(stem, 4.4, "85caff36")
        p.line(stem, 1.26, "e6f8ffeb")
        p.feather(stem, 6.8, 1.08, 503, 4.84, 0, "dcefffbe", 0, shine=0.23)
        p.grains(stem, 184, 747, 0.93)
        self.fronds(p)
        return p

    def fronds(self, p):
        twigs = [
            (
                450,
                [
                    (427, 0),
                    (406, -31),
                    (457, -44),
                    (483, -51),
                    (495, -21),
                    (477, -21),
                    (469, -21),
                    (467, -28),
                    (473, -30),
                ],
                11,
            ),
            (437, [(424, 3), (388, 38), (351, 19), (333, 10), (351, -1), (356, 9)], 8),
            (
                417,
                [(407, 2), (377, -18), (368, -26), (349, -42), (315, -30), (333, -18)],
                9,
            ),
            (385, [(366, 4), (351, 12), (341, 24)], 7),
            (
                341,
                [(314, 4), (270, -8), (266, -26), (262, -49), (286, -52), (284, -38)],
                11,
            ),
            (
                301,
                [(287, 10), (269, 42), (231, 35), (196, 30), (205, 12), (218, 19)],
                10,
            ),
            (
                262,
                [(236, 7), (231, 0), (218, -9), (212, -16), (198, -23), (184, -11)],
                8,
            ),
            (
                199,
                [(180, 3), (154, -10), (160, -22), (165, -34), (178, -27), (171, -22)],
                9,
            ),
            (187, [(165, 7), (166, 35), (122, 33), (94, 32), (94, 14), (102, 7)], 9),
        ]
        for i, (x, handles, h) in enumerate(twigs):
            if self.leg.edition != "B28":
                if i in (1, 3, 6, 8):
                    continue
                dx, y = self.rail_point(x, 1 if i == 5 else -1)
                shift = dx - x
            else:
                shift, y = 0, self.y(x)
            twig = sk.Path().moveTo(x + shift, y)
            for j in range(0, len(handles), 3):
                twig.cubicTo(
                    *(v for a, b in handles[j : j + 3] for v in (a + shift, y + b))
                )
            p.feather(
                twig,
                h * 0.85,
                1.22,
                205 + i,
                4.5,
                0,
                ["b3eaffcd", COLD, "edfbffaa"][i % 3],
                int(h > 9),
                shine=0.31,
            )
            p.grains(twig, 24, 813 + i, 0.83)

    def scale(self, x):
        """The near end of the frost sketch is on the left."""
        return 1.0 - 0.661 * (x - NEAR) / (FAR - NEAR)

    def rail_point(self, x, side):
        r = self.scale(x) * side
        return x + 17.7 * r, self.y(x) + 9.6 * r

    def railway(self):
        """Frost in three layers. Fronds, ice sleepers and silver rail heads."""
        p = Glass(RIBBON)
        self.fronds(p)
        # Shorten each interval at the same rate as the gauge. Leave
        # clear glass between sleepers for the passing reflections.
        x = NEAR + 6
        i = 0
        while x < FAR:
            s = self.scale(x)
            a, b = self.rail_point(x, -1.42), self.rail_point(x, 1.42)
            tie = curve(a, b)
            p.line(tie, 5.5 * s, "4e7ab0ba")
            p.line(tie, 3.25 * s, "89bfd9bc")
            with p.joint(0, -0.92 * s):
                p.line(tie, 0.84 * s + 0.39, "cbe9fbdb")
            p.grains(tie, 11, 922 + i, s)
            for side in (-1, 1):
                x0, y0 = self.rail_point(x, 1.24 * side)
                p.dot(x0, y0, 1.93 * s, "ffd092fa")
                p.dot(x0 - 0.48 * s, y0 - 0.55 * s, 0.97 * s, "fffbe8")
            x += 19.38 * s
            i += 1
        xs = np.linspace(NEAR, FAR, 101)
        for side in (-1, 1):
            rail = sk.Path().addPoly([self.rail_point(x, side) for x in xs], False)
            p.taper(rail, 7.83, "79cdff42", 3.18)
            with p.joint(0, 1.18):
                p.taper(rail, 4.36, "4978b6e6", 1.22)
            p.taper(rail, 3.56, "a4d9eff8", 1.26)
            with p.joint(0, -0.56):
                p.taper(rail, 1.77, "faffffff", 0.87)
            p.grains(rail, 231, 714 + side, 0.89)
            for x in (NEAR, FAR):
                p.glint(*self.rail_point(x, side), 4.6 * self.scale(x), "fffbecfb")
        return p

    def burst(self, p, t):
        # For one instant the seed on the pane and the first star
        # under the locomotive occupy the very same position.
        pulse = bump(t, KINDLE + 0.034, 0.171)
        if pulse > 0.003:
            x, y = self.strike
            p.dot(
                x,
                y,
                47,
                radial(
                    x,
                    y,
                    47,
                    "e9fbff" + f"{round(206 * pulse):02x}",
                    "8ac7ff" + f"{round(79 * pulse):02x}",
                    "a0cdff00",
                ),
            )
            glimmer(p, x, y, 5.31, pulse)
            with p.joint(x, y, t * 0.6):
                p.glint(0, 0, pulse * 17, "fff7e8de")
        r = Random(228)
        for i in range(56):
            sign = -1 if i % 2 == 0 else 1
            age = clamp((t - KINDLE + r.uniform(-0.095, 0.085)) / r.uniform(0.37, 0.81))
            h = (2 * age - age * age) * r.uniform(7, 51)
            a = r.uniform(-0.96, 0.99)
            glimmer(
                p,
                self.strike[0] + h * sign * cos(a) + 29 * age,
                self.strike[1] + h * sin(a) + 8 * age * age,
                r.uniform(0.3, 1.63),
                0.87 * sin(pi * age),
                i % 3 == 0,
            )

    def light(self, t):
        p = Glass(CRYSTALS, 2)
        # The first couple of flecks catch in the tips of the ice fern.
        for i, (x, y, at) in enumerate(
            [
                (646, 661, 3.29),
                (667, 631, 3.98),
                (596, 621, 4.04),
                (819, 621, 4.91),
                (581, 591, 5.19),
                (888, 571, 5.31),
            ]
        ):
            glimmer(p, x, y, 1.52, bump(t, at, 0.183), i % 3 == 1)

        if 5.92 < t < KINDLE + 0.87:
            x, y = self.point(t)
            size = ease(5.95, 6.77, t)
            if self.flight is None:
                size *= 1.0 - ease(9.43, 10.62, t) * 0.67
                size *= 1.0 - ease(KINDLE - 0.073, KINDLE + 0.137, t)
            if t < RELEASE:
                # Ice dust spirals in towards his open palm.
                r = Random(5831)
                for i in range(48):
                    a = r.uniform(0, 2 * pi)
                    u = clamp((t - r.uniform(5.87, 6.92)) / r.uniform(0.39, 0.72))
                    h = (1 - u) * r.uniform(29, 75)
                    a += u * 2.7
                    glimmer(
                        p,
                        x + h * cos(a),
                        y + h * sin(a) * 0.71,
                        r.uniform(0.24, 1.62),
                        0.83 * sin(pi * u) ** 0.94,
                        i % 5 == 2,
                    )
            else:
                # Emit pairs of coiling, short-lived ribbons behind the
                # falling seed. No tether is drawn back to Pip's hand.
                r = Random(76043)
                for i in range(89):
                    lag = i * 0.006
                    tau = t - lag
                    sparkle = r.uniform(0.4, 1.0)
                    radius = r.uniform(0.46, 1.87)
                    if not RELEASE < tau < KINDLE:
                        continue
                    scale = 1.0
                    if self.flight is not None and tau >= END:
                        (u, v), scale = self.flight.project(t, tau)
                    else:
                        u, v = self.point(tau)
                    sway = (6.0 + 28.0 * lag) * sin(31.5 * lag + t * 7.32) * scale
                    dy = sway * (1 if i % 2 == 0 else -0.72)
                    life = (1.0 - ease(0.0, 0.12 + 0.41 * scale, lag)) * sparkle
                    glimmer(
                        p,
                        u + lag * 8.0 * scale,
                        v + dy,
                        radius * scale**0.41,
                        life,
                        i % 8 == 1,
                    )
            if self.flight is not None and t >= END:
                self.flight.draw(p, t)
            elif size > 0.01:
                snowflake(p, x, y, t, 0.73 * size)
                glimmer(p, x, y, 2.92, 0.95 * size)
            if self.flight is None:
                self.burst(p, t)

        if 8.0 < t < 19.26:
            # Sparsely spaced crystals acquire a warm core before the lamp
            # swallows them. The lamp and the water continue to move.
            front = self.melt(t)
            r = Random(2894)
            for i in range(78):
                x = r.uniform(NEAR, FAR)
                y = self.y(x) + r.gauss(0, 5.6)
                draw_at = TRACE + (END - TRACE) * (FAR - x) / (FAR - NEAR)
                age = t - draw_at
                reveal = ease(0.0, 0.17, age)
                strength = (0.44 + 0.56 * sin(t * 4.76 + r.uniform(0, 6.28))) * 0.63
                strength *= reveal * (1.0 - ease(front + 3, front - 29, x))
                hot = bump(x, front + 3, 22)
                glimmer(
                    p, x, y, r.uniform(0.24, 1.81), strength + 0.6 * hot, hot > 0.48
                )

        if 18.93 < t < 21.6:
            r = Random(372)
            for i in range(126):
                x = r.gauss(737, 44)
                y = r.uniform(372, 629)
                age = (
                    t - 20.67 + 0.00526 * (BOOTS - y) - r.uniform(-0.23, 0.12)
                ) / r.uniform(0.38, 0.85)
                radius = r.uniform(0.25, 1.19)
                if 0 < age < 1:
                    glimmer(
                        p,
                        x + age * 21 * sin(i * 3.75 + age * 2.63),
                        y - 32 * age,
                        radius,
                        0.69 * sin(pi * age),
                    )
        return p
