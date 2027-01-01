import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {advance,blocked,ground} from '../src/walk.js'

// Written by modeling/blender/build.py together with the ground.
const stairs=JSON.parse(readFileSync('tests/stairs.json','utf8'))
const away=(a,b,d)=>{const l=Math.hypot(a[0]-b[0],a[1]-b[1]);return [a[0]+(a[0]-b[0])/l*d,a[1]+(a[1]-b[1])/l*d]}
export function climb({line,width,middle},back){
  // Keep to one side where a railing runs down the middle, here or on the next flight.
  const o=middle||width>=2.8?.6:0,pts=line.map(([x,z],i)=>{
    const a=line[Math.max(0,i-1)],b=line[Math.min(line.length-1,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1])
    return [x-(b[1]-a[1])/l*o,z+(b[0]-a[0])/l*o]
  })
  const way=[away(pts[0],pts[1],1),...pts,away(pts.at(-1),pts.at(-2),1)]
  if(back)way.reverse()
  const p={x:way[0][0],z:way[0][1]}
  if(blocked(p.x,p.z))return 'no floor in front of it at '+way[0].map(v=>v.toFixed(1))
  for(const [x,z] of way.slice(1)){
    for(let i=0;i<3;i++)advance(p,x-p.x,z-p.z)
    if(Math.hypot(p.x-x,p.z-z)>.12)return `stuck at ${p.x.toFixed(1)},${p.z.toFixed(1)} (${ground(p.x,p.z).toFixed(2)}) on the way to ${x.toFixed(1)},${z.toFixed(1)}`
  }
  return ''
}
test('모든 계단을 양쪽 끝의 길에서 끝까지 오르내릴 수 있다',()=>{
  assert.ok(stairs.length>35)
  const broken=[]
  for(const s of stairs)for(const back of [false,true]){
    // The trail on Namsan leaves the model at its upper end.
    if(s.name==='trail'&&back)continue
    const why=climb(s.name==='trail'?{...s,line:s.line.slice(0,-1)}:s,back)
    if(why)broken.push(`${s.name}${back?' (back)':''}: ${why}`)
  }
  assert.deepEqual(broken,[])
})
