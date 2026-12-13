// C++17. Read the included outlines.tsv and write a self-contained glTF 2.0 binary.
// Run on a little-endian machine. Coordinates: metres, east +X, up +Y, south +Z.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;

struct Point { double x,z; };
using Ring = vector<Point>;
using V = array<float,3>;
struct Vertex { V p, n; };
using Mesh = vector<Vertex>;
static_assert(sizeof(Vertex)==24);

double side(Point a,Point b,Point c) {
    return (b.x-a.x)*(c.z-a.z)-(b.z-a.z)*(c.x-a.x);
}
V at(Point p,float y) { return {float(p.x),y,float(p.z)}; }
void tri(Mesh& m,V a,V b,V c,V normal) {
    for (auto p:{a,b,c}) m.push_back({p,normal});
}

// Ear clipping for simple polygons. Normalize to positive area in the XZ plane.
// The top triangles are reversed so their normals point in the +Y direction.
void polygon(Mesh& m,Ring p,float top,bool solid) {
    double area=0;
    for (size_t i=0;i<p.size();++i) area+=side({0,0},p[i],p[(i+1)%p.size()]);
    if (area<0) reverse(p.begin(),p.end());
    if (p.size()<3 || abs(area)<1e-6) throw runtime_error("Empty or degenerate ring");
    if (solid) {
        for (size_t i=0;i<p.size();i++) {
            const auto a=p[i], b=p[(i+1)%p.size()];
            double dx=b.x-a.x, dz=b.z-a.z, len=hypot(dx,dz);
            if (len<1e-5) throw runtime_error("Repeated vertex");
            V normal{float(dz/len),0,float(-dx/len)};
            tri(m,at(a,0),at(a,top),at(b,top),normal);
            tri(m,at(a,0),at(b,top),at(b,0),normal);
        }
    }
    while (p.size()>2) {
        size_t n=p.size();
        for (size_t i=0;i<n;++i) {
            auto j=(i+1)%n, k=(i+2)%n;
            auto a=p[i], b=p[j], c=p[k];
            if (side(a,b,c)<1e-8) continue;
            bool blocked=false;
            for(size_t s=0;s<n;s++){
                if (s==i||s==j||s==k) continue;
                if (side(a,b,p[s])>=-1e-8 && side(b,c,p[s])>=-1e-8 &&
                    side(c,a,p[s])>=-1e-8) { blocked=true; break; }
            }
            if (blocked) continue;
            tri(m,at(c,top),at(b,top),at(a,top),{0,1,0});
            if (solid) tri(m,at(a,0),at(b,0),at(c,0),{0,-1,0});
            p.erase(p.begin()+j);
            break;
        }
        if (n==p.size()) throw runtime_error("Non-simple or degenerate outline");
    }
}

