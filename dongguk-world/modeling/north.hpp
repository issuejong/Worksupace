#pragma once
// Facades observed from the campus drive. The footprints come from paths.tsv.
// Dimensions above the footprint and the position of the Q door are interpretive.
namespace north {
Wall edge(int id,int i){
  auto& p=survey[id].p;
  return Wall(p[i],p[(i+1)%p.size()],id==16||id==17?1:-1);
}
// Recesses, metal mullions, operable lights and sills share one plane on
// distant walls. Projecting bars are reserved for the walking side.
void windowBand(Wall w,float l,float r,float y,float h,int n,bool detail){
  w.plane("slate",l,r,y,y+h,.04);
  float dx=(r-l)/n;
  for(int k=0;k<n;k++){
    float a=l+k*dx;
    w.plane((k+int(w.a.x+y))%7?"glass":"lightPane",a+.047,a+dx-.047,y+.065,y+h-.065,.065);
    if(detail){
      w.bar("aluminum",a-.026,a+.026,y,y+h,.024,.121);
      if(k%3==1)w.plane("inox",a+.03,a+dx-.03,y+.29*h,y+.29*h+.05,.092);
    }
  }
  if(detail){
    w.bar("sill",l-.08,r+.08,y-.09,y+.02,-.012,.21);
    w.bar("slate",l-.035,r+.035,y+h-.02,y+h+.08,0,.174);
    w.bar("inox",r-.03,r+.03,y,y+h,.02,.12);
    w.plane("inox",l,r,y+.71*h,y+.71*h+.051,.103);
  }
}
void envelope(int id,float top,const string& mat,int rows){
  cap(survey[id].p,top,"roof");
  for(int i=0;i<(int)survey[id].p.size();i++){
    Wall w=edge(id,i);
    w.plane(mat,0,w.l,-38,top,0);
    w.bar("sill",-.036,w.l+.036,top-.18,top+.02,-.18,.195);
    if(w.l<3.1||(id==15&&i>=1&&i<=11)||(id==16&&i==5)||(id==17&&i>=3))continue;
    int n=max(1,int(w.l/(id==18?4.08f:6.75f)));
    float pitch=w.l/n;
    for(int j=0;j<n;j++){
      for(int f=0;f<rows;f++){
        float y=top-3.23-f*3.84;
        windowBand(w,j*pitch+.34,(j+1)*pitch-.34,y,1.97,max(2,int(pitch/1.21)),false);
        if(id==18)w.plane("metal",j*pitch+.35,(j+1)*pitch-.35,y+1.26,y+1.32,.082);
      }
      if(id==18&&w.l>6)w.bar("enamel",j*pitch,j*pitch+.24,top-rows*3.84,top-.16,-.01,.29);
    }
  }
}
void blades(Wall w,float l,float r,float y,int count){
  for(int k=0;k<count;k++){
    float t=y+k*.407;
    w.bar("seafoam",l,r,t,t+.104,.18,.68);
    w.plane("enamel",l,r,t+.075,t+.108,.692);
  }
  int n=max(1,int((r-l)/2.6f));
  for(int j=0;j<=n;j++){
    float d=l+(r-l)*j/n;
    w.bar("inox",d-.027,d+.027,y-.18,y+count*.407,.14,.54);
  }
}
void information(){
  envelope(15,-8.17,"brick",4);
  for(int i=1;i<=8;i++){
    auto w=edge(15,i);
    w.bar("panel",-.075,w.l+.075,-8.74,-8.19,-.1,.35);
    windowBand(w,.025,w.l-.025,-10.67,1.92,max(3,int(w.l/1.05)),true);
    blades(w,-.065,w.l+.065,-10.34,4);
    w.bar("panel",-.03,w.l+.03,-10.96,-10.69,-.05,.31);
    if(i<5){
      for(int j=0;j<4;j++){
        float m=w.l*(.14f+.24f*j);
        windowBand(w,m-.315,m+.315,-13.99,1.73,1,true);
      }
    }else windowBand(w,.73,w.l-.73,-14.13,1.88,max(2,int(w.l/1.3)),true);
    windowBand(w,.22,w.l-.22,-18.64,3.58,max(3,int(w.l/1.24)),true);
    if(i!=5)blades(w,.085,w.l-.085,-18.36,8);
    w.bar("retaining",0,w.l,-24,-19.12,-.03,.12);
    w.bar("inox",0,w.l,-7.54,-7.495,-.28,-.23);
    for(float a=.25;a<w.l;a+=1.37)w.bar("inox",a,a+.034,-8.18,-7.5,-.28,-.22);
    if(i>2&&i<8){
      for(int k=0;k<3;k++)planters.push_back(w.at((k+.45)*w.l/3,-8.2,-1.95));
    }
  }
  // Parallel parking on the downhill side follows the elevation of the lane.
  const auto& lane=road[11];
  P delta=sub(lane.d,lane.a);
  float length=hypot(delta.x,delta.z);
  for(float t:{.21f,.42f,.79f}){
    auto centre=between(between(lane.a,lane.b,.143f),between(lane.d,lane.c,.143f),t);
    parked(centre.x,centre.z,1,t<.3?"graphite":t>.65?"silverCar":"pearl",centre.y,atan2(delta.z,delta.x),delta.y/length);
  }
  auto corner=edge(15,9);
  corner.bar("panel",0,corner.l,-21,-8.23,-.02,.22);
  curtain(corner,.23,corner.l-.24,-20.41,-8.75,5,10,.28,false);
  for(float y:{-16.72f,-12.7f})corner.bar("panel",0,corner.l,y,y+.62,.22,.52);
  corner.bar("metal",-.055,corner.l,-17.36,-16.65,.27,.63);
  face("sunflower",corner.at(0,-17.35,.49),corner.at(corner.l,-17.35,.49),
    corner.at(corner.l,-17.92,2.04),corner.at(0,-17.92,2.04));
  corner.bar("sunflower",0,corner.l,-18.14,-17.91,1.98,2.05);
  for(float a:{.17f,corner.l-.17f})corner.bar("metal",a,a+.058,-20.55,-17.93,1.89,1.95);
  auto w=edge(15,10);
  w.bar("cast",0,w.l,-20.76,-8.21,-.04,.14);
  for(int j=0;j<6;j++){
    float x=2.04+j*1.89;
    w.bar("slate",x,x+.47,-15.43,-11.44,.14,.18);
    w.plane("smokePane",x+.04,x+.41,-15.4,-11.46,.185);
    w.bar("cast",x-.06,x+.024,-15.6,-11.28,.11,.37);
    w.bar("inox",x,x+.47,-13.31,-13.23,.18,.29);
  }
  w.bar("pale",0,w.l,-21,-20.455,.05,3.53);
  for(float d=.37;d<w.l;d+=1.19)w.bar("sill",d,d+.089,-20.46,-20.447,.15,3.52);
  curtain(w,.38,w.l-.33,-20.43,-16.62,12,3,.26,false);
  vestibule(w,7.11,-20.45,5.24,.49,4);
  w.bar("slate",.02,w.l,-16.89,-16.28,.11,3.11);
  w.bar("aluminum",0,w.l,-16.78,-16.25,3.06,3.31);
  for(float s=.28;s<w.l;s+=.36)w.bar("inox",s,s+.036,-16.87,-16.26,3.25,3.37);
  for(float s:{.58f,3.62f,10.49f,13.31f}){
    w.bar("inox",s-.13,s+.13,-20.51,-16.8,2.86,3.12);
    w.bar("base",s-.19,s+.19,-20.5,-20.23,2.8,3.17);
    auto p=w.at(s,0,2.99);obstacles.push_back({p.x-.17f,p.x+.17f,p.z-.17f,p.z+.17f});
  }
  for(int i=0;i<6;i++)w.bar("warm",1+i*2.27,1.64+i*2.27,-16.94,-16.88,1.47,1.83);
  auto fin=edge(15,11);
  fin.bar("cast",0,fin.l,-23,-8.21,-.04,.1);
  // The lower entrance, facing across the narrow gap between the two halls.
  envelope(16,-18.12,"brick",4);
  auto q=edge(16,5);
  float y=-22.35,m=10.8;
  for(int i=0;i<6;i++){
    float l=.69+i*4.43;
    if(i!=2&&i!=3)windowBand(q,l,l+3.04,y+.88,1.81,3,true);
  }
  q.bar("retaining",0,q.l,y-.65,y+.22,0,.17);
  q.bar("cast",m-2.93,m+2.93,y+3.21,y+3.85,-.04,.96);
  for(float k:{-2.78f,2.78f})q.bar("cast",m+k-.15,m+k+.15,y-.21,y+3.4,-.08,.96);
  vestibule(q,m,y,5.19,.32,4);
  q.bar("cedar",m-3.55,m-2.62,y,y+2.34,.77,1.02);
  q.bar("panel",m-3.56,m-2.61,y+2.03,y+2.39,.762,1.03);
  q.bar("slate",m-3.64,m-2.54,y,y+.08,.47,1.19);
  for(float d:{m-3.08f,m-2.78f,m+2.78f}){
    P p=q.at(d,0,.84);
    obstacles.push_back({p.x-.29f,p.x+.29f,p.z-.29f,p.z+.29f});
  }
  for(float l:{m-1.95f,m+1.95f}){
    q.plane("enamel",l-.167,l+.167,y+.57,y+.98,.37);
    q.plane("libraryPane",l-.12,l+.12,y+.66,y+.92,.386);
    q.plane("enamel",l-.074,l+.074,y+.72,y+.85,.39);
  }
  for(float d:{m-2.54f,m+2.54f}){
    q.bar("inox",d-.055,d+.055,y+.09,y+3.17,.36,.47);
    q.bar("slate",d-.053,d+.053,y+1.36,y+1.57,.47,.526);
  }
  q.bar("inox",m-2.68,m+2.68,y+2.72,y+2.84,.365,.47);
  q.bar("inox",m-2.65,m+2.65,y+.02,y+.074,.19,.59);
}
void student(){
  envelope(17,-.57,"buff",6);
  // A faceted stair tower with an enlarged lantern, offset from the main wall.
  vector<P> crown;
  for(int i=3;i<=8;i++)crown.push_back(survey[17].p[i]);
  cap(crown,2.87,"slate");
  for(int i=3;i<8;i++){
    auto w=edge(17,i);
    w.bar("rose",-.04,w.l+.04,-25,2.66,-.02,.21);
    curtain(w,w.l*.264,w.l*.736,-20.24,-.32,2,14,.25,false);
    for(float x:{w.l*.264f,w.l*.736f})
      w.bar("buff",x-.109,x+.109,-20.53,-.15,.19,.52);
    w.bar("rose",-.25,w.l+.25,-.34,.19,-.15,.73);
    w.bar("panel",-.25,w.l+.25,-.14,-.046,.69,.78);
    w.bar("rose",-.31,w.l+.31,.19,2.64,-.1,.59);
    w.bar("slate",.71,w.l-.71,.65,2.12,.57,.79);
    for(int j=0;j<4;j++){
      float a=.76+(w.l-1.52)/4*j;
      w.plane("smokePane",a,a+(w.l-1.52)/4-.066,.71,2.05,.81);
    }
    w.bar("roof",-.57,w.l+.57,2.63,2.86,-.26,1.15);
    w.bar("sill",-.57,w.l+.57,2.82,2.94,-.26,1.17);
  }
  Wall link(crown.back(),crown.front());
  link.plane("rose",0,link.l,-.62,2.86,0);
  auto w=edge(17,9),v=edge(17,8);
  for(auto a:{v,w}){
    a.bar("rose",-.052,a.l+.054,-.97,-.53,0,.31);
    a.bar("retaining",0,a.l,-25,-20.2,0,.14);
    for(float x:{.07f,a.l-.27f})a.bar("rose",x,x+.19,-20.22,-.84,0,.28);
    for(int j=0;j<4;j++){
      float y=-15.37+3.72*j;
      if(a.l>7){
        windowBand(a,1.16,6.76,y,1.89,5,true);
        windowBand(a,7.96,13.46,y,1.89,5,true);
      }else windowBand(a,1.13,3.34,y,1.76,2,true);
      a.bar("rose",.14,a.l-.14,y-.31,y-.21,0,.145);
    }
  }
  curtain(v,.29,v.l-.24,-20.32,-16.53,3,3,.21,false);
  curtain(w,.4,w.l-.45,-20.34,-16.52,13,3,.21,false);
  vestibule(w,4.62,-20.31,5.69,.422,4);
  w.bar("slate",.31,9.23,-16.96,-16.14,.29,3.04);
  w.bar("enamel",.31,9.23,-16.85,-16.11,2.98,3.11);
  for(int j=0;j<2;j++)w.bar("granite",.32,9.25,-21,-20.31-j*.096,0,1.59+j*.43);
  w.bar("slate",9.48,13.68,-19.95,-17.61,.3,.59);
  for(int j=0;j<6;j++){
    float a=9.62+j*.66;
    w.plane(j%2?"enamel":"ochre",a,a+.586,-18.79,-17.74,.62);
    w.plane(j%3?"panel":"seafoam",a,a+.586,-19.83,-18.88,.62);
    for(float y:{-19.08f,-17.95f}){
      w.plane(j%3?"slate":"edgepaint",a+.06,a+.442,y,y+.066,.635);
      for(int row=0;row<5;row++){
        float h=y-.104-row*.074;
        w.plane("base",a+.06,a+(row%2?.356:.51),h,h+.018,.636);
      }
    }
  }
  // Parking bays face the frontage and leave a pedestrian strip at the canopy.
  for(int j=0;j<4;j++){
    float t=-145.9f+j*2.61f;
    box("chalk",-193.59,-20.508,t,5.12,.018,.083);
    for(float offset:{.71f,1.95f})box("wheelstop",-195.48,-20.51,t+offset,.18,.107,.79);
    if(j!=2)parked(-193.57,t+1.305,1,j?"pearl":"silverCar",-20.51);
  }
  for(int j=0;j<5;j++){
    float t=-142.85f+j*2.59f;
    box("chalk",-184.71,-20.493,t,4.86,.016,.083);
  }
}
void field(){
  auto& pitch=survey[26].p;
  cap(pitch,-12.5,"sand");
  for(int i=0;i<(int)pitch.size();i++){
    auto w=edge(26,i);
    w.plane("retaining",0,w.l,-24,-12.49,0);
    if(i<9||i>14)continue;
    for(int j=0;j<5;j++){
      float d=.76*j;
      w.bar("retaining",-.07*j,w.l+.07*j,-15,-12.19+j*.364,d,d+.77);
      w.bar("sandstone",-.07*j,w.l+.07*j,-12.24+j*.364,-12.13+j*.364,d-.03,d+.795);
    }
  }
  auto store=edge(28,2);
  for(float d=.15;d<store.l;d+=.31)store.bar("cedar",d,d+.112,-12,-6.5,.04,.22);
}
void buildings(){
  information();student();
  envelope(18,5.38,"enamel",7);
  envelope(19,-4.8,"cast",5);
  envelope(27,5.6,"sandstone",2);
  envelope(28,-6.42,"cedar",1);
  field();
}
}
