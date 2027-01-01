import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {roofs} from '../modeling/roofs.mjs'
import {stops,ground,blocked} from '../src/walk.js'
import {sky,useRoofs,roof,takeOff,comeDown,settle,fly} from '../src/fly.js'
import {below} from '../src/map.js'

useRoofs(gunzipSync(readFileSync('public/assets/roofs.bin')))
const at=(x,z,y,yaw=0)=>({x,z,y,yaw,pitch:0}),rest={right:0,ahead:0,lift:0,fast:false}
const where=p=>[p.x,p.y,p.z].map(v=>v.toFixed(1)).join(', ')
test('저장된 지붕 높이는 지금 모델에서 잰 것과 같다',()=>{
  const fresh=roofs(),{size}=sky
  for(let j=0;j<size;j++)for(let i=0;i<size;i++){
    const stored=(roof(sky.x-size/2+i+.5,sky.z-size/2+j+.5,0)-sky.low)/sky.step
    if(stored!==fresh[j*size+i])assert.fail(`npm run roofs: ${i},${j} 저장 ${stored} 모델 ${fresh[j*size+i]}`)
  }
})
test('어느 장소에서 떠올라도 금방 나무 위로 올라가 그 높이에 머문다',()=>{
  for(const s of stops){
    const p=at(s.x,s.z,ground(s.x,s.z),s.yaw),from=p.y
    takeOff(p)
    for(let t=0;t<2.5;t+=1/60)fly(p,rest,1/60)
    assert.ok(p.y-from>13.5,s.title+' '+(p.y-from).toFixed(1))
    const y=p.y
    for(let t=0;t<2;t+=1/60)fly(p,rest,1/60)
    assert.ok(Math.abs(p.y-y)<.7&&Math.hypot(p.x-s.x,p.z-s.z)<.01,s.title)
  }
})
test('빠르게 날아도 건물과 언덕을 뚫지 않고 정해진 하늘을 벗어나지 않는다',()=>{
  let seed=7
  const random=()=>(seed=(seed*16807)%2147483647)/2147483647,pick=()=>Math.round(random()*2-1)
  let closest=99,farthest=0
  for(let flight=0;flight<90;flight++){
    const s=stops[flight%stops.length],p=at(s.x,s.z,ground(s.x,s.z),s.yaw),dt=[1/120,1/60,1/30,.085][flight%4]
    takeOff(p)
    let input=rest,until=0
    for(let t=0;t<45;t+=dt){
      if(t>until){input={right:pick(),ahead:random()<.75?1:pick(),lift:random()<.3?1:random()<.6?-1:0,fast:random()<.6};until=t+random()*3}
      p.yaw+=(random()-.5)*dt*4
      fly(p,input,dt)
      // The first moments may lead up from below a canopy.
      if(t>1)closest=Math.min(closest,p.y-roof(p.x,p.z,0))
      farthest=Math.max(farthest,Math.hypot(p.x-sky.x,p.z-sky.z))
      assert.ok(p.y>roof(p.x,p.z,0)||t<1,`${s.title}에서 떠난 비행이 ${where(p)}에서 지붕보다 낮다`)
      assert.ok(p.y<=sky.high&&Number.isFinite(p.x+p.y+p.z))
    }
  }
  assert.ok(closest>.5&&farthest<=sky.reach+.001,closest+' '+farthest)
  assert.ok(farthest>sky.reach-1)
})
test('하늘 어디에서 내려도 지붕을 피해 걸을 수 있는 길에 선다',()=>{
  for(let x=-280;x<=320;x+=50)for(let z=-280;z<=320;z+=50){
    if(Math.hypot(x-sky.x,z-sky.z)>sky.reach)continue
    for(const y of [roof(x,z)+2.2,90]){
      const p=Object.assign(at(x,z,y),{air:true,vx:0,vy:0,vz:0,rise:null}),from=where(p)
      assert.ok(comeDown(p),from)
      const spot={...p.land}
      let t=0
      for(;p.air&&t<30;t+=1/40){
        fly(p,rest,1/40)
        if(p.air&&Math.hypot(p.x-spot.x,p.z-spot.z)>1.3)assert.ok(p.y>roof(p.x,p.z,0),from+' → '+where(p))
      }
      assert.ok(!p.air&&!blocked(p.x,p.z)&&Math.abs(p.y-ground(p.x,p.z))<.01,from+' → '+where(p)+' '+t.toFixed(1)+'초')
    }
  }
})
test('하늘에서는 바로 아래의 큰 장소 이름이 나온다',()=>{
  assert.deepEqual([[0,10],[-140,40],[95,170],[20,-300]].map(([x,z])=>below(x,z)),['팔정도','신공학관','대운동장','캠퍼스 상공'])
})
test('길 안내를 고르면 그 자리에서 바로 길 위에 선다',()=>{
  const p=Object.assign(at(-20,70,40),{air:true,vx:9,vy:0,vz:0})
  settle(p)
  assert.ok(!p.air&&!blocked(p.x,p.z)&&p.y===ground(p.x,p.z))
})
