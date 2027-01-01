import {deckY,surfaceY,hugsEdge,hitsSolid,inside} from './paths.js'

// slug: address after #, short: name on the map, at: marker, label: where its name is written.
export const stops=[
  {title:'팔정도',slug:'plaza',x:-6.6,z:-8.2,yaw:.18,pitch:.05},
  {title:'명진관',slug:'myeongjin',x:0,z:33.4,yaw:0,pitch:-.13},
  {title:'본관',slug:'main',x:-34.8,z:3.5,yaw:-1.5,pitch:-.07},
  {title:'코끼리상',slug:'elephants',x:0,z:-7.4,yaw:Math.PI,pitch:.06},
  {title:'건학 120주년 축시비',short:'축시비',slug:'monument',x:-13.7,z:1.2,yaw:-.66,pitch:.09},
  {title:'중앙도서관',slug:'library',x:-48.6,z:29.6,yaw:-.84,pitch:-.12},
  {title:'신공학관',slug:'engineering',x:-109.2,z:28.6,yaw:-1.53,pitch:-.04},
  {title:'상록원',slug:'sangnokwon',x:-30.4,z:129.4,yaw:1.2,pitch:-.12},
  {title:'과학관',slug:'science',x:-24,z:92.2,yaw:1.12,pitch:-.2},
  {title:'도서관 계단',slug:'steps',x:-53,z:106.9,yaw:-Math.PI/2,pitch:.265},
  {title:'정보문화관 P동',slug:'info-p',x:-181.6,z:-138.4,yaw:-.5,pitch:-.12},
  {title:'정보문화관 Q동',slug:'info-q',x:-192.6,z:-99.6,yaw:-2.55,pitch:-.05},
  {title:'학생회관',slug:'student-center',x:-181.5,z:-150.6,yaw:-1.5,pitch:-.2},
  {title:'법학관·만해관',slug:'law',x:43.6,z:-3,yaw:1.57,pitch:-.17},
  {title:'다향관',slug:'dahyang',x:-24.6,z:-42.6,yaw:2.9,pitch:-.08},
  {title:'만해광장',slug:'manhae-square',x:-96.5,z:-105,yaw:-1.3,pitch:.02},
  {title:'원흥관',slug:'wonheung',x:-110.4,z:-34,yaw:-.25,pitch:.08},
  {title:'학림관',slug:'haklim',x:-97.5,z:-188.4,yaw:Math.PI,pitch:-.16},
  {title:'체육관',slug:'gym',x:-68.4,z:-188.6,yaw:1.2,pitch:-.08},
  {title:'후문',slug:'back-gate',x:-152,z:-236.7,yaw:Math.PI,pitch:.1},
  {title:'만해동산',slug:'manhae-hill',x:-46.6,z:-53.6,yaw:-2.5,pitch:.02},
  {title:'정각원',slug:'temple',x:112.3,z:89.4,yaw:-3.05,pitch:-.2},
  {title:'동국백년비',slug:'century',x:91.8,z:109.2,yaw:-2.21,pitch:-.14},
  {title:'혜화관',slug:'hyehwa',x:185.6,z:16,yaw:-1.57,pitch:-.14},
  {title:'사회과학관·경영관',slug:'social',x:205.5,z:44,yaw:1.8,pitch:-.12},
  {title:'문화관·학술관',slug:'culture',x:257,z:-113,yaw:0,pitch:-.14},
  {title:'대운동장',slug:'stadium',x:58,z:139,yaw:.86,pitch:.02},
  {title:'혜화문',slug:'gate',x:246.6,z:-118.4,yaw:-.47,pitch:-.06},
  {title:'정문',slug:'main-gate',x:304,z:98.6,yaw:-1.06,pitch:-.03}
]
export const shortName=i=>stops[i].short??stops[i].title
export const clamp=(v,a,b)=>Math.max(a,Math.min(b,v))
export const ground=(x,z)=>deckY(x,z)??0
export function blocked(x,z,margin=.29){
  return deckY(x,z)===null||hugsEdge(x,z,margin)||hitsSolid(x,z,margin)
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
// Name of the spot under the feet. The first area that holds it wins.
const box=(a,b,c,d)=>[[a,c],[b,c],[b,d],[a,d]]
const areas=[
  ['후문',box(-174,-142,-260,-218)],['후문 앞길',box(-202,-112,-276,-246)],['후문 가는 길',box(-199,-174,-219,-163.5)],
  ['학림관 뒤편',box(-142,-70,-240,-209)],['반야관 앞길',box(-26,10,-247,-183)],
  ['헐떡고개',[[-69,-145.4],[-60.6,-145.4],[-57,-118],[-57.4,-92.4],[-63.6,-92.4],[-62.6,-110],[-67,-134]]],
  ['정보문화관 쪽문',box(-214,-189.7,-91.8,-68)],['원흥별관 쪽문',box(-172,-149.6,-30,-16)],
  ['구름다리',box(113.6,140,21,29)],['만해관 뒤뜰',box(87,113.6,16.6,30.4)],
  ['정보문화관 P동',[[-189,-141.6],[-176,-141.6],[-168,-126],[-155,-104],[-152,-66],[-180,-66],[-184,-76],[-160,-78],[-166,-118],[-189,-131]]],
  ['학생회관',box(-198,-168,-170,-130)],['정보문화관 Q동',[[-205,-122],[-196,-122],[-177,-72],[-186,-72]]],
  ['학림관',box(-180,-71,-206,-170)],['체육관',box(-71,-3,-206,-110)],
  ['동우탑',box(-151,-142.6,-150,-141.6)],['동우탑 가는 길',[[-156.5,-110],[-153,-108.6],[-147.6,-114],[-147.8,-128],[-149,-141.6],[-152.6,-141.6],[-153.4,-128],[-151.8,-117]]],
  ['만해광장',[[-149,-129],[-141.5,-139],[-124,-144],[-104,-135],[-90,-114],[-77,-91],[-86,-85.5],[-96,-79],[-131,-103]]],
  ['원흥관',box(-124,-101.6,-55,-27)],['원흥관',box(-158,-128,-74,-54)],['원흥별관',box(-160,-128,-26,14.6)],
  ['108계단',box(-210,-100.5,13.6,27)],['만해동산',[[-42,-49.4],[-51.4,-50.6],[-54,-57],[-63,-61.4],[-65,-74],[-60,-76.6],[-51.6,-66],[-42.8,-53]]],
  ['본관 뒤편',box(-104,-46.7,-53,25)],['만해광장 가는 길',box(-130,-27,-100,-41.2)],['정보문화관 가는 길',box(-180,-108,-140,-55)],
  ['명진관 동쪽 길',box(45.5,50,49,110)],['명진관 뒤뜰',box(-31.4,31.4,69.3,90)],['과학관 옆길',box(-31.8,-27.4,97.4,121)],
  ['도서관 옆길',[[-58.9,46.4],[-51.3,46.4],[-51.3,97.4],[-53.2,97.4],[-53.2,100.4],[-69.8,100.4],[-69.8,97.4],[-58.9,97.4]]],
  ['신공학관',box(-123,-78,17,34)],['중앙도서관',box(-79,-45.4,18,106)],['도서관 계단',box(-80,-52.4,104,110)],
  ['상록원',box(-49,30,118,320)],['과학관',box(-42,47,84.4,118)],['상록원 가는 길',box(-54,-30,84,150)],
  ['다향관',box(-31,33,-45.4,-41.3)],['법학관 뒤편',box(72,124,-47,26)],['법학관·만해관',box(33,72,-52,42)],
  ['정각원',[[86,24],[123,24],[123,68],[118,97],[102,97],[100.4,84],[86,80]]],
  ['동국백년비',box(79,107,98,111.3)],['대운동장',box(36,167,122,214)],['혜화문',[[236,-160],[278,-160],[278,-134],[257,-131],[243,-97],[222,-97],[222,-113],[234,-131]]],
  ['문화관·학술관',box(237,290,-137,20)],['혜화문 가는 길',box(186,240,-126,-46)],
  ['사회과학관·경영관',[[201.4,24],[260,24],[260,78],[236,88],[201.4,88]]],['혜화관',box(130,216,-50,89)],
  ['정문',box(284,340,76,112)],['정문 가는 길',box(47,300,24,125)],
  ['명진관',box(-46.6,46.6,38,84.4)],['명진관',box(-10,10,30,40)],['본관',box(-47,-32.5,-41.3,38)]
].map(([title,pts])=>({title,pts}))
export function place(x,z){
  const area=areas.find(({pts})=>inside(x,z,pts))
  if(area)return area.title
  if(Math.hypot(x+16.4,z-4.6)<5.2)return '건학 120주년 축시비'
  if(Math.hypot(x,z+18.3)<12)return '코끼리상'
  const away=s=>Math.hypot(s.x-x,s.z-z)
  return Math.hypot(x,z)<60?'팔정도':stops.reduce((a,b)=>away(b)<away(a)?b:a).title
}
// Offset along camera right in proportion to the boom length. Use the
// same ray for obstruction tests and rendering, including portrait screens.
export function shoulderRatio(aspect){
  return Math.min(.164,.255*aspect)
}
export function cameraRoom(p,fx,fz,d,pitch,side=0){
  for(let t=.12;t<d;t+=.12){
    const x=p.x-(fx+fz*side)*t,z=p.z-(fz-fx*side)*t,y=p.y+1.29+t*Math.tan(pitch)
    if(hitsSolid(x,z,.15,y-.12))return Math.max(.12,t-.12)
    const floor=surfaceY(x,z)
    if(floor!==null&&floor+.2>y)return Math.max(.12,t-.12)
  }
  return d
}
