#version 430 core
in vec3 world, N, sunUV;
flat in vec2 mat;
uniform sampler2DShadow sunMap;
uniform int fromSun;
uniform float waterY;
uniform vec3 islandOrigin;
uniform float islandScale;
out vec4 frag;

float fleck(vec3 p) {
    p = fract(p*.1031);
    p += dot(p,p.zxy+33.33);
    return fract((p.x+p.y)*p.z);
}

void main() {
    if(fromSun != 0) {frag=vec4(1.);return;}
    bool far = world.z>65.;
    if(far && world.y<waterY)discard;
    vec3 normal=normalize(N);
    vec3 light=normalize(vec3(.73,1.,1.31));
    float direct=dot(normal,light);
    float sky=clamp(.57+.43*normal.y,0.,1.);
    float edge=pow(1.-abs(normal.z),2.);
    float sun=0.;
    vec3 coord=sunUV-vec3(0.,0.,.00145+.0013*(1.-clamp(direct,0.,1.)));
    for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
        sun+=texture(sunMap,coord+vec3(vec2(i,j)*vec2(.000305,.000407),0.));
    }
    sun*=1./9.;
    if(far) sun=.69;
    float lit=sun*(.8*max(0.,direct)+.25*smoothstep(-.05,.75,direct));
    float spec=pow(max(0.,dot(normal,normalize(vec3(.46,.83,-.44)))),10.);
    float seed=mat.y, m=mat.x;
    vec3 honey=vec3(1.,.714,.422);
    vec3 col;
    if(m>5.5) {
        if(m<6.5) col=mix(vec3(.163,.051,.061),vec3(.497,.193,.079),.41*seed+.316*sky);
        else if(m<7.5) col=vec3(1.,.822,.436)+seed*vec3(.0,.164,.38);
        else if(m<8.5) col=vec3(.369,.17,.074);
        else if(m<9.5) col=vec3(.079,.032,.028);
        else if(m<10.5) col=vec3(.119,.099,.142);
        else col=mix(vec3(.037,.063,.108),vec3(.29,.31,.418),sky*seed);
    } else if((m>1.5&&m<2.5)||m>4.5) {
        float facet=fleck(floor(world*32.));
        float tint=.44+.25*seed+.19*sky+.13*edge;
        vec3 shadow=vec3(.115,.155,.29);
        vec3 fill=vec3(.53,.638,.862);
        col=mix(shadow,fill,clamp((.10+.50*sky+.13*edge+.19*sun)*tint,0.,1.));
        col+=honey*(.54*lit+.166*spec*sun+.104*edge*sun);
        if(m<3.) col+=vec3(.085,.092,.114)*sky + .21*max(0.,normal.x)*honey;
        if(m>4.) col*=vec3(.76,.78,.83);
        col*=.926+.05*seed+.084*facet;
        col+=vec3(1.,.89,.75)*.27*pow(facet,49.)*lit;
    } else if(m>2.5&&m<3.5) {
        col=mix(vec3(.012,.034,.076),vec3(.107,.204,.228),.09+.31*seed+.18*sky+.24*sun);
        col+=vec3(.34,.29,.167)*lit+.10*edge*vec3(.29,.49,.76);
    } else if(m>.5&&m<1.5) {
        col=mix(vec3(.249,.023,.057),vec3(.82,.088,.042),.21+.50*sky+.24*seed);
        col+=honey*(.3*lit+.08*edge)+.42*vec3(1.,.81,.70)*spec;
    } else {
        col=mix(vec3(.072,.037,.055),vec3(.38,.24,.17),.18+.29*seed+.33*lit);
        col+=vec3(.1,.11,.14)*sky;
        if(m>3.)col*=.37;
    }
    if(far) {
        col=mix(col,vec3(.043,.094,.204),.147);
        if(m>1.5&&m<2.5) col*=vec3(.78,.84,.98);
        vec2 local=(world.xz-islandOrigin.xz)/islandScale;
        float porch=1.-smoothstep(.2,6.,length(local-vec2(1.,-5.4)));
        col+=vec3(.26,.115,.042)*porch*max(0.,normal.y);
        col*=.51+.49*smoothstep(0.,.92,world.y-waterY);
    }
    frag=vec4(col,1.);
}
