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
uniform vec4 course=vec4(0.,0.,1.,0.);
uniform float time;
#ifdef B29
in float formed;
#elif defined(B28)
uniform float headway;
#endif
#ifdef B30
in float alongLine;
uniform vec2 front;
uniform float rise;
uniform vec4 incline[8];
#endif
#ifdef B26
uniform vec4 lampAxis;
#endif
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

#ifdef B27
// Sawn fir viewed within arm's reach of the wall plate. The growth rings
// follow each individual brace and bend around the darker core of a knot.
vec3 heartwood(float lengthAndStain, bool red){
    float seed=fract(lengthAndStain);
    vec2 uv=faceCoord*vec2(.1*floor(lengthAndStain),.64);
    float tint=fleck(uv*vec2(.81,3.4)+seed*71.);
    float bark=fleck(uv*vec2(2.8,14.)+seed*11.);
    vec2 k=uv-vec2((.18+.64*seed)*.1*floor(lengthAndStain),
                   .14+.34*fract(seed*11.91));
    k.x*=.44;
    k.y+=.023*sin(7.1*k.x);
    float knot=length(k);
    float bend=.15*k.y*exp(-11.*knot)/(.023+knot);
    float v=uv.y+bend+.037*tint+.009*bark
            +.013*sin(uv.x*1.13+seed*52.)+.006*cos(uv.x*4.28);
    float streak=fleck(vec2(.76*uv.x,19.1*v)+83.*seed);
    float fibre=fleck(vec2(2.36*uv.x,67.1*v)+12.*seed);
    float ring=smoothstep(.13,.98,sin(134.*v+2.41*streak+.96*bark));
    float strand=.387+.33*tint+.36*streak+.21*fibre+.166*bark-.202*ring;
    float burl=.46+.53*fract(seed*5.38);
    strand*=1.-burl*(.58*exp(-sq(knot/.051))+.26*exp(-sq((knot-.066)/.012)));
    float recess=smoothstep(.002,.076,reveal(faceCoord));
    float wear=(1.-recess)*(.26+.72*bark)+.12*smoothstep(.7,.96,tint);
    vec3 colour=mix(vec3(.321,.122,.052),vec3(.556,.263,.111),seed);
    if(red)colour=mix(vec3(.202,.042,.027),vec3(.468,.114,.051),seed);
    return mix(colour,vec3(.703,.435,.21),.29*wear)*strand*(.8+.2*recess);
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
uniform vec3 den;
uniform vec2 slope;

vec3 nest(vec3 p,vec3 c){
    vec3 q=p-den;
    if(abs(q.x)>14. || abs(q.z)>9.)return c;
    mat2 local=mat2(slope.x,-slope.y,slope.y,slope.x);
    vec2 r=local*q.xz;
    // The silvery rim of snow around the bed and a trail curving up the bank.
#ifdef B26
    float bed=length(r/vec2(344.,172.))/unit;
    c*=1.-vec3(.63,.55,.46)*exp(-bed*bed*1.06);
    c+=vec3(.041,.064,.093)*exp(-sq((bed-1.29)*6.4));
    if(r.x>.82 && r.x<6.8){
        float stepNo=floor((r.x-.82)/.394);
        float heel=1.017+.394*stepNo;
        vec2 paw=r-vec2(heel,-.21-.102*sq(heel-.83)+.087*cos(3.14159*stepNo));
        float imprint=exp(-sq(paw.x/.102)-sq(paw.y/.134));
        c*=1.-.52*imprint*(1.-smoothstep(4.,6.8,r.x));
    }
#else
    float bed=length(r/vec2(3.12,1.39));
    c*=1.-vec3(.67,.59,.41)*exp(-bed*bed*1.24);
    c+=vec3(.084,.101,.128)*exp(-sq((bed-1.17)*9.));
    if(r.x>2.6 && r.x<12.8){
        float stepNo=floor((r.x-2.6)/.78);
        vec2 paw=r-vec2(3.+.78*stepNo, -.78-.062*sq(r.x-2.44)+.28*cos(3.14159*stepNo));
        float imprint=exp(-sq(paw.x/.208)-sq(paw.y/.257));
        c*=1.-.51*imprint*(1.-smoothstep(8.,12.8,r.x));
    }
#endif
    vec2 ray=local*sunKey;
    float h=-r.y/ray.y;
    vec2 px=vec2(512.+(r.x+ray.x*h)/unit,543.-(q.y+h)/unit);
    if(px.x>135. && px.x<899. && px.y>98. && px.y<558.){
        float shade=textureLod(herd,px/vec2(1024.,576.),clamp(h*.74+2.83,2.,5.1)).a;
        c*=1.-vec3(.47,.35,.21)*shade;
    }
    return c;
}

vec3 contact(vec3 p,vec3 c){
    if(pasture==2)return nest(p,c);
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
#ifdef B29
    // Clip in actual track metres. One wave crosses both rails and every
    // sleeper, including its reflection, even within a shutter interval.
    if(pigment.x>=45. && pigment.x<53. && (pass<2 || formed<0.))discard;
#elif defined(B28)
    // The final pair of rails is made of light. Its forward edge follows
    // the locomotive. It casts no permanent shadow over the entrance.
    if(pigment.x>=45. && pigment.x<48. && (pass<2 || pigment.y>headway+22.)) discard;
#endif
    if(pass<2){frag=vec4(1.);return;}
    if(position.y < -13.8) discard;
    vec3 p=position;
    vec3 n=normalize(N);
    vec2 shift=time*velocity+course.xy;
#ifdef B30
    vec3 look=normalize(vec3(-shift.x,rise,-shift.y)-p);
#else
    vec3 look=normalize(vec3(-shift.x,0.,-shift.y)-p);
#endif
    float d=dot(p.xz+shift,course.wz);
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
#ifdef B29
    } else if(m>=45 && m<=53){
        float rush=exp(-.48*formed);
        float frost=1.-smoothstep(17.,54.,formed);
        seed=fract(seed*5.973);
        float flash=.5+.5*sin(16.25*seed+time*3.15);
        float sparkle=pow(flash,3.);
        hot=true;
        if(m==45)c=vec3(.76,1.04,1.37)*(.96+.14*edge+.17*grain);
        if(m==46)c=vec3(1.72,1.19,.59)*(.92+.46*sparkle);
        if(m==47)c=vec3(1.33,1.78,2.38)*(.31+sparkle);
        if(m==48)c=vec3(.019,.029,.071);
        if(m==49)c=vec3(.066,.052,.087)*(.72+.26*grain+.21*seed);
        if(m==50)c=vec3(.54,.332,.217)*(.73+.44*seed+.16*grain);
        if(m==51)c=vec3(.137,.274,.41);
        if(m==52)c=vec3(.57,.74,.84);
        if(m==49||m==50)c+=frost*vec3(.38,.62,.77)*(.94+.29*grain);
        if(m==45)c+=frost*vec3(.38,.47,.68);
        if(m==53)c=vec3(2.47,3.15,3.5);
        c+=rush*vec3(.48,.79,.93);
#ifdef B30
        // The flash on polished steel stretches as the wave accelerates.
        if(m==45)c+=vec3(.49,.91,1.33)*exp(-formed/max(2.,front.y*.066));
    } else if(m==54){
        hot=true;
        c=fract(pigment.y*87.89)>.8?vec3(3.4,2.31,1.03):vec3(1.38,2.59,3.82);
#endif
#elif defined(B28)
    } else if(m>=45 && m<=47){
        float reach=seed-headway;
        float fired=smoothstep(0.,16.,reach+17.)*(1.-smoothstep(10.,22.,reach));
        float glint=.5+.5*sin(1.491*seed+time*3.91);
        hot=true;
        c=vec3(.34,.584,.783)+vec3(.36,.471,.627)*(.24*edge+glint*.54+fired*.94);
        if(m==46)c=mix(vec3(1.08,1.68,1.89),vec3(2.67,1.537,.618),glint);
        if(m==47)c*=.94+1.12*glint;
        c*=1.-.75*smoothstep(13.,22.,reach);
#endif
#ifdef B27
    } else if(m>=40 && m<=44){
        float mottling=fleck(vec2(p.x+p.z,p.y)*6.471);
        float speck=fleck(vec2(p.x-p.z,p.y)*21.8);
        if(m==40||m==43){
            vec3 plank=heartwood(seed,m==43);
            c=plank*(.64+.26*sky+.167*n.y+.46*lit+.18*warmth);
            c+=vec3(.038,.064,.123)*(.38+.69*sky+.34*edge);
            c+=glow*warmth*(.16+.24*plank.r);
        }else if(m==41){
            float rings=sin(82.*length(faceCoord-vec2(.35,.47))+.83*mottling);
            c=vec3(.379,.185,.096)*(.57+.29*sky+.232*lit+.069*rings+.169*speck);
            c+=vec3(.018,.039,.063)+.19*glow*warmth;
        }else if(m==42){
            c=mix(vec3(.028,.032,.059),vec3(.108,.136,.176),.36*mottling+.29*speck);
            c+=vec3(.081,.11,.167)*(.42*n.y+.42*edge+.23*sun+.35*gloss);
            c+=honey*(.147*warmth+.19*smoothstep(.68,.98,mottling)*speck);
        }else{
            hot=true;
            c=vec3(1.33,.706,.209)*(.81+.153*speck+.26*seed);
        }
#endif
#ifdef B26
    } else if(m>=32 && m<=39){
        // Stove enamel, hammered brass and lacquered coachwork. Keep
        // contrasts in the rims and pinstriping at the far side of a bay.
        float glint=pow(max(0.,dot(n,normalize(look+vec3(.63,1.,-.12)))),12.);
        c=vec3(.024,.044,.068);
        if(m==33)c=vec3(.018,.283,.209);
        if(m==34)c=vec3(.497,.049,.047);
        if(m==35)c=vec3(.897,.266,.042);
        if(m==36)c=vec3(.933,.62,.232);
        if(m==37)c=vec3(.63,.69,.741);
        c*=.67+.23*sky+.33*lit+.196*seed+.154*edge;
        c+=vec3(.036,.061,.108)*sky+glint*vec3(.376,.362,.299)+.062*n.y;
        c=max(c,vec3(.028,.033,.046));
        if(m==36)c+=honey*(.23*edge+.14*sky);
        if(m==38){
            hot=true;
            c=mix(vec3(.724,.306,.109),vec3(1.623,.964,.391),seed);
            c*=.6+.423*smoothstep(.01,.21,reveal(faceCoord));
        }
        if(m==39){
            hot=true;
            c=vec3(4.67,2.89,.83);
        }
#endif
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
                c=vec3(1.11,.656,.215)*(.976+.07*grit);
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
#ifdef B26
#ifdef B30
    if((m<32 || (m>=45&&m<=52)) && dot(lampAxis.zw,lampAxis.zw)>.5){
#else
    if(m<32 && dot(lampAxis.zw,lampAxis.zw)>.5){
#endif
        vec2 delta=p.xz-lampAxis.xy;
        float ahead=dot(delta,lampAxis.zw)-8.2;
        if(ahead>0. && ahead<46.){
            float side=dot(delta,vec2(lampAxis.w,-lampAxis.z));
            float r=1.37+.207*ahead;
            float lampHeight=1.79-.144*ahead;
#ifdef B30
            lampHeight+=incline[0].x+sin(incline[0].y)*(8.2+ahead);
#endif
            float w=exp(-(sq(side)+sq(p.y-lampHeight))/sq(r));
            w*=1.-smoothstep(8.,46.,ahead);
            c+=w*vec3(.64,.341,.137)*(.46+.43*sky);
        }
    }
#endif
    float mist=smoothstep(21.,229.,d);
    c=mix(c,vec3(.075,.162,.327),mist*(hot?.25:.44));
#ifdef B31
    // Let the more distant rows of town and treetops recede into the
    // same blue air as the headlands. Leave the magic itself alone.
    if(m<32) {
        float air=smoothstep(183.,580.,d)*(.54+.17*smoothstep(21.,61.,rise));
        c=mix(c,vec3(.222,.277,.438),air*(hot?.74:1.));
    }
#endif
#ifdef B30
    if(m>=45 && m<=53){
        float distant=smoothstep(204.,667.,alongLine);
        c=mix(c,vec3(.39,.46,.66),distant*(m==53?.32:.84));
        if(m==53)c*=1.+1.2*smoothstep(104.,434.,alongLine);
    }
#endif
#ifdef B28
    // The water integrates light across a tall cone. Preserve the radiance
    // of a tiny window or lens when it is filtered into that cone.
    if(pass==2 && m==38)c*=vec3(3.48,3.06,2.74);
    if(pass==2 && m==39)c*=13.3;
    if(pass==2 && m>=45 && m<=47)c*=vec3(.46,2.6,5.44);
#ifdef B29
    if(pass==2 && m==53)c*=vec3(.66,2.33,5.63);
#endif
#endif
    c*=mix(.48,1.,smoothstep(-13.8,-13.03,p.y));
    frag=vec4(c,1.);
#ifdef B30
    // Extinction in the far reaches of the bank, including the mirror pass.
    if(m>=45 && m<=53)frag*=1.-smoothstep(505.,690.,alongLine);
#endif
}
