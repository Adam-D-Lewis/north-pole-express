#version 430 core
in vec4 ray;
out vec3 colour;
void main(){
    float z=abs(ray.x)/ray.y;
    float rise=(ray.x-.56)/1.33;
    float gain=.21*exp(-rise*rise)+.43*exp(-z*z*4.04)+.31*exp(-z*2.09);
    gain*= (.74+.25*cos(ray.x*.2))*clamp((ray.x+3.)*.27,0.,1.)*ray.z;
    colour=gain*(ray.w<.5?vec3(.075,.354,.173):vec3(.049,.21,.213)*(ray.w<1.5?.49:.194));
}
