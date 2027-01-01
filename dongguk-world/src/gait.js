import {Matrix4,Quaternion,Vector3} from 'three'
import {clamp,ground} from './walk.js'

// Each in-place sample holds pelvis displacement, two foot clearances and
// rest-relative, model-space joint rotations. A shared phase keeps the left
// and right contacts aligned while switching between the two moving clips.
function sampler(clip,count){
  const stride=5+count*4
  const samples=Float32Array.from(clip.samples,v=>v/32767)
  const result={values:new Float32Array(5),rotations:Array.from({length:count},()=>new Quaternion())}
  const next=new Quaternion()
  return phase=>{
    const f=phase*clip.frames,first=Math.floor(f),t=f-first
    let a=(first%clip.frames)*stride,b=((first+1)%clip.frames)*stride
    for(let i=0;i<5;i++)result.values[i]=samples[a++]*(1-t)+samples[b++]*t
    for(const q of result.rotations){
      q.fromArray(samples,a).normalize().slerp(next.fromArray(samples,b).normalize(),t)
      a+=4;b+=4
    }
    return result
  }
}

export function gait(joints,clips){
  const rest=joints.map(j=>new Vector3(...j.pos))
  const offset=joints.map(({parent},i)=>parent<0?rest[i]:rest[i].clone().sub(rest[parent]))
  const pos=rest.map(v=>v.clone()),rot=rest.map(()=>new Quaternion())
  const palette=new Float32Array(joints.length*16)
  const legs=['Left','Right'].map(side=>{
    const hip=joints.findIndex(j=>j.name===side+'_UpperLeg')
    return {hip,upper:offset[hip+1].length(),lower:offset[hip+2].length(),target:new Vector3(),floor:0}
  })
  const [idle,walk,run]=[clips.idle,clips.walk,clips.run].map(c=>sampler(c,joints.length))
  const axis=new Vector3(),pole=new Vector3(),delta=new Vector3(),tip=new Vector3()
  const matrix=new Matrix4(),turn=new Quaternion(),unit=new Vector3(1,1,1)
  // In flight one arm leads and the other lies along the body, the toes point back and the head looks ahead.
  const after=i=>joints.reduce((all,{parent},k)=>k===i||all.includes(parent)?[...all,k]:all,[])
  const limbs=[['Right_UpperArm',2,-.1,1,.06],['Left_UpperArm',2,.16,-1,-.1],['Left_Foot',1,0,-.9,.35],['Right_Foot',1,0,-.9,.35]].map(([name,parts,...to])=>{
    const i=joints.findIndex(j=>j.name===name)
    return {i,parts,all:after(i),to:new Vector3(...to).normalize()}
  })
  const neck=joints.findIndex(j=>j.name==='Neck'),sideways=new Vector3(1,0,0),none=new Quaternion()
  let phase=0,moving=0,running=0
  function placeChild(i){
    const parent=joints[i].parent
    pos[i].copy(offset[i]).applyQuaternion(rot[parent]).add(pos[parent])
  }
  function aim(i,direction){
    axis.copy(offset[i+1]).normalize().applyQuaternion(rot[i])
    rot[i].premultiply(turn.setFromUnitVectors(axis,direction.normalize()))
    placeChild(i+1)
  }
  function plant({hip,upper,lower,target}){
    const start=pos[hip]
    axis.subVectors(target,start)
    const reach=clamp(axis.length(),Math.abs(upper-lower)+.001,upper+lower-.0001)
    axis.normalize()
    const along=(upper*upper+reach*reach-lower*lower)/(2*reach)
    // Project the animated knee onto the plane normal to the hip-to-foot line.
    pole.subVectors(pos[hip+1],start)
    pole.addScaledVector(axis,-pole.dot(axis))
    if(pole.lengthSq()<.0001||pole.z<0)pole.set(0,0,1).addScaledVector(axis,-axis.z)
    delta.copy(axis).multiplyScalar(along).addScaledVector(pole.normalize(),Math.sqrt(Math.max(0,upper*upper-along*along)))
    aim(hip,delta)
    aim(hip+1,delta.subVectors(target,pos[hip+1]))
    placeChild(hip+3)
  }
  function stretch({i,parts,all,to},amount){
    for(let s=0;s<parts;s++){
      axis.copy(offset[i+s+1]).normalize().applyQuaternion(rot[i+s])
      turn.setFromUnitVectors(axis,to).slerp(none,1-amount)
      for(const k of s<parts-1?[i+s]:all.slice(s))rot[k].premultiply(turn)
    }
    for(const k of all.slice(1))placeChild(k)
  }
  function update(p,dt,time,speed,flying=0){
    moving+=(clamp(speed/.85,0,1)-moving)*(1-Math.exp(-dt*15))
    running+=(clamp((speed-2.1)/2.45,0,1)-running)*(1-Math.exp(-dt*12))
    phase=(phase+dt*speed/(1.51+running*1.25))%1
    const a=idle(time/clips.idle.duration%1),b=walk(phase),c=run(phase)
    const value=i=>a.values[i]*(1-moving)+moving*(b.values[i]*(1-running)+c.values[i]*running)
    pos[0].copy(rest[0]).add(delta.set(value(0),value(1),value(2)))
    for(let i=0;i<rot.length;i++){
      rot[i].copy(b.rotations[i]).slerp(c.rotations[i],running).slerp(a.rotations[i],1-moving)
      if(i)placeChild(i)
    }
    const sin=Math.sin(p.facing),cos=Math.cos(p.facing)
    let drop=0
    for(let i=0;i<2;i++){
      const leg=legs[i],{target,hip,upper,lower}=leg,ankle=hip+2
      target.copy(pos[ankle])
      const x=p.x+target.x*cos+target.z*sin,z=p.z-target.x*sin+target.z*cos
      const h=ground(x,z)-p.y
      leg.floor+=((Math.abs(h)<.38?h:0)-leg.floor)*(1-Math.exp(-dt*42))
      // Account for heel lift and toe flex rather than pinning the ankle.
      const heel=tip.set(0,-.102,-.067).applyQuaternion(rot[ankle]).y
      const ball=tip.set(0,-.103,.13).applyQuaternion(rot[ankle]).y
      const toe=tip.set(0,-.034,.092).applyQuaternion(rot[ankle+1]).y+pos[ankle+1].y-target.y
      target.y=leg.floor+value(3+i)-Math.min(heel,ball,toe)
      delta.subVectors(target,pos[hip])
      const span=(upper+lower-.001)**2-delta.x**2-delta.z**2
      drop=Math.max(drop,-delta.y-Math.sqrt(Math.max(0,span)))
    }
    for(const v of pos)v.y-=Math.min(.21,drop)
    for(const leg of legs)plant(leg)
    if(flying>.001){
      for(const limb of limbs)stretch(limb,flying)
      turn.setFromAxisAngle(sideways,-.42*flying)
      rot[neck].premultiply(turn);placeChild(neck+1);rot[neck+1].premultiply(turn).premultiply(turn)
    }
    for(let i=0;i<joints.length;i++){
      delta.copy(rest[i]).applyQuaternion(rot[i]).negate().add(pos[i])
      matrix.compose(delta,rot[i],unit).toArray(palette,i*16)
    }
  }
  return {palette,update,legs,pos}
}
