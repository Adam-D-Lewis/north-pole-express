"""Checks for the 90-second ride, including the old one-minute endpoint."""

import json
import unittest

import numpy as np
from fabric_library import ERROR, RADIUS, library_for
from miniatures import WATER, Model, project, site
from moonrise import ridge
from nervatnet import DURATION, LANDING, PROFILE, TURN, coast, islet, ridges
from suspension import projected_fabric
from window_seat import FPS, VX, VZ
from winter_line import shore


class Landing(unittest.TestCase):
    def test_pasture_and_transition(self):
        # Keep the footing, shadows and old clearing. No change of ground
        # or camera transform at the first frame of the new half minute.
        t, d = np.meshgrid(np.arange(47, 62, 0.125), np.arange(21, 60, 1.0))
        x, z = -VX * t, d + VZ * t
        np.testing.assert_array_equal(coast(x, z), shore(x, z))
        for s in (60, 63.7, 69.4, 83.7):
            t = s + np.arange(-1, 2)[:, None] * 0.00001
            x, z = -VX * t, np.arange(15, 105, 2)[None, :] + VZ * t
            self.assertLess(np.abs(np.diff(coast(x, z), axis=0)).max(), 0.003)

    def test_near_edge_of_snow_stays_below_the_sill(self):
        t = np.arange(0, DURATION + 0.1, 0.1)
        x, z = -VX * t, 7 + VZ * t
        h = coast(x, z)
        for lateral in (-0.76, 0, 0.76):
            depth = z - VZ * (t + lateral)
            lowest = 0.417 - 0.801 * (16 / 9) * h / depth
            self.assertGreater(lowest.min(), 1.0)

    def test_firewood_rests_on_land_and_jetty_reaches_water(self):
        local = Model(LANDING, 1, TURN)

        def height(u, v):
            x, _, z = local.at((u, 0, v))
            return islet(x, z)

        for u in [-5.22, 0, 5.22, 5.8, 7.2, 8.72]:
            for v in (-0.39, 0.5, 1.38):
                self.assertAlmostEqual(height(u, v), WATER + 1.51, delta=0.16)
        for u in (-18, -7, 0, 3.5):
            self.assertLess(height(u, -10.89), WATER)
        self.assertAlmostEqual(project(LANDING, 77.8)[0], 0.5)

    def test_surveyed_hills_cover_the_frame_and_move_with_depth(self):
        profile = json.loads(PROFILE.read_text())
        self.assertAlmostEqual(profile["grid_bearing"], 82.16, delta=0.05)
        shifts = []
        for i, (depth, peaks) in enumerate(ridges()):
            vertices, _ = ridge(i, depth, peaks, at=DURATION / 2)
            start, stop = vertices[0, 0, :3], vertices[0, -1, :3]
            self.assertLess(project(start, DURATION)[0], 0)
            self.assertGreater(project(stop, 0)[0], 1)
            centre = vertices[0, len(vertices[0]) // 2, :3]
            shifts.append(project(centre, DURATION)[0] - project(centre, 0)[0])
        self.assertEqual(len(shifts), 5)
        self.assertTrue(np.all(np.diff(shifts) > 0))

    def test_same_clock_through_the_end_of_the_minute(self):
        t = np.arange(59 * FPS, 61 * FPS + 1) / FPS
        xs = [project(site(60, 94, WATER), s)[0] for s in t]
        self.assertTrue(np.all(np.diff(xs) > 0))
        self.assertLess(np.max(abs(np.diff(xs, 2))), 0.00001)


class Fabric(unittest.TestCase):
    def test_only_subpixel_exposures_are_blended(self):
        t = np.linspace(0, 8, 181)
        angles = np.sin(t[:, None, None] + np.arange(14).reshape(2, 7)) * 0.009
        angles[:, :, 4:6] *= 115
        angles[85:90] *= 5
        stock, ix, w = library_for(angles, 1280)
        self.assertLess(len(stock), len(angles))
        self.assertTrue((w >= 0).all())
        np.testing.assert_allclose(w.sum(axis=1), 1)
        target = projected_fabric(angles, 1280)
        matches = projected_fabric(stock, 1280)[ix]
        diff = matches - target[:, None]
        self.assertLessEqual(abs(diff[w > 0]).max(), RADIUS)
        self.assertLessEqual(abs((diff * w[:, :, None]).sum(axis=1)).max(), ERROR)
        # Returning to the same section never requests more renders.
        reused, _, _ = library_for(angles, 1280, stock)
        np.testing.assert_array_equal(reused, stock)

    def test_rest_needs_only_the_reference_exposure(self):
        stock, ix, w = library_for(np.zeros((32, 2, 7)), 1280)
        self.assertEqual(len(stock), 1)
        np.testing.assert_array_equal(ix, 0)
        np.testing.assert_array_equal(w, 1)


if __name__ == "__main__":
    unittest.main()
