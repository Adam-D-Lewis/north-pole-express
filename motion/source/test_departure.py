"""B33. Check the distance clock, close model alignment and the riverbank."""

import unittest
from collections import defaultdict
from runpy import run_path
from types import SimpleNamespace

import departure
import depot_pass
import first_visit
import mill_road
import numpy as np
from all_aboard import BOARDING, sections
from cabin import camera
from miniatures import WATER, site
from snowscape import snow_under
from test_woodland import loose_stones, roots
from window_seat import FPS, SPEED, VX, VZ


class Departure(unittest.TestCase):
    def test_start_and_run_up(self):
        pilot = run_path(str(departure.PILOT))
        for t in (0, 4, 9, 12.4, 13.6, 17.25, 19.96, 20):
            self.assertAlmostEqual(departure.distance(t), pilot["distance"](t))
            self.assertAlmostEqual(departure.velocity(t), pilot["velocity"](t))
        # No slide while the conductor walks past. No brake before the river.
        seconds = np.arange(90 * FPS) / FPS
        v = departure.velocity(seconds)
        self.assertTrue(np.all(v[seconds <= departure.START] == 0))
        self.assertGreaterEqual(np.diff(v).min(), 0)
        self.assertAlmostEqual(v[-1], SPEED)
        acceleration = departure.pace.derivative()
        self.assertAlmostEqual(acceleration(20), pilot["SPEED"].derivative()(20))
        self.assertAlmostEqual(acceleration(28), 0)
        self.assertAlmostEqual(departure.distance(90), 433.1855, places=3)
        np.testing.assert_allclose(
            departure.position(seconds[28 * FPS :]),
            seconds[28 * FPS :] - first_visit.START,
            atol=1e-12,
        )

    def test_wheels_come_into_phase_before_the_blend(self):
        # Source samples carry a timestamp so interpolation reveals the
        # position in the recording, including fractions of a sample.
        pickup = run_path(str(BOARDING))["pickup"]
        sr = 1600
        source = np.arange(sr * 42) / sr
        waiting = np.arange(0, 13, 1 / FPS)
        self.assertTrue(np.all(pickup(departure, source, sr, waiting) == 0))
        blend = np.arange(departure.CRUISE, departure.SETTLED + 3, 1 / FPS)
        np.testing.assert_allclose(
            pickup(departure, source, sr, blend), 7.15 + 0.861 * blend
        )

    def test_station_and_village_use_the_same_camera(self):
        eyes = np.zeros((depot_pass.MOVING.stop + 1, 5))
        eyes[depot_pass.MOVING, :3] = (0.003, -0.0007, 0.00015)
        poses = depot_pass.cameras(eyes)
        # Clock face, lamp, chimney and a point at the end of the platform.
        for n in (0, 595, 612, 657, 872, 994, 1380, 1492):
            p = poses[n]
            traveller = site(departure.position(n / FPS), 0)
            view = camera(*eyes[n, :3])
            for xyz in (
                (4.97, 12.285, 4.34),
                (-3.46, 7.99, 3),
                (0, 14, 5),
                (-32, 8, 0),
            ):
                close = (xyz - p[:, 3]) @ p[:, :3]
                close *= (1, 1, -1)
                far = view @ np.r_[depot_pass.location(xyz) - traveller, 1]
                np.testing.assert_allclose(close * depot_pass.SCALE, far[:3], atol=1e-7)

    def test_sky_time_can_pass_without_moving_the_railway(self):
        # Read the actual uniforms sent to the different drawing passes.
        # A stationary house, its reflection, and the base of its smoke must
        # stay together before and throughout the changing wheel speed.
        scenery, smoke, hills, wood, glass, flakes = (
            defaultdict(SimpleNamespace) for _ in range(6)
        )
        ride = SimpleNamespace(
            scenery=scenery,
            smoke=smoke,
            view=glass,
            snow=SimpleNamespace(p=flakes),
            evening=SimpleNamespace(hills=hills, wood=wood),
        )
        rate = np.array([VX, -VZ])
        for second in (0, 4, 10.91, 12.4, 13.625, 20, 24, 28, 45, 74, 89.9):
            t, at = departure.prepare(ride, second)
            self.assertEqual(t, second - first_visit.START)
            self.assertAlmostEqual(at, departure.position(second))
            for program in (scenery, smoke):
                velocity = np.array(program["velocity"].value)
                centre = np.array(program["course"].value[:2]) + velocity * t
                np.testing.assert_allclose(centre, rate * at, atol=1e-10)
                for dt in (-1 / 192, 1 / 192):
                    shutter = rate * departure.position(second + dt)
                    np.testing.assert_allclose(
                        centre + velocity * dt, shutter, atol=1e-5, rtol=0
                    )
            for offset in (
                hills["course"].value[:2],
                wood["course"].value[:2],
                glass["trackOffset"].value,
            ):
                np.testing.assert_allclose(rate * t + offset, rate * at, atol=1e-10)
            x, v = flakes["extraTravel"].value
            self.assertAlmostEqual(SPEED * second + x, departure.distance(second))
            self.assertAlmostEqual(SPEED + v, departure.velocity(second))

    def test_window_covers_every_frame_and_one_whole_visit(self):
        reels = list(sections())
        self.assertEqual([n for r in reels for n in r], list(range(90 * FPS)))
        self.assertIn(range(45 * FPS, 75 * FPS), reels)
        self.assertLess(depot_pass.PUPPET.stop, departure.START * FPS)
        self.assertEqual(depot_pass.MOVING.start, int(departure.START * FPS) + 1)

    def test_near_edge_stays_below_the_window(self):
        # The snow mesh ends seven metres out. Its left end is slightly
        # farther away because the window faces a little along the track.
        # Test both corners including room for the shutter and the suspension.
        at = np.linspace(departure.PLATFORM - 1, departure.position(90) + 1, 1024)
        x, z = -VX * at, 7 + VZ * at
        y = mill_road.snow(x, z)
        for side in (-0.63, 0.63):
            far_z = 7 / (1 + side * VZ / VX)
            row = 0.417 - 0.801 * (16 / 9) * (y + 0.005) / far_z
            self.assertGreater(row.min(), 1.002)

    def test_trees_and_rocks_stand_on_the_finished_snow(self):
        tiles = mill_road.design().tiles
        wood = np.array(list(roots(tiles)), float)
        self.assertGreater(len(wood), 950)
        floor = snow_under(tiles, wood)
        bad = ~((floor > WATER) & (wood[:, 1] <= floor))
        self.assertFalse(bad.any(), wood[bad][:5])
        self.assertEqual(list(loose_stones(tiles)), [])


if __name__ == "__main__":
    unittest.main()
