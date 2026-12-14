// Cup coordinates use a radius of 51. +Y points toward the passenger, +Z up.
// Intersect the free surface and four rounded, lightly toasted cylinders.
// The porcelain, coaster and sill stay fixed in the car.
const vec3 eyes=vec3(0.,.98367,.18);
const vec3 down=vec3(0.,.18,-.98367);
const vec3 centers[4]=vec3[4](
    vec3(1.,-12.,18.),vec3(-17.,1.,10.4),vec3(24.,-4.,9.1),vec3(7.,14.,8.));
const vec3 axes[4]=vec3[4](
    vec3(.45,-.85,.51),vec3(.57,.8,-.32),vec3(-.32,.09,.85),vec3(.66,.6,-.69));
const vec2 dims[4]=vec2[4](vec2(11.9,10.5),vec2(11.4,10.6),vec2(10.6,10.4),vec2(11.8,10.6));

float puff(vec3 q,int i) {
    vec3 axis=normalize(axes[i]);
    vec3 p=q-centers[i];
    float z=dot(p,axis);
    float bevel=i==0?7.6:6.4;
    vec2 d=vec2(length(p-z*axis),abs(z))-dims[i]+bevel;
    return length(max(d,vec2(0.)))+min(max(d.x,d.y),0.)-bevel;
}

float cluster(vec3 p,out int id) {
    float d=200.;
    for(int i=0;i<4;i++) {
        float m=puff(p,i);
        if(m<d){d=m;id=i;}
    }
    return d;
}

vec3 sugar(vec3 q,int id,vec3 direction) {
    vec2 h=vec2(.32,0.);
    vec3 n=normalize(vec3(puff(q+h.xyy,id)-puff(q-h.xyy,id),
                          puff(q+h.yxy,id)-puff(q-h.yxy,id),
                          puff(q+h.yyx,id)-puff(q-h.yyx,id)));
    float occlusion=1.;
    for(int j=0;j<4;j++) if(j!=id)occlusion*=.53+.47*brush(-.2,6.5,puff(q,j));
    vec3 light=normalize(vec3(-.64,.21,.92));
    float key=clamp(.38+.66*dot(n,light),0.,1.);
    vec3 shade=mix(vec3(.59,.246,.117),vec3(1.24,.92,.734),key);
    float toast=noise(q.xz*.243+q.y*.126);
    vec3 seasoning=mix(vec3(.23,.053,.019),vec3(.66,.186,.036),key);
    shade=mix(shade,seasoning,brush(.659,.865,toast));
    if(id==0)shade=mix(shade,seasoning,.79*exp(-sq((q.x-.9)/4.1)-sq((q.z-24.)/4.6)));
    shade+=vec3(1.,.8,.59)*(.34*pow(1.-max(0.,dot(n,direction)),2.)+.19*max(0.,-n.y));
    shade*=.93+.12*noise(q.xy*1.75);
    return shade*occlusion*mix(.53,1.,brush(-.15,4.,q.z));
}

vec3 drinkSample(vec2 px,vec3 outside,vec3 still,float sway,float lag) {
    vec2 p=px-vec2(266.5,754.);
    float span=sqrt(max(0.,1.-sq(p.x/51.)));
    float front=749.1+10.4*span;
    if(abs(p.x)>50.8 || px.y>front)return still;
    float back=735.+.00194*sq(p.x);
    vec3 col=still;
    // Curved inside of the back rim, normally concealed by the cocoa.
    if(abs(p.x)<37.5) {
        float edge=px.y-back;
        vec3 ceramic=mix(vec3(1.,.77,.51),vec3(.31,.062,.016),brush(1.,9.,edge));
        col=mix(outside,ceramic,brush(-.5,.7,edge));
    }
    vec3 start=vec3(p.x,0.,0.)+down*p.y;
    float slope=.037*sway;
    float depth=(slope*p.x-start.z)/eyes.z;
    vec3 liquid=start+depth*eyes;
    float radial=length(liquid.xy);
    if(radial<51.) {
        vec2 ripple=liquid.xy-vec2(3.1*lag,0.);
        float shine=noise(.126*ripple)+.1*sin(ripple.y*.46+.18*ripple.x+lag);
        float roll=(.36-.23*liquid.x/51.+.23*sway)*brush(17.,39.,radial);
        col=mix(vec3(.225,.049,.011),vec3(.925,.35,.059),.29*shine+roll);
        col+=vec3(1.,.69,.35)*brush(.706,.994,shine)*.68;
        col*=.67+.33*brush(0.,6.,51.-radial);
    }
    if(abs(p.x)>41.)return col;
    // The floating pieces respond slightly after the wave on the chocolate.
    vec3 offset=vec3(2.65*lag,0.,.26*lag);
    float angle=.054*sway-.018*lag;
    mat2 roll=mat2(cos(angle),-sin(angle),sin(angle),cos(angle));
    start-=offset;
    start.xz=roll*start.xz;
    vec3 direction=eyes;
    direction.xz=roll*direction.xz;
    float t=48.;
    for(int i=0;i<24;i++) {
        vec3 q=start+t*direction;
        if(t<depth || t< -37.)break;
        int id;
        float d=cluster(q,id);
        if(d<.085)return sugar(q,id,direction);
        t-=d;
    }
    return col;
}

vec3 cocoa(vec2 p,vec3 outside,vec3 still,float lamp) {
    float t=time;
#if defined(B19) || defined(B20)
    t=0.;
#endif
    float envelope=brush(.67,1.63,t)*(1.-brush(3.38,4.92,t))
        +.73*brush(6.49,7.73,t)*(1.-brush(9.,10.48,t));
    float phase=6.18*t+.22*sin(t*1.7);
    float sway=envelope*sin(phase);
    float lag=envelope*sin(phase-.71);
    vec3 total=vec3(0.);
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++) {
        vec2 offset=vec2(i,j)*.66*1280./size.x;
        total+=drinkSample(p+offset,outside,still,sway,lag);
    }
    return total/9.*(1.+.6*lamp);
}
