import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'three/addons/libs/fflate.module.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {stops,advance,place,blocked,ground,cameraRoom,shoulderRatio,treesOnSite} from '../src/walk.js'
import {parkedCars,outlines,roads,grove,deckY} from '../src/paths.js'
import survey from '../src/survey.json' with {type:'json'}

test('웹에 제공하는 모델과 지도 윤곽',async()=>{
  const raw=gunzipSync(new Uint8Array(readFileSync('public/assets/campus.bin')))
  const {scene}=await new GLTFLoader().parseAsync(raw.buffer,'')
  assert.equal(new Set(scene.children.map(o=>o.name)).size,scene.children.length)
  for(const name of ['grass','granite','glass','path','tile','asphalt','retaining','cast','fluted','ochre','seafoam','smokePane','libraryPane','chalk','pearl','graphite','silverCar','awning'])assert.ok(scene.getObjectByName(name))
  const rows=readFileSync('public/assets/paths.tsv','utf8').trimEnd().split('\n').filter(row=>!row.startsWith('#'))
  for(const id of ['268231221','270032444','268230579','270032530','270032386','270032663']){
    const [,kind,name,,coords]=rows.find(row=>row.startsWith(id+'\t')).split('\t')
    assert.equal(kind,'building')
    assert.deepEqual(outlines.find(b=>b.name===name).pts.flat(),coords.split(' ').map(Number))
  }
  assert.equal(survey.filter(x=>x.kind==='grass').length,8)
  assert.deepEqual(readFileSync('public/assets/outlines.tsv'),readFileSync('research/geometry-check/outlines.tsv'))
})

test('모든 시작 위치에서 충돌 없이 진입하고 위치 표시와 시야가 맞는다',()=>{
  for(const s of stops){
    assert.equal(blocked(s.x,s.z),false)
    assert.equal(place(s.x,s.z),s.title)
    for(const aspect of [390/844,16/9]){
      const side=shoulderRatio(aspect)
      assert.equal(cameraRoom({...s,y:ground(s.x,s.z)},Math.sin(s.yaw),Math.cos(s.yaw),4.45,s.pitch,side),4.45,s.title)
    }
  }
})
test('출발점에서 직진하면 명진관 계단을 올라 현관에서 멈춘다',()=>{
  for(const stride of [.032,.4,4.3,71]){
    const p={...stops[0]}
    for(let i=0;i<71/stride;i++){
      advance(p,stride*Math.sin(p.yaw),stride*Math.cos(p.yaw))
      assert.equal(blocked(p.x,p.z),false)
    }
    assert.equal(place(p.x,p.z),'명진관')
    assert.ok(p.z>54.5&&p.z<55)
    assert.ok(Math.abs(p.x-.38)<1.1)
    assert.equal(ground(p.x,p.z),2.15)
  }
})
test('명진관에서 내려와 팔정도를 지나 본관까지 걸을 수 있다',()=>{
  const p={...stops[1]}
  advance(p,0,24)
  let y=ground(p.x,p.z)
  for(let i=0;i<220;i++){
    advance(p,0,-.075)
    const next=ground(p.x,p.z)
    assert.ok(Math.abs(next-y)<.2)
    y=next
  }
  advance(p,0,-5)
  advance(p,-8,0)
  advance(p,0,-p.z)
  assert.ok(Math.abs(p.z)<.1)
  assert.equal(place(p.x,p.z),'팔정도')
  advance(p,-60,0)
  assert.ok(p.x< -45)
  assert.equal(ground(p.x,p.z),.6)
  assert.equal(place(p.x,p.z),'본관')
})
test('나무와 조형물을 통과하지 않고 계단 옆에서는 담을 넘지 않는다',()=>{
  for(const [x,z] of treesOnSite)assert.ok(blocked(x,z))
  const p={x:-2,z:2}
  advance(p,0,40);assert.ok(p.z>10&&p.z<10.2)
  advance(p,0,-60);assert.ok(p.z< -11&&p.z> -12)
  const a={x:20,z:36}
  advance(a,0,21);assert.ok(a.z<42)
  assert.ok(cameraRoom({x:-45.7,y:.6,z:0},1,0,4,.2)<.65)
  assert.ok(cameraRoom({x:-2,y:0,z:10.14},0,-1,4,.15)<2.3)
})
test('팔정도 동쪽 차량과 인물·카메라가 겹치지 않고 중앙 통행 공간이 열린다',()=>{
  const east=parkedCars.filter(([l])=>l>32)
  assert.ok(east.length>0)
  for(const [l,r,a,b] of east){
    const z=(a+b)/2,p={x:32,z,y:0}
    assert.ok(blocked((l+r)/2,z))
    for(const aspect of [390/844,16/9])assert.ok(cameraRoom(p,-1,0,4.45,0,shoulderRatio(aspect))<=l-p.x)
    advance(p,6,0)
    assert.ok(p.x<l&&p.x>l-.4)
  }
  for(let x=32;x<=38.4;x+=.1)assert.equal(blocked(x,0),false)
})
test('다양한 연속 이동 중 보행 영역 유지',()=>{
  for(const s of stops){
    const p={...s}
    for(let i=0;i<320;i++){
      advance(p,Math.sin(i*.096+s.yaw)*.9,Math.cos(i*.073-s.yaw)*.82)
      assert.ok(!blocked(p.x,p.z))
      assert.ok(Number.isFinite(ground(p.x,p.z)))
    }
  }
})

test('내리막의 보행면은 모델의 삼각형을 따르고 가로수는 경로 밖에 있다',()=>{
  for(const [x,,z] of grove)assert.equal(deckY(x,z),null)
  for(const [a,b,c,d] of roads){
    for(const [l,m,r] of [[a,b,c],[a,c,d]]){
      const [x,y,z]=l.map((v,i)=>(v+m[i]+r[i])/3)
      if(blocked(x,z))continue
      // The parking apron and wooden landing are slightly above the asphalt.
      assert.ok(Math.abs(ground(x,z)-y)<.04,JSON.stringify([x,y,z]))
    }
  }
})
