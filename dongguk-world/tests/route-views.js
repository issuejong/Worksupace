// Keep representative pedestrian sightlines visible together on an internal page.
// These fixtures use the real draw pass, camera collision, and walking surfaces.
import {Scene,PerspectiveCamera} from 'three'
import {world} from '../src/world.js'
import {renderer} from '../src/renderer.js'
import {student} from '../src/student.js'
import {ground,blocked,cameraRoom,shoulderRatio,stops} from '../src/walk.js'
const points=stops
const w=480,h=282
const stage=document.createElement('canvas'),scene=new Scene()
const gl=stage.getContext('webgl2',{alpha:false,antialias:false})
const gpu=await renderer(gl,true)
gpu.setSize(w,h)
await world(scene,()=>{})
const pose=await student(scene)
gpu.load(scene)
const camera=new PerspectiveCamera(60,w/h,.075,565)
for(const [i,p] of points.entries()){
  p.y=ground(p.x,p.z)
  if(blocked(p.x,p.z))throw Error('Blocked view '+i)
  p.facing=p.yaw
  const f=Math.sin(p.yaw),z=Math.cos(p.yaw),side=shoulderRatio(w/h),r=cameraRoom(p,f,z,4.45,p.pitch,side)
  const eye=r<1.58,d=eye?0:r
  camera.setViewOffset(w,h,0,eye?0:-h*.098,w,h)
  const x0=p.x-z*d*side,z0=p.z+f*d*side
  camera.position.set(x0-f*d,p.y+(eye?1.62:1.29)+d*Math.tan(p.pitch),z0-z*d)
  camera.lookAt(x0+f,p.y+(eye?1.62:1.29)-Math.tan(p.pitch),z0+z)
  pose(p,.016,3,0,!eye)
  gpu.render(scene,camera,p,!eye)
  const c=document.createElement('canvas')
  c.width=w;c.height=h
  c.getContext('2d').drawImage(stage,0,0)
  document.querySelector('main').append(c)
  if(gpu.stats().error)throw Error('WebGL draw '+i)
}
document.querySelector('output').textContent='완료'
