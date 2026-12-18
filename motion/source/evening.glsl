// B21. An independent sky, water and pair of curtains replace all of the
// exterior light in the B14 framing reference. Distances are world metres.
uniform sampler2D evening, surface, textile, lightsNorth;
uniform vec2 moonPosition;
#ifdef B33
uniform vec2 trackOffset;
#endif
// Passing under cover

vec3 skyTone(vec3 x) {
    vec3 col=sqrt(clamp((x*(2.51*x+.048))/(x*(2.43*x+.6)+.162),0.,1.));
    col*=1.036-.033*col;
    return min((col+col*(1.-col)*.046)*.975+vec3(.022,.025,.043),vec3(1.));
}

vec3 dusk(vec2 uv) {
    vec2 px=uv*vec2(1280.,720.);
#ifdef B25
    vec3 green;
    vec3 ink=wideSky(px,green);
#else
    vec2 c=vec2(uv.x,uv.y*2.);
    vec3 ink=textureLod(evening,c,0.).rgb;
    vec2 ray=px/vec2(1280.,264.);
    vec3 green=textureLod(lightsNorth,ray,1.32).rgb*.67+
               textureLod(lightsNorth,ray,2.7).rgb*.37+
               textureLod(lightsNorth,ray,4.1).rgb*.34;
    green*=1.-brush(185.,254.,px.y);
#endif
    float star=brush(.086,.45,ink.r)*brush(33.,59.,length(px-moonPosition));
    ink+=ink*star*.13*sin(1.6*time+.041*px.x+.015*px.y);
    // A quieter part of the same evening, with the moon still above the
    // left-hand valley. A veil of haze sits low along the far shore.
    vec3 tint=vec3(.55,.629,.774);
    float fade=brush(110.,278.,px.y);
    vec3 sky=skyTone(ink*tint+.48*green);
    sky*=1.-.144*fade;
    return sky;
}

float ripple(vec2 coord, float lod){
    return textureLod(surface,coord,lod).r;
}

