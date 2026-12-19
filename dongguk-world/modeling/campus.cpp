// One metre per unit. The local X axis follows Myeongjingwan's facade.
// OSM outlines provide the site, not the architectural detailing.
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
void lawn(vector<P> poly) {
    float s=0;
    for(size_t i=0;i<poly.size();i++)s+=area({0,0,0},poly[i],poly[(i+1)%poly.size()]);
    if(s<0)reverse(poly.begin(),poly.end());
    for(size_t i=0;i<poly.size();i++){
        P a=poly[i],b=poly[(i+1)%poly.size()];
        float l=len(sub(a,b)),dx=(b.z-a.z)*.105f/l,dz=(a.x-b.x)*.105f/l;
        P c{a.x+dx,.119f,a.z+dz},d{b.x+dx,.119f,b.z+dz};
        a.y=b.y=.119f;
        face("trim",c,d,b,a);
        face("trim",{c.x,0,c.z},{d.x,0,d.z},d,c);
    }
    while(poly.size()>=3){
        size_t n=poly.size();
        for(size_t i=0;i<n;i++){
            size_t j=(i+1)%n,k=(i+2)%n;
            auto a=poly[i],b=poly[j],c=poly[k];
            if(area(a,b,c)<1e-6)continue;
            bool ok=true;
            for(size_t q=0;q<n;q++){
                P p=poly[q];
                if(i!=q&&j!=q&&k!=q&&area(a,b,p)>=0&&area(b,c,p)>=0&&area(c,a,p)>=0)ok=false;
            }
            if(ok){tri("grass",a,b,c);poly.erase(poly.begin()+j);break;}
        }
        if(poly.size()==n)throw runtime_error("invalid outline");
    }
}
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
            P p{.9429f*x+.33308f*z,.112f,-.33308f*x+.9429f*z};
            if(!site.back().p.empty())out<<',';
            out<<"["<<fixed<<setprecision(3)<<p.x<<','<<p.z<<"]";
            site.back().p.push_back(p);
        }
        out<<"]}";
        if(k=="grass")lawn(site.back().p);
    }
    out<<"]\n";
    if(site.size()!=11) throw runtime_error("Missing survey data");
}
// Window frames stand proud of the glass. Lintels and jambs cast real shadows.
void window(float x,float y,float z,float w,float h,int panes,int seed){
    // Recessed dark sashes between stone jambs. Distinct inner metal
    // rails and outer reveals catch sunlight at pedestrian viewing angles.
    box("granite",x,y-.095,z-.05,w+.26,h+.2,.14);
    box("metal",x,y,z-.165,w+.07,h,.084);
    float dx=w/panes;
    for(int j=0;j<panes;j++){
        float xx=x-w*.5f+(j+.5f)*dx;
        box((seed+j*7)%5==1?"lit":"glass",xx,y+.078,z-.218,dx-.16,h-.166,.025);
        for(float t:{.315f,.699f})box("metal",xx,y+h*t,z-.261,dx-.117,.067,.076);
        for(int d:{-1,1})box("slate",xx+d*(dx*.5-.053),y,z-.238,.048,h,.079);
        if(j)box("sill",xx-dx/2,y,z-.228,.145,h,.235);
    }
    for(int d:{-1,1})box("sill",x+d*(w*.5+.057),y-.08,z-.214,.108,h+.18,.256);
    box("sill",x,y+h,z-.212,w+.32,.127,.249);
    box("sill",x,y-.13,z-.222,w+.374,.124,.368);
    box("base",x,y-.154,z-.357,w+.32,.035,.093);
}
void hall(){
    for(int side:{-1,1}){
        float x=side<0?-16.8f:18.35f, w=side<0?25.6f:27.4f;
        box("granite",x,1,65.85,w,13.25,14.1);
        box("roof",x,14.22,65.85,w+.35,.23,14.55);
        box("trim",x,13.95,58.79,w,.23,.52);
        box("base",x,1,58.72,w,1.52,.45);
        // Narrower paired openings terminate the runs of three.
        for(int i=0;i<6;i++){
            float pitch=w/6.f,xx=x-w*.5f+(i+.5f)*pitch;
            int panes=i==0||i==5?2:3;
            for(int j=0;j<3;j++)window(xx,3.06+j*3.81,58.8,panes*1.022f,2.5,panes,i+j);
            if(i==2||i==4){
                box("inox",xx-pitch/2,2.25,58.54,.109,11.52,.155);
                for(int k=0;k<7;k++)box("base",xx-pitch/2,2.7+k*1.73,58.54,.137,.04,.189);
            }
        }
        float end=side<0?-34.95f:38.f, ew=side<0?11.f:12.4f;
        box("granite",end,0,69.25,ew,14.45,28.4);
        box("base",end,0,55,ew+.05,2.48,.35);
        for(int j=0;j<3;j++){
            window(end,3.06+j*3.81,55.05,4.19,2.5,3,j);
            for(int d:{-1,1})window(end+d*3.72,3.06+j*3.81,55.05,1.1,2.5,1,d+j+3);
        }
        float a=end-ew/2,b=end+ew/2;
        tri("granite",{a,14.45,55.05},{end,17.28,55.05},{b,14.45,55.05});
        face("roof",{a-.15f,14.45,54.87},{a-.15f,14.45,83.7},{end,17.32,83.7},{end,17.32,54.87});
        face("roof",{end,17.32,54.87},{end,17.32,83.7},{b+.15f,14.45,83.7},{b+.15f,14.45,54.87});
        for(int j=-1;j<=1;j++)window(end+j*.9,14.59,55,.38,1.23,1,0);
        for(int d:{-1,1})box("sill",end+d*(ew/2-.22f),1.2,55.05,.41,13.3,.38);
    }
    // Recessed portal below the central tower, twin lights and parapet.
    box("granite",.38,2,66.3,9.05,20.7,18.4);
    box("granite",.38,7.4,56.48,9,15.3,1.3);
    for(int d:{-1,1}){
        float x=.38f+d*3.32f;
        box("granite",x,1,56.47,2.55,22.2,2.38);
        box("base",x,1,55.27,2.7,2.18,.38);
        box("sill",x,23.17,56.45,2.73,.22,2.55);
        box("granite",.38f+d*2.08f,7.34,55.75,.38,15.32,.8);
        box("glass",.38f+d*.91f,8.47,55.77,1.54,11.37,.22);
        box("metal",.38f+d*.91f,8.67,55.6,.065,10.94,.16);
        for(int i=0;i<13;i++)box("metal",.38f+d*.91f,8.76+i*.883,55.59,1.6,.065,.15);
        for(int j=0;j<3;j++){
            float u=.38f+d*(1.73f+j*.094f);
            box("sill",u,8.41,55.51-j*.036,.086,11.59,.43);
            box("trim",.38,19.81+.134*j,55.47-j*.049,3.76+.13*j,.114,.47);
        }
        // Upper lights in the tower returns, visible from the library.
        for(int k=0;k<6;k++){
            if(k==1||k==5)continue;
            float z=59.2f+k*1.55f,side=.38f+d*4.593f;
            box("metal",side,16.62,z,.19,2.95,.91);
            box("glass",side+d*.11,16.714,z,.057,2.74,.785);
            for(int j=1;j<=2;j++)box("metal",side+d*.17,16.66+j*.93,z,.074,.069,.83);
            for(int j:{-1,1})box("sill",side+d*.152,16.58,z+.496*j,.208,3.05,.088);
        }
        box("glass",.38f+d*.94f,2.15,57.04,1.81,3.26,.12);
        for(int j=0;j<4;j++)box("trim",.38f+d*(2.04f+j*.128f),2.15,55.21f-.04f*j,.12,2.675,.26);
        box("metal",.38f+d*.08f,2.15,56.91,.09,3.24,.12);
        box("brass",.38f+d*.25f,3.1,56.8,.05,.72,.09);
    }
    box("sill",.38,7.22,55.67,4.73,.31,1.11);
    box("sill",.38,8.24,55.67,4.73,.17,1.11);
    box("sill",.38,7.02,55.54,.253,15.96,.47);
    for(int j=-3;j<=3;j++){
        box("sill",.38+j*.59,7.48,55.35,.532,.7,.21);
        box("trim",.38+j*.59,7.49,55.217,.061,.68,.153);
    }
    for(float d:{-1.f,1.f})box("sill",.38+d*.125,7.6,55.21,.049,15.31,.12);
    for(int j=0;j<4;j++)box(j%2?"sill":"granite",.38,20.64+.23*j,55.69,4.15,.215,.41+j*.093);
    box("granite",.38,22.62,56.28,4.27,.42,1.16);
    box("sill",.38,23.028,56.28,4.28,.126,1.23);
    for(int i=0;i<24;i++){
        auto edge=[](int j,float r,float z){
            float a=j*3.14159265f/24;
            // Two shoulders rise into a point beneath the central stone rib.
            float s=sin(a);
            return P{.38f+r*cos(a),4.81f+r*(s+.23f*s*s*s*s-.147f*abs(cos(a))*s),z};
        };
        P a=edge(i,2.04,55.25),b=edge(i+1,2.04,55.25);
        for(int j=0;j<4;j++){
            float r=2.04f+j*.128f,t=55.18f-.04f*j;
            face("trim",edge(i,r,t),edge(i+1,r,t),edge(i+1,r+.12f,t),edge(i,r+.12f,t));
            face("sill",edge(i,r,t+.07f),edge(i+1,r,t+.07f),edge(i+1,r,t),edge(i,r,t));
        }
        face("granite",a,edge(i,2.04,57.12),edge(i+1,2.04,57.12),b);
        face("granite",a,b,{b.x,7.4f,55.26},{a.x,7.4f,55.26});
    }
    // Unequal stone courses give the stair nosings and treads separate shadows.
    for(int i=0;i<13;i++){
        float z=41.5f+i*.46f+(i>=7?1.7f:0.f);
        box("tile",.38,0,z+.23f,9.2,2.15*(i+1)/13,.46);
        box("sill",.38,2.15*(i+1)/13-.035,z,9.2,.035,.061);
        for(int j=-3;j<=3;j++)box("base",.38f+j*1.337f+(i%2)*.38f,2.15*(i+1)/13-.005,z+.216,.012,.008,.447);
    }
    box("tile",.38,0,45.57,9.2,2.15*7/13,1.7);
    box("tile",.38,0,53.34,9.2,2.15,8.34);
    for(int d:{-1,1}){
        box("grass",.38+d*21.6,0,53,33.94,1.74,11.4);
        float a=.38+d*4.63f,b=.38+d*38.57f;
        face("grass",{a,.14,42.2},{b,.14,42.2},{b,1.74,47.3},{a,1.74,47.3});
        box("trim",.38+d*21.6,0,42.15,33.94,.18,.27);
        box("metal",.38+d*21.6,0,41.75,33.94,.01,.29);
        for(int j=0;j<169;j++)box("base",.38+d*(4.7+.2*j),.01,41.75,.033,.01,.29);
        box("granite",.38+d*4.7,0,50.7,.24,1.86,16.2);
    }
}
void mainHall(){
    // Long stone-clad academic wing, recessed glazing, columned entrance.
    box("tile",-66.18,-.6,-10.5,37.7,16.32,62);
    for(int i=0;i<4;i++){
        float y=i*3.89f;
        box("sill",-47,y,-10.5,1,.93,62.7);
        box("tile",-66.17,y,20.6,39,.96,.8);
        box("glass",-66.17,y+.94,20.62,37.7,2.94,.5);
        for(int j=0;j<30;j++){
            float z=-40.05+j*2.04;
            box((i+j)%7?"glass":"lit",-47.11,y+.91,z,.53,2.94,2.02);
            box("metal",-46.79,y+.94,z+.99,.21,2.95,.066);
            box("metal",-46.79,y+3,z,.18,.07,2.05);
            if(j%3==0)box("tile",-46.68,y,z-.9,.6,3.9,.42);
            if(j<19)box("trim",-84.2+j*2,y+.94,20.92,.12,2.95,.15);
        }
    }
    box("trim",-66.1,15.62,-10.5,39.6,.73,63);
    box("tile",-45.4,4.8,-.4,4.6,.78,15.2);
    for(int i=-1;i<=1;i+=2)box("tile",-43.94,.4,i*6.6-.4,.85,4.5,.85);
    for(int i=0;i<4;i++)box("tile",-42.23-i*.38,0,-.4,.38,.15*(i+1),13.9);
    box("path",-45.3,0,-.4,3.35,.60,14);
    for(int i=-3;i<=3;i++){
        float z=-.4f+i*1.4f;
        box("glass",-46.41,.6,z,.38,3.65,1.31);
        box("metal",-46.17,.6,z+.66,.09,3.65,.085);
        box("trim",-46.17,3.55,z,.1,.077,1.33);
        box("metal",-46.17,.6,z,.1,.066,1.33);
        box("brass",-46.08,1.51,z+.43,.075,.86,.054);
    }
    // Horizontal blades, roof edge and balustrade on the main hall.
    for(float y:{8.09f,11.98f})for(int j=0;j<3;j++){
        box("inox",-46.48,y+2.63+j*.185,-10.5,.52,.047,62.21);
        box("inox",-66.12,y+2.63+j*.185,21.21,38.65,.047,.49);
    }
    for(int j=0;j<3;j++)box("trim",-46.49,15.9f+.31f*j,-10.5,.08,.042,62.7);
    for(int j=0;j<42;j++)box("metal",-46.49,15.87,-41.f+j*1.5,.045,.67,.045);
    box("sill",-43,4.7,-.4,.38,.15,15.2);
    for(int j=0;j<7;j++)box("lit",-44.16,4.77,-6.4+j*2,.59,.08,.59);
}
void landscape(){
    box("grass",3,-.31,0,84,.24,86);
    box("path",0,-.12,0,65,.12,70);
    for(int d:{-1,1}){
        box("trim",d*32.32,0,0,.33,.104,69);
        box("trim",0,0,d*34.83,64.6,.104,.33);
    }
    box("asphalt",0,-.08,38.25,99,.08,6.5);
    box("asphalt",-36,-.06,-3,7,.055,76);
    box("asphalt",39,-.06,-3,13,.055,76);
    box("asphalt",0,-.09,-38.25,81,.079,6.5);
    box("path",-43,0-.1,-10.15,7,.1,62.7);
    for(float x:{-39.22f,-32.8f})box("yellow",x,.002,0,.095,.008,70);
    for(float z:{35.32f,-35.32f,-41.19f})box("yellow",0,.002,z,65,.008,.11);
    box("chalk",0,.002,41.19,65,.008,.104);
    for(int d:{-1,1})for(int i=0;i<7;i++){
        box(i%2?"yellow":"chalk",.38+d*5.42,.011,35.5+i*.91,1.21,.014,.916);
    }
    // Crossing outside the library. The plaza edge is the painted red strip.
    for(int i=0;i<8;i++)box("chalk",-38.94+i*.82,.006,38.24,.408,.014,3.54);
    for(int i=0;i<8;i++){
        box("chalk",.38,.01,35.57+i*.75,7.48,.012,.39);
        box("trim",-38.7+i*.75,.004,-.4,.4,.01,4.8);
    }
    for(int d:{-1,1}){
        if(d<0)box("edgepaint",d*31.94,.001,0,1.11,.015,69.94);
        box("edgepaint",0,.001,d*34.5,64,.018,1);
    }
    for(auto &p:site)if(p.kind=="grass")for(size_t i=0;i<p.p.size();i++){
        P a=p.p[i],b=p.p[(i+1)%p.p.size()];
        face("base",{a.x,0,a.z},a,b,{b.x,0,b.z});
    }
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
    survey();landscape();hall();mainHall();south::create();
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
