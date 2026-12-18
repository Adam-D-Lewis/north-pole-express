"""The short film. Exercise the seat, star, latch, soles and returned tuft."""

import unittest
from math import dist

import homecoming as frost
import night
import numpy as np
import polar_track as track
import post_round as post
import reunion as platform
import short_route as film
import short_sound as sound
import souvenir
from arrival_sound import harness
from short_film import CUTS, EXPOSURES, check_wool
from short_pass import lanterns, mast
from short_route import FPS, frame


class ShortFilm(unittest.TestCase):
    def test_lost_material_is_distinct_from_transparent_sky_and_dark_felt(self):
        cast = np.zeros((96, 96, 4), dtype="f2")
        cast[4:92, 8:88] = (0.002, 0.004, 0.009, 1.0)
        check_wool(cast, "lit")
        cast[12:76, 12:76, :3] = 0
        with self.assertRaisesRegex(ValueError, "Unlit material"):
            check_wool(cast, "unlit")

    def test_every_exposure_has_a_place_on_the_clock(self):
        n = 0
        for key, (a, b) in CUTS.items():
            self.assertEqual(frame(a), n, key)
            self.assertGreater(b, a)
            n += len(film.frames(a, b))
        self.assertEqual(n, 17280)
        self.assertEqual(n * 1000, sound.sample(film.END))
        self.assertEqual(EXPOSURES["yard"][1:], (track.FIRST, track.STILL + 1))
        self.assertEqual(
            EXPOSURES["elves"][1:],
            (frame(post.INTERVALS[0][0]), frame(post.INTERVALS[-1][1])),
        )
        self.assertEqual(EXPOSURES["cast"][1:], (platform.ENTRANCE, platform.LAST))
        self.assertEqual(
            EXPOSURES["ticket"][1:], (frame(souvenir.FIRST), frame(track.END))
        )
        self.assertLess(frame(souvenir.CLEAR), platform.LAST)
        self.assertGreater(souvenir.FADE - souvenir.CLEAR, 3)

    def test_the_mast_and_the_star_coincide_as_the_window_clears(self):
        t = film.EXIT
        mesh = lanterns(t, 338)
        self.assertEqual(len(mesh), 7 * 96)
        x, y, z = mesh[:96, :3].T
        point = (
            640 + night.FOCAL * np.mean(x / z),
            night.HORIZON - night.FOCAL * np.mean(y / z),
        )
        self.assertLess(dist(point, mast(t)), 0.05)
        self.assertEqual(len(lanterns(t + 0.51, 338.44)), 6 * 96)

    def test_braking_and_forward_wheel_sound(self):
        t = np.arange(0, 40, 1 / FPS)
        speed = track.pace(t)
        self.assertLessEqual(np.diff(speed).max(), 1.0e-10)
        self.assertGreater(speed[0], 0)
        self.assertEqual(speed[track.STILL], 0)
        self.assertTrue(np.all(track.remaining(t[track.STILL :]) == 0))
        np.testing.assert_allclose(
            -FPS * np.diff(track.remaining(t)),
            (speed[:-1] + speed[1:]) * 0.5,
            atol=0.0001,
        )
        original = sound.PASSAGE
        position = sound.approach(t)
        self.assertGreaterEqual(np.diff(position).min(), -1e-9)
        self.assertAlmostEqual(position[track.STILL], position[-1], places=7)
        # Match the original flight to within a small fraction of a sample.
        early = t < 1.6
        expected = original["path"](
            2, sound.PIER + sound.CROSSING + t[early], original["ASCENT_RATES"]
        )
        np.testing.assert_allclose(position[early], expected, atol=1.0e-9, rtol=0.0)

    def test_hinge_bounces_decay_and_land_on_the_three_brass_taps(self):
        hit = track.last_joint()
        curve = track.latch(90 * FPS)
        times = np.arange(track.STILL + 1) / FPS
        arcs = np.array([curve[track.index(n)] for n in range(len(times))])
        self.assertTrue(np.all(arcs[times < hit.at - 0.01] == 0))
        self.assertTrue(np.all(arcs[times > hit.latch[-1] + 0.01] == 0))
        last = hit.at
        height = 1.0
        for end in hit.latch:
            section = (times >= last) & (times < end)
            top = arcs[section].max()
            self.assertGreater(top, 0.02)
            self.assertLess(top, height)
            self.assertLess(
                end - times[section][arcs[section].max(axis=1).argmax()], 0.045
            )
            height = top
            last = end

    def test_parcel_carrier_keeps_each_sole_on_the_same_patch_of_snow(self):
        for side, phase in ((-1, 0.5), (1, 0)):
            for step in range(-1, 3):
                first = post.BEAT + post.STRIDE * (step + phase)
                points = []
                for t in np.linspace(
                    first + 0.001, first + post.STRIDE * post.STANCE - 0.001, 12
                ):
                    shoe, roll = post.boot(1, t, side)
                    p = post.location(1, t) + platform.turn(z=post.yaw(1)) @ shoe
                    points.append(p)
                    self.assertAlmostEqual(p[2], post.BASE)
                    self.assertAlmostEqual(roll, 0)
                np.testing.assert_allclose(np.diff(points, axis=0), 0, atol=1.0e-9)

    def test_one_camera_from_the_antler_to_the_frost(self):
        stopped = track.cameras(np.zeros((4320, 5)))[track.STILL]
        for n in range(track.STILL, frame(platform.FROST) + 1):
            t = n / FPS
            deer = platform.calf(t)
            self.assertAlmostEqual(dist(deer.shoulder, deer.head), 0.667)
            yarn = platform.wool(t)
            physical = platform.turn(z=platform.ANGLE) @ yarn + platform.vector(
                z=platform.RISE
            )
            np.testing.assert_allclose(
                track.project(physical, stopped), platform.pane(yarn), atol=0.001
            )
            if t <= platform.LIFT:
                np.testing.assert_allclose(deer.at(platform.TINE), yarn)
            if t >= platform.LIFT:
                arm = platform.santa(t).arms[-1]
                np.testing.assert_allclose(
                    arm.hand + arm.rotation @ platform.GRIP, yarn, atol=1.0e-10
                )
                self.assertAlmostEqual(dist(arm.wrist, arm.elbow), 0.432)
                self.assertAlmostEqual(dist(arm.shoulder, arm.elbow), 0.432)
            if t >= platform.PRESS:
                np.testing.assert_allclose(platform.pane(yarn), platform.PASS)
        self.assertEqual(tuple(frost.yarn(platform.FROST)[0]), platform.PASS)

    def test_the_wool_never_leaves_a_gap_on_the_glass(self):
        last = platform.PASS
        for n in range(frame(platform.FROST), platform.LAST):
            t = n / FPS
            point, _ = frost.yarn(t)
            p = frost.pose(t)
            if t <= platform.TAKE:
                np.testing.assert_allclose(point, platform.PASS)
            if platform.TAKE <= t <= platform.TOSS:
                pad = frost.window(frost.plus(p["wrist"], (60, -32)))
                self.assertLess(dist(pad, point), 0.001)
            if t >= platform.CROWN:
                self.assertLess(dist(frost.window(frost.cap_point(p)), point), 0.001)
            if t < 56.368 or t > 56.873:
                self.assertTrue(all(boot == (0, 0, 0) for boot in p["boots"].values()))
            self.assertLess(dist(last, point), 10, t)
            last = point
        for at in (platform.TOSS, platform.CROWN):
            self.assertLess(
                dist(frost.yarn(at - 1e-7)[0], frost.yarn(at + 1e-7)[0]), 0.001
            )

    def test_bell_follows_the_head_and_does_not_chime_at_rest(self):
        hits = list(harness())
        self.assertGreater(len(hits), 5)
        for at, pan, gain in hits:
            self.assertTrue(-0.7 < pan < 0 and 0 < gain <= 1)
            peak = at - 0.013
            self.assertGreaterEqual(abs(platform.calf(peak).bell), 0.498)
            self.assertFalse(36.5 < at < 47 or 50.4 < at < 64)
            for step in (-1, 1):
                self.assertLessEqual(
                    abs(platform.calf(peak + step / FPS).bell),
                    abs(platform.calf(peak).bell),
                )


if __name__ == "__main__":
    unittest.main()
