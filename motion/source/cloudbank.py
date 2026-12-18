"""The view from the climbing coach, extending the B29 harbour pass."""

import moderngl as gl
import numpy as np
from ascent import STRIDE
from bodo import START
from cabin import camera
from quayside import OpenSea
from rails import PASSAGE
from window_seat import FPS, SOURCE

CORNER = (-352.0, 6.0, -672.0)
EXTENT = (1440.0, 96.0, 1664.0)


def volume(ctx, grain, *, mainland=False):
    """Sample once in world space at 2 m horizontally, 1 m vertically."""
    size = (720, 96, 832)
    source = (SOURCE / "sea_mist.comp").read_text()
    if mainland:
        source = source.replace("#version 430 core", "#version 430 core\n#define B31")

    def bake(program, sampler, texture):
        shader = ctx.compute_shader(program)
        image = ctx.texture3d(size, 4)
        image.repeat_x = image.repeat_y = image.repeat_z = False
        image.filter = (gl.LINEAR, gl.LINEAR)
        image.bind_to_image(0, read=False)
        shader["corner"].value = CORNER
        shader["extent"].value = EXTENT
        texture.use(21)
        shader[sampler].value = 21
        shader.run(size[0] // 8, size[1] // 4, size[2] // 8)
        ctx.memory_barrier()
        shader.release()
        return image

    shape = bake(source, "knots", grain)
    try:
        light = source.replace("#version 430 core", "#version 430 core\n#define LIGHT")
        return bake(light, "bank", shape)
    finally:
        shape.release()


class CloudPass(OpenSea):
    def install(self, ride):
        super().install(ride)
        track = self.leg.track()
        self.line = ride.ctx.texture((track.shape[1], 2), 3, track, dtype="f4")
        self.line.repeat_x = self.line.repeat_y = False
        self.line.filter = (gl.LINEAR, gl.LINEAR)
        ride.scenery["inclinePath"].value = 20
        ride.scenery["arcStep"].value = STRIDE
        rng = np.random.default_rng(142512)
        knots = rng.integers(0, 256, (64, 64, 64, 4), dtype="u1")
        self.grain = ride.ctx.texture3d((64, 64, 64), 4, knots)
        self.bank = volume(ride.ctx, self.grain, mainland=self.leg.edition == "B31")
        ride.view["knots"].value = 21
        ride.view["bank"].value = 23
        ride.view["distanceMap"].value = 24
        ride.view["corner"].value = CORNER
        ride.view["extent"].value = EXTENT

    def bind(self, ride):
        super().bind(ride)
        self.grain.use(21)
        self.bank.use(23)
        ride.distance.use(24)

    def prepare(self, ride, t):
        super().prepare(ride, t)
        self.line.use(20)
        height, pitch, roll = self.leg.view(t)
        for p in (ride.evening.hills, ride.evening.wood):
            p["climb"].value = height
        if height > 1e-6:
            i = round(t * FPS) - ride.cabin.first
            vertical, look, bank = ride.cabin.eyes[i, :3]
            lift = vertical + height
            observer = camera(lift, look + pitch, bank + roll).T.copy()
            for p in (ride.view, ride.scenery, ride.smoke, ride.artists.p):
                p["observer"].write(observer)
            ride.view["rise"].value = ride.scenery["rise"].value = lift
        # Leave the harbour snowfall behind as the air clears.
        ease = PASSAGE["smooth"]
        ride.snow.p["amt"].value *= 1 - 0.93 * ease(t, START + 49, START + 72)
        return False
