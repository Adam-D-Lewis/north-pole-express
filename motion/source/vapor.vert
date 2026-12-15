#version 430 core
uniform vec2 size, jitter;
uniform mat4 observer;
uniform vec4 course;
in vec3 center;
in vec4 puff;
out vec2 uv;
flat out vec4 properties;

void main(){
    uv=vec2(gl_VertexID&1,(gl_VertexID>>1)&1)*2.-1.;
    vec3 q=center;
    q.xz=mat2(course.z,course.w,-course.w,course.z)*(q.xz+course.xy);
    q.xy+=vec2(1.14,1.)*puff.x*uv;
    q=(observer*vec4(q,1.)).xyz;
    properties=puff;
    vec2 pixel=vec2(.5,.417)+vec2(.801,-.801*size.x/size.y)*q.xy/q.z+jitter/size;
    gl_Position=vec4((2.*pixel-1.)*q.z,q.z-1.,q.z);
}
