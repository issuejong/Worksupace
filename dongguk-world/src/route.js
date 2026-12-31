// Walkable cells are built from the same solids and elevations used by the player.
// A* is in campus metres. Rubber-band the result only across traversable segments.
import {blocked,ground} from './walk.js'

const step=.65,minX=-240,minZ=-258.3,cols=890,rows=750,N=cols*rows
function coords(n){return {x:minX+n%cols*step,z:minZ+Math.floor(n/cols)*step}}
const index=p=>Math.round((p.x-minX)/step)+Math.round((p.z-minZ)/step)*cols
export const distance=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z)
const terrain=new Int8Array(N),width=new Int8Array(N)
function open(i){
  if(i<0||i>=N)return false
  if(terrain[i]===0){
    const {x,z}=coords(i)
    terrain[i]=blocked(x,z,.38)?-1:1
    if(terrain[i]===1)width[i]=blocked(x,z,.85)?1:0
  }
  return terrain[i]>0
}
export function clearLine(a,b,margin=.33){
  const n=Math.ceil(distance(a,b)/.09)
  let old=ground(a.x,a.z)
  for(let i=1;i<=n;i++){
    const x=a.x+(b.x-a.x)*i/n,z=a.z+(b.z-a.z)*i/n
    const warm=i/n<.42 && i<12
    if(blocked(x,z,warm?.29:margin))return false
    const height=ground(x,z)
    if(Math.abs(height-old)>.318)return false
    old=height
  }
  return true
}
function nearest(p){
  const i=index(p)
  for(let r=0;r<6;r++){
    for(let x=-r;x<=r;x++)for(let z=-r;z<=r;z++){
      if(Math.abs(z)!==r&&Math.abs(x)!==r)continue
      const j=i+x+z*cols
      if(open(j)&&clearLine(p,coords(j),.29))return j
    }
  }
  return -1
}
const deltas=[1,-1,cols,-cols,cols+1,cols-1,1-cols,-1-cols],opposite=[1,0,3,2,7,6,5,4]
const edges=new Uint8Array(N),visited=new Uint8Array(N)
function links(i){
  if(!visited[i]){
    const a=coords(i)
    for(let k=0;k<8;k++){
      const j=i+deltas[k]
      if(open(j)&&clearLine(a,coords(j),.36))edges[i]|=1<<k
    }
    visited[i]=1
  }
  return edges[i]
}
class Queue{
  heap=[]
  add(i,f){
    const h=this.heap,e=[i,f]
    let j=h.length
    while(j>0){
      const p=(j-1)>>1
      if(h[p][1]<=f)break
      h[j]=h[p];j=p
    }
    h[j]=e
  }
  take(){
    const h=this.heap,first=h[0][0],tail=h.pop()
    if(h.length){
      let i=0
      while(i*2+1<h.length){
        let j=i*2+1
        if(j+1<h.length&&h[j+1][1]<h[j][1])j++
        if(h[j][1]>=tail[1])break
        h[i]=h[j];i=j
      }
      h[i]=tail
    }
    return first
  }
}
export function serializeGraph(){
  // Neighbours share one check, which halves the work of a full survey.
  for(let i=0;i<N;i++)if(open(i)){
    const a=coords(i)
    for(const k of [0,2,4,5]){
      const j=i+deltas[k]
      if(open(j)&&clearLine(a,coords(j),.36)){edges[i]|=1<<k;edges[j]|=1<<opposite[k]}
    }
  }
  visited.fill(1)
  const packed=new Uint8Array(N*3)
  packed.set(terrain);packed.set(width,N);packed.set(edges,2*N)
  return packed
}
export function useGraph(bytes){
  if(bytes.length!==N*3)throw Error('Navigation grid size')
  terrain.set(bytes.subarray(0,N))
  width.set(bytes.subarray(N,N*2))
  edges.set(bytes.subarray(N*2))
  visited.fill(1)
}
export function findRoute(start,goal){
  const from=nearest(start),to=nearest(goal)
  if(from<0||to<0)return []
  if(clearLine(start,goal))return [{x:goal.x,z:goal.z}]
  const cost=new Float32Array(N).fill(Infinity),parent=new Int32Array(N).fill(-1)
  const done=new Uint8Array(N),queue=new Queue()
  queue.add(from,0);cost[from]=0
  while(queue.heap.length>0){
    const i=queue.take()
    if(i===to)break
    if(done[i])continue
    done[i]=1
    const available=links(i)
    for(let k=0;k<8;k++){
      if(!(available&(1<<k)))continue
      const j=i+deltas[k]
      if(done[j])continue
      const g=cost[i]+step*(k<4?1:Math.SQRT2)*(1+width[j]*.55)
      if(g<cost[j]){
        cost[j]=g;parent[j]=i
        queue.add(j,g+distance(coords(j),goal)*1.16)
      }
    }
  }
  if(to!==from&&parent[to]===-1)return []
  const pts=[{x:goal.x,z:goal.z}]
  for(let i=to;i!==-1;i=parent[i])pts.push(coords(i))
  pts.push({x:start.x,z:start.z});pts.reverse()
  const path=[]
  for(let i=0;i<pts.length-1;){
    let j=i+1
    while(j+8<pts.length&&clearLine(pts[i],pts[j+8],.53))j+=8
    while(j+1<pts.length&&clearLine(pts[i],pts[j+1],.51))j++
    path.push(pts[j]);i=j
  }
  return path
}
export function remaining(p,line){
  let len=0,last=p
  for(const a of line){
    len+=Math.hypot(distance(last,a),ground(a.x,a.z)-ground(last.x,last.z))
    last=a
  }
  return len
}
export function follow(p,line){
  if(!line.length||distance(p,line.at(-1))<1.55)return []
  while(line.length>1&&clearLine(p,line[1],.4)){
    line.shift()
  }
  // Standing on a corner is enough to turn there, even when it is a tight one.
  if(line.length>1&&distance(p,line[0])<.4&&clearLine(p,line[1],.3))line.shift()
  if(!clearLine(p,line[0],.29))return findRoute(p,line.at(-1))
  return line
}
