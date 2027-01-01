import {clamp,ground,blocked} from './walk.js'

// Heights of the highest surface over every square metre, written by modeling/roofs.mjs.
// low and step turn its bytes into metres; reach is how far from the centre visitors can fly.
export const sky={x:20,z:20,size:690,low:-45,step:.5,reach:330,high:140}
const CLEAR=2.2,CLIMB=30                 // room kept under the feet, fastest climb over a building
let tops
export function useRoofs(bytes){
  const {size}=sky
  if(bytes.length!==size*size)throw Error('Unexpected roof heights')
  tops=Uint8Array.from(bytes)
  for(let i=0;i<tops.length;i++)if(i%size)tops[i]+=tops[i-1]
}
export const canFly=()=>!!tops
// Highest surface within margin metres, so that nobody brushes along a wall.
export function roof(x,z,margin=1){
  const {size}=sky,i=Math.floor(x-sky.x+size/2),j=Math.floor(z-sky.z+size/2)
  let most=0
  for(let b=Math.max(0,j-margin);b<=Math.min(size-1,j+margin);b++)for(let a=Math.max(0,i-margin);a<=Math.min(size-1,i+margin);a++)most=Math.max(most,tops[b*size+a])
  return sky.low+most*sky.step
}
export function takeOff(p){
  Object.assign(p,{air:true,vx:0,vy:0,vz:0,rise:Math.max(roof(p.x,p.z)+CLEAR,p.y+15),land:null})
}
const away=(x,z)=>Math.hypot(x-sky.x,z-sky.z)
// The nearest open spot of the walking surface below the sky.
export function landing(x,z){
  const fits=(a,b)=>!blocked(a,b,.45)&&roof(a,b)-ground(a,b)<1.6&&away(a,b)<sky.reach
  if(fits(x,z))return {x,z}
  for(let r=1;r<260;r++){
    const n=Math.ceil(r*5)
    for(let i=0;i<n;i++){
      const a=i/n*Math.PI*2,q={x:x+r*Math.sin(a),z:z+r*Math.cos(a)}
      if(fits(q.x,q.z))return q
    }
  }
}
export function comeDown(p){p.rise=null;return p.land=landing(p.x,p.z)??null}
export function settle(p){
  const spot=landing(p.x,p.z)??{x:0,z:0}
  Object.assign(p,spot,{y:ground(spot.x,spot.z),air:false,land:null,rise:null})
}
// right and ahead run along the view, lift goes up or down. Returns true at the edge of the sky.
export function fly(p,{right,ahead,lift,fast},dt){
  const sin=Math.sin(p.yaw),cos=Math.cos(p.yaw),pace=(fast?36:18)/Math.max(1,Math.hypot(right,ahead))
  let x=(ahead*sin-right*cos)*pace,z=(ahead*cos+right*sin)*pace,up=lift*(fast?20:11),quick=3.2
  if(p.land){
    const dx=p.land.x-p.x,dz=p.land.z-p.z,left=Math.hypot(dx,dz),pull=Math.min(3,26/(left||1))
    x=dx*pull;z=dz*pull;quick=9
    up=left<1.2?-clamp((p.y-ground(p.land.x,p.land.z))*2.4,2.5,26):0
  }else if(p.rise!==null){
    up=clamp((p.rise-p.y)*2.6,0,16)
    if(lift||up<.6)p.rise=null
  }
  const soon=1-Math.exp(-dt*quick),height=1-Math.exp(-dt*6)
  p.vx+=(x-p.vx)*soon;p.vz+=(z-p.vz)*soon;p.vy+=(up-p.vy)*height
  // Climb early enough to pass over whatever lies ahead, and slow down where that is too steep.
  const speed=Math.hypot(p.vx,p.vz),spot=p.land&&Math.hypot(p.land.x-p.x,p.land.z-p.z)<1.2
  let climb=0
  if(speed>.3&&!spot)for(let d=1;d<=Math.max(3,speed*1.4);d++){
    const t=d/speed,over=roof(p.x+p.vx*t,p.z+p.vz*t)+CLEAR-p.y
    if(over>0)climb=Math.max(climb,over/t)
  }
  const slow=climb>CLIMB?CLIMB/climb:1
  if(climb)p.vy=Math.max(p.vy,Math.min(climb,CLIMB))
  const limit=Math.max(sky.reach,away(p.x,p.z))
  p.x+=p.vx*slow*dt;p.z+=p.vz*slow*dt;p.y+=p.vy*dt
  const far=away(p.x,p.z),edge=far>limit
  if(edge){p.x=sky.x+(p.x-sky.x)*limit/far;p.z=sky.z+(p.z-sky.z)*limit/far}
  const floor=spot?ground(p.x,p.z):roof(p.x,p.z)+CLEAR
  if(p.y<floor){p.y=Math.min(floor,p.y+(CLIMB+5)*dt);p.vy=Math.max(0,p.vy)}
  if(p.y>sky.high){p.y=sky.high;p.vy=Math.min(0,p.vy)}
  if(spot&&p.y-ground(p.x,p.z)<.04&&!blocked(p.x,p.z))Object.assign(p,{air:false,land:null,y:ground(p.x,p.z)})
  return edge
}
// Like cameraRoom for walking: how far back the camera fits without dipping into a roof.
export function airRoom(p,fx,fz,d,pitch,side=0){
  for(let t=.3;t<d;t+=.3)if(roof(p.x-(fx+fz*side)*t,p.z-(fz-fx*side)*t,0)+.5>p.y+1.29+t*Math.tan(pitch))return Math.max(.12,t-.3)
  return d
}
