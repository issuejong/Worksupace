import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,readdirSync} from 'node:fs'
import {stops,advance,place,blocked,ground,cameraRoom,shoulderRatio} from '../src/walk.js'
import {deckY,posts,plan} from '../src/paths.js'
import {unpack} from '../src/pack.js'

test('장소 이름과 주소가 겹치지 않고 약도에 도로와 건물이 있다',()=>{
  for(const key of ['title','slug'])assert.equal(new Set(stops.map(s=>s[key])).size,stops.length)
  // Links shared before the campus was extended keep working.
  for(const slug of ['plaza','myeongjin','main','elephants','monument','library','engineering','sangnokwon','science','steps','info-p','info-q','student-center'])assert.ok(stops.some(s=>s.slug===slug),slug)
  for(const kind of ['road','plaza','grass','building'])assert.ok(plan.filter(s=>s.kind===kind).length>3,kind)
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
test('팔정도에서 멀리 떨어진 길은 가까운 장소의 이름으로 나온다',()=>{
  for(let x=-260;x<340;x+=4)for(let z=-280;z<320;z+=4)if(deckY(x,z)!==null&&Math.hypot(x,z)>=60)assert.notEqual(place(x,z),'팔정도',x+', '+z)
})
test('Blender에서 내보낸 구역은 인덱스와 법선, 잎 카드가 모두 유효하다',()=>{
  const files=readdirSync('public/assets').filter(f=>/^(plaza|around|center|ground|south|north|east)\.bin$/.test(f)).map(f=>f.slice(0,-4))
  assert.ok(files.length)
  for(const name of files){
    const {meshes,leaves,props,zone}=unpack(new Uint8Array(readFileSync('public/assets/'+name+'.bin')))
    assert.equal(zone,name)
    let triangles=0
    for(const {name,geometry:g} of [...meshes,...props.flatMap(p=>p.meshes)]){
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
    for(const {places} of props)for(const c of places)assert.ok(c.length===8&&c.every(Number.isFinite)&&c[4]>.2)
    for(const {cards} of leaves)for(const c of cards)assert.ok(c.length===8&&c.every(Number.isFinite)&&c[3]>0&&c[4]>0)
  }
})
test('건물 밑과 이음새까지 땅이 이어져 하늘이 비치는 곳이 없다',()=>{
  // Every spot of a one metre grid lies under some roughly level face of the ground or the plaza.
  const size=640,covered=new Uint8Array(size*size)
  for(const name of ['ground','plaza'])for(const {geometry:g} of unpack(new Uint8Array(readFileSync('public/assets/'+name+'.bin'))).meshes){
    const p=g.attributes.position.array,t=g.index.array
    for(let i=0;i<t.length;i+=3){
      const [ax,az,bx,bz,cx,cz]=[0,1,2].flatMap(k=>[p[t[i+k]*3]+300,p[t[i+k]*3+2]+300]),det=(bx-ax)*(cz-az)-(cx-ax)*(bz-az)
      if(Math.abs(det)<1e-6)continue
      for(let x=Math.max(0,Math.ceil(Math.min(ax,bx,cx)));x<=Math.min(size-1,Math.max(ax,bx,cx));x++)for(let z=Math.max(0,Math.ceil(Math.min(az,bz,cz)));z<=Math.min(size-1,Math.max(az,bz,cz));z++){
        const u=((x-ax)*(cz-az)-(cx-ax)*(z-az))/det,v=((bx-ax)*(z-az)-(x-ax)*(bz-az))/det
        if(u>-.01&&v>-.01&&u+v<1.01)covered[x*size+z]=1
      }
    }
  }
  const open=[]
  for(let x=0;x<size;x++)for(let z=0;z<size;z++)if(!covered[x*size+z]&&Math.hypot(x-320,z-320)<340)open.push([x-300,z-300])
  // The forecourt hall and the pond bring their own floors.
  const holes=open.filter(([x,z])=>!(Math.abs(x)<46&&z>48&&z<85)&&Math.hypot(x,z+18.3)>9)
  assert.deepEqual(holes.slice(0,8),[],holes.length+' spots')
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
    assert.ok(Math.abs(p.x)<45.4)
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

test('도로 높이가 표고점과 맞고 보행면이 가파르게 끊기지 않는다',()=>{
  // Spot heights of the Seoul contour map of 2023, in metres above the plaza.
  for(const [x,z,y] of [[-181,-145,-20.5],[-93,14,-7.3],[-107,-66,-10.3],[119,-28,-3.9],[202,-40,-17.9],[95.6,115,-13.5],[117,169,-10.3],[-49,82,-1.1],[264,-154,-35.7],[309,94,-40.9]])
    assert.ok(Math.abs(deckY(x,z)-y)<.75,JSON.stringify([x,z,deckY(x,z),y]))
})
test('다향관 앞에서 후문과 정문, 108계단 아래까지 발이 땅에서 떨어지지 않는다',()=>{
  // Straight stretches that cross from one surface to the next.
  for(const [a,b] of [[[-36,-38],[-36,-55]],[[-95.5,10],[-95.5,-45]],[[126,116],[240,113]],[[110,86],[110,70]],[[-101.6,15.4],[-124,15.4]],[[193.8,60],[193.8,84]]]){
    const p={x:a[0],z:a[1]};let last=ground(p.x,p.z)
    assert.ok(!blocked(p.x,p.z),JSON.stringify(a))
    const n=Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/.09)
    for(let i=0;i<n;i++){
      advance(p,(b[0]-a[0])/n,(b[1]-a[1])/n)
      const y=ground(p.x,p.z)
      assert.ok(Math.abs(y-last)<.32);last=y
    }
    assert.ok(Math.hypot(p.x-b[0],p.z-b[1])<.1,JSON.stringify([a,p]))
  }
})
