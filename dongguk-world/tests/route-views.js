// Keep representative pedestrian sightlines visible together on an internal page.
// These fixtures use the real draw pass, camera collision, and walking surfaces.
import {Scene,PerspectiveCamera} from 'three'
import {world} from '../src/world.js'
import {renderer} from '../src/renderer.js'
import {student} from '../src/student.js'
import {ground,blocked,cameraRoom,shoulderRatio,stops} from '../src/walk.js'
const points=[
  stops[0],{x:-1.55,z:5,yaw:-.043,pitch:-.17},
  {x:-46,z:35.3,yaw:-1.18,pitch:-.234},{x:-100,z:33.6,yaw:-1.57,pitch:0},
  {x:-109.2,z:33.43,yaw:0,pitch:.18},{x:-108.7,z:32.41,yaw:1.57,pitch:-.054},
  {x:-90.7,z:31.82,yaw:1.57,pitch:-.121},{x:-70.6,z:31.57,yaw:-1.57,pitch:.123},
  {x:-50.3,z:43.7,yaw:.01,pitch:.091},{x:-73.9,z:109,yaw:1.57,pitch:-.25},
  {x:-54,z:109,yaw:-1.57,pitch:.32},{x:-48,z:112,yaw:.49,pitch:-.13},
  {x:-27.6,z:128.65,yaw:1.416,pitch:-.19},{x:-30.1,z:147.8,yaw:.13,pitch:-.158},
  {x:-38,z:132.86,yaw:-2.91,pitch:.069},{x:-48,z:79,yaw:3.14,pitch:.04},
  {x:-48.5,z:59,yaw:3.14,pitch:.005},{x:-52,z:34,yaw:1.65,pitch:.063},
  {x:-37.2,z:-44.4,yaw:-2.92,pitch:.16},{x:-46.9,z:-71.7,yaw:-2.41,pitch:.17},
  {x:-66.9,z:-89.6,yaw:-1.09,pitch:.096},{x:-89.5,z:-77.2,yaw:-1.38,pitch:.04},
  {x:-113.5,z:-68.8,yaw:-2.06,pitch:.15},{x:-136,z:-83,yaw:-2.08,pitch:.124},
  {x:-155.7,z:-95.3,yaw:-2.52,pitch:.07},{x:-171,z:-115.8,yaw:-2.46,pitch:.03},
  stops[10],stops[12],
  {x:-159,z:-92.8,yaw:-.11,pitch:.13},{x:-162.9,z:-72.3,yaw:-.45,pitch:.14},
  {x:-169.7,z:-64.1,yaw:-1.54,pitch:.13},{x:-184.5,z:-72.9,yaw:-2.7,pitch:.07},
  stops[11],{x:-200,z:-105,yaw:1.22,pitch:-.136}
]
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
