#pragma once
// A sloped road is exported as exactly the triangles used to draw it.
// Widths are separate from the surveyed centreline. No terrain outside this
// strip is routable, even where two parallel approaches look close together.
namespace north {
struct Panel{P a,b,c,d;};
vector<Panel> road;
vector<P> trees,planters;
void slab(P a,P b,P c,P d,const string& mat){
  road.push_back({a,b,c,d});face(mat,a,b,c,d);
}
void save(ostream& out){
  out<<",\"roads\":";
  arrayJSON(out,road,[&](const Panel& q){
    out<<"["<<jsonP(q.a)<<","<<jsonP(q.b)<<","<<jsonP(q.c)<<","<<jsonP(q.d)<<"]";
  });
  out<<",\"planters\":";
  arrayJSON(out,planters,[&](P p){out<<jsonP(p);});
  out<<",\"grove\":";
  arrayJSON(out,trees,[&](P p){out<<jsonP(p);});
}
P between(P a,P b,float t){return {a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,a.z+(b.z-a.z)*t};}
P lift(P p,float d){p.y+=d;return p;}
struct Cross{
  P p;float x,z,w;
  P at(float lateral,float dy=0)const{return {p.x+x*lateral,p.y+dy,p.z+z*lateral};}
};
void woodenSteps(Cross a,Cross b){
  // Estimate the tread count from the local drop. Navigation and the visible
  // surface share each level, including the diagonal cut at the bottom.
  int n=max(1,int(ceil((a.p.y-b.p.y)/.158f)));
  for(int i=0;i<n;i++){
    float start=float(i)/n,end=float(i+1)/n;
    auto pt=[&](float side,float f){return between(a.at(side*a.w),b.at(side*b.w),f);};
    P l=pt(-1,start),r=pt(1,start),u=pt(1,end),v=pt(-1,end);
    P h=u,g=v;h.y=g.y=l.y;
    slab(l,r,h,g,"cedar");
    face("slate",g,h,u,v);
    face("inox",lift(g,.006),lift(h,.006),lift(between(h,r,.12),.006),lift(between(g,l,.12),.006));
  }
}
void strip(vector<P> pts,vector<float> widths,bool main){
  if(pts.size()!=widths.size())throw runtime_error("Road widths do not match survey");
  vector<Cross> cuts;
  auto flat=pts;for(auto& p:flat)p.y=0;
  for(size_t i=0;i<pts.size();i++){
    Wall a(flat[i?i-1:0],flat[i?i:1]);
    Wall b(flat[i+1<pts.size()?i:i-1],flat[min(pts.size()-1,i+1)]);
    float k=1/(1+a.dx*b.dx+a.dz*b.dz);
    cuts.push_back({pts[i],(a.dz+b.dz)*k,-(a.dx+b.dx)*k,widths[i]});
  }
  for(size_t i=1;i<cuts.size();i++){
    auto a=cuts[i-1],b=cuts[i];
    const bool deck=!main&&i==1;
    if(!main&&i==2)woodenSteps(a,b);
    else slab(a.at(-a.w),a.at(a.w),b.at(b.w),b.at(-b.w),main?"asphalt":deck?"cedar":"pale");
    for(float side:{-1.f,1.f}){
      float l=side*a.w,r=side*b.w;
      P edge=a.at(l),end=b.at(r);
      face("retaining",edge,end,lift(end,-3.8),lift(edge,-3.8));
      if(!main){
        if(i==2||i==3)rail(edge,end,1,false);
        continue;
      }
      if(i==7&&side<0)rail(edge,end,0,false);
      // Painted edge, drainage strip and paved outer margin follow the bend.
      float margin=side>0?1.56f:.48f;
      auto band=[&](float from,float to,float y,const string& mat){
        face(mat,a.at(l-side*from,y),a.at(l-side*to,y),b.at(r-side*to,y),b.at(r-side*from,y));
      };
      if(i<11){
        band(0,margin-.18,.018,side>0?"red":"sill");
        band(margin-.17,margin,.019,"slate");
        band(margin+.01,margin+.113,.022,"yellow");
      }
      if(i==12){
        band(0,.29,.039,"sill");
        band(.32,.43,.025,"yellow");
        if(side<0){
          for(int j=0;j<5;j++){
            auto p=between(edge,end,(j+.45f)/5);
            trees.push_back({p.x-a.x*1.61f,p.y,p.z-a.z*1.61f});
          }
        }else for(int j=0;j<20;j++){
          auto p=between(edge,end,(j+.41f)/32);
          planters.push_back({p.x+a.x*.28f,p.y,p.z+a.z*.28f});
        }
      }
      if(i>1&&i<10){
        float length=len(sub(end,edge));
        for(int j=0;j<int(length/7);j++){
          auto p=between(edge,end,(j+.5f)/int(length/7));
          float off=side>0?1.22f:1.9f;
          p.x+=side*off*a.x;p.z+=side*off*a.z;
          trees.push_back(p);
        }
      }
    }
    if(main&&(i==2||i==7||i==10)){
      for(int n=0;n<8;n++){
        float t=.5f+(n-3.75f)*min(.103f,.79f/len(sub(b.p,a.p)));
        auto s=[&](float f,float w){return between(a.at(w,.032),b.at(w,.032),f);};
        float end=t+min(.0515f,.394f/len(sub(b.p,a.p)));
        if(end<.96)face("chalk",s(t,-3.57),s(t,2.92),s(end,2.92),s(end,-3.57));
      }
    }
    if(deck){
      for(int k=1;k<32;k++){
        float f=k/32.f;
        face("slate",between(a.at(-a.w,.013),b.at(-b.w,.013),f),between(a.at(a.w,.013),b.at(b.w,.013),f),
           between(a.at(a.w,.013),b.at(b.w,.013),f+.003),between(a.at(-a.w,.013),b.at(-b.w,.013),f+.003));
      }
    }
  }
}
void create(){
  auto drive=survey[20].p;drive.resize(8);
  const auto& next=survey[21].p;
  drive.insert(drive.end(),next.begin()+1,next.begin()+5);
  // Datum near the plaza 82.39 m. Seoul point levels by the two bends
  // are 72.09 and 61.89 m. Intermediate grades interpolate contour crossings.
  const float h[]={0,0,-.55,-4.7,-5.2,-5.46,-6.2,-10.3,-11.86,-16.41,-20.5,-20.5};
  for(size_t i=0;i<drive.size();i++)drive[i].y=h[i];
  // Flatten the shared apron at the bottom and the wooden deck landing.
  P top=between(drive[8],drive[9],.87f);top.y=-16.41;
  P foot=between(drive[9],drive[10],.12f);foot.y=-16.41;
  P base=between(drive[9],drive[10],.79f);base.y=-20.5;
  drive.insert(drive.begin()+10,{foot,base});
  drive.insert(drive.begin()+9,top);
  strip(drive,{4.9,5.1,5.3,5.7,5.7,5.7,5.7,6.4,6.6,6.1,5.4,5.4,5.4,5.6,5.6},true);
  // Only the entrance forecourt seen between the P canopy and D9.
  slab({-201,-20.51,-146.7},{-183,-20.51,-148.2},{-178,-20.51,-126.5},{-204,-20.51,-119.5},"asphalt");
  const auto& ramp=survey[22].p;
  vector<P> branch={ramp[0],ramp[1],ramp[2],ramp[3],survey[23].p[1]};
  for(int i:{2,1,0})branch.push_back(survey[24].p[i]);
  for(int i:{1,2})branch.push_back(survey[25].p[i]);
  const float lower[]={-16.38,-17.64,-18.66,-19.5,-19.74,-20.81,-21,-21.18,-22.35,-22.35};
  for(size_t i=0;i<branch.size();i++)branch[i].y=lower[i];
  // Start the descent beyond the intersection with the service drive.
  auto landing=between(branch[0],branch[1],.8);landing.y=-16.38;
  branch.insert(branch.begin()+1,landing);
  strip(branch,{1.48,1.48,1.63,2.23,1.92,1.9,1.52,1.36,1.47,2.24,2.17},false);
}
float terrain(float x,float z){
  float best=1e9,level=-37;
  for(const auto& q:road){
    const auto a=between(q.a,q.b,.5),b=between(q.d,q.c,.5);
    const float dx=b.x-a.x,dz=b.z-a.z;
    float t=clamp(((x-a.x)*dx+(z-a.z)*dz)/(dx*dx+dz*dz),0.f,1.f);
    P p=between(a,b,t);
    float r=hypot(x-p.x,z-p.z);
    if(r<best){best=r;level=p.y;}
  }
  float y=level-.84f-max(0.f,best-8)*.31f;
  // Lower court between P and Q. The mapped main drive stays above it.
  if(x< -180)y=min(y,-22.82f);
  if(x< -207)y-=min(17.f,(-207-x)*.61f);
  if(z< -90&&x< -79&&x> -154)y=min(y,-12.92f+max(0.f,z+100)*.48f);
  if(x> -85&&z< -114)y=min(y,-9.f);
  return max(-38.f,y);
}
}
