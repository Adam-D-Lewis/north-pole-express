"""Check the actual trees and snow triangles on the ten-minute railway."""

import unittest
from unittest.mock import patch

import numpy as np
import snowscape
from alignment import LINE
from miniatures import CREAM, PINE, POWDER, ROCK, WATER, WOOD, Model, Set
from route_sets import scenery
from snowscape import snow_under


def roots(tiles):
    # Spruces, firs and birches start with the base of the trunk. Read the
    # finished rods so that we include the lean and the nursery transforms.
    for tile in tiles:
        if tile.shape != 0:
            continue
        materials = tile.data[:, 8]
        evergreen = materials[0] == WOOD and PINE in materials
        birch = materials[0] == CREAM and WOOD in materials
        if evergreen or birch:
            yield tile.data[0, :3]


def loose_stones(tiles):
    """Find stones with daylight under them, including in a pile."""
    groups = [
        tile.data[tile.data[:, 8] == ROCK, :6].astype(float)
        for tile in tiles
        if tile.shape == 1 and tile.data[0, 8] == ROCK
    ]
    if not groups:
        return
    # The stream bed is hidden. Its boulders only need to break the waterline.
    floor = snow_under(tiles, np.vstack(groups)[:, :3])
    heights = iter(np.maximum(floor, WATER))
    for group in groups:
        centres, radii = np.hsplit(group, 2)
        supported = centres[:, 1] - radii[:, 1] <= np.fromiter(
            heights, float, len(group)
        )
        # Test the final ellipsoids in all three dimensions. A gap underneath
        # is fine if the pebble rests against a stone in the same pile.
        while not supported.all():
            offset = centres[:, None] - centres[supported]
            reach = radii[:, None] + radii[supported]
            touching = np.any(np.linalg.norm(offset / reach, axis=2) <= 1, axis=1)
            if not np.any(touching & ~supported):
                break
            supported |= touching
        yield from centres[~supported]


class Woodland(unittest.TestCase):
    def test_loose_stones_take_their_snow_with_them(self):
        world = Set()
        world.landscape(lambda x, z: -x, -1, 1, 16)
        pile = Model((0, 0, 11))
        # The middle pebble touches the central boulder. The outer one
        # would hover over the slope if it shared the boulder's height.
        for x, r in [(0, 0.5), (0.54, 0.2), (1.11, 0.2)]:
            pile.ball((x, -0.1, 0), r, ROCK)
            pile.ball((x, 0.42 * r, 0), r, POWDER)
        world.add(pile)
        tile = world.tiles[-1]
        before = tile.data.copy()
        np.testing.assert_allclose(list(loose_stones(world.tiles)), [before[4, :3]])
        snowscape.settle_stones(world, [tile])
        self.assertEqual(list(loose_stones(world.tiles)), [])
        np.testing.assert_array_equal(tile.data[:4], before[:4])
        self.assertAlmostEqual(tile.data[4, 1], -1.11, places=5)
        np.testing.assert_allclose(tile.data[4:, 1] - before[4:, 1], -1.01)

    def test_trees_path_lamps_and_stones_are_supported(self):
        # Using the planting function again would miss trees left behind
        # by a recut shore (1:09) or planted beyond the edge of a set.
        for leg in LINE:
            with self.subTest(scene=leg.name):
                # Only the freestanding posts. Other lamps are deliberately
                # supported by the deck of a bridge or a pier over the water.
                with patch.object(snowscape, "lamp", wraps=snowscape.lamp) as lamp:
                    world, _ = scenery(leg, "B27")
                bases = np.array(list(roots(world.tiles)), dtype=float)
                self.assertGreater(len(bases), 0)
                surface = snow_under(world.tiles, bases)
                bad = ~((surface > WATER) & (bases[:, 1] <= surface))
                self.assertFalse(bad.any(), np.column_stack((bases, surface))[bad][:8])
                if lamp.called:
                    posts = np.array(
                        [call.args[0].origin for call in lamp.call_args_list]
                    )
                    height = snow_under(world.tiles, posts)
                    self.assertTrue(np.all(height > WATER), posts[height <= WATER])
                    np.testing.assert_allclose(posts[:, 1], height, atol=0.1)
                self.assertEqual(list(loose_stones(world.tiles)), [])
                del world


if __name__ == "__main__":
    unittest.main()
