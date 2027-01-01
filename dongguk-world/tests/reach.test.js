import {test} from 'node:test'
import assert from 'node:assert/strict'
import {stops,blocked,ground} from '../src/walk.js'
import {deckY} from '../src/paths.js'

test('걸을 수 있는 바닥은 모두 팔정도에서 걸어서 닿는다',()=>{
  const step=.4,x0=-262,z0=-278,cols=1525,rows=1500,N=cols*rows
  const open=new Uint8Array(N),h=new Float32Array(N),part=new Int32Array(N).fill(-1),parts=[]
  for(let i=0;i<N;i++){
    const x=x0+i%cols*step,z=z0+Math.floor(i/cols)*step
    if(deckY(x,z)!==null&&!blocked(x,z)){open[i]=1;h[i]=ground(x,z)}
  }
  // Steep spots between two cells are checked again in the small steps of a walking visitor.
  const joined=(i,j)=>{
    if(Math.abs(h[j]-h[i])<.32)return true
    const x=x0+i%cols*step,z=z0+Math.floor(i/cols)*step,X=x0+j%cols*step,Z=z0+Math.floor(j/cols)*step
    let y=h[i]
    for(let k=1;k<=5;k++){
      const a=x+(X-x)*k/5,b=z+(Z-z)*k/5
      if(blocked(a,b)||Math.abs(ground(a,b)-y)>=.32)return false
      y=ground(a,b)
    }
    return true
  }
  for(let s=0;s<N;s++)if(open[s]&&part[s]<0){
    const queue=[s],cells=[];part[s]=parts.length
    while(queue.length){
      const i=queue.pop(),x=i%cols;cells.push(i)
      for(const [j,ok] of [[i+1,x<cols-1],[i-1,x>0],[i+cols,i+cols<N],[i-cols,i>=cols]])if(ok&&open[j]&&part[j]<0&&joined(i,j)){part[j]=part[s];queue.push(j)}
    }
    parts.push(cells)
  }
  const plaza=stops[0],home=part[Math.round((plaza.z-z0)/step)*cols+Math.round((plaza.x-x0)/step)]
  // Gaps between parked cars and behind signs may stay out of reach, yards and paths may not.
  const lost=parts.filter((cells,i)=>i!==home&&cells.length*step*step>4).map(c=>[(c.length*step*step).toFixed(0)+' m2 near',(x0+c[0]%cols*step).toFixed(0),(z0+Math.floor(c[0]/cols)*step).toFixed(0)].join(' '))
  assert.deepEqual(lost,[])
  assert.ok(parts[home].length*step*step>50000)
})
