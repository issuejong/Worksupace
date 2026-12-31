import {test} from 'node:test'
import assert from 'node:assert/strict'
import {look} from '../src/look.js'

// The same forward vector as the camera in main.js.
const forward=p=>[Math.sin(p.yaw),-Math.tan(p.pitch),Math.cos(p.yaw)]

test('마우스와 손가락 모두 끄는 방향을 바라본다',()=>{
  for(const mouse of [true,false])for(const first of [true,false])for(const yaw of [0,.7,-2.4]){
    const [x,,z]=forward({yaw,pitch:0}),right=[-z,x]
    const side=dx=>{const p={yaw,pitch:.1};look(p,dx,0,mouse,first);assert.equal(p.pitch,.1);const f=forward(p);return f[0]*right[0]+f[2]*right[1]}
    const rise=dy=>{const p={yaw,pitch:.1};look(p,0,dy,mouse,first);assert.equal(p.yaw,yaw);return forward(p)[1]-forward({yaw,pitch:.1})[1]}
    assert.ok(side(60)>0,'오른쪽으로 끌면 오른쪽')
    assert.ok(side(-60)<0,'왼쪽으로 끌면 왼쪽')
    assert.ok(rise(-60)>0,'위로 끌면 위')
    assert.ok(rise(60)<0,'아래로 끌면 아래')
  }
})
test('시선은 시점별 상하 한계를 넘지 않는다',()=>{
  for(const mouse of [true,false])for(const [first,top] of [[true,-1.16],[false,-.87]]){
    const p={yaw:0,pitch:0}
    look(p,0,-9000,mouse,first);assert.equal(p.pitch,top)
    look(p,0,9000,mouse,first);assert.equal(p.pitch,1.03)
  }
})
