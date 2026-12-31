#pragma once
namespace gpu {
constexpr auto POST=R"(#version 300 es
precision highp float;
precision highp sampler2D;
in vec2 tex;
out vec4 frag;
uniform sampler2D lit,zbuffer;
uniform vec2 pixel;
uniform float strength;
float luma(vec3 c){return dot(c,vec3(.299,.587,.114));}
float distanceAt(vec2 uv){
  const float near=.075,far=3000.;
  float z=texture(zbuffer,uv).r;
  return (near*far)/(far-z*(far-near));
}
float occlusion(vec2 offset,float depth,float radius){
  float t=distanceAt(tex+offset);
  float diff=depth-t;
  return smoothstep(.025*depth+.008,.072*depth+.045,diff)*(1.-smoothstep(.25*radius,radius,abs(diff)));
}
void main(){
  vec3 c=texture(lit,tex).rgb;
  vec3 a=texture(lit,tex+vec2(0.,pixel.y)).rgb;
  vec3 b=texture(lit,tex-vec2(0.,pixel.y)).rgb;
  vec3 d=texture(lit,tex+vec2(pixel.x,0.)).rgb;
  vec3 e=texture(lit,tex-vec2(pixel.x,0.)).rgb;
  // Adaptive soften only across high-contrast edges. Preserve stone joints.
  float l=luma(c),n=luma(a),s=luma(b),w=luma(e),r=luma(d);
  float span=max(l,max(max(n,s),max(w,r)))-min(l,min(min(n,s),min(w,r)));
  vec2 dir=vec2(n-s,w-r);
  float f=max(.0001,length(dir));
  dir/=f;
  vec3 edge=.5*(texture(lit,tex+pixel*dir*.64).rgb+texture(lit,tex-pixel*dir*.64).rgb);
  vec3 blur=.25*(a+b+d+e);
  c=mix(c+(c-blur)*.127,.70*edge+.30*blur,smoothstep(.057,.37,span)*.72);
  float depth=distanceAt(tex);
  if(strength>0. && depth<74.){
    float radius=clamp(.105*depth,.56,4.);
    vec2 scale=pixel*clamp(48./depth,2.,13.);
    vec2 q=vec2(.87,.5);
    float oc=0.;
    for(int j=0;j<5;j++){
      vec2 delta=q*scale*(.43+.21*float(j));
      float a0=occlusion(delta,depth,radius),a1=occlusion(-delta,depth,radius);
      float dz=abs(distanceAt(tex+delta)+distanceAt(tex-delta)-2.*depth);
      oc+=(a0+a1)*smoothstep(.013,.087,dz);
      q=mat2(.79,.613,-.613,.79)*q;
    }
    c*=1.-strength*min(.53,.132*oc);
  }
  // Linear to display sRGB, with a gentle vignette.
  c*=1.-.185*dot(tex-.5,tex-.5);
  c=mix(vec3(luma(c)),c,1.012);
  c=max(vec3(0.),(c-.18)*1.003+.18);
  vec3 rgb=mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));
  float noise=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));
  frag=vec4(rgb+(noise-.5)/255.,1.);
}
)";
}
