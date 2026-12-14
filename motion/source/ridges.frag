#version 430 core
in vec3 N;
in vec4 yarn;
in vec2 edge;
in float elevation;
out vec4 frag;
float hash(vec2 p){
    vec3 q=fract(p.xyx*.1031);
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
    vec2 i=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);
}
float bell(float r){return exp(-r*r);}
void main(){
    if(elevation< -13.8)discard;
    vec2 p=yarn.xy;
    float k=edge.y;
    float depth=yarn.z;
    vec3 n=normalize(N);
    float nap=noise(p*2.54);
    float yarns=noise(p*vec2(.32,.75)+.82*nap);
    float fuzz=(.38*nap+.62*yarns)-.5;
    float high=clamp(yarn.y/218.,0.,1.);
    float fall=clamp(-n.x*1.37,-1.,1.);
    float lit=clamp(.46-.42*n.x+.46*n.y+.129*fall+.088*(noise(p*vec2(.028,.017))-.5),0.,1.);
    vec3 dusk=vec3(.94,.58,.43)*.24*bell((p.x-319.)/259.)*clamp((190.-p.y)*.009,0.,1.);
    float band=depth-yarn.w+fuzz*1.85;
    float snow=1.-smoothstep(-1.5,2.41,band);
    float pale=pow(lit,1.85)*.63+high*.19;
    vec3 c=mix(vec3(.086,.139,.263),vec3(.34,.424,.624),pale);
    c+=vec3(.045,.056,.087)*noise(p*vec2(.056,.109));
    c+=vec3(.073,.071,.122)*high;
    vec3 top=mix(vec3(.276,.362,.556),vec3(.781,.824,.947),lit*lit*.86+.14*high);
    top+=vec3(.35,.24,.119)*exp(-.344*max(0.,depth))*(.36+.53*lit);
    vec2 fibres=vec2(p.x+.29*p.y,p.y);
    float flurry=noise(fibres*vec2(.138,.041))*.54+.23*nap+.23*noise(p*.28);
    c+=.116*vec3(.84,.87,1.)*smoothstep(.3,.74,flurry)*smoothstep(.46,.94,lit);
    c=mix(c,top,snow*(.64+.34*smoothstep(.34,.92,lit)));
    c*=.88+.19*flurry;
    c*=1.-.171*bell((band-1.7)/1.48);
    c*=1.+fuzz*.49;
    if(k<2.5 && k>.45){
        // A curved stitch over the lower lip of each pale blanket. Gaps and
        // direction vary with the contour so these read as individual threads.
        float pitch=6.88+1.44*k;
        float arc=edge.x/pitch;
        float id=floor(arc);
        float h=hash(vec2(id,k));
        float u=fract(arc)*pitch-.5*pitch+(h-.5)*2.;
        float v=band*.78;
        float dx=u+(.18-.4*h+fall*.73)*v+.18*cos(v*.77);
        float r=length(vec2(dx,v*.281));
        float a=1.-smoothstep(.47,.99,r);
        c*=1.-.61*bell((dx-.63)/1.44)*bell((v-.86)/3.1);
        c=mix(c,vec3(.974,.841,.738)*(.78+.22*lit)*(.74+.27*bell((dx+.19)/.53)),a*.89);
    }
    if(k>2.5) {
        float close=smoothstep(3.1,3.85,k);
        float boughs=noise(p*vec2(.53,.189));
        float fine=noise(p*vec2(.84,.92));
        vec3 evergreen=mix(vec3(.027,.059,.132),vec3(.123,.204,.292),lit);
        float coat=smoothstep(.47,.89,boughs*.47+.25*fine+.28*nap+.083*lit);
        evergreen+=vec3(.36,.389,.51)*coat*mix(.52,.94,close);
        float flanks=1.-smoothstep(1.,6.,depth);
        c=mix(c,evergreen,(.76+.22*close)*(1.-flanks*(1.-close)));
        if(close>.9){
            c=mix(vec3(.206,.271,.384),vec3(.517,.603,.723),.22+.26*lit+.173*nap+.21*boughs);
            c*=.57+.43*edge.x;
        }
        float edgeOfSnow=-4.3+.93*noise(.125*p)+1.6*sin(.018*p.x)+6.21*bell((p.x-734.)/37.)+1.9*fuzz;
        c=mix(c,vec3(.315,.397,.558),.76*(1.-smoothstep(-1.4,1.3,p.y-edgeOfSnow)));
    }
    c=mix(c,vec3(.256,.318,.509)+dusk,.083*(4.44-k));

    c*=.939;
    c+=dusk*.37;
    frag=vec4(c,1.);
}
