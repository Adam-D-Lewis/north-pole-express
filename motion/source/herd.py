"""B20. Local Wan 2.2 acting on a keyed set, retimed with the B1 RIFE model.

Bake once to preserve the selected performance. The three planes have separate
feet, distances and shadows. The camera's 48 Hz clock is independent of the
24 Hz acting clock. The output holds premultiplied RGBA.
"""

from pathlib import Path

import av
import moderngl as gl
import numpy as np
from miniatures import site
from window_seat import ROOT, VX, VZ

TAKE = Path(__file__).with_name("performances") / "Herd20.mkv"
START = 47.0
FINISH = 58.0
RATE = 24
SCALE = 0.01935
FLOOR = -7.54
# Screen centre crossing, distance, x of the hoof group in the take, crop, hoof centres.
BLOCKING = (
    (53.34, 40.3, 280, 0, 425, (200, 236, 321, 387)),
    (52.26, 36.12, 543, 425, 641, (498, 524, 563, 600)),
    (51.14, 41.2, 765, 641, 1024, (691, 739, 804, 842)),
)
TIMES = (
    (START, 0.0),
    (49.3, 4.0),
    (50.86, 10.0),
    (51.48, 16.0),
    (52.24, 26.0),
    (52.98, 35.0),
    (53.83, 46.0),
    (55.18, 59.0),
    (56.4, 72.0),
    (FINISH, 80.0),
)


def acting_times():
    from scipy.interpolate import PchipInterpolator

    t, n = zip(*TIMES)
    seconds = np.arange(round((FINISH - START) * RATE) + 1) / RATE + START
    return PchipInterpolator(t, n)(seconds).clip(0, 80).astype("f4")


def key(frame):
    r, g, b = frame.transpose(2, 0, 1)
    excess = g - 0.5 * (r + b)
    # Sample the clean sweep above the antlers. Suppress floor shadows and
    # green spill on the fibres while retaining the tips of the dark antlers.
    bg = frame[32:80:4, ::8].mean(axis=(0, 1))
    chroma = bg[1] - 0.5 * (bg[0] + bg[2])
    alpha = 1.0 - np.clip((excess - 0.061) / (chroma - 0.145), 0.0, 1.0)
    alpha *= 1.0 - np.clip((g - 3.3 * r - 0.23) * 2.3, 0.0, 1.0)
    rgb = frame - bg * (1.0 - alpha[:, :, None])
    rgb[:, :, 1] = np.minimum(
        rgb[:, :, 1], 0.53 * rgb[:, :, 0] + 0.47 * rgb[:, :, 2] + 0.049
    )
    rgb = np.minimum(np.maximum(rgb, 0.0), alpha[:, :, None])
    return (np.dstack((rgb, alpha)) * 255 + 0.5).astype("u1")


def bake(output, code="Herd20", title="Grazing", clock=acting_times, keyer=key):
    import subprocess

    import torch
    from finish import interpolate, loadmodel, readrender
    from render import BASE, FFMPEG, get_shot

    label = get_shot(code)["id"]
    src = ROOT / "motion/wan" / (label + ".mkv")
    if not src.exists():
        src = BASE / "out" / (label + ".mkv")
    output.parent.mkdir(exist_ok=True, parents=True)
    if output.exists():
        raise FileExistsError(output)
    args = [
        str(FFMPEG),
        "-v",
        "error",
        "-nostdin",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-s",
        "1024x576",
        "-framerate",
        str(RATE),
        "-i",
        "-",
        "-pix_fmt",
        "bgra",
        "-c:v",
        "ffv1",
        "-level",
        "3",
        "-slicecrc",
        "1",
        "-metadata",
        "title=" + title + " | " + label,
        str(output),
    ]
    with torch.inference_mode():
        movie = readrender(src)
        assert tuple(movie.shape) == (81, 3, 576, 1024)
        model = loadmodel()
        with subprocess.Popen(args, stdin=subprocess.PIPE) as child:
            try:
                for times in torch.from_numpy(clock()).split(16):
                    imgs = interpolate(movie, model, times).permute(0, 2, 3, 1).numpy()
                    for a in imgs:
                        child.stdin.write(keyer(a).tobytes())
            finally:
                child.stdin.close()
            if child.wait():
                raise RuntimeError("Could not write " + code + " performance")


