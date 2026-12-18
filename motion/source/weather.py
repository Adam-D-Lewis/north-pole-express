"""A train-mounted camera passing through a three-dimensional field of windblown snow."""

import moderngl as gl
import numpy as np

VERT = r"""#version 430 core
layout(location=0) in vec3 point;
layout(location=1) in vec4 specs;
uniform vec2 size;
uniform float time,train,exposure,wind,amt,angle;
uniform vec2 extraTravel=vec2(0.);
uniform float lamplight=0.;
uniform int look;
out vec2 local;
flat out vec4 dim;
flat out vec3 hue;
vec3 position(float t) {
    float w=specs.w+point.z*.025;
    float wt=specs.y;
    vec3 ride=vec3(train*cos(angle)*t,.012*sin(3.75*t),-abs(train)*sin(angle)*t);
    // Extra translation and shutter travel leave falling speed and wind alone.
    ride.xz+=vec2(cos(angle),-sin(angle))*(extraTravel.x+(t-time)*extraTravel.y);
    float eddy=w+t*(.7+wt*.9);
    float x=(wind+.33*sin(.14*point.y+.4*w))*t+.17*cos(eddy)+.052*sin(3.4*eddy);
    float y=wt*t+.111*sin(eddy*.8)+.018*sin(3.1*eddy);
    float z=.14*cos(eddy*.8);
    return point+ride+vec3(x,y,z);
}
vec2 proj(vec3 p){return (p.xy/max(.08,p.z))*.79*size.x+size*.5;}
void main(){
    vec3 p=position(time);
    vec2 place=proj(p);
    vec2 span=proj(position(time+.5*exposure))-proj(position(time-.5*exposure));
    vec2 dir=span/max(length(span),.001);
    float run=length(span)*.5;
    float z=max(p.z,.1);
    float pix=size.x/1024.;
    float focus=.6+clamp(14.*abs(1./z-1./14.),0.,5.5);
    float radius=max(.56*pix,(focus*.72+specs.x*size.x*.79/z))*(look==1?1.17:1.);
    radius*=1.+lamplight*(.53+.24*smoothstep(1.,1.6,radius/pix));
    float visibility=smoothstep(.8,2.9,z)*(1.-smoothstep(26.,42.,z));
    visibility*=1.-smoothstep(2.4,5.6,p.y);
    visibility*=1.-.63*lamplight*smoothstep(14.,29.,z);
    float twinkle=.81+.16*sin(specs.w+time*(1.+2.*specs.y))+.035*sin(7.*time+specs.w);
    float opacity=specs.z*visibility*twinkle*sqrt(radius/(radius+run))*(.64+.36*smoothstep(2.,7.,z));
    opacity*=.44+.56*(1.-smoothstep(16.,36.,z));
    float warm=(1.-smoothstep(2.,11.,z))*.42+.045*(1.+sin(specs.w));
    hue=mix(vec3(.84,.91,1.),vec3(1.,.846,.615),warm);
    vec2 coord=vec2(float((gl_VertexID>>1)&1),float(gl_VertexID&1))*2.-1.;
    local=coord*vec2(run+radius*2.,radius*2.);
    vec2 px=place+dir*local.x+vec2(dir.y,-dir.x)*local.y;
    gl_Position=vec4((px/size)*2.-1.,0,1);
    if(visibility<=0.)gl_Position=vec4(2,2,2,1);
    dim=vec4(radius,run,opacity*amt,specs.w);
}
"""
FRAG = r"""#version 430 core
uniform vec2 size;
uniform int river,look;
uniform float window;
in vec2 local;
flat in vec4 dim;
flat in vec3 hue;
out vec4 color;
float ellipse(vec2 p,vec2 size){return length(p/size);}
void main(){
    vec2 pix=gl_FragCoord.xy/size;
    vec2 p=pix*vec2(1672.,941.);
    vec2 d=abs(p-vec2(852.,433.))-vec2(685.,338.);
    float glass=1.-smoothstep(72.,92.,length(max(d,0.)));
    float left=fma(smoothstep(497.,890.,p.y),59.,78.);
    glass*=smoothstep(left,left+16.,p.x);
    glass*=1.-smoothstep(808.,849.,p.y);
    if(river==1){
        float elf=ellipse(p-vec2(1498.,723.),vec2(129.,213.));
        glass*=smoothstep(.88,1.19,elf);
    }else{
        float star=ellipse(p-vec2(1410.,158.),vec2(95.,102.));
        glass*=.4+.6*smoothstep(.45,1.,star);
    }
    float x=max(0.,abs(local.x)-dim.y);
    float r=length(vec2(x,local.y))/dim.x;
    float alpha=exp(-2.07*r*r);
    if(look==0)alpha*=.91+.09*sin(3.*local.y+2.*local.x+dim.w);
    if(look==1)alpha=mix(alpha,1.-smoothstep(.08,1.12,r),.65);
    if(look==2)alpha=mix(alpha,1.-smoothstep(.28,1.04,r),.14);
    alpha*=dim.z*mix(1.,glass,window);
    color=vec4(hue*alpha,alpha);
}"""


