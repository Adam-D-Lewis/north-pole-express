"""Perspective, shaded 3D foreground. Units are metres. The train rounds a bend by the near bank."""

import math
import random

import moderngl as gl
import numpy as np

V = """#version 430 core
layout(location=0) in vec3 mesh;
layout(location=1) in vec3 normal;
layout(location=2) in vec3 start;
layout(location=3) in vec3 end;
layout(location=4) in vec4 params;
uniform int ellipsoid;
uniform vec2 size;
uniform float time;
uniform vec3 velocity;
uniform vec2 jitter;
uniform vec2 lens;
uniform float focal;
out vec3 N;
out vec3 world;
flat out vec3 mat;
void main(){
 vec3 position;
 if(ellipsoid==0){
     vec3 z=normalize(end-start);
     vec3 x=normalize(cross(z,vec3(.94,.13,.17)));
     vec3 y=cross(z,x);
     position=mix(start,end,mesh.z)+(x*mesh.x+y*mesh.y)*mix(params.x,params.y,mesh.z);
     N=normalize(x*normal.x+y*normal.y+z*normal.z);
 }else{
     position=start+mesh*end;
     N=normalize(normal/end);
 }
 mat=vec3(params.z,params.w,params.x);
 world=position;
 vec3 pos=position+velocity*time;
 float f=size.x*focal;
 vec2 xy=(pos.xy*vec2(1.,-1.)/max(.01,pos.z))*f+vec2(.5,.458)*size;
 xy+=jitter+lens*clamp(10./max(1.,pos.z)-.25,0.,6.);
 gl_Position=vec4((xy/size*2.-1.)*pos.z,(pos.z-1.)*.995,pos.z);
}"""
F = """#version 430 core
in vec3 N;
in vec3 world;
flat in vec3 mat;
uniform int style,night;
out vec4 color;
void main(){
 vec3 n=normalize(N);vec3 light=normalize(vec3(-.6,.7,.33));
 float diff=max(0.,dot(n,light));
 float sky=smoothstep(-.32,1.,n.y);
 float side=clamp(.5-.5*n.x,.0,1.);
 float spec=pow(max(0.,dot(n,normalize(vec3(-.35,.68,-.69)))),style==1?4.:28.);
 float rim=pow(1.-abs(n.z),2.);
 float u=mat.y;
 float m=mat.x;
 vec3 base;
 if(m<.5){
    vec3 shade=mix(vec3(.108,.086,.093),vec3(.22,.153,.147),u);
    vec3 bark=mix(vec3(.44,.334,.255),vec3(.26,.179,.178),u);
    base=mix(shade,bark,.3*side+.6*diff+.2*rim)+.18*sky*vec3(.59,.74,.94);
 }else if(m<1.5){
    vec3 shadow=style==1?vec3(.39,.023,.047):vec3(.32,.047,.058);
    vec3 sun=mix(vec3(.8,.125,.061),vec3(.92,.282,.08),u);
    base=mix(shadow,sun,.28*side+.5*diff+.23*sky+.05*u)+spec*vec3(.47,.36,.29);
    base+=rim*.04*vec3(.95,.77,.62);
 }else if(m<2.5){
    vec3 shadow=mix(vec3(.34,.435,.6),vec3(.47,.525,.67),u);
    vec3 snow=mix(vec3(.73,.778,.859),vec3(.93,.839,.832),u*.8);
    base=mix(shadow,snow,sky*.39+diff*.48+rim*.13)+.075*spec*vec3(1.,.98,.8);
 }else if(m<3.5){
    base=mix(vec3(.047,.092,.113),vec3(.145,.27,.26),.4*side+.3*u+.4*diff);
 }else{
    base=vec3(.065,.044,.04);
 }
 if(style==0){base=mix(base,vec3(.19,.224,.32),.10);base+=diff*vec3(.061,.045,.04);}
 if(style==1){base=mix(base,vec3(.148,.11,.145),.04);base+=diff*vec3(.055,.025,.0);}
 if(style==2){base=mix(base,vec3(.134,.161,.206),.20);base*=vec3(.81,.84,.93);}
 if(night==1 && style!=1){
    float gradient=1.-smoothstep(-.6,.64,world.x+14.80);
    float moon=diff*.48+gradient*.25+rim*.24+sky*.12;
    vec3 deep=style==0?vec3(.137,.21,.365):vec3(.084,.145,.23);
    vec3 fill=style==0?vec3(.345,.42,.607):vec3(.258,.365,.49);
    vec3 warm=style==0?vec3(1.,.727,.55):vec3(1.,.80,.66);
    if(m>1.5&&m<2.5){
        base=mix(deep,fill,.18+.15*u+.33*sky+.17*gradient+.10*side);
        base+=warm*(.55*smoothstep(.47,.94,moon)+.14*spec+.027*gradient);
    }else{
        vec3 ink=style==0?vec3(.071,.10,.143):vec3(.021,.046,.058);
        base=mix(ink,ink+vec3(.086,.107,.115),side*.2+diff*.32+sky*.11+u*.2);
        base+=warm*pow(moon,2.2)*.17;
    }
 }
 if(night==1 && style==1){
    // The key light comes from the upper left and skims across the snow caps.

    float gradient=1.-smoothstep(-.6,.64,world.x+14.80);
    float moon=diff*.5+gradient*.25+rim*.23+sky*.10;
    vec3 deep=vec3(.145,.163,.25);
    vec3 fill=vec3(.57,.56,.77);
    vec3 warm=vec3(1.,.712,.465);
    if(m>1.5&&m<2.5){
        base=mix(deep,fill,.16+.14*u+.27*sky+.14*gradient+.11*side);
        base+=warm*(.72*smoothstep(.39,.94,moon)+.21*spec+.095*gradient);
    }else{
        base=mix(vec3(.049,.040,.046),vec3(.182,.184,.135),side*.2+diff*.32+sky*.11+u*.2);
        base+=warm*pow(moon,2.1)*.39;
    }
 }
 color=vec4(base,1.);
}"""


