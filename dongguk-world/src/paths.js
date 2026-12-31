import data from './areas.json' with {type:'json'}
import plaza from './plaza.json' with {type:'json'}
import center from './center.json' with {type:'json'}

export const {outlines,decks,parkedCars,roads,grove,planters}=data
export const obstacles=[...data.obstacles,...parkedCars]
// Zones built in Blender carry their own floors, slopes and obstacles.
const zones=[plaza,center]
const pairs=(a,k)=>Array.from({length:(a.length-k)/2},(_,i)=>[a[k+i*2]/100,a[k+i*2+1]/100])
export const plan=zones.flatMap(z=>z.plan.map(({kind,pts})=>({kind,pts:pairs(pts,0)})))
export const posts=zones.flatMap(({posts:p})=>Array.from({length:p.length/4},(_,i)=>p.slice(i*4,i*4+4).map(v=>v/100)))
const solids=zones.flatMap(z=>z.walls.map(w=>({top:w[0]/100,pts:pairs(w,1)})))
// Outlines replaced by zones keep their place in the list because signs refer to it by index.
const replaced=['만해관','다향관']
const edges=outlines.filter(a=>a.kind==='building'&&!replaced.includes(a.name)).map(({name,pts})=>({name,pts}))
for(const s of [...edges,...solids]){
  const xx=s.pts.map(p=>p[0]),zz=s.pts.map(p=>p[1])
  Object.assign(s,{minX:Math.min(...xx),maxX:Math.max(...xx),minZ:Math.min(...zz),maxZ:Math.max(...zz)})
}
// Everything is filed under 10 m cells. Boundary cells include both neighbours.
const key=(x,z)=>Math.floor(x/10)*1000+Math.floor(z/10)
function file(grid,item,l,r,a,b){
  for(let i=Math.floor(l/10);i<=Math.floor(r/10);i++)for(let j=Math.floor(a/10);j<=Math.floor(b/10);j++){
    const k=1000*i+j
    if(!grid.has(k))grid.set(k,[])
    grid.get(k).push(item)
  }
}
const grid=new Map(),postGrid=new Map(),solidGrid=new Map()
for(const d of decks)file(grid,d,d[0],d[1],d[2],d[3])
for(const p of posts)file(postGrid,p,p[0]-p[2]-1,p[0]+p[2]+1,p[1]-p[2]-1,p[1]+p[2]+1)
for(const s of solids)file(solidGrid,s,s.minX-1,s.maxX+1,s.minZ-1,s.maxZ+1)
// Heights come from the triangles that are drawn. At bends C++ splits each
// quad along a-c, so use identical triangles instead of averaging the width.
function facet(grid,a,b,c){
  const dx=b[0]-a[0],dz=b[2]-a[2],ex=c[0]-a[0],ez=c[2]-a[2]
  const det=dx*ez-dz*ex,slack=.02/Math.abs(det)
  if(Math.abs(det)<1e-7)return false
  // Two centimetres of slack close the cracks between rounded polygons.
  const q={x:a[0],y:a[1],z:a[2],u:ez/det,v:-ex/det,s:-dz/det,t:dx/det,dy:b[1]-a[1],ey:c[1]-a[1],
    eu:slack*Math.hypot(ex,ez),ev:slack*Math.hypot(dx,dz),ew:slack*Math.hypot(ex-dx,ez-dz)}
  const xx=[a[0],b[0],c[0]],zz=[a[2],b[2],c[2]]
  file(grid,q,Math.min(...xx)-.02,Math.max(...xx)+.02,Math.min(...zz)-.02,Math.max(...zz)+.02)
  return true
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
const roadGrid=new Map(),floorGrid=new Map(),bankGrid=new Map()
for(const [a,b,c,d] of roads)if(!facet(roadGrid,a,b,c)||!facet(roadGrid,a,c,d))throw Error('Degenerate road surface')
for(const {points,floors,banks} of zones)for(const [grid,list] of [[floorGrid,floors],[bankGrid,banks]]){
  const p=i=>[points[i*3]/100,points[i*3+1]/100,points[i*3+2]/100]
  for(let i=0;i<list.length;i+=3)facet(grid,p(list[i]),p(list[i+1]),p(list[i+2]))
}
export const floorY=(x,z)=>topmost(floorGrid,x,z)
const roadY=(x,z)=>topmost(roadGrid,x,z)
export function deckY(x,z){
  const y=floorY(x,z)
  if(y!==null)return y
  if(z< -37)return roadY(x,z)
  const slabs=grid.get(key(x,z))
  if(!slabs)return null
  for(let i=0;i<slabs.length;i++){
    const t=slabs[i]
    if(x<t[0]||x>t[1]||z<t[2]||z>t[3])continue
    let f=t[6]?(x-t[0])/(t[1]-t[0]):(z-t[2])/(t[3]-t[2])
    if(t[7]>0)f=(t[5]>t[4]?Math.ceil(f*t[7]):Math.floor(f*t[7]))/t[7]
    return t[4]+(t[5]-t[4])*f
  }
  return null
}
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
      const t=Math.max(0,Math.min(1,((x-x1)*u+(z-z1)*v)/(u*u+v*v)))
      if((x-x1-u*t)**2+(z-z1-v*t)**2<r*r)return true
    }
    if((z1>z)!==(z2>z)&&x<(x2-x1)*(z-z1)/(z2-z1)+x1)yes=!yes
  }
  return yes
}
const portals=[
  [-61.91,-59.86,33.12,45.31],[-61.68,-52.45,44.26,45.36],[-53.86,-52.56,32.8,34],
  [-70.24,-60.04,22.41,29.52],[-60.8,-53.91,46.58,97.32],
  [-124.12,-123,29.64,38.51],[-21.8,-14.94,131.25,132.59],[-22.04,-20.08,132.2,146.67],
  [-24.65,-21.86,100.32,126.91],[-14.54,-12.47,127.19,127.62]
]
// A* needs more clearance than a point at the outside of a bend.
export function hugsEdge(x,z,r){
  if(z>=-40.9&&floorY(x,z)===null)return false
  return deckY(x+r,z)===null||deckY(x-r,z)===null||
         deckY(x,z+r)===null||deckY(x,z-r)===null
}
export function hitsWall(x,z,margin){
  for(const b of edges){
    const pad=.33+margin
    if(x<b.minX-pad||x>b.maxX+pad||z<b.minZ-pad||z>b.maxZ+pad)continue
    if(inside(x,z,b.pts,pad))return true
  }
  for(const [l,r,a,b] of portals)if(x>=l-margin&&x<=r+margin&&z>=a-margin&&z<=b+margin)return true
  return false
}
// Posts and closed shapes of the new zones. Those that end below y are ignored.
export function hitsSolid(x,z,margin,y=-90){
  const k=key(x,z)
  for(const [a,b,r,top] of postGrid.get(k)??[])if(top>y&&(x-a)**2+(z-b)**2<(r+margin)**2)return true
  for(const s of solidGrid.get(k)??[]){
    if(s.top<=y||x<s.minX-margin||x>s.maxX+margin||z<s.minZ-margin||z>s.maxZ+margin)continue
    if(inside(x,z,s.pts,margin))return true
  }
  return false
}
export const extraTrees=[
  [-55.3,24.3,8],[-80.53,27.52,6.9,1],[-89,27.1,8.2],[-101.4,27.4,6.4],
  [-112,37.4,4.1,1],[-117.2,30,5,1],
  ...Array.from({length:9},(_,i)=>[-54.9,49.5+i*5.57,6.48+1.1*Math.cos(i*2),1]),
  [-34,88,6.8],[-24,95,6.4,1],[-19,87,5.9,1],[-11,96,7.2],[3,95.8,8.1],[17,96,7.2],[32,85.8,7.9],
  [-27.2,105,6.6,1],[-27.1,110,9.2],[-27.4,114.3,7.8],[-27.6,117.2,6.5,1],
  [-38.1,142.8,8.7],[-25,151,7.9,1],[-37,152.4,8.6]
]
export const extraLamps=[[-51.6,27.2],[-79,27.3],[-98,27.3],[-118.5,37.3],[-55.3,63.7],[-55.7,85.3],[-32,95.6],[-50.8,115.2],[-46.5,126.6],[-26.6,147.8],[-31,149.7]]
export function deckPlace(x,z){
  if(z< -41.2){
    if(z< -133)return '학생회관'
    if(x< -186&&z> -115)return '정보문화관 Q동'
    if(x< -151)return '정보문화관 P동'
    if(x< -107)return '원흥관 앞'
    return '만해광장 가는 길'
  }
  if(z>=119&&x> -51.2)return '상록원'
  if(z>=85&&x> -39.6)return '과학관'
  if(x< -103.35&&z<42)return '신공학관'
  if(x< -53.96&&z>106)return '도서관 계단'
  if(x< -45.35&&z>=25&&z<106.7)return '중앙도서관'
  if(x< -45.35&&z>=41.5)return '상록원 가는 길'
  return null
}
