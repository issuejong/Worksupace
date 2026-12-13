import {clamp,ground} from './walk.js'

const TAU=Math.PI*2
const limb=.415,sole=.079
const sin=Math.sin,cos=Math.cos
// The planted part of the gait travels backwards by the actual distance covered.
// A two-link solve reaches the next step even when the hips are still below it.
export function gait(){
  let phase=0,motion=0,pace=0
  const feet=[{d:-1,y:0},{d:1,y:0}]
  return (p,dt,t,speed)=>{
    pace+=(speed-pace)*(1-Math.exp(-dt*12))
    const run=clamp((pace-2.15)/2.29,0,1)
    const stride=1.49+.71*run
    const contact=.512-.176*run
    phase=(phase+dt*speed/stride)%1
    motion+=(Math.min(1,pace/1.48)-motion)*(1-Math.exp(-dt*21))
    const swing=cos(phase*TAU)*motion
    let hipHeight=.892-.026*motion-.027*motion*cos(phase*TAU*2)+.031*run
    for(const foot of feet){
      const d=foot.d
      const f=(phase+(d<0?.5:0))%1
      const swingTime=clamp((f-contact)/(1-contact),0,1)
      const l=sin(swingTime*Math.PI)
      const z=(f<contact?(contact*.5-f)*stride:-cos(swingTime*Math.PI)*stride*contact*.5)*motion
      const s=sin(p.facing),c=cos(p.facing),x=.096*d
      const y=ground(p.x+x*c+z*s,p.z-x*s+z*c)-p.y
      const target=Math.abs(y)>.34?0:y
      foot.y+=(target-foot.y)*(1-Math.exp(-dt*35))
      foot.lift=l*motion
      foot.along=z
      foot.height=sole+foot.y+(l*(.122+.136*run)+.05*sin(swingTime*TAU))*motion
      foot.roll=(.27+.67*run)*l*motion-swing*.103*d
      const reach=Math.sqrt(4*limb*limb-z*z-.002)
      hipHeight=Math.min(hipHeight,foot.height+reach)
    }
    hipHeight=clamp(hipHeight,.71,.935)
    for(const foot of feet){
      const y=hipHeight-foot.height
      const bend=Math.acos(clamp(Math.hypot(y,foot.along)/(2*limb),0,.99998))
      foot.hip=-Math.atan2(foot.along,y)-bend
      foot.knee=2*bend
      foot.ankle=foot.roll-foot.hip-foot.knee
    }
    return {feet,hipHeight,swing,run,motion,tilt:sin(phase*TAU)*motion,breath:sin(t*2.29)}
  }
}