def sphere(xsteps=10, ysteps=8):
    ns = []
    ix = []
    for j in range(ysteps + 1):
        phi = np.pi * j / ysteps
        for i in range(xsteps):
            a = i * 2 * np.pi / xsteps
            normal = (np.cos(a) * np.sin(phi), np.sin(a) * np.sin(phi), np.cos(phi))
            ns.append([*normal, *normal])
            if j:
                k = j * xsteps + i
                s = j * xsteps + (i + 1) % xsteps
                ix += [k - xsteps, k, s - xsteps, s - xsteps, k, s]
    return np.array(ns, "f4"), np.array(ix, "i4")


def stick(n=8):
    vs = []
    ix = []
    for i in range(n):
        x, y = math.cos(2 * np.pi * i / n), math.sin(2 * np.pi * i / n)
        vs.extend(([x, y, 0, x, y, 0], [x, y, 1, x, y, 0]))
        a = i * 2
        b = ((i + 1) % n) * 2
        ix.extend((a, a + 1, b, b, a + 1, b + 1))
    return np.array(vs, "f4"), np.array(ix, "i4")


def unit(v):
    return v / (max(np.linalg.norm(v), 0.0001))


def vec(x, y, z):
    return np.array([x, y, z], dtype=float)


class Grove:
    def __init__(self, shot="A1", seed=2096, train=4.5, direction=1.0, angle=1.05):
        self.r = random.Random(seed)
        self.spheres = []
        self.rods = []
        self.style = "ABC".index(shot[0])
        self.shot = shot
        self.velocity = vec(
            direction * train * math.sin(angle), 0, -train * math.cos(angle)
        )
        # Every crown occupies a different distance. Separation matters most where the line curves.
        self.train = train
        self.direction = direction
        self.plant()

    def ball(self, center, r, m, variation=None):
        if isinstance(r, (float, int)):
            r = (r, r, r)
        self.spheres.append(
            [*center, *r, 0, 0, m, self.r.random() if variation == None else variation]
        )

    def rod(self, a, b, r, s, m=0):
        k = 1.55 if self.style == 1 else (1.34 if self.style == 2 else 1.44)
        r = max(k * r, 0.0073)
        s = max(k * s, 0.0066)
        self.rods.append([*a, *b, r, s, m, self.r.random()])

    def berry(self, p, scale):
        rnd = self.r.uniform
        core = p + vec(rnd(-0.017, 0.017), rnd(0.019, 0.082), rnd(-0.02, 0.02)) * scale
        self.rod(p, core, 0.0039 * scale, 0.0028 * scale, 0)
        for i in range(self.r.randint(4, 9)):
            a = i * 2.4 + rnd(-0.3, 0.3)
            h = i * 0.01 + rnd(-0.04, 0.04)
            dist = rnd(0.035, 0.095)
            q = core + vec(dist * math.cos(a), h, dist * math.sin(a)) * scale
            rad = rnd(0.021, 0.033) * scale * (1.13 if self.style == 1 else 1.0)
            self.rod(core, q, 0.0029 * scale, 0.0026 * scale, 0)
            self.ball(q, rad, 1)
            self.ball(
                q + unit(q - core - vec(0, 0.012, 0.02)) * rad * 0.938, rad * 0.217, 4
            )
            if self.r.random() < 0.706:
                rr = rnd(0.63, 0.99)
                self.ball(
                    q + vec(-0.05, 0.715, 0) * rad, vec(0.97, 0.45, 0.948) * rad * rr, 2
                )

    def frost(self, p, q, rad, scale, amount=0.65):
        rnd = self.r.uniform
        n = int(1 + np.linalg.norm(q - p) / (0.029 * scale))
        n = min(19, n)
        v = unit(q - p)
        for i in range(n):
            if self.r.random() > amount:
                continue
            u = (i + rnd(0.04, 0.96)) / n
            r = rnd(0.72, 1.19) * (rad * 1.2 + scale * 0.014)
            color = rnd(0.51, 0.99)
            loc = (
                p * (1 - u)
                + q * u
                + vec(
                    rnd(-0.22, 0.02) - v[1] * 0.68,
                    1.11 - abs(v[1]) * 0.75,
                    rnd(-0.4, 0.42),
                )
                * rad
            )
            self.ball(loc, vec(0.99, 0.85, 0.85) * r, 2, color)

    def twig(self, p, ray, L, w, depth, scale, fruit, ice):
        rnd = self.r.uniform
        v = unit(ray)
        for i in range(3):
            d = np.array([rnd(-0.15, 0.15), rnd(-0.03, 0.13), rnd(-0.13, 0.13)])
            v = unit(v + d)
            q = p + v * L / 3.0
            self.rod(p, q, w * (1 - 0.15 * i), w * (0.85 - 0.15 * i))
            if rnd(0, 1) < 0.81:
                self.frost(p, q, w, scale, ice)
            if i == 1 and depth > 0:
                side = vec(rnd(-0.69, 0.69), rnd(-0.25, 0.06), rnd(-0.59, 0.59))
                self.twig(
                    q,
                    v * 0.71 + side,
                    L * rnd(0.43, 0.85),
                    w * 0.675,
                    depth - 1,
                    scale,
                    fruit * 0.89,
                    ice,
                )
            p = q
        if depth > 0:
            v2 = v + vec(rnd(-0.46, 0.46), rnd(0.04, 0.26), rnd(-0.36, 0.36))
            self.twig(
                p, v2, L * rnd(0.60, 0.91), w * 0.71, depth - 1, scale, fruit, ice
            )
            if self.r.random() < 0.41:
                v3 = v + vec(rnd(-0.79, 0.79), rnd(-0.4, 0.16), rnd(-0.44, 0.44))
                self.twig(
                    p,
                    v3,
                    L * rnd(0.32, 0.74),
                    w * 0.69,
                    depth - 1,
                    scale,
                    fruit * 0.57,
                    ice,
                )
        elif self.r.random() < fruit:
            self.berry(p, scale)
        else:
            self.ball(p, w * 1.27, 2 if self.r.random() < ice else 0)

    def bush(self, t, depth, tip, height, breadth=1, stems=7, fruit=0.34, ice=0.74):
        rnd = self.r.uniform
        center = vec(0, -tip - height, depth) - t * self.velocity
        for i in range(stems):
            x = 2 * i / (stems - 1) - 1
            p = center + vec(rnd(-0.18, 0.18), rnd(-0.122, 0.073), rnd(-0.29, 0.26))
            u = vec(x * breadth * rnd(0.4, 0.82), 1, rnd(-0.21, 0.21))
            H = height * rnd(0.82, 1.09) * (1.0 - 0.13 * abs(x))
            self.twig(p, u, H / 2.43, rnd(0.022, 0.035), 3, height / 2.6, fruit, ice)

    def plant(self):
        self.bush(0.80, 7.08, 1.64, 2.82, 0.78, 5, 0.09, 0.87)
        self.bush(1.04, 7.74, 2.29, 2.45, 0.88, 5, 0.20, 0.6)
        t = 3.08
        up = 0.34
        self.bush(t, 7.91, 1.45 + up, 2.94, 0.76, 6, 0.16, 0.7)
        self.bush(t + 0.29, 7.71, 2.07 + up, 2.67, 0.82, 5, 0.12, 0.77)
        self.bush(t + 0.62, 7.28, 1.88 + up, 2.72, 0.55, 5, 0.08, 0.91)


