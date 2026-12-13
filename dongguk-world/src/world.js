import * as T from 'three'
import {gunzipSync} from 'three/addons/libs/fflate.module.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
import { shrubs, ground, treesOnSite, lamps, benchX, benchZ, lampZ } from './walk.js'
import {deckY,extraTrees} from './paths.js'

let seed = 623
function rand(){ seed = (Math.imul(seed,1664525)+1013904223)>>>0; return seed/4294967296 }
const TAU = Math.PI*2
const {sin,cos,PI} = Math
function mapTexture(size,paint){
  const el=document.createElement('canvas')
  el.width=el.height=size
  paint(el.getContext('2d'),size)
  const texture=new T.CanvasTexture(el)
  texture.colorSpace=T.SRGBColorSpace
  return texture
}
// Branch silhouettes made from individual sprays of leaves, rendered on crossed planes.
function leafMap(pine){
  return mapTexture(512,(c,s)=>{
    for(let j=0;j<84;j++){
      const a=rand()*TAU,r=Math.sqrt(rand())*184
      const x=256+r*cos(a),y=256+r*sin(a)
      const gain=.65+rand()*.32+(256-y)*.00065
      for(let i=0;i<74;i++){
        let q=rand()*TAU,v=Math.sqrt(rand())*(42+rand()*34)
        let e=x+v*cos(q),f=y+v*sin(q),br=gain*(.61+rand()*.54)
        c.fillStyle='rgb('+[194*br,216*br,156*br].join(',')+')'
        c.beginPath();c.ellipse(e,f,3+rand()*5,pine?1.6:2+rand()*4,q,0,TAU);c.fill()
      }
    }
  })
}
const materialCache=new Map()
function material(code){
  if(code.isMaterial)return code
  if(!materialCache.has(code))materialCache.set(code,new T.MeshLambertMaterial({color:code}))
  return materialCache.get(code)
}
const unit=new T.BoxGeometry(), oval=new T.SphereGeometry(1,16,12),up=new T.Vector3(0,1,0)
function shape(group,g,m,x,y,z,w=1,h=1,d=1){
  const obj=new T.Mesh(g,material(m))
  obj.position.set(x,y,z);obj.scale.set(w,h,d)
  obj.castShadow=obj.receiveShadow=true
  group.add(obj)
  return obj
}
function box(g,m,x,y,z,w,h,d){return shape(g,unit,m,x,y,z,w,h,d)}
function ball(g,m,x,y,z,w,h,d=w){return shape(g,oval,m,x,y,z,w,h,d)}
function rod(g,m,p,q,r,t=r,n=8){
  const a=new T.Vector3(...p),b=new T.Vector3(...q),o=a.clone().lerp(b,.5)
  const obj=shape(g,new T.CylinderGeometry(t,r,a.distanceTo(b),n),m,o.x,o.y,o.z)
  obj.quaternion.setFromUnitVectors(up,b.sub(a).normalize())
  return obj
}
function cylinder(g,m,x,y,z,r,h,t=r,n=32){return rod(g,m,[x,y,z],[x,y+h,z],r,t,n)}
function combine(g,scene){
  const groups=new Map()
  g.updateMatrixWorld(true)
  g.traverse(o=>{
    if(!o.isMesh)return
    if(!groups.has(o.material))groups.set(o.material,[])
    groups.get(o.material).push(o.geometry.clone().applyMatrix4(o.matrixWorld))
  })
  for (const [m,geos] of groups){
    const mesh=shape(scene,mergeGeometries(geos.some(o=>!o.index)?geos.map(o=>o.index?o.toNonIndexed():o):geos),m,0,0,0)
    mesh.frustumCulled=true
    geos.forEach(g=>g.dispose())
  }
}
function plaque(g,text,x,y,z,w,h,angle=PI,background='#343a3c',color='#f6f1db',subtitle=''){
  const sheet=document.createElement("canvas");sheet.width=768;sheet.height=Math.round(768*h/w)
  {const ctx=sheet.getContext("2d"),s=768
    if(background){ctx.fillStyle=background;ctx.fillRect(0,0,s,s)}
    else{
      ctx.shadowColor='#252b31';ctx.shadowOffsetX=3;ctx.shadowOffsetY=5;ctx.shadowBlur=4
    }
    ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=color
    ctx.font=(background?'600 ':'800 ')+Math.round(sheet.height*(subtitle?.55:background?.63:.79))+'px system-ui,sans-serif'
    if(!background){
      ctx.lineWidth=4;ctx.strokeStyle='#515458'
      ctx.strokeText(text,s/2,sheet.height*.50,s*.93)
    }
    ctx.fillText(text,s/2,sheet.height*(subtitle?.372:.50),s*.93)
    if(subtitle){
      ctx.font='500 '+Math.round(sheet.height*.205)+'px system-ui,sans-serif'
      ctx.fillText(subtitle,s/2,sheet.height*.801,s*.94)
      ctx.fillStyle='#dc8f4e';ctx.fillRect(0,0,8,sheet.height)
    }
  }
  const map=new T.CanvasTexture(sheet);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8
  const obj=shape(g,new T.PlaneGeometry(w,h),new T.MeshLambertMaterial({map}),x,y,z)
  if(!background)obj.material.userData.kind=13
  obj.rotation.y=angle
}
function monuments(g,grass){
  const stone=new T.MeshLambertMaterial({color:0xcecec6})
  stone.userData.kind=16
  const bronze=new T.MeshLambertMaterial({color:0x508e79})
  bronze.userData.kind=17
  const black=0x393d40, rope=0x736246
  // Independent sculptural approximations. No inscriptions from the original works.
  const arch=new T.Group();arch.position.set(-2,0,15.6);arch.rotation.y=.283;g.add(arch)
  cylinder(arch,stone,0,0,0,5.56,.19)
  cylinder(arch,0xacaba1,0,.19,0,4.69,.2)
  cylinder(arch,stone,0,.39,0,3.93,.19)
  for(let j=0;j<4;j++){
    const root=new T.Group();root.rotation.y=j*PI/2;arch.add(root)
    for(let side of [-1,1]){
      box(root,stone,1.13*side,4.86,2.22,.47,8.62,.62)
      for(let k=1;k<11;k++)box(root,0xa6a397,1.13*side,.57+k*.78,2.22,.48,.023,.63)
    }
    box(root,stone,0,9.19,2.22,2.65,.68,.69)
    for(let i of [-1,1])box(root,0xaaa9a5,.676*i,9.19,2.22,.023,.68,.707)
    box(root,stone,0,9.03,1.17,2.65,.66,1.52)
    for (let d of [-1,1])box(root,0xbfc0bb,d*1.48,4.78,1.51,.44,8.47,.77)
    cylinder(root,rope,2.25,.57,2.25,.065,.95)
    for(let k=0;k<9;k++){
      const c=i=>[-2.25+.5*i,1.46-.32*Math.sin(PI*i/9),2.25]
      rod(root,rope,c(k),c(k+1),.021)
    }
  }
  box(arch,stone,0,8.94,0,2.7,.61,2.7)
  cylinder(arch,black,0,.58,0,1.38,.6,1.03,12)
  cylinder(arch,black,0,1.18,0,1.03,1.13,.87,12)
  cylinder(arch,bronze,0,2.31,0,1,.26,.85)
  cylinder(arch,bronze,0,2.55,0,.7,2.48,.5)
  ball(arch,bronze,0,5,0,.72,.66,.44)
  ball(arch,bronze,0,5.98,0,.353,.497,.366)
  ball(arch,0x37584e,0,6.21,0,.37,.34,.37)
  ball(arch,bronze,0,6.54,0,.124,.13)
  // The raised ridges taper towards the waist and curve around the cloak.
  for(let i=0;i<10;i++){
    const y=2.73+i*.237,r=.712-.018*i
    const drape=new T.CatmullRomCurve3(Array.from({length:11},(_,j)=>{
      const a=(j/10-.5)*3.77
      return new T.Vector3(r*sin(a),y+.14*cos(a*2.3+i*.23),-r*cos(a))
    }))
    shape(arch,new T.TubeGeometry(drape,16,.039,6,false),bronze,0,0,0)
  }
  for(let i=0;i<22;i++){
    const a=i*TAU/22
    ball(arch,bronze,.9*sin(a),2.45,.9*cos(a),.17,.198,.137).rotation.y=a
  }
  ball(arch,bronze,0,5.93,-.344,.062,.105,.069)
  for(let d of [-1,1]){
    ball(arch,bronze,.338*d,5.91,0,.078,.174,.098)
    ball(arch,bronze,.13*d,6.035,-.315,.11,.038,.03)
  }
  for(let d of [-1,1]){
    rod(arch,bronze,[d*.6,5.26,0],[d*.78,4.1,-.22],.25,.16)
    rod(arch,bronze,[d*.78,4.1,-.22],[d*.35,4.5+d*.44,-.55],.17,.12)
  }
  // The three elephants at the north end.
  const field=new T.Group();field.position.set(-2,0,-16);g.add(field)
  cylinder(field,stone,0,0,0,6.55,.18)
  cylinder(field,new T.MeshLambertMaterial({map:grass,color:new T.Color(.91,1.64,.77)}),0,.18,0,6.27,.05)
  const ivory=new T.MeshLambertMaterial({color:0xdedbd2}),raised=new T.MeshLambertMaterial({color:0xcdccc2})
  ivory.userData.kind=raised.userData.kind=17
  for(const [x,z,s,turn] of [[-2.18,0,1.08,.24],[2.25,-.45,1,-.19],[.21,1.4,.61,.1]]){
    const e=new T.Group();field.add(e);e.position.set(x,.23,z);e.scale.setScalar(s);e.rotation.y=turn
    ball(e,ivory,0,1.67,0,.96,1.12,1.62)
    ball(e,ivory,0,2.12,1.28,.807,.93,.77)
    for(let d of [-1,1]){
      for(let j of [-1,1]){
        const x=.54*d,z=.98*j
        ball(e,ivory,x,1.38,z,.41,.84,.53)
        cylinder(e,ivory,x,0,z,.29,1.43,.33,16)
        ball(e,ivory,x,.18,z,.313,.25,.331)
        for(let t of [-1,0,1])ball(e,raised,x+.142*t,.098,z+.285-.036*Math.abs(t),.076,.089,.047)
        for(let t of [0,1,2])cylinder(e,raised,x,.477+t*.052,z,.309,.013,.307,16)
      }
      ball(e,raised,d*.76,2.02,1.14,.49,.77,.24).rotation.y=d*.4
      ball(e,ivory,d*.76,2.11,1.17,.465,.69,.258).rotation.y=d*.39
      ball(e,ivory,d*.55,2.29,1.73,.197,.142,.214).rotation.z=d*.29
      ball(e,raised,d*.54,2.218,1.83,.133,.071,.116)
      ball(e,ivory,d*.204,2.664,1.435,.388,.327,.531)
      ball(e,black,d*.53,2.216,1.946,.043,.024,.026)
      rod(e,0xf5efda,[d*.345,1.73,1.7],[d*.44,1.51,2.49],.104,.015)
    }
    const curve=new T.CatmullRomCurve3([[0,2.22,1.81],[0,1.72,2.08],[.05,.62,2.06],[.19,.22,2.21],[.32,.19,2.46]].map(q=>new T.Vector3(...q)))
    for(let i=0;i<23;i++)rod(e,ivory,curve.getPoint(i/23).toArray(),curve.getPoint((i+1)/23).toArray(),.268-i*.0063,.262-i*.0063,14)
    rod(e,ivory,[0,2.02,-1.47],[.12,.66,-1.83],.06,.038)
  }
  // Commemorative stone dimensions from the university's 2026 installation notice.
  box(g,stone,-25,.265,-7.6,.7,.30,1.6)
  const s=new T.Shape()
  s.moveTo(-1.32,.18);s.bezierCurveTo(-1.32,.86,-.45,1.17,.19,1.28)
  s.quadraticCurveTo(.71,1.43,1.31,.68);s.lineTo(1.32,.14);s.quadraticCurveTo(1.25,0,.55,0);s.lineTo(-.96,0);s.closePath()
  const ob=shape(g,new T.ExtrudeGeometry(s,{depth:.36,bevelThickness:.02,bevelSize:.025,bevelSegments:2}),black,-25.19,.432,-7.6)
  ob.rotation.y=PI/2
  plaque(g,'120',-24.76,1.33,-7.6,.77,.34,PI/2,'#383c3e','#d1c8a3')
  plaque(g,'명 진 관',.38,7.87,55.23,3.66,.71)
  plaque(g,'본 관',-43.06,5.18,-.4,4.1,.66,PI/2)
  for(let d of [-1,1]){
    for(let j=0;j<7;j++){
      const point=i=>[.38+d*4.35,1.05+i*.353,41.66+i*1.28]
      rod(g,black,point(j),point(j+1),.044)
      rod(g,black,point(j),[point(j)[0],.154+j*.318,point(j)[2]],.034)
    }
  }
}


