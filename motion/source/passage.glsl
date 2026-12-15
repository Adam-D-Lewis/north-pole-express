// B25. A curved horizon, a continuous rail clock and the inside of the pane.
uniform vec4 course;
uniform float metres, bearing, speed;
uniform vec3 portal, arcade;
uniform vec3 axle;
uniform sampler2D canopy, compartment, ornaments;

vec3 northernLights(vec2 q) {
    vec2 st=q/vec2(1280.,264.);
    vec3 green=textureLod(lightsNorth,st,1.32).rgb*.67+
               textureLod(lightsNorth,st,2.7).rgb*.37+
               textureLod(lightsNorth,st,4.1).rgb*.34;
    float hem=brush(-11.,41.,q.x)*(1.-brush(1180.,1270.,q.x));
    return green*(1.-brush(185.,254.,q.y))*hem;
}

vec3 wideSky(vec2 px, out vec3 green) {
    // Inverse perspective gives the same bearing to every ray through
    // the same star, regardless of which way the tracks curve.
    float h=px.x-640.;
    float lon=bearing+atan(h/1025.28);
    float y=300.24+(px.y-300.24)*inversesqrt(1.+sq(h/1025.28));
    vec2 st=vec2((lon+1.35)/3.8,(y+12.)/352.);
    vec3 ink=textureLod(canopy,st,.19).rgb;
    // Keep Mo i Rana's moon and clouds in their own sector of the sky.
    float a=lon-1.4338934;
    float cs=max(.54,cos(a));
    vec2 ref=vec2(640.+1025.28*sin(a)/cs,300.24+(y-300.24)/cs);
    float seam=1.-brush(.502,.558,abs(a));
    vec3 east=textureLod(evening,ref/vec2(1280.,360.),.02).rgb;
    ink=mix(ink,east,seam);
    green=northernLights(ref)*seam;
    // A second, broader band over the north. The folds on the left trail
    // the crest. Ease through the bright patches in the eastern ribbon.
    vec2 k=vec2(590.-lon*724.,y-31.-31.*cos(lon*4.15-.012*time));
    float lift=.49+.34*brush(125.,300.,time)+.35*brush(370.,520.,time);
    float field=1.-brush(.5,.88,lon);
    vec3 jade=northernLights(k);
    green+=lift*field*(jade*vec3(.82,1.,1.36)
          +.37*northernLights(vec2(920.-k.x*.66,y+8.))*vec3(1.48,.78,1.58));
    // One fine thread of light near the end of the climb.
    if (time>511. && time<513.67) {
        float q=time-511.;
        vec2 p=vec2(1025.*(lon+.55),y-52.)-vec2(184.,57.)*q;
        vec2 u=normalize(vec2(184.,57.));
        float tip=dot(p,u);
        float dist=dot(p,vec2(-u.y,u.x));
        float trail=brush(-123.,0.,tip)*(1.-brush(.0,2.8,tip));
        float shine=(.31*exp(-sq(dist/.86))+.038*exp(-sq(dist/4.7)))*trail;
        shine+=.49*exp(-sq(tip/2.2)-sq(dist/1.42));
        ink+=vec3(1.,.826,.549)*shine*brush(0.,.5,q)*(1.-brush(.94,2.2,q));
    }
    return ink;
}

float opening(float along,vec2 limits,float soft) {
    return brush(limits.x-soft,limits.x+soft,along)*(1.-brush(limits.y-soft,limits.y+soft,along));
}

vec3 masonry(vec2 p,float travel) {
    // Fieldstone carried on the outside wall. Let the low-contrast seams
    // soften in transit. The near room reflection stays in focus.
    float q=sin(.72*p.x+.38*p.y)+.31*sin(.45*p.x-3.2*p.y);
    float row=(p.y+.042*q)/.73;
    float u=(p.x+.048*q)*.69+3.29*hash(vec2(floor(row),41.));
    vec2 tile=floor(vec2(u,row));
    vec2 edge=abs(fract(vec2(u,row))-.5);
    float a=hash(tile+vec2(19.,.0));
    float mortar=brush(.411,.51,max(edge.x,edge.y));
    float grain=.58*noise(p*vec2(4.,6.))+.42*noise(p*1.29);
    float lift=(.55+.213*a+.29*grain)*(1.-.18*mortar);
    vec3 color=vec3(.072,.107,.191)*lift;
    float wet=brush(.69,.98,noise(p*vec2(.786,.119)));
    color+=wet*.042*vec3(.76,.89,1.);
    float station=floor((p.x+18.)/36.);
    float shift=hash(vec2(24.,station));
    float x=p.x-36.*station+8.*(shift-.5);
    float h=p.y-.82-.42*shift;
    float lamp=exp(-sq(x/2.75)-sq(h/1.92));
    float core=exp(-sq(x/.31)-sq(h/.42));
    // Reflected amber pools are deliberately broader than the bare bulbs.
    color+=vec3(1.,.558,.217)*(.096*lamp*lift+.141*core);
    color*=1.-.13*exp(-sq((p.y+1.28+.043*sin(p.x*.89))/.085));
    return color;
}