VERT = """#version 430 core
uniform vec2 size, velocity, jitter;
uniform mat4 observer=mat4(1.);
uniform float time, unit;
uniform vec4 anchor;
uniform vec2 bounds;
out vec2 uv;
out float v;
void main(){
    float x=mix(bounds.x,bounds.y,float(gl_VertexID&1));
    float y=mix(114.,514.,float((gl_VertexID>>1)&1));
    vec3 p=anchor.xyz;
    p.xz+=time*velocity;
    p.xy+=vec2(x-anchor.w,498.-y)*unit;
    p=(observer*vec4(p,1.)).xyz;
    vec2 xy=vec2(.5,.417)+.801*vec2(1.,-size.x/size.y)*p.xy/p.z+jitter/size;
    gl_Position=vec4((2.*xy-1.)*p.z,p.z-1.,p.z);
    uv=vec2(x/1024.,y/576.);
    v=(498.-y)*unit;
}"""
FRAG = """#version 430 core
uniform sampler2D herd;
uniform float time;
in vec2 uv;
in float v;
out vec4 frag;
void main(){
    vec4 wool=texture(herd,uv,-.81);
    vec4 soft=texture(herd,uv,1.1);
    wool.rgb=max(vec3(0.),wool.rgb+.41*(wool.rgb-soft.rgb)*wool.a);
    float snow=smoothstep(.02,.89,v);
    vec3 c=wool.rgb*vec3(.89,.88,.96)+vec3(.014,.033,.085)*wool.a;
    c*=mix(vec3(.64,.66,.8),vec3(1.),snow);
    frag=vec4(c,wool.a);
    // A short exhalation just as the animal finishes lifting its muzzle.
    if(uv.x<.19 && time>53.48 && time<55.37){
        vec2 q=uv*vec2(1024.,576.);
        float vapour=0.;
        for(int j=0;j<11;j++){
            float i=float(j);
            float age=time-53.48-.053*i;
            if(age<=0.||age>1.36) continue;
            vec2 center=vec2(151.,302.)+vec2(-63.*age,33.*age-47.*age*age);
            center+=vec2(sin(2.7*i+2.*age),cos(1.4*i-3.*age))*(4.+12.*age);
            vec2 dp=(q-center)/vec2(5.3+26.*age,3.61+19.*age);
            float amount=.18*smoothstep(0.,.13,age)*(1.-smoothstep(.17,1.31,age));
            vapour+=amount*exp(-dot(dp,dp));
        }
        float a=.38*(1.-exp(-vapour));
        frag=vec4(vec3(.87,.9,1.)*a,a)+frag*(1.-a);
    }
}"""


class Performance:
    def __init__(self, c, size, take, length, vertex, fragment):
        with av.open(str(take)) as f:
            self.frames = [
                frame.to_ndarray(format="rgba").tobytes() for frame in f.decode(video=0)
            ]
        if len(self.frames) != length:
            raise ValueError(f"Incomplete performance in {take}")
        self.texture = c.texture((1024, 576), 4)
        self.texture.repeat_x = self.texture.repeat_y = False
        self.texture.build_mipmaps()
        self.texture.filter = gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR
        self.p = p = c.program(vertex_shader=vertex, fragment_shader=fragment)
        self.quad = c.vertex_array(p, [])
        p["size"].value = size
        p["herd"].value = 10
        self.current = -1
        self.active = False

    def cue(self, t, terrain, start, finish, number, unit):
        self.active = start - 1.5 <= t <= finish
        terrain["pasture"].value = number if self.active else 0
        if not self.active:
            return
        idx = max(0, int((t - start) * RATE + 1e-6))
        if self.current != idx:
            self.texture.write(self.frames[idx])
            self.texture.build_mipmaps()
            self.current = idx
        self.texture.use(10)
        terrain["herd"].value = 10
        terrain["unit"].value = unit


class Herd(Performance):
    def __init__(self, c, size):
        super().__init__(c, size, TAKE, len(acting_times()), VERT, FRAG)
        self.p["velocity"].value = (VX, -VZ)
        self.p["unit"].value = SCALE
        self.anchors = [(*site(t, d, FLOOR), x) for t, d, x, *rest in BLOCKING]

    def prepare(self, t, terrain):
        self.cue(t, terrain, START, FINISH, 1, SCALE)
        if not self.active:
            return
        terrain["marks"].write(np.asarray(self.anchors, "f4").tobytes())
        terrain["hooves"].write(
            np.asarray([line[5] for line in BLOCKING], "f4").tobytes()
        )
        terrain["crops"].write(
            np.asarray([line[3:5] for line in BLOCKING], "f4").tobytes()
        )

    def draw(self, t, jitter):
        if not self.active:
            return
        self.p["time"].value = t
        self.p["jitter"].value = jitter
        for i in (2, 0, 1):
            self.p["anchor"].value = self.anchors[i]
            self.p["bounds"].value = BLOCKING[i][3:5]
            self.quad.render(mode=gl.TRIANGLE_STRIP, vertices=4)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bake", type=Path, required=True)
    bake(parser.parse_args().bake)
