import {decodeStudent} from '../src/student.js'
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gait} from '../src/gait.js'
import {ground,stops} from '../src/walk.js'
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
  gpu.start(1,4096,gpu.texture(0,0,0,0,0),0,0,640)
  gpu.resize(585,1266,1)
  const base=gpu.staging()
  const buf=new Float32Array(gpu.memory.buffer,base,gpu.capacity()/4)
  const indices=new Uint32Array(gpu.memory.buffer,base+3*28,3)
  const identity=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]
  const add=(actor=0,z=4,kind=0)=>{
    buf.fill(0,0,43)
    for(let i=0;i<3;i++)buf.set([i-1,i%2,z],i*7)
    indices.set([0,1,2])
    buf.set([...identity,1,1,1],24)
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
test('되풀이되는 소품은 보이는 자리만 골라 한 번에 그린다',()=>{
  const {gpu,frame,add,buf,log}=device()
  const id=add()
  // Two places ahead, one far ahead and one behind the camera.
  ;[[0,5],[1,8],[0,200],[0,-30]].forEach(([x,z],i)=>buf.set([x,0,z,1,0,1,1,1,1],i*9))
  const group=gpu.herd(4,1.5,0)
  assert.equal(group,0)
  assert.equal(gpu.join(id,group),1)
  frame(0)
  assert.equal(gpu.draws(),2)
  assert.equal(gpu.triangles(),3)
  assert.ok(log.filter(m=>m.name==='draw').some(({args})=>args[1]===2))
  assert.equal(gpu.join(id,3),0)
  assert.equal(gpu.herd(0,1,0),-1)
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
test('관절 행렬을 캐릭터와 그림자에 공유하고 잘못된 크기를 거부한다',()=>{
  const {gpu,add,log}=device()
  const city=add(),actor=add(1)
  assert.equal(gpu.skin(city,3),0)
  assert.equal(gpu.skin(actor,4),0)
  assert.equal(gpu.skin(actor,3),1)
  assert.equal(gpu.joints(0),0)
  assert.equal(gpu.joints(53),0)
  assert.equal(gpu.joints(52),1)
  const poses=log.filter(m=>m.name==='palette')
  assert.equal(poses.length,2)
  assert.deepEqual(poses[0].args.slice(1),poses[1].args.slice(1))
})

const student=decodeStudent(readFileSync('public/assets/student.bin'))
test('과잠과 몸의 모든 정점이 유효한 관절을 사용하고 세 보행 클립을 읽는다',()=>{
  const {geometries,joints,clips}=student
  assert.equal(geometries.length,2)
  assert.equal(joints.length,52)
  for(const g of geometries){
    const {skinWeight,skinIndex}=g.attributes
    for(let i=0;i<skinWeight.count;i++){
      let sum=0
      for(let j=0;j<4;j++){
        const k=skinIndex.getComponent(i,j)
        assert.ok(Number.isInteger(k)&&k>=0&&k<joints.length)
        sum+=skinWeight.getComponent(i,j)
      }
      assert.ok(skinWeight.getX(i)>0&&Math.abs(sum-1)<.001)
    }
  }
  for(const k of ['idle','walk','run']){
    const {frames,samples}=clips[k]
    assert.equal(samples.length,frames*(5+joints.length*4))
    assert.ok(frames>1&&samples.every(Number.isFinite))
  }
})

test('대기에서 걷기와 달리기로 전환하면 발이 교대로 들리고 멈추면 양발이 내려온다',()=>{
  const {update,pos}=gait(student.joints,student.clips)
  const p={x:0,z:0,y:0,facing:0}
  let tick=0
  for(const speed of [0,2.05,4.85,0]){
    let left=0,right=0
    for(let i=0;i<130;i++){
      update(p,1/60,tick++/60,speed)
      if(i<50)continue
      left=Math.max(left,pos[12].y-pos[20].y)
      right=Math.max(right,pos[20].y-pos[12].y)
    }
    const min=speed>3?.26:.09
    assert.ok(speed?left>min&&right>min:left<.01&&right<.01)
  }
})

test('도서관 계단 양방향에서 보행 속도별로 지면에 적응하고 뼈 길이를 보존한다',()=>{
  for(const pace of [2.05,4.85])for(const dir of [1,-1]){
    const {update,pos,legs,palette}=gait(student.joints,student.clips)
    const p={facing:dir*Math.PI/2,z:106.9}
    let adjusted=0
    for(let t=0;t<20/pace;t+=1/60){
      p.x=(dir===1?-76:-54.6)+pace*t*dir
      p.y=ground(p.x,p.z)
      update(p,1/60,t,pace)
      assert.ok(palette.every(Number.isFinite))
      for(const {hip,lower,upper,floor} of legs){
        assert.ok(Math.abs(pos[hip].distanceTo(pos[hip+1])-upper)<1e-5)
        assert.ok(Math.abs(pos[hip+1].distanceTo(pos[hip+2])-lower)<1e-5)
        if(Math.abs(floor)>.06)adjusted++
      }
    }
    assert.ok(adjusted>10)
  }
})
test('약도의 번호와 이름은 작은 화면의 여백을 감안해 같은 장소를 선택한다',()=>{
  for(const [width,height] of [[350,268],[280,153],[372,285]]){
    const canvas={width:960,height:736,getBoundingClientRect:()=>({left:20,top:100,width,height})}
    const k=Math.min(width/960,height/736)*1.52
    const pick=(x,z)=>stops[pickSpot(canvas,20+width/2+(52-x)*k,100+height/2+(-10-z)*k)]?.slug
    for(const [slug,x,z] of [['library',-80,66],['library',-86,84],['engineering',-140,40],['sangnokwon',-5,148],['elephants',0,-18],['info-p',-178,-100],['student-center',-210,-166],['stadium',95,175],['gate',234,-106],['main-gate',304,116]])assert.equal(pick(x,z),slug)
    assert.equal(pickSpot(canvas,1,5),-1)
  }
})
