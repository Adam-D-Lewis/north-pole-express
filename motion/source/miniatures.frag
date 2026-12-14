#version 430 core
uniform int pass;
#ifdef B21
uniform vec2 sunKey;
#else
const vec2 sunKey=vec2(.71,.94);
#endif
uniform sampler2DShadow moon;
uniform sampler2D heights,pools;
uniform vec4 stage;
uniform vec2 velocity;
uniform float time;
in vec3 position, N;
in vec3 lightSpace;
in vec2 overhead;
flat in vec2 pigment;
out vec4 frag;

float hash(vec3 p) {
    p=fract(p*.1031);
    p+=dot(p,p.zxy+33.33);
    return fract((p.x+p.y)*p.z);
}
float sq(float a){return a*a;}
#ifdef B21
in vec2 faceCoord;
float fleck(vec2 uv) {
    vec2 cell=floor(uv),f=fract(uv);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(vec3(cell,7)),hash(vec3(cell+vec2(1,0),7)),f.x),
        mix(hash(vec3(cell+vec2(0,1),7)),hash(vec3(cell+vec2(1,1),7)),f.x),f.y);
}
float reveal(vec2 uv){
    vec2 v=min(uv,1.-uv);
    return min(v.x,v.y);
}
#endif

// A height field gives soft, local grounding shadows regardless of view.
float shade(vec2 uv,float h){
    vec2 scale=1./stage.zw;
    float occlusion=0.;
    for(int i=0;i<12;i++){
        float r=.24+.029*float(i*i);
        vec2 d=vec2(cos(2.4*i),sin(2.4*i));
        float y=28.-texture(heights,uv+d*scale*r).r*49.;
        occlusion+=clamp((y-h-.05)/r,0.,1.);
    }
    return occlusion/12.;
}

float moonlight(float oblique){
    vec3 uv=lightSpace-vec3(0.,0.,.0011+.0017*(1.-oblique));
    float f=0.;
    vec2 offset=1.08/textureSize(moon,0);
    for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
        f+=texture(moon,uv+vec3(vec2(i,j)*offset,0.));
    return f/9.;
}

uniform sampler2D herd;
uniform int pasture;
uniform vec4 marks[3],hooves[3];
uniform vec2 crops[3];
uniform float unit;

vec3 contact(vec3 p,vec3 c){
    // Project the actual moving coat, ears and antlers down onto the local snow, including the
    // changes in silhouette during the head lift.
    if(pasture==0 || p.x< -340. || p.x> -300. || p.z<65. || p.z>88.)return c;
    for(int j=0;j<3;j++){
        vec3 q=p-marks[j].xyz;
        float h=-q.z/sunKey.y;
        vec2 px=vec2(marks[j].w+(q.x+sunKey.x*h)/unit,498.-(q.y+h)/unit);
        float penumbra=clamp(h*.88+1.92,1.,5.45);
        if(px.x>crops[j].x&&px.x<crops[j].y&&px.y>90.&&px.y<509.){
            float shade=textureLod(herd,px/vec2(1024.,576.),penumbra).a;
            c*=1.-vec3(.46,.378,.215)*shade;
        }
        if(q.z<5.3 && q.z>-.08 && q.x>.9 && q.x<6.3){
            // Paired, partially drifted-over hoof marks behind each grazer.
            float stepNo=floor((q.x-.9)/.59);
            float path=.48*q.x+.074*sin(stepNo*4.52+j)+.145*cos(3.141593*stepNo);
            vec2 pt=vec2(q.x-1.19-.59*stepNo,q.z-path);
            pt.x+=.24*pt.y;
            float dist=sq(pt.x/.137)+sq((abs(pt.y)-.063)/.066);
            c*=1.-.23*exp(-dist)*smoothstep(.9,1.38,q.x)*(1.-smoothstep(4.4,6.3,q.x));
        }
        if(abs(q.z)<2.1){
            vec4 gaps=q.x-(hooves[j]-marks[j].w)*unit;
            float rad=min(min(abs(gaps.x),abs(gaps.y)),min(abs(gaps.z),abs(gaps.w)));
            float foot=exp(-sq(rad/.28)-sq(q.z/.33));
            float body=exp(-sq(q.x/2.02)-sq(q.z/.76));
            c*=1.-vec3(.71,.655,.5)*(.81*foot+.29*body);
        }
    }
    return c;
}

