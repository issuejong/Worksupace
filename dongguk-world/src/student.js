import * as T from 'three'
import {gait} from './gait.js'
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js'
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js'

// Each joint carries one vertex-coloured mesh. The student looks down the local +Z axis.
export function student(scene){
  const cloth=new T.MeshLambertMaterial({vertexColors:true});cloth.userData.kind=14
  const skin=0xe1ac86,hair=0x231c19,navy=0x203253,white=0xf0e8d7,denim=0x465464,pack=0x303438,orange=0xe6702b
  const joints=new Map()
  function joint(parent,x=0,y=0,z=0){
    const o=new T.Group()
    o.position.set(x,y,z);parent.add(o);joints.set(o,[])
    return o
  }
  function make(j,g,hex,x,y,z,rx=0,rz=0){
    g.rotateX(rx).rotateZ(rz).translate(x,y,z)
    const geo=g.index?g.toNonIndexed():g
    const colors=new Float32Array(geo.attributes.position.count*3)
    const c=new T.Color(hex)
    for(let i=0;i<colors.length;i+=3)c.toArray(colors,i)
    geo.setAttribute('color',new T.BufferAttribute(colors,3))
    geo.deleteAttribute('uv')
    joints.get(j).push(geo)
  }
  function oval(j,c,x,y,z,w,h,d,rx,rz){
    make(j,new T.SphereGeometry(1,16,12).scale(w,h,d),c,x,y,z,rx,rz)
  }
  function trim(j,c,x,y,z,w,h,d,r=.008,rx=0,rz=0){
    make(j,new RoundedBoxGeometry(w,h,d,1,r),c,x,y,z,rx,rz)
  }
  function form(j,c,rows){
    const g=new T.LatheGeometry(rows.map(([y,w])=>new T.Vector2(w,y)),24)
    const a=g.attributes.position
    for(let i=0;i<a.count;i++){
      const [,w,d,z=0]=rows[i%rows.length]
      const t=Math.floor(i/rows.length)*Math.PI/12
      const fold=w>.06?Math.sin(5*t+rows[i%rows.length][0]*38)*.017:0
      a.setX(i,a.getX(i)*(1+fold))
      a.setZ(i,a.getZ(i)*d/w*(1+fold)+z)
      a.setY(i,a.getY(i)+w*fold*Math.sin(2*t)*2.1)
    }
    g.computeVertexNormals()
    make(j,g,c,0,0,0)
  }
  const avatar=joint(scene),pelvis=joint(avatar,0,.91),chest=joint(pelvis,0,.008)
  const head=joint(chest,0,.66,.017),legs=[],arms=[]
  oval(pelvis,denim,0,.017,-.006,.172,.103,.116)
  form(chest,navy,[[.003,.166,.125],[.064,.185,.139],[.09,.199,.154],[.16,.183,.14],[.39,.214,.145],[.49,.225,.117],[.53,.18,.105],[.55,.063,.086]])
  for(let y of [.019,.041,.52,.539])form(chest,white,[[y,.169+y*.2*(y<.1),.128],[y+.01,.173+y*.2*(y<.1),.132]])
  trim(chest,white,0,.28,.146,.009,.42,.008)
  trim(chest,orange,-.102,.407,.129,.066,.068,.015)
  oval(chest,skin,0,.57,.01,.064,.113,.073)
  oval(head,skin,0,.006,.024,.101,.14,.11)
  oval(head,skin,0,-.034,.133,.017,.026,.015)
  oval(head,hair,0,.056,-.014,.123,.13,.132)
  oval(head,hair,0,.014,-.056,.108,.106,.085)
  for(let i=0;i<54;i++){
    const q=i*2.39996,u=Math.cos(q),v=Math.sin(q)
    const w=.096+.008*Math.sin(i*13)
    make(head,new T.SphereGeometry(1,7,5).scale(.018,.052+Math.sin(5*i)*.017,.026),
      [0x231e1d,0x312928,0x281f1d,0x272320][i%4],u*w,.021+.039*v+.021*Math.sin(i*4.1),.12*v-.017,-.31+.25*u,-.29*u)
  }
  for(let i=0;i<19;i++){
    const a=i*2.39996
    oval(head,[hair,0x2c2523,0x241f1e][i%3],.085*Math.cos(a),.057+.032*Math.sin(a)+.019*Math.sin(i),.093*Math.sin(a)-.012,.043,.069,.04,.32,-.35)
  }
  // Padded commuter bag with loop, pockets, zipper pulls and a woven patch.
  trim(chest,pack,0,.31,-.165,.31,.43,.176,.072)
  trim(chest,pack,0,.543,-.148,.112,.026,.023)
  for(const d of [-1,1]){
    trim(chest,pack,.045*d,.522,-.148,.023,.05,.023)
    trim(chest,pack,.145*d,.431,.006,.059,.23,.295,.09,.1)
    trim(chest,pack,.158*d,.3,.105,.054,.223,.047,.016,.32,.07*d)
    trim(chest,pack,.174*d,.222,-.128,.063,.164,.15,.027)
    trim(chest,0x54565b,.174*d,.302,-.128,.062,.012,.136)
    oval(head,skin,.101*d,-.02,.015,.017,.031,.022)
    oval(head,0xb07b5f,.111*d,-.019,.013,.009,.018,.011)
    oval(head,hair,.043*d,.025,.123,.028,.005,.005,0,d*.07)
    trim(head,0x483b36,.068*d,.008,.098,.092,.006,.007,.002)
    oval(head,hair,.043*d,-.002,.123,.008,.006,.004)
    const hip=joint(pelvis,.09*d,0,0),knee=joint(hip,0,-.415,0),foot=joint(knee,0,-.415,0)
    legs.push({hip,knee,foot,d})
    form(hip,denim,[[-.435,.083,.086],[-.38,.086,.085],[-.34,.09,.086],[-.298,.084,.081],[-.258,.087,.093],[-.15,.095,.101],[-.068,.093,.109],[-.02,.097,.112],[.048,.089,.104]])
    trim(hip,0x3e4956,0,-.055,-.109,.123,.11,.01,.012,.108,d*.047)
    trim(hip,0x5c6871,0,-.022,-.116,.122,.005,.005,.001,0,d*.047)
    oval(knee,denim,0,0,0,.082,.088,.089)
    form(knee,denim,[[-.38,.077,.073,-.012],[-.36,.083,.084,-.013],[-.333,.077,.081,-.008],[-.315,.079,.078,-.008],[-.301,.075,.074,-.014],[-.277,.082,.077,-.015],[-.15,.088,.091,-.01],[-.055,.082,.082],[.019,.081,.084]])
    form(knee,0x536071,[[-.381,.077,.075,-.012],[-.364,.081,.081,-.013]])
    trim(knee,0x394350,d*.079,-.182,-.021,.006,.303,.007)
    trim(foot,white,0,-.049,.054,.147,.061,.284,.029)
    trim(foot,0xd0cabe,0,-.012,.046,.14,.101,.277,.048)
    trim(foot,navy,0,.001,-.068,.135,.047,.05)
    trim(foot,0xbdb7a9,0,-.058,.057,.15,.017,.28,.007)
    trim(foot,white,0,.017,-.083,.061,.027,.03)
    trim(foot,0x465061,0,.023,-.1,.026,.006,.004)
    for(let i=0;i<4;i++)trim(foot,white,0,.031-i*.006,.041+i*.023,.082,.019,.017)
    const arm=joint(chest,d*.216,.466,0),elbow=joint(arm,0,-.29,0)
    arms.push({arm,elbow,d})
    oval(arm,white,0,-.012,0,.087,.098,.096)
    form(arm,white,[[-.3,.075,.077],[-.267,.083,.086],[-.243,.078,.082],[-.22,.075,.078],[-.205,.081,.084],[-.178,.078,.082],[-.11,.081,.091],[0,.085,.092]])
    if(d===1){
      oval(arm,navy,.077,-.109,0,.01,.058,.054)
      oval(arm,orange,.083,-.109,0,.009,.044,.04)
    }
    oval(elbow,white,0,0,0,.076,.085,.078)
    form(elbow,white,[[-.237,.056,.061],[-.22,.063,.07],[-.202,.058,.066],[-.197,.07,.077],[-.158,.069,.068],[-.098,.071,.076],[-.072,.081,.082],[-.052,.073,.073],[-.038,.081,.08],[0,.072,.076]])
    form(elbow,navy,[[-.269,.048,.052],[-.229,.06,.065]])
    form(elbow,orange,[[-.253,.056,.058],[-.244,.057,.061]])
    oval(elbow,skin,0,-.304,.006,.038,.055,.047,.1)
    for(let i=0;i<4;i++)oval(elbow,skin,-d*.009,-.353+.004*Math.abs(i-2),-.027+.019*i,.02,.041,.012,.2,-.21*d)
    oval(elbow,skin,-.02*d,-.312,.047,.017,.038,.017,-.4)
  }
  trim(chest,0x393c42,0,.311,-.238,.278,.362,.104,.05)
  trim(chest,pack,0,.215,-.295,.274,.154,.063,.029)
  trim(chest,0x606164,0,.259,-.324,.243,.005,.007)
  trim(chest,0xb2b0a3,.085,.241,-.331,.011,.038,.007)
  trim(chest,0xb79a70,0,.383,-.293,.071,.051,.007)
  trim(chest,0x704c2a,0,.382,-.299,.032,.009,.004)
  for(let d of [-1,1]){
    trim(chest,0x131822,d*.118,.336,-.261,.018,.287,.033,.008)
    trim(chest,0x454a51,d*.126,.21,-.299,.012,.129,.029,.006)
    trim(chest,0x8e928b,d*.021,.483,-.258,.007,.044,.012)
    trim(chest,0x262a32,d*.139,.133,-.174,.029,.175,.024,.009,.093,d*.07)
    trim(chest,0x605c57,d*.148,.192,-.184,.033,.024,.021)
  }
  trim(chest,0x707980,0,.154,-.328,.196,.007,.004,.001)
  trim(chest,0x30323c,0,.082,-.175,.229,.025,.088,.01)
  oval(chest,0x626975,.169,.253,-.148,.036,.12,.037)
  oval(chest,0xbcbbb6,.169,.376,-.148,.029,.021,.033)
  for(const [j,geos] of joints){
    if(!geos.length)continue
    const m=new T.Mesh(mergeGeometries(geos),cloth)
    m.userData.actor=true;m.castShadow=true;j.add(m)
  }
  joints.clear()
  const animate=gait()
  return function update(p,dt,t,speed,visible){
    avatar.visible=visible
    if(!visible)return
    avatar.position.set(p.x,p.y,p.z);avatar.rotation.y=p.facing
    const {feet,hipHeight,swing,run,motion,tilt,breath}=animate(p,dt,t,speed)
    pelvis.position.y=hipHeight;pelvis.position.x=tilt*.018
    pelvis.rotation.y=-swing*.071;pelvis.rotation.z=tilt*.019
    chest.rotation.y=swing*.212
    chest.rotation.x=.035+motion*.057+run*.125+.009*breath
    chest.rotation.z=-tilt*.037
    head.rotation.y=-swing*.181+.022*Math.sin(t*.72)*(1-motion)
    head.rotation.x=-.038-run*.16+.009*breath
    for(let j=0;j<2;j++){
      const {hip,knee,foot}=legs[j],state=feet[j]
      hip.rotation.x=state.hip;knee.rotation.x=state.knee;foot.rotation.x=state.ankle
      hip.rotation.z=state.d*.021-tilt*.019;foot.rotation.z=-state.d*.021
    }
    for(const {arm,elbow,d} of arms){
      arm.rotation.z=(.127+.015*motion+.006*breath)*d
      arm.rotation.x=swing*d*(.351+run*.21)+.054+run*.385
      elbow.rotation.x=-.18-motion*.23-run*.85-.055*tilt*d
      elbow.rotation.z=-.109*d
    }
  }
}
