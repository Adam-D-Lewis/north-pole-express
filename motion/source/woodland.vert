#version 430 core
// Conifers on the opposite shore. Seven overlapping tapered boughs per tree.
in vec3 root;
in vec3 tree;
uniform vec2 ride;
uniform vec4 course=vec4(0.,0.,1.,0.);
uniform float time;
uniform float climb=0.;
out vec3 branch;
out float elevation;
out float tone;
flat out float seed;
float rnd(float k){return fract(sin(k*781.54)*193.631);}
void main(){
    seed=tree.z;
    float row=float(gl_VertexID/18);
    int corner=gl_VertexID%3;
    float a=float((gl_VertexID/3)%6)*1.04719755+row*1.761+seed*6.28;
    float angle=a+(corner==1?1.04719755:0.);
    float h=tree.x;
    float r=tree.y*(.32+row*.111)*(.89+.16*rnd(seed+row));
    vec3 p=root;
    float base= (1.-row*.129);
    vec2 lateral=vec2(cos(angle),sin(angle));
    p.y+=h*base;
    if(corner!=2){
        float irregular=.90+.14*rnd(cos(angle)+seed);
        p.xz+=r*lateral*irregular;
        p.y-=h*(.231+.036*rnd(cos(angle)+seed));
    }
    p.x+=h*.081*(seed-.5)*base;
    elevation=p.y;
    branch=p;
    p.y-=climb;
    tone=.41+.21*seed-.24*cos(a+.44)+.099*rnd(row+seed)+.29*float(corner==2);
    p.xz=mat2(course.z,course.w,-course.w,course.z)*(p.xz+time*ride+course.xy);
    vec2 screen=vec2(.5,.417)+p.xy/p.z*vec2(.801,-.801*16./9.);
    gl_Position=vec4((screen*vec2(2.,4.)-1.)*p.z,p.z-1200.,p.z);
}
