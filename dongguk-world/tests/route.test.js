import {test} from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync,readdirSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {stops,advance,blocked,ground,place} from '../src/walk.js'
import {findRoute,remaining,distance,follow} from '../src/route.js'
import {deckY} from '../src/paths.js'
import {graph} from './route-pairs.js'

const at=slug=>stops.find(s=>s.slug===slug)
test('신공학관 왼쪽은 막혀 있고 상록원과 도서관 계단 안내는 도서관 정문 쪽으로 돌아간다',()=>{
  graph()
  // The visitor confirmed that nothing leads down beside the engineering building.
  for(let x=-116;x<=-105;x+=.25){
    const p={x,z:31}
    assert.equal(blocked(x,p.z),false)
    advance(p,0,42)
    assert.ok(p.z<33.6)
    for(let z=48;z<=95;z+=.5)assert.equal(deckY(x,z),null)
  }
  for(const [from,to] of [['engineering','sangnokwon'],['engineering','steps']]){
    for(const [a,b] of [[at(from),at(to)],[at(to),at(from)]]){
      const path=[a,...findRoute(a,b)],seen=new Set()
      for(let i=1;i<path.length;i++){
        const p=path[i-1],q=path[i],n=Math.ceil(distance(p,q)/.25)
        for(let j=1;j<=n;j++){
          const x=p.x+(q.x-p.x)*j/n,z=p.z+(q.z-p.z)*j/n
          if(x> -66&&x< -56&&z>27&&z<33.6)seen.add('entrance')
          if(x> -59&&x< -45&&z>58&&z<65)seen.add('lane')
        }
      }
      assert.deepEqual([...seen].sort(),['entrance','lane'])
    }
  }
})
test('저장된 길찾기 데이터는 현재 보행면과 장애물을 기준으로 생성했다',()=>{
  const hash=createHash('sha256')
  for(const name of readdirSync('src').filter(f=>/\.json$|^(walk|route|paths)\.js$/.test(f)).sort())hash.update(readFileSync('src/'+name))
  assert.equal(hash.digest('hex'),readFileSync('modeling/nav.sha256','utf8').trim(),'npm run paths')
})
test('안내 화살표에 맞춰 조금씩 걸으면 긴 동선을 양방향으로 완주한다',()=>{
  graph()
  for(const [a,b] of [['plaza','library'],['engineering','sangnokwon'],['plaza','back-gate'],['haklim','info-q'],['law','temple'],['hyehwa','gate'],['stadium','main-gate']])for(const [from,to] of [[a,b],[b,a]]){
    const p={...at(from)},goal=at(to)
    let path=findRoute(p,goal)
    // The on-screen direction is refreshed after .32 m of displacement.
    for(let i=0;path.length&&i<2600;i++){
      const tip=path[0],d=distance(p,tip),f=.354/(d||1)
      advance(p,(tip.x-p.x)*f,(tip.z-p.z)*f)
      path=follow(p,path)
    }
    assert.equal(path.length,0)
    assert.ok(distance(p,goal)<1.55,from+' → '+to)
  }
})
test('큰 높이 차를 계단으로 오르내린다',()=>{
  graph()
  for(const [a,b,drop] of [['plaza','back-gate',30],['engineering','back-gate',28],['temple','law',12],['gate','main',28]]){
    const [from,to]=[at(a),at(b)],path=findRoute(from,to)
    assert.ok(path.length&&remaining(from,path)>distance(from,to))
    assert.ok(Math.abs(ground(from.x,from.z)-ground(to.x,to.z))>drop)
  }
  // The long steps beside the engineering building end at the street in front of the dormitory.
  const p={x:-100,z:15.4}
  // A railing runs down the middle of the natural stone between the two flights of granite.
  for(const [x,z] of [[-124,15.4],[-131,16.2],[-140,17.9],[-151,18.3],[-160,19.3],[-170,19.7],[-180,19.9],[-190,20.7],[-198,22.3],[-205,24.6]]){
    advance(p,x-p.x,z-p.z)
    assert.ok(Math.hypot(p.x-x,p.z-z)<.15,JSON.stringify(p))
  }
  assert.equal(place(p.x,p.z),'108계단')
  assert.ok(ground(p.x,p.z)< -30)
})
