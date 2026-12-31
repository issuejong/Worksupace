#pragma once
// Bucket static triangle indices once when their buffers are uploaded. Coarse,
// medium and fine runs remain consecutive, so visible runs can share a draw.
namespace visibility {
constexpr int SIDE=13,LEVELS=3,BUCKETS=SIDE*SIDE*LEVELS,SECTIONS=65536;
constexpr int STRIDE=7;                // floats per vertex
float originX=0,originZ=0,cellSize=48; // set from the campus area
struct Section{V3 center;float radius;int start,count,detail;};
struct Bounds{
  V3 low,high;
  int count,start;
  void add(V3 a){
    low={__builtin_fminf(low.x,a.x),__builtin_fminf(low.y,a.y),__builtin_fminf(low.z,a.z)};
    high={__builtin_fmaxf(high.x,a.x),__builtin_fmaxf(high.y,a.y),__builtin_fmaxf(high.z,a.z)};
  }
};
struct Set{int first=0,size=0;};
float reach=78;                        // metres at which medium triangles disappear
Section all[SECTIONS];
uint count=0;
unsigned sequence[196608];
unsigned short kind[65536];
static int cell(float a){int i=int(a/cellSize+SIDE*.5f);return i<0?0:i>=SIDE?SIDE-1:i;}
Set cluster(float* attributes,unsigned* indices,uint n){
  if(n<1500||n>196608||count+BUCKETS>SECTIONS)return {};
  Bounds grid[BUCKETS];
  for(auto& g:grid)g={{1.e5f,1.e5f,1.e5f},{-1.e5f,-1.e5f,-1.e5f},0,0};
  auto point=[&](uint i){
    float* p=attributes+STRIDE*indices[i];
    return V3{p[0],p[1],p[2]};
  };
  for(uint i=0;i<n;i+=3){
    V3 a=point(i),b=point(i+1),c=point(i+2);
    V3 mid=(a+b+c)*(1.f/3);
    V3 normal=cross(b-a,c-a);
    float area2=dot(normal,normal);
    int level=area2>.26f?0:area2>.0012f?1:2;
    int k=level*SIDE*SIDE+cell(mid.z-originZ)*SIDE+cell(mid.x-originX);
    kind[i/3]=k;
    auto& g=grid[k];g.add(a);g.add(b);g.add(c);g.count+=3;
  }
  int first=int(count),offset=0;
  for(int i=0;i<BUCKETS;i++){
    auto& g=grid[i];
    if(g.count==0)continue;
    V3 mid=(g.high+g.low)*.5f,span=g.high-mid;
    all[count++]={mid,root(dot(span,span)),offset,g.count,i/(SIDE*SIDE)};
    g.start=offset;offset+=g.count;
  }
  for(unsigned i=0;i<n;i+=3){
    auto& g=grid[kind[i/3]];
    for(int j=0;j<3;j++)sequence[g.start++]=indices[i+j];
  }
  for(unsigned i=0;i<n;i++)indices[i]=sequence[i];
  return {first,int(count)-first};
}
struct Run{
  int offset=0,length=0,faces=0,draws=0;
  void submit(int copies=1){
    if(length){
      draw(length,copies,offset*4);
      faces+=length*copies/3;draws++;
      length=0;
    }
  }
  void render(const Set& s,const Matrix& matrix,const Frustum& view,V3 eye,int pass){
    for(int j=s.first;j<s.first+s.size;j++){
      const Section& section=all[j];
      V3 center=matrix.point(section.center);
      if(!view.intersects(center,section.radius))continue;
      if(section.detail>0&&pass!=1){
        V3 diff=center-eye;
        float distance=section.radius+(pass==2?(section.detail==2?6.f:34.f):(section.detail==2?reach*.42f:reach));
        if(dot(diff,diff)>distance*distance)continue;
      }
      if(offset+length!=section.start)submit();
      if(!length)offset=section.start;
      length+=section.count;
    }
    submit();
  }
};
}
