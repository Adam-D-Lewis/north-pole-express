#version 430 core
layout(location=0) in vec3 mesh;
layout(location=1) in vec3 normal;
layout(location=2) in vec3 a;
layout(location=3) in vec3 b;
layout(location=4) in vec4 instance;
layout(location=5) in vec2 surface;
uniform int shape, pass;
#ifdef B22
uniform mat4 observer;
uniform float rise;
#endif
#ifdef B21
uniform vec2 sunKey;
#else
const vec2 sunKey=vec2(.71,.94);
#endif
uniform float time;
uniform vec2 size, velocity, subpixel, lens;
uniform vec4 course=vec4(0.,0.,1.,0.);
#ifdef B25
uniform vec3 axle;
#endif
#ifdef B26
// Each row holds the centre and direction of one rigid carriage. The
// velocity is local to this exposure, measured along the very same arc.
uniform vec4 stock[8], advancing[8];
uniform vec3 mileage;
#endif
#ifdef B30
uniform vec4 moored[4];
#elif defined(B28)
uniform vec4 moored[3];
#endif
#ifdef B29
uniform vec4 railAxis;
uniform vec2 front;
out float formed;
#endif
#ifdef B30
uniform sampler2D inclinePath;
uniform vec4 incline[8];
uniform float arcStep;
out float alongLine;
// Reframe a point on the straight model around its actual rail centre.
void climb(vec2 axis,vec2 side,inout vec3 position,inout vec3 N){
    vec2 q=position.xz-railAxis.xy;
    alongLine=dot(q,axis);
    float u=(alongLine / arcStep+.5)/float(textureSize(inclinePath,0).x);
    vec3 root=textureLod(inclinePath,vec2(u,.25),0.).xyz;
    vec3 forward=normalize(textureLod(inclinePath,vec2(u,.75),0.).xyz);
    vec3 right=normalize(vec3(forward.z,0.,-forward.x));
    vec3 up=cross(forward,right);
    position=root+right*dot(q,side)+up*(position.y+2.66);
    N=forward*dot(N.xz,axis)+right*dot(N.xz,side)+up*N.y;
}
#endif
out vec3 position, N;
#ifdef B21
out vec2 faceCoord;
#endif
out vec3 lightSpace;
out vec2 overhead;
flat out vec2 pigment;

uniform vec4 stage;
vec2 atlas(vec2 p) { return (p+stage.xy)/stage.zw; }