class Snow:
    def __init__(
        self,
        w,
        h,
        shot,
        seed=7915,
        density=1.0,
        train=None,
        wind=0.19,
        amt=1.0,
        angle=None,
        window=True,
        existing=None,
        near=1.0,
        stretch=False,
        duration=None,
        from_rest=False,
    ):
        self.w, self.h = w, h
        c = self.ctx = existing or gl.create_standalone_context(
            require=430, backend="egl", libegl="libEGL.so.1", libgl="libGL.so.1"
        )
        river = shot[1] == "1"
        look = "ABC".index(shot[0])
        p = self.p = c.program(vertex_shader=VERT, fragment_shader=FRAG)
        p["size"].value = (w, h)
        p["look"].value = look
        p["river"].value = int(river)
        p["window"].value = float(window)
        p["wind"].value = wind
        p["amt"].value = amt
        p["train"].value = (3.7 if river else 8.7) if train is None else train
        p["exposure"].value = 1 / 60.0 if look != 1 else 1 / 85.0
        p["angle"].value = (0.56 if river else 0.16) if angle is None else angle
        rng = np.random.default_rng(seed + (0 if river else 130))
        n = self.n = int(density * (2600 if river else 1650))
        # Uniform lateral extent, with extra snow near the camera and highly attenuated flakes far away.
        z0 = np.concatenate(
            (
                rng.uniform(near, 15.0, (n // 2, 1)),
                rng.uniform(14.0, 41.0, (n - n // 2, 1)),
            )
        )
        pos = np.concatenate(
            (rng.uniform(-50.0, 50.0, (n, 1)), rng.uniform(-19.0, 4.0, (n, 1)), z0),
            axis=1,
        )
        pos[:, 0] -= np.sign(p["train"].value) * 10.0
        rad = rng.lognormal(np.log(0.011), 0.4, (n, 1)).clip(0.005, 0.031)
        speed = (rng.uniform(0.45, 1.19, (n, 1)) + 0.21 * (rad / 0.012 - 1.0)).clip(
            0.23, 1.4
        )
        alpha = rng.uniform(0.12, 0.65, (n, 1))
        phase = rng.random((n, 1)) * 53
        buf = np.concatenate((pos, rad, speed, alpha, phase), axis=1).astype("f4")
        if from_rest:
            # A stationary train sees flakes fall through the whole pane.
            # Fill a volume along the line instead of introducing each flake
            # as the moving camera draws level with it. Include the windward
            # margin and all the snow still above the station at departure.
            train = p["train"].value
            angle = p["angle"].value
            span = train * duration + 100
            height = duration * 1.4 + 24
            total = int(n * span * height / (10.5 * train * 22))
            buf = buf[rng.integers(0, n, total)]
            self.n = total
            metres = rng.uniform(-50, span - 50, total)
            buf[:, 0] = -np.cos(angle) * metres
            buf[:, 1] = rng.uniform(12 - height, 12, total)
            buf[:, 2] += np.sin(angle) * metres
            buf[:, 6] = rng.uniform(0, 53, total)
        elif duration is not None:
            # Centre a particle's drift on its encounter with the window.
            # The wind term depends on the start height and is constant over time.
            train = p["train"].value
            angle = p["angle"].value
            total = int(n * (duration + 14) / 10.5)
            buf = buf[rng.integers(0, n, total)]
            self.n = total
            at = rng.uniform(-7, duration + 7, total)
            buf[:, 1] = rng.uniform(-12, 10, total) - buf[:, 4] * at
            buf[:, 2] += abs(train) * np.sin(angle) * at
            buf[:, 6] = rng.uniform(0, 53, total)
            phase = buf[:, 6] + 0.025 * buf[:, 2]
            drift = wind + 0.33 * np.sin(0.14 * buf[:, 1] + 0.4 * phase)
            buf[:, 0] = -(train * np.cos(angle) + drift) * at
        elif stretch:
            # A fresh world-space snow field all the way along the track.
            buf = np.tile(buf, (4, 1))
            self.n = len(buf)
            at = rng.uniform(-6, 36, self.n)
            buf[:, 0] = -(p["train"].value * np.cos(p["angle"].value) + wind) * at
            buf[:, 1] = rng.uniform(-12, 10, self.n) - buf[:, 4] * at
            buf[:, 2] += p["train"].value * np.sin(p["angle"].value) * at
            buf[:, 6] = rng.uniform(0, 53, self.n)
        self.buffer = c.buffer(buf.tobytes())
        self.vao = c.vertex_array(p, [(self.buffer, "3f 4f /i", "point", "specs")])
        self.tex = c.texture((w, h), components=4, dtype="f2")
        self.color = c.framebuffer(color_attachments=[self.tex])
        c.enable(gl.BLEND)
        c.blend_func = (gl.ONE, gl.ONE_MINUS_SRC_ALPHA)

    def render(self, t):
        self.p["time"].value = t
        self.ctx.enable_only(gl.BLEND)
        self.ctx.blend_func = (gl.ONE, gl.ONE_MINUS_SRC_ALPHA)
        self.color.use()
        self.color.clear(0, 0, 0, 0)
        self.vao.render(mode=gl.TRIANGLE_STRIP, vertices=4, instances=self.n)
        return np.frombuffer(
            self.color.read(components=4, dtype="f2"), dtype="<f2"
        ).reshape(self.h, self.w, 4)

    def close(self):
        self.vao.release()
        self.p.release()
        self.buffer.release()
        self.color.release()
        self.tex.release()
        self.ctx.release()
