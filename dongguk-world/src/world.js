import * as T from 'three'
import {deckY,inside,posts,plan,lawns} from './paths.js'
import {unpack} from './pack.js'
import {addZone,zoneMaps} from './zones.js'
import {area} from './renderer.js'

let seed=21399
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const TAU=Math.PI*2
const {sin,cos,PI}=Math
const zones=['plaza','center','around','ground','south','north','east']
function plaque(scene,{text,at:[x,y,z],turn,size:[w,h],ink:color,back:background,sub:subtitle}){
  const sheet=document.createElement("canvas");sheet.width=768;sheet.height=Math.round(768*h/w)
  {const ctx=sheet.getContext("2d"),s=768
    if(background){ctx.fillStyle=background;ctx.fillRect(0,0,s,s)}
    else{
      ctx.shadowColor='#252b31';ctx.shadowOffsetX=3;ctx.shadowOffsetY=5;ctx.shadowBlur=4
    }
    ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=color
    ctx.font=(background?'600 ':'800 ')+Math.round(sheet.height*(subtitle?.55:background?.63:.79))+'px system-ui,sans-serif'
    if(!background){
      ctx.fillStyle='#464649'
      for(let i=8;i>=2;i-=2)ctx.fillText(text,s/2+i*.45,sheet.height*.50+i,s*.93)
      ctx.fillStyle=color;ctx.shadowColor='transparent'
      ctx.lineWidth=2;ctx.strokeStyle='#515458'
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
  const obj=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshLambertMaterial({map}))
  if(!background)obj.material.userData.kind=13
  obj.position.set(x,y,z);obj.rotation.y=turn*PI/180
  obj.castShadow=obj.receiveShadow=true
  scene.add(obj)
}
// Tufts that catch the light just above the lawn. Each patch is small enough for
// the renderer to skip it outside the near field.
function lawnDetail(scene){
  seed=21399
  const geo=new T.BufferGeometry(),xyz=[],tint=[],normals=[]
  for(let j=0;j<5;j++){
    const a=j*2.399,x=.043*cos(a),z=.043*sin(a),w=.009+rand()*.005
    xyz.push(x-z*w*23,-.005,z+x*w*23,x+z*w*23,-.005,z-x*w*23,x*1.61,.022+rand()*.026,z*1.61)
    for(let k=0;k<3;k++){
      const gain=k===2?1.5:.62
      tint.push(.155*gain,.205*gain,.030*gain)
      normals.push(.34*cos(a),.95,.34*sin(a))
    }
  }
  geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
  geo.setAttribute('color',new T.Float32BufferAttribute(tint,3))
  geo.setAttribute('normal',new T.Float32BufferAttribute(normals,3))
  const mat=new T.MeshLambertMaterial({side:T.DoubleSide,vertexColors:true})
  mat.userData.kind=27
  const at=new T.Object3D(),cells=new Map()
  // The last shape drawn on the plan decides what covers a spot.
  const turf=(x,z)=>{let kind;for(const shape of plan)if(inside(x,z,shape.pts))kind=shape.kind;return kind==='grass'}
  for(const {pts} of lawns){
    const xx=pts.map(p=>p[0]),zz=pts.map(p=>p[1]),l=Math.min(...xx),t=Math.min(...zz),w=Math.max(...xx)-l,h=Math.max(...zz)-t
    for(let i=0;i<w*h*8;i++){
      const x=l+rand()*w,z=t+rand()*h
      if(deckY(x,z)===null||!turf(x,z))continue
      const key=Math.floor(x/12)+','+Math.floor(z/12)
      if(!cells.has(key))cells.set(key,[])
      cells.get(key).push([x,deckY(x,z)+.03,z])
    }
  }
  for(const batch of cells.values()){
    const tufts=new T.InstancedMesh(geo,mat,batch.length)
    batch.forEach(([x,y,z],i)=>{
      at.position.set(x,y,z);at.scale.setScalar(.6+rand()*.7);at.rotation.y=rand()*TAU
      at.updateMatrix();tufts.setMatrixAt(i,at.matrix)
    })
    scene.add(tufts)
  }
}
// A static, world-aligned contact mask supplements the height buffer:
// it can see the ground beside a wall, under a crown or a parked car.
function contactShade(){
  const el=document.createElement('canvas'),size=el.width=el.height=2048,c=el.getContext('2d')
  c.fillStyle='white';c.fillRect(0,0,size,size)
  c.scale(size/area.size,size/area.size);c.translate(area.size/2-area.x,area.size/2-area.z)
  for(const {kind,pts} of plan){
    if(kind!=='building')continue
    c.beginPath()
    for(const [x,z] of pts)c.lineTo(x,z)
    c.closePath()
    for(const width of [4.2,2.4,1.5,.82]){
      c.strokeStyle='rgba(0,0,0,.17)';c.lineWidth=width;c.stroke()
    }
  }
  for(const [x,z,r] of posts){
    c.save();c.translate(x,z);c.scale(r*1.35+.42,r*1.35+.42)
    const fill=c.createRadialGradient(0,0,.06,0,0,1)
    fill.addColorStop(0,'rgba(0,0,0,.6)');fill.addColorStop(.41,'rgba(0,0,0,.26)');fill.addColorStop(1,'rgba(0,0,0,0)')
    c.fillStyle=fill;c.fillRect(-1,-1,2,2);c.restore()
  }
  const shade=new T.CanvasTexture(el)
  shade.name='groundShade';shade.flipY=false;shade.userData.linear=true
  return shade
}
export async function world(scene,progress){
  const maps={},loader=new T.TextureLoader(),files=[...zoneMaps,'sky']
  progress(0,files.length+zones.length+1)
  const [parts]=await Promise.all([Promise.all(zones.map(async name=>{
    const response=await fetch('/assets/'+name+'.bin')
    if(!response.ok)throw Error('Model HTTP '+response.status)
    const zone=unpack(new Uint8Array(await response.arrayBuffer()))
    progress();return zone
  })),...files.map(async k=>{
    const t=maps[k]=await loader.loadAsync('/assets/'+k+'.webp')
    if(k==='sky')t.flipY=false
    t.userData.linear=k==='sky'||/_n$|_arm$/.test(k)
    t.name=k;t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;progress()
  })])
  scene.environment=maps.sky
  scene.userData.groundShade=contactShade()
  for(const zone of parts){
    addZone(scene,zone,maps)
    for(const sign of zone.signs)plaque(scene,sign)
  }
  lawnDetail(scene)
}