void main() {
#ifdef B30
    alongLine=0.;
#endif
    pigment=instance.zw;
    if (shape==0) {
        vec3 axis=normalize(b-a);
        vec3 u=normalize(cross(axis,vec3(.94,.13,.17)));
        vec3 v=cross(axis,u);
        position=mix(a,b,mesh.z)+(u*mesh.x+v*mesh.y)*mix(instance.x,instance.y,mesh.z);
        N=normal.x*u+normal.y*v+axis*(instance.x-instance.y)/length(b-a);
    } else if (shape==1) {
        position=a+b*mesh;
        N=normal/b;
    } else {
        position=mesh;
        N=normal;
        pigment=surface;
    }
#ifdef B29
    formed=0.;
#ifdef B30
    if(pigment.x==54.){
        float age=time-pigment.y;
        float seed=fract(a.x*1.341+a.z*2.76);
        float span=.34+.28*seed;
        if(pass<2||age<=0.||age>=span){gl_Position=vec4(2.,2.,2.,1.);return;}
        float u=age/span;
        float glow=smoothstep(0.,.17,u)*(1.-smoothstep(.34,1.,u));
        vec3 drift=vec3(2.8*seed-1.4,6.9*sin(17.*seed)-4.9*age,1.37*cos(21.*seed));
        position=a+(position-a)*glow+age*drift;
    }
#endif
    if(pigment.x>=45. && pigment.x<54.){
        float tip=front.x+front.y*(time-mileage.x);
        if(pass<2 || tip<=0.){gl_Position=vec4(2.,2.,2.,1.);return;}
        vec2 axis=railAxis.zw;
        vec2 side=vec2(axis.y,-axis.x);
        float x=dot(position.xz-railAxis.xy,axis);
        bool glint=pigment.x==53.;
        bool timber=!glint && pigment.y>0.;
        float pivot=glint?tip:(timber?pigment.y:x);
        float gap=tip-pivot;
        formed=glint?0.:tip-x;
        // The ice fans out as it grows, then settles onto the gauge.
        // By the time the plough arrives, everything is immobile.
#ifdef B30
        // The wave moves farther in a beat as it races away. Give the
        // ties a little more room to complete their roll at the far end.
        float rollGap=gap/(1.+smoothstep(70.,470.,pivot)*1.75);
#else
        float rollGap=gap;
#endif
        float spread=(1.-smoothstep(22.,57.,rollGap))*smoothstep(13.,37.,pivot);
        float c=cos(1.19*spread),s=sin(1.19*spread);
        float width=1.+.24*spread;
        if(glint){
            // One pinpoint touches the pile. Split it across the gauge
            // over the first metre, then keep both stars upright as the
            // rails roll into place.
            vec3 center=vec3(railAxis.x,-2.74,railAxis.y);
            center.xz-=side*.95*pigment.y;
            vec3 rays=position-center;
            float split=smoothstep(0.,1.,sqrt(tip));
            center.xz+=axis*tip+side*(1.-split)*.95*pigment.y;
            center.y+=.08*(1.-split);
            float flash=.97+.14*cos(time*4.71+1.53*pigment.y);
#ifdef B30
            // A specular flare remains visible as the two tips recede
            // into one point. The gauge itself stays at full scale.
            flash*=1.+.5*smoothstep(63.,445.,tip);
#endif
            position=center+mix(.17,flash,split)*rays;
            position.y+=.08*(1.-c)+.95*pigment.y*width*s;
            position.xz-=side*((c*width-1.)*.95*pigment.y+.08*s);
        }else{
            if(timber){
                // The first couple of ties at the pier lock sooner, while
                // the sparks are still picking up speed.
                float solid=smoothstep(.15,min(6.4,.74+pivot),gap);
                vec2 root=railAxis.xy+pivot*axis;
                position.xz=mix(root,position.xz,solid);
                position.y=mix(-3.21,position.y,solid)-.64*spread*spread;
            }
            float h=position.y+2.66;
            float z=dot(position.xz-railAxis.xy,side);
            position.y+=h*(c-1.)-width*z*s;
            position.xz+=side*((c*width-1.)*z+h*s);
            float turn=dot(N.xz,side);
            N.xz+=side*((c-1.)*turn+N.y*s);
            N.y=c*N.y-s*turn;
        }
        position.y+=1.29*spread;
#ifdef B30
        climb(axis,side,position,N);
#endif
    }
#endif
#ifdef B28
    if (pigment.x>=8192.) {
        if(pass<2) {gl_Position=vec4(2.,2.,2.,1.); return;}
        int i=int((pigment.x-8192.)/64.);
        pigment.x-=8192.+float(i)*64.;
        vec4 keel=moored[i];
        float t=time-414.+float(i)*2.78;
        float lift=.037*sin(1.93*t)+.023*cos(3.23*t);
        float roll=.011*sin(1.62*t+.88)+.0051*cos(3.549*t);
        float pitch=.0037*cos(1.71*t)+.0016*sin(2.2*t);
        vec3 pivot=vec3(keel.x,-13.8,keel.y);
        vec3 u=vec3(keel.z,0.,keel.w);
        vec3 spin=roll*u+pitch*vec3(-keel.w,0.,keel.z);
        vec3 axis=normalize(spin+vec3(0.,1e-10,0.));
        vec3 p=position-pivot;
        float a=length(spin);
        position=pivot+cos(a)*p+(1.-cos(a))*dot(axis,p)*axis+sin(a)*cross(axis,p);
        position.y+=lift;
        N=cos(a)*N+(1.-cos(a))*dot(axis,N)*axis+sin(a)*cross(axis,N);
    }
#endif
#ifdef B26
    if (pigment.x>=128.) {
        if (pass<2) { gl_Position=vec4(2.,2.,2.,1.);return; }
        int tag=int(pigment.x)-128;
        int moving=tag/512;
        int car=tag/64%8;
        pigment.x=float(tag%64);
        float dt=time-mileage.x;
        vec4 coach=stock[car]+dt*advancing[car];
        if (moving>0){
            float theta=-(mileage.y+dt*mileage.z)/1.122;
            vec2 crank=vec2(cos(theta),sin(theta));
            if (moving<=3){
                mat2 rotor=mat2(crank.x,crank.y,-crank.y,crank.x);
                vec2 hub=vec2(-2.2+float(moving-1)*2.49,1.122);
                position.xy=hub+rotor*(position.xy-hub);
                N.xy=rotor*N.xy;
            }else if (moving==4){
                position.xy+=.544*crank;
            }else{
                // The end inside the steam chest slides horizontally.
                float w=clamp((5.96-position.x)/3.18,0.,1.);
                position.xy+=.544*vec2(crank.x,w*crank.y);
            }
        }
#ifdef B30
        vec2 grade=incline[car].xy+dt*incline[car].zw;
        float cp=cos(grade.y),sp=sin(grade.y);
        mat2 pitch=mat2(cp,sp,-sp,cp);
        position.xy=pitch*position.xy;
        position.y+=grade.x;
        N.xy=pitch*N.xy;
#endif
        mat2 turn=mat2(coach.z,coach.w,-coach.w,coach.z);
        position.xz=coach.xy+turn*position.xz;
        position.y-=2.66;
        N.xz=turn*N.xz;
    }
#endif
#ifdef B25
    // The mill wheel is cut in local x/y. The river and the camera use
    // exactly the same position and shutter time as the moving paddles.
    if (pigment.x>=64.) {
        if (pass<2) { gl_Position=vec4(2.,2.,2.,1.);return; }
        float angle=.234*(time-571.)+.021*sin(.94*(time-571.));
        float c=cos(angle),s=sin(angle);
        mat2 turn=mat2(c,s,-s,c);
        position.xy=axle.xy+turn*(position.xy-axle.xy);
        N.xy=turn*N.xy;
        pigment.x-=64.;
    }
#endif
#ifdef B21
    vec2 corners[6]=vec2[](vec2(0),vec2(1,0),vec2(1),vec2(0),vec2(1),vec2(0,1));
    faceCoord=corners[gl_VertexID%6];
    if(pigment.x==24. || (pigment.x==2.&&shape==1)){
        // The padded ridge line and wind-packed blanket sit unevenly on the timber.
        vec3 q=position;
        position.y+=.058*sin(q.x*3.61+.42*q.z+.89*sin(q.z*5.))+ .022*sin(8.2*q.z-5.11*q.x);
    }
#endif
    float height=(28.-position.y)/49.;
    vec2 key=sunKey;
    lightSpace=vec3(atlas(position.xz-key*position.y),height);
    overhead=atlas(position.xz);
    if(pass<2) {
        vec2 xy=pass==0?lightSpace.xy:overhead;
        gl_Position=vec4(xy*2.-1.,height*2.-1.,1.);
        return;
    }
    vec3 q=position;
    q.xz=mat2(course.z,course.w,-course.w,course.z)*(q.xz+time*velocity+course.xy);
    if(pass==2)q.y=-27.6-q.y;
#ifdef B22
    // The water shader samples the reflected set along the incoming ray.
    if(pass==2)q.y-=rise;
    else q=(observer*vec4(q,1.)).xyz;
#endif
    vec2 px=vec2(.5,.417)*size+q.xy*vec2(1.,-1.)*size.x*.801/q.z;
    float blur=clamp(.26+abs(29./max(1.,q.z)-.55)*.66,.26,4.);
    px+=subpixel+lens*blur*size.x/1280.;
    gl_Position=vec4((2.*px/size-1.)*q.z,q.z-1.,q.z);
}
