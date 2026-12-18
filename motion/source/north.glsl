// The right-hand seat and the B33 tone curve stay put through the arrival.
// Sky, chimney tops and actors share the projection of the station models.
uniform sampler2D panorama, alcove, oldFlight, porters;
uniform sampler3D mist;
uniform float stopTime;
uniform int people;
uniform vec4 flues[12];   // screen x, screen y, scale, lifetime seed
uniform vec4 noses;       // exhalation points in picture pixels
uniform vec4 warmth;
uniform vec4 tuft;
uniform vec4 soles[4];

vec3 ribbon(vec2 q){
    vec2 st=q/vec2(1280.,264.);
    vec3 green=textureLod(lightsNorth,st,1.32).rgb*.67+
               textureLod(lightsNorth,st,2.7).rgb*.37+
               textureLod(lightsNorth,st,4.1).rgb*.34;
    return green*(1.-brush(170.,237.,q.y))*brush(-12.,54.,q.x)*(1.-brush(1182.,1278.,q.x));
}

vec3 winterSky(vec2 uv){
    // At the North Pole use the northern part of B31's cylindrical sky.
    vec2 px=uv*vec2(1280.,720.);
    float h=px.x-640.;
    float lon=.096+atan(h/1025.28);
    float y=300.24+(px.y-300.24)*inversesqrt(1.+sq(h/1025.28))+.31*rise;
    vec2 st=vec2((lon+1.35)/3.8,(y+12.)/352.);
    vec3 ink=textureLod(panorama,st,.19).rgb;
    float star=brush(.086,.45,ink.r);
    ink*=1.+star*.14*sin(1.93*time+.034*px.x+.023*px.y);
    float trail=1.-brush(26.,174.,px.y);
    vec2 slot=vec2(764.-836.*lon,y+11.-23.*cos(lon*4.13-.021*time));
    vec3 green=ribbon(slot)*vec3(.736,1.033,1.285)
             +ribbon(vec2(518.+px.x*.571,y+21.))*vec3(.87,.47,.85);
    vec3 col=skyTone(ink*vec3(.48,.536,.775)+(.64+.266*trail)*green);
    return col*(1.-.125*brush(108.,299.,px.y));
}

vec3 chimneys(vec3 c,vec2 p) {
    if(p.y>302.)return c;
    float t=stopTime;
    float density=0.;
    for(int i=0;i<12;i++){
        vec4 k=flues[i];
        if(k.z<=0.)continue;
        vec2 d=(p-k.xy)/k.z;
        float y=-d.y;
        if(y<0.||y>4.5||abs(d.x)>3.)continue;
        float u=d.x-y*(.36+.13*sin(t*.819+k.w))-.16*sin(y*2.-t*1.9+k.w);
        float w=.21+.22*y;
        vec2 q=vec2(u*1.46+k.w,y-t*.89);
        float b=wisps(q,.35*t);
        density+=exp(-sq(u/w))*brush(.0,.22,y)*(1.-brush(.37,4.5,y))*(.095+.413*b);
    }
    return mix(c,vec3(.741,.778,.89),min(.58,density));
}

vec3 breathe(vec3 c,vec2 p,vec2 source,float age,float size,float side){
    if(age<=0.||age>2.6||source.x<0.)return c;
    vec2 q=(p-source)/size;
    q.x*=side;
    if(q.x<0.||q.x>395.||abs(q.y)>300.)return c;
    float life=brush(.0,.38,age)*(1.-brush(.6,2.49,age));
    vec2 center=vec2(15.+54.*age,-3.-28.*age-5.*age*age);
    vec2 r=(q-center)/vec2(28.+39.*age,13.+23.*age);
    float dust=wisps(q/54.,age*1.46+side)-.058;
    float alpha=life*exp(-dot(r,r))*brush(0.,34.,q.x)*max(.0,dust);
    return mix(c,vec3(.871,.909,1.),alpha*.472);
}

vec3 lampSnow(vec3 c,vec2 uv,vec2 p){
    float t=stopTime;
    vec4 tap=textureLod(hall,uv,0.);
    // Move the focus to the visitors in the last few yards. The clock
    // and name remain readable over their shoulders.
    float focus=brush(27.9,33.1,t);
    float soft=brush(186.,253.,p.y);
    float lod=focus*(.55+1.116*soft)+log2(size.x/1280.);
    vec4 raw=textureLod(hall,uv,max(0.,lod));
    vec2 edge=uv*2.-1.;
    float vig=1.-.104*pow(dot(edge,edge*vec2(1.,.71)),1.45);
    float warm=brush(12.,24.,t);
    vec3 weight=mix(vec3(.591,.708,.893),vec3(.734,.786,.931),warm);
    vec3 l=raw.rgb/max(.0001,raw.a)+lightLeak(hall,uv);
    vec3 colour=skyTone(l*weight*vig);
    // The bright windows scatter a little in the glass. Let only the
    // small bulbs twinkle. Never apply the pulse to the painted lettering.
    float bulbs=brush(2.1,5.8,tap.r)*brush(.33,.96,tap.r-tap.g);
    float pulse=sin(2.21*t+7.1*noise(floor(p/19.))+.119*p.x);
    colour+=bulbs*pulse*.046*vec3(1.,.816,.497);
    float gold=textureLod(hall,uv,4.242).r-textureLod(hall,uv,4.242).b;
    colour+=min(.067,.033*max(0.,gold-.41))*vec3(1.,.65,.269);
    colour*=1.-focus*(.019+.145*soft);
    return mix(c,colour,raw.a);
}

