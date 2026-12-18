#version 430 core
uniform sampler2D plate,land,snow,reflection,isle,relief;
uniform vec3 lamps[3];
uniform vec3 chimney;
uniform int passing;
uniform vec2 size,ride;
uniform float time;
out vec4 result;

// A fixed practical window, viewed at the original angle.
float sq(float x) { return x*x; }
float hash(vec2 p) {
    vec3 p3=fract(vec3(p.xyx)*.1031);
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float noise(vec2 p) {
    vec2 a=floor(p),b=fract(p); b*=b*(3.-2.*b);
    return mix(mix(hash(a),hash(a+vec2(1.,0.)),b.x),
               mix(hash(a+vec2(0.,1.)),hash(a+1.),b.x),b.y);
}
float brush(float low,float high,float x) { return smoothstep(low,high,x); }
float windowMask(vec2 v,vec3 rgb) {
    if(passing!=0) {
        float floorY=816.+.073*v.x;
        float edge=max(max(81.-v.x,v.x-1559.),max(18.-v.y,v.y-floorY));
        if(v.x<188. && v.y>720.)edge=max(edge,length(v-vec2(188.,720.))-106.);
        if(v.x>1472. && v.y>834.)edge=max(edge,length(v-vec2(1472.,834.))-86.);
#ifdef B26
        // Meet the flat head rail tangentially on both sides.
        if(v.x<220. && v.y<164.)edge=max(edge,length(v-vec2(220.,164.))-138.-8.*brush(141.,220.,v.x));
        if(v.x>1430. && v.y<150.)edge=max(edge,length(v-vec2(1430.,150.))-129.-3.*(1.-brush(1430.,1490.,v.x)));
#else
        if(v.x<214. && v.y<164.)edge=max(edge,length(v-vec2(220.,164.))-138.);
        if(v.x>1430. && v.y<150.)edge=max(edge,length(v-vec2(1430.,150.))-129.);
#endif
        float gap=1.-brush(-4.,.5,edge);
        float warm=brush(.0,.115,rgb.r-.72*rgb.b);
#ifndef B21
        if(v.x<306.&&v.y<180.)gap*=1.-warm;
#endif
#ifdef B21
        if(v.x>202.&&v.x<376.&&v.y>704.) {
#else
        if(v.x<392.&&v.y>704.) {
#endif
            if(v.y>750.&&v.x>211.&&v.x<320.)return 0.;
            gap*=1.-brush(.012,.075,rgb.r-.74*rgb.b);
        }
        // Frost is attached to the glass. Limit this key to the trim so
        // windows on the opposite shore really pass out of sight.
        float rim=(v.x>701.&&v.x<843.&&v.y>840.)?3.:36.;
        if(v.x>1010.&&v.x<1350.&&v.y>810.)rim=9.;
        if(v.x>1500.&&v.y>294.&&v.y<575.)rim=6.;
#ifdef B20
        // The dark lake behind the lace must not make a black fringe when
        // the train passes a white field. Restrict the key to the real trim.
#ifdef B21
        // B14's paper star and suspension thread belong to the old plate.
        if(v.y<181.&&v.x>155.&&v.x<301.)rim=0.;
#ifdef B26
        // At the head of the pane the old sky has a row of stars almost
        // touching the brass. Keep the frost on the curved corners alone.
        if(v.y<145. && v.x>300.)
            rim=min(rim,2.+34.*brush(1429.,1511.,v.x));
#endif
#endif
        if(edge>-rim){
            float lace=clamp(1.48*rgb.r-.43*rgb.b,0.,1.);
            gap*=1.-lace;
        }
#else
        if(edge>-rim)gap*=1.-max(warm,brush(.16,.51,rgb.r));
#endif
        return clamp(gap,0.,1.);
    }
    float sill=818.+.071*v.x;
    float edge=max(81.-v.x,v.y-sill);
    if(v.x<180.&&v.y>730.) edge=length(v-vec2(174.,730.))-92.;
    if(v.x<220.&&v.y<143.) edge=length(v-vec2(221.,143.))-142.;
    float gap=1.-brush(-4.,1.,edge);
    float warm=brush(.018,.14,rgb.r-rgb.b);
    // Preserve the actual porcelain profile including the opening of the handle.
    if(v.x<392.&&v.y>707.) {
        float clay=brush(.012,.075,rgb.r-.74*rgb.b);
        if(v.y>752.&&v.x>212.&&v.x<321.)clay=1.;
        gap*=1.-clay;
    }
    float trim = (v.x>1080. && v.x<1315.) ? 2.5 : 38.;
    if(edge>-trim) gap*=1.-max(warm,brush(.17,.56,rgb.r));
    if(v.x<325.&&v.y<190.)gap*=1.-brush(.0,.16,rgb.r-.62*rgb.b);
    return clamp(gap,0.,1.);
}

// Capillary waves moving under the moon path. The glints are evaluated on the
// water plane in world metres, independent of the movement of the carriage.
vec3 lake(vec3 base, vec2 uv,vec2 v) {
    float y=uv.y-.417;
    if(y<.002) return base;
    float above=13.8;
    float distance=above*.801*size.x/(size.y*y);
    vec2 hit=vec2((uv.x-.5)*distance/.801,distance) - ride*time;
    float t=time;
    float ref=exp(-sq((v.x-(passing!=0?1188.:1218.))/(76.+235.*y)));
    float warm=clamp(base.r*.95+.12*ref,0.,1.);
    float swell=sin(dot(hit,vec2(.56,4.3))+6.32*t + .95*sin(hit.x*.74+1.3*t));
    float crests=sin(dot(hit,vec2(-1.12,8.65))-9.19*t+.65*swell);
    float attenuation=1.-brush(62.,176.,distance);
    float w1=noise(v*vec2(.038,.28)+vec2(.32*t,-1.63*t));
    float w2=noise(v*vec2(.096,.56)+vec2(-.77*t,2.51*t));
    float w3=noise(v*vec2(.027,.144)+vec2(-.39*t,.39*t));
    float wave=.48*w1+.23*w2+.29*w3+.091*attenuation*(swell+.35*crests);
    float surface=brush(.004,.048,y);
    float scatter=surface*ref*brush(.62,.89,wave);
    vec3 rgba=base*(1.+surface*(wave-.5)*(.15+1.26*warm));
    vec3 tint=vec3(1.,.732,.523);
    if(passing!=0) {
        // Broken low wave trains seen in perspective. Keep the bright path
        // under the moon, while individual crests move relative to the jetty.
        float present=1.-brush(87.,226.,distance);
        vec2 local=hit*vec2(.36,1.92);
        float a=noise(local+vec2(.065*t,.23*t));
        float b=noise(local*vec2(.55,1.42)+vec2(-.09,.31)*t);
        float crest=.61*a+.39*b;
        rgba*=1.+present*(crest-.5)*(.64+.68*warm);
        rgba+=present*brush(.66,.9,crest)*vec3(.069,.109,.173)*(.47+ref);
        rgba+=present*ref*brush(.685,.93,crest)*tint*.32;
    }
    rgba+=(.66+.26*w1)*scatter*tint*(1.-base*.61);
    rgba+=surface*attenuation*vec3(.061,.097,.146)*max(0.,swell+.22*crests)*(.45*w3+.1);
    return rgba;
}

vec2 project(vec3 p) {
    vec2 view=p.xz+ride*time;
    return vec2(.5,.417)+vec2(view.x,-p.y)*.801*vec2(1.,size.x/size.y)/view.y;
}

vec3 distant(vec3 col, vec2 uv,vec2 v) {
    if((passing==0&&uv.x>.74) || uv.y<.29 || uv.y>.89) return col;
    float w=sin(4.11*time+v.y*1.19-.03*v.x);
    float offset=noise(v*vec2(.045,.49)+vec2(-.46,-1.83)*time);
    float roll=noise(v*vec2(.031,.172)+vec2(.141,-.653)*time);
    float line=project(vec3(lamps[0].x,-13.8,lamps[0].z)).y;
    float fade=passing!=0?brush(line,line+.18,uv.y):brush(.54,.72,uv.y);
    vec2 scatter=vec2((offset-.5)*32.+w*4.,(roll-.5)*19.+w*5.);
    vec2 coord=uv+scatter*mix(.002,.014,fade)*vec2(.080,.13);
    vec4 refl=texture(reflection,coord);
    float pool=passing!=0?brush(line-.016,line+.006,uv.y):brush(.527,.556,uv.y);
    if(passing!=0) {
        float shadow=exp(-sq(sq((uv.x-project(lamps[2]).x)/.119)));
        col*=1.-shadow*pool*(1.-fade)*.48;
    }
    col*=1.-pool*refl.a*(.59-.17*fade);
    col+=pool*refl.rgb*vec3(.21,.25,.31)*(1.-fade*.67)*(.77+.4*w);
    vec2 s=project(lamps[0]);
    vec2 up=vec2((uv.x-s.x)*1672.-11.,(s.y-uv.y)*941.-37.);
    if(passing!=0)up=(uv-project(chimney))*vec2(1672.,-941.);
    if(up.y>0.&&up.y<71.&&abs(up.x)<70.) {
        float t=time*.65;
        float x=up.x+.42*up.y+sin(.16*up.y-1.47*t)*(.145*up.y);
        float haze=exp(-sq(x/(4.+.32*up.y)))*noise(vec2(x*.115,up.y*.059-t));
        col+=vec3(.205,.184,.193)*haze*(1.-brush(9.,65.,up.y))*brush(0.,6.,up.y);
    }
    return col;
}

vec3 lights(vec3 col,vec2 uv) {
    for(int i=0;i<3;i++) {
        vec2 origin=project(lamps[i]);
        vec2 off=(uv-origin)*vec2(1672.,941.);
        float dist=length(off);
        float pulse=1.+.049*cos(time*2.45+float(i));
        float halo=exp(-sq(dist/13.))*.45+exp(-sq(dist/29.))*.104;
        col+=vec3(1.,.474,.097)*halo*pulse;
        float delta=uv.y-project(vec3(lamps[i].x,-13.8,lamps[i].z)).y;
        if(delta>.002 && delta<.214) {
            float rip=noise(vec2(off.x*.067,off.y*.48-time*1.52));
            float spread=exp(-sq((off.x+15.*(rip-.5))/(6.+78.*delta)));
            float speck=brush(.41,.87,rip)*exp(-delta*13.2)*spread;
            col+=vec3(1.35,.652,.133)*speck;
        }
    }
    return col;
}

float vapor(vec2 p) {
    if(p.x<168.||p.x>365.||p.y<546.||p.y>755.)return 0.;
    float h=754.-p.y;
    float a=0.;
    for(int i=0;i<3;i++) {
        float u=float(i)*3.413;
        float t=time+.54*u;
        float z= h*.013-t*.67;
        float x=p.x-264.-sin(u)*21.-.14*h*sin(t*1.76-u+.042*h);
        float width=5.+h*.112;
        x+=(noise(vec2(z*2.,u+.008*p.x))-.5)*width*2.;
        float body=noise(vec2(x*.045+u, z*2.3+u));
        a+=exp(-sq(x/width))*body*body;
    }
    return a*.18*brush(0.,32.,h)*(1.-brush(44.,175.,h));
}

#if defined(B19) || defined(B20)
uniform sampler2D spirit;
// Evening curtains of light fall off gradually above a folded luminous edge.
vec3 curtain(float x,float y,float t){
    vec3 glow=vec3(0.);
    for(int i=0;i<3;i++){
        float k=float(i), h=x+.12*k-.07*y;
        float fold=sin(h*10.+1.32*k+.38*t)*.045+.036*sin(h*23.-.52*t+1.1*k);
        float base=.182-.039*k+fold*.48+.03*sin(7.*h-.21*t);
        float altitude=base-y;
        float u=h+.014*sin(27.*h+.49*t+k)+.019*sin(16.*h-.38*t)+.012*t;
        float ray=.22+.49*noise(vec2(u*87.,k+.21*t))+.28*noise(vec2(343.*u,k-.19*t));
        float glowBand=exp(-abs(altitude)*15.)*brush(-.018,.022,altitude);
        float arc=exp(-sq(altitude/.012))*.17;
        float veil=(glowBand+arc)*ray*(.51+.49*sin(11.*h+.43*t+k*1.65));
        vec3 color=mix(vec3(.05,.96,.68),vec3(.42,.26,.91),brush(.025,.125,altitude));
        glow+=color*veil*(.95-.22*k);
    }
    return glow*brush(.1,.26,x)*(1.-brush(.57,.80,x));
}
vec3 winterSky(vec3 col,vec2 uv){
    float rise=.16*brush(3.,8.,time)+.84*brush(18.4,24.,time);
    if(uv.y<.31){
        col+=curtain(uv.x,uv.y,time)*rise*.81*(1.-brush(.154,.235,uv.y));
        float f=brush(22.8,23.92,time)*(1.-brush(26.38,27.45,time));
        if(f>0.){
            float u=brush(24.27,26.40,time);
            vec2 pos=vec2(.578-.284*u,.209-.024*sin(u*3.14159));
            vec2 q=(uv-pos)/vec2(.25,.25)+vec2(.5,.59);
            if(all(greaterThan(q,vec2(0.)))&&all(lessThan(q,vec2(1.)))){
                vec3 light=texture(spirit,q).rgb;
                vec3 plume=textureLod(spirit,q,5.3).rgb;
                float stars=pow(noise(q*113.),7.);
                col+=f*(light*vec3(.97,.91,.82)+.36*plume*vec3(.48,.92,1.)+stars*light*.6);
            }
        }
    }
    if(uv.y>.42 && uv.x<.8){
        float rip=noise(uv*vec2(34.,228.)+vec2(time*.24,-time*.61));
        col+=rise*vec3(.014,.185,.128)*(.24+.76*rip)*exp(-sq((uv.x-.412+.14*(rip-.5))/.167))*(1.-brush(.51,.9,uv.y));
    }
    return col;
}
#endif

#include "cocoa.glsl"

#ifdef B20
uniform sampler2D bloom;
// The inverted set is rendered from the same camera at the same instant.
// Break up its lamps on the windward faces of the waves.
vec3 harbourWater(vec3 water,vec2 uv){
    if(uv.y<.417) return water;
    float y=uv.y-.417;
    float dist=.801*13.8*size.x/(size.y*y);
    vec2 hit=vec2((uv.x-.5)*dist/.801,dist)-time*ride;
    vec2 q=hit*vec2(.46,.51);
    float a=noise(q+vec2(.16,-.54)*time);
    float b=noise(q*vec2(.45,1.51)+vec2(.26,.63)*time);
    float c=noise(uv*vec2(191.,383.)+vec2(-.23,2.61)*time);
    vec2 warp=vec2(a-.5,b-.5+.34*(c-.5));
    vec2 v=uv+warp*vec2(.019,.048)*smoothstep(.01,.18,y);
    vec4 mirror=textureLod(reflection,v,1.98);
    vec3 reflected=mirror.rgb*vec3(.46,.485,.56)*(.82+.38*c);
    vec2 streakUV=v-vec2(0.,y*(.064+.46*a));
    vec3 streak=textureLod(reflection,streakUV,1.61).rgb;
    float flash=smoothstep(.38,.78,.34*a+.41*c+.25*b);
    reflected+=max(vec3(0.),streak-vec3(.64,.34,.31))*(.26+1.39*flash);
    vec3 glow=textureLod(reflection,streakUV,4.2).rgb;
    float lamp=smoothstep(.088,.57,glow.r-.86*glow.b);
    reflected+=lamp*vec3(.52,.21,.041)*(.34+flash);
    return water*(1.-.81*mirror.a)+reflected;
}
vec3 lensGlow(vec2 uv){
    vec3 halo=textureLod(bloom,uv,1.6).rgb*.31+textureLod(bloom,uv,3.2).rgb*.42
             +textureLod(bloom,uv,4.8).rgb*.56+textureLod(bloom,uv,6.2).rgb*.46;
    return halo*vec3(.84,.532,.335);
}
#endif

// Cabin motion
// B21 evening pass
// Mo i Rana platform
// Cloud bank

void main() {
    vec2 uv=gl_FragCoord.xy/size;
#ifdef B22
    vec2 ray=worldRay(uv);
    vec2 p=cabinPoint(uv);
#ifdef B26
    vec3 matte=brass(p,walnut(p));
#else
    vec3 matte=brass(p,texture(plate,p/vec2(1672.,941.)).rgb);
#endif
#else
    vec2 ray=uv;
    vec2 p=uv*vec2(1672.,941.);
    vec3 matte=texture(plate,uv).rgb;
#endif
    vec4 trees=texture(land,uv);
    vec4 cottage=texture(isle,uv);
    vec4 flakes=texture(snow,ray);
    float gap=windowMask(p,matte);
#ifdef B21
    vec3 scene=landscape(ray);
    porcelain(p,matte,gap,matte);
#else
    vec4 coast=texture(relief,uv);
    vec3 water=matte;
    if(passing!=0 && p.x>231. && p.x<308. && p.y>711. && p.y<742.) {
        // Lake behind the tiny gap that opens as the marshmallows rock.
        water=textureLod(plate,uv-vec2(.062,0.),.45).rgb;
    }
    if(passing!=0 && p.x>1234. && p.y>395. && p.y<566.) {
        // The cabin streaks are in the moving shore pass. Fill the water
        // behind them with unlit lake sampled across the moon's azimuth.
#ifdef B20
        float fill=brush(1234.,1250.,p.x)*(1.-brush(511.,566.,p.y));
#else
        float fill=brush(1234.,1250.,p.x)*brush(395.,407.,p.y)*(1.-brush(533.,566.,p.y));
#endif
        water=mix(water,textureLod(plate,vec2((2376.-p.x)/1672.,uv.y),.38).rgb,fill);
    }
    vec3 scene=lake(mix(water,coast.rgb,coast.a),uv,p);
    if(passing!=0 && p.y<196. && p.x>310. && p.x<1460.) {
        float star=brush(.44,.86,matte.r)*brush(-.03,.17,matte.r-matte.b);
        star*=brush(76.,162.,length(p-vec2(1218.,142.)))*brush(23.,28.,p.y);
        scene*=1.+star*.17*sin(time*1.92+.026*p.x+.01*p.y);
    } else if(passing==0 && p.y<243. && p.x>310. && matte.r>.33 && abs(p.x-1254.)>69.) {
        scene*=1.+.17*sin(time*1.92+.026*p.x+.01*p.y);
    }
    #ifdef B19
    scene=winterSky(scene,uv);
    #endif
#ifdef B20
    scene=harbourWater(scene,uv);
    if(uv.y<.24){
        float thin=.083+.229*brush(32.,55.,time);
        scene+=thin*curtain(uv.x,uv.y,time*.37)*(1.-brush(.14,.222,uv.y));
    }
#else
    scene=distant(scene,uv,p);
    scene=scene*(1.-cottage.a)+cottage.rgb;
    scene=lights(scene,uv);
#endif
#ifdef B19
    // Follow the two eaves in world space. The middle window sits under the ridge.
    if(time<11. && uv.y>.46 && uv.y<.72) {
        vec3 ridge=lamps[2]+vec3(0.,1.26,-.69);
        for(int i=-8;i<=8;i++) {
            float x=float(i)*.55;
            vec2 delta=uv-project(ridge+vec3(x,-.64*abs(x),0.));
            vec2 d=delta*vec2(1280,720);
            float r2=dot(d,d);
            vec3 bead=i%4==1||i%4==-1 ? vec3(1.,.17,.06):vec3(1.,.69,.28);
            scene+=bead*(1.15*exp(-r2/2.2)+.18*exp(-r2/21.))*(.94+.06*sin(2.*time+float(i)));
        }
    }
#endif
#endif
#ifdef B30
    scene=cloudPass(uv,p,scene,trees,gap);
#else
    scene=scene*(1.-trees.a)+trees.rgb;
#endif
#ifdef B20
#ifndef B30
    scene+=lensGlow(uv);
#endif
    // Preserve detail in the bright windows.
    scene=min(scene,vec3(.83))+.17*(1.-exp(-max(vec3(0.),scene-.83)/.205));
#endif
#ifdef B33
    if(station.x<32.)scene=platform(scene,uv,ray,flakes);
    else
#endif
    scene=scene*(1.-flakes.a)+flakes.rgb;
#ifdef B25
    if (portal.z>0. || arcade.z>0.)
        scene=underCover(scene,ray,p);
#endif
    float lamp=.011*sin(2.3*time)+.005*cos(5.1*time)+.009*sin(.88*time);
#ifdef B25
    lamp+=.053*portal.z+.036*arcade.z+.012*portal.z*sin(metres*.537);
#endif
    vec3 carriage=matte*(1.+lamp*vec3(1.,.86,.54));
#ifdef B33
    // A little reflected gold comes across the varnish with the hand lamp.
    carriage+=lanternLight(uv)*carriage*vec3(.29,.16,.036);
#endif
    vec3 color=mix(carriage,scene,gap);
#ifdef B21
    // Very thin ice scatters the bright snow behind it. Blend the highlights
    // into the view instead of keeping the dark blue edge from the old lake.
    float handle=338.+34.6*sqrt(max(0.,1.-sq((p.y-797.)/41.)));
    float leftRim=204.2+2.61*brush(808.,826.,p.y);
    if (p.y>653. && (p.x<leftRim||p.x>handle) && p.x>83. && p.x<1550.){
        float inPane=816.+.073*p.x-p.y;
        if(p.x<188.&&p.y>720.)inPane=min(inPane,106.-length(p-vec2(188.,720.)));
        if(p.x>1472.&&p.y>834.)inPane=min(inPane,86.-length(p-vec2(1472.,834.)));
        float amount=brush(1.,8.,inPane)*brush(.056,.349,scene.r);
        amount*=brush(0.,2.,max(leftRim-p.x,p.x-handle));
        vec3 frost=scene+(1.-scene)*vec3(.676,.584,.51)*(1.-gap);
        color=mix(color,frost,amount);
    }
#else
    if(passing!=0 && trees.a>.001) {
        float sill=816.+.073*p.x;
        if(p.y<sill-2. && p.y>660. && p.x>81. && p.x<1556.) {
            float rim=(1.-brush(9.,41.,sill-p.y))+1.-brush(5.,36.,min(p.x-81.,1556.-p.x));
            if(p.x>1460.||p.x<188.) {
                vec2 d=p-(p.x>1460.?vec2(1472.,834.):vec2(188.,720.));
                if(d.y>0.&&length(d)>(p.x>1460.?83.:102.))rim=0.;
            }
            if(p.x<393.&&p.x>188.)rim=0.;
            // Frost scatters light from a bright snowbank behind the pane.
#ifdef B20
            // Bright snow scatters through the thinnest branches of frost.
            color+=max(vec3(0.),scene-color)*clamp(rim,0.,1.)*trees.a*.71;
#else
            color+=max(vec3(0.),scene-color)*clamp(rim,0.,1.)*trees.a*.88;
#endif
        }
    }
#endif
    // Light-coloured rime catches the cabin lamp even when the bank behind it is bright.
    float edge=p.y-(818.+.071*p.x);
    if(passing==0 && p.x>378. && edge<0. && edge>-42. && matte.r>.13 && matte.b>.12 && abs(p.x-1195.)>107.) {
        float f=brush(-32.,-10.,edge)*brush(.12,.4,matte.r);
        color+=max(vec3(0.),scene-color)*f*trees.a*.68;
    }
    if(passing!=0 && p.x>212. && p.x<322. && p.y>711. && p.y<763.)
        color=cocoa(p,scene,color,lamp);
    color+=vapor(p)*vec3(.87,.86,.86);
#ifdef B21
    color=woolCurtains(color,p,lamp);
#endif
    result=vec4(color,1.);
}
