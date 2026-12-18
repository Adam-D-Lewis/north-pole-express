"""Follow the cast on the glass and the wheels over the last pile at both speeds."""

import unittest
from math import dist

import numpy as np
from alignment import when
from bends import SEAT
from bodo import EASE, FIRST, FPS, KINDLE, LENGTH, QUAY, RADIUS, START, SeaBend
from engine import RADIUS as DRIVER
from engine import exhaust
from last_stop import RATE, chimes
from pip_harbour import HAT, HOME, RELEASE, SCALE, STRIDE, pose
from quayside import LEAD, SILVER, SLEEPER, SPACING, leading_edge, railway
from rails import ODOMETER, Landscape
from silver_curve import CRYSTALS, END, FAR, NEAR, TRACE, Stroke, window
from window_seat import ANGLE


class Crossing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.leg = SeaBend()
        cls.stroke = Stroke(cls.leg)

    def test_shared_bend_to_grid_north(self):
        leg = self.leg
        # Follow the seat on beyond the review cut, up to the last timber.
        t = np.arange(FIRST, round(leg.arrival * FPS) + 1) / FPS
        s = ODOMETER(t)
        self.assertTrue((np.diff(s) > 0).all())
        np.testing.assert_allclose(np.linalg.norm(leg.line(s, 1), axis=1), 1, atol=2e-7)
        curvature = np.linalg.norm(leg.line(s, 2), axis=1)
        # The spline samples the easing ramps every 12.5 cm. Check the
        # constant arc separately from the knots at either end of a ramp.
        arc = (s > leg.start + EASE / 2 + 1) & (s < leg.finish - EASE / 2 - 1)
        np.testing.assert_allclose(curvature[arc], 1 / RADIUS, atol=1e-8)
        self.assertGreater(1 / curvature.max(), RADIUS - 0.02)
        self.assertLess(leg.finish + EASE / 2, leg.edge)
        center = leg.chord(s, 5.67)
        right = center[:, 3:1:-1] * [1, -1]
        np.testing.assert_allclose(
            leg.path(t)[:, :2], center[:, :2] + SEAT * right, atol=1e-8
        )
        np.testing.assert_allclose(
            leg.path(t)[:, 2], np.arctan2(center[:, 2], center[:, 3]) + ANGLE, atol=1e-8
        )
        self.assertAlmostEqual(leg.sky(leg.arrival) - ANGLE, 0.0, places=8)
        stock = leg.stock(t)
        stretch = np.linalg.norm(np.diff(stock[:, :, :2], axis=1), axis=2) + np.diff(
            leg.offsets
        )
        self.assertLess(abs(stretch).max(), 0.1)
        self.assertLess(np.degrees(leg.path(t, 1)[:, 2]).max(), 3.85)
        # The engine centre and our coach centre visit the identical spot.
        front = leg.chord(ODOMETER(leg.seaward) + leg.offsets[0], 5.83)
        passenger = leg.chord(ODOMETER(leg.arrival), 5.67)
        np.testing.assert_allclose(front, passenger, atol=1e-8)
        self.assertAlmostEqual(leg.arrival - leg.seaward, 44.76, delta=0.05)

    def test_pier_is_visible_before_the_wheels_arrive(self):
        leg = self.leg
        # The tip of the snowplough is at x=9.386 in engine.engine().
        plough = when(leg.start + QUAY - leg.offsets[0] - 9.386) - START
        self.assertTrue(KINDLE < plough < KINDLE + 0.25)
        x, y = self.stroke.point(KINDLE)
        self.assertTrue(115 < x < 220 and 307 < y < 322)
        np.testing.assert_allclose(
            [x, y], leg.project(leg.at_rail(leg.edge), START + KINDLE) * [1280, 720]
        )
        # At maximum reveal the front is unsupported and three lit coaches
        # have cleared the curtain. The seat is still entering the bend.
        t = START + 19
        self.assertGreater(ODOMETER(t) + leg.offsets[0] - leg.edge, 40)
        self.assertGreater(leg.edge - ODOMETER(t), 220)
        self.assertGreater(window(leg, t, 4)[0], 180)
        self.assertLess(leg.path(t)[2], 0.2)

    def test_seed_lands_on_the_reflected_windows(self):
        stroke = self.stroke
        for x, y in stroke.glints:
            if x > 90:
                self.assertLess(abs(stroke.y(x) - y), 19)
        sweep = np.array([stroke.melt(t) for t in np.arange(11, 19, 1 / FPS)])
        self.assertTrue((np.diff(sweep) > 0).all())
        self.assertLess(sweep[0], 75)
        self.assertGreater(sweep[-1], 520)
        for t in (12, 13, 14, 15):
            self.assertAlmostEqual(
                stroke.melt(t), window(self.leg, START + t, 2, 7.295)[0]
            )
        for t in np.arange(TRACE, END, 1 / FPS):
            x, y = stroke.point(t)
            self.assertAlmostEqual(y, stroke.y(x))

    def test_mitten_release_and_flight(self):
        self.assertFalse(HAT.keywords["bobble"])
        for t in np.arange(6, RELEASE, 1 / FPS):
            self.assertLess(dist(self.stroke.point(t), pose(t)["seed"]), 1e-6)
        for t in (RELEASE, TRACE, END):
            point = self.stroke.point(t)
            h = 0.001
            a = (point - self.stroke.point(t - h)) / h
            b = (self.stroke.point(t + h) - point) / h
            self.assertLess(dist(a, b), 4.5, t)
        self.assertLess(
            self.stroke.point(RELEASE + 0.03)[0], self.stroke.point(RELEASE)[0]
        )
        flight = np.array(
            [self.stroke.point(t) for t in np.arange(RELEASE, KINDLE, 1 / FPS)]
        )
        self.assertGreater(flight[:, 0].min(), 84)
        self.assertLess(np.linalg.norm(np.diff(flight, axis=0), axis=1).max(), 9)

    def test_one_boot_down_during_the_sidestep(self):
        for t in np.arange(8.6, 10.2, 1 / 96):
            q = pose(t)
            planted = 0
            for side, (dx, dy, angle) in q["boots"].items():
                self.assertLessEqual(dy, 1e-7, t)
                if abs(dy) < 1e-7:
                    planted += 1
                    # Remove the offset of this boot on the model sheet.
                    x = q["center"] - SCALE * dx
                    left_of_step = t < (9.1 if side < 0 else 9.69)
                    self.assertAlmostEqual(x, HOME if left_of_step else HOME + STRIDE)
                    self.assertAlmostEqual(angle, 0)
            self.assertGreaterEqual(planted, 1, t)
            self.assertAlmostEqual(dist(q["shoulder"], q["elbow"]), 87)
            self.assertAlmostEqual(dist(q["elbow"], q["wrist"]), 93)

    def test_sound_follows_the_seed(self):
        stem = chimes(self.leg)
        self.assertEqual(stem.shape, (RATE * LENGTH, 2))
        self.assertEqual(RATE // FPS, 1000)
        self.assertTrue(np.isfinite(stem).all())
        self.assertLess(abs(stem).max(), 0.05)
        for t, hz in [(RELEASE, 1318.51), (KINDLE, 659.26)]:
            start = round(t * FPS) * 1000
            wave = stem[start : start + RATE // 5]
            peak = np.argmax(abs(np.fft.rfft(wave[:, 0]))) * 5
            self.assertAlmostEqual(peak, hz, delta=5)
            self.assertGreater(wave[:, 0].std(), wave[:, 1].std())
        self.assertEqual(abs(stem[-RATE:]).max(), 0)


class Starlight(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.leg = SeaBend("B29")
        cls.stroke = Stroke(cls.leg)

    def test_snowflake_leaves_the_glass_and_recedes_to_the_pier(self):
        stroke = self.stroke
        flight = stroke.flight
        frames = np.arange(round(END * FPS), round(KINDLE * FPS) + 1)
        points, sizes = zip(*(flight.project(n / FPS) for n in frames))
        # The last stroke of the drawing and the flight share a tangent.
        np.testing.assert_allclose(points[0], [NEAR, stroke.y(NEAR)])
        h = 0.001
        before = (stroke.point(END) - stroke.point(END - h)) / h
        after = (stroke.point(END + h) - stroke.point(END)) / h
        self.assertLess(dist(before, after), 2.0)
        self.assertLess(np.linalg.norm(np.diff(points, axis=0), axis=1).max(), 11)
        self.assertAlmostEqual(sizes[0], 1.0)
        self.assertLess(np.max(np.diff(sizes)), 0)
        self.assertLess(sizes[-1], 0.006)
        pier = self.leg.at_rail(self.leg.edge)
        np.testing.assert_allclose(flight.path(KINDLE), pier)
        np.testing.assert_allclose(points[-1], stroke.strike)
        # The catch of light must follow the moving view of the timber.
        t = KINDLE + 0.1
        np.testing.assert_allclose(
            stroke.point(t), self.leg.project(pier, START + t) * [1280, 720]
        )

    def test_the_pier_only_lights_up_when_the_point_arrives(self):
        def patch(t, point):
            alpha = self.stroke.light(t).data[..., 3]
            scale = alpha.shape[1] / CRYSTALS[2]
            x, y = np.rint((point - CRYSTALS[:2]) * scale).astype(int)
            r = round(9 * scale)
            return alpha[y - r : y + r, x - r : x + r]

        # No separate flash waiting for the flake at its destination.
        approach = KINDLE - 0.25
        self.assertFalse(patch(approach, self.stroke.strike).any())
        for t in (approach, KINDLE - 1 / FPS, KINDLE):
            dot = patch(t, self.stroke.point(t))
            self.assertGreater(dot.max(), 195)
            self.assertLess(np.mean(dot > 100), 0.08)
        self.assertFalse(patch(KINDLE + 0.25, self.stroke.strike).any())

    def test_the_passenger_and_the_drivers_accelerate_together(self):
        leg = self.leg
        t = np.arange(START, START + LENGTH, 1 / FPS)
        s = leg.odometer(t)
        v = leg.odometer(t, 1)
        np.testing.assert_allclose(v[: 7 * FPS], ODOMETER(t[: 7 * FPS], 1), atol=0.002)
        self.assertTrue(1.42 < v[-1] / v[7 * FPS] < 1.5)
        self.assertLess(np.max(abs(leg.odometer(t, 2))), 0.8)
        np.testing.assert_allclose(
            leg.stock(t)[:, 0], leg.chord(s + leg.offsets[0], 5.83)
        )
        centre = leg.chord(s, 5.67)
        right = centre[:, 3:1:-1] * [1, -1]
        np.testing.assert_allclose(
            leg.path(t)[:, :2], centre[:, :2] + SEAT * right, atol=1e-8
        )
        emitted, heard, turns, _ = exhaust(leg, cutoff=leg.end + 3.0)
        self.assertTrue((heard > emitted).all())
        np.testing.assert_allclose(turns * (2 * np.pi * DRIVER), leg.odometer(emitted))
        self.assertAlmostEqual(leg.arrival - leg.seaward, 31.50, delta=0.05)
        np.testing.assert_allclose(
            leg.stock(leg.seaward)[0],
            leg.chord(leg.odometer(leg.arrival), 5.67),
            atol=1e-8,
        )

    def test_sparks_reach_both_rails_before_the_plough(self):
        leg = self.leg
        self.assertEqual(leading_edge(leg, START + KINDLE), 0)
        sea = Landscape(leg)
        railway(sea)
        mesh = next(tile.data for tile in sea.tiles if tile.shape == 2)
        heads = mesh[mesh[:, 6] == SILVER, :3]
        axis = leg.line(leg.edge, 1)
        local = heads - leg.at_rail(leg.edge)
        across = local[:, [0, 2]] @ (axis[::-1] * [1, -1])
        # Two 23 cm heads line up with the existing rails on the pier.
        self.assertEqual(
            set(np.round(across.astype(float), 3)), {-0.835, 0.835, -1.065, 1.065}
        )
        self.assertAlmostEqual(local[:, 1].max(), 0, places=5)
        self.assertGreater((local[:, [0, 2]] @ axis).max(), leading_edge(leg, leg.end))
        ties = np.unique(mesh[mesh[:, 6] == SLEEPER, 7])
        np.testing.assert_allclose(np.diff(ties), SPACING, atol=2e-5)
        front = leg.offsets[0] + 9.386
        for tie in ties:
            at = when(leg.edge + float(tie) - front, leg.odometer)
            if at > leg.end:
                break
            gap = leading_edge(leg, at) - tie
            # Finish growing before the plough passes, including the
            # first tie. From 13 m onwards allow for the full roll-in.
            self.assertGreater(gap, min(6.4, 0.74 + tie))
            if tie >= 13:
                self.assertGreater(gap, 57)
        self.assertAlmostEqual(
            leading_edge(leg, leg.end) + leg.edge, leg.odometer(leg.end) + front + LEAD
        )

    def test_cast_keeps_its_timing_while_the_glints_come_sooner(self):
        old = Stroke(SeaBend())
        np.testing.assert_allclose(self.stroke.point(RELEASE), old.point(RELEASE))
        np.testing.assert_allclose(self.stroke.strike, old.strike)
        np.testing.assert_allclose(self.stroke.glints, old.glints)
        near, far = [
            dist(self.stroke.rail_point(x, -1), self.stroke.rail_point(x, 1))
            for x in (NEAR, FAR)
        ]
        self.assertGreater(near, far * 2)
        self.assertGreater(far, 10)
        for t in (12, 13):
            self.assertAlmostEqual(
                self.stroke.melt(t), window(self.leg, START + t, 2, 7.295)[0]
            )
        sweep = [self.stroke.melt(t) for t in np.arange(11, 17, 1 / FPS)]
        self.assertGreater(min(np.diff(sweep)), 0)
        self.assertGreater(sweep[-1], FAR + 50)
        self.assertLess(old.melt(17), FAR)
