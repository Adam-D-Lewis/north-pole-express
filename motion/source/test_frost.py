"""Checks for the glass puppets. Run with python -m unittest discover -s motion/source."""

import unittest
from itertools import pairwise
from math import dist

from frost_calf import FLOOR, START, skeleton
from pip_performance import mitten
from snowfall import flowers, trajectory


class CalfMotion(unittest.TestCase):
    def test_rigid_limbs_and_no_sliding(self):
        # Check both displayed poses and subframes so retiming is safe.
        standing = skeleton(10.5)
        lengths = [[dist(a, b) for a, b in pairwise(bones)] for bones, *_ in standing["limbs"]]
        positions = [None] * 4
        for i in range(1050, 1501):
            t = i / 100
            q = skeleton(t)
            for j, (bones, _, near, _) in enumerate(q["limbs"]):
                for (a, b), length in zip(pairwise(bones), lengths[j], strict=True):
                    self.assertAlmostEqual(dist(a, b), length, msg=(t, j))
                x, y = bones[-1]
                clearance = FLOOR - (0 if near else 3) - y
                self.assertGreaterEqual(clearance, -1e-6, (t, j))
                if clearance > 1e-6:
                    positions[j] = None
                else:
                    if positions[j] is not None:
                        self.assertAlmostEqual(x, positions[j], msg=(t, j))
                    positions[j] = x
            self.assertAlmostEqual(dist(q["poll"], q["throat"]), 75)

    def test_stand_jump_land(self):
        def grounded(t):
            return sum(
                abs(bones[-1][1] - FLOOR + (0 if near else 3)) < 1e-6
                for bones, _, near, _ in skeleton(t)["limbs"]
            )

        self.assertEqual(trajectory(9.06, START), START)
        self.assertEqual(skeleton(10.5)["center"], START)
        # Start on all fours, test the ice with one hoof, gather, then hop.
        phases = (10.5, 11.6, 12.1, 12.3, 12.59, 12.818, 13, 13.29, 13.46, 13.7, 14.2)
        self.assertEqual([grounded(t) for t in phases], [4, 4, 3, 4, 2, 1, 0, 1, 2, 4, 4])

    def test_one_nuzzle(self):
        # No accidental touch while landing, even when the wrist is moving.
        def touching(t):
            return dist(skeleton(t)["nose"], mitten(t)) < 9

        hit = [touching(i / 48) for i in range(540, 720, 2)]
        self.assertFalse(hit[0] or hit[-1])
        self.assertEqual(sum(b and not a for a, b in pairwise(hit)), 1)
        self.assertTrue(all(touching(t) for t in (14.06, 14.15, 14.25)))

    def test_frost_beneath_each_hoof(self):
        for t in (11.2, 14.1):
            stem = flowers(t, grounded=True)
            left, top, width, height = stem.box
            scale = stem.data.shape[1] // width
            for bones, *_ in skeleton(t)["limbs"]:
                x, y = bones[-1]
                self.assertTrue(left + 6 < x < left + width - 6)
                self.assertTrue(top < y < top + height - 3)
                row, col = round(scale * (y - top)), round(scale * (x - left))
                under = stem.data[row : row + 3 * scale, col - 6 * scale : col + 6 * scale, 3]
                self.assertGreater(under.mean(), 20, (t, x, y))