function trees(g,scene,bark){
  const temp=new T.Object3D(),color=new T.Color()
  const leaf=leafMap(false),needles=leafMap(true)
  const cards=[],pines=[],bushes=[]
  function tree(x,z,h,pine=false,back=false){
    const y=Number.isFinite(back)&&back!==0?back:ground(x,z)
    const base=pine?0x4e763a:rand()>.32?0x91ad41:0x699237
    const trunk=tree.trunk??new T.MeshLambertMaterial({map:bark,color:0x978378})
    const m=back?0x554236:tree.trunk??(tree.trunk=trunk)
    const top=[x+.36,y+.63*h,z+.21]
    rod(g,m,[x,y-.16,z],top,h*.023,h*.008,7)
    const count=back?5:pine?16:11
    for(let i=0;i<count;i++){
      const a=i*2.3999+rand()*.23
      const r=h*(.135+rand()*.167)*(1-i/count*.60)*(pine?1.44:1)
      let ox=x+cos(a)*r,oz=z+sin(a)*r
      const oy=y+h*((pine?.53:.44)+(pine?.34:.49)*i/count)
      if(!back){
        let root=[x+.18,y+h*(.29+i/count*.32),z+.1],mid=[(ox+x)*.5,oy-.12*h,(oz+z)*.5]
        rod(g,m,root,mid,h*.012,h*.007,5)
        rod(g,m,mid,[ox,oy,oz],h*.007,.016,5)
      }
      const foliage=(pine?pines:cards)
      const w=h*(.317+.137*rand())*(back?1.5:1)
      for(let j=0;j<(back?2:4);j++){
        foliage.push([ox,oy,oz,w*(pine?1.34:1),w*(pine?.42:1),a+j*PI/3.9,(rand()-.5)*(pine?.59:1.38),base,.70+i/count*.74+rand()*.28])
      }
    }
  }
  for(const a of treesOnSite)tree(...a)
  for(let k=-4;k<=4;k++){
    tree(44+rand()*3,k*10,10+rand()*6,false,true)
    tree(10*k,-44-rand()*6,9+rand()*6,false,true)
    if(k<0&&k>=-2)tree(-42,10*k,8+rand()*4,k%2===0,true)
  }
  for(let k=0;k<96;k++){
    let a=k*2.4,r=67+rand()*28
    const x=cos(a)*r,z=sin(a)*r
    if(z< -41||x>49)tree(x,z,9+rand()*12,false,true)
  }
  // Wooded ridge above the food hall and lower vegetation along the library wall.
  for(let i=0;i<7;i++){
    tree(-121.2+rand()*2,43+i*6.5,12+rand()*7,false,-12.1)
    tree(-105+i*5,-9+rand()*5,9+rand()*6,false,-13.3)
    tree(-102+i*7,20+rand()*3,8+rand()*6,i%2===0,-4.5)
    tree(-54-rand()*6,124+i*5.7,11+rand()*7,false,-3.1)
  }
  for(let i=0;i<64;i++){
    const x=-50+rand()*110,z=165+rand()*39
    tree(x,z,8+rand()*10,rand()<.28,(z-160)*.34+1.66)
  }
  for(let j=0;j<11;j++){
    tree(-121+rand()*8,-13+j*3.6,11+rand()*5,j%4===0,-8.55)
    tree(-102+j*4,114+rand()*4,10+rand()*5,j%3===0,-8.8)
  }
  for(let i=0;i<18;i++){
    const x=-98+rand()*24,z=111+rand()*19
    tree(x,z,7+rand()*9,i%4===0,-8.7)
  }
  function bush(x,y,z,w,h){
    bushes.push([x,y,z,w,h])
    for(let j=0;j<9;j++){
      let a=TAU*j/9
      cards.push([x+.48*w*cos(a),y+h*.29,z+.48*w*sin(a),1.48*w,2.12*h,a,rand()*.8,0x608235,.57+rand()*.72])
    }
  }
  for(let i=0;i<32;i++)for(let d of [-1,1]){
    bush(.38+d*(5.65+i),.77+rand()*.24,43.67+rand()*.38,1.19+rand()*.39,.88+rand()*.43)
    if(i%2===0)bush(.38+d*(5.75+i),1.49+rand()*.55,45.24+rand()*.74,1.34+rand()*.52,.85+rand()*.67)
  }
  for(let [x,z,r] of shrubs)bush(x,ground(x,z)+.38,z,r,r*.72)
  for(let i=0;i<22;i++){
    let a=i*TAU/22
    if(Math.abs(sin(a))>.935||Math.abs(cos(a))>.938)continue
    bush(-2+cos(a)*4.62,.68,15.6+sin(a)*4.62,.94,.67)
  }
  for(let i=0;i<42;i++)bush(-54.8,ground(-54.8,47.2+i*1.19)+.41,47.2+i*1.19,.9,.62)
  for(let i=0;i<24;i++){
    const x=-54+i*1.52,z=161.8+rand()*5
    if(x> -31.6&&x< -26.1)continue
    tree(x,z,9+rand()*6,i%3===0,2.9)
    bush(x,3.87,z,1.8,1.37)
  }
  for(let i=0;i<21;i++)bush(-40.82,3.46,134+i*1.19,1.24,.79)
  const mottled=mapTexture(256,(ctx,s)=>{
    ctx.fillStyle='#36541e';ctx.fillRect(0,0,s,s)
    for(let j=0;j<5800;j++){
      let t=.22+rand()*.87
      ctx.fillStyle='rgb('+[115*t,146*t,67*t].join(',')+')'
      ctx.beginPath();ctx.ellipse(rand()*s,rand()*s,1+rand()*4,1+rand()*2,rand()*PI,0,TAU);ctx.fill()
    }
  })
  const inner=new T.InstancedMesh(new T.SphereGeometry(1,10,7),new T.MeshLambertMaterial({map:mottled}),bushes.length)
  bushes.forEach(([x,y,z,w,h],i)=>{
    temp.position.set(x,y,z);temp.scale.set(w*.73,h*.65,w*.73);temp.updateMatrix();inner.setMatrixAt(i,temp.matrix)
  })
  inner.castShadow=inner.receiveShadow=true;scene.add(inner)
  for(let [list,tex] of [[cards,leaf],[pines,needles]]){
    const mat=new T.MeshLambertMaterial({map:tex,side:T.DoubleSide,alphaTest:.37})
    const leaves=new T.InstancedMesh(new T.PlaneGeometry(),mat,list.length)
    list.forEach(([x,y,z,w,h,a,p,col,gain],i)=>{
      temp.position.set(x,y,z);temp.rotation.set(p,a,.15*sin(a),'YXZ');temp.scale.set(w,h,1);temp.updateMatrix()
      leaves.setMatrixAt(i,temp.matrix);leaves.setColorAt(i,color.setHex(col).multiplyScalar(gain))
    })
    leaves.castShadow=leaves.receiveShadow=true
    scene.add(leaves)
  }
}
function furniture(g){
  const dark=0x343b3c,wood=0x96603d
  for(let [x,z] of lamps){
    const pole=new T.Group();pole.position.y=ground(x,z);g.add(pole)
    if(x< -43||z>83){
      const silver=0xa5aeb3
      cylinder(pole,silver,x,0,z,.125,4.27,.065,12)
      for(const d of [-1,1]){
        rod(pole,silver,[x,3.62,z],[x+.57*d,4.06,z],.041)
        cylinder(pole,silver,x+.57*d,4,z,.064,.28,.19,16)
        cylinder(pole,0xfff8da,x+.57*d,4.28,z,.19,.107,.39,16)
        cylinder(pole,silver,x+.57*d,4.38,z,.42,.088,.16,16)
      }
      continue
    }
    cylinder(pole,dark,x,0,z,.16,.65,.117)
    cylinder(pole,dark,x,.65,z,.092,3.06,.057)
    cylinder(pole,dark,x,3.7,z,.20,.15,.27)
    cylinder(pole,0xfef8dc,x,3.85,z,.21,.52,.30,6)
    cylinder(pole,dark,x,4.37,z,.41,.21,.027,6)
    for(let i=0;i<6;i++)rod(pole,dark,[x+.20*cos(i*PI/3),3.85,z+.2*sin(i*PI/3)],[x+.3*cos(i*PI/3),4.37,z+.3*sin(i*PI/3)],.018)
  }
  for(let x of benchX)for(let z of benchZ){
    const dir=Math.sign(z)
    for(let i=0;i<5;i++)box(g,wood,x,.48,z+dir*(i*.118-.23),2.64,.067,.102)
    for(let i=0;i<4;i++)box(g,wood,x,.64+i*.105,z+dir*(.25+.014*i),2.64,.083,.061)
    for(let i of [-1,1]){
      rod(g,dark,[x+i,.01,z],[x+i,.48,z],.055)
      rod(g,dark,[x+i,.44,z],[x+i,1.01,z+dir*.34],.034)
    }
  }
  for(let i=0;i<4;i++){
    const a=i*PI/2,x=cos(a)*22-1,z=sin(a)*25+19
    if(i%2===1) continue
    cylinder(g,0x978e7b,x,.1,z-6,.45,.36,.24,6)
    cylinder(g,0xb9b1a2,x,.46,z-6,.15,1.1,.14,6)
    cylinder(g,0x827d74,x,1.56,z-6,.48,.14,.36,6)
    cylinder(g,0xcfc7bb,x,1.7,z-6,.23,.39,.22,6)
    cylinder(g,0x827d74,x,2.08,z-6,.63,.28,.09,6)
  }
}
function edgeLights(g){
  for(let d of [-1,1])for(let z of lampZ){
    const x=d*10.47-1.48,y=ground(x,z)
    cylinder(g,0x272d2d,x,y,z,.078,.59)
    cylinder(g,0xfff8e2,x,y+.59,z,.079,.1)
    cylinder(g,0x25282a,x,y+.69,z,.093,.053)
  }
}
function distanceScene(g,scene){
  for(let k=0;k<3;k++){
    const pts=[],cols=[]
    for(let i=0;i<=1024;i++){
      const a=(i%1024)*TAU/1024,r=238+k*69
      const h=8+sin(a*6+k)*5+sin(a*16)*2+sin(a*39)*.73+sin(a*84)*.43+rand()*1.07+33*Math.pow(Math.max(0,cos(a+.92)),7)+k*10
      for(const y of [-127,h]){
        pts.push(r*sin(a),y,r*cos(a))
        const col=new T.Color([0x304f30,0x456554,0x617976][k]).multiplyScalar(.75+rand()*.32)
        cols.push(...col.toArray())
      }
    }
    const geo=new T.BufferGeometry(),index=[]
    for(let i=0;i<2048;i+=2)index.push(i,i+1,i+2,i+1,i+3,i+2)
    geo.setAttribute('position',new T.Float32BufferAttribute(pts,3))
    geo.setAttribute('color',new T.Float32BufferAttribute(cols,3))
    geo.setIndex(index)
    scene.add(new T.Mesh(geo,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide})))
  }
  // Distant Seoul Tower provides a landmark beyond the southwest ridge.
  const x=-182,z=182
  cylinder(g,0xd6d5cf,x,46,z,1.52,21,.71)
  cylinder(g,0x818488,x,67,z,2.75,2.04,2.95)
  cylinder(g,0xf3eee6,x,69.04,z,2.96,1.2,2.07)
  cylinder(g,0xd5d5cd,x,70.24,z,.64,10,.14)
  for(let i=0;i<4;i++)cylinder(g,0xb34c3a,x,72+i*2,z,.58-i*.105,.91)
  const towers=[0xa5a39c,0x81858a,0xc8c2b8,0xbfc5c4,0x9b9994,0xb9ada3].map(color=>{
    const mat=new T.MeshLambertMaterial({color})
    mat.userData.kind=15
    return mat
  })
  for(let j=0;j<16;j++)for(let i=0;i<6;i++){
    const x=-253+22*j+6*rand(),z=-147+19*i+rand()*4.3
    if(i>=4&&x> -142)continue
    const y=x< -125?-42:x< -71?-18:-9
    let h=13+rand()*25
    if(i<=2&&j%4===1)h+=20
    const m=towers[Math.floor(rand()*towers.length)],w=10+rand()*7
    box(g,m,x,y+h/2,z,w,h,13)
    box(g,m,x-2,y+h+.96,z,w*.38,1.97,6.88)
  }
  for(let j=0;j<12;j++){
    const x=-201+rand()*8,z=-24+j*13.2,h=16+rand()*24
    const m=towers[j%6]
    box(g,m,x,h/2-35,z,31,h,11.7)
    box(g,m,x,h-34.4,z,31.4,1.25,12.14)
  }
  for(let j=0;j<17;j++){
    const x=-149+j%3*15,z=-46+Math.floor(j/3)*11.9
    const h=14+rand()*14
    const mat=towers[j%6]
    box(g,mat,x,h*.5-19,z,12,h,9.2)
    box(g,mat,x-1,h-17.93,z-2,6,2.16,3.7)
  }
  box(g,0x6b7469,-80,-39,-95,415,2,370)
  for(const [x,z,w,d,h] of [[63,2,24,61,13],[32,-76,54,31,14],[-25,-77,43,39,17],[-117,-26,53,21,13],[75,80,38,45,14],[-64,-74,34,37,19]]){
    box(g,0xc2bdb0,x,h/2-.4,z,w,h,d)
    for(let i=2;i<h;i+=3.45)box(g,0x485761,x,i,z,w+.18,1.76,d+.18)
    box(g,0xbfbeb6,x,h,z,w+.9,.76,d+.9)
  }
}
export async function world(scene,progress){
  const maps={},loader=new T.TextureLoader()
  const textures={
    path:['path','pavers_n','pavers_arm'],granite:['ashlar','ashlar_n','ashlar_arm'],
    grass:['grass','lawn_n'],asphalt:['asphalt','road_n','road_arm'],tile:['tile'],brick:['brick','brick_n'],
    limestone:['polished','polished_n'],retaining:['granite','wall_n'],pale:['walkway','walkway_n'],sill:['slab']
  }
  const files=[...new Set([...Object.values(textures).flat(),'bark','sky'])]
  progress(0,files.length+1)
  const [{scene:site}]=await Promise.all([fetch('/assets/campus.bin').then(async response=>{
    if(!response.ok)throw new Error('Model HTTP '+response.status)
    const glb=gunzipSync(new Uint8Array(await response.arrayBuffer()))
    const model=await new GLTFLoader().parseAsync(glb.buffer,'')
    progress();return model
  }),...files.map(async k=>{
    const t=maps[k]=await loader.loadAsync('/assets/'+k+'.webp')
    if(k==='sky')t.flipY=false
    t.userData.linear=k==='sky'||/_n$|_arm$/.test(k)
    t.name=k;t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;progress()
  })])
  const pal={aluminum:0xb1bbc0,spandrel:0x426173,warm:0xfff0c8,brick:0xac6b53,limestone:0xd4cebf,retaining:0x949084,pale:0xe6e4e0,trim:0xcfcfc8,base:0x726d63,roof:0x58636c,metal:0x27282c,sill:0xc3c2bb,glass:0x162331,lit:0x435660,brass:0xd9ad56,yellow:0xe7af3c,red:0x9e5847}
  Object.assign(pal,{
    inox:0xb4bcc0,panel:0xede6d6,cast:0xaba99f,enamel:0xe8e6e2,sandstone:0xd4bfaa,
    ochre:0xd3a469,lilac:0xb798bf,slate:0x3c4149,fluted:0x8abdc0,seafoam:0x6db5ae,
    smokePane:0x275562,lightPane:0x567d7d,inlay:0x98714b,cedar:0x764333,
    wheelstop:0x427567,chalk:0xecebe3,flagstone:0xbcb3a0
  })
  const finishes={inox:10,smokePane:5,lightPane:5,panel:18,enamel:18,sandstone:18,
    cast:19,ochre:10,lilac:10,fluted:20,seafoam:21,cedar:22,flagstone:23,inlay:22}
  const gain={granite:[.911,.998,1.117],sill:[2.86,3.28,3.9],brick:[1.42,.96,.91],limestone:[5.86,5.81,5.72],pale:[1.95,2.28,2.79],retaining:[1.73,2.04,2.65],tile:[11.4,10.9,9.7],grass:[.84,1.67,.67],path:[2,2.19,2.44],asphalt:[.85,.91,1]}
  for (const m of site.children){
    const name=m.name
    let col=gain[name]?new T.Color(...gain[name]):new T.Color(pal[name])
    const [photo,normal,arm]=textures[name]||[]
    const mat=new T.MeshLambertMaterial({color:col,map:maps[photo]||null,side:T.DoubleSide})
    mat.userData.detail=maps[normal]
    mat.userData.arm=maps[arm]
    if(finishes[name])mat.userData.kind=finishes[name]
    if(name==='brick')mat.userData.kind=12
    if(name==='limestone')mat.userData.kind=11
    if(name==='pale'||name==='sill'||name==='retaining')mat.userData.kind=9
    if(name==='aluminum')mat.userData.kind=10
    m.material=mat;m.receiveShadow=true;m.castShadow=true
  }
  scene.environment=maps.sky
  scene.add(site)
  const g=new T.Group()
  southScene(g);monuments(g,maps.grass);furniture(g);edgeLights(g);trees(g,scene,maps.bark);distanceScene(g,scene)
  combine(g,scene)
}

