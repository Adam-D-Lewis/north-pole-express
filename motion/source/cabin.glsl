// B22. One seat, two frames of reference. All room dimensions below use
// the 1672 x 941 plate. Lens angles and the height of the eye use metres.
uniform mat4 observer;
uniform float rise;
uniform vec2 seat;
uniform float hinge[5];
uniform sampler2D drapeA, drapeB;
uniform float exposureMix;

vec2 worldRay(vec2 uv){
    vec2 horizon=vec2(.5,.417);
    vec2 lens=vec2(.801,-.801*size.x/size.y);
    vec3 dir=transpose(mat3(observer))*vec3((uv-horizon)/lens,1.);
    return horizon+lens*dir.xy/dir.z;
}

vec2 cabinPoint(vec2 uv){
    // The eye lags behind the motion of the car. Intersect its sight line
    // with the slanted walnut jamb. Everything fastened to it travels together.
    vec2 q=(uv-.5)*size;
    q+=vec2(-q.y,q.x)*seat.y;
    float inverseDistance=(1.+.224*q.x/size.x)/.96;
    q.y-=seat.x*.801*size.x*inverseDistance;
    return (q/size+.5)*vec2(1672.,941.);
}

vec3 thumbpiece(vec2 p,float angle,vec3 still){
    // The top of the lever comes forward 16 mm, then bends down at the lip.
    // Intersect the ray with each of the two faces after hinge rotation.
    // Reuse the original worn brass on them. Both screws remain on the strip.
    vec2 tangent=normalize(vec2(1.,.066));
    vec2 down=vec2(-tangent.y,tangent.x);
    vec2 q=p-vec2(772.1,896.35);
    float x=dot(q,tangent),y=dot(q,down);
    float cs=cos(angle),sn=sin(angle);
    float fold=9.4*cs-16.*sn;
    float depth=y<fold?16.*y/max(fold,.1):16.;
    float oldY=(y+sn*depth)/cs;
    float left=brush(-22.5,-19.6,x+.222*oldY);
    float right=1.-brush(17.8,21.1,x+.222*oldY);
    float coverage=left*right*brush(-.1,1.65,y)*(1.-brush(17.,22.8,y));
    if(coverage==0.)return still;
    vec2 old=p+down*(oldY-y);
    vec3 brassColor=textureLod(plate,old/vec2(1672.,941.),0.).rgb;
    // The rounded lip picks up the same lamp while the contact shadow opens.
    float edge=exp(-sq((y-fold+.53)/1.48));
    float hotspot=exp(-sq((x+11.-38.*angle)/7.3));
    brassColor+=vec3(1.,.64,.28)*angle*edge*(.47+hotspot);
    brassColor*=1.+.63*angle*brush(2.,9.,oldY)*(1.-brush(9.,14.,oldY));
    return mix(still,brassColor,coverage);
}

vec3 brass(vec2 p,vec3 still){
    if(abs(p.x-771.)>28.||p.y<893.||p.y>923.)return still;
    vec3 color=vec3(0.);
    for(int i=0;i<5;i++){
        color+=hinge[i]>0.?thumbpiece(p,hinge[i],still):still;
    }
    return color*.2;
}

void hem(vec2 p,vec2 offset,inout vec4 wool,inout float shade){
    if(p.y<403.)return;
    // Two fully lit poses from Cycles. The rest of the panel stays fixed.
    // Interpolate coverage only during subpixel travel between close poses.
    vec2 uv=vec2(p.x<160.?p.x:p.x-1352.,p.y-400.)/vec2(320.,544.);
    vec2 shadowUV=uv+offset*vec2(1.,944./544.);
    float level=max(.0,log2(float(textureSize(drapeA,0).x)/320.*1672./size.x));
    vec4 yarn=mix(textureLod(drapeA,uv,level),textureLod(drapeB,uv,level),exposureMix);
    float soft=log2(float(textureSize(drapeA,0).x)/960.)+4.28;
    float shadow=mix(textureLod(drapeA,shadowUV,soft).a,
                   textureLod(drapeB,shadowUV,soft).a,exposureMix);
    float join=brush(406.,427.,p.y);
    wool=mix(wool,yarn,join);
    shade=mix(shade,shadow,join);
}
