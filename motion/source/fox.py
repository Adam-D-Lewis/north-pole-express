"""A sleeping needle-felt fox, looking up as the carriage draws level."""

from math import cos, sin
from pathlib import Path

import moderngl as gl
import numpy as np
from herd import RATE, Performance, bake, key
from rails import leg_at
from scipy.interpolate import PchipInterpolator

TAKE = Path(__file__).with_name("performances") / "Fox25.mkv"
WHEN, DEPTH, FLOOR = 490, 41, -5.61
START, FINISH = 485, 495
UNIT = 0.0095
# The curled silhouette occupies about 646 texels. Let the brush reach
# past the haunches while keeping the whole animal under two metres.
KIT, KIT_DEPTH = 0.00255, 34.6
# It hears the carriage, opens its eyes, and follows the light with its nose.
TIMES = [
    (START, 2),
    (487.8, 5),
    (488.8, 11),
    (489.35, 20),
    (490.1, 36),
    (491.4, 68),
    (492.31, 79.98),
    (FINISH, 80),
]


def acting_times():
    t, n = zip(*TIMES)
    seconds = np.linspace(START, FINISH, (FINISH - START) * RATE + 1)
    return PchipInterpolator(t, n)(seconds).clip(0, 80).astype("f4")


def felt(frame):
    # The painted green sweep has slightly dark corners. Remove only spill in
    # the low alpha range, then premultiply with the new coverage.
    rgba = key(frame)
    alpha = rgba[:, :, 3].astype("f4")
    weight = np.clip((alpha - 28) / 57, 0, 1)
    weight[:98] = weight[558:] = weight[:, :145] = weight[:, 890:] = 0
    return (rgba * weight[:, :, None] + 0.5).astype("u1")


VERT = """#version 430 core
uniform vec2 size, jitter, tangent;
uniform mat4 observer=mat4(1.);
uniform vec4 course;
uniform vec3 origin;
uniform float unit;
out vec2 uv;
out float v;
void main(){
    vec2 p=vec2(128.+768.*float(gl_VertexID&1),92.+470.*float((gl_VertexID>>1)&1));
    vec3 q=origin;
    q.xz+=tangent*unit*(p.x-512.);
    q.y+=unit*(543.-p.y);
    q.xz=mat2(course.z,course.w,-course.w,course.z)*(q.xz+course.xy);
    q=(observer*vec4(q,1.)).xyz;
    vec2 xy=vec2(.5,.417)+.801*vec2(1.,-size.x/size.y)*q.xy/q.z+jitter/size;
    gl_Position=vec4((2.*xy-1.)*q.z,q.z-1.,q.z);
    uv=p/vec2(1024.,576.);
    v=unit*(543.-p.y);
}"""
FRAG = """#version 430 core
uniform sampler2D herd;
uniform float unit;
in vec2 uv;
in float v;
out vec4 frag;
void main(){
    vec4 wool=texture(herd,uv,-.74);
    vec4 soft=texture(herd,uv,1.1);
    wool.rgb=max(vec3(0.),wool.rgb+.36*(wool.rgb-soft.rgb)*wool.a);
    vec3 c=wool.rgb*vec3(.851,.846,.927)+vec3(.024,.041,.112)*wool.a;
    c*=mix(vec3(.53,.61,.8),vec3(1.),smoothstep(.02,1.23*unit/.0095,v));
    if(unit<.004) c=mix(c,c.bgr,.061)*vec3(.936,.964,1.);
    frag=vec4(c,wool.a);
}"""


class Fox(Performance):
    def __init__(self, c, size, unit=UNIT, depth=DEPTH, leg=None):
        super().__init__(c, size, TAKE, len(acting_times()), VERT, FRAG)
        self.leg = leg or leg_at(WHEN)
        self.origin = self.leg.site(WHEN, depth, FLOOR)
        yaw = self.leg.facing(WHEN)
        self.tangent = (cos(yaw), sin(yaw))
        self.p["origin"].value = tuple(self.origin)
        self.p["tangent"].value = self.tangent
        self.unit = unit
        self.p["unit"].value = unit

    def prepare(self, t, terrain):
        self.cue(t, terrain, START, FINISH, 2, self.unit)
        if self.active:
            terrain["den"].value = tuple(self.origin)
            terrain["slope"].value = self.tangent

    def draw(self, t, jitter):
        if self.active:
            self.p["course"].value = self.leg.pose(t).tolist()
            self.p["jitter"].value = jitter
            self.quad.render(mode=gl.TRIANGLE_STRIP, vertices=4)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bake", type=Path, required=True)
    bake(parser.parse_args().bake, "Fox25", "A light sleeper", acting_times, felt)
