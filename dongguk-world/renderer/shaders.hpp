#pragma once
// GLSL ES 3.00 programs, compiled by the C++ renderer at startup.
namespace gpu {
constexpr auto FULL=R"(#version 300 es
precision highp float;
out vec2 tex;
void main(){
  vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
  tex=p; gl_Position=vec4(2.*p-1.,1.,1.);
})";
constexpr auto SKY=R"(#version 300 es
precision highp float;
in vec2 tex;
out vec4 frag;
uniform vec3 forwardVec,rightVec,upVec,sun;
uniform vec3 perspective;
uniform highp sampler2D skyTexture;
void main(){
  vec2 q=tex*2.-1.;
  vec3 v=normalize(forwardVec+q.x*rightVec/perspective.x+(q.y+perspective.z)*upVec/perspective.y);
  float e=clamp(v.y,0.,1.);
  float mu=max(0.,dot(sun,v));
  // Rotate the measured 47.9 degree sun to the shadow map's azimuth.
  float u=.594970703+atan(sun.x*v.z-sun.z*v.x,dot(sun.xz,v.xz))*.15915494;
  float h=clamp(acos(e)*.63661977,.001,.999);
  vec3 hdr=(exp2(textureLod(skyTexture,vec2(u,h),.13).rgb*6.)-1.)*.125;
  vec3 c=hdr*vec3(1.49,2.37,3.74);
  vec3 cloud=c/(.92+c)*1.32;
  vec3 sky=mix(vec3(.71,.843,.992),cloud,smoothstep(.0,.31,e));
  sky*=mix(vec3(.9,.96,1.),vec3(.56,.79,1.),smoothstep(.11,.74,e)*(1.-smoothstep(.29,.82,cloud.r)));
  // Deepen the clear part to a July afternoon and leave the clouds white.
  float blue=1.-smoothstep(.56,.92,sky.r/max(sky.b,.01));
  sky*=mix(vec3(1.),mix(vec3(.66,.83,.94),vec3(.44,.67,.98),smoothstep(.02,.36,e)),blue);
  sky+=vec3(1.,.84,.62)*(.115*pow(mu,8.)+.38*pow(mu,550.)+3.7*pow(mu,3200.));
  frag=vec4(sky,1.);
})";
// Unbound attributes default to (0,0,0,1). Weighted vertices are sorted
// with their strongest joint first, so static geometry skips all bone reads.
#define STUDENT_SKIN "layout(location=9) in vec4 joints; layout(location=10) in vec4 weights;" \
 "uniform mat4 bones[52]; mat4 skin(){ivec4 j=ivec4(joints);" \
 "return weights.x*bones[j.x]+weights.y*bones[j.y]+weights.z*bones[j.z]+weights.w*bones[j.w];}"
