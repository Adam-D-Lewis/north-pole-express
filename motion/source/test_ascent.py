"""Continuity from the glass to the pier, and from the engine to our seat."""

import unittest

import numpy as np
from alignment import when
from ascent import DURATION, REACH, STRIDE, ignition, leading_edge
from bends import BOGIES, RAILHEAD, SEAT
from bodo import FPS, KINDLE, START, crossing
from engine import RIM, STACK, exhaust
from last_stop import RATE, chimes, cloud_sound
from quayside import OFFSHORE, SPACING
from rails import PASSAGE
from silver_curve import Stroke


class Climb(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.leg = crossing("B30")

    def test_flake_passes_the_light_to_two_coincident_tips(self):
        leg = self.leg
        t = START + KINDLE
        self.assertEqual(leading_edge(t - 1 / FPS), 0.0)
        self.assertEqual(leading_edge(t), 0.0)
        strike = Stroke(crossing("B29")).strike
        for side in (-1, 1):
            point = leg.sparks(0.0, side)
            np.testing.assert_allclose(point, leg.at_rail(leg.edge), atol=1e-8)
            np.testing.assert_allclose(leg.project(point, t) * [1280, 720], strike)
        d = np.array([1.0, 46.0])
        span = leg.sparks(d, 1) - leg.sparks(d, -1)
        self.assertAlmostEqual(np.linalg.norm(span[0]), 1.9)
        self.assertGreater(abs(span[1, 1]), 2.0)

    def test_sparks_accelerate_past_the_right_curtain_and_stay_out(self):
        leg = self.leg
        t = START + KINDLE + np.arange(265) / FPS
        d = leading_edge(t)
        self.assertTrue((np.diff(d, 2) > 0).all())
        np.testing.assert_allclose(ignition(d), t, atol=2e-6, rtol=0.0)
        nose = leg.odometer(t) + leg.offsets[0] + 9.386 - leg.edge
        self.assertGreater(d[4 * FPS] - nose[4 * FPS], 440.0)
        self.assertLess(d[-1], REACH)
        for side in (-1, 1):
            tips = leg.sparks(d, side)
            uv = np.array([leg.project(p, at) for p, at in zip(tips, t, strict=True)])
            x = uv[:, 0] * 1280
            self.assertTrue((np.diff(x[: 4 * FPS + 1]) > 0).all())
            self.assertTrue(1175 < x[4 * FPS] < 1194)
            self.assertGreater(x[4 * FPS + 5 :].min(), 1200.0)

    def test_wood_and_metal_are_settled_before_the_plough(self):
        leg = self.leg
        # Include the foremost 31 cm of the cap. Use the start of a sleeper,
        # not its centre, to decide when the plough first reaches it.
        front = leg.offsets[0] + 9.386
        reach = leg.odometer(leg.end) + front - leg.edge
        d = np.arange(0.5 * SPACING, reach + 0.31, SPACING)
        contact = np.array([when(leg.edge + x - 0.31 - front, leg.odometer) for x in d])
        gap = leading_edge(contact) - d
        self.assertTrue((gap > np.minimum(6.4, 0.74 + d)).all())
        roll = gap / (1.0 + 1.75 * PASSAGE["smooth"](d, 70.0, 470.0))
        self.assertGreater(roll[d >= 13.0].min(), 57.0)
        self.assertLess(reach, REACH)

    def test_distance_is_measured_on_the_slope(self):
        leg = self.leg
        xyz, tangent = leg.track().astype(float)
        np.testing.assert_allclose(np.linalg.norm(tangent, axis=1), 1, atol=2e-7)
        np.testing.assert_allclose(
            np.linalg.norm(np.diff(xyz, axis=0), axis=1), STRIDE, atol=0.00011
        )
        s = leg.edge + np.arange(0, REACH, 0.5)
        np.testing.assert_allclose(
            np.linalg.norm(leg.at_rail(s, 0.0, 1.9) - leg.at_rail(s), axis=1), 1.9
        )
        self.assertTrue((np.diff(xyz[:, 1]) >= 0).all())
        self.assertGreater(np.max(tangent[:, 1]), 0.2)
        np.testing.assert_allclose(tangent[0], tangent[-1], atol=1e-6)

    def test_bogies_and_seat_take_the_same_incline(self):
        leg = self.leg
        self.assertAlmostEqual(leg.seaward - START, 12.01, places=2)
        self.assertAlmostEqual(leg.arrival - START, 43.59, places=2)
        t = START + np.arange(0, DURATION * FPS, 6) / FPS
        s = leg.odometer(t)
        vehicles = leg.stock(t)
        lifted = leg.vertical(t)
        center = s[:, None] + leg.offsets
        front = leg.at_rail(center + BOGIES)
        rear = leg.at_rail(center - BOGIES)
        np.testing.assert_allclose(
            lifted[..., 0], 0.5 * (front[..., 1] + rear[..., 1]) - RAILHEAD, atol=1e-8
        )
        delta = front - rear
        delta /= np.linalg.norm(delta, axis=-1, keepdims=True)
        np.testing.assert_allclose(delta[..., 1], np.sin(lifted[..., 1]), atol=1e-8)
        np.testing.assert_allclose(
            delta[..., [0, 2]], vehicles[..., 2:] * np.cos(lifted[..., 1:]), atol=1e-8
        )
        car = leg.chord(s, 5.67)
        y, angle = leg.incline(s, 5.67).T
        offset = SEAT * car[:, 3:1:-1] * [1, -1]
        correction = car[:, 2:] * (RAILHEAD * np.sin(angle))[:, None]
        np.testing.assert_allclose(leg.path(t)[:, :2], car[:, :2] + offset + correction)
        eye, tilt = leg.cabin(t).T
        np.testing.assert_allclose(tilt, angle, atol=1e-9)
        np.testing.assert_allclose(eye, y + RAILHEAD * (1 - np.cos(angle)), atol=1e-8)
        self.assertGreater(eye[-1], 66)
        self.assertGreater(leg.odometer(leg.end, 1) * 3.6, 40)

    def test_boat_stays_in_the_window_below_the_new_horizon(self):
        x, z, _ = OFFSHORE[-1]
        t = START + np.arange(70.0, 78.0, 0.25)
        uv = np.array([self.leg.project((x, -12.3, z), at) for at in t])
        self.assertTrue((np.diff(uv, axis=0) > 0).all())
        self.assertTrue(((uv > 0.6) & (uv < 0.9)).all())

    def test_exhaust_path_includes_the_difference_in_height(self):
        leg = self.leg
        self.assertTrue(all(b < START or a > leg.end for a, b in leg.tunnels))
        t, arrival, _, _ = exhaust(leg, cutoff=leg.end + 3)
        x, z, u, v = leg.stock(t)[:, 0].T
        forward, y = leg.mounted(leg.vertical(t)[:, 0], STACK, RIM)
        dx = x + forward * u - leg.path(arrival)[:, 0]
        dz = z + forward * v - leg.path(arrival)[:, 1]
        dy = y - leg.cabin(arrival)[:, 0]
        expected = np.sqrt(dx**2 + dy**2 + dz**2) / 340.0
        np.testing.assert_allclose(arrival - t, expected, atol=0.0001)

    def test_new_sound_stays_with_the_ice(self):
        chime = chimes(self.leg)
        self.assertEqual(chime.shape, (24 * RATE, 2))
        self.assertTrue(np.isfinite(chime).all())
        self.assertLess(abs(chime).max(), 0.07)

        def rms(left, right):
            return np.mean(chime[round(left * RATE) : round(right * RATE)] ** 2, axis=0)

        self.assertGreater(rms(11, 11.9)[0], rms(11, 11.9)[1])
        self.assertLess(rms(14, 14.6)[0], rms(14, 14.6)[1])
        ticks = np.zeros((DURATION * RATE, 2), dtype="f4")
        ticks[::RATE] = 0.1
        copy = ticks.copy()
        cloud_sound(ticks)
        np.testing.assert_array_equal(copy[: 60 * RATE], ticks[: 60 * RATE])
        np.testing.assert_array_equal(copy[72 * RATE :], ticks[72 * RATE :])
        self.assertTrue(0.07 < ticks[66 * RATE, 0] < 0.10)
        self.assertEqual(np.argmax(ticks[65 * RATE + 1 : 67 * RATE, 0]), RATE - 1)


if __name__ == "__main__":
    unittest.main()