class Pass:
    def __init__(self, scene, w=1024, h=576):
        self.s = scene
        c = self.c = gl.create_standalone_context(
            require=430, backend="egl", libegl="libEGL.so.1", libgl="libGL.so.1"
        )
        self.w, self.h = w, h
        pr = self.pr = c.program(vertex_shader=V, fragment_shader=F)
        pr["style"].value = scene.style
        pr["night"].value = int(scene.shot[1] == "2")
        pr["focal"].value = 0.802
        pr["velocity"].value = tuple(scene.velocity.tolist())
        pr["size"].value = (w, h)
        self.parts = []
        for balls, (v, ix), part in [
            (0, stick(), scene.rods),
            (1, sphere(), scene.spheres),
        ]:
            if not len(part):
                continue
            vb = c.buffer(v.tobytes())
            ib = c.buffer(ix.tobytes())
            props = c.buffer(np.array(part, "f4").tobytes())
            vao = c.vertex_array(
                pr,
                [
                    (vb, "3f 3f", "mesh", "normal"),
                    (props, "3f 3f 4f /i", "start", "end", "params"),
                ],
                index_buffer=ib,
            )
            self.parts.append((balls, vao, len(part)))
        self.fb = c.simple_framebuffer((w, h), components=4, dtype="f1")
        self.fb.use()
        c.enable(gl.DEPTH_TEST)
        # Accumulate all lens samples in a half-float target on the same GPU.
        self.out = c.texture((w, h), components=4, dtype="f2")
        self.mix = c.framebuffer(color_attachments=[self.out])
        self.plane = c.texture((w, h), components=4)
        self.fplane = c.framebuffer(color_attachments=[self.plane])
        ac = c.program(
            vertex_shader="""#version 430 core
        void main(){ gl_Position=vec4(vec2((gl_VertexID&1)*4-1,(gl_VertexID>>1)*4-1),0.,1.); }
        """,
            fragment_shader="""#version 430 core
        uniform sampler2D sampleTex;uniform float amount;out vec4 frag;
        void main(){frag=amount*texelFetch(sampleTex,ivec2(gl_FragCoord.xy),0);}
        """,
        )
        self.accum = ac
        self.fullscreen = c.vertex_array(ac, [])

    def image(self, t, count=18, expose=0.017, dof=1.6):
        self.mix.clear(0, 0, 0, 0)
        self.accum["amount"].value = 1.0 / count
        for i in range(count):
            x = (i + 0.5) / count
            self.pr["time"].value = t + expose * (x - 0.5)
            a = i * 2.399963
            d = math.sqrt((i * 0.75487766 + 0.1) % 1.0) * dof
            self.pr["jitter"].value = (
                (0.34 + i * 0.56984) % 1.0 - 0.5,
                (0.15 + i * 0.819) % 1.0 - 0.5,
            )
            self.pr["lens"].value = (d * math.cos(a), d * math.sin(a))
            self.c.enable_only(gl.DEPTH_TEST)
            self.fb.use()
            self.fb.clear(0, 0, 0, 0, depth=1.0)
            for mode, vao, num in self.parts:
                self.pr["ellipsoid"].value = mode
                vao.render(instances=num)
            self.c.copy_framebuffer(self.fplane, self.fb)
            self.mix.use()
            self.c.enable_only(gl.BLEND)
            self.c.blend_func = (gl.ONE, gl.ONE)
            self.plane.use(0)
            self.fullscreen.render(vertices=3)
        return np.frombuffer(
            self.mix.read(components=4, dtype="f2"), dtype="<f2"
        ).reshape(self.h, self.w, 4)
