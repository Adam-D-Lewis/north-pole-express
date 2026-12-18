"""Offline checks on the checked-in route and the guide it follows."""

import base64
import json
import unittest

import numpy as np
from survey import ANGLE, HERE, ROOT, chainage, schedule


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
            self.assertTrue(b <= 3390 or a >= 3990, "B25 runs between Pip's visits")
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

    def test_first_visit_looks_out_the_right_window_at_the_taps(self):
        start, end, place, _ = self.study["visits"][0]
        self.assertEqual((start, end, place), (47, 73, "Mo i Rana"))
        ridge = json.loads((ROOT / "motion/source/sets/rana.json").read_text())
        # Match the first moving leg of the railway clock. The location in
        # the film lies between two points of the 50 m map.
        r = self.rail
        km = np.interp(start, [14, 295], [r["start"], 512.65])
        self.assertAlmostEqual(ridge["reference"], km, places=3)
        points = np.asarray([p[:2] for p in r["points"]])
        grid = r["start"] + r["step"] * np.arange(len(points))

        def at(k):
            return np.array([np.interp(k, grid, a) for a in points.T])

        np.testing.assert_allclose(at(km), ridge["origin"], rtol=0, atol=1)
        look = np.arctan2(*(at(km + 0.1) - at(km - 0.1))) + ANGLE
        self.assertAlmostEqual(np.rad2deg(look), ridge["grid_bearing"], delta=0.4)
        a, b, step = ridge["samples"]
        self.assertEqual(len(ridge["layers"]), 5)
        for layer in ridge["layers"]:
            self.assertEqual(len(layer["crest"]), (b - a) // step + 1)
            self.assertTrue(np.isfinite(layer["crest"]).all())

    def test_third_visit_starts_at_the_real_terminus(self):
        start, end, name, _ = self.study["visits"][2]
        self.assertEqual((start, end, name), (4478, 4502, "Bodø"))
        ridge = json.loads((ROOT / "motion/source/sets/bodo.json").read_text())
        self.assertEqual(ridge["reference"], self.rail["end"])
        np.testing.assert_allclose(
            self.rail["points"][-1][:2], ridge["origin"], atol=0.51
        )
        a, b, step = ridge["samples"]
        self.assertEqual(len(ridge["layers"]), 5)
        for layer in ridge["layers"]:
            self.assertEqual(len(layer["crest"]), (b - a) // step + 1)
            self.assertTrue(np.isfinite(layer["crest"]).all())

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

    def test_b26_horseshoe_and_incoming_view_share_an_origin(self):
        sets = ROOT / "motion/source/sets"
        original = json.loads((sets / "nordland.json").read_text())["fauske"]
        sweep = json.loads((sets / "horseshoe.json").read_text())
        for key in ("origin", "reference", "grid_bearing", "source"):
            self.assertEqual(sweep[key], original[key])
        # The cylindrical camera turns from -28 to +91 degrees. Allow the
        # whole window, including the right jamb, at either end of the turn.
        start, end, step = sweep["samples"]
        x = np.arange(start, end + 1, step)
        angle = np.rad2deg((x - 640) / (0.801 * 1280))
        self.assertLess(angle[0], -28 - 32)
        self.assertGreater(angle[-1], 91 + 32)
        self.assertEqual(len(sweep["layers"]), 5)
        for model, ref in zip(sweep["layers"], original["layers"]):
            self.assertEqual(model["range"], ref["range"])
            self.assertEqual(len(model["crest"]), len(x))
            self.assertTrue(np.isfinite(model["crest"]).all())
            # On the centreline the flat and cylindrical rays coincide.
            mid = (640 - original["samples"][0]) // original["samples"][2]
            self.assertAlmostEqual(
                model["crest"][(640 - start) // step], ref["crest"][mid], delta=0.15
            )

    def test_b27_coast_and_return_face_the_surveyed_landscape(self):
        profiles = json.loads((ROOT / "motion/source/sets/crossing.json").read_text())
        r = self.rail
        points = np.asarray([row[:2] for row in r["points"]])
        km = r["start"] + np.arange(len(points)) * r["step"]
        for name, second in (("sound", 429), ("valley", 490)):
            view = profiles[name]
            self.assertEqual(view["at"], second)
            k = chainage(second)
            self.assertEqual(k, view["reference"])
            # Match the survey's 200 m baseline using the coarser offline map.
            a, eye, b = np.array(
                [np.interp([k - 0.1, k, k + 0.1], km, col) for col in points.T]
            ).T
            self.assertLess(np.linalg.norm(view["origin"] - eye), 1.0)
            bearing = np.rad2deg(np.arctan2(*(b - a)) + ANGLE)
            self.assertAlmostEqual(bearing, view["grid_bearing"], delta=0.5)
            start, end, step = view["samples"]
            self.assertEqual(len(view["layers"]), 5)
            for layer in view["layers"]:
                self.assertEqual(len(layer["crest"]), 1 + (end - start) // step)
                self.assertTrue(np.isfinite(layer["crest"]).all())

    def test_b25_viewpoints_follow_the_railway_clock(self):
        profiles = json.loads((ROOT / "motion/source/sets/nordland.json").read_text())
        r = self.rail
        points = np.asarray([row[:2] for row in r["points"]])
        km = r["start"] + np.arange(len(points)) * r["step"]
        clock = [(90, 670.164), (150, 674.23), (375, 685.5), (600, 704.0)]
        self.assertEqual(len(profiles), 6)
        for name, data in profiles.items():
            with self.subTest(name=name):
                k = np.interp(data["at"], *zip(*clock))
                self.assertAlmostEqual(k, data["reference"], delta=0.000051)
                # Compare the source alignment with the coarser offline trace.
                xy = [np.interp(k, km, col) for col in points.T]
                self.assertLess(np.linalg.norm(data["origin"] - np.asarray(xy)), 1.5)
                index = np.searchsorted(km, k)
                along = points[index] - points[index - 1]
                right = np.arctan2(*along) + ANGLE
                self.assertGreater(
                    np.cos(np.deg2rad(data["grid_bearing"]) - right), 0.99
                )
                start, end, step = data["samples"]
                self.assertEqual(len(data["layers"]), 5)
                for layer in data["layers"]:
                    self.assertEqual(len(layer["crest"]), 1 + (end - start) // step)
                    self.assertTrue(np.isfinite(layer["crest"]).all())
                    near, far = layer["range"]
                    self.assertTrue(near <= layer["distance"] < far)


if __name__ == "__main__":
    unittest.main()