vec3 silk(vec2 uv) {
    vec2 ref=vec2(1280.,720.)*uv;
    float y=max(uv.y-.417,.00025);
#ifdef B22
    float z=(13.8+rise)*.801*size.x/(size.y*y);
#else
    float z=13.8*.801*size.x/(size.y*y);
#endif
    vec2 point=vec2((uv.x-.5)*z/.801,z);
#ifdef B25
    point=mat2(course.z,-course.w,course.w,course.z)*point-course.xy;
#else
    point-=ride*time;
#ifdef B33
    point-=trackOffset;
#endif
#endif
    // Use the actual Mo i Rana wavelets. Filter their footprints at grazing
    // angles so the wave highlights near the horizon do not crawl.
    vec2 cell=(point+vec2(431.,0.))*vec2(6.77,5.06)+vec2(-.481,.635)*time;
    vec2 q=cell/1536.;
#ifdef B30
    float footprint=max(z*z*5.06/(.801*size.x*(13.8+rise)),z*6.77/(.801*size.x));
#else
    float footprint=max(z*z*5.06/(.801*size.x*13.8),z*6.77/(.801*size.x));
#endif
    float lod=clamp(log2(max(1.,footprint))-.33,0.,5.6);
    float a=ripple(q,lod+.22);
    float b=ripple(q*vec2(.39,.56)+vec2(.045,-.083)+vec2(.00016,-.00078)*time,max(0.,lod-.71));
    float c=ripple(q*vec2(.17,.31)+vec2(.422,.229)+vec2(.00031,.00043)*time,max(.27,lod-1.38));
    float d=ripple(q*vec2(.92,1.28)+vec2(.62,.34)+vec2(-.00036,.00051)*time,lod+.52);
    float ridge=.67*a+.34*b+.23*c+.14*d;
    float distanceFade=1.-brush(122.,428.,z);
    float face=.5+.5*tanh(1.16*ridge);
    vec3 water=mix(vec3(.082,.137,.225),vec3(.198,.26,.419),.38+.48*face+.11*c);
    water*=.95+.10*b+.05*a;
    water+=vec3(.032,.031,.028)*(1.-distanceFade);
    // Rough water integrates rays over a tall and rather narrow cone. Keep
    // only the coloured light and a low-frequency contact shadow from the set.
    float delta=brush(.028,.171,y);
    vec2 facet=vec2(.0046*(a+.71*c),.022*(b-.43*c+.45*d))*delta;
    float width=clamp(.025+.224*y,.029,.108);
    vec3 warm=vec3(0.);
    float blocked=0.;
    float weight=0.;
#ifdef B28
    float silver=0.;
#endif
    for(int i=-5;i<=5;i++){
        float h=float(i)/5.;
        vec2 st=uv+facet+vec2(facet.x*h*.41,h*width-.039*y);
        float w=exp(-h*h*2.74);
        vec4 average=textureLod(reflection,st,3.48+log2(size.x/1280.)+.79*abs(h));
#ifdef B28
        silver+=w*max(0.,average.b-average.g-.29*average.a);
#endif
        float energy=max(0.,average.r-.81*average.b-.14*average.a);
        warm+=w*energy*vec3(1.,.485+.21*average.g,.195+.16*average.b);
        blocked+=w*average.a;
        weight+=w;
    }
    warm/=weight;
    blocked/=weight;
    vec4 underside=textureLod(reflection,uv+.46*facet,3.41+log2(size.x/1280.));
    water*=1.-.22*blocked-.16*underside.a;
    float flash=pow(clamp(.416+.269*ridge+.069*b,0.,1.),2.13);
    vec3 light=warm*(.47+flash*3.49);
    vec3 sparks=textureLod(reflection,uv+1.36*facet-vec2(0.,.21*y*face),2.62+log2(size.x/1280.)).rgb;
    light+=vec3(1.,.71,.29)*max(0.,sparks.r-1.31*sparks.b-.17)*(.063+.86*flash);
    water+=light;
#ifdef B28
    water+=vec3(.46,.81,1.)*(silver/weight)*(.26+1.71*flash);
    // A faint, broken reflection of the aurora above this stretch of sea.
    vec3 jade;
    wideSky(vec2(ref.x+7.6*c+9.7*a,600.48-ref.y+19.*b+13.*d),jade);
    water+=jade*vec3(.18,.381,.373)*(.44+flash*1.74)*(1.-blocked);
#endif
    float slide=ref.x-moonPosition.x+3.3*cos(time*.513)+6.36*a+4.19*c;
    float spread=31.+.171*max(0.,ref.y-350.);
    float glint=exp(-sq(slide/spread));
    float veil=exp(-sq(slide/(spread*2.35)));
    float lobe=exp(-sq((ref.y-484.)/207.));
    float shine=min(1.,pow(max(0.,ridge+.197),2.73)*.245);
    float path=(.035*veil+glint*.17+shine*glint*.777)*lobe;
    path*=brush(305.,373.,ref.y)*(1.-.81*blocked)*(1.-.74*underside.a);
    water+=vec3(1.,.787,.489)*path;
    float displace=.39*noise(vec2(c,b)+time*.032)+.49*ridge;
    water+=vec3(.067,.145,.198)*smoothstep(.429,.964,displace)*(.49+.128*c);
#ifdef B25
    if (axle.z>0.) {
        // A line of aerated water where the scoops leave the stream.
        vec2 p=point-axle.xz;
        float phase=.234*(time-571.)+.021*sin(.94*(time-571.));
        float spray=exp(-sq((p.x-2.5-.74*a)/1.46)-sq((p.y+.516*b)/1.71));
        float wave=length((p-vec2(2.,0.))*vec2(.76,1.34));
        float wash=exp(-wave*.217)*(.5+.5*cos(wave*3.4-24.*phase+.57*d));
        float foam=.41*spray+.139*wash+.13*exp(-sq(p.x/3.8)-sq(p.y/1.51));
        water+=vec3(.488,.621,.796)*foam*(.45+.67*smoothstep(-.43,.52,b+.82*a));
    }
#endif
    return water;
}

vec3 landscape(vec2 uv){
    vec4 mountain=textureLod(relief,vec2(uv.x,uv.y*2.),max(.04,log2(float(textureSize(relief,0).x)/size.x))).rgba;
#ifdef B31
    // Across open water the sea picks up the low band of peach in the sky.
    // Work on the level ray so the horizon follows the tilt of the coach.
    float h=uv.y-.417;
    vec3 sunset=dusk(vec2(uv.x,min(.417,uv.y)));
    vec3 water=h>-.0012?silk(uv):vec3(0.);
    water=mix(water,sunset*vec3(.88,.94,.99),.43*exp(-abs(h)*31.));
    vec3 base=mix(sunset,water,smoothstep(-.0012,.0012,h));
    float aloft=smoothstep(11.,56.,rise);
    float air=.31+.16*aloft+.23*(1.-smoothstep(.005,.046,abs(h)));
    mountain.rgb=mix(mountain.rgb,mountain.a*mix(vec3(.237,.302,.47),sunset,.27),air);
    // At altitude the distant end of the cloud deck lies across the
    // waterline. Veil the base of the peaks and the water together.
    vec3 farCoast=base*(1.-mountain.a)+mountain.rgb;
    float belt=exp(-sq((h-.006)/.032));
    vec3 vapour=mix(vec3(.334,.379,.554),sunset,.34);
    return mix(farCoast,vapour,.87*aloft*belt);
#else
    vec3 base=uv.y<.417?dusk(uv):silk(uv);
    return base*(1.-mountain.a)+mountain.rgb;
#endif
}