constexpr auto SHADOW_V=R"(#version 300 es
precision highp float;
layout(location=0) in vec3 pos;
layout(location=2) in vec2 UV;
layout(location=4) in mat4 instance;
uniform mat4 vp,model;
)" STUDENT_SKIN R"(
out vec2 uv;
void main(){
  vec4 p=vec4(pos,1.);
  if(weights.x>0.)p=skin()*p;
  uv=UV;gl_Position=vp*model*instance*p;
}
)";
constexpr auto SHADOW_F=R"(#version 300 es
precision highp float;
uniform sampler2D image;
uniform int cutout;
in vec2 uv;
void main(){if(cutout==1 && texture(image,uv,-.7).a<.41)discard;}
)";
constexpr auto LIT_V=R"(#version 300 es
precision highp float;
layout(location=0) in vec3 pos;
layout(location=1) in vec3 norm;
layout(location=2) in vec2 UV;
layout(location=3) in vec4 tint;
layout(location=4) in mat4 instance;
layout(location=8) in vec3 instanceColor;
out vec3 local;
uniform mat4 vp,model;
)" STUDENT_SKIN R"(
out vec3 wpos,wn,albedo;
out vec2 uv;
out float sky;
void main(){
  mat4 m=model*instance;
  if(weights.x>0.)m=m*skin();
  vec4 v=m*vec4(pos,1.);
  mat3 a=mat3(m);
  // Inverse transpose for the orthogonal, non-uniformly scaled instances.
  vec3 s=vec3(dot(a[0],a[0]),dot(a[1],a[1]),dot(a[2],a[2]));
  wn=normalize(a*(norm/max(s,vec3(.000001))));
  local=pos;uv=UV;wpos=v.xyz;albedo=tint.rgb*tint.rgb*instanceColor;sky=tint.a;
  gl_Position=vp*v;
})";
#undef STUDENT_SKIN
constexpr auto LIT_F=R"(#version 300 es
precision highp float;
precision highp sampler2DShadow;
in vec3 wpos,wn,albedo,local;
in vec2 uv;
in float sky;
out vec4 frag;
uniform vec3 eye,base,sun,walker,area;
uniform mat4 light0,light1,light2;
uniform sampler2DShadow region,detail,person;
uniform sampler2D image,turf,normalMap,armMap,groundShade;
uniform highp sampler2D canopy;
uniform int surfaceData;
uniform samplerCube probe;
uniform int kind,mapped,baking;
uniform vec2 texel;
const float pi=3.14159265;
float saturate(float a){return clamp(a,0.,1.);}
float hash(vec2 p){
  vec3 x=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));x+=dot(x,x.yzx+33.33);
  return fract((x.x+x.y)*x.z);
}
float ridgeNoise(vec2 uv){
  vec2 p=floor(uv),t=fract(uv);
  t=t*t*(3.-2.*t);
  return mix(mix(hash(p),hash(p+vec2(1.,0.)),t.x),
             mix(hash(p+vec2(0.,1.)),hash(p+vec2(1.)),t.x),t.y);
}
// Wooded slopes seen from afar: every crown is a dome some seven metres wide around a jittered point,
// sunlit on one side and dark where it meets its neighbours. They melt into their mean before they get
// too small to draw. far is the haze already between here and mountains drawn nearer than they are.
vec3 forest(vec3 p,vec3 n,float far,float d){
  vec2 coord=vec2(p.x+.42*p.z,1.12*p.y+.31*p.z-.12*p.x)/6.8;
  float stand=ridgeNoise(p.xz*.013+3.)*.6+ridgeNoise(p.xz*.041)*.4,crown=.52,tone=.5;
  float fine=1.-smoothstep(.16,.62,max(fwidth(coord.x),fwidth(coord.y)));
  if(fine>0.){
    coord+=.34*vec2(ridgeNoise(coord*2.7),ridgeNoise(coord*2.7+9.))-.17;
    vec2 cell=floor(coord),to=vec2(0.),id=cell;
    float best=9.;
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
      vec2 c=cell+vec2(float(i),float(j)),o=c+.5+.40*vec2(hash(c)*2.-1.,hash(c+17.3)*2.-1.)-coord;
      float r=dot(o,o)*mix(.8,1.35,hash(c+5.1));
      if(r<best){best=r;to=o;id=c;}
    }
    float leafy=ridgeNoise(coord*5.)*.5+ridgeNoise(coord*13.+3.)*.5;
    vec3 dome=normalize(vec3(-to*1.5,sqrt(max(.04,.62-best))));
    float lit=saturate(.38+.62*dot(dome,vec3(-.43,.77,.47))+.95*(leafy-.5));
    crown=mix(crown,lit*(1.-.75*smoothstep(.20,.62,best+.25*(leafy-.5))),fine);
    tone=mix(tone,hash(id+3.),fine);
  }
  vec3 green=mix(vec3(.016,.030,.014),vec3(.205,.275,.092),crown*mix(.72,1.18,tone));
  green*=mix(vec3(.78,.94,.98),vec3(1.12,1.04,.86),smoothstep(.3,.72,stand));
  // Up close the closed canopy breaks into sprays with dark gaps between them.
  float close=1.-smoothstep(24.,110.,d);
  if(close>0.){
    vec3 w=abs(n);
    vec2 st=w.y>.72?p.xz:w.x>w.z?p.zy:p.xy;
    float spray=ridgeNoise(st*1.15)*.42+ridgeNoise(st*3.7+7.)*.36+ridgeNoise(st*9.1)*.22;
    green*=mix(1.,.22+1.75*smoothstep(.33,.74,spray),close);
    if(spray<.40*close)discard;
  }
  float haze=far+(1.-far)*(1.-exp(-d/4600.));
  return mix(green*(.50+.95*max(0.,dot(n,sun))),mix(vec3(.30,.40,.43),vec3(.335,.505,.745),min(1.,far*1.15)),haze);
}
vec3 tone(vec3 x){
  // Preserve chroma and detail in shadowed cloth before rolling off highlights.
  vec3 a=max(vec3(0.),x*.93);
  vec3 mappedColor=a*(1.36*a+.295)/(a*(1.25*a+.71)+.215);
  vec3 t=clamp(mappedColor,0.,1.);
  return t*.986+vec3(.0023,.0025,.0032);
}
vec3 projected(mat4 light,vec3 point){return (light*vec4(point,1.)).xyz*.5+.5;}
bool inView(vec3 p){return all(lessThan(abs(p-.5),vec3(.498)));}
// Orthographic height field captured in the first frame. The finite radii
// give footpaths contact shade at trunks and planter edges without screen halos.
float skylineAO(vec3 p,vec3 n){
  vec3 surface=p+n*.157;
  vec2 cell=vec2(surface.x-area.x,area.y-surface.z)/area.z+.5;
  if(any(greaterThan(abs(cell-.5),vec2(.489))))return 1.;
  vec2 q=vec2(.947,.322);
  float occ=0.;
  for(int k=0;k<8;k++){
    float r=k<4?.35:1.24;
    vec2 d=q*r;
    float h=(.5-texture(canopy,cell+d/area.z).r)*180.-surface.y;
    float weight=saturate(.78*n.y+dot(q,n.xz*vec2(1.,-1.))+.27);
    occ+=weight*smoothstep(r*.13,r*1.47,h)*(1.-.64*smoothstep(2.,10.,h));
    q=mat2(-.7374,.6755,-.6755,-.7374)*q;
  }
  return max(.25,1.-.109*occ);
}
float sunlit(vec3 p,vec3 n,float ndl){
  float angle=1.-ndl;
  vec3 front=p+n*(.023+.044*angle)+sun*.012;
  vec3 p0=projected(light0,front),p1=projected(light1,front);
  float light=1.;
  // The second pass covers a neighbourhood around the walker.
  if(inView(p1)){
    float h=texel.y*1.17;
    light=.25*(texture(detail,p1+vec3(.93*h,.31*h,0.))+
               texture(detail,p1+vec3(-.31*h,.93*h,0.))+
               texture(detail,p1+vec3(-.93*h,-.31*h,0.))+
               texture(detail,p1+vec3(.31*h,-.93*h,0.)));
  }else if(inView(p0)) light=texture(region,p0);
  if(baking==0){
    vec3 b=projected(light2,p+n*.011+sun*.009);
    if(inView(b))light=min(light,texture(person,b));
  }
  return light;
}
// Surface gradients use the supplied material photographs without tangent streams.
vec3 roughNormal(vec3 n,float bump,float amount){
  vec3 a=dFdx(wpos),b=dFdy(wpos);
  vec3 x=cross(b,n),y=cross(n,a);
  float det=dot(a,x);
  vec3 g=(dFdx(bump)*x+dFdy(bump)*y)*sign(det);
  return normalize(n*max(abs(det),.000001)-amount*g);
}
vec3 sampleMicroNormal(vec3 n,vec3 bump,float amount){
  vec3 a=dFdx(wpos),b=dFdy(wpos);
  vec2 ta=dFdx(uv),tb=dFdy(uv);
  vec3 x=cross(b,n),y=cross(n,a);
  vec3 T=x*ta.x+y*tb.x,B=x*ta.y+y*tb.y;
  float invLen=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-16));
  vec3 micro=2.*bump-1.;
  return normalize(n+amount*invLen*(T*micro.x+B*micro.y)*sign(dot(x,a)));
}
vec3 stoneBlocks(vec3 color,vec2 st,vec2 scale,float width,float contrast,out float grout){
  vec2 block=st*scale;
  block.x+=mod(floor(block.y),2.)*.5;
  vec2 edge=abs(fract(block)-.5);
  vec2 aa=min(fwidth(block)*.42,vec2(.105));
  vec2 joint=smoothstep(vec2(.5-width)-aa,vec2(.5-width)+aa,edge);
  grout=max(joint.x,joint.y);
  return color*(.91+.17*hash(floor(block)))*(1.-grout*contrast);
}
// Town around the campus. Footprints are mapped, windows are a pattern: recessed panes in frames,
// some with curtains, under a shaded head. The detail melts away with distance.
vec3 city(vec3 p,vec3 n,vec3 tint,float dist,vec3 view){
  vec2 st=vec2(abs(n.x)>.6?p.z:p.x,p.y),unit=vec2(1.9,3.18),cell=st/unit;
  vec2 q=fract(cell),in_=(q-vec2(.17,.30))*unit,size=vec2(.71,.60)*unit;
  float wall=step(abs(n.y),.72),seed=hash(floor(cell)),near=1.-smoothstep(70.,260.,dist);
  float pane=step(0.,in_.x)*step(in_.x,size.x)*step(0.,in_.y)*step(in_.y,size.y)*wall;
  // Metres to the nearest edge of the pane, and to the bar in its middle.
  float edge=min(min(in_.x,size.x-in_.x),min(in_.y,size.y-in_.y)),bar=abs(in_.x-size.x*.5);
  float frame=pane*near*max(1.-smoothstep(.045,.07,edge),1.-smoothstep(.022,.04,bar));
  float drawn=step(.62,seed)*step(size.y*(.25+.6*hash(floor(cell)+7.)),in_.y);
  vec3 glass=vec3(.123,.19,.24)*(.5+.8*seed);
  glass=mix(glass,vec3(.34,.33,.30),.55*drawn*near)*mix(1.,.45+.55*smoothstep(0.,.34,size.y-in_.y),near);
  glass+=vec3(.16,.23,.31)*pow(1.-abs(dot(n,view)),3.)*near;
  float grime=ridgeNoise(st*vec2(1.7,.23))*.5+ridgeNoise(st*vec2(.31,.9))*.5;
  float slab=(1.-smoothstep(.03,.06,abs(q.y-.04)*unit.y))*wall,sill=step(-.12,in_.y)*step(in_.y,0.)*step(-.06,in_.x)*step(in_.x,size.x+.06)*wall;
  vec3 face=tint*mix(1.,(.86+.24*grime)*(1.-.20*slab)*(1.+.22*sill),near);
  vec3 a=mix(face,glass,pane);
  a=mix(a,tint*.75+vec3(.05),frame);
  a*=.40+1.05*max(0.,dot(sun,n));
  return mix(a,vec3(.36,.52,.72),1.-exp(-dist/2100.));
}
vec3 room(vec3 view,vec3 n){
  vec2 tangent=normalize(n.zx*vec2(1.,-1.));
  vec2 face=vec2(dot(wpos.xz,tangent),wpos.y);
  float pitch=wpos.x < -116.?3.9:(wpos.x < -58.?4.2:3.84);
  float baseline=wpos.z>119.?3.1:wpos.z>52.&&wpos.x> -43.?2.17:0.;
  vec3 size=vec3(5.1,pitch,5.95);
  vec3 p=vec3(fract((face-vec2(.6,baseline))/size.xy),.0001)*size;
  vec3 dir=vec3(-dot(view.xz,tangent),-view.y,max(.025,dot(view,n)));
  vec3 distanceToPlane=(mix(vec3(0.),size,step(vec3(0.),dir))-p)/(dir+vec3(.0001));
  vec3 hit=p+dir*min(min(distanceToPlane.x,distanceToPlane.y),distanceToPlane.z);
  float ceiling=step(size.y-.04,hit.y);
  vec2 cell=fract(hit.xz*vec2(.56,.73));
  float lamp=ceiling*step(.31,cell.x)*step(cell.x,.74)*step(.42,cell.y)*step(cell.y,.61);
  float variation=hash(floor((face-vec2(.6,baseline))/size.xy));
  vec3 wall=mix(vec3(.046,.05,.044),vec3(.084,.077,.061),variation);
  wall*=mix(.4,1.,smoothstep(.8,3.,hit.y));
  float row=step(.9,fract(hit.x*1.64))*step(5.89,hit.z);
  float blind=step(.61,variation)*smoothstep(.58,.62,p.y/pitch+.41*(variation-.7));
  float ribs=sin(face.y*112.)*(1.-smoothstep(.012,.059,fwidth(face.y)));
  vec3 cloth=vec3(.097,.125,.132)*(.91+.18*ribs);
  return mix(wall*(1.-.4*row)*.56+lamp*vec3(.25,.24,.197)*step(.43,variation),cloth,blind);
}
void main(){
  vec3 N=normalize(wn);
  vec3 delta=eye-wpos;
  float d=length(delta);
  vec3 V=delta/max(.01,d);
  if(dot(N,V)<.0)N=-N;
  if(kind==8){
    frag=vec4(forest(wpos,N,base.r,d),1.);return;
  }
  if(kind==15){frag=vec4(city(wpos,N,albedo*base,d,V),1.);return;}
  // Leaves keep a sharper level than filtering asks for. Otherwise a spray melts into one blob.
  vec4 map=mapped==1?texture(image,uv,kind==6?-1.1:0.):vec4(1.);
  vec3 color=albedo*base*map.rgb;
  float rough=.83,amb=1.,metal=.0;
  float bump=dot(color,vec3(.3,.6,.1)),amt=.0;
  if(kind==1){
    // Roadside paving and grass lattice. Fade the grid near the sub-pixel limit.
    vec2 p=uv*2.4,q=p/.188;
    vec2 c=abs(fract(q)-.5);
    float m=max(c.x,c.y);
    float aa=clamp(fwidth(m)*.65,.013,.24);
    float line=smoothstep(.28-aa,.28+aa,m);
    vec3 lawn=texture(turf,p/3.75).rgb*vec3(.72,1.25,.61);
    vec3 paver=color*.31+vec3(.289,.27,.226);
    vec2 centre=vec2(-2.,15.6);
    float disk=length(wpos.xz-centre);
    vec2 edge=abs(wpos.xz);
    float rim=step(29.,max(edge.x,edge.y))*(1.-step(32.2,edge.x))*(1.-step(34.1,edge.y));
    // Rectangular slabs, patchy grass cells on approach and the circular
    // apron are separate finishes. Do not continue the lattice up the hill.
    vec2 st=wpos.xz;
    vec2 unit=st.y>125.?vec2(.39,.198):vec2(.62,.42);
    vec2 grid=st/unit;
    vec2 cut=abs(fract(grid+.5)-.5)*unit;
    vec2 filterSize=clamp(fwidth(st)*.45,vec2(.0007),vec2(.055));
    vec2 lines=1.-smoothstep(vec2(.0045)-filterSize,vec2(.0045)+filterSize,cut);
    float seam=max(lines.x,lines.y);
    float slab=hash(floor(grid));
    vec3 floorColor=mix(vec3(.301,.291,.278),vec3(.469,.448,.422),slab);
    floorColor*=.722+.212*ridgeNoise(st*1.91)+.265*ridgeNoise(st*53.)+.19*ridgeNoise(st*.53);
    floorColor=mix(floorColor,vec3(.426,.407,.388),1.-smoothstep(5.89,6.46,disk));
    floorColor*=1.-.39*seam;
    // Grass blocks around the circular beds. Keep the diagonal stone
    // walks intact: quantizing a diagonal boundary creates a sawtooth.
    float dist=min(disk,length(st+vec2(2.,16.)));
    float border=step(7.18,dist)*(1.-step(9.45,dist))*step(6.21,abs(st.x+2.));
    float lattice=max(rim,border);
    float live=smoothstep(.28,.67,ridgeNoise(st*.82));
    float grassFill=mix(.33,.99,live);
    vec3 infill=mix(vec3(.178,.148,.089),lawn,grassFill);
    float block=(1.-line)*(.75+.25*hash(floor(q)));
    float cutoff=smoothstep(.28,.83,max(fwidth(q.x),fwidth(q.y)));
    block=mix(block,.274,cutoff);
    color=mix(floorColor,mix(infill,paver,block),lattice);
    bump=mix(.105*slab-.29*seam,bump*.75+.37*block,lattice);
    amt=.019;rough=.74;
  }else if(kind==2){
    vec2 st=abs(N.x)>.67?wpos.zy:wpos.xy;
    float joint;
    float scale=wpos.z>54.&&abs(wpos.x-.38)<5.?.212:.265;
    vec3 rock=stoneBlocks(color*.82+vec3(.057,.055,.053),st,vec2(1.82,1./scale),.019,.33,joint);
    float relief=ridgeNoise(st*vec2(14.,33.));
    float wash=ridgeNoise(st*vec2(2.87,.286));
    color=rock*(.72+.17*wash+.296*relief);
    bump+=.19*relief-.27*joint;amt=.022;rough=.81;
  }else if(kind==3){
    amt=.026;rough=.93;
    float wash=ridgeNoise(wpos.xz*.62);
    float soil=ridgeNoise(wpos.xz*vec2(2.19,1.38));
    float blade=ridgeNoise(wpos.xz*vec2(87.,48.));
    color*=vec3(.91,1.,.82)*(.46+.44*wash+.18*soil+.48*blade);
    float humus=smoothstep(.49,.81,.54*soil+.46*wash);
    if(wpos.z>42.&&wpos.z<55.)color=mix(color,vec3(.149,.086,.047),humus*.92);
  }else if(kind==27){
    if(d>13.)discard;
    if(N.y<0.)N=-N;
    color*=.7+.62*ridgeNoise(wpos.xz*.65);
    rough=.94;
  }else if(kind==4){
    float age=ridgeNoise(wpos.xz*.353)*.52+ridgeNoise(wpos.xz*1.19)*.48;
    // Worn grey asphalt: keep the grain of the photograph but soften its cracks.
    color=mix(vec3(.128,.126,.122),color,.52)*(.80+.40*age)*(1.-.10*smoothstep(.55,.62,ridgeNoise(wpos.xz*.11+7.)));
    amt=.016;rough=.819;
  }else if(kind==5){
    // Glass colour and Venetian blind variation by pane.
    vec2 pane=abs(N.x)>.6?wpos.zy:wpos.xy;
    float blind=hash(floor(pane*vec2(.83,.27)));
    float slat=.5+.5*sin(70.*pane.y);
    color=color*.27+vec3(.009,.013,.017)*(.59+blind+slat*.08);
    // Blue-green coated glass reflects less of the sun than the dark bronze glazing.
    if(base.g>1.34*base.r || base.g>.17){
      color+=vec3(.007,.032,.024)*(.31+blind);
      metal=.46;rough=.23;
    }else{metal=.76;rough=.18;}
  }else if(kind==6){
    if(map.a<.35)discard;
    // Leaves right in front of the lens dissolve instead of filling the screen.
    if(d<2.2&&hash(gl_FragCoord.xy)>smoothstep(.7,2.2,d))discard;
    // A rounded branch normal helps neighbouring cutouts read as one crown.
    vec2 radial=uv*2.-1.;
    vec3 bent=vec3(radial.x*.13,.36+radial.y*.24,radial.x*-.22);
    N=normalize(bent+wn*.80);
    color*=(.86+.20*radial.y+.22*dot(radial,radial))*(.32+.68*sky);rough=.95;
  }else if(kind==28){
    // Shaded inner leaves of a crown. The picture is laid on from the nearest side, so it never stretches,
    // and the dark between its leaves is open. Towards the outline more of it opens up.
    vec3 w=abs(N);
    vec3 leaf=texture(image,(w.y>max(w.x,w.z)?wpos.xz:w.x>w.z?wpos.zy:wpos.xy)*.62).rgb;
    float near=1.-smoothstep(26.,80.,d),rim=1.-abs(dot(normalize(wn),V));
    if(dot(leaf,vec3(.3,.6,.1))<mix(.045,.150,smoothstep(.25,.85,rim))*near)discard;
    // It gives way before it can fill the lens.
    if(d<4.5&&hash(gl_FragCoord.xy+17.)>smoothstep(2.2,4.5,d))discard;
    color=albedo*base*leaf;rough=.95;
  }else if(kind==7){
    color+=vec3(.028,.022,.019);amt=.016;rough=.93;
  }else if(kind==9){
    amt=.004;rough=.59;
  }else if(kind==10){
    amt=.001;rough=.39;metal=.36;
  }else if(kind==11){
    // A denser lime-grey stone pattern on the library and food hall facades.
    float joint;
    color=stoneBlocks(color,uv,vec2(4.,7.),.018,.15,joint);
    bump-=joint*.24;amt=.021;rough=.65;
  }else if(kind==12){
    color*=.77+.28*hash(floor(uv*vec2(7.,14.)));
    rough=.93;amt=.012;
  }else if(kind==13){
    if(map.a<.45)discard;
    frag=vec4(color,1.);return;
  }else if(kind==14){
    if(map.a<.35)discard;
    float h=hash(floor((local.xy+local.z*vec2(.37,-.43))*438.));
    float crease=sin(local.y*89.+13.*sin(local.x*9.+local.z*6.));
    color*=.934+.131*h+.041*crease;
    rough=.89;
  }else if(kind==17){
    // Irregular patina on cast bronze and fine mineral grain on white stone.
    float mineral=hash(floor((wpos.xy+wpos.z*vec2(.39,-.74))*213.));
    float aged=sin(wpos.y*23.+3.3*sin(wpos.x*6.3)+sin(wpos.z*14.));
    if(base.r<.23){
      color*=.98+.23*mineral+.068*aged;
      metal=.48;rough=.494;
    }else{
      color*=.90+.16*mineral+.023*aged;rough=.715;
    }
  }else if(kind==18||kind==19){
    // Stable world-space formwork courses, unbroken over the concrete gallery.
    bool concrete=kind==19;
    vec2 st=abs(N.y)>.7?wpos.xz:(abs(N.x)>.7?wpos.zy:wpos.xy);
    vec2 unitSize=concrete?vec2(1.8,.9):vec2(1.46,.79);
    vec2 grid=st/unitSize;
    vec2 dist=abs(fract(grid+.5)-.5)*unitSize;
    vec2 aa=clamp(.5*fwidth(st),vec2(.001),vec2(.094));
    vec2 line=1.-smoothstep(vec2(.006)-aa,vec2(.006)+aa,dist);
    float joint=max(line.x,line.y);
    float tile=hash(floor(grid));
    float grit=ridgeNoise(st*41.);
    float stain=ridgeNoise(st*vec2(6.,.83));
    float wear=(1.-smoothstep(0.,.18,dist.y))*stain;
    if(concrete){
      vec2 hole=(fract(st/vec2(.90,.45))-.5)*vec2(.90,.45);
      float tie=1.-smoothstep(.021-aa.x,.021+aa.x,length(hole));
      float pores=smoothstep(.88,.97,grit);
      color*=(.84+.09*tile+.14*grit+.12*stain-.13*wear-.24*pores)
              *(1.-.17*joint-.59*tie*(1.-smoothstep(11.,35.,d)));
      rough=.86;bump=grit*.11-.26*joint-.76*tie-.08*pores;amt=.012;
    }else{
      color*=(.945+.054*tile+.05*grit-.08*wear)*(1.-.34*joint);
      rough=.51;bump=.034*grit-.31*joint;amt=.009;
    }
  }else if(kind==20||kind==21){
    float u=abs(N.x)>.6?wpos.z:wpos.x;
    float flute=kind==20?sin(88.*u)*(1.-smoothstep(.01,.079,fwidth(u))):0.;
    float tint=hash(vec2(floor(u/.283),0.));
    color*=.94+.10*tint+.114*flute+.048*sin(4.16*u+wpos.y*.41);
    rough=.27;metal=.16;
  }else if(kind==22){
    vec2 st=abs(N.y)>.7?wpos.xz:(abs(N.x)>.7?wpos.zy:wpos.xy);
    float seam=abs(fract(st.x/.148+.5)-.5);
    float grain=ridgeNoise(st*vec2(74.,3.7));
    color*=(.73+.29*grain+.21*hash(vec2(floor(st.x/.148),0.)))
           *(.68+.32*smoothstep(.0,.052,seam));
    rough=.68;amt=.004;bump=grain*.12+min(.06,seam);
  }else if(kind==23){
    float joint;
    color=stoneBlocks(color,wpos.xz,vec2(1.31,2.53),.012,.32,joint);
    float grain=ridgeNoise(wpos.xz*37.);
    color*=.89+.15*grain+.067*ridgeNoise(wpos.xz*1.27);
    bump=grain*.11-joint*.45;rough=.72;amt=.013;
  }else if(kind==29){
    // Rosy and pale grey squares of a metre, nine tiles each. Far away they melt into their mean.
    vec2 cell=floor(wpos.xz),st=fract(wpos.xz*3.);
    float grain=ridgeNoise(wpos.xz*31.),fine=1.-smoothstep(.25,.9,max(fwidth(wpos.x),fwidth(wpos.z)));
    float pale=mix(.5,mod(cell.x+cell.y,2.),fine);
    vec2 edge=min(st,1.-st)/3.;
    float joint=(1.-smoothstep(.002,.007,min(edge.x,edge.y)))*(1.-smoothstep(6.,24.,d));
    vec3 rosy=base*(.86+.20*hash(floor(wpos.xz*3.)));
    color=mix(rosy,vec3(.55,.53,.50)*(.92+.11*hash(floor(wpos.xz*3.)+9.)),pale)*(.90+.16*grain)*(1.-.35*joint);
    bump=grain*.08-joint*.3;amt=.007;rough=.78;
  }else if(kind==30){
    // Thin split stones in uneven courses, some of them rusty.
    vec2 st=abs(N.x)>.7?wpos.zy:wpos.xy;
    float row=floor(st.y/.052),u=st.x/.46+hash(vec2(row,3.))*7.;
    vec2 cell=vec2(floor(u),row),in_=vec2(fract(u)*.46,fract(st.y/.052)*.052);
    float tone=hash(cell),rust=step(.70,hash(cell+5.3)),grain=ridgeNoise(st*vec2(17.,53.));
    float gap=1.-smoothstep(.002,.008,min(min(in_.y,.052-in_.y),min(in_.x,.46-in_.x)));
    float fine=1.-smoothstep(9.,34.,d);
    color*=mix(1.,.62+.72*tone,.35+.65*fine)*mix(vec3(1.),vec3(1.22,.98,.70),rust*(.4+.6*fine))*(.86+.24*grain)*(1.-.62*gap*fine);
    bump=(tone*.5-gap)*fine+grain*.1;amt=.012;rough=.88;
  }else if(kind==31){
    // Natural boulder: slanting layers, rusty patches and chipped edges.
    vec2 st=vec2(wpos.x*.72+wpos.z*.69,wpos.y+.16*(wpos.x-wpos.z));
    float bed=ridgeNoise(st*vec2(.9,7.)),fine=ridgeNoise(st*vec2(5.,31.)),blot=ridgeNoise(st*1.3+11.);
    color*=(.66+.40*bed+.22*fine)*mix(vec3(1.),vec3(1.20,.98,.72),smoothstep(.48,.72,blot));
    bump=bed*.7+fine*.35;amt=.05;rough=.9;
  }else if(kind==33){
    // River stones in mortar. The nearest of the scattered middles gives every stone its outline and its tone.
    vec2 run=normalize(vec2(-wn.z,wn.x)+1e-5),st=vec2(dot(wpos.xz,run),wpos.y)*vec2(3.3,3.9),cell=floor(st),who=cell;
    float a=9.,b=9.;
    for(int i=0;i<9;i++){
      vec2 c=cell+vec2(float(i%3)-1.,float(i/3)-1.),q=c+.5+(vec2(hash(c),hash(c+7.7))-.5)*.74-st;
      float r=dot(q,q);
      if(r<a){b=a;a=r;who=c;}else if(r<b)b=r;
    }
    float edge=smoothstep(.03,.20,sqrt(b)-sqrt(a)),grain=ridgeNoise(st*8.),fine=1.-smoothstep(16.,60.,d);
    vec3 stone=color*(.70+.72*hash(who+3.1))*mix(vec3(1.16,1.,.80),vec3(.86,.95,1.06),hash(who+9.))*(.84+.28*grain);
    color=mix(color*.90,mix(color*.44,stone,edge),.25+.75*fine);
    bump=(edge*(1.-sqrt(a))*.9+grain*.08)*fine;amt=.035;rough=.88;
  }else if(kind==24||kind==26){
    bool upright=abs(N.y)<.7;
    vec2 st=upright?(abs(N.x)>.7?wpos.zy:wpos.xy):wpos.xz;
    float fleck=ridgeNoise(st*74.);
    float wear=ridgeNoise(st*3.21)*.5+.29*ridgeNoise(st*11.)+.21*fleck;
    // Rubber and sand wear evenly instead of flaking like paint.
    float chip=kind==24&&base.r>.28?0.:smoothstep(.57,.737,wear);
    vec3 paint=color*(.89+.23*fleck);
    color=mix(paint,vec3(.186,.165,.154),chip*(upright?.16:.82));
    bump=.26*fleck-.31*chip;amt=.011;rough=.87;
  }else if(kind==32){
    // Lacquer and dark car windows: a soft sheen, not a mirror.
    rough=.33;metal=.10;
  }else if(kind==25){
    rough=.238;metal=.416;
  }else if(kind==16){
    vec2 st=abs(N.x)>.7?wpos.zy:wpos.xy;
    float joint;
    color=stoneBlocks(color,st,vec2(1.34,1.282),.0085,.37,joint);
    color*=.947+.092*hash(floor(st*386.));
    rough=.646;
  }
  float fade=1.-smoothstep(11.,48.,d);
  if((surfaceData&1)==1 && baking==0){
    vec3 detailNormal=texture(normalMap,uv).rgb;
    float weight=kind==2?1.62:(kind==3?.52:kind==1?.115:.71);
    N=sampleMicroNormal(N,detailNormal,weight*fade);
    if(kind==1||kind==2)N=roughNormal(N,bump,amt*fade);
  }else if(amt>0.)N=roughNormal(N,bump,amt*fade);
  if((surfaceData&2)==2&&kind!=1){
    vec3 orm=texture(armMap,uv).rgb;
    rough=mix(rough,orm.g,.73);
    amb=mix(1.,orm.r,.74);
    color*=.52+.48*orm.r;
  }
  vec3 H=normalize(V+sun);
  float NoL=saturate(dot(N,sun)),NoV=saturate(dot(N,V)),NoH=saturate(dot(N,H)),VoH=saturate(dot(V,H));
  float sh=sunlit(wpos,N,NoL);
  vec3 f0=mix(vec3(.033),color,metal);
  vec3 F=f0+(1.-f0)*pow(1.-VoH,5.);
  float a=rough*rough,a2=a*a,t=NoH*NoH*(a2-1.)+1.;
  float D=a2/(pi*t*t+.00001);
  float k=(rough+1.)*(rough+1.)*.125;
  float G=.25/max(.002,(NoL*(1.-k)+k)*(NoV*(1.-k)+k));
  vec3 energy=F*G*D;
  vec3 direct=(color*(1.-metal)*(1.-F)/pi+energy)*vec3(4.10,3.80,3.30)*NoL*sh;
  if(baking==0&&d<58.&&kind!=6&&kind!=14&&kind!=5){
    float ao=skylineAO(wpos,N);
    amb*=mix(ao,1.,smoothstep(31.,58.,d));
    direct*=mix(.65,1.,ao);
  }
  // Blue skylight from above, warm light returned by sunlit paving from below.
  float hemi=.5+.5*N.y;
  vec3 indirect=mix(vec3(.375,.317,.247),vec3(.331,.437,.585),hemi);
  indirect*=mix(.80,1.03,sh);
  amb*=.20+.80*pow(sky,.82);
  vec3 result=direct*mix(.80,1.,smoothstep(0.,.32,sky))+color*indirect*amb;
  if(kind==6){
    float through=pow(saturate(dot(-V,sun)),2.);
    result+=color*vec3(.79,.845,.39)*(.23+through)*(.62+.38*sh);
  }
  if(kind==14)result+=color*.123*pow(1.-NoV,3.);
  if(kind==5 && baking==0){
    if(abs(N.y)<.14)result+=room(V,N)*.61*(1.-smoothstep(23.,58.,d));
    vec3 r=reflect(-V,N);
    vec2 face=abs(N.x)>.7?wpos.zy:wpos.xy;
    float paneOffset=hash(floor(face/vec2(1.32,1.66)))-.5;
    r.y+=.0067*sin(wpos.y*2.)+.0048*sin((wpos.x+wpos.z)*2.8)+.021*paneOffset;
    vec3 skyline=textureLod(probe,r,.135).rgb;
    float fresnel=pow(1.-NoV,3.);
    float coating=base.g>.054?.36:.29;
    if(wpos.z>54.&&wpos.z<60.&&abs(wpos.x)<45.)coating*=.54;
    result+=mix(vec3(dot(skyline,vec3(.3,.6,.1))),skyline,.62)*vec3(.35,.45,.47)*(.88+paneOffset*.27)*(coating+fresnel);
  }else if(kind==25&&baking==0){
    result+=textureLod(probe,reflect(-V,N),1.26).rgb*(.085+.39*pow(1.-NoV,3.));
  }
  if(kind==1||kind==3||kind==4||kind==9||kind==27){
    float coverage=texture(groundShade,(wpos.xz-area.xy)/area.z+.5).r;
    result*=mix(1.,coverage,smoothstep(.48,.85,N.y));
  }
  // Contact softens around the soles as the walker steps off each riser.
  if(baking==0&&kind!=14&&N.y>.67&&d<8.){
    vec3 feet=(wpos-walker)*vec3(1.,1.9,1.);
    float r2=dot(feet,feet);
    result*=1.-.52*exp(-15.*r2)-.18*exp(-2.3*r2);
  }
  float fog=1.-exp(-d*d/(d+240.)*.00042);
  vec3 colorOut=mix(tone(result*1.42),vec3(.42,.62,.88),fog);
  frag=vec4(colorOut,1.);
})";
}
