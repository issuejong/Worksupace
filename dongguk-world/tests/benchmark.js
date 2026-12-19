// Development-only reproducible camera sweep. No user data or network metrics are sent.
import {PerspectiveCamera,Scene} from 'three'
import {world} from '../src/world.js'
import {student} from '../src/student.js'
import {renderer} from '../src/renderer.js'
import {ground,cameraRoom,shoulderRatio,stops,advance} from '../src/walk.js'

const canvas=document.getElementById('stage'),output=document.getElementById('results')
const start=performance.now()
const args=new URL(location.href).searchParams
const seconds=Number(args.get('seconds')||600)
const mobile=args.get('mobile')!=='0'
const w=mobile?390:1280,h=mobile?844:720,ratio=Number(args.get('dpr')||(mobile?1.5:1))
const context=canvas.getContext('webgl2',{alpha:false,antialias:false,powerPreference:'high-performance'})
const gpu=await renderer(context,mobile)
gpu.setPixelRatio(ratio);gpu.setSize(w,h)
const scene=new Scene(),camera=new PerspectiveCamera(64,w/h,.075,565)
await world(scene,()=>{})
const pose=await student(scene)
gpu.load(scene)
const marks=[],durations=[],byStop=stops.map(()=>[])
let previous,firstFrame,origin,which=-1
let lastReport=0
const percentile=(v,p)=>v.length?v.slice().sort((a,b)=>a-b)[Math.floor(p*.01*(v.length-1))]:0
function inspect(sec,done){
  const round=v=>Math.round(v*10)/10
  const text=JSON.stringify({sec:round(sec),frames:durations.length,initialMs:round(firstFrame-start),
    width:canvas.width,height:canvas.height,p50:round(percentile(durations,50)),
    p95:round(percentile(durations,95)),p99:round(percentile(durations,99)),
    within33ms:round(100*durations.filter(d=>d<=1000/30+.06).length/Math.max(1,durations.length)),
    byStopP95:byStop.map(list=>round(percentile(list,95))),marks,done})
  output.textContent=text;console.info('BENCH '+text)
}
function render(t){
  if(!firstFrame)firstFrame=t
  const sec=(t-firstFrame)*.001
  if(sec>=seconds){inspect(sec,true);return}
  const dt=previous?Math.min(.085,(t-previous)/1000):.016
  const i=Math.floor(sec/6)%stops.length
  if(i!==which){which=i;origin={...stops[i]}}
  if(previous){
    durations.push(t-previous);byStop[i].push(t-previous)
  }
  previous=t
  const p=origin,local=sec%6
  if(local<2.9)advance(p,dt*1.7*Math.sin(p.facing=p.yaw),dt*1.7*Math.cos(p.yaw))
  const yaw=p.yaw+Math.max(0,local-2.9)*2.028
  const fx=Math.sin(yaw),fz=Math.cos(yaw),pitch=p.pitch+.09*Math.sin(t*.0018)
  p.y=ground(p.x,p.z)
  const side=shoulderRatio(w/h),r=cameraRoom(p,fx,fz,4.45,pitch,side)
  const eye=r<1.58,d=eye?0:r,x=p.x-d*fz*side,z=p.z+d*fx*side
  const y=p.y+(eye?1.62:1.29)
  camera.setViewOffset(w,h,0,eye?0:-h*.098,w,h)
  camera.position.set(x-d*fx,y+d*Math.tan(pitch),z-d*fz)
  camera.lookAt(x+fx,y-Math.tan(pitch),z+fz)
  pose(p,dt,sec,local<2.9?1.7:0,!eye)
  gpu.render(scene,camera,p,!eye)
  if(sec>=lastReport){
    const stats=gpu.stats()
    if(stats.error)throw Error('GL '+stats.error)
    if(marks.length<10)marks.push([i,stats.draws,stats.triangles])
    if(lastReport%60===0)inspect(sec,false)
    lastReport+=6
  }
  requestAnimationFrame(render)
}
requestAnimationFrame(render)
