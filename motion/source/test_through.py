"""Offline checks for a ten-minute ride that can be rendered in sections."""

import unittest

import numpy as np
from fox import DEPTH, FINISH, FLOOR, RATE, START, WHEN, acting_times
from miniatures import WATER, site
from moonrise import FOCAL, ridge
from night import (
    CONSTELLATION,
    EXIT,
    PLOUGH,
    SUSPENDED,
    Passage,
    Travel,
    celestial,
    flight,
    limits,
)
from rails import DURATION, LEGS, ODOMETER, PASSAGE, SURVEY, Landscape, leg_at
from route_sets import SETS
from through import sections
from valley import Drift, highland, observatory, river, watermill
from window_seat import FPS, SPEED, VX, VZ


class Route(unittest.TestCase):
    def test_frame_count_and_coverage(self):
        self.assertEqual(DURATION, 600)
        self.assertEqual(FPS, 48)
        self.assertEqual({leg.name for leg in LEGS}, set(SETS))
        self.assertEqual(set(SETS), set(SURVEY))
        cursor = 0
        for leg in LEGS:
            self.assertIs(leg, leg_at(leg.first))
            self.assertIs(leg, leg_at(leg.end - 1 / FPS))
            for span in sections(leg):
                self.assertEqual(span.start, cursor)
                self.assertTrue(0 < len(span) <= 6 * FPS)
                cursor = span.stop
            self.assertEqual(cursor, round(leg.end * FPS))
        self.assertEqual(cursor, 28800)

    def test_set_changes_only_where_the_tunnel_covers_every_ray(self):
        # Project the extreme rays to the most distant painted boards.
        # Allow another 10 cm for lens and shutter travel.
        dx = np.array([640, -640]) / FOCAL
        rear, front = 10.45 * (VZ - VX * dx) / (VX + VZ * dx)
        for leg in LEGS[1:]:
            original, revised = Travel(leg), Passage(leg)
            for t in leg.first + np.arange(-2, 3) / FPS:
                panel = limits(t, PASSAGE["TUNNELS"])
                self.assertLess(panel[0], rear - 0.1)
                self.assertGreater(panel[1], front + 0.1)
                self.assertEqual(panel[2], 1)
                self.assertTrue(original.covered(panel), t)
                self.assertTrue(revised.covered(panel), t)

    def test_speed_and_camera_share_one_clock(self):
        for leg in LEGS:
            t = np.linspace(leg.first, leg.end, 1001)
            x, z, _ = leg.path(t, 1).T
            np.testing.assert_allclose(np.hypot(x, z), ODOMETER(t, 1), atol=0.0001)
            for at in (leg.first + 2, leg.at, leg.end - 2):
                depth = 64
                p = leg.site(at, depth)
                np.testing.assert_allclose(leg.project(p, at), [0.5, 0.417], atol=1e-8)
                # No islands sliding against the direction of travel.
                xs = [leg.project(p, q)[0] for q in np.arange(at - 1, at + 1, 0.1)]
                self.assertGreater(np.min(np.diff(xs)), 0)
        self.assertAlmostEqual(ODOMETER(90), 90 * SPEED, places=5)
        np.testing.assert_allclose(LEGS[0].site(53.34, 40.3), site(53.34, 40.3))
        self.assertLess(ODOMETER(150, 1), ODOMETER(123, 1))
        self.assertLess(ODOMETER(375, 1), ODOMETER(407, 1))

    def test_hills_fill_the_view_on_bends(self):
        for leg in LEGS:
            self.assertEqual(len(leg.ridges()), 5)
            for i, (depth, outline) in enumerate(leg.ridges()):
                points, _ = ridge(i, depth, outline, at=leg.ridge_time)
                left, right = points[0, 0, :3], points[0, -1, :3]
                for t in np.linspace(leg.first, leg.end, 17):
                    self.assertLess(leg.project(left, t)[0], 0.02)
                    self.assertGreater(leg.project(right, t)[0], 0.98)

    def test_sound_edits_inside_the_recording(self):
        cut = PASSAGE["CUTS"]
        for i, (a, b) in enumerate(zip((0, *cut), (*cut, DURATION))):
            t = np.arange(max(0, a - 1.18), min(DURATION, b + 1.18), 0.05)
            x = PASSAGE["path"](i, t)
            self.assertGreater(x.min(), 0)
            self.assertLess(x.max(), 241)
            self.assertGreater(np.diff(x).min(), 0)
        for t in cut:
            speed = ODOMETER(t + np.arange(-20, 21) / FPS, 1)
            self.assertLess(abs(np.diff(speed)).max(), 0.02)


