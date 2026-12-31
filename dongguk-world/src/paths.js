// Floors, slopes, obstacles and map shapes. Every zone is written by modeling/blender/build.py
// together with the model it belongs to, so feet meet the surface that is drawn.
import ground from './ground.json' with {type:'json'}
import plaza from './plaza.json' with {type:'json'}
import center from './center.json' with {type:'json'}
import south from './south.json' with {type:'json'}
import north from './north.json' with {type:'json'}
import east from './east.json' with {type:'json'}

const zones=[ground,plaza,center,south,north,east]
const pairs=(a,k)=>Array.from({length:(a.length-k)/2},(_,i)=>[a[k+i*2]/100,a[k+i*2+1]/100])
const shapes=z=>z.plan.map(({kind,pts})=>({kind,pts:pairs(pts,0)}))
export const plan=zones.flatMap(shapes),lawns=shapes(plaza).filter(({kind})=>kind==='grass')
export const posts=zones.flatMap(({posts:p})=>Array.from({length:p.length/4},(_,i)=>p.slice(i*4,i*4+4).map(v=>v/100)))
const solids=zones.flatMap(z=>z.walls.map(w=>({top:w[0]/100,pts:pairs(w,1)})))
for(const s of solids){
  const xx=s.pts.map(p=>p[0]),zz=s.pts.map(p=>p[1])
  Object.assign(s,{minX:Math.min(...xx),maxX:Math.max(...xx),minZ:Math.min(...zz),maxZ:Math.max(...zz)})
}
// Everything is filed under 5 m cells. Boundary cells include both neighbours.
const cell=5,key=(x,z)=>Math.floor(x/cell)*1000+Math.floor(z/cell)
function file(grid,item,l,r,a,b){
  for(let i=Math.floor(l/cell);i<=Math.floor(r/cell);i++)for(let j=Math.floor(a/cell);j<=Math.floor(b/cell);j++){
    const k=1000*i+j
    if(!grid.has(k))grid.set(k,[])
    grid.get(k).push(item)
  }
}
const postGrid=new Map(),solidGrid=new Map()
for(const p of posts)file(postGrid,p,p[0]-p[2]-1,p[0]+p[2]+1,p[1]-p[2]-1,p[1]+p[2]+1)
for(const s of solids)file(solidGrid,s,s.minX-1,s.maxX+1,s.minZ-1,s.maxZ+1)
function facet(grid,a,b,c){
  const dx=b[0]-a[0],dz=b[2]-a[2],ex=c[0]-a[0],ez=c[2]-a[2]
  const det=dx*ez-dz*ex,slack=.02/Math.abs(det)
  if(Math.abs(det)<1e-7)return
  // Two centimetres of slack close the cracks between rounded polygons.
  const q={x:a[0],y:a[1],z:a[2],u:ez/det,v:-ex/det,s:-dz/det,t:dx/det,dy:b[1]-a[1],ey:c[1]-a[1],
    eu:slack*Math.hypot(ex,ez),ev:slack*Math.hypot(dx,dz),ew:slack*Math.hypot(ex-dx,ez-dz)}
  const xx=[a[0],b[0],c[0]],zz=[a[2],b[2],c[2]]
  file(grid,q,Math.min(...xx)-.02,Math.max(...xx)+.02,Math.min(...zz)-.02,Math.max(...zz)+.02)
}
function topmost(grid,x,z){
  const local=grid.get(key(x,z))
  let y=null
  if(local)for(const q of local){
    const dx=x-q.x,dz=z-q.z,u=q.u*dx+q.v*dz,v=q.s*dx+q.t*dz
    if(u< -q.eu||v< -q.ev||u+v>1+q.ew)continue
    const h=q.y+q.dy*u+q.ey*v
    if(y===null||h>y)y=h
  }
  return y
}
const floorGrid=new Map(),bankGrid=new Map()
for(const {points,floors,banks} of zones)for(const [grid,list] of [[floorGrid,floors],[bankGrid,banks]]){
  const p=i=>[points[i*3]/100,points[i*3+1]/100,points[i*3+2]/100]
  for(let i=0;i<list.length;i+=3)facet(grid,p(list[i]),p(list[i+1]),p(list[i+2]))
}
// Height of the walking surface, or null where nobody can stand.
export const deckY=(x,z)=>topmost(floorGrid,x,z)
// Anything the camera should stay above, including slopes nobody walks on.
export function surfaceY(x,z){
  const y=deckY(x,z),bank=topmost(bankGrid,x,z)
  return y===null?bank:bank===null?y:Math.max(y,bank)
}
export function inside(x,z,poly,r=0){
  let yes=false
  for(let i=0,j=poly.length-1;i<poly.length;j=i++){
    const [x1,z1]=poly[i],[x2,z2]=poly[j]
    if(r>0){
      const u=x2-x1,v=z2-z1
      const t=Math.max(0,Math.min(1,((x-x1)*u+(z-z1)*v)/(u*u+v*v||1)))
      if((x-x1-u*t)**2+(z-z1-v*t)**2<r*r)return true
    }
    if((z1>z)!==(z2>z)&&x<(x2-x1)*(z-z1)/(z2-z1)+x1)yes=!yes
  }
  return yes
}
// The soles need some floor on every side.
export const hugsEdge=(x,z,r)=>deckY(x+r,z)===null||deckY(x-r,z)===null||deckY(x,z+r)===null||deckY(x,z-r)===null
// Walls, trees, lamps and cars. Those that end below y are ignored.
export function hitsSolid(x,z,margin,y=-90){
  const k=key(x,z)
  for(const [a,b,r,top] of postGrid.get(k)??[])if(top>y&&(x-a)**2+(z-b)**2<(r+margin)**2)return true
  for(const s of solidGrid.get(k)??[]){
    if(s.top<=y||x<s.minX-margin||x>s.maxX+margin||z<s.minZ-margin||z>s.maxZ+margin)continue
    if(inside(x,z,s.pts,margin))return true
  }
  return false
}
