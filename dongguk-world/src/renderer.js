import {Matrix4,Vector3,RepeatWrapping} from 'three'
import {host} from './gl-host.js'

// Square of ground covered by the wide shadow map, the height field and the contact mask.
export const area={x:20,z:20,size:640}

const types={path:1,granite:2,grass:3,asphalt:4,glass:5,lit:5,bark:7,tile:9,metal:10,brass:10,limestone:11,brick:12}
const identity=new Matrix4(),center=new Vector3(),direction=new Vector3()

export async function renderer(gl,mobile){
  const images=[],textures=new Map(),actors=[]
  const link=host(gl,images)
  const response=await fetch('/assets/walk.wasm')
  if(!response.ok)throw Error('WebAssembly HTTP '+response.status)
  const {instance}=await WebAssembly.instantiate(await response.arrayBuffer(),link.imports)
  const gpu=instance.exports
  link.connect(gpu.memory)
  gpu._initialize?.()
  const base=gpu.staging()
  const staging=new Float32Array(gpu.memory.buffer,base,gpu.capacity()/4)
  const u32=new Uint32Array(gpu.memory.buffer,base,gpu.capacity()/4)
  const u8=new Uint8Array(gpu.memory.buffer,base,gpu.capacity())
  const white=document.createElement('canvas')
  white.width=white.height=2
  const pen=white.getContext('2d');pen.fillStyle='white';pen.fillRect(0,0,2,2)
  images.push(white)
  gpu.start(+mobile,gl.getParameter(gl.MAX_TEXTURE_SIZE),gpu.texture(0,0,0,0,0),area.x,area.z,area.size)
  function upload(t){
    if(!t)return 0
    if(!textures.has(t)){
      const index=images.push(t.image)-1
      textures.set(t,gpu.texture(index,+t.flipY,+(t.wrapS===RepeatWrapping),t.name==='groundShade'?3:t.name==='sky'?2:+(t.name==='grass'),+!!t.userData.linear))
    }
    return textures.get(t)
  }
  // Convert indexed and non-indexed source geometry to one upload format.
  function add(o){
    const g=o.geometry,mat=o.material,dynamic=o.userData.actor===true
    const pos=g.attributes.position,normal=g.attributes.normal
    const uv=g.attributes.uv,tint=g.attributes.color,sky=g.attributes.sky
    const vertices=pos.count,index=g.index,num=index?index.count:vertices
    const copies=o.isInstancedMesh?o.count:1
    if(vertices*7+num+19*copies>staging.length)throw Error('Mesh exceeds staging memory '+o.name)
    let at=0
    for(let i=0;i<vertices;i++){
      staging[at++]=pos.getX(i);staging[at++]=pos.getY(i);staging[at++]=pos.getZ(i)
      // Normals are signed bytes. Tints are square roots so that dark colours keep their steps.
      const n=at++*4
      u8[n]=normal?Math.round(normal.getX(i)*127):0;u8[n+1]=normal?Math.round(normal.getY(i)*127):127;u8[n+2]=normal?Math.round(normal.getZ(i)*127):0;u8[n+3]=0
      staging[at++]=uv?uv.getX(i):0;staging[at++]=uv?uv.getY(i):0
      const c=at++*4
      for(let k=0;k<3;k++)u8[c+k]=tint?Math.min(255,Math.round(Math.sqrt(Math.max(0,tint.getComponent(i,k)))*255)):255
      u8[c+3]=sky?Math.round(sky.getX(i)*255):255
    }
    if(index){u32.set(index.array,at);at+=num}
    else for(let j=0;j<num;j++)u32[at++]=j
    const colors=o.instanceColor,matrices=o.instanceMatrix
    for(let i=0;i<copies;i++){
      if(matrices)staging.set(matrices.array.subarray(16*i,16*i+16),at)
      else staging.set(identity.elements,at)
      at+=16
      staging[at++]=colors?colors.getX(i):1;staging[at++]=colors?colors.getY(i):1;staging[at++]=colors?colors.getZ(i):1
    }
    const s=o.isInstancedMesh?o:g
    if(!s.boundingSphere)s.computeBoundingSphere()
    center.copy(s.boundingSphere.center).applyMatrix4(o.matrixWorld)
    const radius=s.boundingSphere.radius*o.matrixWorld.getMaxScaleOnAxis()
    const kind=mat.userData.kind??(mat.alphaTest>0?6:mat.isMeshBasicMaterial?8:types[o.name]??types[mat.map?.name]??0)
    const texture=upload(mat.map),normalTex=upload(mat.userData.detail),arm=upload(mat.userData.arm)
    const c=mat.color
    const id=gpu.mesh(vertices,num,copies,kind,texture,normalTex,arm,+dynamic,+o.castShadow,c.r,c.g,c.b,center.x,center.y,center.z,radius)
    if(id<0)throw Error('Upload failed for '+o.name)
    if(dynamic){
      const {skinIndex,skinWeight}=g.attributes
      for(let i=0;i<vertices;i++)for(let j=0;j<4;j++){
        staging[i*8+j]=skinIndex.getComponent(i,j)
        staging[i*8+4+j]=skinWeight.getComponent(i,j)
      }
      if(!gpu.skin(id,vertices))throw Error('Invalid student skin')
      actors.push([o,id])
    }
    else{staging.set(o.matrixWorld.elements);gpu.pose(id,1)}
    return id
  }
  // One set of meshes for every place of a repeated thing.
  function herd({meshes,places}){
    let low=Infinity,high=-Infinity,wide=0
    for(const {geometry:g} of meshes){
      const p=g.attributes.position
      for(let i=0;i<p.count;i++){
        low=Math.min(low,p.getY(i));high=Math.max(high,p.getY(i));wide=Math.max(wide,Math.hypot(p.getX(i),p.getZ(i)))
      }
    }
    const ids=meshes.map(add)
    places.forEach(([x,y,z,turn,size,r,g,b],i)=>staging.set([x,y,z,Math.cos(turn),Math.sin(turn),size,r,g,b],i*9))
    const group=gpu.herd(places.length,Math.hypot(wide,(high-low)/2),(high+low)/2)
    if(group<0||!ids.every(id=>gpu.join(id,group)))throw Error('Too many repeated things')
  }
  let pixelRatio=1,loop,token
  function tick(ms){if(loop)loop(ms);if(loop)token=requestAnimationFrame(tick)}
  return {
    load(scene){
      scene.updateMatrixWorld(true)
      upload(scene.environment)
      upload(scene.userData.groundShade)
      scene.traverse(o=>{if(o.isMesh)add(o)})
      for(const group of scene.userData.herds??[])herd(group)
      scene.userData.herds=[]
      // The GPU now owns all static buffers. Keep only the animated joint tree.
      scene.environment=null
      scene.clear()
      images.length=0
      textures.clear()
      const error=gl.getError()
      if(error)throw Error('Upload GL '+error)
    },
    setPixelRatio(value){pixelRatio=value},
    setSize(w,h){
      gl.canvas.width=Math.floor(w*pixelRatio);gl.canvas.height=Math.floor(h*pixelRatio)
      gpu.resize(gl.drawingBufferWidth,gl.drawingBufferHeight,pixelRatio<.9?0:1)
    },
    setAnimationLoop(cb){
      cancelAnimationFrame(token);loop=cb
      if(cb)token=requestAnimationFrame(tick)
    },
    render(scene,camera,p,showActor,hold=false){
      if(showActor&&actors.length){
        const pose=actors[0][0].userData.palette
        staging.set(pose)
        if(!gpu.joints(pose.length/16))throw Error('Invalid joint count')
      }
      for(const [o,id] of actors){
        if(showActor){o.updateWorldMatrix(true,false);staging.set(o.matrixWorld.elements)}
        gpu.pose(id,+showActor)
      }
      const e=camera.position
      camera.getWorldDirection(direction)
      const {x,y,z}=direction
      const m=camera.projectionMatrix.elements
      gpu.hold(+hold)
      gpu.frame(e.x,e.y,e.z,x,y,z,m[5],camera.aspect,m[9],p.x,p.y,p.z)
    },
    stats(){return {draws:gpu.draws(),triangles:gpu.triangles(),error:gl.getError()}}
  }
}
