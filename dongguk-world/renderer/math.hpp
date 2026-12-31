#pragma once
// Compiles to a single f32.sqrt, so the module needs no C library.
inline float root(float x){return __builtin_sqrtf(x);}
struct V3 {
  float x,y,z;
  V3 operator+(V3 a) const {return {x+a.x,y+a.y,z+a.z};}
  V3 operator-(V3 a) const {return {x-a.x,y-a.y,z-a.z};}
  V3 operator*(float a)const{return {x*a,y*a,z*a};}
};
inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
inline V3 cross(V3 a,V3 b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
inline V3 normalize(V3 a){return a*(1.f/root(dot(a,a)));}
struct Matrix {
  float e[16];
  static Matrix identity(){return {{1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1}};}
  Matrix operator*(const Matrix& b) const{
    Matrix c={};
    for(int k=0;k<4;k++)for(int r=0;r<4;r++)
      for(int s=0;s<4;s++)c.e[k*4+r]+=e[s*4+r]*b.e[k*4+s];
    return c;
  }
  V3 point(V3 v)const{return {
    e[0]*v.x+e[4]*v.y+e[8]*v.z+e[12],
    e[1]*v.x+e[5]*v.y+e[9]*v.z+e[13],
    e[2]*v.x+e[6]*v.y+e[10]*v.z+e[14]};}
};
struct Frustum {
  struct Plane { V3 normal; float distance; } planes[6];
  explicit Frustum(const Matrix& v){
    for(int i=0;i<6;i++){
      const int k=i/2; const float s=(i%2==0?1.f:-1.f);
      const auto m=v.e;
      V3 n{m[3]+s*m[k],m[7]+s*m[k+4],m[11]+s*m[k+8]};
      float f=1.f/root(dot(n,n));
      planes[i]={n*f,(m[15]+s*m[k+12])*f};
    }
  }
  bool intersects(V3 center,float radius)const{
    for(const auto& p:planes)if(dot(center,p.normal)+p.distance < -radius)return false;
    return true;
  }
};
inline Matrix camera(V3 eye,V3 forward,V3 up){
  V3 z=normalize(forward)*-1.f,x=normalize(cross(up,z)),y=cross(z,x);
  return {{x.x,y.x,z.x,0,x.y,y.y,z.y,0,x.z,y.z,z.z,0,-dot(x,eye),-dot(y,eye),-dot(z,eye),1}};
}
inline Matrix lens(float sx,float sy,float shift,float n=.075f,float f=3000.f){
  float a=(f+n)/(n-f),b=2.f*f*n/(n-f);
  return {{sx,0,0,0,0,sy,0,0,0,shift,a,-1,0,0,b,0}};
}
inline Matrix sunProjection(V3 target,V3 sun,float radius,float far){
  Matrix ortho={{1/radius,0,0,0,0,1/radius,0,0,0,0,-2/far,0,0,0,-1,1}};
  return ortho*camera(target+sun*(far*.5f),sun*-1,{0,1,0});
}
