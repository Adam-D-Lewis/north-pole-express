#version 430 core
// Same parametric folds, filament spectra and 1280x720 reference space as
// pilot/source/firmament.py. Evaluate the moving ribbons on the GPU.
uniform float time;
in float filament;
out vec4 ray;
void main() {
    float f=float(gl_VertexID/8000);
    float q=float((gl_VertexID%8000)/2)/3999.;
    float a=q*22.8+.082*time+.33*f;
    float x=455.+918.*q+29.*sin(1.22*a)+11.4*cos(a*2.3)+8.1*sin(a*3.5-.091*time)-31.*f;
    float y=169.-222.*pow(q,.73)+10.2*sin(a+.44)+6.05*sin(a*2.6+.14*time)+2.38*sin(a*5.6-.154*time)-18.*f;
    float h=31.+47.*q+15.*cos(14.8*q-.34*time)+4.*sin(q*64.-.2*time);
    float pulse=.7+.25*sin(19.*q-.24*time)+.104*sin(9.*q+.56*time);
    float opacity=min(1.,q*8.26)*min(1.,(1.-q)*5.)*pulse*(.89+.31*cos(.14*time-1.16));
    float k=(gl_VertexID&1)==0?-3.:111.;
    x+=k*(.35+.13*sin(.85*a));
    y-=k;
    gl_Position=vec4(vec2(x/1280.,y/264.)*2.-1.,0.,1.);
    ray=vec4(k,h,filament*opacity,f);
}
