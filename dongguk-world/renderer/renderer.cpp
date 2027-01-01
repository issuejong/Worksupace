// Dongguk Walk | WebAssembly forward renderer for WebGL 2.
// JS supplies source meshes, material images, and the articulated character pose.
#include "webgl.hpp"
#include "math.hpp"
#include "shaders.hpp"
#include "post.hpp"
#include "visibility.hpp"
#include "herd.hpp"

namespace {
constexpr unsigned MAX_MESHES=1500;
constexpr unsigned CAPACITY=8*1024*1024;
alignas(16) unsigned char scratch[CAPACITY];
struct Texture {
  ID handle=0;
  void activate(int slot,GLenum target=TEX) const{
    active(UNIT+slot);bind(target,handle);
  }
  void init(GLenum target,int filter,bool tile){
    handle=newTexture();
    active(UNIT);bind(target,handle);
    param(target,MIN,filter);
    param(target,MAG,filter==NEAREST?NEAREST:LINEAR);
    param(target,WRAP_S,tile?REPEAT:CLAMP);
    param(target,WRAP_T,tile?REPEAT:CLAMP);
    if(target==CUBE)param(target,WRAP_R,CLAMP);
  }
  void destroy(){if(handle)deleteTexture(handle);handle=0;}
};
struct Frame {
  ID fb=0;
  Texture image{},depth{};
  int width=0,height=0;
  void init(int w,int h,bool shadow=false,bool cube=false,bool heightField=false){
    if(w==width && h==height)return;
    if(fb){image.destroy();depth.destroy();deleteFbo(fb);}
    width=w;height=h;
    fb=newFbo();fbo(fb);
    depth.init(TEX,(shadow&&!heightField)?LINEAR:NEAREST,false);
    allocate(TEX,DEPTH24,w,h,DEPTH,UINT);
    if(shadow&&!heightField)param(TEX,COMPARE,COMPARE_REF);
    attach(DEPTH_ATTACHMENT,TEX,depth.handle);
    if(shadow)depthOnly();
    else if(cube){
      image.init(CUBE,LINEAR,false);
      for(int i=0;i<6;i++)allocate(FACE+i,SRGB8_ALPHA8,w,h,RGBA,BYTE);
      attach(COLOR0,FACE,image.handle);
    }else{
      image.init(TEX,LINEAR,false);
      // Shaders write linear light. An sRGB target spends its eight bits on the shadows.
      allocate(TEX,SRGB8_ALPHA8,w,h,RGBA,BYTE);
      attach(COLOR0,TEX,image.handle);
    }
    check();fbo(0);
  }
  void begin(GLenum clearBits){
    fbo(fb);viewport(0,0,width,height);clear(clearBits);
  }
};
struct Program {
  ID handle=0;
  void start(const char* v,const char* f){handle=program(v,f);use(handle);}
  void enable()const {use(handle);}
  int slot(const char* name)const{return uniform(handle,name);}
};
struct Mesh {
  ID vao=0,vertexData=0,indexData=0;
  int herd=-1;                           // copies come from this herd instead of the instance buffer
  ID ranges[herd::RANGES]={};
  uint vertices=0;
  int count=0,instances=0;
  int kind=0;
  Texture texture,normal,arm;
  V3 base,center;
  float radius;
  Matrix model;
  bool dynamic=false,visible=true,shadow=true;
  visibility::Set parts;
  visibility::Run render(const Frustum& f,V3 eye,int pass)const{
    visibility::Run r;
    if(herd>=0){
      const auto& h=herd::all[herd];
      for(int k=0;k<herd::RANGES;k++)if(h.shown[k]){
        bindArray(ranges[k]);
        r.length=kind==6?int(count*herd::SHARE[k])/6*6:count;
        r.submit(h.shown[k]);
      }
      return r;
    }
    bindArray(vao);
    if(parts.size)r.render(parts,model,f,eye,pass);
    else{
      int copies=instances;
      if(kind==6&&instances>200&&pass!=1){
        // Far crowns keep their outline with fewer cards.
        const V3 d=center-eye;
        const float away=root(dot(d,d))-radius;
        if(away>45)copies=int(instances*(away>180?.34f:45.f/away*.88f+.12f));
      }
      r.length=count;r.submit(copies);
    }
    return r;
  }
  bool seen(const Frustum& f)const{return herd>=0||f.intersects(center,radius);}
};
struct Camera {
  V3 eye,forward,up;
  float sx,sy,shift;
  Matrix matrix()const{return lens(sx,sy,shift)*camera(eye,forward,up);}
};
struct {
  Frame scene,wide,near,character,cube,skyline;
  Texture fallbackCube,white,grass,skyTexture,groundShade;
  Matrix wideLight,nearLight,playerLight;
  V3 sun{},detailOrigin{},probeOrigin{};
  V3 area{};                            // centre x, centre z and width of the campus square
  Program lit,cast,post,sky;
  int svp,smodel,scut,sbones,lbones;
  int lvp,lmodel,leye,lwalker,lbase,lkind,lmap,l0,l1,l2,lbake,ldata;
  int skyF,skyR,skyU,skyP,pixel,strength;
  bool initial=true,eco=false,hold=false;
  int quality=2;
  unsigned total=0;
  Mesh meshes[MAX_MESHES];
  unsigned drawCount=0,faces=0;
} r;

void setupShaders(){
  auto& sky=r.sky;
  sky.start(gpu::FULL,gpu::SKY);
  one(sky.slot("skyTexture"),0);
  r.skyF=sky.slot("forwardVec");r.skyR=sky.slot("rightVec");r.skyU=sky.slot("upVec");r.skyP=sky.slot("perspective");
  three(sky.slot("sun"),r.sun.x,r.sun.y,r.sun.z);
  auto& s=r.cast;
  s.start(gpu::SHADOW_V,gpu::SHADOW_F);
  r.sbones=s.slot("bones[0]");
  r.svp=s.slot("vp");r.smodel=s.slot("model");r.scut=s.slot("cutout");
  one(s.slot("image"),0);
  auto& l=r.lit;
  l.start(gpu::LIT_V,gpu::LIT_F);
  r.lbones=l.slot("bones[0]");
  r.lvp=l.slot("vp");r.lmodel=l.slot("model");r.leye=l.slot("eye");r.lwalker=l.slot("walker");r.lbase=l.slot("base");
  r.lkind=l.slot("kind");r.lmap=l.slot("mapped");r.lbake=l.slot("baking");
  r.l0=l.slot("light0");r.l1=l.slot("light1");r.l2=l.slot("light2");
  one(l.slot("image"),0);one(l.slot("turf"),1);
  one(l.slot("region"),2);one(l.slot("detail"),3);
  one(l.slot("person"),4);one(l.slot("probe"),5);
  one(l.slot("normalMap"),6);one(l.slot("armMap"),7);one(l.slot("canopy"),8);one(l.slot("groundShade"),9);
  r.ldata=l.slot("surfaceData");
  three(l.slot("sun"),r.sun.x,r.sun.y,r.sun.z);
  three(l.slot("area"),r.area.x,r.area.y,r.area.z);
  two(l.slot("texel"),1.f/r.wide.width,1.f/r.near.width);
  auto& p=r.post;
  p.start(gpu::FULL,gpu::POST);
  r.pixel=p.slot("pixel");r.strength=p.slot("strength");
  one(p.slot("lit"),0);one(p.slot("zbuffer"),1);
}
void renderSky(const Camera& camera){
  r.sky.enable();r.skyTexture.activate(0);
  V3 f=camera.forward,rt=normalize(cross(f,camera.up)),u=cross(rt,f);
  three(r.skyF,f.x,f.y,f.z);three(r.skyR,rt.x,rt.y,rt.z);three(r.skyU,u.x,u.y,u.z);
  three(r.skyP,camera.sx,camera.sy,camera.shift);
  depthMask(false);depthFunc(LEQUAL);
  bindArray(0);triangle();
  depthMask(true);depthFunc(LESS);
}
void depthPass(const Matrix& vp,Frame& target,bool actor,int range=1){
  target.begin(DEPTH_BIT);
  r.cast.enable();transform(r.svp,vp.e);
  enable(OFFSET_FILL);offset(1.17f,1.7f);
  Frustum frustum(vp);
  if(!actor)herd::gather(frustum,{},range,reinterpret_cast<float*>(scratch));
  int lastCutout=-1;
  r.white.activate(0);
  for(uint j=0;j<r.total;j++){
    auto& m=r.meshes[j];
    if(!m.visible || !m.shadow || m.dynamic!=actor)continue;
    if(!actor&&!m.seen(frustum))continue;
    int cut=m.kind==6||m.kind==13;
    if(cut)m.texture.activate(0);
    if(lastCutout!=cut){one(r.scut,cut);lastCutout=cut;}
    transform(r.smodel,m.model.e);
    m.render(frustum,{},1);
  }
  disable(OFFSET_FILL);
}
void worldPass(const Camera& camera,bool probe){
  Matrix vp=camera.matrix();
  Frustum frustum(vp);
  herd::gather(frustum,camera.eye,probe?2:0,reinterpret_cast<float*>(scratch));
  r.lit.enable();
  transform(r.lvp,vp.e);
  transform(r.l0,r.wideLight.e);transform(r.l1,r.nearLight.e);transform(r.l2,r.playerLight.e);
  three(r.leye,camera.eye.x,camera.eye.y,camera.eye.z);one(r.lbake,probe?1:0);
  r.white.activate(0);r.grass.activate(1);
  r.wide.depth.activate(2);r.near.depth.activate(3);r.character.depth.activate(4);
  (probe?r.fallbackCube:r.cube.image).activate(5,CUBE);
  int lastKind=-1,lastMap=-1,lastData=-1;
  r.white.activate(6);r.white.activate(7);r.skyline.depth.activate(8);r.groundShade.activate(9);
  bool culled=false;
  // Moving objects and architecture write depth before the overdraw-heavy foliage.
  for(int pass=0;pass<3;pass++){
    for(uint j=0;j<r.total;j++){
      const Mesh& m=r.meshes[j];
      if(!m.visible || (probe&&m.dynamic))continue;
      if((m.dynamic?0:m.kind==6?2:1)!=pass)continue;
      if(!m.dynamic&&!m.seen(frustum))continue;
      if(m.kind==27){
        const auto offset=camera.eye-m.center;
        const float limit=m.radius+13.f;
        if(probe||dot(offset,offset)>limit*limit)continue;
      }
      bool culling=m.dynamic;
      if(culling!=culled){
        if(culling)enable(CULL);else disable(CULL);
        culled=culling;
      }
      if(m.texture.handle)m.texture.activate(0);
      int flags=(m.normal.handle?1:0)+(m.arm.handle?2:0);
      if(m.normal.handle)m.normal.activate(6);
      if(m.arm.handle)m.arm.activate(7);
      if(lastData!=flags){one(r.ldata,flags);lastData=flags;}
      int mapped=m.texture.handle!=0;
      if(lastMap!=mapped){one(r.lmap,mapped);lastMap=mapped;}
      if(lastKind!=m.kind){one(r.lkind,m.kind);lastKind=m.kind;}
      three(r.lbase,m.base.x,m.base.y,m.base.z);
      transform(r.lmodel,m.model.e);
      auto stats=m.render(frustum,camera.eye,probe?2:0);
      if(!probe){r.drawCount+=stats.draws;r.faces+=stats.faces;}
    }
  }
  if(culled)disable(CULL);
  renderSky(camera);
}
void capture(V3 origin){
  const V3 dir[6]={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
  const V3 up[6]={{0,-1,0},{0,-1,0},{0,0,1},{0,0,-1},{0,-1,0},{0,-1,0}};
  r.probeOrigin=origin;
  fbo(r.cube.fb);
  viewport(0,0,r.cube.width,r.cube.height);
  for(int i=0;i<6;i++){
    attach(COLOR0,FACE+i,r.cube.image.handle);
    clear(DEPTH_BIT|COLOR_BIT);
    worldPass({origin,dir[i],up[i],1,1,0},true);
  }
  fbo(0);
  r.cube.image.activate(5,CUBE);mipmaps(CUBE);param(CUBE,MIN,MIPMAP);
}
void postPass(){
  disable(DEPTH_TEST);
  fbo(0);viewport(0,0,r.scene.width,r.scene.height);
  r.post.enable();r.scene.image.activate(0);r.scene.depth.activate(1);
  two(r.pixel,1.f/r.scene.width,1.f/r.scene.height);
  scalar(r.strength,r.quality>0?.87f:0.f);
  bindArray(0);triangle();
}
} // namespace
#ifndef __wasi__
// The WASI SDK adds its own start function. There is nothing to construct here.
PUBLIC(_initialize) void initialize(){}
#endif
PUBLIC(start) void start(int mobile,int maxTex,int white,float centreX,float centreZ,float width){
  // An early July afternoon: azimuth 255 degrees, 48 degrees high, as in the reference photograph.
  // The plaza axis (+z) points to 197.7 degrees and the sky image has its sun at the same height.
  r.sun=normalize({-.5633f,.7431f,.3610f});r.eco=mobile;
  r.area={centreX,centreZ,width};
  visibility::originX=centreX;visibility::originZ=centreZ;visibility::cellSize=width/visibility::SIDE;
  visibility::reach=mobile?78:135;
  int shadow=maxTex<2048?1024:mobile||maxTex<4096?2048:4096;
  r.wide.init(shadow,shadow,true);
  int local=mobile?1536:2048;
  if(local>maxTex)local=1024;
  r.near.init(local,local,true);
  r.character.init(384,384,true);
  if(shadow>2048)shadow=2048;
  r.skyline.init(shadow,shadow,true,false,true);
  int face=mobile?192:320;
  r.cube.init(face,face,false,true);
  r.fallbackCube.init(CUBE,LINEAR,false);
  for(int i=0;i<6;i++)allocate(FACE+i,RGBA8,1,1,RGBA,BYTE);
  r.white={static_cast<ID>(white)};r.groundShade=r.white;
  enable(DEPTH_TEST);depthFunc(LESS);cullFace(BACK);
  clearColor(.66f,.78f,.89f,1.f);
  setupShaders();
}
PUBLIC(resize) void resize(int w,int h,int quality){
  r.scene.init(w,h);r.quality=quality;
}
PUBLIC(texture) ID texture(uint index,int flip,int wrap,int slot,int linear){
  Texture t;
  t.init(TEX,MIPMAP,wrap);
  picture(TEX,linear?RGBA8:SRGB8_ALPHA8,index,flip);
  mipmaps(TEX);anisotropy(TEX,4);
  if(slot==1)r.grass=t;
  if(slot==3)r.groundShade=t;
  if(slot==2){r.skyTexture=t;param(TEX,WRAP_T,CLAMP);}
  return t.handle;
}
PUBLIC(staging) unsigned char* staging(){return scratch;}
PUBLIC(capacity) uint capacity(){return CAPACITY;}
PUBLIC(mesh) int mesh(uint verts,uint indices,int copies,int kind,ID tex,ID normal,ID arm,
                      int dynamic,int shadow,float cr,float cg,float cb,float x,float y,float z,float radius){
  // Staging record: position3, packed normal, UV2, packed tint and sky | indices | model16, color3 per instance.
  const uint vbytes=verts*28,ibytes=indices*4,cbytes=copies*76;
  if(r.total>=MAX_MESHES||verts>CAPACITY/28||indices>CAPACITY/4||unsigned(copies)>CAPACITY/76||
     vbytes+ibytes+cbytes>CAPACITY || copies<1 || !indices || indices%3)return -1;
  const auto* index=reinterpret_cast<const uint*>(scratch+vbytes);
  for(uint i=0;i<indices;i++)if(index[i]>=verts)return -1;
  Mesh& m=r.meshes[r.total];
  m.vertices=verts;
  m.vao=newArray();bindArray(m.vao);
  m.kind=kind;m.texture={tex};m.normal={normal};m.arm={arm};m.count=indices;m.instances=copies;
  m.model=Matrix::identity();m.dynamic=dynamic;m.shadow=shadow;
  m.base={cr,cg,cb};m.center={x,y,z};m.radius=radius;
  buffer(VERTEX,m.vertexData=newBuffer());
  data(VERTEX,vbytes,scratch,STATIC);
  attr(0,3,FLOAT,false,28,0,0);attr(1,3,SIGNED,true,28,12,0);attr(2,2,FLOAT,false,28,16,0);attr(3,4,BYTE,true,28,24,0);
  if(!dynamic&&copies==1&&kind!=8&&kind!=16&&kind!=17){
    m.parts=visibility::cluster(reinterpret_cast<float*>(scratch),reinterpret_cast<uint*>(scratch+vbytes),indices);
  }
  buffer(ELEMENT,m.indexData=newBuffer());data(ELEMENT,ibytes,scratch+vbytes,STATIC);
  buffer(VERTEX,newBuffer());data(VERTEX,cbytes,scratch+vbytes+ibytes,STATIC);
  for(int i=0;i<4;i++)attr(4+i,4,FLOAT,false,76,16*i,1);
  attr(8,3,FLOAT,false,76,64,1);
  bindArray(0);
  return int(r.total++);
}
// Places of one repeated thing: x, y, z, cosine and sine of its bearing, size and tint.
PUBLIC(herd) int newHerd(int count,float radius,float rise){
  if(count>int(CAPACITY/36))return -1;
  return herd::add(reinterpret_cast<const float*>(scratch),count,radius,rise);
}
PUBLIC(join) int join(uint id,int group){
  if(id>=r.total||group<0||group>=herd::herds)return 0;
  Mesh& m=r.meshes[id];
  m.herd=group;
  for(int k=0;k<herd::RANGES;k++){
    m.ranges[k]=newArray();bindArray(m.ranges[k]);
    buffer(VERTEX,m.vertexData);
    attr(0,3,FLOAT,false,28,0,0);attr(1,3,SIGNED,true,28,12,0);attr(2,2,FLOAT,false,28,16,0);attr(3,4,BYTE,true,28,24,0);
    buffer(ELEMENT,m.indexData);
    buffer(VERTEX,herd::all[group].buffers[k]);
    for(int i=0;i<4;i++)attr(4+i,4,FLOAT,false,76,16*i,1);
    attr(8,3,FLOAT,false,76,64,1);
  }
  bindArray(0);
  return 1;
}
// JOINTS_0 and WEIGHTS_0 are stored only on the student's two meshes.
PUBLIC(skin) int skin(uint id,uint count){
  if(id>=r.total||!r.meshes[id].dynamic||r.meshes[id].vertices!=count||count>CAPACITY/32)return 0;
  bindArray(r.meshes[id].vao);
  buffer(VERTEX,newBuffer());
  data(VERTEX,count*32,scratch,STATIC);
  attr(9,4,FLOAT,false,32,0,0);attr(10,4,FLOAT,false,32,16,0);
  bindArray(0);
  return 1;
}
PUBLIC(joints) int joints(uint count){
  if(!count||count>52)return 0;
  const auto* poses=reinterpret_cast<const float*>(scratch);
  r.cast.enable();palette(r.sbones,poses,count);
  r.lit.enable();palette(r.lbones,poses,count);
  return 1;
}
PUBLIC(pose) void pose(uint id,int visible){
  if(id>=r.total)return;
  Mesh& m=r.meshes[id];
  m.visible=visible;
  if(visible){
    auto* p=reinterpret_cast<float*>(scratch);
    for(int i=0;i<16;i++)m.model.e[i]=p[i];
  }
}
PUBLIC(frame) void frame(float x,float y,float z,float dx,float dy,float dz,
                         float sy,float aspect,float shift,float px,float py,float pz){
  Camera view{{x,y,z},normalize({dx,dy,dz}),{0,1,0},sy/aspect,sy,shift};
  V3 walker{px,py,pz};
  r.drawCount=r.faces=0;
  enable(DEPTH_TEST);
  if(r.initial){
    const float half=r.area.z*.5f;
    r.wideLight=sunProjection({r.area.x,-4,r.area.y},r.sun,half*1.16f,half*3.4f);
    depthPass(r.wideLight,r.wide,false);
    Matrix top={{1/half,0,0,0,0,0,-1.f/90,0,0,-1/half,0,0,-r.area.x/half,r.area.y/half,0,1}};
    depthPass(top,r.skyline,false);
  }
  V3 delta=walker-r.detailOrigin;
  if(r.initial||(!r.hold&&dot(delta,delta)>15*15)){
    r.detailOrigin=walker;
    r.nearLight=sunProjection(walker,r.sun,36,210);
    depthPass(r.nearLight,r.near,false,3);
  }
  r.playerLight=sunProjection(walker+V3{0,.64f,0},r.sun,2.09f,14);
  depthPass(r.playerLight,r.character,true);
  V3 offset=walker-r.probeOrigin;
  if(r.initial||(!r.hold&&dot(offset,offset)>35*35))capture(walker+V3{0,2.9f,0});
  r.initial=false;
  r.scene.begin(DEPTH_BIT|COLOR_BIT);
  r.lit.enable();three(r.lwalker,px,py,pz);
  worldPass(view,false);
  postPass();
}
// A flying visitor leaves the near field several times a second. Meanwhile the last shadows and reflections stay.
PUBLIC(hold) void hold(int on){r.hold=on;}
PUBLIC(draws) unsigned draws(){return r.drawCount;}
PUBLIC(triangles) unsigned triangles(){return r.faces;}
