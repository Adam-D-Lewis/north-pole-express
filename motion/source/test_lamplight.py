"""Continuity checks for the window plate, miniature village and Mo i Rana sky."""

import unittest

import av
import moderngl as gl
import numpy as np
from harbour import belfry
from joinery import COPPER, VERDIGRIS
from journey import program_source, texture
from miniatures import GOLD, WATER, Set, project
from moonrise import FOCAL, KEY, MOON, RIDGES, ridge, tree_line
from window_seat import QUAD, ROOT, VIEWS
from winter_line import SECONDS, planted


class WindowPlate(unittest.TestCase):
    def sample(self, edition, origin, width, height):
        """Read the production mask over clean snow in plate coordinates."""
        try:
            ctx = gl.create_standalone_context(
                require=430, backend="egl", libegl="libEGL.so.1", libgl="libGL.so.1"
            )
        except Exception as error:
            # glcontext reports a missing EGL driver as a plain Exception.
            if "egl" not in str(error).lower() and not isinstance(
                error, (OSError, gl.Error)
            ):
                raise
            self.skipTest(f"The window check needs an EGL context. {error}")
        self.addCleanup(ctx.release)
        with av.open(str(ROOT / "mockups" / VIEWS["B19"])) as stream:
            plate = next(stream.decode(video=0)).to_ndarray(format="rgb24")
        size = plate.shape[1::-1]
        source = texture(ctx, size, 3, "f1", plate.tobytes())
        shader = program_source("fjord.frag", edition).split("void main()")[0]
        shader = shader.replace('#include "cocoa.glsl"', "")
        shader += """
        uniform vec2 origin;
        void main(){
            vec2 p=gl_FragCoord.xy+origin;
            vec3 color=texture(plate,p/vec2(textureSize(plate,0))).rgb;
            float gap=windowMask(p,color);
            porcelain(p,color,gap,color);
            result=vec4(mix(color,vec3(.78,.81,.91),gap),gap);
        }
        """
        program = ctx.program(vertex_shader=QUAD, fragment_shader=shader)
        program["origin"].value = origin
        program["plate"].value = 0
        program["passing"].value = 1
        fb = ctx.simple_framebuffer((width, height), 4, dtype="f4")
        fb.use()
        source.use(0)
        ctx.vertex_array(program, []).render(vertices=3)
        return np.frombuffer(fb.read(components=4, dtype="f4"), "f4").reshape(
            height, width, 4
        )

    def test_clear_sky_below_the_top_rail(self):
        # In B25 six highlights on the old plate travelled with the brass
        # even in a dark tunnel. Only the corners should retain the frost.
        gap = self.sample("B26", (0, 0), 1672, 145)[:, :, 3]
        self.assertEqual(gap[:17, 302:1429].max(), 0)
        self.assertEqual(gap[24:72, 302:1429].min(), 1)
        # Across the inner edge of the right-hand frost we still see
        # fine branches of ice and clear sky between them.
        lace = gap[80:104, 1518:1530]
        self.assertLess(lace.min(), 0.3)
        self.assertEqual(lace.max(), 1)

    def test_snow_behind_the_rim_and_handle(self):
        rgba = self.sample("B21", (190, 700), 200, 138)
        # The cup must be opaque, while the hole in the handle stays clear.
        self.assertEqual(rgba[70:107, 37:111, 3].max(), 0)
        self.assertEqual(rgba[90:103, 143:157, 3].min(), 1)
        # Four small areas straddle the porcelain and marshmallow highlights.
        # The dark lake in B20 drove the minimum luma below 0.20 in each.
        luma = rgba[:, :, :3] @ np.array([0.2126, 0.7152, 0.0722])
        for area in [
            luma[51:64, 148:160],
            luma[31:42, 29:37],
            luma[28:42, 122:128],
            luma[16:24, 73:80],
        ]:
            self.assertGreater(area.min(), 0.43)


class Evening(unittest.TestCase):
    def test_shadow_direction_follows_the_pilot_moon(self):
        self.assertEqual(MOON, (310, 112))
        self.assertAlmostEqual(KEY[0] / KEY[1], (MOON[0] - 640) / FOCAL)

    def test_mountains_cover_the_horizon_and_pass_in_depth_order(self):
        travel = []
        for i, profile in enumerate(RIDGES):
            mesh, triangles = ridge(i, *profile)
            self.assertTrue(np.isfinite(mesh).all())
            self.assertGreaterEqual(triangles.min(), 0)
            self.assertLess(triangles.max(), mesh.shape[0] * mesh.shape[1])
            np.testing.assert_allclose(
                np.linalg.norm(mesh[:, :, 3:6], axis=-1), 1, atol=1e-6
            )
            self.assertGreater(mesh[0, :, 1].min(), 0)
            self.assertLess(mesh[-1, :, 1].max(), WATER)
            for t in (0, 21, 36, SECONDS):
                left = [project(p, t)[0] for p in mesh[:, 0, :3]]
                right = [project(p, t)[0] for p in mesh[:, -1, :3]]
                self.assertLess(max(left), 0)
                self.assertGreater(min(right), 1)
            top = mesh[0, mesh.shape[1] // 2, :3]
            travel.append(project(top, SECONDS)[0] - project(top, 0)[0])
        self.assertTrue(np.all(np.diff([0, *travel]) > 0))
        tower = planted(-141, 143)
        self.assertLess(travel[-1], project(tower, SECONDS)[0] - project(tower, 0)[0])

    def test_restarting_a_section_does_not_move_the_forest_or_shadows(self):
        mesh, _ = ridge(len(RIDGES) - 1, *RIDGES[-1])
        original = mesh.copy()
        trees = tree_line(mesh)
        np.testing.assert_array_equal(trees, tree_line(original))
        np.testing.assert_array_equal(mesh[:, :, 10], original[:, :, 10])
        self.assertTrue(np.all(trees[:, 1] > WATER))
        self.assertTrue(np.all(trees[:, 3] > trees[:, 4]))
        shade = mesh[:, :, 10]
        self.assertTrue(np.all((shade >= 0) & (shade <= 1)))
        self.assertLess(shade.min(), shade.max())


class Village(unittest.TestCase):
    def test_copper_tiles_preserve_the_tower_landmark(self):
        def build(edition):
            world = Set(edition)
            belfry(world, planted(-141, 143), -0.16)
            faces = np.vstack([t.data for t in world.tiles if t.shape == 2])
            rods = np.vstack([t.data for t in world.tiles if t.shape == 0])
            return faces, rods[rods[:, -2] == GOLD, :6]

        old, before = build("B20")
        new, after = build("B21")
        self.assertGreater(len(before), 0)
        np.testing.assert_array_equal(after, before)
        self.assertFalse(np.isin(old[:, -2], [VERDIGRIS, COPPER]).any())
        tiles = new[new[:, -2] == VERDIGRIS]
        self.assertGreater(len(np.unique(tiles[:, -1])), 100)
        self.assertTrue((new[:, -2] == COPPER).any())


if __name__ == "__main__":
    unittest.main()