function southScene(g){
  const steel=0x646c71,lead=0x444d50,wood=0x926040,sand=0xb4ae9c
  // Signs are original text treatments, not logo reproductions.
  plaque(g,'중앙도서관 C10',-52.592,8.28,35.93,5.10,.89,PI/2,null,'#ffffff')
  plaque(g,'신공학관',-121.415,1.24,34.1,4.2,.635,PI/2,null,'#ffffff')
  // Each letter follows the radius of the elliptical canopy.
  for(const [i,ch] of [...'상록원'].entries()){
    const a=1.19-i*.237,theta=-PI+Math.atan2(2.07*cos(a),3.57*sin(a))
    plaque(g,ch,-18.3-3.57*cos(a)+.05*sin(theta),6.767,132.25-2.07*sin(a)+.05*cos(theta),
      .696,.711,theta,null,'#ffffff')
  }
  plaque(g,'과학관',-3.55,4.68,96.73,5.6,.89,PI+.060,'#364541','#ffffff','SCIENCE HALL')
  for(const [x,z,h] of extraTrees){
    let y=deckY(x,z)??0
    const r=h<6?.59:.83
    cylinder(g,0x4e4d43,x,y+.008,z,r,.025,r,20)
    cylinder(g,0x5e513c,x,y+.036,z,r-.07,.014,r-.07,20)
    for(let i=0;i<10;i++){
      const a=TAU*i/10
      rod(g,lead,[x+r*.33*cos(a),y+.061,z+r*.33*sin(a)],[x+(r-.09)*cos(a),y+.061,z+(r-.09)*sin(a)],.017)
    }
  }
  for(let [x,z,yaw] of [[-91.4,27.4,0],[-85.6,27.4,0],[-31.3,152,PI],[9,95.7,PI]]){
    const b=new T.Group();b.position.set(x,deckY(x,z)??0,z);b.rotation.y=yaw;g.add(b)
    for(let j=0;j<5;j++){
      box(b,wood,0,.47,-.26+j*.116,2.46,.062,.096)
      if(j!==4)box(b,wood,0,.64+j*.109,-.26-j*.017,2.46,.091,.061)
    }
    for(let j of [-1,1]){
      box(b,lead,.89*j,.232,.06,.09,.485,.27)
      box(b,steel,.89*j,.512,-.267,.071,.968,.094).rotation.x=-.11
    }
  }
  for(let [x,z] of [[-120,30.6],[-120,37.8],[-28.1,136.3],[-28.1,138.44]]){
    const y=ground(x,z)
    if(z>130){
      box(g,0xe1dfd7,x,y+.29,z,1.21,.58,1.61)
      box(g,0x51493a,x,y+.584,z,1.11,.023,1.51)
    }else{
      cylinder(g,sand,x,y,z,.502,.476,.657,18);cylinder(g,0x51493a,x,y+.47,z,.62,.031)
    }
    for(let k=0;k<14;k++){
      const a=k*2.3999,l=Math.sqrt(k/14)*.56
      ball(g,k%3?0x436a38:0x638746,x+l*cos(a),y+.577,z+l*sin(a),.207,.196)
      for(let j=0;j<2;j++){
        const q=a+j*2.2
        ball(g,k%3?0xda625b:0xe4b7c5,x+l*cos(a)+.11*sin(q),y+.757,z+l*sin(a)+.113*cos(q),.054,.043)
      }
    }
  }
}