class Stars(unittest.TestCase):
    def test_lanterns_pass_one_another_without_colliding(self):
        a, b = np.triu_indices(7, k=1)
        for frame in range(312 * FPS, 341 * FPS):
            xy, depth, size, _, _ = flight(frame / FPS)
            radius = size * SUSPENDED[:, 2] / depth
            gap = np.linalg.norm(xy[a] - xy[b], axis=1) - radius[a] - radius[b]
            self.assertGreater(gap.min(), 3.0, frame)

    def test_constellation_is_the_folded_lamps_projected_back_into_the_sky(self):
        xy, _, _, free, _ = flight(330.0)
        np.testing.assert_array_equal(free, 1.0)
        np.testing.assert_allclose(xy, PLOUGH, atol=2.5)
        bearing = leg_at(EXIT).sky(EXIT)
        lon, y = celestial(CONSTELLATION, bearing)
        angle = lon - bearing
        pixels = np.column_stack(
            (640.0 + 1025.28 * np.tan(angle), 300.24 + (y - 300.24) / np.cos(angle))
        )
        np.testing.assert_allclose(pixels, CONSTELLATION, atol=0.01)


class Miniatures(unittest.TestCase):
    def test_fox_wakes_on_its_snowbank(self):
        times = acting_times()
        self.assertEqual(len(times), (FINISH - START) * RATE + 1)
        self.assertTrue((np.diff(times) >= 0).all())
        self.assertLess(times[(WHEN - START - 2) * RATE], 10)
        self.assertGreater(times[(WHEN - START + 2) * RATE], 73)
        w = Landscape(leg_at(WHEN))
        Drift(w, highland)
        # The middle sits level. A low lip of snow rises under the outer fur.
        x = np.linspace(-3.0, 3.0, 101)
        bedding = w.slope(WHEN + x / SPEED, DEPTH) - FLOOR
        self.assertLess(abs(bedding[np.abs(x) < 2.3]).max(), 0.03)
        self.assertGreater(bedding.min(), -0.02)
        self.assertLess(bedding.max(), 0.1)
        bed = w.site(WHEN, DEPTH, FLOOR)
        self.assertLess(w.leg.project(bed, START)[0], -0.07)
        self.assertGreater(w.leg.project(bed, FINISH)[0], 1.07)

    def test_no_zero_normals_at_the_poles_of_the_dome(self):
        w = Landscape(leg_at(530))
        Drift(w, highland)
        observatory(w)
        for tile in w.tiles:
            if tile.shape == 2:
                self.assertGreater(
                    np.linalg.norm(tile.data[:, 3:6], axis=1).min(), 0.98
                )

    def test_moving_wheel_meets_water_and_both_banks_meet_the_bridge(self):
        w = Landscape(leg_at(571))
        watermill(w)
        y = w.axle[1]
        self.assertLess(y - 4.53, WATER)
        self.assertGreater(y - 3.55, WATER)
        self.assertTrue(any((tile.data[:, -2] >= 64).any() for tile in w.tiles))
        ground = river(w)
        self.assertGreater(ground(581, 78), WATER + 8)
        self.assertLess(ground(584.5, 78), WATER)
        self.assertGreater(ground(588, 78), WATER + 8)


if __name__ == "__main__":
    unittest.main()
