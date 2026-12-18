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
#if defined(B28) || defined(B32)
uniform vec2 seat;
vec2 windowPixel(vec2 uv){
    // Same eye-to-glass intersection as cabinPoint, in drawing units.
    vec2 q=(uv-.5)*film;
    q+=vec2(-q.y,q.x)*seat.y;
    q.y-=seat.x*.801*film.x*(1.+.224*q.x/film.x)/.96;
    return (q/film+.5)*vec2(1280.,720.);
}
#endif
#ifdef B28
uniform sampler2D ribbon;
uniform vec4 ribbonBox;
uniform float drawn, melt;
void main(){
    vec2 uv=gl_FragCoord.xy/film;
    vec2 p=windowPixel(uv);
    vec3 col=texture(scene,uv).rgb;
    float ice=(noise(p*.042)-.5)*.22+(noise(p*.12)-.5)*.129+(hash(floor(p*1.47))-.5)*.053;
    float last=21.38-.0019*abs(p.x-724.)-.0051*(664.-p.y)-time;
    vec3 rim=pane(col,ferns,fernsBox,p,last+ice,1.);
    col=mix(col,rim,.8*smoothstep(0.,7.,623.+.073*p.x-p.y));
    // Let the whole figure catch the light. Vary the thaw by crystal,
    // keeping the face readable while the ice returns to the pane.
    float grit=hash(floor(p*.94))-.5;
    float glitter=ice+.32*grit+.13*(noise(p*.42)-.5);
    float start=time-4.62-.00136*(626.-p.y);
    float end=20.51-time-.00076*(626.-p.y);
    float cover=smoothstep(-.11,1.03,min(start,end)+glitter);
    vec3 character=pane(col,pip,pipBox,p,1.,1.);
    float flecks=smoothstep(.36,.5,grit)*(.5+.5*sin(13.*time+27.*ice));
    vec3 crystal=abs(character-col)*vec3(.46,.89,1.21)*(.46+flecks);
    col=mix(col,character,cover)+4.*cover*(1.-cover)*crystal;
    // A wave of frost, followed from the opposite end by the actual
    // projected position of the leading coach. Leave the water visible.
    float span=abs(p.y-(529.-.226*p.x));
    float open=(min(p.x,460.)-drawn)*.0039-.0045*span;
    float close=(p.x-melt)*.009+.004*span;
    float age=min(open,close)+ice*.87;
    vec3 ink=pane(col,ribbon,ribbonBox,p,age,.55);
    vec3 tint=mix(vec3(1.1,.98,.82),vec3(.83,1.04,1.2),smoothstep(-.02,.37,close));
    col+=max(vec3(0.),ink-col)*tint*.84;
    col=pane(col,spell,spellBox,p,1.,.14);
    finalColor=vec4(col,1.);
}
#elif defined(B32)
uniform sampler2D wool;
uniform vec4 woolBox;
uniform float offsetX;
void main(){
    vec2 uv=gl_FragCoord.xy/film;
    vec2 pixel=windowPixel(uv);
    vec2 p=pixel-vec2(offsetX,0.);
    vec3 bg=texture(scene,uv).rgb;
    float mask=smoothstep(0.,6.,623.+.073*pixel.x-pixel.y)
              *(1.-smoothstep(1184.,1193.,pixel.x+max(pixel.y-639.,0.)*.36));
    float ice=(noise(p*.042)-.5)*.22+(noise(p*.12)-.5)*.129+(hash(floor(p*1.47))-.5)*.053;
    float pa=time-2.16-.00369*length((p-vec2(375.,616.))*vec2(1.19,1.))+ice;
    vec2 v=p-origin;
    float da=time-8.98-.0104*length(v*vec2(.962,.91))+1.14*ice;
    da+=.19*smoothstep(5.,74.,-v.y);
    da-=.14*sin(atan(v.y,v.x)*8.+length(v)*.022)*smoothstep(5.,56.,length(v));
    da=max(da,(time-11.39)*.86);
    // Only the stem and a sprinkling of loose ice remain after Pip bows out.
    float dissolve=time-24.96+.00062*(616.-p.y)+ice*.74;
    float wash=smoothstep(-.07,.94,dissolve);
    float rim=smoothstep(-.09,.64,time-25.32+ice+.00051*abs(p.x-444.));
    vec3 lace=pane(bg,ferns,fernsBox,p,1.,1.);
    vec3 clear=mix(bg,lace,(1.-rim)*.78);
    vec3 art=pane(clear,pip,pipBox,p,pa,1.);
    art=pane(art,fawn,fawnBox,p,da,1.);
    art=pane(art,wool,woolBox,p,pa,.36);
    vec3 col=mix(art,clear,wash)+abs(art-clear)*(4.*wash*(1.-wash))*vec3(.24,.42,.54);
    col=pane(col,spell,spellBox,p,1.,.20);
    finalColor=vec4(mix(bg,col,mask),1.);
}
#else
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
#endif