void main(){
    if(pass<2){frag=vec4(1.);return;}
    if(position.y < -13.8) discard;
    vec3 p=position;
    vec3 n=normalize(N);
    vec3 look=normalize(vec3(-time*velocity.x,0.,-time*velocity.y)-p);
    float d=p.z+time*velocity.y;
    int m=int(pigment.x+.5);
    float seed=pigment.y;
    float direct=max(0.,dot(n,normalize(vec3(sunKey.x,1.,sunKey.y))));
    float sky=clamp(.52+.48*n.y,0.,1.);
    float edge=sq(1.-abs(dot(n,look)));
    float sun=moonlight(direct);
    float lit=sun*(.77*direct+.24*smoothstep(-.04,.66,direct));
    float gloss=pow(max(0.,dot(n,normalize(vec3(.58,.86,-.49)))),15.);
    float wool=hash(floor(p*29.));
    float grain=hash(floor(p*vec3(4.,25.,5.)));
    vec2 pool=texture(pools,overhead).rg;
    float height=pool.g/max(pool.r,.0001);
    float warmth=pool.r*exp(-.126*sq(p.y-height));
    if(m==22||m==23)warmth=pool.r*(.044+.83*exp(-.087*sq(p.y-height)));
    vec3 honey=vec3(1.,.72,.43);
    vec3 glow=vec3(1.,.50,.17);
    vec3 c;
    bool hot=false;
    if(m==2 || m==5 || m==24){
        bool ground=m==5;
        float ao=ground?shade(overhead,p.y):0.;
        float tint=.39+.26*seed+.21*sky+.13*edge;
        c=mix(vec3(.103,.141,.265),vec3(.543,.641,.88),(.07+.53*sky+.13*edge+.17*sun)*tint);
        c+=honey*(.54*lit+.17*gloss*sun+.097*edge*sun);
        if(!ground) c+=vec3(.064,.072,.111)*sky+.186*max(0.,n.x)*honey;
        if(ground)c*=vec3(.785,.846,.934);
        if(m==24)c+=vec3(.11,.074,.067);
        c*=1.-.73*ao;
        if(ground){
            c=contact(p,c);
            // The travelling light of the carriage skims the nearest snow.
            float lantern=exp(-sq((d-16.)/7.7))*(.5+.5*sky);
            c+=lantern*vec3(.099,.035,.008);
        }
        if(ground && n.y<.71){
            float rock=smoothstep(.24,.67,.97-n.y);
            c=mix(c,vec3(.111,.134,.237)*(.69+.45*grain+.25*wool)+.17*sun*direct,rock*.96);
        }
        c+=warmth*vec3(.57,.236,.031)*(.45+.75*sky);
        c*=.916+.052*seed+.101*wool;
        c+=vec3(1.,.89,.75)*.44*pow(wool,45.)*lit;
#ifdef B21
        if(m==24||m==5) {
            vec2 st=(p.xz+vec2(.7,-.43)*p.y);
            float nap=fleck(st*4.78);
            float woolly=fleck(st*vec2(16.,10.)+.86*nap);
            float drift=fleck(st*.94+.16*woolly);
            float yarn=pow(1.-abs(2.*woolly-1.),3.);
            c*=.819+.088*nap+.091*woolly+.131*drift+.083*yarn;
            c+=honey*.193*pow(woolly,11.)*(.43+lit);
            if(m==24){
                c+=vec3(.062,.057,.074)*smoothstep(.1,.75,sky);
                c*=.91+.123*sky-.073*n.x;
            }
        }
#endif
    } else if(m==3){
        c=mix(vec3(.008,.024,.061),vec3(.117,.244,.26),.034+.33*seed+.11*sky+.26*sun);
        c+=vec3(.264,.245,.179)*lit+.122*edge*vec3(.27,.48,.79);
        c+=warmth*glow*(.17+.19*direct);
    } else if(m==7 || (m>=16 && m<=19)){
        hot=true;
        c=vec3(2.19,1.09,.273)+seed*vec3(.52,.76,.53);
        if(m==7){
            float fire=.94+.024*cos(time*2.96+seed*37.)+.05*sin(time*1.92+seed*44.);
            c=fire*mix(vec3(.96,.276,.03),vec3(1.86,1.18,.427),seed);
            c+=vec3(.08,.068,.03)*grain;
#ifdef B21
            float recess=smoothstep(.0,.177,reveal(faceCoord));
            float curtain=fleck(vec2(4.25*(p.x+p.z),p.y*.6));
            float reflect=sin((p.x+.235*p.y+1.13*p.z)*17.84);
            c*=.49+.31*recess+.19*curtain+.073*reflect;
            c*=vec3(1.,.796+.119*recess,.696+.219*recess);
            c+=vec3(.325,.164,.041)*exp(-sq((faceCoord.x-.44)/.152)-sq((faceCoord.y-.41)/.376));
#endif
        }
        if(m==17)c=vec3(2.84,.16,.049);
        if(m==18)c=vec3(.084,1.63,.77);
        if(m==19)c=vec3(2.38,1.46,.54);
    } else if(m==1){
        c=mix(vec3(.29,.027,.042),vec3(.92,.071,.042),.29+.48*sky+.18*seed);
        c+=honey*(.33*lit+.083*edge)+.56*gloss;
    } else if(m==11 || m==22 || m==23 || m==15){
        float fac=.28+.26*sky+.16*sun+.21*seed+.17*lit;
        if(m==11)c=mix(vec3(.042,.065,.12),vec3(.38,.421,.537),fac-.18);
        if(m==22)c=mix(vec3(.109,.14,.214),vec3(.571,.555,.576),fac);
        if(m==23 || m==15){
            // Rough stone coursing around the arches, smaller bricks on the chimneys.
            vec2 face=vec2(.8623,.5064);
            vec2 wall=vec2(dot(p.xz,face),p.y);
            if(abs(dot(n.xz,face))>.68){
                wall=vec2(dot(p.xz,vec2(-face.y,face.x)),p.y+.21*wall.x);
            }
            if(m==15)wall=vec2(p.x+.44*p.z,p.y)*2.16;
            wall.y*=1.76;
            wall.x+=.54*floor(wall.y);
            vec2 uv=fract(wall);
            float mortar=smoothstep(.025,.093,min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y)));
            float block=hash(vec3(floor(wall),seed));
            c=vec3(.176,.216,.309)*(.38+.38*sky+.13*sun+.49*block);
            if(m==15)c=vec3(.45,.196,.104)*(.77+.32*block);
            c*=.62+.44*mortar;
            c+=.065*vec3(.79,.81,.84)*mortar*(1.-smoothstep(.055,.21,uv.y));
        }
        if(m==22||m==23) {
            c*=.56+.44*smoothstep(-14.,-4.,p.y);
            c+=vec3(.045,.065,.078)*smoothstep(-6.,-3.45,p.y);
        }
        c*=.805+.26*wool+.094*grain;
        c+=.18*lit*honey+.46*warmth*glow;
    } else {
        vec3 ink=mix(vec3(.156,.079,.068),vec3(.347,.172,.092),seed);
        if(m==4)ink=vec3(.047,.056,.087);
        if(m==6)ink=vec3(.587,.065,.041);
        if(m==8)ink=vec3(.448,.205,.096);
        if(m==9)ink=vec3(.041,.026,.023);
        if(m==10)ink=vec3(.19,.227,.31);
        if(m==12)ink=vec3(.893,.777,.619);
        if(m==13)ink=vec3(.906,.399,.072);
        if(m==14)ink=vec3(.067,.311,.297);
        if(m==20)ink=vec3(.514,.579,.664);
        if(m==21)ink=vec3(.065,.108,.18);
        if(m==25)ink=vec3(.656,.812,.93);
        c=ink*(.51+.115*seed+.229*sky+.096*grain+.27*lit+.094*n.x);
        c+=vec3(.037,.074,.142)*(.34+.61*sky)+.114*gloss*sun;
        c+=warmth*glow*(.19+.21*sky);
        if(m==6||m==12||m==13||m==14||m==8) {
            // End grain and fine, lengthwise fibres on painted siding.
            vec3 g=vec3(p.x*32.,p.y*1.06,p.z*32.);
            float brush=hash(floor(g))*.5+hash(floor(g*2.))*.5;
            c*=.805+.166*seed+.184*brush;
        }
#ifdef B21
        if(m==6||m==8||m==12||m==13||m==14||m==0){
            // Paint and grain are anchored to the timber, with the grooves
            // just large enough to survive the frame exposure at the quay.
            float s=p.x*.92+p.z*1.187+.032*sin(1.76*p.y+.17*p.x+seed);
            float cut=fleck(vec2(7.86*s,.781*p.y)+seed*31.);
            float fibres=fleck(vec2(21.4*s+.72*cut,2.74*p.y));
            float wear=fleck(vec2(2.*s,p.y*1.44)+seed*8.);
            float shade=.67+.25*cut+.28*fibres+.146*wear;
            if(m!=0){
                float seam=smoothstep(.006,.087,reveal(faceCoord));
                float left=1.-smoothstep(.01,.115,faceCoord.x);
                shade*=.64+.29*seam+.16*left+.084*seed;
            }
            c*=shade*(.92-.121*n.x+.089*sun);
            c+=warmth*vec3(.42,.153,.034)*(.51+.62*cut);
            c+=honey*.061*smoothstep(.64,.97,wear)*fibres;
        }
        if(m>=26) {
            float grit=fleck(6.73*vec2(p.x+p.z,p.y));
            float stain=fleck(1.87*vec2(p.x-p.z,p.y)+grit*.47);
            if(m==26){
                float oxidation=.39*stain+.32*grit+.37*seed;
                c=mix(vec3(.015,.094,.119),vec3(.127,.526,.477),oxidation);
                float lip=1.-smoothstep(.056,.44,faceCoord.y);
                c*=.72+.36*lit+.111*seed+.23*lip;
                c+=honey*(.128*grit+.072*gloss)*stain;
                c+=vec3(.046,.07,.092)*edge;
            } else if(m==27) {
                c=mix(vec3(.169,.107,.074),vec3(.693,.471,.202),grit*.42+.22*stain+.2*sun);
                c+=honey*(.52*gloss+.28*lit+.24*edge);
            } else if(m==30) {
                c=vec3(1.41,.792,.294)*(.976+.07*grit);
                hot=true;
            } else if(m==28){
                c=vec3(.108,.047,.046)*(.62+.41*stain);
            } else {
                c=vec3(.914,.762,.498)*(.58+.18*stain+.2*grit);
            }
        }
#endif
        if(m==25||m==20)c+=.261*edge+.41*gloss;
    }
#ifdef B21
    if(m==23||m==22||m==15) {
        vec2 u=vec2(p.x+p.z*.63,p.y);
        float dent=fleck(u*3.72)+.57*fleck(u*10.4);
        c*=.72+dent*.319+.089*grain;
    }
#endif
    float mist=smoothstep(21.,229.,d);
    c=mix(c,vec3(.075,.162,.327),mist*(hot?.25:.44));
    c*=mix(.48,1.,smoothstep(-13.8,-13.03,p.y));
    frag=vec4(c,1.);
}
