// The station carpenter's work. Coordinates in metres along and above
// the railway. +s goes forward, hence a painted board faces toward -s.
uniform int bore;
uniform sampler2D painted;
const vec3 brassLight=vec3(1.,.602,.211);
const vec3 nightBlue=vec3(.107,.166,.277);

float lip(float d,float w) {
    return 1.-brush(w-.008,w+.008,abs(d));
}

float bolt(vec2 q,float r) {
    float a=length(q)/r;
    return (1.-brush(.86,1.1,a))*(.41+.38*dot(q/r,vec2(.45,.84)))-
           .23*exp(-sq((a-1.15)*5.));
}

float timber(vec2 p){
    float grain=noise(p*vec2(4.8,1.7));
    float x=p.x+.015*grain+.022*noise(p*vec2(.43,2.1));
    return .717+.24*noise(vec2(x*22.,p.y*.81))+.116*grain+
           .093*noise(vec2(x*64.,p.y*3.1));
}

vec3 woodwork(vec2 p) {
    float logY=p.y/.368+.41;
    vec2 uv=vec2(p.x,fract(logY));
    float side=hash(vec2(floor(logY),21.));
    float bevel=.68+.31*brush(.012,.11,min(uv.y,1.-uv.y));
    return vec3(.31,.163,.103)*timber(p.yx)*bevel*(.813+.348*side)
           +vec3(.052,.074,.123)+.123*brassLight*lip(uv.y-.086,.031);
}

vec3 dressedStone(vec2 p) {
    float y=(p.y+.021*noise(p+.67))/.485;
    float u=(p.x+.026*noise(p*2.1))/1.212+.43*floor(y);
    vec2 cell=floor(vec2(u,y));
    vec2 tile=(fract(vec2(u,y))-.5)*vec2(1.212,.485);
    float edge=max(abs(tile.x)-.606,abs(tile.y)-.2425)+.031*(noise(p*13.42)-.571);
    float spot=noise(p*.64);
    float grain=noise(p*vec2(6.4,4.6))+.33*noise(p*25.9);
    vec3 paint=vec3(.147,.196,.286)*(.427+.381*hash(cell)+.493*grain+.238*spot);
    paint*=1.-.34*brush(-.029,-.004,edge);
    paint+=vec3(.083,.113,.148)*lip(tile.y-.212,.012)*(.212+.797*grain);
    paint*=.82+.181*brush(-.244,-.186,tile.y);
    return paint;
}

