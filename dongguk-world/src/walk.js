import survey from './survey.json' with {type:'json'}

import {inside,deckY,onDeck,deckPlace,hugsEdge,hitsWall,obstacles,parkedCars,extraTrees,extraLamps} from './paths.js'

export const stops=[
  {title:'팔정도',x:-13.76,z:-12.44,yaw:.20727,pitch:.058},
  {title:'명진관',x:.38,z:30.5,yaw:0,pitch:-.102},
  {title:'본관',x:-27,z:.1,yaw:-1.60,pitch:-.068},
  {title:'코끼리상',x:-2,z:-5,yaw:Math.PI,pitch:.165},
  {title:'건학 120주년 축시비',x:-20.6,z:-6,yaw:-1.82,pitch:.159},
  {title:'중앙도서관',x:-40.2,z:37.3,yaw:-1.482,pitch:-.146},
  {title:'신공학관',x:-109.2,z:33.75,yaw:-1.488,pitch:-.014},
  {title:'상록원',x:-31.9,z:130.83,yaw:1.745,pitch:-.165},
  {title:'과학관',x:-14,z:89.9,yaw:.74,pitch:-.13},
  {title:'도서관 계단',x:-54.58,z:109.1,yaw:-Math.PI/2,pitch:.265},
  {title:'정보문화관 P동',x:-181.8,z:-130.4,yaw:-.66,pitch:-.137},
  {title:'정보문화관 Q동',x:-199.25,z:-100.5,yaw:-2.04,pitch:-.047},
  {title:'학생회관',x:-184.9,z:-137.7,yaw:-1.435,pitch:-.217}
]
export const flowerpots=[[-197.71,-130.72],[-197.91,-133.3],[-196.77,-142.9],[-196.7,-145.51]]
export const shrubs=[[-17,12,1.15],[-24,18,1.8],[21,20,1.3],[24,22,.88],[15,-17,1.07],[19,-12,.9],[-12,-28,.94],[-23,-21,1.22]]
const circles=[[-2,15.6,5.13],[-2,-16,3.88],[-25,-7.6,1.15],...shrubs,...flowerpots.map(([x,z])=>[x,z,.41])]
export const treesOnSite=[[-20,22,9,1],[17,22,10,1],[-12.2,28.5,4.1,1],[11,29,3.84,1],[-22,28,8,1],[22,28,7,1],[-25,11,10],[23,10,12],[-26,-17,12],[24,-18,11],[-10,-24,8,1],[12,-26,7,1],[-22,-24,6,1],[-16,-6,3.42,1],[17,-7,7,1],[-16.8,5.7,10.45],[15.7,5.6,11.8],[-31,48,9,1],[28,48,7,1],[-9,48,8.1,1],[10,49,6.8,1],[-19,50,8.4,1],[19,48,8.1,1]]
export const lamps=[[-30,22],[30,22],[-30,-19],[30,-19],[-8,40],[8,40],[-41,12],[-41,-14],[14,1.7],[-17,2.1]]
export const benchX=[-23,-19,18,22],benchZ=[-1.3,1.95]
export const lampZ=[6,13,21,30,-9,-23]
treesOnSite.push(...extraTrees)
lamps.push(...extraLamps)
for(const [x,z,h] of treesOnSite)circles.push([x,z,h*.032])
for(const [x,z] of lamps)circles.push([x,z,.18])
for(const x of benchX)for(const z of benchZ)circles.push([x,z,.53],[x-.83,z,.38],[x+.83,z,.38])
for(const d of [-1,1]){
  for(const z of lampZ)circles.push([d*10.47-1.48,z,.1])
  circles.push([d*22-1,13,.35])
}
for(const [x,z] of [[-120,30.6],[-120,37.8],[-28.1,136.3],[-28.1,138.44]])circles.push([x,z,.65])
obstacles.push([-92.64,-90.16,27.06,27.7],[-86.84,-84.36,27.06,27.7],
  [-32.54,-30.06,151.7,152.32],[7.77,10.23,95.4,96.04])
const eastParking=parkedCars.filter(([l])=>l>32)
const walls=[[-50,50,55.19,65],[-60,-46.35,-46,21],[-45,-43,5.68,6.68],[-45,-43,-7.5,-6.48],
  [-40.5,-4.14,41.99,58],[4.9,40.5,41.99,58]]
