"""The sea, station and harbour must agree in both directions on the bend."""

import unittest

import numpy as np
from bends import TRACK_ANGLE
from bodo import FPS, START, crossing
from home_shore import WALK_RISE, WALK_SPAN, WALK_START, Shore, approach, port, woodland
from miniatures import RAIL, WATER, WOOD
from moonrise import ridge, tree_line
from quayside import OFFSHORE, landing
from rails import Landscape
from scipy.ndimage import label


class HomeShore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.leg = crossing("B31")
        cls.shore = Shore(cls.leg)
        w = Landscape(cls.leg)
        w.through = True
        cls.dock = landing(w)
        cls.plots = port(w, cls.shore)

    def test_same_train_and_right_window(self):
        before = crossing("B30")
        leg = self.leg
        self.assertEqual(leg.end, before.end)
        t = np.arange(START * FPS, leg.end * FPS) / FPS
        for field in ("odometer", "path", "cabin", "stock", "vertical"):
            np.testing.assert_array_equal(
                getattr(before, field)(t), getattr(leg, field)(t)
            )
        self.assertLess(np.degrees(leg.sky(START)), -29)
        self.assertGreater(np.degrees(leg.sky(START + 40)), 82)

    def test_approach_is_supported_up_to_the_first_span(self):
        leg = self.leg
        w = Landscape(leg)
        approach(w)
        heads = np.concatenate(
            [t.data[t.data[:, -2] == RAIL] for t in w.tiles if t.shape == 0]
        )
        # Sample both ends and the midpoint of each physical rail segment.
        for fraction in (0, 0.5, 1):
            points = heads[:, :3] * (1 - fraction) + heads[:, 3:6] * fraction
            snow = np.array([self.shore.foot(x, z)[1] for x, _, z in points])
            gap = points[:, 1] - snow
            self.assertTrue(np.all((0.34 < gap) & (gap < 0.46)))
        for side in (-0.95, 0.95):
            end = leg.at_rail(leg.edge - 90, -0.097, side)
            self.assertLess(np.linalg.norm(heads[:, 3:6] - end, axis=1).min(), 0.001)
        x, _, z = leg.at_rail(leg.edge - 60)
        self.assertLess(self.shore.foot(x, z)[1], WATER)

    def test_gangway_reaches_land_and_boats_stay_afloat(self):
        shore = self.shore
        bodies, _ = label(shore.y > WATER)

        def land_at(x, z):
            return bodies[np.argmin(abs(shore.z - z)), np.argmin(abs(shore.x - x))]

        x, _, z = self.leg.at_rail(self.leg.odometer(START))
        mainland = land_at(x, z)
        self.assertNotEqual(mainland, 0)
        self.assertEqual(land_at(shore.tip[0], shore.tip[2]), mainland)
        for x, z, _ in self.plots:
            self.assertEqual(land_at(x, z), mainland)
        for side in np.linspace(-2.4, 2.4, 9):
            p = np.add(WALK_START, (WALK_SPAN, WALK_RISE, side))
            x, y, z = self.dock.at(p)
            self.assertLess(abs(y - shore.foot(x, z)[1]), 0.2)
            self.assertEqual(land_at(x, z), mainland)
        for x, z, _ in OFFSHORE:
            r = np.hypot(shore.x[None, :] - x, shore.z[:, None] - z)
            self.assertGreater(r[shore.y >= WATER].min(), 25)

    def test_both_kinds_of_fir_are_rooted_in_the_finished_snow(self):
        w = Landscape(self.leg)
        woodland(w, self.shore, self.plots)
        roots = np.concatenate(
            [t.data[t.data[:, -2] == WOOD] for t in w.tiles if t.shape == 0]
        )
        self.assertGreater(len(roots), 100)
        base = np.array([self.shore.foot(x, z)[1] for x, _, z in roots[:, :3]])
        self.assertTrue(((roots[:, 1] < base) & (roots[:, 4] > base)).all())
        self.assertGreater(base.min(), WATER)
        side = roots[:, 0] * np.sin(TRACK_ANGLE) + roots[:, 2] * np.cos(TRACK_ANGLE)
        self.assertGreater(np.min(abs(side)), 6.5)

    def test_near_bank_stays_below_the_sill_on_the_approach(self):
        shore = self.shore
        x, z = np.meshgrid(shore.x, shore.z)
        use = (x < 145) & (z > -43) & (shore.y >= WATER)
        x, y, z = x[use], shore.y[use], z[use]
        # Include space for carriage motion and the depth of field.
        for t in np.arange(START, START + 34, 0.25):
            dx, dz, c, s = self.leg.pose(t)
            front = (x + dx) * s + (z + dz) * c
            side = (x + dx) * c - (z + dz) * s
            near = (front < 50) & (abs(side) < 0.63 * front)
            self.assertTrue(np.all(300.24 - 1025.28 * y[near] / front[near] > 720))

    def test_we_look_back_at_our_point_of_departure(self):
        leg = self.leg
        start = leg.at_rail(leg.odometer(START))
        x, _, z = start
        self.assertGreater(self.shore.foot(x, z)[1], WATER + 10)
        for seconds in (37, 38, 39, 40, 41):
            t = START + seconds
            dx, dz, co, si = leg.pose(t)
            self.assertGreater((x + dx) * si + (z + dz) * co, 200)
            u, v = leg.project(start, t)
            self.assertTrue(0.77 < u < 0.92 and 0.4 < v < 0.46)

    def test_open_water_survives_felt_folds_and_tree_placement(self):
        # Bearings relative to the original window. Test the actual
        # finished mesh, including the small extra rise from the fabric.
        def opening(p):
            azimuth = np.degrees(np.arctan2(p[..., 0], p[..., 2]))
            return (azimuth > -10) & (azimuth < 6)

        peaks = []
        for level, (depth, outline) in enumerate(self.leg.ridges()):
            land, _ = ridge(level, depth, outline, panorama=True)
            xyz = land[:, :, :3]
            self.assertLess(np.max(xyz[:, :, 1][opening(xyz)]), WATER)
            angle = np.degrees(np.arctan2(xyz[0, :, 0], xyz[0, :, 2]))
            peaks.append(xyz[0, (angle > 77) & (angle < 122), 1].max())
            if level == 4:
                self.assertFalse(opening(tree_line(land)).any())
        self.assertGreater(max(peaks), 300)


if __name__ == "__main__":
    unittest.main()
