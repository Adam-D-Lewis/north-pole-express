"""Render a miniature Set through the B14 window using a shared train clock."""

import math

import av
import moderngl as gl
import numpy as np
from bank import sphere, stick
from weather import Snow
from window_seat import (
    ANGLE,
    AVERAGE,
    FPS,
    QUAD,
    ROOT,
    SHUTTER,
    SOURCE,
    SPEED,
    VIEWS,
    VX,
    VZ,
)

VELOCITY = (VX, -VZ)
THROUGH = ("B25", "B26", "B27")
CLIMBS = ("B30", "B31")
HARBOUR = ("B28", "B29", *CLIMBS)
CURVED = ("B26", "B27", *HARBOUR)
RAILWAY = (*THROUGH, *HARBOUR)
WITH_CABIN = ("B22", "B33", *RAILWAY)
WITH_EVENING = ("B21", *WITH_CABIN)
# A second accumulator keeps the mean depth of the train, shore and flying
# rails. Weight by coverage so even a thin illuminated wire can disappear
# into the cloud bank cleanly, without jitter around its edges.
WITH_DEPTH = """#version 430 core
uniform sampler2D singleView, focus;
uniform float weight;
layout(location=0) out vec4 color;
layout(location=1) out vec2 range;
void main(){
    ivec2 pixel=ivec2(gl_FragCoord.xy);
    color=texelFetch(singleView,pixel,0)*weight;
    float z=1.-texelFetch(focus,pixel,0).r;
    range=z>0.?vec2(.5/z,1.)*color.a:vec2(0.);
}
"""
HIGHLIGHTS = """#version 430 core
uniform sampler2D image;
out vec4 color;
void main(){
    vec3 c=texelFetch(image,ivec2(gl_FragCoord.xy),0).rgb;
    float bulb=smoothstep(.99,1.79,max(c.r,c.g));
    float amber=smoothstep(.61,.87,c.r)*smoothstep(.28,.63,c.r-c.b);
    color=vec4(c*(bulb+.57*amber*(1.-bulb)),1.);
}"""

PLUME = """#version 430 core
uniform float time;
uniform vec2 size,velocity;
uniform vec4 course=vec4(0.,0.,1.,0.);
uniform mat4 observer=mat4(1.);
in vec3 base;
in vec2 specs;
out vec2 uv;
out vec2 scale;
void main(){
    vec2 p=vec2(gl_VertexID&1,(gl_VertexID>>1)&1);
    uv=p;
    scale=specs;
    vec3 q=base;
    q.xz=mat2(course.z,course.w,-course.w,course.z)*(q.xz+time*velocity+course.xy);
    q.x+=specs.x*(p.x-.5)*19.;
    q.y+=specs.x*(1.-p.y)*12.;
    q=(observer*vec4(q,1.)).xyz;
    vec2 xy=(vec2(.5,.417)+vec2(.801,-.801*size.x/size.y)*q.xy/q.z)*2.-1.;
    gl_Position=vec4(xy*q.z,q.z-1.,q.z);
}"""
WISPS = """#version 430 core
in vec2 uv;
in vec2 scale;
uniform float time;
out vec4 frag;
float hash(vec2 p){
    vec3 q=fract(p.xyx*.1031);
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
    vec2 i=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),
               mix(hash(i+vec2(0.,1.)),hash(i+1.),f.x),f.y);
}
void main(){
    float h=1.-uv.y,t=time+scale.y;
    float y=h*7.8-t*.94;
    float x=(uv.x-.5)*19.-h*(3.28+.84*sin(t*.39));
    float bend=.5*h*sin(y*1.23+.35*t)+.93*h*sin(y*2.69-.53*t);
    x+=bend;
    float drift=noise(vec2(x*.81-t*.15,y));
    float wisps=noise(vec2(x*2.09+t*.22,y*2.79)+drift);
    float detail=noise(vec2(x*4.47,y*7.11)-wisps);
    float w=.36+h*2.59;
    float d=(x+.83*(wisps-.5)*w)/w;
    float alpha=.59*exp(-1.62*d*d)*(.52*drift+.35*wisps+.34*detail)
                  *(1.-smoothstep(.29,.97,h))*smoothstep(0.,.028,h);
    vec3 c=mix(vec3(.98,.754,.56),vec3(.685,.763,.907),smoothstep(.0,.54,h));
    frag=vec4(c*alpha,alpha);
}"""


