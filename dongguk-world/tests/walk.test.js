import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'three/addons/libs/fflate.module.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import {stops,advance,place,blocked,ground,cameraRoom,shoulderRatio,treesOnSite} from '../src/walk.js'
import {parkedCars,outlines,roads,grove,deckY,posts,plan} from '../src/paths.js'
import {unpack} from '../src/pack.js'
import {readdirSync} from 'node:fs'
import survey from '../src/survey.json' with {type:'json'}

test('웹에 제공하는 모델과 지도 윤곽',async()=>{
  const raw=gunzipSync(new Uint8Array(readFileSync('public/assets/campus.bin')))
  const {scene}=await new GLTFLoader().parseAsync(raw.buffer,'')
  assert.equal(new Set(scene.children.map(o=>o.name)).size,scene.children.length)
  for(const name of ['grass','granite','glass','path','asphalt','retaining','cast','fluted','ochre','seafoam','smokePane','libraryPane','chalk','pearl','graphite','silverCar','awning'])assert.ok(scene.getObjectByName(name))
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
test('Blender에서 내보낸 구역은 인덱스와 법선, 잎 카드가 모두 유효하다',()=>{
  const files=readdirSync('public/assets').filter(f=>/^(plaza|around|center)\.bin$/.test(f)).map(f=>f.slice(0,-4))
  assert.ok(files.length)
  for(const name of files){
    const {meshes,leaves,zone}=unpack(new Uint8Array(readFileSync('public/assets/'+name+'.bin')))
    assert.equal(zone,name)
    let triangles=0
    for(const {name,geometry:g} of meshes){
      const {position,normal,sky}=g.attributes
      assert.ok(position.count<=65535&&g.index.count%3===0,name)
      assert.ok(g.index.array.every(i=>i<position.count),name)
      for(let i=0;i<normal.count;i+=7)assert.ok(Math.abs(Math.hypot(normal.getX(i),normal.getY(i),normal.getZ(i))-1)<.03,name)
      assert.ok(position.array.every(Number.isFinite)&&sky.count===position.count,name)
      // One upload has to fit the renderer's 8 MiB staging buffer.
      assert.ok(position.count*28+g.index.count*4+76<=8388608,name)
      triangles+=g.index.count/3
    }
    assert.ok(triangles>1000&&triangles<400000)
    for(const {cards} of leaves)for(const c of cards)assert.ok(c.length===8&&c.every(Number.isFinite)&&c[3]>0&&c[4]>0)
  }
})
test('명진관 앞 횡단보도에서 직진하면 계단 18단을 올라 현관 앞에 선다',()=>{
  for(const stride of [.032,.4,4.3,71]){
    const p={...stops[1]}
    for(let i=0;i<71/stride;i++){
      advance(p,0,stride)
      assert.equal(blocked(p.x,p.z),false)
    }
    assert.equal(place(p.x,p.z),'명진관')
    assert.ok(p.z>54.8&&p.z<56)
    assert.equal(p.x,stops[1].x)
    // Eighteen risers to the forecourt and three more at the door.
    assert.ok(Math.abs(ground(p.x,p.z)-2.95)<.01)
  }
  const p={...stops[1]},levels=new Set()
  for(let i=0;i<220;i++){advance(p,0,.06);levels.add(ground(p.x,p.z))}
  assert.equal([...levels].filter(y=>y>.02&&y<=2.5).length,18)
})
test('앞마당은 양쪽 경사로로도 올라갈 수 있고 비탈과 난간은 넘을 수 없다',()=>{
  for(const s of [-1,1]){
    const from=s<0?[-39.6,42.4]:[38.8,42.6],to=s<0?[-32.2,49.4]:[32.2,48.9],p={x:from[0],z:from[1]}
    assert.ok(ground(p.x,p.z)<.4&&!blocked(p.x,p.z))
    advance(p,to[0]-from[0],to[1]-from[1])
    assert.ok(Math.hypot(p.x-to[0],p.z-to[1])<.6,JSON.stringify(p))
    assert.ok(ground(p.x,p.z)>2.2)
    advance(p,s*30,0)
    assert.ok(Math.abs(p.x)<45.2)
    const q={x:s*20,z:36}
    advance(q,0,21);assert.ok(q.z<39.2)
  }
})
test('명진관에서 내려와 팔정도를 지나 본관까지 걸을 수 있다',()=>{
  const p={...stops[1]}
  advance(p,0,24)
  let y=ground(p.x,p.z)
  for(let i=0;i<340;i++){
    advance(p,0,-.075)
    const next=ground(p.x,p.z)
    assert.ok(Math.abs(next-y)<.2)
    y=next
  }
  assert.ok(p.z<31&&y<.1)
  advance(p,0,-3)
  advance(p,-9.1,0)
  advance(p,0,-.65-p.z)
  assert.ok(Math.abs(p.z+.65)<.1)
  assert.equal(place(p.x,p.z),'팔정도')
  advance(p,-60,0)
  assert.ok(p.x< -45&&p.x> -46.3)
  assert.ok(ground(p.x,p.z)<.2)
  assert.equal(place(p.x,p.z),'본관')
})
test('나무와 조형물을 통과하지 않고 계단 옆에서는 담을 넘지 않는다',()=>{
  for(const [x,z] of treesOnSite)assert.ok(blocked(x,z))
  for(const [x,z] of posts)assert.ok(blocked(x,z))
  // Up four steps of the canopy to the chain, then back to the wall of the pond.
  const p={x:0,z:2}
  advance(p,0,40);assert.ok(p.z>12.6&&p.z<13)
  assert.ok(Math.abs(ground(p.x,p.z)-.856)<.01)
  advance(p,0,-60);assert.ok(p.z< -9.5&&p.z> -9.7)
  // Standing against the hall the camera has no room behind, over a hedge it does.
  assert.ok(cameraRoom({x:-45.6,y:0,z:0},1,0,4,.2)<.65)
  assert.ok(cameraRoom({x:4,y:2.5,z:53},0,-1,4,.1)<1.7)
  assert.equal(cameraRoom({x:7.4,y:.08,z:16.15},1,0,2.2,.3),2.2)
  assert.ok(plan.some(({kind})=>kind==='building'))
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
