"""Mechanical and sync checks for the seated B22 camera. No Blender required."""

import unittest
from itertools import pairwise
from runpy import run_path

import numpy as np
from cabin import camera
from suspension import RATE, catch, poses_and_keys, responses
from window_seat import FPS, ROOT, SHUTTER

MIX = run_path(str(ROOT / "sound/source/quiet.py"))
Joint = MIX["Joint"]


class CabinMotion(unittest.TestCase):
    def setUp(self):
        self.audio = np.zeros((4 * 48000, 2))
        self.taps = tuple(1.0 + delay for delay, _ in MIX["LATCH"])
        self.joint = Joint(1.0, 0.54, 0.038, self.taps)

    def test_still_between_impulses_without_a_free_running_loop(self):
        t, eye, cloth = responses(self.audio, [])
        self.assertEqual(len(t), 4 * RATE)
        self.assertEqual(RATE % FPS, 0)
        self.assertFalse(eye.any())
        self.assertFalse(cloth.any())

    def test_cap_leads_the_fringe_and_all_parts_settle(self):
        t, eye, cloth = responses(self.audio, [self.joint])
        for panel in np.moveaxis(cloth, 1, 0):
            cord, _, tail, _, hem, _, _ = panel.T
            self.assertLess(t[cord.argmax()], t[tail.argmax()])
            self.assertGreater(t[hem.argmax()], t[cord.argmax()])
            for motion in (cord, tail, hem, eye[:, 0], eye[:, 3]):
                self.assertLess(motion.min(), 0)
                self.assertGreater(motion.max(), 0)
                self.assertLess(
                    abs(motion[-RATE // 2 :]).max(), 0.05 * abs(motion).max()
                )
        self.assertFalse(np.array_equal(cloth[:, 0], cloth[:, 1]))

    def test_locked_on_ordinary_joints_and_returns_at_each_tap(self):
        silent = Joint(0.6, -0.6, 0.024, ())
        times = np.arange(4 * RATE) / RATE
        self.assertFalse(catch(times, [silent]).any())
        stops = np.array([self.joint.at, *self.taps])
        np.testing.assert_allclose(catch(stops, [self.joint]), 0)
        peaks = catch((stops[:-1] + stops[1:]) / 2, [self.joint])
        self.assertTrue(np.all(np.diff(peaks) < 0))
        samples = times[:, None] + SHUTTER * (np.arange(5) - 2) / 5
        active = times[catch(samples, [self.joint]).max(axis=1) > 0]
        self.assertGreaterEqual(active.min(), self.joint.at - SHUTTER / 2)
        self.assertLessEqual(active.max(), self.taps[-1] + SHUTTER / 2)

    def test_cabin_camera_is_rigid_and_keeps_depth(self):
        # A vertical translation subtends ten times the angle at a tenth
        # of the distance. Rotation preserves the angular spacing of stars.
        pose = camera(0.002, 0.00065, -0.0002)
        np.testing.assert_allclose(pose[:3, :3].T @ pose[:3, :3], np.eye(3), atol=1e-6)
        np.testing.assert_allclose(pose @ [0, 0.002, 0, 1], [0, 0, 0, 1], atol=1e-8)
        near, far = [camera(0.002, 0, 0) @ [0, 0, z, 1] for z in (20, 200)]
        self.assertAlmostEqual((near[1] / near[2]) / (far[1] / far[2]), 10.0)

    def test_slow_exposures_only_share_subpixel_travel(self):
        _, _, cloth = responses(self.audio, [self.joint])
        sample = cloth[:: RATE // FPS]
        poses, keys = poses_and_keys(sample, 1920)
        np.testing.assert_array_equal(poses, sample[keys])
        self.assertEqual((keys[0], keys[-1]), (0, len(sample) - 1))
        self.assertTrue(np.all(np.diff(keys) > 0))
        self.assertLess(len(keys), len(sample))
        tips = (76 * sample[:, :, 0] + 109 * sample[:, :, 2]) * 1920 / 1672
        for first, last in pairwise(keys):
            if last == first + 1:
                continue
            span = tips[first : last + 1]
            self.assertLessEqual(np.ptp(span, axis=0).max(), 0.47)
            linear = np.linspace(span[0], span[-1], len(span))
            self.assertLessEqual(abs(span - linear).max(), 0.036)


if __name__ == "__main__":
    unittest.main()