vec3 finalBank(vec3 scene,vec2 uv){
    // Fly under a higher, wind-sheared fold of the same cloud. Integrate
    // along the viewing ray. Nearby wisps move faster across the window.
    float t=stopTime;
    vec3 sky=t<3.49?texture(oldFlight,uv).rgb:scene;
    if(t>9.24)return scene;
    vec3 ray=vec3((uv-vec2(.5,.417))*vec2(1.24844,-.70225),1.);
    vec3 fog=vec3(0.);
    float rem=1.;
    float close=0.;
    float d=.05;
    float entry=brush(.04,2.19,t);
    float exit=1.-brush(6.03,9.24,t);
    float height=5.63*(4.38-t)-.8*brush(3.16,5.15,t);
    for(int j=0;j<128&&rem>.001&&d<95.;j++){
        float stepD=.30+.021*d;
        vec3 v=ray*(d+stepD*.5)+vec3(10.57*(3.826-t),height,-1.86*t);
        vec3 big=textureLod(mist,v/vec3(961.,644.,741.),0.).rgb;
        vec3 mid=textureLod(mist,v/vec3(357.,288.,343.),0.).rgb;
        vec3 small=textureLod(mist,v/vec3(116.,127.,159.),0.).rgb;
        float fiber=textureLod(mist,v/47.,0.).z;
        float roll=1.44*sin(v.x*.24-.12*v.z)+1.72*sin(v.x*.084+v.z*.182);
        float top=v.y+.105*v.x-roll;
        float shape=1.38-abs(top)*.127;
        shape+=1.09*(big.x-.5)+.488*(mid.x-.5)+.236*(small.x-.5)+.104*(fiber-.5);
        float alpha=entry*exit*brush(-.04,1.12,shape)*(1.-brush(55.,95.,d));
        float glare=.189+.186*big.y+.094*mid.z+.04*small.y+.018*fiber;
        glare+=.225*brush(1.,13.,top)-.17*brush(10.,49.,d);
        vec3 c=vec3(.14,.177,.341)+vec3(.985,.99,.948)*glare;
        c+=vec3(.076,.152,.105)*max(.0,ray.y+.266)*big.x;
        c+=vec3(.187,.099,.023)*brush(3.,6.5,t)*big.z;
        float loss=1.-exp(-.194*stepD*alpha);
        fog+=rem*loss*c;
        close+=rem*loss*(1.-brush(3.,23.,d));
        rem*=1.-loss;
        d+=stepD;
    }
    // The compartment reflection belongs to the pane, even in dense fog.
    vec2 room=cabinPoint(uv)/vec2(1672.,941.);
    vec3 glow=textureLod(alcove,room,1.86).rgb;
    // The far side stays fully blanketed through the change in altitude.
    float opaque=brush(2.1,3.44,t)*(1.-brush(4.,5.87,t));
    sky=mix(sky,vec3(.584,.643,.819),opaque);
    float thin=brush(4.71,5.94,t)*(1.-brush(5.94,8.3,t));
    sky=mix(sky,vec3(.536,.552,.719),thin*.545);
    vec3 c=mix(fog+rem*sky,glow,.109*close)+.078*glow*glow*close;
    return c;
}

vec3 terminus(vec3 c,vec2 uv,vec2 ray,vec4 flakes){
    vec2 p=uv*vec2(1280.,720.);
    float t=stopTime;
    c=chimneys(c,p);
    c=lampSnow(c,uv,p);
    if((people&1)!=0){
        float shadow=0.;
        for(int j=0;j<4;j++){
            vec4 boot=soles[j];
            if(boot.z<=0.)continue;
            vec2 q=(p-boot.xy)/boot.z;
            float sole=exp(-sq(q.x/(j>1?.204:.131))-sq((q.y-.002)/.033));
            float penumbra=exp(-sq((q.x-.056)/.391)-sq((q.y+.038)/.084));
            shadow+=.44*sole*boot.w+.134*penumbra;
        }
        c*=vec3(1.)-vec3(.98,.91,.53)*min(.68,shadow);
        c=exposure(c,porters,uv,vec3(.812,.842,.944),1.);
    }
    if(t<9.24)c=finalBank(c,uv);
    // Brake steam and a single upward curl from the last joint.
    if(t>32.74&&t<37.29){
        float a=t-32.74;
        vec2 d=(uv-vec2(.163+.046*a,1.18-.197*a))/vec2(.216+.036*a,.231+.071*a);
        float density=wisps(uv*vec2(6.2,4.71),a+.85);
        c=mix(c,vec3(.924,.869,.911),.53*exp(-dot(d,d))*density*brush(0.,.89,a)*(1.-brush(1.25,4.55,a)));
    }
    c=c*(1.-flakes.a)+flakes.rgb;
    if((people&2)!=0){
        c=breathe(c,p,noses.xy,warmth.x,.96,-1.);
        c=breathe(c,p,noses.zw,warmth.y,.72,1.);
        // After they lean close, the cloth cuts the light falling on the
        // snow. The soft shadow under the boots disappears below the sill.
        float shade=exp(-sq((p.y-661.)/47.))*brush(33.96,34.86,t);
        float gleam=exp(-sq((p.x-noses.x-13.)/137.))+.77*exp(-sq((p.x-noses.z+123.)/157.));
        c*=1.-.205*shade*gleam;
        c=exposure(c,puppet,uv,vec3(.888,.927,.992),1.);
        vec2 h=p-tuft.xy;
        c+=tuft.z*vec3(1.,.324,.092)*(.212*exp(-dot(h,h)/304.)+.076*exp(-dot(h,h)/1672.));
    }
    return c;
}

// Replace only the view through the glass in the shared B33 cabin pass.
#define landscape winterSky
#define platform terminus
#define lanternLight(q) 0.
#define lensGlow(q) vec3(0.)
