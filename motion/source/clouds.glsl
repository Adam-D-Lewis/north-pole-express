// B30. Trace the moonlit cloud bank twice in one pass, once to the
// miniatures and once beyond them to the open water and the horizon.
uniform sampler2D distanceMap;
uniform sampler3D bank, knots;
uniform vec3 corner, extent;

vec4 litTuft(vec3 p,float d,float sun) {
    vec3 sampleAt=(p-corner)/extent;
    vec4 fog=textureLod(bank,sampleAt,0.);
    if(fog.x<.001)return vec4(0.);
    vec3 lit=fog.yzw/fog.x;
    float density=fog.x;
    float close=1.-smoothstep(155.,863.,d);
    float wisp=0.;
    if(close>.001){
        vec4 detail=textureLod(knots,p/vec3(192.,154.,186.),0.);
        wisp=(detail.x-.5)+.52*(textureLod(knots,p/68.,0.).y-.5);
        wisp+=.28*(textureLod(knots,p/24.,0.).z-.5)*(1.-smoothstep(43.,172.,d));
        wisp*=close;
        density=clamp(density+wisp*min(.96,4.2*density)*(1.37-density),0.,1.);
    }
    vec3 color=vec3(.13,.173,.306)+vec3(.145,.17,.217)*lit.y;
    color+=vec3(.085,.088,.143)*lit.z;
    color+=vec3(.354,.316,.266)*lit.x*(1.+.34*sun);
    color+=vec3(.116,.084,.078)*lit.x*lit.y;
    color*=1.+.165*wisp;
    // A little warm pink dusk on the rim above the water. As the bank
    // closes round the coach, light reaches the pane from all directions.
    color+=vec3(.082,.031,.026)*lit.y*lit.z;
    color+=vec3(.195,.191,.197)*(1.-smoothstep(0.,34.,d));
    color=mix(color,vec3(.35,.424,.627),.58*smoothstep(380.,1200.,d));
    return vec4(color,density);
}

vec3 cloudPass(vec2 uv,vec2 pane,vec3 sky,vec4 landColor,float gap){
    if(gap<=0.)return sky;
    vec3 lens=vec3((uv-vec2(.5,.417))/vec2(.801,-.801*size.x/size.y),1.);
    vec3 ray=transpose(mat3(observer))*lens;
    ray.xz=mat2(course.z,-course.w,course.w,course.z)*ray.xz;
    vec3 eye=vec3(-course.x,rise,-course.y);
    eye.xz-=vec2(.36,-2.51)*(time-479.);
    vec2 cover=texture(distanceMap,uv).rg;
    float object=cover.y>.000001 ? cover.x/cover.y : 1220.;
    // The tiny wisps of chimney smoke do not write to the depth buffer.
    if(cover.y==0. && landColor.a>0.)object=rise<17.?0.:130.;
    vec4 front=vec4(0.),allAir=vec4(0.);
    float close=0.;
    float slope=abs(ray.y)<.0001?.0001:ray.y;
    vec2 ends=(corner.y+vec2(0.,extent.y)-eye.y)/slope;
    float entry=max(0.,min(ends.x,ends.y));
    float exit=min(1200.,max(ends.x,ends.y));
    float sun=pow(max(0.,dot(normalize(ray),normalize(vec3(.997,.184,-.07)))),5.);
    float stretch=length(ray);
    float t=entry;
    for(int j=0;j<512 && t<exit && allAir.a<.998;j++){
        float stepD=min(min(2.95,.58+.0085*t),exit-t);
        float d=t+stepD*.5;
        vec4 fiber=litTuft(eye+d*ray,d,sun);
        if(fiber.a>.0001){
            float thick=fiber.a*.087*stretch;
            float amount=(1.-exp(-stepD*thick))*(1.-allAir.a);
            vec4 tint=vec4(fiber.rgb,1.);
            if(t<object)front+=tint*(1.-allAir.a)*(1.-exp(-min(stepD,object-t)*thick));
            allAir+=amount*tint;
            close+=amount*(1.-smoothstep(3.,36.,d));
        }
        t+=stepD;
    }
    vec3 beyond=sky*(1.-allAir.a)+allAir.rgb;
    vec3 view=beyond*(1.-landColor.a)+landColor.rgb*(1.-front.a)+front.rgb*landColor.a;
    float haloDepth=mix(front.a,allAir.a,smoothstep(12.,24.,rise));
    view+=lensGlow(uv)*(1.-haloDepth);
    if(time>424.5 && time<431.){
        vec3 glare=textureLod(bloom,uv,2.68).rgb+.56*textureLod(bloom,uv,4.).rgb;
        float amount=smoothstep(424.5,424.61,time)*(1.-smoothstep(428.6,431.,time));
        view+=vec3(.27,.51,.79)*max(0.,glare.b-1.06*glare.r)*amount;
    }
    // When visibility falls to a few metres the faint virtual image of
    // the compartment becomes visible in the glass, in carriage space.
    if(close>.001){
        vec2 st=mix(uv,pane/vec2(1672.,941.),.34);
        vec3 room=.78*textureLod(compartment,st,1.76).rgb+
                  .22*textureLod(compartment,st+vec2(.0021,-.0005),3.57).rgb;
        view=mix(view,room,.13*close)+.091*room*room*close;
    }
    return view;
}