def program_source(name, edition="B20"):
    src = (SOURCE / name).read_text()
    defines = "#version 430 core\n#define B20"
    if edition in WITH_EVENING:
        defines += "\n#define B21"
        if name == "fjord.frag":
            src = src.replace(
                "// B21 evening pass", (SOURCE / "evening.glsl").read_text()
            )
    if edition in WITH_CABIN:
        defines += "\n#define B22"
        if name == "fjord.frag":
            src = src.replace("// Cabin motion", (SOURCE / "cabin.glsl").read_text())
    if edition in RAILWAY:
        defines += "\n#define B25"
        if name == "fjord.frag":
            src = src.replace(
                "// Passing under cover", (SOURCE / "passage.glsl").read_text()
            )
    if edition in CURVED:
        defines += "\n#define B26"
        if name == "fjord.frag":
            src = src.replace(
                "// Tunnel interiors", (SOURCE / "gallery.glsl").read_text()
            )
    if edition in ("B27", *HARBOUR):
        defines += "\n#define B27"
    if edition in HARBOUR:
        defines += "\n#define B28"
    if edition in ("B29", *CLIMBS):
        defines += "\n#define B29"
    if edition in CLIMBS:
        defines += "\n#define B30"
        if name == "fjord.frag":
            src = src.replace("// Cloud bank", (SOURCE / "clouds.glsl").read_text())
    if edition == "B31":
        defines += "\n#define B31"
    if edition == "B33":
        defines += "\n#define B33"
        if name == "fjord.frag":
            # The cleaned upper rim, walnut and extended cloth of B26.
            defines += "\n#define B26"
            src = src.replace(
                "// Mo i Rana platform", (SOURCE / "platform.glsl").read_text()
            )
    return src.replace("#version 430 core", defines)


def lamp_pools(lamps, extent=672, *, stage=None):
    """Soft pools of light, evaluated in the same atlas as the cast shadows."""
    dx, dz, w, h = stage or (extent - 182, 24, extent, 340)
    size = (w * 6, h * 6)
    a = np.zeros((*size[::-1], 2), "f4")
    for x, y, z, w, lum in lamps:
        u = (x + dx) * 6
        v = (z + dz) * 6
        sigma = w * 6 * 0.64
        x0, x1 = max(0, int(u - 4 * sigma)), min(size[0], int(u + 4 * sigma))
        y0, y1 = max(0, int(v - 4 * sigma)), min(size[1], int(v + 4 * sigma))
        yy, xx = np.mgrid[y0:y1, x0:x1]
        energy = lum * np.exp(-((xx - u) ** 2 + (yy - v) ** 2) / (sigma * sigma))
        a[y0:y1, x0:x1, 0] += energy
        a[y0:y1, x0:x1, 1] += energy * y
    return size, a


def texture(c, size, channels=4, kind="f2", data=None):
    tex = c.texture(size, channels, data, dtype=kind, alignment=1)
    tex.repeat_x = tex.repeat_y = False
    return tex