// The visible boundary is the intersection of the openings in the two
// faces. Rays which clear the inside face may hit a return or the soffit.
vec3 arcadeSample(vec3 beyond,vec2 dir,vec2 aperture) {
    float z=7.8;
    vec2 a=dir*z+aperture;
    float begin=arcade.x,end=arcade.y;
    float lengthS=end-begin;
    float span=lengthS/max(1.,floor(lengthS/10.16+.5));
    float thick=.83;
    vec2 local=a-vec2(begin,0.);
    float spanNo=clamp(floor(local.x/span),0.,floor(lengthS/span+.5)-1.);
    local.x-=(spanNo+.5)*span;
    vec2 other=local+dir*thick;
    float r=span*.5-.635;
    float spring=.58;
    vec2 arch=vec2(r,2.43);
    vec2 front=vec2(local.x,max(local.y-spring,0.));
    vec2 back=vec2(other.x,max(other.y-spring,0.));
    float f=(length(front/arch)-1.)*r;
    float h=(length(back/arch)-1.)*r;
    float sill=-1.798;
    f=max(f,sill-local.y);
    h=max(h,sill-other.y);
    float d=max(f,h);
    float cover=opening(a.x,arcade.xy,.026);
    if(cover==0. || d<-.016)return beyond;
    float inside=brush(-.013,.013,f);
    vec2 p=vec2(metres+a.x,a.y);
    float post=abs(local.x)-span*.5;
    float drift=.033*noise(vec2(p.x*2.174,7.3))+.018*noise(p*13.77);
    float frost=lip(local.y-sill+.051-drift,.067);
    float glint=lip(local.y-sill+.144-drift,.018);
    vec3 face=dressedStone(p);
    float ribbon=brush(-.027,.012,f)*(1.-brush(.301,.353,f));
    float facet=local.y<spring?(spring-local.y)/.485:
                atan(front.y/arch.y,abs(front.x)/r)*11.46;
    float seam=lip(fract(facet+.5)-.5,.035);
    vec3 trim=vec3(.29,.366,.469)*(.79+.171*noise(p*3.4)+.112*hash(vec2(floor(facet),spanNo)));
    trim*=1.-.331*seam;
    face=mix(face,trim,ribbon);
    face+=vec3(.117,.144,.182)*(lip(f-.049,.024)+.71*lip(f-.321,.015));
    face*=1.-.411*exp(-sq((f-.409)/.099));
    // Cut stone collars over a slightly wider footing.
    float collar=lip(local.y-spring+.029,.107)+lip(local.y+1.224,.237);
    face=mix(face,trim*.71,min(1.,collar));
    face+=vec3(.151,.173,.201)*(lip(local.y-spring-.057,.031)+lip(local.y+1.02,.035));
    // Narrow stepped recess beneath the capital and a bronze diamond
    // set into the midpoint. No strokes are attached to the screen.
    float niche=max(-post-.214,abs(p.y+.28)-.529);
    face*=1.-.207*(1.-brush(-.031,.012,niche));
    face+=vec3(.111,.138,.164)*lip(niche+.042,.017)*brush(-.27,.51,p.y);
    float diamond=-post+abs(p.y+.246)*.612;
    vec3 inlay=vec3(.31,.174,.091)+brassLight*.183*brush(-.317,-.041,p.y);
    inlay+=brassLight*.282*lip(diamond-.152,.02);
    inlay+=brassLight*.255*bolt(vec2(post,p.y+.246),.071);
    face=mix(face,inlay,1.-brush(.172,.188,diamond));
    face*=.54+.24*noise(p*1.57)+.29*noise(p*vec2(2.43,4.713))+.22*noise(p*29.);
    face*=.841-.225*brush(1.21,2.11,p.y);
    vec3 side=.42*dressedStone(p+vec2(.21,.063));
    // Parallax into the opening, with a cool outer edge and a warmer reveal.
    float depth=clamp(-f/max(.0001,h-f),0.,1.);
    side*=.71+1.44*depth*depth;
    side+=vec3(.16,.234,.308)*brush(.84,1.,depth);
    if(local.y<sill+.37)side=mix(side,vec3(.41,.52,.69),.87);
    face+=vec3(.054,.095,.142)*(.25+.75*brush(-1.42,.55,local.y));
    face+=brassLight*(.089*exp(-sq((local.y-.93)/1.14))*noise(p*.64));
    vec3 block=mix(side,face,inside);
    block=mix(block,vec3(.491,.577,.719)*(.71+.314*noise(p*16.)),frost);
    block+=.135*vec3(.87,.94,1.)*glint;
    return mix(beyond,block,cover*brush(-.013,.013,d));
}

vec3 framed(vec2 uv,vec2 p,vec3 wood,bool roundel) {
    float d=roundel?1.71-length(p):min(12.02-abs(p.x),2.404-abs(p.y));
    float rim=lip(d+.115,.111);
    float gild=lip(d+.206,.022)+lip(d+.036,.018);
    float beam=1.-brush(.053,.08,abs(d+.228));
    vec3 edge=vec3(.382,.166,.078)*timber(p);
    edge+=vec3(.36,.287,.117)*gild+vec3(.12,.069,.03)*beam;
    wood*=1.-.58*exp(-sq((d+.247)/.12));
    wood=mix(wood,edge,rim);
    if(d<-.025)return wood;
    float gap=fract((p.x+.41)*1.841);
    float seams=1.-.4*(1.-brush(.002,.031,min(gap,1.-gap)));
    float stain=noise(p*vec2(2.1,5.73));
    float grain=timber(p);
    vec3 ink=textureLod(painted,uv,1.36+log2(1920./size.x)).rgb;
    float key=.83+.18*noise(p*vec2(6.8,4.32));
    float wear=.054+.134*stain+.29*brush(.63,.78,grain*stain);
    ink=mix(ink,vec3(.366,.171,.059),wear)*grain*key*seams;
    ink+=vec3(.14,.091,.049)*lip(gap-.035,.014);
    ink*=.72+.28*brush(0.,.13,d);
    return mix(wood,ink,brush(-.008,.012,d));
}

vec3 lamplight(vec2 p) {
    float x=p.x,y=p.y;
    float glass=lip(x,.129)*lip(y,.271);
    float brass=lip(abs(x)-.145,.025)*lip(y,.29)
              +lip(abs(y)-.277,.037)*lip(x,.22);
    float crown=lip(x,.21-(y-.32)*1.19)*brush(.313,.34,y)*(1.-brush(.46,.49,y));
    vec3 shell=vec3(.191,.125,.083)*max(brass,crown);
    vec3 pool=brassLight*(.201*exp(-sq(x/1.87)-sq(y/1.68))
                        +.231*exp(-sq(x/.47)-sq(y/.71)));
    return pool+shell+glass*vec3(.54,.393,.186)*(.723+.277*lip(x,.065));
}

