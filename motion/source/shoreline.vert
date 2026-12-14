#version 430 core
uniform vec2 ride;
uniform ivec2 grid;
uniform float time;
out vec2 uv;

// Survey the ridges from the starting eye position. The embroidered snow
// lines are the texture coordinates for a relief mesh in metres. The same
// camera dolly drives this mesh, the jetty, and the spruces along the track.
const ivec2 corners[6]=ivec2[6](ivec2(0),ivec2(1,0),ivec2(1),ivec2(0),ivec2(1),ivec2(0,1));
void main() {
    int cell=gl_VertexID/6;
    ivec2 ij=ivec2(cell%grid.x,cell/grid.x)+corners[gl_VertexID%6];
    uv=vec2(0.,.15)+vec2(ij)/vec2(grid)*vec2(1.,.55);
#ifdef B20
    // Extend the relief past the jamb for longer runs.
    uv.x=uv.x*1.14-.14;
#endif
    vec2 px=uv*vec2(1672.,941.);
    float coast=smoothstep(1000.,1310.,px.x+1.65*(px.y-304.))*smoothstep(238.,332.,px.y);
    float depth=1./mix(mix(1./7400.,1./3760.,smoothstep(238.,382.,px.y)),1./1780.,coast);
#ifdef B20
    // The embroidered peaks and the snow at their foot are one range.
    // Keep the depth gradient small across the sky so the ridge stays sharp.
    depth=7480.-960.*smoothstep(225.,395.,px.y);
#endif
    vec2 center=vec2(.5,.417);
    vec2 film=.801*vec2(1.,16./9.);
    vec3 world=depth*vec3((uv-center)/film,1.);
    world.xz+=ride*time;
    vec2 screen=center+world.xy*film/world.z;
    gl_Position=vec4((2.*screen-1.)*world.z,0.,world.z);
}
