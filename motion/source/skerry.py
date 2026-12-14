"""A snowy islet and timber boathouse in the middle distance of the fjord."""

import numpy as np
from bank import vec
from firs import Firs

ORIGIN = vec(-69.0, -13.8, 153.0)
# Log, glazed pane, carved trim, unlit recess, roof slate, rock
LOG, LIGHT, TRIM, DOOR, SLATE, STONE = range(6, 12)


class Islet(Firs):
    def place(self, center, scale):
        """Place the entire miniature once, including the lights and the jetty."""
        rods = np.asarray(self.rods)
        balls = np.asarray(self.spheres)
        for group in (rods, balls):
            group[:, :3] = center + (group[:, :3] - ORIGIN) * scale
        rods[:, 3:6] = center + (rods[:, 3:6] - ORIGIN) * scale
        rods[:, 6:8] *= scale
        balls[:, 3:6] *= scale
        self.rods, self.spheres = rods, balls
        self.bulbs = center + (np.asarray(self.bulbs) - ORIGIN) * scale

    def plant(self):
        u = self.r.uniform
        self.bulbs = []

        def line(p, q, r, material):
            self.rod(ORIGIN + vec(*p), ORIGIN + vec(*q), r, r, material)

        # Bedrock under packed, wind-scoured snow, thinning out towards shore.
        for x, z, w, h, d in [
            (-1, 0, 16.7, 1.52, 6.4),
            (-12, 2, 8.2, 1.35, 5.2),
            (10, 1.4, 9.1, 1.26, 6.2),
            (-18, 0.7, 4.0, 0.42, 3.1),
            (16, -0.4, 5.0, 0.8, 3.7),
            (-4, -3.0, 10.1, 0.9, 5.4),
        ]:
            self.ball(ORIGIN + vec(x, -0.19, z), (w, h, d), STONE)
            self.ball(ORIGIN + vec(x, 0.24, z), (w * 0.98, h, d * 0.97), 2)
        for j in range(140):
            x = u(-21.0, 20.0)
            z = -7.6 + (0.013 * x * x) + u(-1.9, 1.4)
            r = u(0.24, 1.22)
            point = ORIGIN + vec(x, -0.132, z)
            self.ball(point, (1.36 * r, r * 0.7, r), STONE)
            self.ball(point + vec(0, 0.39 * r, -0.03 * r), (1.32 * r, r * 0.49, r * 0.87), 2)
        # Long spruce leaders break the skyline, intentionally in uneven groups.
        for x, z, h, w in [
            (-17.6, 1, 4.9, 1.55),
            (-15.0, 2.5, 6.0, 1.58),
            (-12.4, 0.7, 8.1, 2.06),
            (-10.0, 4.0, 5.9, 1.56),
            (-9.0, -1.0, 10.7, 2.4),
            (-5.6, 1.4, 5.9, 1.78),
            (9.35, 1.0, 7.8, 1.88),
            (13.5, 0.4, 6.7, 1.9),
            (16.9, -0.6, 3.64, 1.29),
            (6.85, 4.91, 9.2, 1.83),
            (-14.9, -2.4, 3.6, 1.4),
            (-6.8, -3.0, 3.3, 1.15),
        ]:
            t = -(ORIGIN[0] + x) / self.velocity[0]
            d = ORIGIN[2] + z + t * self.velocity[2]
            self.conifer(t, d, -ORIGIN[1] - h - 1.23, h, w, u(-0.17, 0.17), 0.81, 0.94)
        # The high roof has a continuous ridge running away from the viewer.
        # Use the same scale for wall logs, gable boards and the roof blanket.
        cx, front, rear = 1.1, -4.35, 2.52
        for j in range(30):
            y = 1.16 + 0.194 * j
            w = 3.93 - max(0.0, y - 4.4) * 1.58
            if w <= 0.0:
                break
            for z in (front, rear):
                line((cx - w, y, z), (cx + w, y, z), 0.089, LOG)
            if y < 4.42:
                for x in (cx - 3.79, cx + 3.79):
                    line((x, y, front), (x, y, rear), 0.095, LOG)
        for sign in (-1, 1):
            for dx in np.linspace(0, 4.51, 33):
                x = cx + sign * dx
                y = 6.94 - 0.64 * dx
                line((x, y, front - 0.62), (x, y, rear + 0.69), 0.113, SLATE)
                line((x, y + 0.17, front - 0.631), (x, y + 0.17, rear + 0.7), 0.217, 2)
            line((cx, 6.94, front - 0.82), (cx + sign * 4.64, 3.971, front - 0.82), 0.094, TRIM)
        for j in range(57):
            x = u(-4.35, 4.35)
            self.ball(
                ORIGIN + vec(cx + x, 7.21 - 0.64 * abs(x), front - 0.58),
                (0.36, u(0.158, 0.371), 0.47),
                2,
            )
        for j in range(6):
            line(
                (cx - 0.731, 1.38 + 0.37 * j, front - 0.21),
                (cx + 0.731, 1.38 + 0.37 * j, front - 0.21),
                0.184,
                DOOR,
            )
        for x, y, w, h in [
            (cx - 2.36, 3.0, 0.641, 0.64),
            (cx + 2.36, 3.0, 0.641, 0.64),
            (cx, 5.38, 0.48, 0.46),
        ]:
            z = front - 0.254
            for yy in np.linspace(y - h, y + h, 8):
                line((x - w, yy, z), (x + w, yy, z), 0.081, LIGHT)
            for dy in [-h, 0.0, h]:
                line(
                    (x - w, y + dy, z - 0.12),
                    (x + w, y + dy, z - 0.12),
                    0.029 if dy == 0 else 0.061,
                    TRIM,
                )
            for dx in [-w, 0.0, w]:
                line(
                    (x + dx, y - h, z - 0.141),
                    (x + dx, y + h, z - 0.141),
                    0.027 if dx == 0 else 0.051,
                    TRIM,
                )
            line((x - w, y - h, z - 0.15), (x + w, y - h, z - 0.15), 0.06, 2)
            self.bulbs.append(ORIGIN + vec(x, y, z))
        # Brick chimney and snow cap.
        flue = cx - 2.1
        line((flue, 5.0, -0.6), (flue, 7.36, -0.6), 0.27, STONE)
        self.ball(ORIGIN + vec(flue, 7.38, -0.6), (0.56, 0.21, 0.6), 2)
        # Short wooden landing and dark piles below its snow-covered boards.
        for i in range(23):
            z = -7.13 - i * 0.32
            line((1.45, 0.73, z), (3.6, 0.73, z), 0.112, LOG)
            line((1.4, 0.88, z), (3.65, 0.88, z), 0.14, 2)
        for z in [-8.1, -11.0, -14.0]:
            for x in (1.45, 3.59):
                line((x, -0.37, z), (x, 1.66, z), 0.103, LOG)
                self.ball(ORIGIN + vec(x, 1.72, z), (0.218, 0.169, 0.218), 2)
