import survey from './survey.json' with {type:'json'}
import {outlines,decks,roads} from './paths.js'
import {stops} from './walk.js'

const spots=[
  [0,5,3,43,4],[1,.4,53,38,53],[2,-50,0,-83,0],[3,-2,-20,45,-24],[4,-25,-10,-59,-27],
  [5,-64,49,-84,67],[6,-123,33,-134,52],[7,-20,140,-51,150],
  [8,-8,98,32,103],[9,-65,108,-117,120],
  [10,-174,-107,-123,-116],[11,-201,-95,-258,-87],[12,-202,-142,-252,-146]
]
const atlasScale=2.1,atlasCenter={x:-95,z:3}
// On short screens object-fit can leave margins. Work in painted map pixels.
export function pickSpot(canvas,clientX,clientY){
  const r=canvas.getBoundingClientRect(),w=canvas.width,h=canvas.height
  const scale=Math.min(r.width/w,r.height/h)
  if(!(scale>0))return -1
  const x=(clientX-r.left-r.width/2)/scale,y=(clientY-r.top-r.height/2)/scale
  if(Math.abs(x)>w/2||Math.abs(y)>h/2)return -1
  const dx=a=>x-(atlasCenter.x-a)*atlasScale,dy=b=>y-(atlasCenter.z-b)*atlasScale
  let nearest=-1,dist=Infinity
  for(const [i,a,b,tx,ty] of spots){
    const marker=Math.hypot(dx(a),dy(b))
    const text=Math.hypot(Math.max(0,Math.abs(dx(tx))-short(i).length*14),dy(ty))
    const hit=Math.min(marker,text)
    if(hit<=Math.max(32,12/scale)&&hit<dist){nearest=i;dist=hit}
  }
  return nearest
}
const short=i=>i===4?'축시비':stops[i].title
export function paint(canvas,p,mini=false,line=[]){
  const c=canvas.getContext('2d')
  const w=canvas.width,h=canvas.height
  const k=mini?3.45:atlasScale,cx=w/2+(mini?p.x:atlasCenter.x)*k,cy=h/2+(mini?p.z:atlasCenter.z)*k
  const x=v=>cx-v*k,y=v=>cy-v*k
  function disk(a,b,r,fill,border){
    c.beginPath();c.arc(x(a),y(b),r,0,Math.PI*2)
    c.fillStyle=fill;c.fill()
    if(border){c.lineWidth=mini?2:4;c.strokeStyle=border;c.stroke()}
  }
  function box(l,r,a,b,col){
    c.fillStyle=col;c.fillRect(x(r),y(b),(r-l)*k+.5,(b-a)*k+.5)
  }
  c.fillStyle='#d5e6c9';c.fillRect(0,0,w,h)
  box(-46.4,39,-41,41.55,'#f5f4ef')
  box(-4,4.9,41,55,'#f5f4ef')
  box(-33.8,33.8,-36.5,36.5,'#e6e6e4')
  for(const [l,r,a,b,,,axis,steps,m] of decks){
    box(l,r,a,b,m==='asphalt'?'#eceae4':'#fdfbf7')
    if(steps){
      c.strokeStyle='#cfcecb';c.lineWidth=1.1
      for(let i=0;i<8;i++){
        c.beginPath()
        if(!axis){
          c.moveTo(x(l),y(a+(b-a)*i/8));c.lineTo(x(r),y(a+(b-a)*i/8))
        }else{
          c.moveTo(x(l+(r-l)*i/8),y(b));c.lineTo(x(l+(r-l)*i/8),y(a))
        }
        c.stroke()
      }
    }
  }
  for(const slab of roads){
    c.beginPath()
    for(const [a,,b] of slab)c.lineTo(x(a),y(b))
    c.closePath();c.fillStyle='#fffdf8';c.fill();c.strokeStyle='#fffdf8';c.lineWidth=1;c.stroke()
  }
  for(const {pts,kind} of [...survey,...outlines]){
    const fill={building:'#bec8d1',pitch:'#e6d5ae',sports_hall:'#bec8d1',grass:'#99c37b',plaza:'#fffdf8'}[kind]
    if(!fill)continue
    c.beginPath()
    for(const [a,b] of pts)c.lineTo(x(a),y(b))
    c.closePath();c.fillStyle=fill;c.fill();c.lineWidth=1.7;c.strokeStyle=kind==='building'?'#a3adb8':'#ffffffcc';c.stroke()
  }
  for(let [a,b,r] of [[-2,15.6,5.4],[-2,-16,6.55],[-25,-7.6,1.28]])disk(a,b,r*k,'#9bb191','#ffffff')
  if(line.length){
    c.beginPath();c.moveTo(x(p.x),y(p.z));c.lineJoin='round';c.lineCap='round'
    for(const a of line)c.lineTo(x(a.x),y(a.z))
    c.strokeStyle='#fff';c.lineWidth=mini?14:19;c.stroke()
    c.strokeStyle='#007aff';c.lineWidth=mini?8:11;c.stroke()
    disk(line.at(-1).x,line.at(-1).z,mini?8:11,'#06c','#fff')
  }
  for(const [i,a,b,tx,ty] of spots){
    if(mini){
      if(Math.hypot(a-p.x,b-p.z)>41||Math.hypot(a-p.x,b-p.z)<11||i===4)continue
      c.textBaseline='middle';c.textAlign='center';c.font='600 20px system-ui'
      c.lineWidth=5;c.strokeStyle='#fff';c.strokeText(short(i),x(a),y(b))
      c.fillStyle='#384638';c.fillText(short(i),x(a),y(b))
      continue
    }
    disk(a,b,17,'#2d567a','#fff')
    c.textBaseline='middle';c.textAlign='center';c.fillStyle='#fff';c.font='bold 21px system-ui';c.fillText(i+1,x(a),y(b))
    c.font='bold 27px system-ui';c.strokeStyle='#ffffffed';c.lineWidth=8;c.lineJoin='round'
    c.strokeText(short(i),x(tx),y(ty));c.fillStyle='#263644';c.fillText(short(i),x(tx),y(ty))
  }
  c.save();c.translate(x(p.x),y(p.z));c.rotate(-p.yaw)
  const r=mini?100:70,light=c.createRadialGradient(0,0,5,0,0,r)
  light.addColorStop(0,'#007affaa');light.addColorStop(1,'#007aff00')
  c.beginPath();c.moveTo(0,0);c.arc(0,0,r,-2.2,-.94);c.closePath();c.fillStyle=light;c.fill()
  c.beginPath();c.moveTo(0,-21);c.lineTo(14,14);c.lineTo(0,9);c.lineTo(-14,14);c.closePath()
  c.strokeStyle='white';c.lineWidth=6;c.lineJoin='round';c.shadowBlur=5;c.shadowColor='#0006';c.stroke()
  c.fillStyle='#007aff';c.fill();c.restore()
}
