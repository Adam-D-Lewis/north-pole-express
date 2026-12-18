// The clock, lamps and rolling stock use the same lens as the far shore.
// Cycles gives premultiplied, scene-linear light before the warm glass.
uniform sampler2D hall, puppet;
uniform vec4 station;  // film seconds and seated eye in station coordinates
uniform vec2 tangent;
uniform vec4 marks;    // the flame and the conductor's breath in picture pixels

float lanternLight(vec2 uv){
    vec2 d=(uv*vec2(1280.,720.)-marks.xy)/vec2(176.,148.);
    return exp(-dot(d,d))*(.93+.07*sin(15.9*station.x));
}

vec3 lightLeak(sampler2D image,vec2 uv) {
    // Keep highlights in linear light. Scatter the brightest bulbs over
    // two distances without spreading the warm snow under the lamps.
    float bias=log2(size.x/1280.);
    vec3 tight=max(textureLod(image,uv,2.42+bias).rgb-.79,0.);
    vec3 soft=max(textureLod(image,uv,4.67+bias).rgb-.64,0.);
    return min(vec3(.16),.044*tight+.061*soft);
}

vec3 exposure(vec3 under,sampler2D image,vec2 uv,vec3 tint,float fade){
    vec4 c=textureLod(image,uv,0.);
    vec3 raw=c.rgb/max(c.a,.001);
    vec2 edge=uv*2.-1.;
    float vig=1.-.10*pow(dot(edge,edge*vec2(1.,.71)),1.45);
    vec3 colour=skyTone(tint*vig*(raw+lightLeak(image,uv)));
    return mix(under,colour,fade*c.a);
}

float wisps(vec2 p,float t){
    vec2 v=p-vec2(.34,-.84)*t;
    float eddy=noise(v+vec2(-.16,.43)*t);
    v.x+=eddy*.91+.39*sin(v.y*1.65+t*.7);
    float n=.57*noise(v*1.91)+.28*noise(v*4.12+t*.36)+.15*noise(v*8.64-eddy);
    return n*sqrt(max(0.,eddy+.16));
}

vec3 releaseSteam(vec3 scene,vec2 uv){
    float t=station.x-10.91;
    if(t<0.||t>6.3)return scene;
    float life=brush(0.,.78,t)*(1.-brush(1.2,6.3,t));
    vec2 centre=vec2(.127+.062*t+.022*max(0.,t-2.)*t,1.07-.169*t);
    vec2 d=(uv-centre)/vec2(.18+.035*t,.31+.037*t);
    float density=wisps(uv*vec2(6.9,4.1),t);
    float veil=life*exp(-dot(d,d))*(.082+.52*density);
    return mix(scene,vec3(.92,.874,.86),veil);
}

vec3 coldBreath(vec3 scene,vec2 uv){
    // Vapor appears beyond the raised hand, drifting up on each call.
    float t=station.x;
    vec2 q=uv*vec2(1280.,720.)-marks.zw;
    float air=0.;
    for(int j=0;j<2;j++){
        float a=t-(j==0?4.01:5.76);
        float length=j==0?.96:1.48;
        float life=brush(0.,.37,a)*(1.-brush(length,length+.74,a));
        vec2 centre=vec2(67.+52.*a,-9.-39.*a);
        vec2 delta=(q-centre)/max(vec2(1.),vec2(46.,20.)+vec2(39.,26.)*a);
        air+=life*exp(-dot(delta,delta));
    }
    float cloud=air*brush(16.,98.,q.x)*wisps(q/58.,t*1.36);
    return mix(scene,vec3(.856,.913,1.),.41*cloud);
}

vec3 platform(vec3 scene,vec2 uv,vec2 ray,vec4 flakes){
    // At the end of the platform, feather the two blankets of snow in
    // ground coordinates. The edge stays put throughout the exposure.
    float d=.801*(16./9.)*station.w/max(.001,ray.y-.417);
    float x=station.y+dot(tangent,vec2((ray.x-.5)*d/.801,-d));
    float end=brush(33.3,43.8,-x)*brush(375.,428.,720.*ray.y);
    end=max(end,brush(27.42,29.71,station.x));
    vec3 tone=mix(vec3(.808,.844,.941),vec3(.482,.61,.865),brush(21.2,27.6,station.x));
    scene=exposure(scene,hall,uv,tone,1.-end);
    scene=releaseSteam(scene,uv);
    // The near-field snow is beyond the conductor and this side of the
    // waiting room. It keeps falling while the wheels are at rest.
    scene=scene*(1.-flakes.a)+flakes.rgb;
    if(marks.x>-900.){
        scene=coldBreath(scene,uv);
        scene=exposure(scene,puppet,uv,vec3(.874,.906,.979),1.);
        scene+=lanternLight(uv)*vec3(.077,.034,.008);
    }
    return scene;
}
