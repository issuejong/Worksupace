// npm run zones [-- plaza ...]: build zones with Blender, then refresh the walking graph and the roof heights.
// --only-models leaves both alone while a model is still being shaped.
import {spawn} from 'node:child_process'
import {existsSync} from 'node:fs'
const known=['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe','/Applications/Blender.app/Contents/MacOS/Blender']
const blender=process.env.BLENDER??known.find(existsSync)??'blender'
const args=process.argv.slice(2),quick=args.includes('--only-models')
const names=args.filter(a=>!a.startsWith('--'))
const zones=names.length?names:['plaza','center','around','ground','south','north','east']
const run=(command,args)=>new Promise((done,fail)=>{
  let text=''
  const task=spawn(command,args)
  for(const out of [task.stdout,task.stderr])out.on('data',d=>text+=d)
  task.on('error',fail)
  task.on('close',code=>{
    const keep=text.split(/\r?\n/).filter(l=>/^(PACK|WALK|PROP|LIGHT|HIDDEN|DONE|NOTE|compressed)/.test(l))
    console.log(code?text.split(/\r?\n/).slice(-30).join('\n'):keep.join('\n'))
    code?fail(Error(args.at(-1)+' exited with '+code)):done()
  })
})
// Three at a time keeps the graphics card and the memory comfortable.
const queue=[...zones]
await Promise.all([0,1,2].map(async()=>{
  for(let zone;(zone=queue.shift());)await run(blender,['-b','--factory-startup','--python-exit-code','1','-P','modeling/blender/build.py','--',zone])
}))
if(!quick)await Promise.all(['navigation','roofs'].map(name=>run(process.execPath,[`modeling/${name}.mjs`])))