for(let i of [-1,1])walls.push([.38+i*4.4-.16,.38+i*4.4+.16,41.55,51.2])
export const clamp=(v,a,b)=>Math.max(a,Math.min(b,v))
const lawns=survey.filter(a=>a.kind==='grass').map(a=>a.pts)
export function ground(x,z){
  if(x< -39.5||z>41.8||z< -37){
    const y=deckY(x,z)
    if(y!==null&&!(z>41.5&&z<55.19&&Math.abs(x-.38)<4.08))return y
  }
  if(z>=41.5 && Math.abs(x-.38)<4.61) {
    if(z<44.72)return .16538*(1+Math.floor((z-41.5)/.46))
    if(z<46.42)return 2.15*7/13
    if(z<49.18)return Math.min(2.15,(8+Math.floor((z-46.42)/.46))*2.15/13)
    return 2.15
  }
  if(z>=42.2&&Math.abs(x)<39)return Math.min(1.74,.14+(z-42.2)*1.6/5.1)
  if(x<-42.04 && Math.abs(z+.4)<6.95)return Math.min(.6,.15*(Math.floor((-42.04-x)/.38)+1))
  const r=Math.hypot(x+2,z-15.6)
  if(r<5.56)return r<3.93?.58:r<4.69?.39:.19
  if(Math.hypot(x+2,z+16)<6.55)return .23
  return lawns.some(p=>inside(x,z,p))?.112:0
}
export function blocked(x,z,margin=.29){
  if(onDeck(x,z)){
    if(hugsEdge(x,z,margin)||hitsWall(x,z,margin))return true
    for(const [l,r,a,b] of obstacles)if(x>l-margin&&x<r+margin&&z>a-margin&&z<b+margin)return true
    if(x< -39.55&&z>41.8&&x> -40.9&&z<55.19)return true
    if(z>=41.82&&z<=42.01&&x> -40.9)return true
  }else{
    if(x>38.95-margin||x< -46.25+margin||z< -40.93+margin||z>54.98-margin)return true
    if(x< -39.5&&(z>20.75||z< -40.9))return true
    if(z>41.8&&Math.abs(x-.38)>4.08)return true
    if(x>32)for(const [l,r,a,b] of eastParking)if(x>l-margin&&x<r+margin&&z>a-margin&&z<b+margin)return true
    for(const [l,r,a,b] of walls)if(x>l-margin&&x<r+margin&&z>a-margin&&z<b+margin)return true
  }
  for (const [cx,cz,r] of circles)if((cx-x)**2+(cz-z)**2<(margin+r)**2)return true
  return false
}
export function advance(p,dx,dz){
  // Swept substeps keep the same collision result on slower phones.
  const steps=Math.ceil(Math.hypot(dx,dz)/.09)
  for(let i=0;i<steps;i++){
    const x=p.x+dx/steps,z=p.z+dz/steps
    if(!blocked(x,p.z)&&Math.abs(ground(x,p.z)-ground(p.x,p.z))<.32)p.x=x
    if(!blocked(p.x,z)&&Math.abs(ground(p.x,z)-ground(p.x,p.z))<.32)p.z=z
  }
}
export function place(x,z){
  const south=deckPlace(x,z)
  if(south)return south
  if((z>30&&Math.abs(x)<10)||z>35)return '명진관'
  if(x< -26.5&&Math.abs(z)<6)return '본관'
  if(Math.hypot(x+25,z+7.6)<5.2)return '건학 120주년 축시비'
  if(Math.hypot(x+2,z+16)<11.5)return '코끼리상'
  return '팔정도'
}
// Offset along camera right in proportion to the boom length. Use the
// same ray for obstruction tests and rendering, including portrait screens.
export function shoulderRatio(aspect){
  return Math.min(.164,.255*aspect)
}
export function cameraRoom(p,fx,fz,d,pitch,side=0){
  for(let t=.12;t<d;t+=.12){
    const x=p.x-(fx+fz*side)*t,z=p.z-(fz-fx*side)*t
    if((x>32||z< -41||z>90)&&parkedCars.some(([l,r,a,b])=>x>l&&x<r&&z>a&&z<b))return Math.max(.12,t-.12)
    if(z< -90&&obstacles.some(([l,r,a,b])=>x>l&&x<r&&z>a&&z<b))return Math.max(.12,t-.12)
    if(hitsWall(x,z,.14)||z>=54.81&&z<84.1&&x> -40.6&&x<44.7)return Math.max(.12,t-.12)
    if(x< -43.25&&x> -44.6&&Math.abs(Math.abs(z+.4)-6.6)<.59)return t
    if(Math.hypot(x+25,z+7.6)<1.23)return t
    if(Math.hypot(x+2,z-15.6)<3.36||Math.hypot(x+2,z+16)<3.27)return t
    if((deckY(x,z)!==null||p.y>-.75)&&ground(x,z)+.2>p.y+1.29+t*Math.tan(pitch))return Math.max(.12,t-.12)
    for(const [cx,cz,r] of circles)if(r<.49&&(x-cx)**2+(z-cz)**2<(r+.15)**2)return t
  }
  return d
}
