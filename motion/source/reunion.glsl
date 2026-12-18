// Shared definitions and frost exposure from glass.frag.
uniform sampler2D wool;
uniform vec4 woolBox;
uniform vec2 pos;

void main(){
    vec2 uv=gl_FragCoord.xy/film;
    vec2 p=windowPixel(uv);
    vec3 bg=texture(scene,uv).rgb;
    float mask=smoothstep(0.,6.,623.+.073*p.x-p.y);
    float ice=(noise(p*.042)-.5)*.22+(noise(p*.12)-.5)*.129+(hash(floor(p*1.47))-.5)*.053;
    float age=time-39.04-.00309*length((p-vec2(553.,616.))*vec2(1.19,1.))+ice;
    // A breath of deep blue rime behind the drawing. Softens the golden
    // panes beyond his head so the two points of light in his eyes read.
    vec2 r=(p-pos-vec2(-13.,23.))/vec2(115.,177.);
    float breath=smoothstep(38.48,40.02,time)*exp(-dot(r,r));
    vec3 base=mix(bg,vec3(.056,.127,.266),.57*breath);
    base+=breath*ice*.119;
    vec3 lace=pane(base,ferns,fernsBox,p,1.,1.);
    vec3 col=mix(base,lace,.923);
    col=pane(col,pip,pipBox,p,age,1.);
    col=pane(col,wool,woolBox,p,1.,.36);
    col=pane(col,spell,spellBox,p,1.,.20);
    finalColor=vec4(mix(bg,col,mask),1.);
}
