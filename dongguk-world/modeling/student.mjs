// Offline only. Input: the approved DONGGUK-UNIV GLB and a folder containing
// the three male, in-place FBXs. No FBX, Unity scenes or controller files ship.
import fs from 'node:fs'
import path from 'node:path'
import {createRequire} from 'node:module'
import {gzipSync} from 'node:zlib'
import {AnimationMixer,Matrix4,Vector3,Quaternion,BufferGeometry,Float32BufferAttribute} from 'three'
import {mergeVertices} from 'three/addons/utils/BufferGeometryUtils.js'

const sharp=createRequire(import.meta.url)('sharp')
const [, ,model,folder]=process.argv
if(!folder)throw Error('node modeling/student.mjs DONGGUK-UNIV.glb <fbx-directory>')
const file=fs.readFileSync(model),size=file.readUInt32LE(12)
const gltf=JSON.parse(file.subarray(20,20+size)),bin=file.subarray(28+size)
function bytes(id){
  const {byteOffset=0,byteLength}=gltf.bufferViews[id]
  return bin.subarray(byteOffset,byteOffset+byteLength)
}
function attr(id){
  const a=gltf.accessors[id],b=bytes(a.bufferView)
  const Type={5123:Uint16Array,5126:Float32Array}[a.componentType]
  if(!Type||a.byteOffset||b.length!==a.count*Number(a.type.at(-1))*Type.BYTES_PER_ELEMENT)throw Error('Unexpected GLB format')
  return new Type(b.buffer,b.byteOffset,b.length/Type.BYTES_PER_ELEMENT)
}
const world=[],parent=[]
function visit(i,p){
  const n=gltf.nodes[i]
  const m=new Matrix4().compose(new Vector3(...(n.translation||[])),new Quaternion(...(n.rotation||[])),new Vector3(...(n.scale||[1,1,1])))
  parent[i]=p
  world[i]=p==null?m:world[p].clone().multiply(m)
  for(const j of n.children||[])visit(j,i)
}
for(const i of gltf.scenes[0].nodes)visit(i)
const source={Hips:'hips',Spine:'spine',Chest:'chest',UpperChest:'chest',Neck:'neck',Head:'head'}
for(const side of ['Left','Right']){
  for(const [k,v] of Object.entries({Shoulder:'shoulder',UpperArm:'upperArm',LowerArm:'forearm',Hand:'hand',UpperLeg:'thigh',LowerLeg:'shin',Foot:'foot',Toes:'toe'}))
    source[side+'_'+k]=v+side[0]
}
for(const side of ['Left','Right']){
  for(const [digit,bone] of Object.entries({Thumb:'thumb',Index:'indexFinger',Middle:'middleFinger',Ring:'ringFinger',Pinky:'pinky'})){
    for(const [i,segment] of ['Proximal','Intermediate','Distal'].entries())
      source[side+'_'+digit+segment]=bone+'0'+(i+1)+side[0]
  }
}
const names=Object.keys(source)
const nodes=names.map(name=>gltf.nodes.findIndex(n=>n.name===name))
function joint(id){
  while(id!=null&&!nodes.includes(id))id=parent[id]
  return nodes.indexOf(id)
}
const height=1.76
const rest=nodes.map(i=>new Vector3().setFromMatrixPosition(world[i]).multiplyScalar(height))
const joints=nodes.map((i,k)=>({name:names[k],parent:joint(parent[i]),pos:rest[k].toArray()}))
if(joints.some((j,k)=>j.parent>=k||k>0&&j.parent<0))throw Error('Invalid joint hierarchy')

// Only include the joint channels used by this character. The 52 joint
// transforms fit in the WebGL 2 minimum of 256 vertex uniform vectors.
const chunks=[],meshes=[]
function append(array){
  const b=Buffer.from(array.buffer,array.byteOffset,array.byteLength)
  chunks.push(b)
  return b.length
}
for(const n of gltf.nodes.filter(n=>n.mesh!==undefined)){
  const matrix=world[gltf.nodes.indexOf(n)]
  const a=gltf.meshes[n.mesh].primitives[0].attributes
  const g=new BufferGeometry()
  for(const [k,id,num] of [['position',a.POSITION,3],['normal',a.NORMAL,3],['uv',a.TEXCOORD_0,2],['skinIndex',a.JOINTS_0,4],['skinWeight',a.WEIGHTS_0,4]])
    g.setAttribute(k,new Float32BufferAttribute(attr(id),num))
  g.applyMatrix4(matrix).scale(height,height,height)
  const {skinIndex,skinWeight}=g.attributes
  const ids=gltf.skins[n.skin].joints.map(joint)
  for(let i=0;i<skinIndex.count;i++){
    const weights=new Map()
    for(let c=0;c<4;c++){
      const id=ids[skinIndex.getComponent(i,c)]
      weights.set(id,(weights.get(id)||0)+skinWeight.getComponent(i,c))
    }
    const pairs=[...weights].sort((a,b)=>b[1]-a[1])
    for(let c=0;c<4;c++){
      skinIndex.setComponent(i,c,pairs[c]?.[0]??0)
      skinWeight.setComponent(i,c,pairs[c]?.[1]??0)
    }
  }
  const indexed=mergeVertices(g,1e-6)
  const count=indexed.attributes.position.count
  for(const key of ['position','normal','uv','skinIndex','skinWeight'])append(indexed.attributes[key].array)
  append(Uint32Array.from(indexed.index.array))
  meshes.push({count,indices:indexed.index.count})
}
const images=[]
for(const [i,image] of gltf.images.entries()){
  const data=await sharp(bytes(image.bufferView)).resize(i?768:2048).webp({quality:i?96:89,alphaQuality:100}).toBuffer()
  images.push(append(data))
}

