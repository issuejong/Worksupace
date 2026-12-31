// npm run zones [-- plaza ...]: build zones with Blender, then refresh the walking graph.
import {spawnSync} from 'node:child_process'
import {existsSync} from 'node:fs'
const known=['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe','/Applications/Blender.app/Contents/MacOS/Blender']
const blender=process.env.BLENDER??known.find(existsSync)??'blender'
const run=(command,args)=>{
  const {status,error}=spawnSync(command,args,{stdio:'inherit'})
  if(error||status)throw error??Error(command+' exited with '+status)
}
run(blender,['-b','--factory-startup','--python-exit-code','1','-P','modeling/blender/build.py','--',...process.argv.slice(2)])
run(process.execPath,['modeling/navigation.mjs'])
