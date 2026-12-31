#pragma once
// The OSM footprints retain their native rotations and the irregular rear edges.
// Paths are walkable estimates. The same deck list drives the GLB and navigation.
#include <functional>
#include <utility>
namespace south {
vector<Ring> survey;
struct Deck{float l,r,a,b,y0,y1; int axis,steps; string material;};
vector<Deck> decks;
vector<array<float,4>> obstacles,parkedCars;
void load(){
  ifstream in("public/assets/paths.tsv");
  string line;
  while(getline(in,line)){
    if(line.empty()||line[0]=='#')continue;
    string id,k,n,date;istringstream row(line);
    for(auto ptr:{&id,&k,&n,&date})getline(row,*ptr,'\t');
    survey.push_back({k,n,{}});
    float x,z;
    while(row>>x>>z)survey.back().p.push_back({x,0,z});
  }
  if(survey.size()!=29)throw runtime_error("Missing campus paths");
}
template<class List,class Output>
void arrayJSON(ostream& out,const List& list,Output write){
  out<<"[";int i=0;for(const auto& v:list){if(i++)out<<",";write(v);}out<<"]";
}
struct Wall {
  P a,b;
  float l,dx,dz;
  int side;
  Wall(P a,P b,int side=1):a(a),b(b),l(len(sub(a,b))),dx((b.x-a.x)/l),dz((b.z-a.z)/l),side(side){}
  P at(float s,float y,float h)const{return {a.x+s*dx+h*dz*side,y,a.z+s*dz-h*dx*side};}
  void plane(const string& k,float start,float end,float bottom,float top,float dist)const{
    face(k,at(start,bottom,dist),at(end,bottom,dist),at(end,top,dist),at(start,top,dist));
  }
  void bar(const string& k,float start,float end,float bottom,float top,float inner,float outer)const{
    P a=at(start,bottom,inner),b=at(end,bottom,inner),c=at(end,bottom,outer),d=at(start,bottom,outer);
    P e=at(start,top,inner),f=at(end,top,inner),g=at(end,top,outer),h=at(start,top,outer);
    face(k,d,c,g,h);face(k,a,e,f,b);
    face(k,h,g,f,e);face(k,a,b,c,d);
    face(k,a,d,h,e);face(k,b,f,g,c);
  }
};
void rail(P a,P b,int mode=0,bool barrier=true);
#include "north-road.hpp"
void save(){
  ofstream out("src/areas.json");
  out<<fixed<<setprecision(4)<<"{\"outlines\":";
  arrayJSON(out,survey,[&](const Ring& ring){
    out<<"{\"name\":"<<quoted(ring.name)<<",\"kind\":"<<quoted(ring.kind)<<",\"pts\":";
    arrayJSON(out,ring.p,[&](P p){out<<"["<<p.x<<","<<p.z<<"]";});out<<"}";
  });
  out<<",\"decks\":";
  arrayJSON(out,decks,[&](const Deck& d){
    out<<"["<<d.l<<","<<d.r<<","<<d.a<<","<<d.b<<","<<d.y0<<","<<d.y1<<","<<d.axis<<","<<d.steps<<","<<quoted(d.material)<<"]";
  });
  out<<",\"obstacles\":";
  auto bounds=[&](const auto& o){arrayJSON(out,o,[&](float x){out<<x;});};
  arrayJSON(out,obstacles,bounds);
  out<<",\"parkedCars\":";
  arrayJSON(out,parkedCars,bounds);
  north::save(out);
  out<<"}\n";
}
void cap(vector<P> poly,float height,const string& k){
  float total=0;
  for(size_t j=0;j<poly.size();j++){
    total+=area({0,0,0},poly[j],poly[(j+1)%poly.size()]);poly[j].y=height;
  }
  if(total<0)reverse(poly.begin(),poly.end());
  while(poly.size()>=3){
    size_t n=poly.size();
    for(size_t i=0;i<n;++i){
      const auto j=(i+1)%n,k2=(i+2)%n;
      auto a=poly[i],b=poly[j],c=poly[k2];
      if(area(a,b,c)<=1.e-6)continue;
      bool ok=true;
      for(size_t q=0;q<n;q++){
        P p=poly[q];
        if(q!=i&&q!=j&&q!=k2&&area(a,b,p)>=0&&area(b,c,p)>=0&&area(c,a,p)>=0)ok=false;
      }
      if(ok){tri(k,a,b,c);poly.erase(poly.begin()+j);break;}
    }
    if(n==poly.size())throw runtime_error("Cannot triangulate roof");
  }
}
float rise(float z){
  if(z<43)return 0;
  if(z<82)return -(z-43)/39.f;
  if(z<92)return -1+(z-82)*.10f;
  if(z<111.65f)return 0;
  if(z<128)return (z-111.65f)*(3.1f/16.35f);
  return 3.1f;
}
void deck(float l,float r,float a,float b,float y0,float y1,const string& mat="path",int axis=0,int steps=0){
  decks.push_back({l,r,a,b,y0,y1,axis,steps,mat});
  auto lerp=[](float a,float b,float t){return a+(b-a)*t;};
  auto corner=[&](float f,float s,float y)->P{
    return axis==0 ? P{lerp(l,r,s),y,lerp(a,b,f)}:P{lerp(l,r,f),y,lerp(a,b,s)};
  };
  int count=max(steps,1);
  for(int i=0;i<count;i++){
    float t=i/float(count),u=(i+1)/float(count);
    float y=lerp(y0,y1,t),h=lerp(y0,y1,u);
    const float hi=steps?max(y,h):h;
    const float lo=steps?hi:y;
    P A=corner(t,0,lo),B=corner(u,0,hi),C=corner(u,1,hi),D=corner(t,1,lo);
    face(mat,A,B,C,D);
    if(steps){
      float f=y<h?t:u;
      face("sill",corner(f,0,min(y,h)),corner(f,1,min(y,h)),corner(f,1,hi),corner(f,0,hi));
      if(mat=="pale"){
        float out=f+(y<h?-1:1)*.018f/(axis==0?b-a:r-l);
        face("slate",corner(out,0,hi-.041),corner(out,1,hi-.041),corner(out,1,hi-.017),corner(out,0,hi-.017));
        face("trim",corner(out,0,hi-.017),corner(out,1,hi-.017),corner(f,1,hi),corner(f,0,hi));
      }
      float edge=f+(y<h?1:-1)*.039f/(axis==0?b-a:r-l);
      face("trim",corner(f,0,hi+.007f),corner(f,1,hi+.007f),corner(edge,1,hi+.007f),corner(edge,0,hi+.007f));
    }
    for(float s:{0.f,1.f})face("base",corner(t,s,lo),corner(u,s,hi),corner(u,s,hi-.6f),corner(t,s,lo-.6f));
  }
  for(float f:{0.f,1.f}){
    float top=f==0?y0:y1;
    face("base",corner(f,0,top),corner(f,1,top),corner(f,1,top-.6f),corner(f,0,top-.6f));
  }
}
// Balusters follow the walking surface even across a change in grade.
void rail(P a,P b,int mode,bool barrier){
  Wall w({a.x,0,a.z},{b.x,0,b.z});
  float h=mode==1?.86f:1.09f;
  int count=max(1,int(ceil(w.l/1.48f)));
  for(int i=0;i<=count;i++){
    float t=i/float(count),y=a.y+t*(b.y-a.y);
    P p=w.at(w.l*t,y,0);
    box(mode==1?"inox":"metal",p.x,p.y-.14,p.z,.063,h+.16,.063);
    box("base",p.x,p.y,p.z,.126,.065,.126);
  }
  for(float offset:{.3f,.57f,h}){
    float s=offset==h?.039f:.021f;
    P A=w.at(0,a.y+offset,-s),B=w.at(w.l,b.y+offset,-s);
    P C=w.at(w.l,b.y+offset,s),D=w.at(0,a.y+offset,s);
    face("aluminum",A,B,C,D);
    for(float d:{s,-s})face(mode==1?"inox":"metal",w.at(0,a.y+offset,d),w.at(w.l,b.y+offset,d),w.at(w.l,b.y+offset-2*s,d),w.at(0,a.y+offset-2*s,d));
  }
  if(barrier)obstacles.push_back({min(a.x,b.x)-.036f,max(a.x,b.x)+.036f,min(a.z,b.z)-.036f,max(a.z,b.z)+.036f});
}
void paths(){
  // Upper plaza and library forecourt.
  deck(-60,-46.6,21.2,35,0,0,"asphalt");
  deck(-60,-49.5,35,41.55,0,0,"asphalt");
  deck(-60,-46.6,41.5,43,0,0,"asphalt");
  deck(-71,-60,29.5,37.8,0,0,"pale");
  deck(-71,-70.24,25.3,29.5,0,0,"path");
  // From the library forecourt down to the terrace beside engineering.
  constexpr float lower=-2.4f;
  deck(-74,-71,25.3,37.8,-1.2,0,"pale",1,8);
  deck(-75.5,-74,25.3,37.8,-1.2,-1.2,"pale");
  deck(-78.5,-75.5,25.3,37.8,lower,-1.2,"pale",1,8);
  for(float z:{25.57f,29.62f,37.68f}){
    rail({-71,0,z},{-74,-1.2,z},1);
    rail({-74,-1.2,z},{-75.5,-1.2,z},1);
    rail({-75.5,-1.2,z},{-78.5,lower,z},1);
  }
  deck(-104,-78.5,25.3,37.8,lower,lower,"pale");
  deck(-124,-104,28.4,37.8,lower,lower,"pale");
  rail({-123.7,lower,28.62},{-104,lower,28.62});
  rail({-104,lower,28.62},{-104,lower,25.57});
  rail({-104,lower,25.57},{-78.5,lower,25.57});
  // Way 272227727 ends at engineering. There is no junction from this
  // terrace to 272259519. Never interpolate across the gap between them.
  rail({-123.7,lower,37.68},{-78.5,lower,37.68});
  // Way 272259521 is independently accessible from the service drive
  // (270031932 via 272259520). Stop here at the lower end of the stairs.
  deck(-74.6,-74,106.65,111.65,-7.2,-7.2,"pale");
  for(int i=0;i<4;i++){
    float x=-74+5*i,y=-7.2f+i*1.8f;
    deck(x,x+3.85,106.65,111.65,y,y+1.8,"pale",1,11);
    deck(x+3.85,x+5,106.65,111.65,y+1.8,y+1.8,"pale");
    for(float z:{106.82f,111.43f}){
      rail({x,y,z},{x+3.85f,y+1.8f,z},1);
      rail({x+3.85f,y+1.8f,z},{x+5,y+1.8f,z},1);
    }
  }
  // The main service drive, climbing to the dining hall and looping past science.
  vector<float> cuts={43,82,85,92,98,106.65f,108,111.65f,128};
  for(size_t i=1;i<cuts.size();i++){
    float a=cuts[i-1],b=cuts[i],h=rise(a),k=rise(b);
    if(a<85){
      deck(-60.7,-54,a,b,h,k,"pale");
      deck(-54,-46.9,a,b,h,k,"asphalt");
      deck(-46.9,-45.4,a,b,h,k,"red");
      auto stripe=[&](float d,const string& key,float width){
        face(key,{d,h+.013f,a},{d,k+.013f,b},{d+width,k+.013f,b},{d+width,h+.013f,a});
      };
      stripe(-53.65,"trim",.12);stripe(-47.02,"yellow",.115);
      stripe(-54.12,"sill",.14);stripe(-47.6,"metal",.17);
    }else if(a<98){
      deck(-58,-28,a,b,h,k,"asphalt");
      deck(-28,46,a,b,h,k,"path");
    }else deck(a<106.6?-58.f:(a<111.65?-54.f:-51.f),-22,a,b,h,k,"asphalt");
  }
  // A continuous parking strip tracks the uphill grade and bends into the plaza.
  for(int i=0;i<12;i++){
    float z=94.f+i*2.68f;
    if(z>106.1f && z<112.1f)continue;
    for(int side:{0,1}){
      float x=side==0?(z<106?-55.6f:-50.2f):(z<99?-36.f:-32.4f);
      box("chalk",x+2.32,rise(z)+.009,z,4.9,.016,.097);
      if(z<104||z>=112){
        float s=x+(side?4.47f:.22f);
        box("wheelstop",s,rise(z+1.32f)+.005,z+1.32,.15,.10,1.33);
      }
    }
  }
  rail({-54,0,111.75},{-51,0,111.75});
  rail({-51,0,111.75},{-51,3.1,128});
  rail({-55.84,0,94},{-55.84,0,106.45});
  // External stairs under Sangnokwon's curved concrete brow. Higher surfaces
  // precede the flat paving in the collision grid.
  for(int i=0;i<2;i++){
    float x=-21.73f+i*4.57f,y=3.1f+i*2.f;
    deck(x,x+3.44,127.62,129.71,y,y+2,"pale",1,12);
    deck(x+3.44,x+4.57,127.62,129.71,y+2,y+2,"pale");
    for(float z:{127.69f,129.64f}){
      rail({x,y,z},{x+3.44f,y+2,z},1);
      if(i==0||z>129)rail({x+3.44f,y+2,z},{x+4.57f,y+2,z},1);
    }
  }
  rail({-12.59,7.1,127.69},{-12.59,7.1,129.64});
  // Timber stair rising from the parking court to the forest edge.
  deck(-30.56,-27.24,155.3,166.61,3.1,8.146,"cedar",0,29);
  deck(-30.56,-27.24,166.61,169.48,8.146,8.146,"cedar");
  for(float x:{-30.47f,-27.33f}){
    rail({x,3.1,155.3},{x,8.146,166.61},1);
    rail({x,8.146,166.61},{x,8.146,169.37});
  }
  rail({-30.47,8.146,169.37},{-27.33,8.146,169.37});
  deck(-51,-28,128,136,3.1,3.1,"asphalt");
  deck(-28,-22,128,136,3.1,3.1,"path");
  deck(-40,-28,136,154,3.1,3.1,"asphalt");
  deck(-28,-20,136,154,3.1,3.1,"pale");
  deck(-22,-11.89,127.05,132.85,3.1,3.1,"path");
  deck(-40,-20,154,161,3.1,3.1,"path");
}

float terrain(float x,float z){
  float y=rise(z)-.24f;
  if(z<41)y=-.15f;
  if(z>114&&x> -22)y=2.87;
  if(x< -54&&z>=97)y=min(y,-.5f-min(7.05f,(-54.f-x)*.405f));
  if(x< -90&&z>37.8)y=min(y,-.58f-min(7.2f,(z-37.8f)*.32f));
  if(x< -113)y=min(y,-.34f-(-113-x)*2.32f);
  if(x< -57&&z<29)y=min(y,-.41f-(29-z)*.48f);
  if(x< -68&&z>111)y-=min(5.f,(z-111)*.24f);
  if(z>160&&x> -55)y+=min(37.f,(z-160)*.34f);
  if(z>129&&x< -48)y-=min(16.f,(-48-x)*.46f);
  if(x>50||z< -47)y=min(y,-.4f);
  if(x>44&&z>36&&z<112)y=min(y,-3.2f);
  // Lower all corners of any terrain triangle under the descending route.
  // Otherwise the interpolation across the old 3 m grid can cover the treads.
  for(const Deck& d:decks){
    if(x<d.l-3||x>d.r+3||z<d.a-3||z>d.b+3)continue;
    y=min(y,min(d.y0,d.y1)-.19f);
  }
  if(z< -39&&x< -25)return north::terrain(x,z);
  if(z<12&&x< -57){
    float back=north::terrain(x,-42);
    y=back+clamp((z+39)/51.f,0.f,1.f)*(max(y,-37.f)-back);
  }
  return max(-37.f,y);
}
void hillside(){
  for(int i=-96;i<32;i++)for(int j=-80;j<82;j++){
    float x=3.f*i,z=3.f*j;
    if(x> -39&&x<50&&z> -40&&z<39)continue;
    auto p=[](float x,float z){return P{x,terrain(x,z),z};};
    face("grass",p(x,z),p(x,z+3),p(x+3,z+3),p(x+3,z));
  }
  // Facing concrete: the elevated walk meets the engineering building above the lower floors.
  box("base",-111,-11,33.10,25.8,8.14,9.4);
  for(int i=0;i<6;i++){
    float x=-119+i*3.67;
    box("granite",x,-23,33.28,1.04,20.3,2.12);
    box("trim",x,-3.34,33.28,1.86,.57,10.12);
  }
  box("base",-72,-9,31.9,56,6.08,12);
  box("base",-67,-10,109.15,17,2.34,5.17);
  // Stair and ramp supports. Retain edges only so the underside reads as a structure.
  for(const Deck& d:decks)if((d.l< -70&&d.a>=25 && d.b<151)||(d.r<=-54&&d.a>106)||d.a>=111.65f){
    float x=(d.l+d.r)/2,z=(d.a+d.b)/2;
    box("retaining",x,-14,z,d.r-d.l-.03,min(d.y0,d.y1)+13.63f,d.b-d.a-.03);
    // Continue the two long sides of sloping decks down to the retaining wall.
    if(d.y0!=d.y1){
      for(float side:{-1.f,1.f}){
        auto point=[&](float k,float y){
          if(d.axis)return P{d.l+(d.r-d.l)*k,y,z+side*((d.b-d.a)*.5f-.012f)};
          return P{x+side*((d.r-d.l)*.5f-.012f),y,d.a+(d.b-d.a)*k};
        };
        float low=min(d.y0,d.y1)-.6;
        face("retaining",point(0,d.y0-.16f),point(1,d.y1-.16f),point(1,low),point(0,low));
      }
    }
  }
}
// Deep window reveals, piers and banding. The extrusion follows every surveyed turn.
void skin(int id,float bottom,int storeys,float pitch,const string& finish,float span,float glazing){
  const auto& poly=survey[id].p;
  float signedArea=0;
  for(size_t j=0;j<poly.size();j++)signedArea+=area({0,0,0},poly[j],poly[(j+1)%poly.size()]);
  const int sign=signedArea>0?-1:1;
  const float roof=bottom+storeys*pitch;
  cap(poly,roof,"roof");
  for(size_t j=0;j<poly.size();j++){
    Wall w(poly[j],poly[(j+1)%poly.size()],sign);
    const int bays=max(1,int(round(w.l/span)));
    const float width=w.l/bays;
    w.plane(finish,0,w.l,bottom-3,roof+.24,0);
    w.bar("trim",-.07,w.l+.07,roof+.11,roof+.38,-.26,.34);
    w.bar("base",0,w.l,bottom-.21,bottom+.58,-.15,.19);
    if(w.l<1.09)continue;
    if((id==13&&j==8)||(id==14&&j==6)||(id==0&&j>=9)||(id==2&&(j==0||j>=15))||(id==3&&j==5))continue;
    bool ribbed=id==0&&(j<8),curved=id==2;
    for(int level=0;level<storeys;level++){
      float y=bottom+level*pitch,low=y+.86f,top=y+pitch-.58f;
      if(id==0&&level<2&&j>7)continue;
      if(id==1&&level<3&&j<5)continue;
      if(curved)low=y+.71f;
      w.bar(finish,0,w.l,low-.2,low,-.05,.23);
      w.bar("aluminum",-.02,w.l+.02,top,top+.106,.013,.37);
      if(curved){
        w.bar("spandrel",0,w.l,y+.11,low-.23,.01,.085);
        w.bar("base",0,w.l,low-.24,low-.191,.018,.23);
      }
      for(int i=0;i<bays;i++){
        const float margin=width*(1-glazing)*.5;
        const float left=width*i+margin,right=(i+1)*width-margin;
        if(right-left<.48)continue;
        if((id==1||id==3)&&((i+3*j)%13==4)&&level<storeys-1){
          w.plane(finish,left,right,low,top,.059);
          for(int k=0;k<9;k++)w.bar("aluminum",left,right,low+.1+k*.21,low+.156+k*.21,.08,.24);
          continue;
        }
        const int n=max(1,int(round((right-left)/1.3)));
        const float dx=(right-left)/n;
        w.plane("metal",left,right,low,top,.035);
        for(int k=0;k<n;k++){
          float t=left+k*dx;
          w.plane((level*3+i+k*3+j)%7==2?"lit":"glass",t+.043f,t+dx-.043f,low+.049,top-.05,.079);
          if(k)w.bar("aluminum",t-.032,t+.032,low,top,.063,.169);
        }
        w.bar("metal",left,right,top-.59,top-.54,.076,.18);
        for(float t:{left,right}){
          w.bar(finish,t-.062,t+.062,low,top,.032,.245);
        }
        w.bar("sill",left-.11,right+.11,low-.067,low+.047,.139,.34);
        if(ribbed && level>=2)for(int k=0;k<3;k++){
          float t=left+(right-left)*k/3.f;
          w.bar("aluminum",t,t+.093,low-.08,top+.15,.171,.58);
        }
        if(id==0&&j>7&&level==storeys-1){
          w.bar("aluminum",left-.12,right+.12,top+.06,top+.18,.28,.95);
        }
      }
    }
    for(int i=0;i<=bays;i++){
      float t=i*width;
      w.bar(id==1?"aluminum":finish,t-.089,t+.089,bottom+.58,roof+.08,-.02,id==1?.47:.34);
    }
  }
}
void portal(const Wall& entry,float y,float width,int doors,const string& border,float depth){
  float half=width*.5f,mid=entry.l*.5f;
  float l=mid-half,r=mid+half;
  entry.bar("metal",l,r,y,y+4.06,.02,.604);
  const float step=width/doors;
  for(int k=0;k<doors;k++){
    const float a=l+k*step;
    entry.plane("glass",a+.044,a+step-.044,y+.065,y+3.93,.626);
    entry.bar("aluminum",a-.04,a+.04,y,y+4,.61,.73);
    entry.bar("aluminum",a,a+step,y+.04,y+.19,.61,.74);
    entry.bar("metal",a,a+step,y+2.88,y+3.014,.61,.75);
    entry.bar("aluminum",a+.17,a+.205,y+.84,y+1.91,.721,.808);
    for(float h:{.91f,1.83f})entry.bar("aluminum",a+.17,a+.205,y+h,y+h+.044,.61,.808);
  }
  for(float t:{l-.53f,r+.53f})entry.bar(border,t-.48,t+.48,y-.01,y+4.72,.03,1.08);
  entry.bar("metal",l-1.15,r+1.15,y+4.01,y+4.21,.41,depth);
  entry.bar(border,l-1.28,r+1.28,y+4.21,y+5.13,.38,depth+.05);
  entry.bar("trim",l-1.34,r+1.34,y+5.13,y+5.22,.36,depth+.19);
  for(int i=0;i<doors;i++){
    const float a=l+(i+.5f)*step;
    entry.bar("warm",a-.21,a+.21,y+3.978,y+4.015,1.53,1.98);
  }
  for(int k=0;k<7;k++)entry.bar("yellow",mid-.31,mid+.31,y+.014,y+.022,1.f+k*.32,1.28+k*.32);
}
#include "frontages.hpp"
#include "north.hpp"
void buildings(){
  // Library at street level two. Three public levels above the terrace, four below.
  skin(0,-16.8,7,4.2,"limestone",3.53,.82);
  // Upper entry at level nine, two levels above the walkway.
  skin(1,-33.6,10,3.9,"sandstone",4.05,.76);
  skin(2,3.1,3,4.0,"cast",3.22,.77);
  skin(3,.0,4,3.7,"enamel",3.75,.72);
  // The small media pavilion has its own timber envelope beside the library.
  frontages();
  north::buildings();
  box("roof",-144,5.77,81.2,11.32,2.26,7.85);
  box("limestone",-77,12.61,77.1,12.54,1.28,22.86);
  // Recessed science hall doors are an estimate along the surveyed frontage.
  Wall science({-10.4f,0,99.682f},{3.6f,0,98.843f});
  portal(science,0,6.45,6,"granite",2.44);
  for(float s:{2.01f,11.99f}){
    science.bar("granite",s-.235,s+.235,0,4.06,.83,2.15);
    science.bar("base",s-.3,s+.3,0,.39,.76,2.19);
  }
  obstacles.push_back({-8.93,1.94,97.03,99.83});
}
void create(){
  load();paths();north::create();hillside();buildings();save();
}
}
