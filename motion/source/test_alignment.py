"""Follow the engine past the B27 scenery changes and through both return curves."""

import json
import unittest
from itertools import pairwise

import numpy as np
from alignment import BRIDGES, CURVES, DECK, LINE, SEA_DECK, TUNNELS, when
from bends import SEAT, SHEDS
from coastal import reach
from engine import STACK, exhaust, vapor
from moonrise import FOCAL
from night import Passage, limits
from rails import DURATION, LEGS, ODOMETER
from ravine import Approach
from snowscape import Field
from snowsheds import portal_frame
from window_seat import ANGLE, FPS, ROOT, VX, VZ


def frames(leg):
    return np.arange(leg.first * FPS, leg.end * FPS) / FPS


class Alignment(unittest.TestCase):
    def test_one_line_across_all_scenery_changes(self):
        self.assertEqual(sum(len(frames(leg)) for leg in LINE), DURATION * FPS)
        for a, b in pairwise(LINE):
            t = b.first
            self.assertEqual(t, a.end)
            for f in range(-2, 3):
                panel = limits(t + f / FPS, TUNNELS)
                self.assertTrue(Passage(a).covered(panel) and Passage(b).covered(panel))
            # The leading cars can be well into the next valley. Compare
            # the whole consist in grid coordinates on either side of a cut.
            s = ODOMETER(t) + np.linspace(-8, a.offsets[0] + 8, 300)
            np.testing.assert_allclose(a.grid(a.line(s)), b.grid(b.line(s)), atol=1e-8)
            np.testing.assert_allclose(
                a.grid(a.path(t)[:2]), b.grid(b.path(t)[:2]), atol=1e-8
            )
            self.assertAlmostEqual(a.sky(t), b.sky(t), places=9)
            self.assertAlmostEqual(a.path(t, 1)[2], b.path(t, 1)[2], places=8)

    def test_camera_and_train_stay_on_their_bogies(self):
        for leg in LINE:
            t = frames(leg)
            s = ODOMETER(t)
            self.assertTrue((np.diff(s) > 0).all())
            np.testing.assert_allclose(
                np.linalg.norm(leg.line(s, 1), axis=1), 1, atol=1e-6
            )
            coach = leg.chord(s, 5.67)
            right = coach[:, 3:1:-1] * [1, -1]
            np.testing.assert_allclose(
                leg.path(t)[:, :2], coach[:, :2] + right * SEAT, atol=1e-7
            )
            heading = np.arctan2(coach[:, 2], coach[:, 3])
            np.testing.assert_allclose(leg.path(t)[:, 2], heading + ANGLE, atol=1e-7)
            spacing = np.linalg.norm(np.diff(leg.stock(t)[:, :, :2], axis=1), axis=2)
            self.assertLess(np.abs(spacing + np.diff(leg.offsets)).max(), 0.1)
            self.assertLess(np.abs(np.degrees(leg.path(t, 1)[:, 2])).max(), 3.85)

    def test_seat_completes_both_bends_and_steers_back(self):
        for leg, next_leg, tunnel, deck in zip(
            CURVES, (LINE[2], LINE[5]), (TUNNELS[2], TUNNELS[5]), (DECK, SEA_DECK)
        ):
            layout = BRIDGES[leg.name]
            self.assertAlmostEqual(ODOMETER(deck), leg.start + leg.span[0])
            self.assertAlmostEqual(ODOMETER(tunnel[0]), leg.mouth)
            # Start and finish when both trucks are off the easements.
            enter, leave = when(layout.first - 5.67), when(layout.last + 5.67)
            self.assertLess(leave, tunnel[0])
            self.assertAlmostEqual(
                np.degrees(leg.sky(leave) - leg.sky(enter)), 102, places=3
            )
            # We see the left turn on both sides of the portal.
            self.assertGreater(np.degrees(leg.sky(leave) - leg.sky(tunnel[0])), 15)
            self.assertGreater(
                np.degrees(next_leg.sky(tunnel[1]) - next_leg.bearing), 8
            )
            # At the moment our seat gets to the crossing the engine is
            # already in the next set. We reach the same centreline later.
            for now in (enter, deck, leave, tunnel[0]):
                later = when(ODOMETER(now) + leg.offsets[0])
                section = next(part for part in LINE if part.first <= later < part.end)
                np.testing.assert_allclose(
                    leg.grid(leg.stock(now)[0, :2]),
                    section.grid(section.chord(ODOMETER(later), 5.83)[:2]),
                    atol=1e-7,
                )

    def test_rejoins_the_survey_and_keeps_the_opening_and_paper_stars(self):
        t = np.arange(90 * FPS) / FPS
        np.testing.assert_allclose(LINE[0].path(t), LEGS[0].path(t), atol=1e-7)
        self.assertAlmostEqual(LINE[3].sky(350), LEGS[3].sky(350), places=4)
        for leg in LINE:
            self.assertLess(abs(np.degrees(leg.sky(leg.at) - leg.bearing)), 0.04)

    def test_skyline_extends_past_the_window_throughout_each_turn(self):
        for leg in LINE:
            t = frames(leg)[::4]
            travel = Passage(leg)
            outside = [not travel.covered(limits(v, TUNNELS)) for v in t]
            x, z, yaw = leg.path(t[outside]).T
            for distance, profile in leg.ridges():
                u = (profile[[0, -1], 0] - 640) / FOCAL
                if leg.panorama:
                    gx, gz = np.sin(u) * distance, np.cos(u) * distance
                else:
                    gx = u * distance - VX * leg.ridge_time
                    gz = np.full_like(u, distance + VZ * leg.ridge_time)
                left, right = np.arctan2(gx[:, None] - x, gz[:, None] - z)
                self.assertGreater(
                    np.degrees(np.minimum(yaw - left, right - yaw)).min(), 32
                )

    def test_engine_visible_until_the_stack_enters_the_tunnel(self):
        for leg in CURVES:
            t = frames(leg)
            q = leg.pose(t)
            x, z = np.moveaxis(leg.stock(t)[:, :, :2], -1, 0)
            x += q[:, 0, None]
            z += q[:, 1, None]
            depth = q[:, 3, None] * x + q[:, 2, None] * z
            right = q[:, 2, None] * x - q[:, 3, None] * z
            screen = np.where(depth > 0, 0.5 + 0.801 * right / depth, -np.inf)
            emitted, heard, _, cutoff = exhaust(leg)
            entry = np.interp(cutoff, heard, emitted)
            visible = np.flatnonzero((screen[:, 0] > 0.066) & (t < entry))
            self.assertGreater(len(visible), 9 * FPS)
            self.assertTrue(np.all(np.diff(visible) == 1))
            self.assertLess(entry - t[visible[-1]], 1 / FPS)
            self.assertGreater(screen[:, 0].max(), 0.25)
            self.assertLess(screen[:, -1].max(), 0)
            self.assertLess(
                screen[(t < leg.entry - 12) | (t > leg.entry + 19)].max(), 0
            )
            self.assertAlmostEqual(
                ODOMETER(entry) + leg.offsets[0] + STACK, leg.mouth, places=3
            )
            self.assertTrue(45 < when(leg.mouth) - entry < 48)
            self.assertTrue(0.6 < cutoff - entry < 0.8)
            steam = vapor(leg, entry + 1)
            age = steam[:, -1]  # The headlamp has a negative age.
            self.assertEqual(steam[(age >= 0) & (age < 1), 4].max(), 0)
            self.assertGreater(steam[steam[:, -1] > 1, 4].max(), 0.05)

    def test_shelters_and_approach_banks(self):
        self.assertTrue(SHEDS[0, 0] < ODOMETER(DECK) < SHEDS[0, 1] < SHEDS[1, 0])
        for leg in CURVES:
            s = np.arange(leg.start + leg.span[0], leg.mouth, 0.5)
            x, _, z = leg.at_rail(s, 0, 6).T
            along, side = leg.ground_coordinates(x, z)
            np.testing.assert_allclose(along, s - leg.start, atol=1)
            np.testing.assert_allclose(side, -6, atol=0.4)

    def test_no_lower_forest_visible_through_the_coastal_arch(self):
        leg = CURVES[1]
        coast = Approach(leg)
        Field(coast, reach)
        coast.woods()
        frame = portal_frame(leg)
        # Project both ends of every twig and trunk onto the front of the
        # arch. A branch far clear of the turning rails can still show up
        # through the mouth, particularly at 7:05 and above the coaches.
        branches = np.vstack(
            [tile.data[:, :6].reshape(-1, 3) for tile in coast.tiles if tile.shape == 0]
        )
        x, y, z = ((branches - frame.origin) @ frame.turn.T).T
        for t in np.arange(421, 439.25, 0.25):
            a, b, c = (leg.site(t, 0) - frame.origin) @ frame.turn.T
            f = -a / (x - a)
            height, side = b + f * (y - b), c + f * (z - c)
            arch = (side / 7.66) ** 2 + (np.maximum(height - 4.825, 0) / 3.544) ** 2
            self.assertFalse(np.any((x > 0) & (height > 0) & (arch < 1)), t)

    def test_route_diagram_tracks_both_ends_in_grid_coordinates(self):
        # The browser interpolates a quarter-second clock and one-metre
        # samples. Fail if either the track or the film timing drifts.
        script = (ROOT / "route/alignment.js").read_text()
        data = json.loads(script.split("const MODEL_TRACK = ")[1].strip().rstrip(";"))
        self.assertEqual((data["angle"], data["seat"], data["fps"]), (ANGLE, SEAT, FPS))
        for leg, key in zip(CURVES, ("trestle", "viaduct")):
            view = data[key]
            t = np.arange(view["first"] * FPS, view["last"] * FPS + 1) / FPS
            clock = view["distance"]
            s = np.interp((t - t[0]) * 4, np.arange(len(clock)), clock)
            np.testing.assert_allclose(leg.start + s, ODOMETER(t), atol=0.001, rtol=0)
            points = np.array(view["points"])
            stations = np.arange(len(points)) + view["start"]
            for index, offset, half in ((0, leg.offsets[0], 5.83), (-1, 0, 5.67)):
                self.assertEqual(view["trucks"][index], [offset, half])
                trucks = s[:, None] + offset + [-half, half]
                pair = np.stack(
                    [np.interp(trucks, stations, a) for a in points.T], axis=2
                )
                body = leg.chord(ODOMETER(t) + offset, half)
                xy = leg.grid(body[:, :2]) - leg.grid(leg.anchor)
                np.testing.assert_allclose(pair.mean(axis=1), xy, atol=0.002, rtol=0)
                angle = np.arctan2(*(pair[:, 1] - pair[:, 0]).T)
                heading = np.arctan2(*(body[:, 2:] @ leg.rotation.T).T)
                self.assertLess(abs(np.degrees(angle - heading)).max(), 0.012)


if __name__ == "__main__":
    unittest.main()
