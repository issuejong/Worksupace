// Reads a zone written by modeling/blender/build.py: delta-coded 16-bit
// positions and texture coordinates, 8-bit normals and baked sky visibility.
import {BufferAttribute,BufferGeometry} from 'three'
import {gunzipSync} from 'three/addons/libs/fflate.module.js'

export function unpack(bytes){
  const raw=gunzipSync(bytes)
  const size=new DataView(raw.buffer,raw.byteOffset).getUint32(0,true)
  const info=JSON.parse(new TextDecoder().decode(raw.subarray(4,4+size)))
  if(info.version!==1)throw Error('Unsupported zone')
  let at=4+size
  const take=n=>raw.subarray(at,at+=n)
  function words(n){
    const lo=take(n),hi=take(n),out=new Uint16Array(n)
    for(let i=0,last=0;i<n;i++){
      const z=lo[i]|hi[i]<<8
      out[i]=last=last+((z>>>1)^-(z&1))&65535
    }
    return out
  }
  function octets(n,Type){
    const code=take(n),out=new Type(n)
    for(let i=0,last=0;i<n;i++)out[i]=last=last+((code[i]>>>1)^-(code[i]&1))&255
    return out
  }
  const spread=(out,n,k,parts,map)=>parts.forEach((a,c)=>{for(let i=0;i<n;i++)out[i*k+c]=map(a[i],c)})
  const mesh=({name,vertices:n,indices,box,uv})=>{
    const position=new Float32Array(n*3),normal=new Float32Array(n*3),coords=new Float32Array(n*2)
    spread(position,n,3,[words(n),words(n),words(n)],(v,c)=>box[c]+v/65535*box[c+3])
    spread(normal,n,3,[octets(n,Int8Array),octets(n,Int8Array),octets(n,Int8Array)],v=>v/127)
    spread(coords,n,2,[words(n),words(n)],(v,c)=>uv[c]+v/65535*uv[c+2])
    const sky=octets(n,Uint8Array),geometry=new BufferGeometry()
    geometry.setAttribute('position',new BufferAttribute(position,3))
    geometry.setAttribute('normal',new BufferAttribute(normal,3))
    geometry.setAttribute('uv',new BufferAttribute(coords,2))
    geometry.setAttribute('sky',new BufferAttribute(sky,1,true))
    geometry.setIndex(new BufferAttribute(new Uint32Array(words(indices)),1))
    return {name,geometry}
  }
  const meshes=info.meshes.map(mesh)
  // Leaf cards: centre, width, height, turn about the vertical, tilt and light.
  const leaves=info.leaves.map(({name,count:n,box,size})=>{
    const xyz=[words(n),words(n),words(n)],[w,h,turn,tilt,light]=[take(n),take(n),take(n),take(n),take(n)]
    const cards=Array.from({length:n},(_,i)=>[
      box[0]+xyz[0][i]/65535*box[3],box[1]+xyz[1][i]/65535*box[4],box[2]+xyz[2][i]/65535*box[5],
      w[i]/255*size,h[i]/255*size,turn[i]/256*Math.PI*2,(tilt[i]<<24>>24)/127*1.6,light[i]/127.5])
    return {name,cards}
  })
  // Repeated things: centre of the foot, bearing, size and tint of every copy.
  const props=info.props.map(({name,meshes,count:n,box})=>{
    const parts=meshes.map(mesh),xyz=[words(n),words(n),words(n)],[turn,size,r,g,b]=[take(n),take(n),take(n),take(n),take(n)]
    const places=Array.from({length:n},(_,i)=>[
      box[0]+xyz[0][i]/65535*box[3],box[1]+xyz[1][i]/65535*box[4],box[2]+xyz[2][i]/65535*box[5],
      turn[i]/256*Math.PI*2,size[i]/127.5,r[i]/127.5,g[i]/127.5,b[i]/127.5])
    return {name,meshes:parts,places}
  })
  if(at!==raw.length)throw Error('Invalid zone data')
  return {...info,meshes,leaves,props}
}
