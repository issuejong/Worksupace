#pragma once
// Minimal WebGL 2 bindings. Browser handles are opaque unsigned ids owned by gl-host.js.
using ID=unsigned;
using GLenum=unsigned;
using uint=unsigned;
#define GLIMPORT(name) __attribute__((import_module("gl"),import_name(#name)))
#define PUBLIC(name) extern "C" __attribute__((export_name(#name)))
extern "C" {
  ID    program(const char*,const char*) GLIMPORT(program);
  void  use(ID) GLIMPORT(use);
  int   uniform(ID,const char*) GLIMPORT(uniform);
  void  one(int,int) GLIMPORT(one);
  void  scalar(int,float) GLIMPORT(scalar);
  void  two(int,float,float) GLIMPORT(two);
  void  three(int,float,float,float) GLIMPORT(three);
  void  four(int,float,float,float,float) GLIMPORT(four);
  void  transform(int,const float*) GLIMPORT(transform);
  void  palette(int,const float*,uint) GLIMPORT(palette);
  ID    newArray() GLIMPORT(newArray);
  void  bindArray(ID) GLIMPORT(bindArray);
  ID    newBuffer() GLIMPORT(newBuffer);
  void  buffer(GLenum,ID) GLIMPORT(buffer);
  void  data(GLenum,uint,const void*,GLenum) GLIMPORT(data);
  void  attr(int,int,GLenum,bool,int,int,int) GLIMPORT(attr);
  ID    newTexture() GLIMPORT(newTexture);
  void  active(GLenum) GLIMPORT(active);
  void  bind(GLenum,ID) GLIMPORT(bind);
  void  param(GLenum,GLenum,int) GLIMPORT(param);
  void  allocate(GLenum,GLenum,int,int,GLenum,GLenum) GLIMPORT(allocate);
  void  picture(GLenum,GLenum,uint,bool) GLIMPORT(picture);
  void  mipmaps(GLenum) GLIMPORT(mipmaps);
  void  anisotropy(GLenum,int) GLIMPORT(anisotropy);
  void  deleteTexture(ID) GLIMPORT(deleteTexture);
  ID    newFbo() GLIMPORT(newFbo);
  void  fbo(ID) GLIMPORT(fbo);
  void  attach(GLenum,GLenum,ID) GLIMPORT(attach);
  void  depthOnly() GLIMPORT(depthOnly);
  void  check() GLIMPORT(check);
  void  deleteFbo(ID) GLIMPORT(deleteFbo);
  void  clearColor(float,float,float,float) GLIMPORT(clearColor);
  void  clear(GLenum) GLIMPORT(clear);
  void  viewport(int,int,int,int) GLIMPORT(viewport);
  void  enable(GLenum) GLIMPORT(enable);
  void  disable(GLenum) GLIMPORT(disable);
  void  offset(float,float) GLIMPORT(offset);
  void  depthMask(bool) GLIMPORT(depthMask);
  void  depthFunc(GLenum) GLIMPORT(depthFunc);
  void  cullFace(GLenum) GLIMPORT(cullFace);
  void  draw(int,int,int) GLIMPORT(draw);
  void  triangle() GLIMPORT(triangle);
}
constexpr GLenum FLOAT=0x1406, VERTEX=0x8892, ELEMENT=0x8893, STATIC=0x88e4, DYNAMIC=0x88e8;
constexpr GLenum TEX=0x0de1, UNIT=0x84c0, CUBE=0x8513, FACE=0x8515;
constexpr GLenum WRAP_S=0x2802, WRAP_T=0x2803, WRAP_R=0x8072, MAG=0x2800, MIN=0x2801;
constexpr GLenum LINEAR=0x2601, MIPMAP=0x2703, NEAREST=0x2600, CLAMP=0x812f, REPEAT=0x2901;
constexpr GLenum COMPARE=0x884c, COMPARE_REF=0x884e;
constexpr GLenum RGB8=0x8051, RGBA8=0x8058, SRGB8_ALPHA8=0x8c43, RGBA=0x1908;
constexpr GLenum DEPTH24=0x81a6, DEPTH=0x1902, BYTE=0x1401, SIGNED=0x1400, UINT=0x1405;
constexpr GLenum COLOR0=0x8ce0, DEPTH_ATTACHMENT=0x8d00;
constexpr GLenum DEPTH_BIT=0x100, COLOR_BIT=0x4000;
constexpr GLenum OFFSET_FILL=0x8037, DEPTH_TEST=0xb71, CULL=0xb44, BACK=0x405, LEQUAL=0x203, LESS=0x201;
