#pragma once
// Independent architectural studies, in local metres. The survey fixes the
// plan. Bay widths, head heights, screen positions and grades are estimates.
void curtain(const Wall& w,float l,float r,float low,float high,int cols,int rows,float depth,bool bands=true){
  float dx=(r-l)/cols,dy=(high-low)/rows;
  w.plane("metal",l,r,low,high,depth-.03);
  for(int i=0;i<cols;i++){
    for(int j=0;j<rows;j++){
      float x=l+dx*i,y=low+dy*j;
      bool opaque=bands&&(j%4==2);
      w.plane(opaque?"seafoam":(i*23+j*7)%9==0?"lightPane":"smokePane",
          x+.025,x+dx-.025,y+.021,y+dy-.02,depth);
    }
  }
  for(int i=0;i<=cols;i++){
    float t=l+dx*i;
    w.bar("slate",t-.042,t+.042,low-.035,high+.035,depth-.009,depth+.027);
    w.bar("inox",t-.023,t+.023,low-.035,high+.035,depth+.024,depth+.105);
  }
  for(int j=0;j<=rows;j++){
    float y=low+j*dy;
    w.bar("slate",l-.026,r+.026,y-.043,y+.043,depth-.011,depth+.018);
    w.bar("inox",l-.026,r+.026,y-.024,y+.024,depth+.016,depth+.091);
  }
}
void vestibule(const Wall& w,float mid,float y,float width,float depth,int doors){
  const float start=mid-width*.5f,dx=width/doors;
  w.bar("metal",start-.12,start+width+.12,y,y+3.16,depth-.13,depth);
  for(int j=0;j<doors;j++){
    float x=start+dx*j;
    w.plane("smokePane",x+.028,x+dx-.028,y+.1,y+3.06,depth+.016);
    w.bar("inox",x-.035,x+.035,y,y+3.16,depth,depth+.106);
    w.bar("inox",x,x+dx,y+.05,y+.154,depth,depth+.095);
    w.bar("enamel",x,x+dx,y+1.05,y+1.135,depth+.027,depth+.034);
    float k=j%2?x+.132:x+dx-.132;
    w.bar("inox",k-.019,k+.019,y+.77,y+1.84,depth+.13,depth+.176);
    for(float h:{.82f,1.76f})w.bar("inox",k-.017,k+.017,y+h,y+h+.043,depth+.04,depth+.14);
  }
  w.bar("inox",start+width-.035,start+width+.035,y,y+3.16,depth,depth+.106);
  w.bar("metal",start-.25,start+width+.25,y+3.11,y+3.29,depth-.06,depth+.71);
  w.bar("inox",start-.25,start+width+.25,y+3.25,y+3.33,depth-.01,depth+.72);
}
// A rectangular soffit with an actual opening. Radial strips meet the four
// corners so daylight and shadows also pass through the center of the slab.
void oculus(float x,float z,float hx,float hz,float rad,float y,float top){
  auto pt=[&](int i,float h,bool outer){
    float a=6.283185307f*i/64,dx=cos(a),dz=sin(a);
    float r=outer?1/max(abs(dx),abs(dz)):1;
    return P{x+dx*r*(outer?hx:rad),h,z+dz*r*(outer?hz:rad)};
  };
  for(int i=0;i<64;i++){
    face("enamel",pt(i,y,false),pt(i+1,y,false),pt(i+1,y,true),pt(i,y,true));
    face("sill",pt(i,top,false),pt(i+1,top,false),pt(i+1,top,true),pt(i,top,true));
    face("panel",pt(i,top,false),pt(i+1,top,false),pt(i+1,y,false),pt(i,y,false));
    face("panel",pt(i,top,true),pt(i+1,top,true),pt(i+1,y,true),pt(i,y,true));
  }
}
void library(){
  const auto& p=survey[0].p;
  Wall east(p[11],p[10]),north(p[0],p[11]),south(p[9],p[10],-1);
  // Tall translucent ribbed top storey above flush, teal glazing.
  for(auto w:{east,north,south}){
    float a=w.l>60?8.2:0;
    w.bar("panel",a,w.l,7.34,8.36,.02,.44);
    w.bar("fluted",a,w.l,8.36,12.54,.06,.388);
    w.bar("inox",a,w.l,12.5,12.69,.14,.52);
    for(int i=0;i<int((w.l-a)/1.36);i++)
      w.bar("inox",a+i*1.36,a+i*1.36+.043,8.36,12.54,.388,.431);
  }
  curtain(east,9.1,64.94,.29,7.39,38,7,.27);
  for(int k=0;k<4;k++){
    float s=14+13.2*k;
    east.bar("panel",s,s+3.3,-.98,7.53,.32,.482);
    for(int i=0;i<2;i++)east.plane("smokePane",s+.92,s+1.62,1.12+3.98*i,1.79+3.98*i,.514);
  }
  curtain(north,.21,north.l-.12,-2.49,7.39,28,8,.27,false);
  curtain(south,.21,south.l-.12,.14,7.39,13,6,.27);
  north.bar("panel",2.3,5,-3.3,7.53,.33,.47);
  for(int i=0;i<12;i++)north.bar("slate",10.11,12.78,1.54+i*.47,1.64+i*.47,.39,.81);
  // A continuous row of sloped skylights between the stone wall and pines.
  for(int i=0;i<34;i++){
    float z=47+i*1.47f,t=z+1.46f;
    float a=-60.3+(z-40)*.044f,b=a+.064f;
    auto pt=[&](float x,float z,float f,float y){return P{x+f*2.84f,rise(z)+1.55f-f*1.12f+y,z};};
    face("lightPane",pt(a,z,0,0),pt(b,t,0,0),pt(b,t,1,0),pt(a,z,1,0));
    for(int j=0;j<3;j++){
      float f=j*.49;
      face("inox",pt(a,z,f,.02),pt(b,t,f,.02),pt(b,t,f+.018,.02),pt(a,z,f+.018,.02));
    }
    face("inox",pt(a,z,0,.028),pt(a,z+.055,0,.028),pt(a,z+.055,1,.028),pt(a,z,1,.028));
    face("panel",pt(a,z,1,0),pt(b,t,1,0),pt(b,t,1,-.8),pt(a,z,1,-.8));
  }
  // Portal set back within a square colonnade. The strip behind the right
  // column remains open towards the stair which runs past the little pavilion.
  Wall entry({-60.315f,0,33.26f},{-60.315f,0,44.92f});
  box("panel",-60.83,-.35,38.22,1,8.35,9.83);
  curtain(entry,.07,11.59,.03,7.91,9,6,.14,false);
  // Green spandrels and the darker wrap of glazing behind the stone reveal.
  for(int i=0;i<9;i++){
    float l=.07f+i*1.28f;
    entry.plane("libraryPane",l+.042,l+1.238,5.326,6.555,.156);
    if(i<3||i>7)entry.plane("libraryPane",l+.042,l+1.238,2.705,3.91,.156);
  }
  box("panel",-56.92,0,33.396,7.31,7.84,.37);
  for(int j=0;j<6;j++){
    float x=-60.11f+j*1.37f;
    box("sill",x,0,33.61,.018,7.72,.014);
  }
  vestibule(entry,5.17,0,5.96,.29,4);
  box("panel",-57.05,-.55,44.8,9.16,13.1,1.02);
  for(float h:{1.42f,5.24f,9.79f}){
    box("sill",-52.46,h,44.81,.082,.86,.779);
    box("metal",-52.416,h+.065,44.81,.05,.718,.654);
    box("glass",-52.38,h+.106,44.81,.025,.628,.565);
  }
  box("panel",-53.24,-.55,33.39,1.08,13.53,1.13);
  box("inlay",-52.664,0,33.39,.12,2.07,1.12);
  box("inlay",-53.35,.03,33.971,1.12,2.04,.041);
  // Cast relief suggested by staggered bronze bands and incised channels.
  for(int j=0;j<18;j++){
    float base=33.39f+.18f*sin(.27f*j);
    box("brass",-52.589,.091+j*.104,base,.043,.036,.497);
    box("metal",-52.59,.078+j*.104,base,.038,.014,.461);
  }
  oculus(-56.84,39.07,4.13,6.24,2.66,7.75,8.91);
  box("panel",-52.85,7.62,39.07,.46,1.38,12.78);
  box("inox",-52.591,8.93,39.07,.096,.09,12.808);
  box("slate",-52.603,8.852,39.07,.07,.035,12.779);
  for(float z:{34.37f,37.23f}){
    box("panel",-60.75,8.9,z,1.63,3.44,2.86);
    box("inox",-59.91,9.57,z,.104,.92,.89);
    box("glass",-59.842,9.63,z,.051,.798,.786);
  }
  for(float z:{35.24f,38.17f,41.13f,43.49f}){
    for(float x:{-55.21f,-57.89f}){
      if(hypot(x+56.84f,z-39.07f)<2.81f)continue;
      box("sill",x,7.736,z,.119,.02,.119);
    }
  }
  box("inox",-53.23,12.77,39.07,.63,.58,12.45);
  box("inox",-57.07,12.77,33.31,8.31,.58,.68);
  box("panel",-57.07,12.52,44.83,8.56,.81,1.06);
  for(int i=0;i<6;i++)box("inox",-57.08,12.86,34.83+1.62*i,7.48,.17,.14);
  for(int i=0;i<2;i++)box("slate",-56.13-i*2.17,12.95,39.14,.119,.11,11.45);
  for(float z:{34.26f,43.76f})for(int i=0;i<4;i++)box("warm",-54-i*1.82,7.718,z,.28,.035,.28);
  // The paved apron meets the asphalt on the east.
  box("flagstone",-55.1,-.04,38.78,9.78,.06,15.56);
  box("slate",-59.59,.027,38.35,2.23,.019,6.39);
  for(int i=0;i<4;i++){
    float z=32.03+2.19*i;
    auto pt=[&](int i,float y,float r){
      float a=6.2831853f*i/16;
      return P{-50.39f+r*cos(a),y,z+r*sin(a)};
    };
    for(int j=0;j<16;j++){
      face("sill",pt(j,0,.199),pt(j+1,0,.199),pt(j+1,.53,.185),pt(j,.53,.185));
      face("inox",pt(j,.43,.19),pt(j+1,.43,.19),pt(j+1,.465,.19),pt(j,.465,.19));
      tri("enamel",pt(j,.53,.185),pt(j+1,.53,.185),{-50.39,.53,z});
    }
    obstacles.push_back({-50.6,-50.18,z-.21f,z+.21f});
  }
  // Timber pavilion alongside the main approach.
  box("cedar",-65.33,-.11,25.91,8.75,3.97,6.69);
  box("slate",-65.33,3.63,25.91,9.18,.36,6.96);
  box("red",-65.33,3.54,25.91,9.23,.12,6.98);
  box("awning",-60.478,3.29,26.19,1.043,.096,6.043);
  box("awning",-59.948,3.196,26.19,.068,.162,6.043);
  box("awning",-65.008,3.29,29.646,9.15,.118,.781);
  for(float side:{-1.f,1.f}){
    float z=25.91f+3.58f*side;
    face("roofRose",{-70,3.98,z},{-60.59,3.98,z},{-60.59,4.87,25.91},{-70,4.87,25.91});
    float x=-65.33f+4.37f*side;
    tri("cedar",{x,3.93,22.33},{x,3.93,29.49},{x,4.87,25.91});
    face("red",{-60.595,3.87,z},{-60.595,4.02,z},{-60.595,4.91,25.91},{-60.595,4.76,25.91});
    for(int j=0;j<21;j++){
      float t=-69.93f+.46f*j;
      face("slate",{t,3.99,z},{t+.046f,3.99,z},{t+.046f,4.89,25.91},{t,4.89,25.91});
    }
  }
  curtain(Wall({-60.97,0,23.88},{-60.97,0,28.84}),0,4.93,.55,3.25,4,1,.23,false);
  curtain(Wall({-69.56,0,29.29},{-61.25,0,29.29},-1),0,8.29,.71,3.15,7,1,.06,false);
  for(int i=0;i<3;i++)box("terracotta",-60.3-i*.29,0,26.63,.29,.11*(i+1),4.02);
  for(int i=0;i<4;i++){
    float z=23.88+1.2325*i;
    box("libraryPane",-60.72,.698,z+.618,.033,.59,1.142);
    box("inox",-60.617,1.293,z+.618,.071,.049,1.192);
  }
}

