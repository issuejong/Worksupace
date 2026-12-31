// Walk every route from some of the places to all others with the function that moves the visitor.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {stops,advance,blocked} from '../src/walk.js'
import {findRoute,remaining,useGraph,clearLine,distance} from '../src/route.js'

export const graph=()=>useGraph(gunzipSync(readFileSync('public/assets/paths.bin')))
export function walkFrom(first,last){
  graph()
  let count=0
  for(const start of stops.slice(first,last))for(const to of stops){
    if(start===to)continue
    const label=start.title+' → '+to.title
    const p={...start},line=findRoute(p,to)
    assert.ok(line.length>0,label)
    assert.ok(remaining(p,line)>=distance(p,to)-.01,label)
    for(const target of line){
      assert.ok(clearLine(p,target,.29),label)
      advance(p,target.x-p.x,target.z-p.z)
      assert.ok(!blocked(p.x,p.z)&&distance(p,target)<.1,label+' '+JSON.stringify([p.x,p.z]))
    }
    assert.ok(distance(p,to)<.1,label)
    count++
  }
  return count
}
