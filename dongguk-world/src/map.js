import {plan} from './paths.js'
import {stops,shortName} from './walk.js'

// Marker and the spot where its name is written, in campus metres. Same order as stops.
const spots=[
  [0,-1,56,-9],[0,62,38,66],[-66,-4,-92,-13],[0,-18.3,54,-27],[-16.4,4.6,-60,14],
  [-80,66,-118,72],[-140,40,-176,31],[-5,148,-34,160],[8,107,46,103],[-66,107,-112,113],
  [-178,-100,-134,-104],[-206,-108,-240,-96],[-213,-148,-240,-168],[70,-8,112,-2],[4,-56,34,-70],
  [-108,-112,-104,-128],[-150,-42,-190,-34],[-98,-206,-98,-222],[-44,-170,-14,-176],[-161,-229,-190,-226],
  [-55,-64,-82,-60],[108,57,132,50],[86,101,68,132],[160,8,158,-14],[248,38,268,54],
  [259,-60,296,-50],[95,175,95,186],[254,-143,286,-150],[301,98,300,114]
]
const scale=1.6,center={x:41,z:-3}
// On short screens object-fit can leave margins. Work in painted map pixels.
export function pickSpot(canvas,clientX,clientY){
  const r=canvas.getBoundingClientRect(),w=canvas.width,h=canvas.height
  const k=Math.min(r.width/w,r.height/h)
  if(!(k>0))return -1
  const x=(clientX-r.left-r.width/2)/k,y=(clientY-r.top-r.height/2)/k
  if(Math.abs(x)>w/2||Math.abs(y)>h/2)return -1
  const dx=a=>x-(center.x-a)*scale,dy=b=>y-(center.z-b)*scale
  let nearest=-1,dist=Infinity
  spots.forEach(([a,b,tx,ty],i)=>{
    const marker=Math.hypot(dx(a),dy(b))
    const text=Math.hypot(Math.max(0,Math.abs(dx(tx))-shortName(i).length*10),dy(ty))
    const hit=Math.min(marker,text)
    if(hit<=Math.max(22,12/k)&&hit<dist){nearest=i;dist=hit}
  })
  return nearest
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
  spots.forEach(([a,b,tx,ty],i)=>{
    if(mini){
      if(Math.hypot(a-p.x,b-p.z)>41||Math.hypot(a-p.x,b-p.z)<11||i===4)return
      c.font='600 20px system-ui'
      c.lineWidth=5;c.strokeStyle='#fff';c.strokeText(shortName(i),x(a),y(b))
      c.fillStyle='#384638';c.fillText(shortName(i),x(a),y(b))
      return
    }
    disk(a,b,12.5,'#2d567a','#fff')
    c.fillStyle='#fff';c.font='bold 15px system-ui';c.fillText(i+1,x(a),y(b)+.5)
    c.font='bold 18px system-ui';c.strokeStyle='#ffffffed';c.lineWidth=6
    c.strokeText(shortName(i),x(tx),y(ty));c.fillStyle='#263644';c.fillText(shortName(i),x(tx),y(ty))
  })
  c.save();c.translate(x(p.x),y(p.z));c.rotate(-p.yaw)
  const r=mini?100:58,light=c.createRadialGradient(0,0,5,0,0,r)
  light.addColorStop(0,'#007affaa');light.addColorStop(1,'#007aff00')
  c.beginPath();c.moveTo(0,0);c.arc(0,0,r,-2.2,-.94);c.closePath();c.fillStyle=light;c.fill()
  c.beginPath();c.moveTo(0,-21);c.lineTo(14,14);c.lineTo(0,9);c.lineTo(-14,14);c.closePath()
  c.strokeStyle='white';c.lineWidth=6;c.lineJoin='round';c.shadowBlur=5;c.shadowColor='#0006';c.stroke()
  c.fillStyle='#007aff';c.fill();c.restore()
}