// Tunnel interiors

vec3 underCover(vec3 landscape,vec2 ray,vec2 p) {
    float dx=(ray.x-.5)/.801;
    float dy=(.417-ray.y)*.5625/.801;
#ifdef B26
    vec2 slope=vec2(.125465-.992098*dx,dy)/(.992098+.125465*dx);
    vec3 outside=underRoof(landscape,slope);
#else
    float reach=7.8/(.992098+.125465*dx);
    float ahead=(.125465-.992098*dx)*reach;
    vec2 wall=vec2(metres+ahead,reach*dy);
    float solid=opening(ahead,portal.xy,.13);
    float shed=opening(ahead,arcade.xy,.086);
    float u=fract((wall.x+.81)/9.13)-.5;
    float arch=wall.y-1.04;
    float edge=max(abs(u)*9.13-3.89,-wall.y-2.11);
    edge=max(edge,length(vec2(9.13*u,max(0.,arch))*vec2(1.,1.47))-3.89);
    float pier=brush(-.085,.085,edge);
    float block=max(solid,shed*pier);
    float entry=max(portal.z,.56*arcade.z);
    float deep=brush(-1.,8.,ahead-portal.x)*brush(-1.,8.,portal.y-ahead);
    float softness=speed/96.;
    vec3 stone=masonry(wall,metres)*.38;
    for(int j=0;j<4;j++){
        float s=(float(j)-1.5)*softness*.23;
        stone+=.155*masonry(wall+vec2(s,0.),metres);
    }
    float rim=exp(-sq((edge-.192)/.173));
    stone+=vec3(.132,.151,.18)*rim*shed*(1.-solid);
    stone+=vec3(.056,.078,.113)*(1.-deep);
    vec3 outside=mix(landscape*(1.-entry*.26),stone,block);
#endif
    // This is the virtual view from behind the window. The head is a
    // little farther from the reflected fittings than from our thumbpiece.
    vec2 base=gl_FragCoord.xy/size;
    vec2 view=mix(base,p/vec2(1672.,941.),.34);
    vec2 ghost=view+vec2(.0021,-.0005);
    vec3 room=textureLod(compartment,view,1.37).rgb;
    vec3 halo=textureLod(compartment,ghost,3.32).rgb;
    room=room*.91+.09*halo;
    room+=.174*pow(textureLod(compartment,view,5.41).rgb,vec3(2.1));
    vec4 lights=textureLod(ornaments,view,.89);
    vec3 gold=textureLod(ornaments,ghost,3.92).rgb;
    // The last two lamps pass a dark pier on the way up. Lose the paper,
    // its silhouette and its halo together as the sky takes over.
    if(time>338.){
        float fade=1.-smoothstep(338.,341.,time);
        lights*=fade;
        gold*=fade;
    }
    room=room*(1.-lights.a)+lights.rgb+gold*.50;
    float lamplight=1.+.014*sin(2.15*time)+.008*sin(time*4.22);
    // A pane brightens gradually in advance of the portal. Bring out more
    // of the seat and books only where it is dark beyond the glass.
    float dull=1.-brush(.11,.55,dot(outside,vec3(.3,.49,.21)));
#ifdef B26
    float depth=(bore==1 || bore==4)?10.45:7.8;
    float ahead=slope.x*depth;
    float deep=brush(-1.,8.,ahead-portal.x)*brush(-1.,8.,portal.y-ahead);
    float block=opening(ahead,portal.xy,.049);
    float silver=max(portal.z,.27*arcade.z);
    float bounce=silver*(.053+.092*dull)+block*(.096+.122*deep);
    // Preserve the lamp flight under the long pass. Where the recesses
    // are lit from the wall side the image on the glass is far fainter.
    if(bore==3){
        bounce=silver*(.074+.134*dull)+block*(.158+.23*deep);
        float tail=brush(334.,338.,time)*(1.-brush(338.,341.,time));
        bounce+=arcade.z*(.048+.16*tail)*(1.-portal.z);
    }else if(bore==1 || bore==4){
        float centre=ahead-.5*(portal.x+portal.y);
        bounce*=.174+.316*brush(10.,15.,abs(centre));
    }else if(bore==2)bounce*=.514;
#else
    float silver=max(portal.z,arcade.z*.47);
    float bounce=silver*(.074+.134*dull)+block*(.158+.23*deep);
#endif
    bounce*=lamplight*(.987+.113*sq(dx));
    vec3 interior=(.8*room+.21*sqrt(max(room,.0)))*vec3(1.09,.999,.902);
    return outside*(1.-bounce*.31)+bounce*interior;
}
