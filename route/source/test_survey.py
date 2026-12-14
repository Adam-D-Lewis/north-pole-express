"""Offline checks on the checked-in route and the guide it follows."""

import base64
import json
import unittest

import numpy as np
from survey import ANGLE, HERE, ROOT, schedule


class Route(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        script = (ROOT / "route/survey.js").read_text()
        cls.study = json.loads(
            script.split("const SURVEY = ", 1)[1].strip().removesuffix(";")
        )
        cls.rail = cls.study["rail"]

    def test_guide_matches_both_clocks(self):
        for key, rows in schedule().items():
            self.assertEqual(
                rows, self.study[key], "Regenerate survey.js from the guide"
            )
        starts = [c[0] for c in self.study["chapters"]]
        self.assertEqual(starts, sorted(set(starts)))
        self.assertEqual(starts[0], 0)
        visits = self.study["visits"]
        last = 0
        for a, b, _, _ in visits:
            self.assertGreater(a, last)
            self.assertGreater(b, a)
            self.assertTrue(b <= 3390 or a >= 3480, "Keep the landing quiet")
            last = b
        self.assertLess(last, 174 * 60)

    def test_railway_profile_and_tunnels(self):
        r = self.rail
        self.assertEqual(r["stations"][0], [r["start"], "Mo i Rana"])
        self.assertEqual(r["stations"][-1], [r["end"], "Bodø"])
        self.assertEqual(
            len(r["points"]), int(np.ceil((r["end"] - r["start"]) / r["step"])) + 1
        )
        for i, (_, _, height) in enumerate(r["points"]):
            k = min(r["end"], r["start"] + i * r["step"])
            self.assertEqual(
                height is None, any(a <= k <= b for a, b in r["covered"]), (i, k)
            )
        self.assertAlmostEqual(
            max(h for _, _, h in r["points"] if h is not None), 680, delta=8
        )
        self.assertTrue(579 < r["peak"] < 602)
        grid = self.study["relief"]
        self.assertEqual(len(base64.b64decode(grid["cells"])), grid["w"] * grid["h"])

    def test_right_window_position_agrees_with_the_film(self):
        ridge = json.loads((ROOT / "motion/source/sets/nervatnet.json").read_text())
        r = self.rail
        i = round((HERE - r["start"]) / r["step"])
        self.assertAlmostEqual(ridge["reference"], r["start"] + r["step"] * i)
        self.assertIsNotNone(r["points"][i][2])
        np.testing.assert_allclose(r["points"][i][:2], ridge["origin"], atol=0.51)
        delta = np.diff(np.array([r["points"][j][:2] for j in (i - 2, i + 2)]), axis=0)[
            0
        ]
        bearing = np.rad2deg(np.arctan2(*delta) + ANGLE) % 360
        self.assertAlmostEqual(ridge["grid_bearing"], bearing, delta=0.4)
        self.assertTrue(r["covered"] and r["raised"])


if __name__ == "__main__":
    unittest.main()