// Keep the exact cup and coaster. Estimate foreground coverage only where the
// original lake touches the porcelain. A red key alone leaves its dark blue
// backing mixed into the pixels of the rim and the hole in the handle.
void porcelain(vec2 p,vec3 source,inout float gap,inout vec3 ceramic) {
    if (p.x<196.||p.x>382.||p.y<710.||p.y>837.)return;
    if (p.y>754.&&p.x>212.&&p.x<318.)return;
    if (p.y>829. && p.x<344.) return;
    vec3 backing=vec3(.004,.048,.151);
    float key=source.r-.36*source.b;
    float low=key,high=key;
    vec3 neighbour=source;
    for(int j=0;j<12;j++){
        float a=float(j)*.52359878;
        vec2 step=vec2(cos(a),sin(a));
        vec3 c=textureLod(plate,(p+step*3.27)/vec2(1672.,941.),0.).rgb;
        float v=c.r-.36*c.b;
        if(v>high){high=v;neighbour=c;}
        low=min(low,v);
    }
    // A key transition lies within a few texels of a cool, dark pixel.
    float a=brush(.17,.84,(key+.036)/max(.44,high+.036));
    a=mix(a,1.-gap,brush(.032,.148,low));
    a*=brush(.043,.23,key);
    vec3 lifted=max(vec3(0.),source-(1.-a)*backing)/max(.35,a);
    vec3 edge=mix(neighbour,lifted,brush(.35,.97,a));
    ceramic=mix(edge,source,brush(.81,1.,a));
    // The honey-coloured bloom outside the top rim is brighter than the
    // original key. Use its own coverage ramp, then sample the clean glaze
    // just inside it. No dark backing should survive on bright snow.
    float outer=1.-brush(752.,760.,p.y);
    if(p.x>325.)outer=max(outer,1.-brush(766.,775.,p.y));
    float edgeOnly=outer*brush(.61,.79,high)*(1.-brush(.17,.44,low));
    float glaze=brush(.37,.922,source.r);
    a=mix(a,glaze,edgeOnly);
    ceramic=mix(ceramic,neighbour,edgeOnly*(1.-brush(.79,.99,source.r)));
    float crest=1.-brush(741.,746.,p.y);
    if(p.x<215.)crest=1.-brush(747.,752.,p.y);
    if(p.x>313.)crest=1.-brush(741.+.52*(p.x-313.),746.+.52*(p.x-313.),p.y);
    if(p.x>328.)crest=1.-brush(764.+.012*sq(max(0.,p.x-337.)),769.+.012*sq(max(0.,p.x-337.)),p.y);
    a=mix(a,glaze,crest);
    ceramic=mix(ceramic,neighbour,crest*(1.-brush(.78,.957,source.r)));
    gap=1.-a;
}

vec3 woolCurtains(vec3 color,vec2 p,float lamp) {
    float x=min(p.x,1672.-p.x);
    if(x>147.)return color;
#ifdef B26
    // The upper loops extend 16 pixels beyond B14 at full lift.
    vec2 dims=vec2(320.,960.);
    vec2 uv=vec2(p.x<160.?p.x:p.x-1352.,p.y+16.)/dims;
#else
    vec2 uv=vec2(p.x<160.?p.x:p.x-1352.,p.y)/vec2(320.,944.);
#endif
    vec4 velvet=texture(textile,uv);
    // The cloth sits in front of the jamb and casts a penumbra on the wood.
    vec2 offset=vec2((p.x<160.?-1.:1.)*7.,-3.)/vec2(320.,944.);
    float shade=textureLod(textile,uv+offset,4.28).a;
#ifdef B22
    hem(p,offset,velvet,shade);
#endif
    vec3 behind=color*(1.-.6*shade);
    return behind*(1.-velvet.a)+velvet.rgb*vec3(1.,.85,.94)*(1.+lamp);
}
