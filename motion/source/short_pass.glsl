// The two stretches of track share B27's camera and B19's aperture.
// Only the exterior passes behind the stand of trees or tunnel entrance.
uniform sampler2D first,second;
uniform float trunk,interiorMix;
#ifdef UNDERGROUND
uniform vec3 mast;
#endif

void main(){
    vec2 uv=gl_FragCoord.xy/size;
    vec2 p=cabinPoint(uv);
    vec3 panel=texture(plate,p/vec2(1672.,941.)).rgb;
    float gap=windowMask(p,panel);
    porcelain(p,panel,gap,panel);
    vec3 a=texture(first,uv).rgb,b=texture(second,uv).rgb;
    vec3 cabin=mix(a,b,interiorMix);
#ifdef UNDERGROUND
    vec2 ray=worldRay(uv);
    vec3 path=underCover(cabin,ray,p);
    // Paper and the real star at the masthead meet in this pool of gold.
    vec2 d=gl_FragCoord.xy-mast.xy;
    float r=dot(d,d);
    float rays=exp(-r/1244.)*(exp(-sq(d.y/1.23))+.82*exp(-sq(d.x/1.23)));
    path+=vec3(1.,.722,.351)*mast.z*(.88*exp(-r/121.)+.217*exp(-r/1108.)+.278*rays);
    // The cocoa is this side of the tunnel.
    path+=vapor(p)*vec3(.87,.86,.86)*portal.z;
    vec3 col=mix(cabin,path,gap);
    col+=vec3(.053,.046,.029)*cabin*portal.z*(1.-gap);
#else
    vec4 firs=texture(land,uv);
    vec4 flakes=texture(snow,uv);
    vec3 grove=firs.rgb/max(.001,firs.a);
    grove=min(grove,vec3(.83))+.17*(1.-exp(-max(vec3(0.),grove-.83)/.205));
    grove=grove*(1.-flakes.a)+flakes.rgb+vapor(p)*vec3(.87,.86,.86);
    float x=gl_FragCoord.x-trunk;
    float move=1.-brush(-113.,113.,x);
    vec3 sky=mix(a,b,move);
    vec3 col=mix(cabin,mix(sky,grove,firs.a),gap);
#endif
    result=vec4(col,1.);
}
