#version 430 core
// Frost on the inner face of the glass. Textures contain premultiplied
// pigments from the independently exposed drawings, in unlit window space.
uniform sampler2D scene, pip, fawn, ferns, spell;
uniform vec4 pipBox,fawnBox,fernsBox,spellBox;
uniform vec2 film;
uniform vec2 origin;
uniform float time, thaw;
out vec4 finalColor;

float hash(vec2 p){
    vec3 q=fract(p.xyx*.1031);
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
    vec2 i=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1.,0.)),f.x),
               mix(hash(i+vec2(0.,1.)),hash(i+vec2(1.)),f.x),f.y);
}
float sq(float u){return u*u;}
vec3 pane(vec3 base,sampler2D artwork,vec4 box,vec2 p,float age,float crystal){
    vec2 uv=(p-box.xy)/box.zw;
    if(any(lessThan(uv,vec2(0.)))||any(greaterThan(uv,vec2(1.)))||age<-.09)return base;
    float lod=log2(textureSize(artwork,0).x/box.z*1280./film.x);
    vec4 a=textureLod(artwork,uv,max(0.,lod-.32));
    vec4 cloud=textureLod(artwork,uv,lod+2.82);
    vec4 soft=textureLod(artwork,uv,lod+1.01);
    float reveal=smoothstep(-.035,.16,age);
    float front=exp(-sq((age-.072)/.092));
    float grain=hash(floor(p*1.63));
    float flash=smoothstep(.87,.99,grain)*pow(max(0.,sin(6.77*time+63.*hash(floor(p*.32)))),7.);
    float thin=clamp(1.-a.r*.95,0.,1.);
    vec3 frost=a.rgb*(1.+crystal*(.13+.22*thin)*(grain-.49));
    // Warm, softly scattering cores. Frost remains translucent between veins.
    frost+=crystal*vec3(.31,.41,.54)*a.r*(.037+flash*1.32);
    float warmth=smoothstep(.25,.89,crystal);
    frost*=mix(vec3(1.),vec3(.94,.893,.86),warmth);
    float scatter=clamp(.36*soft.a+.48*cloud.a,0.,.61)*crystal*reveal;
    base=mix(base,vec3(.025,.063,.155),scatter);
    vec3 edge=vec3(.72,.83,1.)*front;
    vec3 ice=mix(frost,vec3(a.a)*vec3(.84,.95,1.12),front);
    vec3 outCol=base*(1.-a.a*reveal)+ice*reveal;
    outCol+=reveal*(1.-.8*a.a)*(.163*soft.rgb+.208*cloud.rgb)*vec3(1.,.84,.77);
    outCol+=edge*(cloud.r*.52+soft.r*.48);
    return outCol;
}
void main(){
    vec2 uv=gl_FragCoord.xy/film;
    vec2 p=uv*vec2(1280.,720.);
    vec3 col=texture(scene,uv).rgb;
    float branches=(noise(p*.042)-.5)*.22+(noise(p*.12)-.5)*.129+(hash(floor(p*1.47))-.5)*.053;
    float pa=time-2.16-.00369*length((p-vec2(375.,616.))*vec2(1.19,1.))+branches;
    vec2 v=p-origin;
    float da=time-8.98-.0104*length(v*vec2(.962,.91))+1.14*branches;
    da+=.19*smoothstep(5.,74.,-v.y);
    da-=.14*sin(atan(v.y,v.x)*8.+length(v)*.022)*smoothstep(5.,56.,length(v));
    // Time is monotone for a finished drawing, also on the subsequent leap.
    da=max(da,(time-11.39)*.86);
    vec3 rim=pane(col,ferns,fernsBox,p,1.,1.);
    col=mix(col,rim,.77);
    col=pane(col,pip,pipBox,p,pa,1.);
    col=pane(col,fawn,fawnBox,p,da,1.);
    col=pane(col,spell,spellBox,p,1.,.2);
    if(thaw>0.){
        float wave=.57+.00059*(720.-p.y)+.00032*abs(p.x-507.)+branches*.45;
        float m=smoothstep(wave-.55,wave+.65,thaw);
        vec3 bg=texture(scene,uv).rgb;
        col=mix(col,bg,m)+abs(col-bg)*4.*m*(1.-m)*vec3(.21,.34,.43);
    }
    finalColor=vec4(col,1.);
}
