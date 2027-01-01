import {plan} from './paths.js'
import {stops,shortName} from './walk.js'

// Marker, then the name and where it is written, in campus metres. Same order as stops.
// Places without a name here share a crowded corner; their number leads to the list.
const spots=[
  [0,-1],[0,62,'명진관',0,79],[-66,-4,'본관',-66,-22],[0,-18.3],[-16.4,4.6],
  [-80,66,'중앙도서관',-86,84],[-140,40,'신공학관',-148,58],[-5,148,'상록원',-5,166],[8,107,'과학관',8,125],[-66,107],
  [-178,-100,'정보문화관',-196,-82],[-206,-108],[-213,-148,'학생회관',-210,-166],[70,-8,'법학관',74,-26],[4,-56,'다향관',6,-74],
  [-108,-112,'만해광장',-112,-130],[-150,-42,'원흥관',-160,-24],[-98,-206,'학림관',-98,-224],[-44,-170,'체육관',-44,-152],[-152,-237,'후문',-180,-237],
  [-55,-64],[108,57,'정각원',112,39],[86,101],[160,8,'혜화관',160,-10],[248,38,'경영관',250,56],
  [259,-60,'문화관',262,-42],[95,175,'대운동장',95,193],[234,-106,'혜화문',254,-125],[301,98,'정문',304,116]
]
const scale=1.52,center={x:52,z:-10}
// On short screens object-fit can leave margins. Work in painted map pixels.
export function pickSpot(canvas,clientX,clientY){
  const r=canvas.getBoundingClientRect(),w=canvas.width,h=canvas.height
  const k=Math.min(r.width/w,r.height/h)
  if(!(k>0))return -1
  const x=(clientX-r.left-r.width/2)/k,y=(clientY-r.top-r.height/2)/k
  if(Math.abs(x)>w/2||Math.abs(y)>h/2)return -1
  const dx=a=>x-(center.x-a)*scale,dy=b=>y-(center.z-b)*scale
  let nearest=-1,dist=Infinity
  spots.forEach(([a,b,name,tx,ty],i)=>{
    const marker=Math.hypot(dx(a),dy(b))
    const text=name?Math.hypot(Math.max(0,Math.abs(dx(tx))-name.length*11),dy(ty)):Infinity
    const hit=Math.min(marker,text)
    if(hit<=Math.max(22,12/k)&&hit<dist){nearest=i;dist=hit}
  })
  return nearest
}
// Name of the nearest large place under a flying visitor.
export function below(x,z){
  let best=70,name='캠퍼스 상공'
  spots.forEach(([a,b,written],i)=>{const d=Math.hypot(a-x,b-z);if(d<best&&(written||!i)){best=d;name=stops[i].title}})
  return name
}
const fills={building:'#bec8d1',road:'#ebe9e4',grass:'#99c37b',plaza:'#fffdf8',garden:'#7fa36c',pitch:'#8fcf9a'}
export function paint(canvas,p,mini=false,line=[]){
  const c=canvas.getContext('2d')
  const w=canvas.width,h=canvas.height
  const k=mini?3.45:scale,cx=w/2+(mini?p.x:center.x)*k,cy=h/2+(mini?p.z:center.z)*k
  const x=v=>cx-v*k,y=v=>cy-v*k,reach=Math.hypot(w,h)/2/k
  function disk(a,b,r,fill,border){
    c.beginPath();c.arc(x(a),y(b),r,0,Math.PI*2)
    c.fillStyle=fill;c.fill()
    if(border){c.lineWidth=mini?2:3;c.strokeStyle=border;c.stroke()}
  }
  c.fillStyle='#d5e6c9';c.fillRect(0,0,w,h)
  for(const {pts,kind} of plan){
    if(!fills[kind]||(mini&&!pts.some(([a,b])=>Math.abs(a-p.x)<reach+90&&Math.abs(b-p.z)<reach+90)))continue
    c.beginPath()
    for(const [a,b] of pts)c.lineTo(x(a),y(b))
    c.closePath();c.fillStyle=fills[kind];c.fill()
    // A hairline in the fill colour closes the seams between neighbours.
    c.lineWidth=kind==='building'?1.6:1;c.strokeStyle=kind==='building'?'#a3adb8':fills[kind];c.stroke()
  }
  if(line.length){
    c.beginPath();c.moveTo(x(p.x),y(p.z));c.lineJoin='round';c.lineCap='round'
    for(const a of line)c.lineTo(x(a.x),y(a.z))
    c.strokeStyle='#fff';c.lineWidth=mini?14:15;c.stroke()
    c.strokeStyle='#007aff';c.lineWidth=mini?8:8;c.stroke()
    disk(line.at(-1).x,line.at(-1).z,mini?8:9,'#06c','#fff')
  }
  c.textBaseline='middle';c.textAlign='center';c.lineJoin='round'
  spots.forEach(([a,b,name,tx,ty],i)=>{
    if(mini){
      if(Math.hypot(a-p.x,b-p.z)>41||Math.hypot(a-p.x,b-p.z)<11||i===4)return
      c.font='600 20px system-ui'
      c.lineWidth=5;c.strokeStyle='#fff';c.strokeText(shortName(i),x(a),y(b))
      c.fillStyle='#384638';c.fillText(shortName(i),x(a),y(b))
      return
    }
    disk(a,b,12.5,'#2d567a','#fff')
    c.fillStyle='#fff';c.font='bold 15px system-ui';c.fillText(i+1,x(a),y(b)+.5)
    if(!name)return
    c.font='600 22px system-ui';c.strokeStyle='#ffffffed';c.lineWidth=6
    c.strokeText(name,x(tx),y(ty));c.fillStyle='#1d1d1f';c.fillText(name,x(tx),y(ty))
  })
  c.save();c.translate(x(p.x),y(p.z));c.rotate(-p.yaw)
  const r=mini?100:58,light=c.createRadialGradient(0,0,5,0,0,r)
  light.addColorStop(0,'#007affaa');light.addColorStop(1,'#007aff00')
  c.beginPath();c.moveTo(0,0);c.arc(0,0,r,-2.2,-.94);c.closePath();c.fillStyle=light;c.fill()
  c.beginPath();c.moveTo(0,-21);c.lineTo(14,14);c.lineTo(0,9);c.lineTo(-14,14);c.closePath()
  c.strokeStyle='white';c.lineWidth=6;c.lineJoin='round';c.shadowBlur=5;c.shadowColor='#0006';c.stroke()
  c.fillStyle='#007aff';c.fill();c.restore()
}