// The small grass offset prevents coplanar faces. It does not model terrain.
struct Layer { const char* rgb; float y; };
const map<string,Layer> layers{
    {"plaza",{"0.77,0.69,0.56",0}},
    {"grass",{"0.25,0.49,0.25",0.015f}},
    {"building",{"0.55,0.60,0.65",0}}
};
struct List {
    ostringstream out; int size=0;
    ostream& add() { if (size++) out<<','; return out; }
    string json() const { return "["+out.str()+"]"; }
};
string triple(V a) {
    ostringstream s;
    s<<setprecision(numeric_limits<float>::max_digits10)<<'['<<a[0]<<','<<a[1]<<','<<a[2]<<']';
    return s.str();
}
void word(ostream& f, uint32_t w) { f.write(reinterpret_cast<const char*>(&w),4); }
int main(int argc,char** argv) try {
    uint32_t test=1;
    if (*reinterpret_cast<unsigned char*>(&test)!=1) throw runtime_error("Requires little-endian");
    ifstream in(argc>1?argv[1]:"outlines.tsv");
    if (!in) throw runtime_error("Cannot open input TSV");
    List nodes,refs,meshes,accessors,materials,views;
    map<string,int> ids;
    for (auto [key,layer]:layers) {
        ids[key]=materials.size;
        materials.add()<<"{\"name\":"<<quoted(key)<<",\"pbrMetallicRoughness\":{\"baseColorFactor\":["
                       <<layer.rgb<<",1],\"metallicFactor\":0,\"roughnessFactor\":0.93}}";
    }
    Mesh data;
    string line;
    while (getline(in,line)) {
        if (line.empty() || line[0]=='#') continue;
        istringstream row(line);
        string id,type,name,hs,ls;
        for (auto col:{&id,&type,&name,&hs,&ls})
            if (!getline(row,*col,'\t')) throw runtime_error("Bad TSV row");
        Ring p;
        for (Point v; row>>v.x;) {
            if (!(row>>v.z) || !isfinite(v.x) || !isfinite(v.z))
                throw runtime_error("Invalid coordinate pair");
            p.push_back(v);
        }
        if (!row.eof()) throw runtime_error("Invalid coordinates");
        const bool solid=type=="building";
        const float h=stof(hs);
        if (solid && (!isfinite(h) || h<=0)) throw runtime_error("Missing building height");
        const auto layer=layers.at(type);
        size_t start=data.size();
        polygon(data,p,solid?h:layer.y,solid);
        const size_t count=data.size()-start;
        if (!count) throw runtime_error("Empty way "+id);
        V lo=data[start].p, hi=lo;
        for (size_t i=start;i<data.size();i++) for(int j=0;j<3;j++){
            lo[j]=min(lo[j],data[i].p[j]); hi[j]=max(hi[j],data[i].p[j]);
        }
        int mesh=meshes.size, accessor=accessors.size, view=views.size;
        views.add()<<"{\"buffer\":0,\"byteStride\":24,\"target\":34962,\"byteOffset\":"<<24*start
                   <<",\"byteLength\":"<<24*count<<'}';
        for (int offset:{0,12}) {
            auto& a=accessors.add();
            a<<"{\"bufferView\":"<<view<<",\"byteOffset\":"<<offset
             <<",\"componentType\":5126,\"count\":"<<count<<",\"type\":\"VEC3\"";
            if (!offset) a<<",\"min\":"<<triple(lo)<<",\"max\":"<<triple(hi);
            a<<'}';
        }
        meshes.add()<<"{\"primitives\":[{\"attributes\":{\"POSITION\":"<<accessor<<",\"NORMAL\":"
                    <<accessor+1<<"},\"material\":"<<ids.at(type)<<"}]}";
        refs.add()<<mesh;
        if (name.empty()) name=type+"_"+id;
        auto& node=nodes.add();
        node<<"{\"name\":"<<quoted(name)<<",\"mesh\":"<<mesh<<",\"extras\":{\"way\":"<<quoted(id)
            <<",\"kind\":"<<quoted(type);
        if (solid) node<<",\"heightSource\":"<<quoted("osm")<<",\"heightM\":"<<h;
        node<<"}}";
    }
    if (data.empty()) throw runtime_error("No geometry");
    const uint32_t bytes=uint32_t(data.size()*24);
    string json=R"({"asset":{"version":"2.0","generator":"DGU outline test C++17","copyright":"Map data (c) OpenStreetMap contributors, ODbL 1.0 https://www.openstreetmap.org/copyright"},"scene":0,"scenes":[{"nodes":)"
        +refs.json()+"}],\"nodes\":"+nodes.json()+",\"meshes\":"+meshes.json()+",\"materials\":"+materials.json()
        +",\"accessors\":"+accessors.json()+",\"bufferViews\":"+views.json()+",\"buffers\":[{\"byteLength\":"+to_string(bytes)+"}]}";
    while(json.size()%4) json+=' ';
    ofstream f(argc>2?argv[2]:"geometry-check.glb",ios::binary);
    f.exceptions(ios::failbit|ios::badbit);
    f<<"glTF"; word(f,2); word(f,uint32_t(28+json.size()+bytes));
    word(f,uint32_t(json.size())); f<<"JSON"<<json;
    word(f,bytes); word(f,0x004e4942); f.write(reinterpret_cast<const char*>(data.data()),bytes);
    f.close();
    cout<<nodes.size<<" objects, "<<data.size()/3<<" triangles"<<endl;
    return 0;
} catch (const exception& e) {
    cerr<<e.what()<<endl;
    return 1;
}
