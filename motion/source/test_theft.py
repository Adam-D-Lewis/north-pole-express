"""B32. Contact, timing and continuity of the frost on the right window."""

import unittest
from itertools import pairwise
from math import dist, hypot, pi

import numpy as np
from first_visit import FRAMES, LENGTH, START
from frost_calf import FLOOR
from frost_calf import skeleton as hop
from icework import turn
from little_bow import CHECK, LAND, PAT, cap_point, draw, pane, pose
from pip_performance import mitten
from rana import design
from snowscape import snow_under
from stolen_wool import yarn
from test_woodland import loose_stones, roots
from theft import FPS, LEAD, OFFSET, TAPS, exposures, path
from thief_sound import RATE, effects
from turn_and_trot import EXIT, GRIP, PIVOT, PLUCK, TOUCH, skeleton


class FirstVisit(unittest.TestCase):
    def test_hop_and_mitten_are_on_the_same_clock(self):
        for i in range(12 * FPS, 15 * FPS + 1):
            t = i / FPS
            q = pose(t)
            tip = pane(turn((90, -6), q["palm"], q["wrist"]))
            self.assertEqual(tip, q["target"])
            # The hand leaves the tracked pose at 14.48 to begin the bow.
            if t <= 14.48:
                self.assertAlmostEqual(dist(tip, mitten(t)), 0, msg=t)
            self.assertEqual(hop(t)["limbs"], skeleton(t)["limbs"])
            if 14.05 < t < 14.26:
                self.assertLess(dist(tip, skeleton(t)["nose"]), 5)
        first = skeleton(15)
        second = skeleton(15 + 1e-6)
        for name in ("center", "throat", "poll", "lip"):
            self.assertLess(dist(first[name], second[name]), 0.001)
        for a, b in zip(first["limbs"], second["limbs"], strict=True):
            np.testing.assert_allclose(a[0], b[0], rtol=0, atol=0.005)

    def test_one_pom_on_the_crown_then_in_the_mouth(self):
        # The actual drawing exposures can be held for two train frames.
        # Change the owner at a shared exposure, without a missing frame.
        for i in range(4 * FPS, FRAMES - LEAD * FPS):
            t = i / FPS
            pip, calf, tuft = exposures(i)
            if t >= EXIT:
                self.assertEqual((calf, tuft), (-1, -1))
                continue
            self.assertEqual(tuft, pip if t < TOUCH else calf)
            center, _ = yarn(tuft / FPS)
            if t <= 16.75:
                self.assertAlmostEqual(
                    dist(center, pane(cap_point(pose(pip / FPS)))), 0, msg=t
                )
            if t >= TOUCH:
                self.assertAlmostEqual(
                    dist(center, skeleton(calf / FPS)["lip"]), hypot(*GRIP), msg=t
                )
            # Leave a full tuft and its trailing curl clear of the seam.
            if PLUCK + 0.22 <= t < 17.78:
                self.assertGreater(
                    dist(center, pane(cap_point(pose(pip / FPS)))), 39, t
                )
        for tick in (TOUCH, PLUCK):
            self.assertLess(dist(yarn(tick - 1e-6)[0], yarn(tick + 1e-6)[0]), 0.001)

    def test_loose_yarn_clears_the_forelock_as_pip_straightens(self):
        # The hair sweeps much farther than the seam in this part of the bow.
        # Check the drawn silhouette, including space for the trailing yarn.
        for i in range(round(PLUCK * FPS) + 10, 18 * FPS):
            t = i / FPS
            art = draw(t)
            x, y = yarn(t)[0]
            left, top, width, _ = art.box
            scale = art.data.shape[1] // width
            u = round((x - left) * scale)
            v = round((y - top) * scale)
            margin = 20 * scale
            near = art.data[v - margin : v + margin, u - 24 * scale : u + margin, 3]
            self.assertLess(near.max(), 85, t)

    def test_turn_in_the_air_and_fixed_footfalls(self):
        # Keep lengths in space through the turn. A front view shortens
        # their projection in the glass without shortening the bones.
        previous = [None] * 4
        tests = 0
        for i in range(15 * 96 + 1, int(EXIT * 96) + 1):
            t = i / 96
            q = skeleton(t)
            if PIVOT[0] < t < PIVOT[1]:
                self.assertTrue(0 < q["yaw"] < pi)
            for j, (pts, _, near, back) in enumerate(q["chains"]):
                lengths = (43, 50, 51) if back else (34, 45, 45)
                for (a, b), length in zip(
                    pairwise(pts), (*lengths, hypot(3, 13)), strict=True
                ):
                    self.assertAlmostEqual(dist(a, b), length, msg=(t, j))
                x, y, z = pts[-1]
                if PIVOT[0] < t < PIVOT[1]:
                    self.assertLess(y, FLOOR - 3, (t, j))
                    previous[j] = None
                    continue
                delta = FLOOR - (0 if near else 3) - y
                self.assertGreaterEqual(delta, -1.0e-6, (t, j))
                if delta > 1.0e-6:
                    previous[j] = None
                    continue
                if previous[j] is not None:
                    self.assertAlmostEqual(dist((x, y, z), previous[j]), 0, msg=(t, j))
                elif x + OFFSET < 1185:
                    # Sample the actual growing artwork at each visible landing.
                    tests += 1
                    stem = path(t)
                    col, row = (
                        round(3 * (x - stem.box[0])),
                        round(3 * (y - stem.box[1])),
                    )
                    under = stem.data[row : row + 9, col - 18 : col + 18, 3]
                    self.assertGreater(under.mean(), 20, (t, x, y))
                previous[j] = (x, y, z)
        self.assertGreaterEqual(tests, 18)
        self.assertGreater(min(pts[-1][0] for pts, *_ in q["limbs"]) + OFFSET, 1193)

    def test_two_pats_then_look_under_one_boot(self):
        touching = []
        for i in range(19 * 96, 26 * 96 + 1):
            t = i / 96
            q = pose(t)
            arm = q["near"]
            tip = turn((90, 6), arm["palm"], arm["wrist"])
            gap = dist(pane(tip), pane(cap_point(q)))
            touching.append(gap < 4)
            if t in PAT:
                self.assertLess(gap, 2)
            self.assertEqual(q["boots"][-1], (0, 0, 0))
            toe = q["boots"][1]
            if t <= CHECK or t >= LAND:
                self.assertEqual(toe, (0, 0, 0))
            elif 23.1 < t < 23.65:
                self.assertLess(toe[1], -80)
                self.assertGreater(q["look_y"], 0.9)
            self.assertAlmostEqual(dist(q["shoulder"], q["elbow"]), 87)
            self.assertAlmostEqual(dist(q["elbow"], q["wrist"]), 93)
        self.assertEqual(sum(not a and b for a, b in pairwise(touching)), 2)

    def test_opening_taps_and_later_contacts(self):
        self.assertEqual([START + u for u in TAPS], [46.9, 47.17])
        self.assertEqual(RATE, FPS * 1000)
        stem = effects(LENGTH)
        self.assertEqual(stem.shape, (RATE * LENGTH, 2))
        self.assertLess(np.abs(stem).max(), 0.1)
        for t in (
            *TAPS,
            LEAD + 14.09,
            LEAD + PLUCK,
            *[LEAD + t for t in PAT],
            LEAD + LAND,
        ):
            i = round(t * RATE)
            self.assertGreater(abs(stem[i : i + 1000]).max(), 0.005, t)
        self.assertFalse(stem[: int(1.89 * RATE)].any())
        self.assertFalse(stem[-RATE:].any())

    def test_new_bank_supports_the_firs_and_stones(self):
        world = design()
        trees = np.array(list(roots(world.tiles)), dtype=float)
        self.assertGreater(len(trees), 500)
        floor = snow_under(world.tiles, trees)
        self.assertTrue(np.all(trees[:, 1] <= floor))
        self.assertEqual(list(loose_stones(world.tiles)), [])
