#pragma once
// Trees, cars and lamps: one model that stands in many places. Every pass picks the places it can
// see, sorts them into three distances and sends them as instance data, so the number of draw calls
// stays the same however many there are.
namespace herd {
struct Place{float x,y,z,c,s,size,r,g,b;};
constexpr int PLACES=12000,HERDS=64,RANGES=3,FLOATS=19;
constexpr float SHARE[RANGES]={1.f,.42f,.24f};   // part of the leaf cards drawn at each distance
struct Herd{
  int first,count;
  float radius,rise;                             // bounding sphere: size and height of its middle
  ID buffers[RANGES];
  int shown[RANGES];
};
Place places[PLACES];
Herd all[HERDS];
int herds=0,used=0;
int add(const float* source,int count,float radius,float rise){
  if(herds>=HERDS||count<1||used+count>PLACES)return -1;
  Herd& h=all[herds];
  h={used,count,radius,rise,{},{}};
  auto* to=reinterpret_cast<float*>(places+used);
  for(int i=0;i<count*9;i++)to[i]=source[i];
  used+=count;
  for(auto& b:h.buffers)b=newBuffer();
  return herds++;
}
// pass 0 is the view, 1 the wide shadow, 2 the reflections and 3 the shadow around the walker.
void gather(const Frustum& view,V3 eye,int pass,float* out){
  for(int n=0;n<herds;n++){
    Herd& h=all[n];
    for(int& s:h.shown)s=0;
    for(const Place* p=places+h.first,*end=p+h.count;p<end;p++){
      const V3 middle{p->x,p->y+h.rise*p->size,p->z};
      if(!view.intersects(middle,h.radius*p->size))continue;
      int range=pass==3?0:pass;
      if(pass==0){
        const V3 d=middle-eye;
        const float away=dot(d,d);
        range=away<44*44?0:away<105*105?1:2;
      }
      float* q=out+(range*PLACES+h.shown[range]++)*FLOATS;
      const float c=p->c*p->size,s=p->s*p->size;
      const float m[FLOATS]={c,0,-s,0,0,p->size,0,0,s,0,c,0,p->x,p->y,p->z,1,p->r,p->g,p->b};
      for(int i=0;i<FLOATS;i++)q[i]=m[i];
    }
    for(int k=0;k<RANGES;k++)if(h.shown[k]){
      buffer(VERTEX,h.buffers[k]);
      data(VERTEX,h.shown[k]*FLOATS*4,out+k*PLACES*FLOATS,DYNAMIC);
    }
  }
}
}
