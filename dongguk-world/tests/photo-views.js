// Draw the campus through a camera solved from a photograph, so that the two can be laid
// side by side. ?at=x,y,z,yaw,pitch,roll&f=focal/width&shift=x,y&box=l,t,r,b[&walk=x,z,yaw]
// &phone uses the mobile settings. Angles are degrees, yaw runs from +z (south) towards +x (east). shift is a share of the width.
import {Scene,PerspectiveCamera,Matrix4,Vector3} from 'three'
import {world} from '../src/world.js'
import {renderer} from '../src/renderer.js'
import {student} from '../src/student.js'
import {ground} from '../src/walk.js'

const query=new URLSearchParams(location.search),list=(k,d)=>(query.get(k)??d).split(',').map(Number)
const canvas=document.querySelector('canvas'),w=innerWidth,h=innerHeight
const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,preserveDrawingBuffer:true})
const gpu=await renderer(gl,query.has('phone')),scene=new Scene()
gpu.setPixelRatio(devicePixelRatio);gpu.setSize(w,h)
await world(scene,()=>{})
const pose=await student(scene)
gpu.load(scene)
const [x,y,z,yaw,pitch,roll]=list('at','0,9.25,-44.2,0,-4.5,0').map((v,i)=>i<3?v:v*Math.PI/180)
const [l,t,r,b]=list('box','0,0,1,1'),[sx,sy]=list('shift','0,0'),focal=Number(query.get('f')??.46)
const camera=new PerspectiveCamera(50,w/h,.075,565)
// The box is a crop of the photograph; express its centre as an off-axis frustum.
const wide=1/(r-l),tall=wide*w/h
const m=new Matrix4().makePerspective(-1,1,1,-1,.075,565).elements
m[0]=2*focal*wide;m[5]=2*focal*tall
camera.projectionMatrix.fromArray(m)
camera.userData.shift=true
const ratio=h/w*(r-l)/(b-t)            // photo height over width
const cx=((l+r)/2-.5+sx),cy=((t+b)/2-.5)*ratio+sy
const ahead=new Vector3(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch))
const right=new Vector3().crossVectors(ahead,new Vector3(0,1,0)).normalize(),up=new Vector3().crossVectors(right,ahead)
const R=right.clone().multiplyScalar(Math.cos(roll)).addScaledVector(up,-Math.sin(roll)),U=up.clone().multiplyScalar(Math.cos(roll)).addScaledVector(right,Math.sin(roll))
// The renderer keeps the image upright, so a small off-centre crop is turned towards instead of sheared.
const look=ahead.clone().multiplyScalar(focal).addScaledVector(R,cx).addScaledVector(U,-cy).normalize()
const sheared=Math.abs(cx)<1e-3
camera.position.set(x,y,z)
camera.up.set(0,1,0)
camera.lookAt(new Vector3().copy(camera.position).add(sheared?ahead:look))
if(sheared)m[9]=2*cy*tall*-1,camera.projectionMatrix.fromArray(m)
const p={x,y:0,z,facing:0,pitch:0,yaw:0},walker=query.has('walk')
if(walker){
  const [a,c,turn]=list('walk','0,0,0')
  Object.assign(p,{x:a,z:c,y:ground(a,c),facing:turn*Math.PI/180})
  pose(p,.016,3,0,true)
}else p.y=0
gpu.render(scene,camera,p,walker)
gpu.render(scene,camera,p,walker)
const s=gpu.stats()
// ?time=60 draws that many frames and waits for the GPU, so a hidden tab still gives a usable figure.
const frames=Number(query.get('time')??0),pixel=new Uint8Array(4)
if(frames){
  const begin=performance.now()
  for(let i=0;i<frames;i++){gpu.render(scene,camera,p,walker);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel)}
  s.ms=+((performance.now()-begin)/frames).toFixed(2)
}
document.title='완료 '+JSON.stringify(s)
console.info('RESULT',JSON.stringify(s))
