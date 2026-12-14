#version 430 core
layout(location=0) in vec3 mesh;
layout(location=1) in vec3 norm;
layout(location=2) in vec3 root;
layout(location=3) in vec3 tip;
layout(location=4) in vec4 params;
uniform int shape, fromSun, mirrored;
uniform float waterY;
uniform vec3 motion;
uniform vec2 size, jitter, lens;
uniform float time;
out vec3 world, N, sunUV;
flat out vec2 mat;

void main() {
    mat = params.zw;
    if(shape == 0) {
        vec3 z = normalize(tip-root);
        vec3 x = normalize(cross(z,vec3(.94,.13,.17)));
        vec3 y = cross(z,x);
        world = mix(root,tip,mesh.z)+(x*mesh.x+y*mesh.y)*mix(params.x,params.y,mesh.z);
        N = x*norm.x+y*norm.y;
    } else if(shape == 1) {
        world = root + mesh*tip;
        N = norm/tip;
    } else {
        world = mesh;
        N = norm;
        mat = vec2(5.,.74);
    }
    // Light from behind and to the right, in the direction of the moon.
    sunUV = vec3((world.x-.73*world.y+80.)/112.,
                 (world.z-1.31*world.y+16.)/80., (11.-world.y)/34.);
    if(fromSun != 0) {
        gl_Position = vec4(sunUV*2.-1.,1.);
        return;
    }
    vec3 pos = world + motion*time;
    if(mirrored != 0) pos.y = 2.*waterY - pos.y;
    pos.y += .007*sin(3.55*time)+.0026*sin(time*13.8);
    pos.x += .009*cos(2.63*time);
    vec2 xy = pos.xy * vec2(1.,-1.)/pos.z * size.x*.801 + size*vec2(.5,.417);
    float coc = clamp(32./pos.z-1.0,0.,7.);
    xy += jitter + lens * coc * 1.25 * size.x/1280.;
    gl_Position = vec4((xy/size*2.-1.)*pos.z,(pos.z-1.)*.995,pos.z);
}
