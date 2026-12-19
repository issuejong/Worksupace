import data from './areas.json' with {type:'json'}

export const {outlines,decks,parkedCars,roads,grove,planters}=data
export const obstacles=[...data.obstacles,...parkedCars]
const edges=outlines.filter(a=>a.kind==='building').map(({name,pts})=>{
  const xx=pts.map(p=>p[0]),zz=pts.map(p=>p[1])
  return {name,pts,minX:Math.min(...xx),maxX:Math.max(...xx),minZ:Math.min(...zz),maxZ:Math.max(...zz)}
})
const apron=[-49.5,-39.5,35,41.55,0,0,0,0,'asphalt']
const zones=[...decks,apron]
// Pre-sort the deck slabs into 10 m cells. Boundary cells include both surfaces.
const grid=new Map()
const key=(x,z)=>Math.floor(x/10)*100+Math.floor(z/10)
for(const d of zones){
  for(let i=Math.floor(d[0]/10);i<=Math.floor(d[1]/10);i++)for(let j=Math.floor(d[2]/10);j<=Math.floor(d[3]/10);j++){
    const k=100*i+j
    if(!grid.has(k))grid.set(k,[])
    grid.get(k).push(d)
  }
}
// C++ splits each quad along a-c. Use identical triangles at bends instead
// of projecting the player onto a flat strip or averaging across the width.
const ramps=roads.flatMap(([a,b,c,d])=>[[a,b,c],[a,c,d]]).map(([a,b,c])=>{
  const dx=b[0]-a[0],dz=b[2]-a[2],ex=c[0]-a[0],ez=c[2]-a[2]
  const det=dx*ez-dz*ex
  if(Math.abs(det)<1e-7)throw Error('Degenerate road surface')
  return {x:a[0],y:a[1],z:a[2],u:ez/det,v:-ex/det,s:-dz/det,t:dx/det,
    dy:b[1]-a[1],ey:c[1]-a[1],lo:Math.min(a[0],b[0],c[0]),hi:Math.max(a[0],b[0],c[0]),
    near:Math.min(a[2],b[2],c[2]),far:Math.max(a[2],b[2],c[2])}
})
const roadGrid=new Map()
for(const q of ramps){
  for(let i=Math.floor(q.lo/10);i<=Math.floor(q.hi/10);i++){
    for(let j=Math.floor(q.near/10);j<=Math.floor(q.far/10);j++){
      const k=i*100+j
      if(!roadGrid.has(k))roadGrid.set(k,[])
      roadGrid.get(k).push(q)
    }
  }
}
function roadY(x,z){
  const local=roadGrid.get(key(x,z))
  if(!local)return null
  let y=null
  for(const q of local){
    if(x<q.lo||x>q.hi||z<q.near||z>q.far)continue
    const dx=x-q.x,dz=z-q.z,u=q.u*dx+q.v*dz,v=q.s*dx+q.t*dz
    if(u< -1e-7||v< -1e-7||u+v>1.0000001)continue
    const h=q.y+q.dy*u+q.ey*v
    if(y===null||h>y)y=h
  }
  return y
}
export function deckY(x,z){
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
  [-24.65,-21.86,100.32,126.91],[-41.43,-40.26,54.93,83.53],[-14.54,-12.47,127.19,127.62]
]
// A* needs more clearance than a point at the outside of a bend.
export function hugsEdge(x,z,r){
  if(z>=-40.9)return false
  return roadY(x+r,z)===null||roadY(x-r,z)===null||
         roadY(x,z+r)===null||roadY(x,z-r)===null
}
export function hitsWall(x,z,margin){
  if(x> -11&&z<82)return false
  if(x< -46.35+margin&&x> -88-margin&&z<21.07+margin&&z> -42-margin)return true
  if(x> -40.5-margin&&x<44.5+margin&&z>55.13-margin&&z<84+margin)return true
  for(const b of edges){
    const pad=.33+margin
    if(x<b.minX-pad||x>b.maxX+pad||z<b.minZ-pad||z>b.maxZ+pad)continue
    if(inside(x,z,b.pts,pad))return true
  }
  for(const [l,r,a,b] of portals)if(x>=l-margin&&x<=r+margin&&z>=a-margin&&z<=b+margin)return true
  return false
}
export function onDeck(x,z){return (x< -39.5||z>41.8||z< -37)&&!(z>41.5&&z<55.19&&Math.abs(x-.38)<4.08)&&deckY(x,z)!==null}
export const extraTrees=[
  [-42,25.6,6.9,1],[-55.3,24.3,8],[-80.53,27.52,6.9,1],[-89,27.1,8.2],[-101.4,27.4,6.4],
  [-112,37.4,4.1,1],[-117.2,30,5,1],
  ...Array.from({length:9},(_,i)=>[-54.9,49.5+i*5.57,6.48+1.1*Math.cos(i*2),1]),
  [-43.5,49.2,7.2,1],
  [-34,88,6.8],[-24,95,6.4,1],[-19,87,5.9,1],[-11,96,7.2],[3,95.8,8.1],[17,96,7.2],[32,85.8,7.9],
  [-27.2,105,6.6,1],[-27.1,110,9.2],[-27.4,114.3,7.8],[-27.6,117.2,6.5,1],
  [-38.1,142.8,8.7],[-25,151,7.9,1],[-37,152.4,8.6]
]
export const extraLamps=[[-51.6,27.2],[-79,27.3],[-98,27.3],[-118.5,37.3],[-55.3,63.7],[-55.7,85.3],[-32,95.6],[-50.8,115.2],[-46.5,126.6],[-26.6,147.8],[-31,149.7]]
export function deckPlace(x,z){
  if(z< -40.9){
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
  if(x< -39.5&&z>=25&&z<106.7)return '중앙도서관'
  if(x< -39.5&&z>=41.5)return '상록원 가는 길'
  return null
}
