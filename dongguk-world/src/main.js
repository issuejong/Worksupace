import * as T from 'three'
import {startAnalytics} from './analytics.js'
import {renderer as createRenderer} from './renderer.js'
import {world} from './world.js'
import {student} from './student.js'
import {look} from './look.js'
import {paint,pickSpot,below} from './map.js'
import {gunzipSync} from 'three/addons/libs/fflate.module.js'
import {useGraph,findRoute,follow,remaining,distance} from './route.js'
import {advance,clamp,ground,cameraRoom,shoulderRatio,stops,shortName,place} from './walk.js'
import {deckY} from './paths.js'
import {useRoofs,canFly,takeOff,comeDown,settle,fly,airRoom} from './fly.js'

const $=s=>document.querySelector(s)
const view=$('#view'),hud=$('#hud'),sheet=$('#sheet'),stick=$('#stick'),knob=$('#stick i')
const slugs=stops.map(s=>s.slug)
let walking=false,destination=-1,route=[],anchorPoint
function mode(walk){
  walking=walk
  $('#jump').setAttribute('aria-pressed',!walking);$('#directions').setAttribute('aria-pressed',walking)
}
function finish(){
  route=[];destination=-1;anchorPoint=null;$('#route').hidden=true;lastMini=0;renderDirty=true
}
function guide(i){
  sheet.close();used()
  if(p.air){settle(p);wings()}
  if(distance(p,stops[i])<1.55){finish();notice('이미 이곳에 있어요');return}
  route=findRoute(p,stops[i])
  if(!route.length){finish();notice('길이 연결된 곳에서 다시 시도해 주세요');return}
  anchorPoint=null;destination=i
  $('#route span').textContent=shortName(i)
  $('#route').hidden=false
  direction()
}
function direction(){
  if(!route.length)return
  if(!anchorPoint||distance(p,anchorPoint)>.32){
    anchorPoint={x:p.x,z:p.z}
    route=follow(p,route)
    if(!route.length){
      const arrived=distance(p,stops[destination])<1.7
      if(arrived){
        p.facing=p.yaw=stops[destination].yaw;p.pitch=stops[destination].pitch
        release();notice(shortName(destination)+'에 도착했어요')
      }else notice('이 위치에서는 길을 찾을 수 없어요')
      finish();return
    }
    $('#route small').textContent='약 '+Math.ceil(remaining(p,route))+' m'
  }
  const turn=p.yaw-Math.atan2(route[0].x-p.x,route[0].z-p.z)
  $('#headingTo svg').style.transform='rotate('+turn+'rad)'
}
const sin=Math.sin,cos=Math.cos
const p={},keys=new Set()
let previousPlace="",first=false,fast=false,zoom=4.45,actual=zoom,closeTimer,renderDirty=true
let drag,pinch,joy,ax=0,az=0,lift=0,previous=0,fpsSamples=0,cost=0,lastMini=0
const coarse=matchMedia('(pointer:coarse)'), reduced=matchMedia('(prefers-reduced-motion:reduce)')
function notice(msg,time=1700){
  const el=$('#notice')
  el.textContent=msg;el.hidden=false
  clearTimeout(closeTimer);closeTimer=setTimeout(()=>el.hidden=true,time)
}
function used(){$('#tip').classList.add('used')}
function release(){
  keys.clear()
  drag=joy=pinch=undefined;ax=az=lift=0;knob.style.transform=''
}
// The buttons show what the next press does.
function wings(){
  const up=!!p.air&&!p.land
  hud.classList.toggle('flying',up)
  $('#fly').setAttribute('aria-pressed',up)
  $('#fly').setAttribute('aria-label',up?'내려오기':'날기')
}
function toggleFlight(){
  if(!canFly())return
  used();renderDirty=true
  if(p.land)p.land=null
  else if(p.air)notice(comeDown(p)?'가까운 길에 내려요':'여기서는 내릴 곳이 없어요')
  else{
    finish();takeOff(p)
    notice(coarse.matches?'오른쪽 화살표로 오르내려요':'Space 위로 · Q 아래로 · F 내려오기',3400)
  }
  wings()
}
function go(i,save=true){
  finish();release()
  if(save)history.replaceState(null,'',location.pathname+location.search+(i?'#'+slugs[i]:''))
  const s=stops[i]
  Object.assign(p,s,{y:ground(s.x,s.z),facing:s.yaw,air:false,land:null,rise:null});wings()
  $('#location').textContent=shortName(i);previousPlace=s.title
  actual=zoom;renderDirty=true;lastMini=0
  if(sheet.open)sheet.close()
}
function openSheet(map){
  release();used()
  $('#heading').textContent=map?'장소 이동':'산책 안내'
  $('#locations').hidden=!map;$('#guide').hidden=map
  if(map){
    const here=place(p.x,p.z)
    document.querySelectorAll('nav small').forEach((el,i)=>el.hidden=stops[i].title!==here)
    paint($('#atlas'),p,false,route)
  }
  sheet.showModal();sheet.scrollTop=0
}
function toggleCamera(){
  first=!first
  $('#camera').setAttribute('aria-pressed',first)
  $('#camera').setAttribute('aria-label',first?'3인칭 전환':'1인칭 전환')
  notice(first?'1인칭 시점':'3인칭 시점');used();renderDirty=true
}
function center(){p.yaw=p.facing;p.pitch=.13;zoom=4.45;used();renderDirty=true}
function reset(){go(0);if(first)toggleCamera();zoom=actual=4.45;notice('팔정도로 돌아왔어요');used()}
function input(){
  stops.forEach(({title},i)=>{
    const b=document.createElement('button')
    b.setAttribute('aria-label',title)
    b.innerHTML='<b>'+(i+1)+'</b>'+shortName(i)+'<small>현재 위치</small><svg><use href="#i-chevron"/></svg>'
    b.onclick=()=>walking?guide(i):go(i)
    $('#stops').append(b)
  })
  $('#jump').onclick=()=>mode(false)
  $('#directions').onclick=()=>mode(true)
  const atlas=$('#atlas')
  const picked=e=>pickSpot(atlas,e.clientX,e.clientY)
  atlas.onclick=e=>{
    const i=picked(e)
    if(i>=0)$('#stops').children[i].click()
  }
  atlas.onpointermove=e=>{if(e.pointerType==='mouse')atlas.style.cursor=picked(e)<0?'default':'pointer'}
  $('#endRoute').onclick=finish
  $('#headingTo').onclick=()=>{
    if(!route.length)return
    p.facing=p.yaw=Math.atan2(route[0].x-p.x,route[0].z-p.z)
    p.pitch=.08;renderDirty=true;used();direction()
  }
  $('#mini').onclick=$('#openMap').onclick=()=>openSheet(true)
  $('#camera').onclick=toggleCamera
  $('#center').onclick=center
  $('#help').onclick=()=>openSheet(false)
  $('#reset').onclick=reset
  $('#run').onclick=()=>{
    fast=!fast;$('#run').setAttribute('aria-pressed',fast)
    notice(p.air?fast?'빠르게 날기':'천천히 날기':fast?'빠르게 걷기':'보통 걸음');used()
  }
  $('#fly').hidden=!canFly()
  // A focused button would answer the space bar, which now means up.
  $('#fly').onclick=e=>{toggleFlight();if(e.detail)e.currentTarget.blur()}
  for(const [id,way] of [['#up',1],['#down',-1]]){
    const b=$(id)
    b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);lift=way;used()}
    b.onpointerup=b.onpointercancel=b.onlostpointercapture=()=>{if(lift===way)lift=0}
  }
  $('#close').onclick=()=>sheet.close()
  sheet.addEventListener('click',e=>{
    const r=sheet.getBoundingClientRect()
    if(e.target===sheet&&(e.clientY<r.top||e.clientX<r.left||e.clientY>r.bottom||e.clientX>r.right))sheet.close()
  })
  const handle=$('#handle')
  let sy
  handle.onpointerdown=e=>{handle.setPointerCapture(e.pointerId);sy=e.clientY}
  handle.onpointermove=e=>{if(sy!==undefined)sheet.style.transform='translateY('+Math.max(0,e.clientY-sy)+'px)'}
  handle.onlostpointercapture=handle.onpointercancel=handle.onpointerup=e=>{
    if(sy!==undefined&&e.type==='pointerup'&&e.clientY-sy>60)sheet.close()
    sy=undefined;sheet.style.transform=''
  }
  sheet.onclose=()=>{release();previous=0;renderDirty=true}
  addEventListener('blur',release)
  document.addEventListener('visibilitychange',()=>{release();previous=0;renderDirty=true})
  const moveKeys=['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowLeft','ArrowDown','ArrowRight','ShiftLeft','ShiftRight']
  addEventListener('keydown',e=>{
    if(sheet.open||e.ctrlKey||e.metaKey||e.altKey)return
    const climb=p.air&&['Space','KeyE','KeyQ'].includes(e.code)&&!(e.code==='Space'&&e.target.closest?.('button'))
    if(climb||moveKeys.includes(e.code)){keys.add(e.code);e.preventDefault();used()}
    if(e.repeat)return
    if(e.code==='Escape')finish()
    const call={KeyM:()=>openSheet(true),KeyC:center,KeyR:reset,KeyV:toggleCamera,KeyF:toggleFlight,KeyH:()=>openSheet(false)}[e.code]
    if(call){e.preventDefault();call()}
  })
  addEventListener('keyup',e=>keys.delete(e.code))
  function moveStick(e){
    if(joy?.id!==e.pointerId)return
    const x=(e.clientX-joy.x)/joy.r,z=(joy.y-e.clientY)/joy.r
    const l=Math.hypot(x,z),m=clamp((l-.10)/.9,0,1)
    const dx=x/(l||1)*m,dz=z/(l||1)*m
    ax=dx;az=dz
    knob.style.transform='translate('+dx*36+'px,'+ -dz*36+'px)'
  }
  stick.onpointerdown=e=>{
    if(joy)return
    const r=stick.getBoundingClientRect()
    joy={id:e.pointerId,x:r.left+r.width/2,y:r.top+r.height/2,r:r.width*.31}
    stick.setPointerCapture(e.pointerId);moveStick(e);used()
  }
  stick.onpointermove=moveStick
  stick.onpointerup=stick.onpointercancel=stick.onlostpointercapture=e=>{
    if(e.pointerId===joy?.id){joy=undefined;ax=az=0;knob.style.transform=''}
  }
  view.onpointerdown=e=>{
    if(e.button!==0)return
    if(drag){
      if(e.pointerType==='touch'&&!pinch&&!first){
        view.setPointerCapture(e.pointerId)
        pinch={id:e.pointerId,x:e.clientX,y:e.clientY,zoom,
          span:Math.max(1,Math.hypot(drag.x-e.clientX,drag.y-e.clientY))}
      }
      return
    }
    view.setPointerCapture(e.pointerId)
    drag={id:e.pointerId,x:e.clientX,y:e.clientY};used()
  }
  view.onpointermove=e=>{
    if(pinch&&drag){
      const touch=e.pointerId===pinch.id?pinch:e.pointerId===drag.id?drag:null
      if(!touch)return
      touch.x=e.clientX;touch.y=e.clientY
      zoom=clamp(pinch.zoom*pinch.span/Math.hypot(drag.x-pinch.x,drag.y-pinch.y),2.6,6)
      renderDirty=true;return
    }
    if(drag?.id!==e.pointerId)return
    look(p,e.clientX-drag.x,e.clientY-drag.y,e.pointerType==='mouse',first)
    drag.x=e.clientX;drag.y=e.clientY;renderDirty=true
  }
  view.onpointerup=view.onpointercancel=view.onlostpointercapture=e=>{
    if(drag?.id===e.pointerId){drag=pinch;pinch=undefined}
    else if(pinch?.id===e.pointerId)pinch=undefined
  }
  view.onwheel=e=>{if(!first){zoom=clamp(zoom+e.deltaY*.005,2.6,6);renderDirty=true}}
}
function fail(message){
  hud.hidden=true
  $('#loading').hidden=false
  $('#loading p').textContent=message
  $('#loading progress').hidden=true
  $('#loading button').hidden=false
  $('#loading button').onclick=()=>location.reload()
}
async function start(){
  const gl=view.getContext('webgl2',{alpha:false,antialias:false,powerPreference:'high-performance'})
  if(!gl){fail('3D 화면을 표시하려면 WebGL 2를 지원하는 브라우저에서 열어주세요.');return}
  const renderer=await createRenderer(gl,coarse.matches)
  view.addEventListener('webglcontextlost',e=>{e.preventDefault();renderer.setAnimationLoop(null);fail('3D 화면이 중단됐어요. 다시 불러와 주세요.')})
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(55,1,.054,720)
  let cap=coarse.matches?1.5:1.65
  function size(){
    const w=innerWidth,h=innerHeight
    renderer.setPixelRatio(Math.min(devicePixelRatio,cap,Math.sqrt(2600000/(w*h))))
    renderer.setSize(w,h,false)
    camera.clearViewOffset();camera.userData.offset=null
    camera.aspect=w/h;camera.fov=camera.userData.fov=clamp(62+9*(1-camera.aspect),55,71)
    camera.updateProjectionMatrix();renderDirty=true;lastMini=0
  }
  size()
  const progress=$('#loading progress')
  progress.value=0
  const linked=stops[slugs.indexOf(location.hash.slice(1))]
  if(linked)$('#loading p').textContent=linked.title+' 주변을 불러오고 있어요'
  const [studentPose]=await Promise.all([student(scene),world(scene,(amount=1,total)=>{if(total)progress.max=total;progress.value+=amount}),
    fetch('/assets/paths.bin').then(async response=>{
      if(!response.ok)throw Error('Navigation HTTP '+response.status)
      useGraph(gunzipSync(new Uint8Array(await response.arrayBuffer())))
    }).catch(e=>console.warn('경로를 직접 계산합니다.',e.message)),
    fetch('/assets/roofs.bin').then(async response=>{
      if(!response.ok)throw Error('Roofs HTTP '+response.status)
      useRoofs(gunzipSync(new Uint8Array(await response.arrayBuffer())))
    }).catch(e=>console.warn('날기를 끕니다.',e.message))])
  renderer.load(scene)
  const fromLink=()=>go(Math.max(0,slugs.indexOf(location.hash.slice(1))),false)
  fromLink();input()
  addEventListener('hashchange',fromLink)
  addEventListener('resize',()=>{size();release()})
  let lastRender=-1,still=0,rush=0
  let boundaryCooldown=0
  function frame(ms){
    if(document.hidden||sheet.open)return
    const dt=previous?clamp((ms-previous)/1000,0,.085):.016
    previous=ms
    const key=(a,b)=>Number(keys.has(a)||keys.has(b))
    let h=ax+key('KeyD','ArrowRight')-key('KeyA','ArrowLeft')
    let v=az+key('KeyW','ArrowUp')-key('KeyS','ArrowDown')
    const len=Math.hypot(h,v),climb=lift+key('Space','KeyE')-key('KeyQ')
    const drift=()=>p.air?Math.hypot(p.vx,p.vy,p.vz):0
    const busy=len||p.air&&(climb||p.land||p.rise!==null||drift()>.05)
    if(!busy&&!renderDirty&&still>.5&&(reduced.matches||ms-lastRender<90))return
    const fx=sin(p.yaw),fz=cos(p.yaw),oldX=p.x,oldZ=p.z,quick=fast||key('ShiftLeft','ShiftRight')
    const face=(x,z,rate)=>{
      const diff=Math.atan2(x,z)-p.facing
      p.facing+=Math.atan2(sin(diff),cos(diff))*(1-Math.exp(-dt*rate))
    }
    if(p.air){
      if(fly(p,{right:h,ahead:v,lift:climb,fast:quick},dt)&&ms>boundaryCooldown){
        notice('여기까지 날 수 있어요')
        boundaryCooldown=ms+5000
      }
      if(Math.hypot(p.vx,p.vz)>1.5)face(p.vx,p.vz,7)
      if(!p.air)wings()
    }else if(len){
      const step=(quick?4.85:2.05)*dt/Math.max(1,len)
      const dx=(v*fx-h*fz)*step,dz=(v*fz+h*fx)*step
      advance(p,dx,dz);face(dx,dz,17)
    }
    if(busy&&!drag&&ms-lastRender<120){
      fpsSamples++;cost+=ms-lastRender
      if(fpsSamples>=38){
        if(cost/fpsSamples>39&&cap>.82){cap=Math.max(.82,cap*.81);size()}
        cost=fpsSamples=0
      }
    }
    const speed=p.air?0:Math.hypot(p.x-oldX,p.z-oldZ)/(dt||1)
    if(!p.air&&len>.4&&speed<.04&&ms>boundaryCooldown){
      if(deckY(p.x+sin(p.facing)*.75,p.z+cos(p.facing)*.75)===null){
        notice('여기까지 걸을 수 있어요')
        boundaryCooldown=ms+5000
      }
    }
    if(!p.air)p.y+=(ground(p.x,p.z)-p.y)*(1-Math.exp(-dt*26))
    const side=shoulderRatio(camera.aspect)
    const d=p.air?airRoom(p,fx,fz,zoom*1.4,p.pitch,side):cameraRoom(p,fx,fz,zoom,p.pitch,side)
    actual=Math.min(d,actual+(d-actual)*(1-Math.exp(-dt*10)))
    const eye=first||actual<1.58
    const reach=eye?0:actual
    const height=eye?1.62:1.29
    // Look over the shoulders, keeping ground contact visible in portrait.
    const offset=eye?0:.098
    if(camera.userData.offset!==offset){
      camera.userData.offset=offset
      camera.setViewOffset(innerWidth,innerHeight,0,-innerHeight*offset,innerWidth,innerHeight)
    }
    // The view widens with speed.
    rush+=((reduced.matches?0:drift()/36)-rush)*(1-Math.exp(-dt*3))
    const fov=camera.userData.fov+rush*9
    if(Math.abs(fov-camera.fov)>.02){camera.fov=fov;camera.updateProjectionMatrix()}
    const x=p.x-fz*reach*side,z=p.z+fx*reach*side
    camera.position.set(x-fx*reach,p.y+height+reach*Math.tan(p.pitch),z-fz*reach)
    camera.lookAt(x+fx,p.y+height-Math.tan(p.pitch),z+fz)
    studentPose(p,dt,ms*.001,speed,!eye)
    renderer.render(scene,camera,p,!eye,drift()>4)
    if(route.length)direction()
    if(!lastMini||ms-lastMini>90){
      if($('#mini').offsetWidth)paint($('#miniMap'),p,true,route)
      lastMini=ms
    }
    const now=p.air?below(p.x,p.z):place(p.x,p.z)
    if(previousPlace!==now){
      previousPlace=now;$('#location').textContent=stops.find(s=>s.title===now)?.short??now
    }
    still=(busy||renderDirty)?0:still+dt
    renderDirty=false;lastRender=ms
  }
  frame(performance.now())
  const stats=renderer.stats()
  if(stats.error)throw Error('First frame GL '+stats.error)
  if(import.meta.env.DEV)console.info('C++ / WebGL 2',stats)
  hud.hidden=false;$('#loading').hidden=true
  renderer.setAnimationLoop(ms=>{
    try{frame(ms)}
    catch(error){
      renderer.setAnimationLoop(null)
      console.error(error)
      fail('3D 화면을 갱신하지 못했어요. 다시 불러와 주세요.')
    }
  })
  setTimeout(used,8500)
}
start().catch(e=>{console.error(e);fail('캠퍼스를 불러오지 못했어요. 연결 상태를 확인하고 다시 시도해 주세요.')})
if(import.meta.env.PROD)startAnalytics(location.origin)
