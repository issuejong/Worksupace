import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,readdirSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {stops,advance,blocked,ground} from '../src/walk.js'
import {findRoute,remaining,useGraph,clearLine,distance,follow} from '../src/route.js'
import {decks,deckY} from '../src/paths.js'
import {createHash} from 'node:crypto'

test('모든 장소 사이의 양방향 경로를 실제 이동 함수로 끝까지 걸을 수 있다',()=>{
  useGraph(gunzipSync(readFileSync('public/assets/paths.bin')))
  let count=0
  for(const start of stops)for(const to of stops){
    if(start===to)continue
    const label=start.title+' → '+to.title
    const p={...start},line=findRoute(p,to)
    assert.ok(line.length>0,label)
    assert.ok(remaining(p,line)>=distance(p,to)-.01,label)
    for(const target of line){
      assert.ok(clearLine(p,target,.29),label)
      advance(p,target.x-p.x,target.z-p.z)
      assert.ok(!blocked(p.x,p.z)&&distance(p,target)<.1,label)
    }
    assert.ok(distance(p,to)<.1,label)
    count++
  }
  assert.equal(count,stops.length*(stops.length-1))
})
test('신공학관 왼쪽은 막혀 있고 상록원과 도서관 계단 안내는 도서관 정문 쪽으로 돌아간다',()=>{
  useGraph(gunzipSync(readFileSync('public/assets/paths.bin')))
  // The old shortcut started at x=-109 and z=41. Check its whole width.
  for(let x=-116;x<=-103;x+=.25){
    const p={x,z:32.4}
    assert.equal(blocked(x,p.z),false)
    advance(p,0,42)
    assert.ok(p.z<37.8)
    for(let z=39;z<=69;z+=.5){
      assert.equal(deckY(x,z),null)
      assert.ok(blocked(x,z))
    }
  }
  // A route must cross the library approach first, then the service road.
  for(const [from,to] of [[6,7],[7,6],[6,9],[9,6]]){
    const path=[stops[from],...findRoute(stops[from],stops[to])]
    if(from!==6)path.reverse()
    const crossings=[]
    const junctions=path.filter(p=>p.junction)
    assert.ok(junctions.some(p=>p.x===-50.275&&p.z===45.267))
    assert.ok(junctions.some(p=>p.x===-49.347&&p.z===91.987))
    for(let i=1;i<path.length;i++){
      const a=path[i-1],b=path[i],n=Math.ceil(distance(a,b)/.25)
      for(let j=1;j<=n;j++){
        const x=a.x+(b.x-a.x)*j/n,z=a.z+(b.z-a.z)*j/n
        assert.ok(!(x< -74.6&&z>=38))
        if(x> -61&&x< -56&&z>29.5&&z<33.2)crossings.push('entrance')
        if(x> -54&&x< -41&&z>58&&z<65)crossings.push('lane')
      }
    }
    assert.deepEqual([...new Set(crossings)],['entrance','lane'])
  }
})

test('저장된 길찾기 데이터는 현재 계단과 장애물을 기준으로 생성했다',()=>{
  const hash=createHash('sha256')
  for(const name of readdirSync('src').filter(f=>/\.json$|^(walk|route|paths)\.js$/.test(f)).sort())hash.update(readFileSync('src/'+name))
  assert.equal(hash.digest('hex'),readFileSync('modeling/nav.sha256','utf8').trim(),'npm run paths')
})
test('도서관과 상록원 모든 계단을 실제로 오르내릴 수 있다',()=>{
  const stairs=decks.filter(d=>d[7]>0)
  assert.equal(stairs.length,9)
  for(const [x,X,z,Z,y,Y,a,n] of stairs){
    const from={x:a?x:(x+X)/2,z:a?(z+Z)/2:z},dx=a?X-x:0,dz=a?0:Z-z
    const p={...from},where=JSON.stringify(from)
    assert.ok(!blocked(p.x,p.z),where)
    advance(p,dx,dz)
    assert.ok(distance(p,{x:from.x+dx,z:from.z+dz})<.09,where)
    advance(p,-dx,-dz)
    assert.ok(distance(p,from)<.09,where)
    for(let i=1;i<n;i++){
      const t=i/n
      const height=f=>a?ground(x+(X-x)*f,(Z+z)/2):ground((x+X)/2,z+(Z-z)*f)
      assert.ok(Math.abs(height(t+.01)-height(t-.01)-(Y-y)/n)<.001)
    }
  }
})

test('안내 화살표에 맞춰 조금씩 걸으면 확장 동선을 양방향으로 완주한다',()=>{
  useGraph(gunzipSync(readFileSync('public/assets/paths.bin')))
  for(const [a,b] of [[0,5],[5,6],[6,7],[7,6],[6,5],[5,0],[6,9],[9,6],[0,10],[10,11],[11,12],[12,0]]){
    const p={...stops[a]},goal=stops[b]
    let path=findRoute(p,goal)
    // The on-screen direction is refreshed after .32 m of displacement.
    for(let i=0;path.length&&i<1300;i++){
      const tip=path[0],d=distance(p,tip)
      const f=.354/(d||1)
      advance(p,(tip.x-p.x)*f,(tip.z-p.z)*f)
      path=follow(p,path)
    }
    assert.equal(path.length,0)
    assert.ok(distance(p,goal)<1.55,p.title+' → '+goal.title)
  }
})

test('학생회관과 P동은 앞마당을 공유하고 Q동 안내는 원흥관 쪽 갈림길을 거친다',()=>{
  useGraph(gunzipSync(readFileSync('public/assets/paths.bin')))
  const [p,q,student]=stops.slice(10)
  assert.ok(clearLine(p,student))
  for(const other of [p,student]){
    assert.ok(!clearLine(q,other))
    for(const [a,b] of [[q,other],[other,q]]){
      const path=findRoute(a,b)
      assert.ok(path.some(({x,z})=>x> -180&&x< -160&&z> -69))
      assert.ok(remaining(a,path)>110)
    }
  }
  // Through the building and across the lower court are both out of bounds.
  for(const [x,z] of [[-185,-99],[-198,-116],[-126,-107],[-120,-54]]){
    assert.equal(blocked(x,z),true)
  }
  const from=stops[0]
  for(const end of [p,q,student]){
    const path=findRoute(from,end)
    assert.ok(path.some(({x,z})=>x< -50&&x> -75&&z< -79))
    assert.ok(path.some(({x,z})=>x< -100&&x> -119&&z> -78))
    assert.ok(Math.abs(ground(from.x,from.z)-ground(end.x,end.z))>20)
  }
})

test('목재 계단의 모델 단차가 실제 보행에서 양방향으로 이어진다',()=>{
  const top={x:-159.79,z:-88.15},foot={x:-160.21,z:-85.86}
  for(const [a,b] of [[top,foot],[foot,top]]){
    const p={...a}
    let changes=0
    for(let i=0;i<60;i++){
      const before=ground(p.x,p.z)
      advance(p,(b.x-a.x)/60,(b.z-a.z)/60)
      const diff=Math.abs(ground(p.x,p.z)-before)
      assert.ok(diff<.18)
      if(diff>.1)changes++
    }
    assert.ok(changes>=7)
    assert.ok(distance(p,b)<.01)
  }
})
