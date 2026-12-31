// node renderer/build.mjs: compile renderer.cpp and write public/assets/walk.wasm.
// Needs clang 15 or later with the WebAssembly target, which stock packages include.
// On Windows the one inside WSL is used. CLANG overrides the command.
import {execFileSync} from 'node:child_process'
import {readFileSync,rmSync,writeFileSync} from 'node:fs'
import {link} from './link.mjs'

const flags=['--target=wasm32-unknown-unknown','-std=c++17','-Wall','-Wextra','-Werror','-ffast-math','-O3','-fno-exceptions','-fno-rtti',
  '-ffreestanding','-mbulk-memory','-c','renderer/renderer.cpp','-o','renderer/renderer.o']
const windows=process.platform==='win32',names=process.env.CLANG?[process.env.CLANG]:['clang++','clang++-15']
let error
for(const clang of names){
  try{
    error=null
    execFileSync(windows?'wsl.exe':clang,windows?['--',clang,...flags]:flags,{stdio:['ignore','inherit','pipe']})
    break
  }catch(e){error=e}
}
if(error)throw Error(error.stderr?.toString()||error.message)
const {module,pages}=link(readFileSync('renderer/renderer.o'))
rmSync('renderer/renderer.o')
const compiled=new WebAssembly.Module(module),stray=WebAssembly.Module.imports(compiled).filter(i=>i.module!=='gl')
if(stray.length)throw Error('Unexpected host imports '+stray.map(i=>i.name))
writeFileSync('public/assets/walk.wasm',module)
console.log(`walk.wasm ${module.length} bytes, ${pages} pages, ${WebAssembly.Module.imports(compiled).length} GL imports`)
