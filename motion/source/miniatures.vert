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
    q.xz+=time*velocity;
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
