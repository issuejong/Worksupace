import {deckY,surfaceY,deckPlace,hugsEdge,hitsWall,hitsSolid,obstacles,parkedCars,extraTrees,extraLamps} from './paths.js'

export const stops=[
  {title:'팔정도',x:-6.6,z:-8.2,yaw:.18,pitch:.05},
  {title:'명진관',x:0,z:33.4,yaw:0,pitch:-.13},
  {title:'본관',x:-35.4,z:-2,yaw:-1.57,pitch:-.068},
  {title:'코끼리상',x:0,z:-7.4,yaw:Math.PI,pitch:.06},
  {title:'건학 120주년 축시비',x:-13.7,z:1.2,yaw:-.66,pitch:.09},
  {title:'중앙도서관',x:-47.6,z:37.3,yaw:-1.482,pitch:-.146},
  {title:'신공학관',x:-109.2,z:33.75,yaw:-1.488,pitch:-.014},
  {title:'상록원',x:-31.9,z:130.83,yaw:1.745,pitch:-.165},
  {title:'과학관',x:-14,z:89.9,yaw:.74,pitch:-.13},
  {title:'도서관 계단',x:-54.58,z:109.1,yaw:-Math.PI/2,pitch:.265},
  {title:'정보문화관 P동',x:-181.8,z:-130.4,yaw:-.66,pitch:-.137},
  {title:'정보문화관 Q동',x:-199.25,z:-100.5,yaw:-2.04,pitch:-.047},
  {title:'학생회관',x:-184.9,z:-137.7,yaw:-1.435,pitch:-.217}
]
export const flowerpots=[[-197.71,-130.72],[-197.91,-133.3],[-196.77,-142.9],[-196.7,-145.51]]
const circles=flowerpots.map(([x,z])=>[x,z,.41])
export const treesOnSite=[...extraTrees],lamps=[...extraLamps]
for(const [x,z,h] of treesOnSite)circles.push([x,z,h*.032])
for(const [x,z] of lamps)circles.push([x,z,.18])
for(const [x,z] of [[-120,30.6],[-120,37.8],[-28.1,136.3],[-28.1,138.44]])circles.push([x,z,.65])
obstacles.push([-92.64,-90.16,27.06,27.7],[-86.84,-84.36,27.06,27.7],
  [-32.54,-30.06,151.7,152.32],[7.77,10.23,95.4,96.04],
  // Porch columns of the main hall, then the plinth and canopy of the law building.
  [-45,-43,5.68,6.68],[-45,-43,-7.5,-6.48],[46.1,48.4,-37.1,30],[42.9,46.2,-9.8,2.6])
export const clamp=(v,a,b)=>Math.max(a,Math.min(b,v))
export function ground(x,z){
  if(x<-42.04&&x>-46.6&&Math.abs(z+.4)<6.95)return Math.min(.6,.15*(Math.floor((-42.04-x)/.38)+1))
  return deckY(x,z)??0
}
export function blocked(x,z,margin=.29){
  if(deckY(x,z)===null||hugsEdge(x,z,margin)||hitsWall(x,z,margin)||hitsSolid(x,z,margin))return true
  for(const [l,r,a,b] of obstacles)if(x>l-margin&&x<r+margin&&z>a-margin&&z<b+margin)return true
  for(const [cx,cz,r] of circles)if((cx-x)**2+(cz-z)**2<(margin+r)**2)return true
  return false
}
export function advance(p,dx,dz){
  // Swept substeps keep the same collision result on slower phones.
  const steps=Math.ceil(Math.hypot(dx,dz)/.09)
  const free=(x,z)=>!blocked(x,z)&&Math.abs(ground(x,z)-ground(p.x,p.z))<.32
  for(let i=0;i<steps;i++){
    const x=p.x+dx/steps,z=p.z+dz/steps
    // Straight ahead first. Only an obstacle splits the step so that it slides along.
    if(free(x,z)){p.x=x;p.z=z;continue}
    if(free(x,p.z))p.x=x
    if(free(p.x,z))p.z=z
  }
}
export function place(x,z){
  const south=deckPlace(x,z)
  if(south)return south
  if(z>37||(z>30&&Math.abs(x)<10))return '명진관'
  if(x< -32.5)return '본관'
  if(x>34)return '법학관 앞'
  if(Math.hypot(x+16.4,z-4.6)<5.2)return '건학 120주년 축시비'
  if(Math.hypot(x,z+18.3)<12)return '코끼리상'
  return '팔정도'
}
// Offset along camera right in proportion to the boom length. Use the
// same ray for obstruction tests and rendering, including portrait screens.
export function shoulderRatio(aspect){
  return Math.min(.164,.255*aspect)
}
export function cameraRoom(p,fx,fz,d,pitch,side=0){
  for(let t=.12;t<d;t+=.12){
    const x=p.x-(fx+fz*side)*t,z=p.z-(fz-fx*side)*t,y=p.y+1.29+t*Math.tan(pitch)
    if(parkedCars.some(([l,r,a,b])=>x>l&&x<r&&z>a&&z<b))return Math.max(.12,t-.12)
    if(z< -90&&obstacles.some(([l,r,a,b])=>x>l&&x<r&&z>a&&z<b))return Math.max(.12,t-.12)
    if(hitsWall(x,z,.14)||hitsSolid(x,z,.15,y-.12))return Math.max(.12,t-.12)
    if(x< -43.25&&x> -44.6&&Math.abs(Math.abs(z+.4)-6.6)<.59)return t
    const floor=surfaceY(x,z)
    if(floor!==null&&floor+.2>y)return Math.max(.12,t-.12)
    for(const [cx,cz,r] of circles)if(r<.49&&(x-cx)**2+(z-cz)**2<(r+.15)**2)return t
  }
  return d
}
