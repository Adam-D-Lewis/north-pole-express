"""Motion and sight lines of the two B26 turns, without a render or inference."""

import unittest

import numpy as np
from bends import (
    COAST,
    COUNTRY,
    CURVES,
    DECK,
    LINE,
    MOUTH,
    OFFSETS,
    SEAT,
    SHEDS,
    TRESTLE,
)
from engine import STACK, exhaust, vapor
from fox import KIT, KIT_DEPTH, WHEN
from moonrise import SKY
from rails import DURATION, LEGS, ODOMETER, PASSAGE, leg_at
from scipy.signal import find_peaks
from suspension import rolling_ride
from window_seat import FPS


class Ride(unittest.TestCase):
    def test_wavelets_join_on_both_axes(self):
        # A steep turn used to reveal a straight, diagonal seam across
        # the reflection. Check the join at several mip levels as well.
        waves = SKY["wavelets"](periodic=True)
        for _ in range(6):
            for rows in (waves, waves.T):
                jumps = np.std(rows - np.roll(rows, 1, axis=1), axis=0)
                self.assertLess(jumps[0], 1.5 * np.median(jumps))
            h, w = waves.shape
            waves = waves.reshape(h // 2, 2, w // 2, 2).mean(axis=(1, 3))

    def test_rolling_even_between_joint_impacts(self):
        # Remove all isolated wheel cues. The seated observer should still
        # feel continuous, varied movement, even at a section boundary.
        base = np.zeros((DURATION * FPS, 5))
        motion = rolling_ride(base, ODOMETER, FPS)
        self.assertEqual(motion.shape, base.shape)
        self.assertTrue(np.isfinite(motion).all())
        np.testing.assert_array_equal(motion, rolling_ride(base, ODOMETER, FPS))
        sample = 12 * FPS
        np.testing.assert_allclose(
            motion[:sample], rolling_ride(base[:sample], ODOMETER, FPS), atol=1e-9
        )
        lens = 1280 * 0.801
        sill = motion[:, 3] * lens / 0.96
        horizon = motion[:, 1] * lens
        rise = np.ptp(sill.reshape(-1, 2 * FPS), axis=1)
        self.assertGreater(rise.min(), 2.5)
        self.assertTrue(7 < np.median(rise) < 10)
        self.assertLess(rise.max(), 16)
        self.assertLess(abs(np.diff(sill)).max(), 1.15)
        self.assertLess(abs(horizon).max(), 1.35)
        crests = find_peaks(sill, distance=0.5 * FPS, prominence=1.25)[0]
        periods = np.diff(crests) / FPS
        self.assertTrue(0.95 < np.median(periods) < 1.12)
        self.assertGreater(periods.std(), 0.075)
        self.assertLess(np.quantile(periods, 0.95), 1.4)

    def test_fox_fits_on_the_bank(self):
        # Include the brush in the estimate. Keep enough pixels for the
        # head lift to read, even when reviewing the gesture at 720p.
        width = 646 * KIT
        self.assertTrue(1.25 < width < 1.85)
        leg = leg_at(WHEN)
        mid = leg.site(WHEN, KIT_DEPTH)
        yaw = leg.path(WHEN)[2]
        tip = np.array([np.cos(yaw), 0, -np.sin(yaw)]) * width * 0.5
        a, b = [leg.project(mid + side * tip, WHEN)[0] for side in (-1, 1)]
        self.assertTrue(40 < 1280 * (b - a) < 55)


class Curves(unittest.TestCase):
    def test_passenger_and_cars_follow_the_same_rails(self):
        self.assertEqual(
            [(s.first, s.end) for s in LINE], [(s.first, s.end) for s in LEGS]
        )
        for leg in CURVES.values():
            with self.subTest(leg=leg.name):
                t = np.arange(leg.first, leg.end, 1 / FPS)
                s = ODOMETER(t)
                np.testing.assert_allclose(
                    np.linalg.norm(leg.line(s, 1), axis=1), 1, atol=1e-6
                )
                passenger = leg.chord(s, 5.67)
                right = passenger[:, 3:1:-1] * [1, -1]
                np.testing.assert_allclose(
                    leg.path(t)[:, :2], passenger[:, :2] + right * SEAT, atol=1e-6
                )
                cars = leg.stock(t)
                spacing = np.linalg.norm(np.diff(cars[:, :, :2], axis=1), axis=2)
                # No stretch, even when the engine has straightened out
                # and the last coach is in the tightest part of the bend.
                self.assertLess(abs(spacing + np.diff(OFFSETS)).max(), 0.1)
                later = np.interp(s + OFFSETS[0], s, t, right=np.nan)
                where = np.isfinite(later)
                if np.any(where):
                    np.testing.assert_allclose(
                        cars[where, 0, :],
                        leg.chord(ODOMETER(later[where]), 5.83),
                        atol=0.0001,
                    )

    def test_engine_enters_the_aperture_twice(self):
        self.assertEqual(set(CURVES), {"fauske", "sound"})
        for leg in CURVES.values():
            t = np.arange(leg.first, leg.end, 1 / FPS)
            q = leg.pose(t)
            x, z = np.moveaxis(leg.stock(t)[:, :, :2], -1, 0)
            x += q[:, 0, None]
            z += q[:, 1, None]
            f = q[:, 3, None] * x + q[:, 2, None] * z
            r = q[:, 2, None] * x - q[:, 3, None] * z
            screen = np.where(f > 0, 0.5 + 0.801 * r / f, -np.inf)
            visible = np.flatnonzero(screen[:, 0] > 0.07)
            self.assertGreater(len(visible), 12 * FPS)
            self.assertTrue(np.all(np.diff(visible) == 1))
            self.assertTrue(0.35 < screen[:, 0].max() < 0.55)
            self.assertGreater(f[visible, 0].min(), 130)
            # Culling the rear of the train or the whole locomotive must
            # never expose an end or pop in a silhouette through the glass.
            self.assertLess(screen[:, -1].max(), -0.15)
            self.assertLess(
                screen[(t < leg.entry - 12) | (t > leg.entry + 19)].max(), -0.2
            )

    def test_sheds_and_portal_are_reached_in_order(self):
        first, last, _ = TRESTLE
        self.assertAlmostEqual(ODOMETER(DECK), COUNTRY.start + first)
        self.assertAlmostEqual(MOUTH, COUNTRY.start + last)
        self.assertTrue(COUNTRY.start < SHEDS[0, 0] < SHEDS[0, 1] < ODOMETER(DECK))
        self.assertTrue(ODOMETER(DECK) < SHEDS[1, 0] < SHEDS[1, 1] < MOUTH)
        self.assertLess(np.max(np.abs(np.diff(SHEDS, axis=1))), 27)
        # From this side of the valley we see the engine enter first,
        # and only reach the same entrance 38 seconds later.
        times, arrival, _, cut = exhaust(COUNTRY)
        entry = np.interp(cut, arrival, times)
        self.assertAlmostEqual(ODOMETER(entry) + OFFSETS[0] + STACK, MOUTH, places=3)
        self.assertTrue(36 < PASSAGE["TUNNELS"][2][0] - entry < 40)
        steam = vapor(COUNTRY, entry + 1)
        self.assertTrue(np.isfinite(steam).all())
        age = steam[:, -1]
        self.assertGreater(steam[age > 1, 4].max(), 0.05)
        self.assertEqual(steam[(age >= 0) & (age < 1), 4].max(), 0)

    def test_across_the_valley(self):
        for leg in (COUNTRY, COAST):
            t, arrival, turns, cutoff = exhaust(leg)
            self.assertTrue(np.all(np.diff(arrival) > 0))
            self.assertTrue(np.all(np.diff(turns) > 0))
            self.assertTrue(np.all((arrival - t > 0.4) & (arrival - t < 0.72)))
            self.assertTrue(leg.entry < cutoff < leg.end)


if __name__ == "__main__":
    unittest.main()
