#version 430 core
uniform vec2 ride;
uniform vec4 course=vec4(0.,0.,1.,0.);
uniform float time;
uniform float climb=0.;
in vec3 position,normal;
in vec4 fold;
in vec2 seam;
out vec3 N;
out vec4 yarn;
out vec2 edge;
out float elevation;
void main(){
    vec3 q=position;
    q.y-=climb;
    q.xz=mat2(course.z,course.w,-course.w,course.z)*(q.xz+ride*time+course.xy);
    vec2 screen=vec2(.5,.417)+q.xy/q.z*vec2(.801,-.801*16./9.);
    gl_Position=vec4((screen*vec2(2.,4.)-1.)*q.z,q.z-1200.,q.z);
    elevation=position.y;
    N=normal;
    yarn=fold;
    edge=seam;
}
