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
  vec3 c=hdr*vec3(1.88,2.27,2.74);
  vec3 cloud=c/(.92+c)*1.32;
  vec3 sky=mix(vec3(.653,.799,.949),cloud,smoothstep(.0,.22,e));
  sky+=vec3(1.,.84,.62)*(.115*pow(mu,8.)+.38*pow(mu,550.)+3.7*pow(mu,3200.));
  frag=vec4(sky,1.);
})";
constexpr auto SHADOW_V=R"(#version 300 es
precision highp float;
layout(location=0) in vec3 pos;
layout(location=2) in vec2 UV;
layout(location=4) in mat4 instance;
uniform mat4 vp,model;
out vec2 uv;
void main(){uv=UV;gl_Position=vp*model*instance*vec4(pos,1.);}
)";
constexpr auto SHADOW_F=R"(#version 300 es
precision highp float;
uniform sampler2D image;
uniform int cutout;
in vec2 uv;
void main(){if(cutout==1 && texture(image,uv).a<.41)discard;}
)";
constexpr auto LIT_V=R"(#version 300 es
precision highp float;
layout(location=0) in vec3 pos;
layout(location=1) in vec3 norm;
layout(location=2) in vec2 UV;
layout(location=3) in vec3 tint;
layout(location=4) in mat4 instance;
layout(location=8) in vec3 instanceColor;
out vec3 local;
uniform mat4 vp,model;
out vec3 wpos,wn,albedo;
out vec2 uv;
void main(){
  mat4 m=model*instance;
  vec4 v=m*vec4(pos,1.);
  mat3 a=mat3(m);
  // Inverse transpose for the orthogonal, non-uniformly scaled instances.
  vec3 s=vec3(dot(a[0],a[0]),dot(a[1],a[1]),dot(a[2],a[2]));
  wn=normalize(a*(norm/max(s,vec3(.000001))));
  local=pos;uv=UV;wpos=v.xyz;albedo=tint*instanceColor;
  gl_Position=vp*v;
})";
constexpr auto LIT_F=R"(#version 300 es
precision highp float;
precision highp sampler2DShadow;
in vec3 wpos,wn,albedo,local;
in vec2 uv;
out vec4 frag;
uniform vec3 eye,base,sun,walker;
uniform mat4 light0,light1,light2;
uniform sampler2DShadow region,detail,person;
uniform sampler2D image,turf,normalMap,armMap;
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
vec3 forest(vec3 p,vec3 bark,float d){
  vec2 coord=vec2(dot(p.xz,vec2(.82,.57))+.31*p.y,p.y);
  float g=ridgeNoise(coord*.074)*.52+ridgeNoise(coord*.16)*.28+
          ridgeNoise(coord*.57)*.13+ridgeNoise(coord*1.21)*.07;
  float canopy=ridgeNoise(coord*vec2(2.,1.3));
  vec3 green=mix(vec3(.027,.076,.058),vec3(.163,.236,.111),smoothstep(.2,.86,g));
  vec3 local=mix(green,bark,.3)*(.62+.81*canopy);
  float haze=.30+.62*smoothstep(86.,390.,d)+.067*(1.-smoothstep(-5.,27.,p.y));
  return mix(local,vec3(.51,.645,.769),haze);
}
vec3 tone(vec3 x){
  // Preserve chroma and detail in shadowed cloth before rolling off highlights.
  vec3 a=max(vec3(0.),x*.89);
  vec3 mappedColor=a*(1.36*a+.295)/(a*(1.25*a+.71)+.215);
  vec3 t=clamp(mappedColor,0.,1.);
  return t*.99+vec3(.0032,.0036,.0045);
}
vec3 projected(mat4 light,vec3 point){return (light*vec4(point,1.)).xyz*.5+.5;}
bool inView(vec3 p){return all(lessThan(abs(p-.5),vec3(.498)));}
// Orthographic height field captured in the first frame. The finite radii
// give footpaths contact shade at trunks and planter edges without screen halos.
float skylineAO(vec3 p,vec3 n){
  vec3 surface=p+n*.157;
  vec2 cell=vec2(surface.x+54.,61.-surface.z)/262.+.5;
  if(any(greaterThan(abs(cell-.5),vec2(.489))))return 1.;
  vec2 q=vec2(.947,.322);
  float occ=0.;
  for(int k=0;k<8;k++){
    float r=k<4?.35:1.24;
    vec2 d=q*r;
    float h=(.5-texture(canopy,cell+d/262.).r)*180.-surface.y;
    float weight=saturate(.78*n.y+dot(q,n.xz*vec2(1.,-1.))+.27);
    occ+=weight*smoothstep(r*.13,r*1.47,h)*(1.-.64*smoothstep(2.,10.,h));
    q=mat2(-.7374,.6755,-.6755,-.7374)*q;
  }
  return 1.-.079*occ;
}
float sunlit(vec3 p,vec3 n,float ndl){
  float angle=1.-ndl;
  vec3 front=p+n*(.023+.044*angle)+sun*.012;
  vec3 p0=projected(light0,front),p1=projected(light1,front);
  float light=1.;
  // The second pass covers a neighbourhood around the walker.
  if(inView(p1)){
    float h=texel.y;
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
// The far city is an original atmospheric backdrop, not survey data.
vec3 city(vec3 p,vec3 n,vec3 tint,float dist){
  vec2 cell=vec2(abs(n.x)>.6?p.z:p.x,p.y)/vec2(1.9,3.18);
  vec2 q=fract(cell);
  float pane=step(.17,q.x)*step(q.x,.88)*step(.3,q.y)*step(q.y,.9);
  float seed=hash(floor(cell));
  vec3 a=mix(tint,vec3(.123,.19,.24)*(.5+.8*seed),pane*step(abs(n.y),.72));
  a*=.45+.69*max(0.,dot(sun,n));
  return mix(a,vec3(.667,.779,.911),.23+.72*smoothstep(48.,303.,dist));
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
  return wall*(1.-.4*row)+lamp*vec3(.47,.45,.38)*step(.3,variation);
}
void main(){
  vec3 N=normalize(wn);
  vec3 delta=eye-wpos;
  float d=length(delta);
  vec3 V=delta/max(.01,d);
  if(dot(N,V)<.0)N=-N;
  if(kind==8){
    frag=vec4(forest(wpos,albedo,d),1.);return;
  }
  if(kind==15){frag=vec4(city(wpos,N,albedo*base,d),1.);return;}
  vec4 map=mapped==1?texture(image,uv):vec4(1.);
  vec3 color=albedo*base*map.rgb;
  float rough=.83,amb=1.,metal=.0;
  float bump=dot(color,vec3(.3,.6,.1)),amt=.0;
  if(kind==1){
    // Roadside paving and grass lattice. Fade the grid near the sub-pixel limit.
    vec2 p=uv*2.4,q=p/.235;
    vec2 c=abs(fract(q)-.5);
    float m=max(c.x,c.y);
    float aa=clamp(fwidth(m)*.65,.013,.24);
    float gap=1.-smoothstep(.258-aa,.282+aa,m);
    float line=smoothstep(.475-aa,.475+aa,m);
    vec3 lawn=texture(turf,p/4.4).rgb*vec3(.8,1.4,.74);
    vec3 paver=color*.43+vec3(.17,.178,.17);
    float rim=smoothstep(18.,21.,max(abs(wpos.x),abs(wpos.z)))*(1.-step(34.,abs(wpos.x)))*(1.-step(35.,abs(wpos.z)));
    color=mix(color*.8+vec3(.059),mix(paver*(1.-.36*line),lawn,gap),rim);
    bump=bump*.94-.47*gap*rim;amt=.018;rough=.74;
  }else if(kind==2){
    color=color*.79+vec3(.071,.069,.062);
    amt=.008;rough=.77;
  }else if(kind==3){
    amt=.026;rough=.93;
    color*=mix(.75,1.12,texture(image,uv*.28).g);
  }else if(kind==4){
    color=color*.88+.021;amt=.021;rough=.89;
  }else if(kind==5){
    // Glass colour and Venetian blind variation by pane.
    vec2 pane=abs(N.x)>.6?wpos.zy:wpos.xy;
    float blind=hash(floor(pane*vec2(.83,.27)));
    float slat=.5+.5*sin(70.*pane.y);
    color=color*.54+vec3(.021,.029,.037)*(1.+blind+slat*.17);
    // Blue-green coated glass reflects less of the sun than the dark bronze glazing.
    if(base.g>1.34*base.r || base.g>.17){
      color+=vec3(.012,.064,.058)*(.27+blind);
      metal=.46;rough=.23;
    }else{metal=.76;rough=.18;}
  }else if(kind==6){
    if(map.a<.35)discard;
    // A rounded branch normal helps neighbouring cutouts read as one crown.
    vec2 radial=uv*2.-1.;
    vec3 bent=mix(vec3(0.,.89,0.),N,.39);
    N=normalize(bent+vec3(radial.x*.29,radial.y*.26,-radial.x*.34));
    color=mix(vec3(dot(color,vec3(.28,.57,.15))),color,.81);
    color*=.89+.13*radial.y+.22*dot(radial,radial);rough=.98;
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
  }else if(kind==16){
    vec2 st=abs(N.x)>.7?wpos.zy:wpos.xy;
    float joint;
    color=stoneBlocks(color,st,vec2(1.52,1.35),.012,.23,joint);
    color*=.947+.092*hash(floor(st*386.));
    rough=.646;
  }
  float fade=1.-smoothstep(11.,48.,d);
  if((surfaceData&1)==1 && baking==0){
    vec3 detailNormal=texture(normalMap,uv).rgb;
    float weight=kind==2?1.33:(kind==3?.5:.73);
    N=sampleMicroNormal(N,detailNormal,weight*fade);
  }else if(amt>0.)N=roughNormal(N,bump,amt*fade);
  if((surfaceData&2)==2){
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
  vec3 direct=(color*(1.-metal)*(1.-F)/pi+energy)*vec3(2.85,2.69,2.39)*NoL*sh;
  if(baking==0&&d<58.&&kind!=6&&kind!=14&&kind!=5){
    float ao=skylineAO(wpos,N);
    amb*=mix(ao,1.,smoothstep(31.,58.,d));
    direct*=mix(.65,1.,ao);
  }
  float hemi=.5+.5*N.y;
  vec3 indirect=mix(vec3(.265,.211,.163),vec3(.39,.51,.685),hemi);
  indirect*=mix(.82,1.05,sh);
  vec3 result=direct+color*indirect*amb;
  if(kind==6){
    result+=color*vec3(.36,.46,.17)*pow(saturate(dot(-V,sun)),2.)*(.3+.7*sh);
  }
  if(kind==14)result+=color*.123*pow(1.-NoV,3.);
  if(kind==5 && baking==0){
    if(abs(N.y)<.14)result+=room(V,N)*.42*(1.-smoothstep(20.,50.,d));
    vec3 r=reflect(-V,N);
    r.y+=.0027*sin(wpos.y*2.)+.0033*sin((wpos.x+wpos.z)*2.8);
    vec3 skyline=textureLod(probe,r,.42).rgb;
    float fresnel=pow(1.-NoV,3.);
    result+=skyline*skyline*vec3(.38,.49,.59)*(.61+fresnel);
  }
  // Contact softens around the soles as the walker steps off each riser.
  if(baking==0&&kind!=14&&N.y>.67&&d<8.){
    vec3 feet=(wpos-walker)*vec3(1.,1.9,1.);
    float r2=dot(feet,feet);
    result*=1.-.52*exp(-15.*r2)-.18*exp(-2.3*r2);
  }
  float fog=1.-exp(-.000014*d*d);
  vec3 colorOut=mix(tone(result*1.07),vec3(.677,.783,.92),fog);
  frag=vec4(colorOut,1.);
})";
}
