// npm run roofs: height of the highest roof, slope or canopy over every square metre, for flying.
// Read from the packed models, so run it after npm run zones. tests/fly.test.js compares the result.
import {readFileSync,writeFileSync} from 'node:fs'
import {gzipSync} from 'node:zlib'
import {pathToFileURL} from 'node:url'
import {unpack} from '../src/pack.js'
import {sky} from '../src/fly.js'

// Trees are left out: their crowns fade in front of the camera. Repeated props are not in the meshes.
const plants=/leaf|core$|bark|twig/
const FINE=3                             // samples along each side of a square metre

export function roofs(read=name=>readFileSync(`public/assets/${name}.bin`)){
  const {x:cx,z:cz,size,low,step}=sky,n=size*FINE,left=cx-size/2,near=cz-size/2
  const top=new Float32Array(n*n).fill(-Infinity)
  for(const name of ['plaza','center','ground','south','north','east'])for(const {name:material,geometry:g} of unpack(new Uint8Array(read(name))).meshes){
    if(plants.test(material))continue
    const p=g.attributes.position.array,index=g.index.array
    for(let i=0;i<index.length;i+=3){
      const a=index[i]*3,b=index[i+1]*3,c=index[i+2]*3
      const ax=(p[a]-left)*FINE-.5,az=(p[a+2]-near)*FINE-.5,ux=(p[b]-p[a])*FINE,uz=(p[b+2]-p[a+2])*FINE,vx=(p[c]-p[a])*FINE,vz=(p[c+2]-p[a+2])*FINE
      const det=ux*vz-uz*vx
      if(Math.abs(det)<1e-6)continue
      const from=(q,u,v)=>Math.max(0,Math.ceil(q+Math.min(0,u,v))),to=(q,u,v)=>Math.min(n-1,Math.floor(q+Math.max(0,u,v)))
      for(let z=from(az,uz,vz),last=to(az,uz,vz);z<=last;z++)for(let x=from(ax,ux,vx),end=to(ax,ux,vx);x<=end;x++){
        const dx=x-ax,dz=z-az,s=(dx*vz-dz*vx)/det,t=(dz*ux-dx*uz)/det
        if(s< -1e-6||t< -1e-6||s+t>1.000001)continue
        const y=p[a+1]+s*(p[b+1]-p[a+1])+t*(p[c+1]-p[a+1])
        if(y>top[z*n+x])top[z*n+x]=y
      }
    }
  }
  // The third highest of nine samples ignores poles, wires and railings.
  const out=new Uint8Array(size*size),nine=new Float32Array(FINE*FINE)
  for(let z=0;z<size;z++)for(let x=0;x<size;x++){
    for(let j=0;j<FINE;j++)for(let i=0;i<FINE;i++)nine[j*FINE+i]=top[(z*FINE+j)*n+x*FINE+i]
    const y=nine.sort()[FINE*FINE-3]
    out[z*size+x]=y===-Infinity?0:Math.max(0,Math.min(255,Math.ceil((y-low)/step)))
  }
  return out
}
// Rows are stored as differences, which pack to a third of the size.
export function pack(heights){
  const {size}=sky,out=new Uint8Array(heights.length)
  for(let i=0;i<out.length;i++)out[i]=heights[i]-(i%size?heights[i-1]:0)
  return gzipSync(out,{level:9})
}
if(import.meta.url===pathToFileURL(process.argv[1]).href){
  const file=pack(roofs())
  writeFileSync('public/assets/roofs.bin',file)
  console.log('compressed roof heights',file.length)
}