// Three r180 assumes every animated channel has a model. This pack includes
// orphan curves. Ignore those links in memory, without modifying node_modules.
const loader=import.meta.resolve('three/addons/loaders/FBXLoader.js')
const code=fs.readFileSync(new URL(loader),'utf8')
  .replace("from 'three'", "from '"+import.meta.resolve('three')+"'")
  .replaceAll("from '../","from '"+new URL('../',loader).href)
  .replace(/(const modelID = connections\.get\( child.ID \)\.parents\.filter[^;]+;\s*}\s*\)\[ 0 \])\.ID;/,'$1?.ID;')
const {FBXLoader}=await import('data:text/javascript;base64,'+Buffer.from(code).toString('base64'))
const up=new Quaternion().setFromAxisAngle(new Vector3(1,0,0),-Math.PI/2)
const pos=o=>o.getWorldPosition(new Vector3()).applyQuaternion(up).multiplyScalar(.01)
const rot=o=>o.getWorldQuaternion(new Quaternion()).premultiply(up)
const clips={}
for(const [key,name] of Object.entries({idle:'Idle01',walk:'Walk01_Forward',run:'Run01_Forward'})){
  const fbx=fs.readFileSync(path.join(folder,'HumanM@'+name+'.fbx'))
  const rig=new FBXLoader().parse(fbx.buffer.slice(fbx.byteOffset,fbx.byteOffset+fbx.byteLength),'')
  rig.updateMatrixWorld(true)
  const bones=Object.values(source).map(name=>rig.getObjectByName('B-'+name))
  const inv=bones.map(b=>rot(b).invert())
  // Align rest directions before applying the source rotation, since the
  // jacket model has slightly lowered elbows even in the bind pose.
  for(const [i,k] of names.entries()){
    if(!/_(UpperArm|LowerArm|UpperLeg|LowerLeg)$/.test(k))continue
    const from=rest[i+1].clone().sub(rest[i]).normalize()
    const to=pos(bones[i+1]).sub(pos(bones[i])).normalize()
    inv[i].multiply(new Quaternion().setFromUnitVectors(from,to))
  }
  const clip=rig.animations[0],mixer=new AnimationMixer(rig)
  mixer.clipAction(clip).play()
  const frames=Math.round(clip.duration*30),data=[]
  for(let i=0;i<frames;i++){
    mixer.setTime(i*clip.duration/frames)
    rig.updateMatrixWorld(true)
    const hip=pos(bones[0])
    data.push(hip.x,hip.y-.98,hip.z-.03)
    for(const side of ['L','R']){
      const ankle=pos(rig.getObjectByName('B-foot'+side)),toe=pos(rig.getObjectByName('B-toe'+side))
      data.push(Math.max(0,Math.min(ankle.y-.128,toe.y-.031)))
    }
    for(const [j,b] of bones.entries()){
      const q=rot(b).multiply(inv[j]).normalize()
      if(q.w<0)q.set(-q.x,-q.y,-q.z,-q.w)
      data.push(...q.toArray())
    }
  }
  if(!frames||!data.every(Number.isFinite))throw Error('Bad motion '+name)
  clips[key]={frames,duration:clip.duration,samples:data.map(n=>Math.round(n*32767))}
}
const header=Buffer.from(JSON.stringify({version:1,joints,meshes,clips,images}))
const length=Buffer.alloc(4)
length.writeUInt32LE(header.length)
const raw=Buffer.concat([length,header,Buffer.alloc((4-header.length%4)%4),...chunks])
const packed=gzipSync(raw,{level:9})
fs.writeFileSync('public/assets/student.bin',packed)
console.log(meshes,images,packed.length)
