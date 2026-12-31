// One metre per unit. The local X axis follows Myeongjingwan's facade.
// OSM outlines provide the site, not the architectural detailing. The plaza and
// Myeongjingwan and the main hall are modelled in Blender, see modeling/blender.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <vector>
using namespace std;
struct P {float x,y,z;};
struct V { P p,n; float s,t; };
struct Ring { string kind,name; vector<P> p; };
map<string,vector<V>> meshes;
vector<Ring> site;
P sub(P a,P b){return {a.x-b.x,a.y-b.y,a.z-b.z};}
P cross(P a,P b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
float len(P v){return hypot(hypot(v.x,v.z),v.y);}
void tri(const string &key,P a,P b,P c){
    P n=cross(sub(b,a),sub(c,a));float l=len(n);
    if(l<.00001f) return;
    n={n.x/l,n.y/l,n.z/l};
    float tile=key=="brick"?1.45f:key=="granite"?2.72f:key=="tile"?4.f:key=="grass"?4.8f:key=="path"?2.4f:7.f;
    for(P p:{a,b,c}){
        float u=abs(n.x)>.7?p.z:p.x, v=abs(n.y)>.7?p.z:p.y;
        meshes[key].push_back({p,n,u/tile,v/tile});
    }
}
void face(const string &key,P a,P b,P c,P d){tri(key,a,b,c);tri(key,a,c,d);}
void box(const string &key,float x,float y,float z,float w,float h,float d) {
    float a=x-w/2,b=x+w/2,u=y+h,f=z-d/2,r=z+d/2;
    face(key,{a,y,f},{a,u,f},{b,u,f},{b,y,f});
    face(key,{b,y,r},{b,u,r},{a,u,r},{a,y,r});
    face(key,{a,u,f},{a,u,r},{b,u,r},{b,u,f});
    face(key,{a,y,r},{a,y,f},{b,y,f},{b,y,r});
    face(key,{a,y,r},{a,u,r},{a,u,f},{a,y,f});
    face(key,{b,y,f},{b,u,f},{b,u,r},{b,y,r});
}
float area(P a,P b,P c){return cross(sub(b,a),sub(c,a)).y;}
void survey(){
    ifstream in("research/geometry-check/outlines.tsv");string line;
    ofstream out("src/survey.json");out<<"[";
    while(getline(in,line)){
        if(line.empty()||line[0]=='#')continue;
        istringstream r(line);string id,k,name,v;
        for(auto ptr:{&id,&k,&name,&v,&v})getline(r,*ptr,'\t');
        if(!site.empty())out<<',';
        site.push_back({k,name,{}});
        out<<"{\"name\":"<<quoted(name)<<",\"kind\":"<<quoted(k)<<",\"pts\":[";
        float x,z;
        while(r>>x>>z){
            P p{.9429f*x+.33308f*z,0,-.33308f*x+.9429f*z};
            if(!site.back().p.empty())out<<',';
            out<<"["<<fixed<<setprecision(3)<<p.x<<','<<p.z<<"]";
            site.back().p.push_back(p);
        }
        out<<"]}";
    }
    out<<"]\n";
    if(site.size()!=11) throw runtime_error("Missing survey data");
}
// One interleaved buffer and one mesh per material keep draw calls independent of window count.
struct List{
    stringstream s;int n=0;
    ostream& add(){if(n++)s<<',';return s;}
    string json(){return "["+s.str()+"]";}
};
string jsonP(P p){
    ostringstream s;s<<setprecision(9)<<'['<<p.x<<','<<p.y<<','<<p.z<<']';return s.str();
}
void word(ostream& o,uint32_t v){o.write(reinterpret_cast<char*>(&v),4);}
#include "south.hpp"
int main(){
    static_assert(sizeof(V)==32);
    survey();south::create();
    List nodes,refs,objects,materials,views,access;
    vector<V> data;
    for(const auto& [name,m]:meshes){
        int id=nodes.n, attr=access.n;
        if(m.size()*48u>8388608)throw runtime_error("Split geometry: "+name);
        P lo=m[0].p,hi=lo;
        for(auto &[p,n,s,t]:m){
            lo={min(lo.x,p.x),min(lo.y,p.y),min(lo.z,p.z)};
            hi={max(hi.x,p.x),max(hi.y,p.y),max(hi.z,p.z)};
        }
        refs.add()<<id;
        materials.add()<<"{\"name\":"<<quoted(name)<<",\"doubleSided\":true,\"pbrMetallicRoughness\":{\"metallicFactor\":0}}";
        nodes.add()<<"{\"mesh\":"<<id<<",\"name\":"<<quoted(name)<<'}';
        views.add()<<"{\"buffer\":0,\"target\":34962,\"byteOffset\":"<<data.size()*32<<",\"byteLength\":"<<m.size()*32<<",\"byteStride\":32}";
        for(int offset:{0,12,24}){
            auto &a=access.add();
            a<<"{\"bufferView\":"<<id<<",\"componentType\":5126,\"byteOffset\":"<<offset<<",\"count\":"<<m.size()
             <<",\"type\":\""<<(offset==24?"VEC2":"VEC3")<<'"';
            if(offset==0)a<<",\"min\":"<<jsonP(lo)<<",\"max\":"<<jsonP(hi);
            a<<'}';
        }
        objects.add()<<"{\"primitives\":[{\"attributes\":{\"POSITION\":"<<attr<<",\"NORMAL\":"<<attr+1<<",\"TEXCOORD_0\":"<<attr+2<<"},\"material\":"<<id<<"}]}";
        data.insert(data.end(),m.begin(),m.end());
    }
    uint32_t bytes=data.size()*32;
    string json=R"({"asset":{"version":"2.0","generator":"Dongguk Walk C++17","copyright":"Map data (c) OpenStreetMap contributors https://www.openstreetmap.org/copyright"},"scene":0,"scenes":[{"nodes":)"
      +refs.json()+"}],\"nodes\":"+nodes.json()+",\"meshes\":"+objects.json()+",\"materials\":"+materials.json()
      +",\"accessors\":"+access.json()+",\"bufferViews\":"+views.json()+",\"buffers\":[{\"byteLength\":"+to_string(bytes)+"}]}";
    while(json.size()%4)json+=' ';
    ofstream f("modeling/campus.glb",ios::binary);
    f.exceptions(ios::failbit|ios::badbit);
    f<<"glTF"; word(f,2); word(f,28+json.size()+bytes);word(f,json.size());f<<"JSON"<<json;word(f,bytes);word(f,0x004e4942);
    f.write(reinterpret_cast<char*>(data.data()),bytes);
    cout<<meshes.size()<<" batches / "<<data.size()/3<<" triangles\n";
}
