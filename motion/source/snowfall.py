"""The glass in front of the passing lake. Character exposures, fern growth,
free crystals and a little light scattered through the pane.
"""

from functools import partial
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random

import moderngl as gl
from fawn import DEER_BOX, SEED, deer_pose, draw_fawn
from icework import (
    LIGHT,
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
from pip_frost import PIP_BOX, draw_pip

SOURCE = Path(__file__).resolve().parent
BOTTOM = (113, 490, 728, 202)
BRANCHES = (113, 490, 872, 202)
MAGIC = (161, 212, 818, 460)


def flowers(t, grounded=False, *, box=None):
    p = Glass(box or (BRANCHES if grounded else BOTTOM))
    stems = [
        (
            1.02,
            2.07,
            "M402 650 Q382 617 349 618 C317 628 295 612 294 570 Q292 537 272 543 Q255 551 273 562",
            10,
            2.1,
        ),
        (
            1.33,
            2.24,
            "M349 618 Q441 635 469 606 C494 581 456 564 450 580 Q446 589 455 591",
            10,
            2.2,
        ),
        (1.55, 2.67, "M326 622 Q292 604 307 571", 7, 1.3),
        (1.35, 2.74, "M405 644 C464 640 483 590 496 603", 9, 1.5),
        (1.94, 3.18, "M295 576 Q296 538 262 531 Q241 530 242 503", 9, 1.7),
        (1.9, 2.95, "M298 571 Q304 554 295 542", 7, 1.3),
        (1.3, 2.49, "M365 618 C345 589 332 611 334 617", 7, 1.35),
        (2.38, 3.16, "M282 538 Q269 510 258 516", 7, 1.3),
        (2.43, 3.62, "M344 623 Q320 631 297 625", 8, 1.4),
        (2.28, 3.64, "M450 621 Q486 628 513 606", 9, 1.8),
        (2.35, 3.54, "M465 612 Q448 601 433 607", 7, 1.3),
        (2.43, 3.5, "M489 617 Q513 630 532 609", 8, 1.25),
        (
            2.52,
            4.23,
            "M453 631 C482 643 560 651 590 626 Q620 592 588 591 Q573 594 584 603",
            12,
            1.99,
        ),
        (2.08, 3.38, "M430 626 Q451 612 430 598", 7, 1.2),
        (2.24, 3.54, "M345 620 Q315 635 278 635", 8, 1.24),
        (2.37, 3.46, "M380 635 Q430 602 451 615", 8, 1.3),
        (2.74, 4.51, "M508 636 Q518 615 543 631 Q569 644 597 649", 9, 1.5),
        (3.45, 4.88, "M554 640 Q607 638 647 606", 12, 1.65),
        (3.96, 4.85, "M608 631 Q601 613 617 595", 9, 1.35),
        (9.6, 11.87, "M813 670 C744 643 731 610 701 620 Q678 629 692 637", 12, 1.93),
        (10.64, 12.92, "M783 651 Q734 613 732 591", 14, 1.9),
        (11.88, 13.86, "M754 636 C693 658 651 645 586 633", 9, 1.6),
        (11.28, 13.75, "M769 647 Q752 614 775 607 Q789 607 781 614", 10, 1.9),
    ]
    if grounded:
        # One pair of curling stems grows under the standing hooves and
        # forks into a ledge toward Pip. Leave room for the landing.
        stems = stems[:19] + [
            (9.06, 10.19, "M803 667 C849 647 874 598 815 598 C769 598 762 607 721 600", 13, 2.8),
            (9.45, 10.71, "M824 599 C791 585 784 616 750 599 Q739 592 722 599", 10, 1.75),
            (
                9.91,
                11.19,
                "M722 600 Q710 596 694 600 C626 619 630 590 596 600 Q564 613 588 623",
                12,
                2.6,
            ),
            (9.86, 10.89, "M824 599 C882 595 893 567 873 560 Q855 552 856 574", 12, 2.5),
            (10.06, 11.22, "M854 591 C887 578 894 609 913 578", 10, 1.8),
            (10.24, 11.39, "M698 600 Q682 615 677 636 Q671 656 651 649", 12, 1.87),
            (10.40, 11.57, "M668 606 C641 602 650 587 625 592", 8, 1.65),
            (10.66, 11.75, "M840 629 C875 623 894 643 913 611 Q928 581 946 611", 10, 1.5),
            (10.82, 11.87, "M619 598 Q583 593 566 612 Q533 648 513 635", 11, 1.7),
            (10.92, 12.12, "M772 602 Q772 637 735 635 Q710 631 721 616", 11, 1.68),
        ]
    for j, (a, b, s, h, w) in enumerate(stems):
        if t > a:
            p.feather(
                s,
                h * 0.86,
                w * 0.78,
                381 + j,
                h * 0.49,
                0,
                [SILK, PEARL, PALE][j % 3],
                1 if h >= 11 else 0,
                grow=ease(a, b, t),
                shine=0.24,
            )
    return p


def glimmer(p, x, y, r, strength, hot=False):
    if strength < 0.028 or r < 0.06:
        return
    color = "ffdcac" if hot else "deefff"
    s = clamp(strength)
    halo = radial(
        x, y, 5 * r, color + f"{int(126 * s):02x}", color + f"{int(50 * s):02x}", color + "00"
    )
    p.dot(x, y, 5 * r, halo)
    p.dot(x, y, 0.94 * r, "fff9e9" + f"{int(255 * s):02x}")
    if r > 1.06:
        p.glint(x, y, 2.93 * r, "fff2d5" + f"{int(216 * s):02x}")


def trajectory(t, seed=SEED):
    # A breath lifts the flake off the mitten. It loops once, trading
    # upward speed for height, before settling at the calf's sternum.
    times = (6.12, 6.42, 6.98, 7.57, 8.08, 8.49, 9.06)
    arcs = [
        ((470, 404), (480, 394), (496, 382), (512, 373)),
        ((512, 373), (553, 346), (566, 299), (644, 304)),
        ((644, 304), (734, 310), (759, 387), (715, 426)),
        ((715, 426), (680, 457), (611, 427), (627, 388)),
        ((627, 388), (636, 366), (679, 361), (693, 390)),
        ((693, 390), (711, 427), (seed[0], seed[1] - 22), seed),
    ]
    if t <= times[0]:
        return arcs[0][0]
    for i, group in enumerate(arcs):
        if t <= times[i + 1]:
            s = (t - times[i]) / (times[i + 1] - times[i])
            if i == len(arcs) - 1:
                s = s + s * s * (1 - s)
            m = 1 - s
            return tuple(
                a * m**3 + 3 * b * s * m * m + 3 * c * s * s * m + d * s**3
                for a, b, c, d in zip(*group)
            )
    return seed


def snowflake(p, x, y, t, u):
    size = 22 * u
    if size < 0.025:
        return
    p.dot(x, y, 2.0 * size, radial(x, y, 2.0 * size, "fff7da82", "93c8ff47", "73bdff00"))
    with p.joint(
        x, y, 1.7 * t + 0.19 * sin(3 * t), size / 22.0, size / 22.0 * (0.90 + 0.1 * cos(4.0 * t))
    ):
        for i in range(6):
            with p.joint(0, 0, i * pi / 3):
                p.line("M0 0 L22 0", 1.48, LIGHT)
                p.line("M4 0 L2 3.46 L6 3.46 L8 0 L6 -3.46 L2 -3.46 Z", 0.94, SILK)
                for j in [-1, 1]:
                    for a, b in [(8, 7.0), (13, 5.4), (17.4, 3.55)]:
                        p.taper(
                            curve(
                                (a, 0), (a + b * 0.42, j * b * 0.61), (a + b * 0.65, b * j * 0.87)
                            ),
                            1.66,
                            PEARL,
                            0.5,
                        )
                    p.dot(12.5, 6 * j, 0.83, LIGHT)
                p.dot(22, 0, 1.1, LIGHT)
        p.glint(0, 0, 4.33)
        glimmer(p, 22, 0, 1.62, 0.89, True)


def magic(t, seed=SEED, grounded=False, *, box=MAGIC):
    p = Glass(box, 2)
    rng = Random(34127)
    if t < 4.31:
        # A scattering of tiny crystal tips along the rising edge of rime.
        for i in range(107):
            x = rng.uniform(297, 482)
            at = rng.uniform(1.18, 3.37) + 0.003 * abs(x - 355)
            u = (t - at) / 0.6
            if 0.0 < u < 1.0:
                glimmer(
                    p,
                    x + 4 * sin(pi * u),
                    rng.uniform(599, 632) - 21 * u,
                    rng.uniform(0.36, 1.24),
                    sin(pi * u),
                )
            else:
                rng.random()
                rng.random()
    rng = Random(441)
    if 5.36 < t < 6.65:
        for j in range(47):
            start = rng.uniform(5.36, 5.92)
            end = rng.uniform(6.04, 6.56)
            a = rng.random() * tau
            rad = rng.uniform(16, 54)
            r = rng.uniform(0.38, 1.29)
            u = (t - start) / (end - start)
            if 0.0 < u < 1:
                angle = a + u * 2.46
                x, y = trajectory(t, seed)
                glimmer(
                    p,
                    x + cos(angle) * rad * (1 - u),
                    y + sin(angle) * rad * (1 - u) * 0.79,
                    r,
                    sin(pi * u),
                    j % 3 == 1,
                )
    if 6.16 < t < 10.46:
        # Emit once, release from the moving crystal and coast under drag.
        rng = Random(66)
        for i in range(393):
            birth = 6.16 + rng.uniform(0.0, 2.88)
            duration = rng.uniform(0.46, 1.44)
            scale = rng.uniform(2, 28)
            phase = rng.uniform(-0.44, 0.44) + i % 3 * tau / 3 + (birth - 6.16) * 8.2
            r = 0.33 + 1.41 * rng.random() ** 3.6
            vy = rng.uniform(-10.0, 13.0)
            speed = rng.uniform(-0.55, 0.55)
            u = (t - birth) / duration
            if 0.0 < u < 1.0:
                x, y = trajectory(birth, seed)
                dx, dy = trajectory(birth + 0.008, seed)
                direction = complex(dx - x, dy - y)
                n = direction / max(0.04, abs(direction))
                f = phase + u * speed
                span = scale * (0.15 + 0.85 * sin(u * 2.73))
                displacement = complex(cos(f) * 0.46, sin(f)) * span * n
                x += displacement.real + 5.4 * u * cos(phase)
                y += displacement.imag + vy * u + 12 * u * u
                glimmer(
                    p, x, y, r, (1 - u**1.5) * (0.75 + 0.24 * sin(phase * 2 + 13 * t)), i % 3 == 1
                )
    if 5.76 < t < 9.55:
        x, y = trajectory(t, seed)
        s = ease(5.76, 6.33, t) * (1 - ease(9.02, 9.55, t)) * (1 + 0.05 * sin(t * 6.67))
        snowflake(p, x, y, t, s)
    if 8.86 < t < 11.45:
        # Leading veins fork at the shoulder and reach into the new outline.
        inside = [
            ("M676 451 Q643 421 681 377 Q693 361 687 353", 9.0, 9.96),
            ("M676 451 Q697 424 746 437 Q786 441 809 473", 9.07, 10.63),
            ("M676 451 C697 493 755 438 781 488", 9.14, 10.71),
            ("M676 451 Q645 464 623 436", 9.31, 9.89),
            ("M676 451 Q691 423 677 407", 8.9, 9.57),
        ]
        if grounded:
            inside = [
                ("M715 466 C676 435 708 411 688 371 Q683 342 706 328", 9.0, 10.11),
                ("M715 466 Q736 415 801 433 Q840 444 829 484", 9.03, 10.28),
                ("M715 466 C737 507 792 415 821 492 Q811 537 803 572", 9.13, 10.56),
                ("M715 466 Q682 469 698 503 Q722 531 704 591", 9.15, 10.17),
                ("M715 466 Q716 385 655 373", 9.12, 9.92),
            ]
        for i, (s, a, b) in enumerate(inside):
            u = ease(a, b, t)
            if t < b + 0.41:
                p.feather(
                    s,
                    10 * (1 - ease(b, b + 0.41, t)),
                    2.5 * u * (1 - ease(b, b + 0.41, t)),
                    i + 123,
                    4.5,
                    0,
                    SILK,
                    1,
                    grow=u,
                )
    if 8.66 < t < 14.5:
        rng = Random(24263)
        # Loose glitter below the last trailing hooves. A second, shorter
        # flurry shakes off the tips of the antlers.
        for i in range(299):
            birth = 8.68 + rng.random() * 3.8
            u = (t - birth) / rng.uniform(0.58, 1.75)
            a = 2.75 * (birth - 8.65) + 0.5 + rng.gauss(0, 0.17)
            d = min(1.0, (birth - 8.68) * 0.41) * rng.uniform(0.67, 1.23)
            dx, dy = rng.gauss(0, 7), rng.gauss(0, 6)
            r = rng.uniform(0.3, 1.25)
            if 0.0 < u < 1.0:
                x = seed[0] + d * (62.0 + 88.0 * cos(a + 0.83 * u)) + dx + 9 * u
                y = seed[1] + d * (54.0 + 57.0 * sin(a + 0.83 * u)) + dy + 26 * u
                glimmer(p, x, y, r, sin(pi * u) * (0.72 + 0.27 * sin(a + 18 * u)), i % 3 == 1)
        for i in range(74):
            u = (t - rng.uniform(12.06, 12.59)) / rng.uniform(0.7, 1.45)
            x = rng.uniform(696, 782)
            vy = rng.uniform(-58, 15)
            dx = rng.gauss(11.0, 35.0)
            r = rng.uniform(0.4, 1.3)
            if 0.0 < u < 1:
                glimmer(p, x + dx * u, 316.0 + vy * u + 88 * u * u, r, sin(pi * u))
    if grounded and 12.5 < t < 14.22:
        # Two small breaths of loose ice at push-off and touchdown.
        rng = Random(10528)
        for at, x in ((12.86, 797), (13.25, 605), (13.52, 697)):
            for j in range(17):
                u = (t - at + rng.uniform(-0.08, 0.05)) / rng.uniform(0.34, 0.72)
                dx = rng.uniform(-34, 39)
                dy = rng.uniform(-34, -4)
                r = rng.uniform(0.43, 1.31)
                if 0 < u < 1:
                    glimmer(
                        p,
                        x + dx * u,
                        596 + dy * 4 * u * (1 - u) + u * 9,
                        r,
                        0.9 * sin(pi * u),
                        j % 3 == 0,
                    )
    if 13.87 < t < 14.88:
        if grounded:
            from frost_calf import skeleton

            x, y = skeleton(14.09)["nose"]
        else:
            x, y = deer_pose(14.09)["nose"]
        glimmer(p, x - 2, y + 2, 2.58, bump(t, 14.08, 0.137), True)
        for j in range(9):
            u = (t - 13.91 - j * 0.026) / 0.67
            if 0.0 < u < 1.0:
                glimmer(
                    p,
                    x - 4 + cos(j * 4.06) * 23 * u,
                    y + 3 - 27 * u + 16 * u * sin(j * 2.73),
                    0.89,
                    sin(pi * u),
                    j % 2 == 0,
                )
    return p


class Frost:
    def __init__(self, ctx, size, view="B15"):
        self.elf = draw_pip
        self.grounded = view == "B17"
        seed = SEED
        self.calf = draw_fawn
        if view == "B16":
            from pip_coat import draw_pip as simple_pip

            self.elf = simple_pip
        elif self.grounded:
            from frost_calf import START, draw
            from pip_performance import draw as wan_pip

            seed = START
            self.elf = wan_pip
            self.calf = draw
        self.flowers = partial(flowers, grounded=self.grounded)
        self.magic = partial(magic, seed=seed, grounded=self.grounded)
        self.ctx = ctx
        self.size = size
        self.program = ctx.program(
            vertex_shader="""#version 430 core
        void main(){gl_Position=vec4(vec2((gl_VertexID&1)*4-1,(gl_VertexID>>1)*4-1),0.,1.);}""",
            fragment_shader=(SOURCE / "glass.frag").read_text(),
        )
        self.program["film"].value = size
        self.program["origin"].value = seed
        self.program["scene"].value = 0
        self.back = ctx.texture(size, 4, dtype="f1")
        self.bg = ctx.framebuffer([self.back])
        self.composite = ctx.simple_framebuffer(size, 4, dtype="f1")
        self.vao = ctx.vertex_array(self.program, [])
        self.layers = {}
        self.last = {}
        ferns_box = BRANCHES if self.grounded else BOTTOM
        for slot, (name, rect, samples) in enumerate(
            [
                ("pip", PIP_BOX, 3),
                ("fawn", DEER_BOX, 3),
                ("ferns", ferns_box, 3),
                ("spell", MAGIC, 2),
            ],
            1,
        ):
            _, _, w, h = rect
            tex = ctx.texture(
                (samples * w, samples * h), 4, data=bytes(samples * samples * w * h * 4)
            )
            tex.repeat_x = tex.repeat_y = False
            tex.build_mipmaps(max_level=6)
            tex.filter = gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR
            self.layers[name] = (slot, tex)
            self.program[name].value = slot
            self.program[name + "Box"].value = rect

    def update(self, name, n, draw):
        if self.last.get(name) == n:
            return
        tex = self.layers[name][1]
        if n >= 0:
            tex.write(draw(n / 48.0).data)
        elif name not in self.last:
            return
        else:
            tex.write(bytes(tex.width * tex.height * 4))
        tex.build_mipmaps(max_level=6)
        self.last[name] = n

    def render(self, n, frame):
        t = n / 48.0
        if t < 1.0:
            return frame.read(components=3, alignment=1)
        c = self.ctx
        c.copy_framebuffer(self.bg, frame)
        # Triples on the patient holds, doubles for the faster hand and head
        # actions. Snow, train, airborne crystals and ice growth stay at 48.
        stride = 2 if 5.3 <= t < 7.15 or 11.5 <= t < 14.9 or 4.11 < t < 4.61 else 3
        if self.grounded and t >= 11.5:
            stride = 2
        self.update("pip", n - n % stride if t >= 2.05 else -1, self.elf)
        calf = n - n % 2
        if self.grounded:
            if t < 11.25:
                calf = 504  # The shader grows the still drawing.
            elif 12.25 < t < 13.69:
                calf = n
        self.update("fawn", calf if t >= 8.87 else -1, self.calf)
        self.update("ferns", min(n, 668) if t < 5.0 or t >= 9.06 else 240, self.flowers)
        self.update("spell", n if t < 4.31 or 5.32 < t < 14.93 else -1, self.magic)
        self.composite.use()
        c.enable_only(0)
        self.back.use(0)
        for slot, tex in self.layers.values():
            tex.use(slot)
        self.program["time"].value = t
        self.vao.render(vertices=3)
        return self.composite.read(components=3, alignment=1)