class Ride:
    def __init__(
        self,
        world,
        width,
        samples,
        seconds,
        cast=None,
        edition="B20",
        cabin=None,
        *,
        ridges=None,
        extent=672,
        travel=None,
    ):
        self.cabin = cabin
        self.travel = travel
        self.departure = None
        if edition == "B33":
            import departure

            self.departure = departure
        if (edition in WITH_CABIN) != (cabin is not None):
            raise ValueError(f"Only {WITH_CABIN} use the animated cabin")
        if (edition in RAILWAY) != (travel is not None):
            raise ValueError(f"Only {RAILWAY} use the railway and reflection pass")
        self.w, self.h = size = (width, width * 9 // 16)
        self.samples = samples
        self.seconds = seconds
        c = self.ctx = gl.create_standalone_context(
            require=430, backend="egl", libegl="libEGL.so.1", libgl="libGL.so.1"
        )
        print(c.info["GL_RENDERER"], size, samples, "samples", flush=True)
        self.artists = cast(c, size) if cast else None
        self.snow = Snow(
            *size,
            "B2",
            seed=9119,
            density=1.14,
            amt=1.48,
            angle=math.pi / 2 - ANGLE,
            train=SPEED,
            window=False,
            existing=c,
            near=5.6,
            duration=seconds,
            from_rest=edition == "B33",
        )
        self.snow.p["exposure"].value = SHUTTER

        p = self.scenery = c.program(
            vertex_shader=program_source("miniatures.vert", edition),
            fragment_shader=program_source("miniatures.frag", edition),
        )
        p["velocity"].value = VELOCITY if travel is None else (0, 0)
        p["size"].value = size
        p["moon"].value = 7
        p["heights"].value = 8
        p["pools"].value = 9
        stage = (extent - 182, 24, extent, 340) if travel is None else world.stage()
        if self.departure is not None:
            stage = (446, 32, 816, 350)
        p["stage"].value = stage
        if edition in WITH_EVENING:
            from moonrise import KEY

            p["sunKey"].value = KEY if travel is None else travel.leg.sun
        shapes = [(c.buffer(a), c.buffer(b)) for a, b in (stick(6), sphere(7, 5))]
        self.batches = []
        for tile in world.tiles:
            data = c.buffer(tile.data)
            if tile.shape == 2:
                index = c.buffer(tile.indices) if tile.indices is not None else None
                obj = c.vertex_array(
                    p,
                    [(data, "3f 3f 2f", "mesh", "normal", "surface")],
                    index_buffer=index,
                )
                count = 1
            else:
                objdata, index = shapes[tile.shape]
                count = len(tile.data)
                obj = c.vertex_array(
                    p,
                    [
                        (objdata, "3f 3f", "mesh", "normal"),
                        (data, "3f 3f 4f /i", "a", "b", "instance"),
                    ],
                    index_buffer=index,
                )
            self.batches.append((tile, obj, count))
        self.batches.sort(key=lambda a: a[0].z0)
        density = min(20, c.info["GL_MAX_TEXTURE_SIZE"] / max(stage[2:]))
        self.moon = c.depth_texture(tuple(round(n * density) for n in stage[2:]))
        self.heights = c.depth_texture(tuple(n * 8 for n in stage[2:]))
        self.heights.compare_func = ""
        self.moon.compare_func = "<="
        for i, tex in enumerate((self.moon, self.heights)):
            tex.repeat_x = tex.repeat_y = False
            fb = c.framebuffer(depth_attachment=tex)
            fb.use()
            c.enable_only(gl.DEPTH_TEST)
            fb.clear(depth=1.0)
            p["pass"].value = i
            self.draw(self.batches)
            fb.release()
        self.moon.use(7)
        self.heights.use(8)
        shape, lit = lamp_pools(world.pools, stage=stage)
        self.pool = texture(c, shape, 2, "f4", lit)
        self.pool.use(9)
        self.smoke = c.program(vertex_shader=PLUME, fragment_shader=WISPS)
        self.smoke["size"].value = size
        self.smoke["velocity"].value = VELOCITY if travel is None else (0, 0)
        chimneys = np.array(sorted(world.smoke, key=lambda pt: -pt[2]), "f4")
        self.stacks = len(chimneys)
        if self.stacks:
            self.plumes = c.vertex_array(
                self.smoke, [(c.buffer(chimneys), "3f 2f /i", "base", "specs")]
            )

        self.mirror = texture(c, (self.w * 2, self.h * 2))
        self.reflected = c.framebuffer(
            [self.mirror], depth_attachment=c.depth_renderbuffer(self.mirror.size)
        )
        self.layer = texture(c, size)
        self.exposure = texture(c, size)
        targets = [self.exposure]
        if edition in CLIMBS:
            depth = c.depth_texture(size)
            depth.compare_func = ""
            depth.use(22)
            self.distance = texture(c, size, 2, "f4")
            targets.append(self.distance)
            ap = c.program(vertex_shader=QUAD, fragment_shader=WITH_DEPTH)
            ap["focus"].value = 22
        else:
            depth = c.depth_renderbuffer(size)
            ap = c.program(vertex_shader=QUAD, fragment_shader=AVERAGE)
        self.frame = c.framebuffer([self.layer], depth_attachment=depth)
        self.accumulator = c.framebuffer(targets)
        self.average = ap
        ap["singleView"].value = 0
        self.add = c.vertex_array(ap, [])
        self.glow = texture(c, size)
        self.lamps = c.framebuffer([self.glow])
        high = c.program(vertex_shader=QUAD, fragment_shader=HIGHLIGHTS)
        high["image"].value = 0
        self.bloom = c.vertex_array(high, [])
        with av.open(str(ROOT / "mockups" / VIEWS["B19"])) as stream:
            pic = next(stream.decode(video=0))
            self.matte = texture(
                c,
                (pic.width, pic.height),
                3,
                "f1",
                pic.to_ndarray(format="rgb24").tobytes(),
            )
        self.matte.build_mipmaps()
        self.matte.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
        self.evening = None
        if edition == "B20":
            self.relief = texture(c, size, 4, "f1")
            self.landscape = c.framebuffer([self.relief])
            self.shore = c.program(
                vertex_shader=program_source("shoreline.vert"),
                fragment_shader=program_source("shoreline.frag"),
            )
            self.shore["ride"].value = VELOCITY
            self.shore["plate"].value = 0
            self.shore["grid"].value = (480, 128)
            self.backdrop = c.vertex_array(self.shore, [])
        shader = program_source("fjord.frag", edition).replace(
            '#include "cocoa.glsl"', (SOURCE / "cocoa.glsl").read_text()
        )
        self.view = c.program(vertex_shader=QUAD, fragment_shader=shader)
        for i, u in enumerate(
            ["plate", "land", "snow", "reflection", "bloom", "relief"]
        ):
            self.view[u].value = i
        self.view["passing"].value = 1
        self.view["size"].value = size
        if travel is None:
            self.view["ride"].value = VELOCITY
        if edition in WITH_EVENING:
            from moonrise import Evening

            # A surveyed skyline belongs to the midpoint of the passage.
            # The original quay illustration lines up at 21 s in B21.
            if travel is not None:
                ridge_time = travel.leg.ridge_time
            elif self.departure is not None:
                ridge_time = self.departure.RIDGE_TIME
            else:
                ridge_time = seconds / 2 if ridges is not None else 21
            self.evening = Evening(
                c,
                self.w,
                self.view,
                ridges=ridges,
                panorama=travel is not None and getattr(travel.leg, "panorama", False),
                periodic_water=edition in CURVED,
                extended=edition in CURVED or edition == "B33",
                at=ridge_time,
            )
        if self.cabin is not None:
            self.cabin.install(c, self.view)
        if travel is not None:
            travel.install(self)
            if hasattr(world, "axle"):
                self.scenery["axle"].value = tuple(world.axle)
                self.view["axle"].value = tuple(world.axle)
        self.quad = c.vertex_array(self.view, [])
        self.final = c.simple_framebuffer(size, 4, dtype="f1")

    def draw(self, batches):
        current = -1
        for tile, vao, count in batches:
            if tile.shape != current:
                current = tile.shape
                self.scenery["shape"].value = current
            vao.render(instances=count)

    def render(self, n):
        t = n / FPS
        c = self.ctx
        at = t
        if self.departure is not None:
            t, at = self.departure.prepare(self, t)
        batches = [b for b in self.batches if b[0].visible(at)]
        p = self.scenery
        if self.cabin is not None:
            self.cabin.expose(self, n)
        if self.artists is not None:
            self.artists.prepare(t, p)
        if self.travel is not None and self.travel.prepare(self, t):
            # The tunnel wall and the reflection fill the entire view.
            return self.composite(t)
        self.accumulator.clear()
        self.reflected.use()
        self.reflected.clear(depth=1.0)
        c.enable_only(gl.DEPTH_TEST)
        p["time"].value = t
        p["pass"].value = 2
        p["subpixel"].value = (0, 0)
        p["lens"].value = (0, 0)
        if self.travel is None:
            self.draw(b for b in batches if b[0].z1 - VZ * at > 32)
        else:
            self.draw(batches)
        self.mirror.build_mipmaps()
        self.mirror.use(3)
        p["pass"].value = 3
        self.smoke["time"].value = t
        self.average["weight"].value = 1 / self.samples
        for j in range(self.samples):
            angle = j * 2.399963
            r = math.sqrt((0.168 + 0.75487766 * j) % 1)
            at = t + SHUTTER * ((j + 0.5) / self.samples - 0.5)
            if self.travel is not None:
                p["course"].value = self.travel.shutter[j]
            p["time"].value = at
            lens = (r * math.cos(angle), r * math.sin(angle))
            jitter = ((0.31 + 0.56984 * j) % 1 - 0.5, (0.143 + 0.819172 * j) % 1 - 0.5)
            p["lens"].value = lens
            p["subpixel"].value = jitter
            self.frame.use()
            self.frame.clear(depth=1.0)
            c.enable_only(gl.DEPTH_TEST)
            self.draw(batches)
            c.enable_only(gl.BLEND | gl.DEPTH_TEST)
            c.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
            self.frame.depth_mask = False
            if self.stacks:
                self.plumes.render(
                    mode=gl.TRIANGLE_STRIP, vertices=4, instances=self.stacks
                )
            if self.artists is not None:
                self.artists.draw(at, jitter)
            self.frame.depth_mask = True
            self.accumulator.use()
            c.enable_only(gl.BLEND)
            c.blend_func = gl.ONE, gl.ONE
            self.layer.use(0)
            self.add.render(vertices=3)
        c.enable_only(0)
        self.lamps.use()
        self.exposure.use(0)
        self.bloom.render(vertices=3)
        self.glow.build_mipmaps()
        self.glow.use(4)
        self.snow.p["time"].value = (
            n / FPS if self.travel is None else self.travel.snow_time
        )
        c.enable_only(gl.BLEND)
        c.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
        self.snow.color.use()
        self.snow.color.clear()
        self.snow.vao.render(mode=gl.TRIANGLE_STRIP, vertices=4, instances=self.snow.n)
        c.enable_only(0)
        self.matte.use(0)
        if self.evening is not None:
            self.evening.render(t)
        else:
            self.landscape.use()
            self.landscape.clear()
            self.shore["time"].value = t
            self.backdrop.render(vertices=6 * 480 * 128)
            self.relief.use(5)
        return self.composite(t)

    def composite(self, t):
        self.final.use()
        self.ctx.enable_only(0)
        self.matte.use(0)
        if self.travel is not None:
            self.travel.bind(self)
        self.view["time"].value = t
        self.exposure.use(1)
        self.snow.tex.use(2)
        self.quad.render(vertices=3)
        return self.final.read(components=3, alignment=1)
