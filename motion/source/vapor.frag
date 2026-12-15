#version 430 core
in vec2 uv;
flat in vec4 properties;
out vec4 color;

float hash(vec2 p) {
    vec3 q=fract(p.xyx*vec3(.1031,.1011,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float noise(vec2 p) {
    vec2 a=floor(p),b=fract(p);
    b*=b*(3.-2.*b);
    return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),
               mix(hash(a+vec2(0,1)),hash(a+1.),b.x),b.y);
}
void main(){
    float seed=properties.z;
    float age=properties.w;
    if(age<0.){
        float a=properties.y*exp(-dot(uv,uv)*3.48);
        color=vec4(a*vec3(1.0,.683,.361),a);
        return;
    }
    vec2 sampleAt=uv*2.91+vec2(seed*.53+age*.42,seed*2.21-age*.52);
    float curl=noise(sampleAt);
    float n=curl+.44*noise(sampleAt*2.12+curl)+.19*noise(sampleAt*5.73);
    float r=length(uv);
    float puff=1.-smoothstep(.047,.94,r+.31*(.827-n));
    float a=properties.y*puff*(.66+.34*n)*(1.-smoothstep(.81,1.,r));
    float frost=.3+.33*uv.y+.26*n+.26*exp(-age*.59);
    vec3 tint=mix(vec3(.241,.291,.45),vec3(.962,.956,.971),frost);
    tint+=vec3(.18,.092,.024)*exp(-age*2.74);
    color=vec4(tint*a,a);
}
