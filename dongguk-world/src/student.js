import {BufferAttribute,BufferGeometry,Group,Mesh,MeshLambertMaterial,TextureLoader} from 'three'
import {gunzipSync} from 'three/addons/libs/fflate.module.js'
import {gait} from './gait.js'

export function decodeStudent(bytes){
  const raw=gunzipSync(bytes)
  const size=new DataView(raw.buffer,raw.byteOffset).getUint32(0,true)
  const info=JSON.parse(new TextDecoder().decode(raw.subarray(4,4+size)))
  if(info.version!==1||info.joints.length>52)throw Error('Unsupported student rig')
  let at=4+Math.ceil(size/4)*4
  function read(Type,n){
    const view=new Type(raw.buffer,raw.byteOffset+at,n)
    at+=view.byteLength
    return view
  }
  const geometries=info.meshes.map(({count,indices})=>{
    const geometry=new BufferGeometry()
    for(const [key,n] of [['position',3],['normal',3],['uv',2],['skinIndex',4],['skinWeight',4]])
      geometry.setAttribute(key,new BufferAttribute(read(Float32Array,n*count),n))
    geometry.setIndex(new BufferAttribute(read(Uint32Array,indices),1))
    return geometry
  })
  const pictures=info.images.map(n=>read(Uint8Array,n))
  if(at!==raw.length)throw Error('Invalid student data')
  return {...info,geometries,pictures}
}

export async function student(scene){
  const res=await fetch('/assets/student.bin')
  if(!res.ok)throw Error('Student HTTP '+res.status)
  const {joints,clips,geometries,pictures}=decodeStudent(new Uint8Array(await res.arrayBuffer()))
  const avatar=new Group(),animate=gait(joints,clips)
  const maps=await Promise.all(pictures.map(async bytes=>{
    const url=URL.createObjectURL(new Blob([bytes],{type:'image/webp'}))
    try{
      const map=await new TextureLoader().loadAsync(url)
      map.flipY=false
      return map
    }finally{URL.revokeObjectURL(url)}
  }))
  for(const [i,g] of geometries.entries()){
    const material=new MeshLambertMaterial({map:maps[i]})
    material.userData.kind=14
    const part=new Mesh(g,material)
    part.name=i?'DONGGUK':'Student'
    part.userData.actor=true
    part.userData.palette=animate.palette
    part.castShadow=i===0
    avatar.add(part)
  }
  scene.add(avatar)
  return (p,dt,t,speed,visible)=>{
    if(!visible)return
    avatar.position.set(p.x,p.y,p.z)
    avatar.rotation.y=p.facing
    animate.update(p,dt,t,speed)
  }
}
