"""Geometry and timing checks for B20. No model cache or GPU needed."""

import unittest
from math import cos, sin

import numpy as np
from herd import BLOCKING, FINISH, FLOOR, RATE, SCALE, START, acting_times, key
from miniatures import WATER, Set, crossing, project, site
from window_seat import FPS, SHUTTER, SPEED
from winter_line import SECONDS, SPAN_ANGLE, SPAN_CENTER, shore


class Track(unittest.TestCase):
    def test_one_camera_sets_speed_at_every_depth(self):
        for at in (0.0, 12.0, 30.18, 41.5, SECONDS - 1 / FPS):
            self.assertAlmostEqual(np.linalg.norm(site(at + 1, 0) - site(at, 0)), SPEED)
            shifts = []
            for depth in (30.0, 84.0, 120.0, 225.0, 7480.0):
                p = site(at, depth, -4)
                np.testing.assert_allclose(crossing(p[0], p[2]), (at, depth))
                self.assertAlmostEqual(project(p, at)[0], 0.5)
                shifts.append(project(p, at + 1 / FPS)[0] - 0.5)
            self.assertTrue(np.all(np.diff(shifts) < 0))
            self.assertGreater(shifts[-1], 0)

    def test_snowbank_survives_old_cutoff_and_section_boundaries(self):
        # Project the actual edges of ground tiles across the whole journey.
        world = Set()
        world.landscape(shore, -4, SECONDS + 4, 30, step=0.67)
        for at in [*range(0, SECONDS + 1, 6), 30.16, 30.19]:
            for instant in (at - SHUTTER / 2, at + SHUTTER / 2):
                for depth in (12.0, 19.0, 25.0):
                    pt = site(instant, depth)
                    self.assertTrue(
                        any(
                            tile.visible(at)
                            and tile.x0 <= pt[0] <= tile.x1
                            and tile.z0 <= pt[2] <= tile.z1
                            for tile in world.tiles
                        ),
                        (instant, depth),
                    )

    def test_viaduct_has_land_at_both_ends_and_open_water_below(self):
        def ground(m):
            return shore(
                SPAN_CENTER[0] + m * cos(SPAN_ANGLE),
                SPAN_CENTER[1] + m * sin(SPAN_ANGLE),
            )

        for end in (-31.5, 31.5):
            self.assertAlmostEqual(ground(end), WATER + 10.48, delta=0.55)
        for opening in range(-2, 3):
            self.assertLess(ground(12.6 * opening), WATER)


class Clearing(unittest.TestCase):
    def test_all_hooves_have_level_snow(self):
        for t, d, center, _, _, hooves in BLOCKING:
            x, y, z = site(t, d, FLOOR)
            for foot in hooves:
                self.assertAlmostEqual(
                    shore(x + (foot - center) * SCALE, z), y, delta=0.02
                )

    def test_no_pop_at_the_start_or_end(self):
        for t, d, center, left, right, _ in BLOCKING:
            origin = site(t, d, FLOOR)
            a = origin + np.array([(left - center) * SCALE, 0, 0])
            b = origin + np.array([(right - center) * SCALE, 0, 0])
            self.assertLess(project(b, START - 1.5)[0], 0)
            self.assertGreater(project(a, FINISH)[0], 1)

    def test_take_progresses_once(self):
        ix = acting_times()
        self.assertEqual(len(ix), round((FINISH - START) * RATE) + 1)
        self.assertEqual(ix[0], 0)
        self.assertEqual(ix[-1], 80)
        self.assertTrue(np.all(np.diff(ix) > 0))

    def test_green_sweep_clears_but_dark_wool_survives(self):
        frame = np.full((144, 144, 3), [0.0, 0.85, 0.24], dtype="f4")
        frame[90:120, 40:116] = [0.12, 0.074, 0.063]
        frame[121:125, 40:116] = [0.09, 0.57, 0.172]
        cutout = key(frame)
        self.assertEqual(int(cutout[:89].max()), 0)
        self.assertEqual(int(cutout[107, 55, 3]), 255)
        self.assertTrue(np.all(cutout[:, :, :3] <= cutout[:, :, 3:]))


if __name__ == "__main__":
    unittest.main()