void engineering(){
  const auto& p=survey[1].p;
  // Pildong-ro elevation. Offset banks of ochre sun screens are separated by
  // pale fins and occasional cool lilac bays. Open slats cast individual shadows.
  auto screens=[](const Wall& w,int floors,bool full){
    int cols=max(1,int(round(w.l/4.12)));
    float bay=w.l/cols;
    for(int i=0;i<cols;i++){
      float start=i*bay;
      float bot=5.4-floors*3.9;
      w.bar("enamel",start-.1,start+.1,bot,5.81,.1,.886);
      for(int row=0;row<floors;row++){
        float y=1.5-row*3.9;
        if(!full&&row>1)continue;
        if(!full && i%5==2)continue;
        int seed=(i*19+row*29+7)%23;
        if(seed==2||seed==13||seed==7)continue;
        float l=start+.27+(i%2?.0:bay*.50f),r=l+bay*.358;
        string color=(seed==1||seed==14)?"lilac":"ochre";
        for(float f:{l,r})w.bar(color,f-.043,f+.043,y-.04,y+3.89,.47,.85);
        for(int j=0;j<20;j++){
          float t=y+.064+j*.194;
          w.bar(color,l,r,t,t+.072,.51,.82);
        }
      }
    }
  };
  for(int j:{6,7,8})screens(Wall(p[j],p[(j+1)%p.size()],-1),10,true);
  screens(Wall(p[2],p[3],-1),3,false);
  screens(Wall(p[0],p[1],-1),5,false);
  // The uphill vestibule is estimated. Recess the door between blade walls.
  Wall entry({-124.09f,0,28.3f},{-124.09f,0,40.77f});
  curtain(entry,.24,12.2,-2.4,5.38,9,6,.59,false);
  vestibule(entry,5.79,-2.4,5.75,.85,4);
  for(float t:{1.15f,10.47f}){
    entry.bar("enamel",t-.29,t+.29,-2.41,5.71,.4,2.37);
    entry.bar("slate",t-.31,t+.31,-2.4,-2.1,.4,2.39);
    obstacles.push_back({-123.98f,-121.72f,28.01f+t,28.59f+t});
  }
  for(float a:{.405f,8.78f}){
    entry.bar("ochre",a,a+.08,1.68,5.44,.84,1.21);
    entry.bar("ochre",a+1.36,a+1.44,1.68,5.44,.84,1.21);
    for(int j=0;j<22;j++)entry.bar("ochre",a,a+1.44,1.73+j*.166,1.80+j*.166,.88,1.18);
  }
  entry.bar("slate",.61,11.08,.88,1.57,.61,2.63);
  entry.bar("inox",.55,11.14,1.55,1.68,.62,2.74);
  for(int k=0;k<6;k++)entry.bar("warm",2.28+1.31*k,2.66+1.31*k,.83,.89,1.91,2.08);
  box("slate",-122.5,-2.392,34.1,1.25,.023,5.61);
  for(int j=0;j<18;j++)box("yellow",-121.6+j*.32,-2.386,34.38,.303,.014,.31);
  for(int j=0;j<5;j++){
    box("inox",-142+j*2.2,5.67,37,1.82,1.15,2.83);
    for(int k=0;k<5;k++)box("metal",-142+j*2.2,5.78+k*.18,35.56,1.56,.08,.07);
  }
  // Upper terrace overlooking the lower campus.
  box("cast",-91,-3.46,25.87,24.8,1.34,.64);
  for(int j=0;j<16;j++){
    float x=-103.6+j*1.56;
    box("lightPane",x,-2.13,25.73,1.52,.87,.045);
    box("inox",x+.751,-2.23,25.74,.049,.97,.064);
  }
}
void dining(){
  const auto& p=survey[2].p;
  Wall west(p[0],p[1],-1);
  // The glazing is concentrated at the corner. Long expanses of bare
  // concrete with form tie holes replace the repetitive library fenestration.
  west.bar("cast",-.06,west.l,3.08,15.18,.01,.20);
  curtain(west,1.48,12.17,3.24,13.99,7,9,.24);
  vestibule(west,10.7,3.1,2.42,.33,2);
  west.bar("slate",9.14,12.34,6.14,6.66,.37,1.23);
  west.bar("base",12.2,19.37,3.07,3.45,.2,.31);
  curtain(west,19.48,24.8,4.14,14.06,4,8,.27);
  for(int i=0;i<17;i++){
    west.bar("slate",19.48,24.8,7.39+i*.14,7.47+i*.14,.32,.44);
  }
  for(float a:{.51f,18.83f,25.31f}){
    west.bar(a>18&&a<20?"ochre":"inox",a,a+.092,3.17,15.14,.21,.32);
    for(int i=0;i<6;i++)west.bar("slate",a-.027,a+.126,3.72+i*1.99,3.768+i*1.99,.16,.33);
  }
  Wall front(p[0],p.back());
  curtain(front,.62,6.28,3.2,6.68,4,2,.26,false);
  vestibule(front,3.35,3.1,4.22,.37,4);
  // Rounded canopy curves around the corner above the recessed doors.
  for(int i=0;i<32;i++){
    auto at=[](int k,float y){
      float a=3.14159265f*k/32;
      return P{-18.3f-3.57f*cos(a),y,132.25f-2.07f*sin(a)};
    };
    auto a=at(i,6.37),b=at(i+1,6.37);
    face("inox",a,b,at(i+1,7.12),at(i,7.12));
    tri("inox",a,b,{-18.3,6.37,132.25});
    tri("inox",at(i,7.12),at(i+1,7.12),{-18.3,7.12,132.25});
  }
  front.bar("cast",0,.71,6.99,15.17,.1,.37);
  for(int j=0;j<4;j++){
    front.plane("smokePane",1.1+j*1.4,1.54+j*1.4,12.4,13.99,.23);
  }
  // Short tactile strip along the tile court at the stair entrance.
  for(int i=0;i<11;i++){
    float x=-25.78f+i*.304f;
    box("ochre",x,3.103,129.42,.296,.011,.304);
    for(int k=0;k<4;k++)box("yellow",x,3.114,129.315+.07*k,.264,.007,.019);
  }
  // Raised circular gallery wrapping the northern stair.
  for(int j=15;j<=20;j++){
    Wall w(p[j+1],p[j]);
    curtain(w,.14,w.l-.14,3.42,13.77,max(2,int(round(w.l/1.58))),8,.18);
    w.bar("cast",0,w.l,7.27,8.08,.23,.44);
  }
  for(int j=0;j<48;j++){
    auto curve=[](int k,float y,float r){
      float t=-1.28f+2.56f*k/48;
      return P{1.48f+r*sin(t),y,143.96f-r*cos(t)};
    };
    float a=10.55,b=14.8;
    face("cast",curve(j,a,23.51),curve(j+1,a,23.51),curve(j+1,b,23.51),curve(j,b,23.51));
    face("cast",curve(j,b,23.14),curve(j+1,b,23.14),curve(j+1,a,23.14),curve(j,a,23.14));
    for(float y:{a,b})face("cast",curve(j,y,23.51),curve(j+1,y,23.51),curve(j+1,y,18.35),curve(j,y,18.35));
    if(j%3==0)face("base",curve(j,a,23.41),curve(j,a,18.35),curve(j,a-.25,18.35),curve(j,a-.25,23.41));
  }
  Wall landing({-14.39f,0,127.55f},{-12.49f,0,127.55f},-1);
  vestibule(landing,.94,7.1,1.54,.03,2);
}
void serviceLane(){
  const auto& s=survey[3].p;
  Wall west(s[5],s[0],-1);
  // Four rows above the uphill court. Match the upper two rows to the
  // deep vertical fins, and put a guard across each low window.
  constexpr float base=3.10f,pitch=2.925f;
  west.bar("enamel",0,west.l,-.4,base,.012,.28);
  for(int row=0;row<4;row++){
    float y=base+row*pitch;
    west.bar("enamel",0,west.l,y,y+.71,.06,.47);
    if(row>0)west.bar("enamel",0,west.l,y-.15,y+.22,.153,row==1?.91:1.46);
    for(int k=0;k<12;k++){
      float l=west.l*k/12,r=west.l*(k+1)/12;
      west.bar("enamel",l-.081,l+.081,y,y+pitch,.02,row>=2?1.28:.436);
      if(!row&&k==11){
        west.plane("slate",l+.44,r-.55,y+.13,y+2.35,.482);
        west.plane("inox",l+.49,r-.6,y+.17,y+2.31,.495);
        west.bar("metal",l+.57,l+.63,y+1.04,y+1.22,.5,.56);
        continue;
      }
      float inset=row==0?.325:.139,depth=row==0?.473:.114;
      west.plane("metal",l+inset,r-inset,y+.74,y+2.74,depth);
      west.plane("glass",l+inset+.08,r-inset-.08,y+.82,y+2.66,depth+.021);
      for(float h:{1.096f,2.31f})west.bar("metal",l+inset,r-inset,y+h,y+h+.078,depth+.023,depth+.094);
      float mid=(l+r)*.5f;
      west.bar("metal",mid-.033,mid+.033,y+.77,y+2.711,depth+.03,depth+.102);
      if(row>=2)west.bar("enamel",mid-.055,mid+.055,y+.19,y+pitch,.072,1.137);
      if(row==0){
        west.bar("metal",l+.29,r-.29,y+1.25,y+1.29,.59,.64);
        for(int j=0;j<10;j++){
          float u=l+.31+j*.175;
          west.bar("metal",u,u+.021,y+.69,y+1.28,.58,.628);
        }
      }
    }
  }
  west.bar("enamel",0,west.l,14.71,15.12,.17,1.51);
  west.bar("enamel",west.l-.24,west.l,base,15.1,.24,1.3);
  west.bar("inox",15.42,15.64,8.89,15.56,1.41,1.616);
  west.bar("inox",15.42,15.64,8.84,9.01,.51,1.55);
  west.bar("inox",15.42,15.64,2.28,8.94,.51,.68);
  Wall side(s[0],s[1],-1);
  side.bar("enamel",0,side.l,2.88,8.96,.248,.511);
  for(float h:{11.63f,14.56f})side.bar("seafoam",.49,8.75,h,h+.074,.29,.91);
  // Stone podium under Myeongjingwan alongside the narrow road.
  Wall retaining({-40.58f,0,55},{-40.58f,0,83.5},-1);
  retaining.bar("granite",-.18,28.69,-2,2.37,-.32,.54);
  retaining.bar("sill",-.22,28.77,2.33,2.56,-.31,.68);
  for(int i=0;i<9;i++){
    float a=.74+i*3.24;
    retaining.bar("granite",a-.18,a+.18,-1.45,2.34,.51,.79);
    if(i==2||i==3||i==7){
      retaining.bar("metal",a+.51,a+2.13,-1,1.79,.56,.58);
      retaining.plane("slate",a+.62,a+2.01,-1,1.69,.61);
    }
  }
  for(int i=0;i<=150;i++)retaining.bar("metal",i*.19,i*.19+.022,2.51,3.49,.45,.49);
  for(float u:{9.39f,13.17f,24.6f}){
    retaining.bar("inox",u,u+.106,-.96,2.386,.56,.69);
    retaining.bar("inox",u,u+.106,-.46,-.334,.56,.96);
  }
  for(float u:{14.37f,20.93f}){
    for(float y:{.01f,1.25f}){
      retaining.plane("metal",u,u+.83,y,y+.55,.569);
      for(int j=0;j<7;j++)retaining.bar("inox",u,u+.83,y+j*.078,y+j*.078+.034,.57,.618);
    }
  }
  for(float y:{2.65f,3.42f})retaining.bar("metal",0,28.53,y,y+.043,.43,.51);
  for(int i=0;i<7;i++)for(int j=0;j<3;j++){
    float z=57.32+i*3.96,y=3.24+j*3.76;
    retaining.bar("sill",z-56.41,z-53.61,y-.07,y+2.62,-.24,.18);
    curtain(retaining,z-56.28,z-53.74,y,y+2.48,2,3,.231,false);
  }
}
// Parked vehicles give scale to the sloping service lane. Cross-sections and
// wheel centres follow the same grade as the parking stripes.
void parked(float x,float z,float facing,const string& paint,float level=100,float angle=0,float grade=0){
  const float slope=level==100?(rise(z+.93f)-rise(z-.93f))/1.86f:0;
  if(level==100)level=rise(z);
  const float up=1/sqrt(1+slope*slope);
  const float dx=cos(angle),dz=sin(angle),tilt=1/sqrt(1+grade*grade);
  auto pt=[&](float a,float b,float c){
    const float along=(facing*a-b*grade)*tilt,across=up*(c-slope*b);
    return P{x+dx*along-dz*across,level+up*tilt*(b+slope*c+grade*facing*a),z+dz*along+dx*across};
  };
  auto strip=[&](const string& mat,float l,float r,float lo,float hi,float w){
    face(mat,pt(l,lo,w),pt(r,lo,w),pt(r,hi,w),pt(l,hi,w));
  };
  struct Profile{float x,sill,glass,ridge,w;};
  const Profile cut[]={
    {-2.23,.55,.74,.79,.76},{-2.12,.64,.85,.89,.875},{-1.66,.65,.88,.94,.904},
    {-.91,.66,.91,1.39,.902},{-.54,.67,.90,1.475,.906},{.25,.655,.88,1.47,.905},
    {.54,.65,.87,1.398,.898},{1.25,.615,.83,.91,.90},{1.95,.59,.76,.82,.85},
    {2.21,.48,.63,.68,.763}
  };
  auto ring=[&](int i,float side,int j){
    const auto& q=cut[i];
    const float width[]={q.w-.061f,q.w,q.w-.038f,q.w-.18f,0.f};
    const float y[]={.194f,q.sill,q.glass,q.ridge-.035f,q.ridge};
    return pt(q.x,y[j],side*width[j]);
  };
  for(float side:{-1.f,1.f}){
    for(int i=0;i<9;i++)for(int k=0;k<4;k++){
      bool pane=(k==2&&i>=2&&i<=6)||(k==3&&(i==2||i==6));
      face(pane?"glass":paint,ring(i,side,k),ring(i+1,side,k),ring(i+1,side,k+1),ring(i,side,k+1));
    }
    for(int i:{0,9}){
      for(int k=0;k<3;k++){
        P l=ring(i,side,k),r=ring(i,side,k+1);
        face(paint,l,r,ring(i,0,k+1),ring(i,0,k));
      }
      tri(paint,ring(i,0,3),ring(i,side,3),ring(i,side,4));
    }
    face("metal",pt(-.25,.872,.87*side),pt(-.13,.872,.87*side),
         pt(-.15,1.46,.74*side),pt(-.235,1.46,.74*side));
    for(float u:{-.977f,.107f})strip("inox",u,u+.179,.766,.802,.896*side);
    strip("metal",-1.78,1.81,.181,.25,.87*side);
    for(float a:{-1.412f,1.399f}){
      auto wheel=[&](int i,float r,float depth){
        float t=6.2831853f*i/20;
        return pt(a+cos(t)*r,.331f+sin(t)*r,depth*side);
      };
      for(int i=0;i<20;i++){
        face("metal",wheel(i,.333,.726),wheel(i+1,.333,.726),wheel(i+1,.333,.926),wheel(i,.333,.926));
        face("metal",wheel(i,.333,.926),wheel(i+1,.333,.926),wheel(i+1,.219,.934),wheel(i,.219,.934));
        tri(i%2?"inox":"slate",wheel(i,.219,.934),wheel(i+1,.219,.934),wheel(0,0,.947));
      }
    }
    for(int dir:{-1,1}){
      float u=dir>0?2.221f:-2.243f;
      float top=dir>0?.61f:.712f;
      face(dir>0?"warm":"red",pt(u,top-.118,.42*side),pt(u,top-.113,.756*side),
           pt(u,top,.756*side),pt(u,top-.02,.42*side));
      face("metal",pt(u,.258,0),pt(u,.258,.663*side),pt(u,.421,.63*side),pt(u,.421,0));
    }
  }
  float w=2.25f*abs(dx)+1.02f*abs(dz),d=2.25f*abs(dz)+1.02f*abs(dx);
  parkedCars.push_back({x-w,x+w,z-d,z+d});
}
// The old east polygon is tagged Manhaegwan in the OSM snapshot. Only
// its plaza face is used for the Law Hall facade seen across the parking row.
// The other elevations remain simple context, outside the walking boundary.
void plazaBackdrop(){
  auto shell=[](int id,int front,float top){
    const auto& p=survey[id].p;
    cap(p,top,"roof");
    for(int j=0;j<int(p.size());j++){
      Wall w(p[j],p[(j+1)%p.size()],-1);
      w.plane("panel",0,w.l,-3,top,0);
      w.bar("sill",0,w.l,top-.14,top+.16,-.21,.29);
      if(j!=front&&w.l>7){
        for(float h=2;h<top-2;h+=4){
          w.plane("smokePane",1,w.l-1,h,h+1.96,.031);
          for(float x=1;x<w.l-1;x+=2.18)w.bar("panel",x,x+.23,h,h+2,.028,.27);
        }
      }
    }
    return Wall(p[front],p[front+1],-1);
  };
  // White stone piers, blue glazing at the corners and a continuous top band.
  Wall law=shell(13,8,18.23);
  curtain(law,2.93,7.36,1.05,16.87,3,10,.095,false);
  curtain(law,law.l-7.36,law.l-2.93,1.05,16.87,3,10,.095,false);
  curtain(law,7.36,law.l-7.36,14.23,16.87,34,2,.095,false);
  curtain(law,8.56,law.l-8.56,10.35,12.73,32,2,.19,false);
  law.bar("panel",7.36,law.l-7.36,13.02,14.23,.01,.58);
  const float bay=(law.l-16.38f)/12;
  for(int j=0;j<12;j++){
    float l=8.19f+j*bay,r=l+bay;
    law.bar("panel",l-.23,l+.23,0,13.41,.022,.65);
    for(float h:{1.96f,6.13f}){
      law.bar("panel",l,r,h-1.53,h,.04,.58);
      law.plane("lightPane",l+.19,r-.19,h,h+2.52,.12);
      law.bar("inox",l+.16,r-.16,h+.42,h+.51,.126,.245);
      for(int k=1;k<4;k++){
        float s=l+.19f+(bay-.38f)*k/4;
        law.bar("inox",s-.044,s+.044,h,h+(k==2?2.52:.45),.16,.25);
      }
    }
  }
  for(float h:{4.48f,8.65f})law.bar("panel",7.97,law.l-7.97,h,h+.41,.04,.63);
  law.bar("panel",law.l-8.42,law.l-7.96,0,13.41,.022,.65);
  law.bar("granite",0,law.l,-.44,1.14,.01,1.5);
  // Column-supported canopy and broad stone stair inset into the bay rhythm.
  float c=law.l*.5f;
  vestibule(law,c,1.14,7.68,.73,6);
  law.bar("panel",c-5.8,c+5.8,4.54,5.39,.43,4.46);
  for(float t:{-4.71f,4.71f})law.bar("panel",c+t-.26,c+t+.26,0,4.56,3.23,3.75);
  for(int k=0;k<7;k++)law.bar("granite",c-4.39,c+4.39,0,1.14f-k*.163f,1.46+k*.36,1.82+k*.36);
  box("asphalt",46.8,-.12,0,4.11,.113,74);
  // Dahyang Hall is backed by a slope. Only a low ribbon of windows and
  // granite courses are visible from the road at the top of the plaza.
  Wall north=shell(14,6,7.96);
  for(int i=0;i<12;i++){
    float l=.87f+i*(north.l-1.74f)/12,r=l+(north.l-1.74f)/12-.56f;
    north.plane("smokePane",l,r,3.25,5.14,.042);
    north.bar("inox",l,r,3.72,3.78,.06,.22);
    north.bar("inox",l,r,5.14,5.28,.03,.37);
    north.bar("panel",r,r+.56,3.23,5.41,.04,.33);
    for(int k=1;k<=3;k++)north.bar("inox",l+(r-l)*k/4-.032,l+(r-l)*k/4+.032,3.26,k==2?5.16:3.74,.06,.2);
  }
  for(int k=1;k<14;k++)if(k<6||k>9)north.bar("sill",0,north.l,k*.55,k*.55+.032,.001,.113);
  box("asphalt",0,-.105,-44.46,72,.092,6);
  box("granite",1.4,0,-46.26,53.33,.34,1.77);
  box("grass",1.4,.337,-46.26,53.28,.028,1.43);
  for(int i=0;i<10;i++){
    float x=-22.23f+i*5.17f;
    box("chalk",x,-.01,-43.4,.095,.011,2.68);
    if(i!=4)parked(x+2.54f,-43.43f,-1,i%3==1?"graphite":i%3==0?"pearl":"silverCar");
  }
}
void frontages(){
  plazaBackdrop();
  library();engineering();dining();serviceLane();
  // The eastern parking row ends on either side of the plaza's cross-axis.
  // The number, colours and occupancy of cars are presentation choices.
  for(float side:{-1.f,1.f}){
    for(int i=0;i<10;i++){
      float z=side*(3.2f+2.56f*i);
      box("chalk",35.11,.001,z,5.15,.009,.084);
      if(i==9)break;
      z+=side*1.28f;
      box("wheelstop",33.13,0,z,.157,.102,1.39);
      if(i!=2&&i!=6&&i!=0){
        const string palette[]={"pearl","graphite","silverCar","graphite","pearl"};
        parked(35.57,z,1,palette[(i+(side>0?3:0))%5]);
      }
    }
    box("chalk",37.645,.001,14.72*side,.094,.011,23.04);
  }
  box("yellow",37.66,.001,0,.098,.013,6.37);
  for(int i=0;i<4;i++){
    float a= -3.15f+1.52f*i;
    face("yellow",{32.61,.011,a},{32.61,.011,a+.12f},{37.58,.011,a+1.56f},{37.58,.011,a+1.44f});
  }
  parked(-53.11,95.34,1,"enamel");
  parked(-53.05,103.38,1,"slate");
  parked(-30.2,100.7,-1,"inox");
  parked(-47.76,116.78,1,"enamel");
  parked(-47.79,122.14,1,"inox");
}
