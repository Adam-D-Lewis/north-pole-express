#version 430 core
in vec3 branch;
in float elevation;
in float tone;
flat in float seed;
out vec4 frag;
float hash(vec3 p){
    p=fract(p*.1031);
    p+=dot(p,p.zyx+33.33);
    return fract((p.x+p.z)*p.y);
}
void main(){
    if(elevation< -13.8)discard;
    float fibre=hash(floor(branch*vec3(1.6,1.08,1.6)));
    vec3 pine=vec3(.043,.072,.147);
    vec3 frost=vec3(.582,.666,.816);
    float flurry=smoothstep(.35,.888,tone+.36*fibre-.18);
    vec3 c=mix(pine,frost,flurry*(.53+.43*seed));
    // At more distant shores the haze must soften, never invert, the needles.
    c=mix(c,vec3(.21,.292,.43),min(.57,.264+.0019*max(0.,branch.z-1500.)));
    c+=.032*fibre;
    frag=vec4(c,1.);
}
