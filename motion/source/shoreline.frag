#version 430 core
uniform sampler2D plate;
in vec2 uv;
out vec4 frag;

void main() {
    vec2 pixels=vec2(1672.,941.);
    vec2 p=uv*pixels;
    // Continue the wool behind the left jamb without carrying its ice along.
    p.x=101.+abs(p.x-101.);
    vec3 yarn=texture(plate,p/pixels).rgb;
#ifdef B20
    // Only the distant mountain range belongs at this depth. The fishing
    // hamlet below it is now modelled separately, down to its own waterline.
    float band=mix(343.,272.,smoothstep(1100.,1547.,p.x));
    float mask=smoothstep(1112.,1220.,p.x)*smoothstep(band-24.,band+14.,p.y);
    vec3 hills=texture(plate,vec2(p.x-668.,p.y)/pixels).rgb;
    yarn=mix(yarn,hills,mask);
#endif
    float ridge=mix(155.,208.,smoothstep(804.,1006.,p.x));
    float a=smoothstep(ridge,ridge+26.,p.y);
    // Only the cottage reflections travel with the far bank. Keep the moon
    // path on the surface of the lake and the stars at optical infinity.
    float lights=smoothstep(1232.,1251.,p.x);
#ifdef B20
    a*=1.-smoothstep(393.,402.,p.y);
#else
    a*=mix(1.-smoothstep(393.,407.,p.y),1.-smoothstep(533.,566.,p.y),lights);
#endif
    frag=vec4(yarn,a);
}
