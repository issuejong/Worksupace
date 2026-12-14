import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gait} from '../src/gait.js'
import {ground} from '../src/walk.js'
import {pickSpot} from '../src/map.js'

// The fake device records commands from the exact production WASM. Browser
// fixtures cover shader compilation, rasterization, and input separately.
function device(){
  const module=new WebAssembly.Module(readFileSync('public/assets/walk.wasm'))
  let next=0
  const log=[]
  const gl={}
  for(const entry of WebAssembly.Module.imports(module)){
    if(entry.module==='wasi_snapshot_preview1'){
      assert.equal(entry.name,'random_get')
      continue
    }
    assert.equal(entry.module,'gl')
    const name=entry.name
    gl[name]=(...args)=>{
      log.push({name,args})
      return ++next
    }
  }
  const instance=new WebAssembly.Instance(module,{gl,wasi_snapshot_preview1:{random_get:()=>0}})
  const gpu=instance.exports
  gpu._initialize()
  gpu.start(1,4096,gpu.texture(0,0,0,0,0))
  gpu.resize(585,1266,1)
  const base=gpu.staging()
  const buf=new Float32Array(gpu.memory.buffer,base,gpu.capacity()/4)
  const indices=new Uint32Array(gpu.memory.buffer,base+3*44,3)
  const identity=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]
  const add=(actor=0,z=4,kind=0)=>{
    buf.fill(0,0,55)
    for(let i=0;i<3;i++)buf.set([i-1,i%2,z,0,0,1,0,0,1,1,1],i*11)
    indices.set([0,1,2])
    buf.set([...identity,1,1,1],36)
    return gpu.mesh(3,3,1,kind,0,0,0,actor,1,1,1,1,0,0,z,1)
  }
  const frame=x=>{
    log.length=0
    gpu.frame(0,0,0,0,0,1,1,1,0,x,0,0)
    return log.filter(m=>m.name==='triangle').length
  }
  return {gpu,frame,add,log,indices,buf,identity}
}
test('C++ 렌더러가 첫 프레임에만 6방향 반사를 생성하고 시야 뒤의 메시를 제외한다',()=>{
  const {gpu,frame,add,log}=device()
  assert.equal(add(),0)
  assert.equal(add(0,-15),1)
  assert.equal(frame(0),8)
  assert.equal(gpu.draws(),1)
  assert.equal(gpu.triangles(),1)
  assert.equal(frame(1),2)
  const clears=()=>log.filter(({name,args})=>name==='clear'&&args[0]===0x100).length
  assert.equal(clears(),1)
  assert.equal(frame(19),2)
  assert.equal(clears(),2)
  assert.equal(frame(38),8)
})
test('근거리 잔디는 가까이 있는 구역만 그린다',()=>{
  const {gpu,add,frame}=device()
  add(0,5,27)
  add(0,15,27)
  add(0,15,3)
  frame(0)
  assert.equal(gpu.triangles(),2)
})
test('1인칭에서는 캐릭터 드로우를 생략하고 잘못된 인덱스를 거부한다',()=>{
  const {gpu,frame,add,buf,identity,indices}=device()
  const id=add(1)
  frame(0)
  assert.equal(gpu.triangles(),1)
  gpu.pose(id,0)
  frame(1)
  assert.equal(gpu.triangles(),0)
  buf.set(identity)
  gpu.pose(id,1)
  frame(2)
  assert.equal(gpu.triangles(),1)
  indices[1]=3
  assert.equal(gpu.mesh(3,3,1,0,0,0,0,0,1,1,1,1,0,0,0,1),-1)
  assert.equal(gpu.mesh(0xffffffff,3,1,0,0,0,0,0,1,1,1,1,0,0,0,1),-1)
})
test('걷기와 달리기 모두 도서관 계단을 오르내릴 때 발목과 무릎 각도가 유효하다',()=>{
  for(const pace of [2.05,4.85])for(const dir of [1,-1]){
    const animate=gait()
    const p={facing:dir*Math.PI/2,z:109}
    let adjusted=0
    for(let t=0;t<20/pace;t+=1/60){
      p.x=(dir===1?-74:-54)+pace*t*dir
      p.y=ground(p.x,p.z)
      const {feet,hipHeight}=animate(p,1/60,t,pace)
      assert.ok(hipHeight>=.71&&hipHeight<=.935)
      for(const foot of feet){
        assert.ok(foot.knee>=0&&foot.knee<=Math.PI)
        assert.ok(Math.abs(foot.hip+foot.knee+foot.ankle-foot.roll)<1e-6)
        if(Math.abs(foot.y)>.06)adjusted++
      }
    }
    assert.ok(adjusted>10)
  }
})
test('약도의 번호와 이름은 작은 화면의 여백을 감안해 같은 장소를 선택한다',()=>{
  for(const [width,height] of [[350,268],[280,153],[372,285]]){
    const canvas={width:960,height:736,getBoundingClientRect:()=>({left:20,top:100,width,height})}
    const k=Math.min(width/960,height/736)*3.08
    const pick=(x,z)=>pickSpot(canvas,20+width/2+(-58-x)*k,100+height/2+(63-z)*k)
    assert.equal(pick(-64,49),5)
    assert.equal(pick(-134,52),6)
    assert.equal(pick(-20,140),7)
    assert.equal(pick(-51,150),7)
    assert.equal(pick(-2,-18),3)
    assert.equal(pick(-25,-9),4)
    assert.equal(pickSpot(canvas,1,5),-1)
  }
})