vec3 tunnelSample(vec3 beyond,vec2 dir,vec2 aperture) {
    bool mural=bore==1 || bore==4;
    float z=mural?10.45:7.8;
    vec2 a=dir*z+aperture;
    float cover=opening(a.x,portal.xy,.027);
    if(cover<=0.)return beyond;
    vec2 p=vec2(metres+a.x,a.y);
    float x=a.x-.5*(portal.x+portal.y);
    float depth=brush(-1.,8.,a.x-portal.x)*brush(-1.,8.,portal.y-a.x);
    float foot=1.-brush(-1.88,-1.66,a.y);
    vec3 color;
    if(bore==3) {
        // The long tunnel belongs to the seven lights.
        color=masonry(p,metres);
    } else if(mural) {
        vec2 place=vec2(x,a.y+.293);
        vec2 uv=.5-place/vec2(24.,4.8);
        uv.y=(clamp(uv.y,.01,.99)+float(bore==4))/3.;
        color=woodwork(p)*vec3(.66,.68,.81);
        color=framed(uv,place,color,false);
        float wick=cos(.464*x);
        float varnish=.781+.126*wick-.083*sq(a.y*.338);
        color*=vec3(.993,.961,.916)*varnish;
        color+=vec3(.038,.053,.083);
        color+=lamplight(vec2(abs(x)-14.85,a.y-.526))*.63;
    } else if(bore==2){
        color=dressedStone(p)*.684;
        vec2 place=vec2(x,a.y+.076);
        vec2 uv=vec2(.5,5./6.)-place/vec2(17.48,10.49);
        color=framed(uv,place,color,true)*.774;
        color+=lamplight(vec2(abs(x)-5.63,a.y-.74))*.714;
    } else if(bore==0) {
        color=.66*woodwork(p);
        float r=fract((x+.35)/7.87)-.5;
        color*=.93-.511*exp(-sq((r+.023)*13.));
        color=mix(color,vec3(.201,.098,.074)*timber(p),lip(r,.044));
        color+=vec3(.201,.12,.078)*lip(abs(r)-.039,.0042);
        color+=.81*lamplight(vec2(abs(x)-7.4,a.y-.677));
    } else if(bore==5){
        // Marine green ribs beside the sound.
        float r=fract(x/6.13)-.5;
        vec3 enamel=vec3(.063,.242,.244)*(.57+.61*noise(p*1.91));
        color=dressedStone(p)*vec3(.38,.621,.632);
        color=mix(color,enamel,lip(r,.084));
        color+=vec3(.104,.167,.178)*lip(abs(r)-.071,.006);
        float rivet=bolt(vec2(abs(r)*6.13-.306,fract(a.y*2.)*.5-.25),.052);
        color+=vec3(.35,.27,.161)*rivet;
        color+=lamplight(vec2(x,a.y-.95))*.53;
    } else {
        // Blue fissures in the last, short rock cut before the mill.
        vec2 b=vec2(p.x+.273*p.y,p.y);
        float split=noise(b*vec2(1.61,.22)+noise(p*.94)*.41);
        float grain=noise(b*vec2(7.3,1.35))*.69+noise(p*6.8)*.31;
        color=vec3(.119,.249,.371)*(.227+.72*split+.341*grain);
        color+=vec3(.149,.235,.253)*exp(-sq((split-.673)/.054))*(.331+.69*grain);
        color*=.61+.34*brush(-2.,1.8,b.y);
    }
    color+=nightBlue*(1.-depth)*.63;
    if(!mural)color*=1.-foot*.33;
    return mix(beyond,color,cover);
}

vec3 underRoof(vec3 landscape,vec2 dir) {
    float entry=max(portal.z,.37*arcade.z);
    vec3 base=landscape*(1.-entry*.236);
    // Seven exposure times across 1/96 s. Limited, approximately circular
    // defocus in the lens. Most of the movement is along the rails.
    vec3 c=vec3(0.);
    for(int j=0;j<7;j++){
        float a=float(j)*2.399963;
        vec2 pupil=vec2(cos(a),sin(a))*sqrt((float(j)+.5)/7.)*.0163;
        pupil+=vec2(speed*(float(j)-3.)/(7.*96.),rise);
        vec3 ray=base;
        if(arcade.z>0. && time>300.)ray=arcadeSample(ray,dir,pupil);
        if(portal.z>0.)ray=tunnelSample(ray,dir,pupil);
        c+=ray;
    }
    return c/7.;
}
