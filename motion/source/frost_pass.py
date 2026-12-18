"""Lay Pip and the growing ice onto the lossless view through the window."""

import moderngl as gl
from bodo import FPS, crossing
from journey import program_source
from pip_harbour import BOX, draw
from silver_curve import (
    CRYSTALS,
    END,
    FAR,
    FERNS,
    GROW,
    NEAR,
    RIBBON,
    TRACE,
    Stroke,
    branch,
)
from window_seat import QUAD


class Pane:
    """Frost drawing layers over one exposure of the passing scenery."""

    def __init__(self, width, eyes, fragment_shader, layers):
        self.w, self.h = size = width, width * 9 // 16
        self.eyes = eyes
        c = self.ctx = gl.create_standalone_context(
            require=430, backend="egl", libegl="libEGL.so.1", libgl="libGL.so.1"
        )
        self.p = c.program(vertex_shader=QUAD, fragment_shader=fragment_shader)
        self.p["film"].value = size
        self.p["scene"].value = 0
        self.scene = c.texture(size, 3)
        self.final = c.simple_framebuffer(size, 4, dtype="f1")
        self.vao = c.vertex_array(self.p, [])
        self.layers = {}
        self.keys = {}
        for slot, (name, box, scale) in enumerate(layers, 1):
            self.p[name].value = slot
            self.p[name + "Box"].value = box
            tex = c.texture((box[2] * scale, box[3] * scale), 4)
            tex.repeat_x = tex.repeat_y = False
            self.layers[name] = (slot, tex)

    def update(self, name, n, draw):
        if self.keys.get(name) == n:
            return
        tex = self.layers[name][1]
        tex.write(draw(n / FPS).data if n >= 0 else bytes(tex.width * tex.height * 4))
        tex.build_mipmaps(max_level=6)
        self.keys[name] = n

    def expose(self, rgb, n, t):
        self.scene.write(rgb)
        self.scene.use(0)
        self.p["time"].value = t
        self.p["seat"].value = tuple(self.eyes[n, 3:5])
        for slot, tex in self.layers.values():
            tex.use(slot)
        self.final.use()
        self.vao.render(vertices=3)
        return self.final.read(components=3, alignment=1)


class Frost(Pane):
    def __init__(self, width, eyes, edition="B28"):
        self.stroke = Stroke(crossing(edition))
        layers = [
            ("ferns", FERNS, 3),
            ("pip", BOX, 3),
            ("ribbon", RIBBON, 3),
            ("spell", CRYSTALS, 2),
        ]
        super().__init__(width, eyes, program_source("glass.frag", edition), layers)
        self.update("ribbon", 0, lambda _: self.stroke.ribbon())

    def mix(self, n, rgb):
        t = n / FPS
        if t < GROW or t >= 21.78:
            return rgb
        # A handmade rhythm for the puppet, continuous travel for the tiny
        # crystals. Expose his mitten on every frame while it holds the seed.
        stride = 1 if 5.92 < t < 7.59 else 2
        self.update("pip", n - n % stride if 4.08 <= t < 20.96 else -1, draw)
        self.update("ferns", min(n, 6 * FPS), branch)
        self.update("spell", n, self.stroke.light)
        self.p["drawn"].value = (
            FAR + 210 * (TRACE - t)
            if t < TRACE
            else float(self.stroke.sweep(t))
            if t < END
            else NEAR - 200 * (t - END)
        )
        self.p["melt"].value = self.stroke.melt(t)
        return self.expose(rgb, n, t)
