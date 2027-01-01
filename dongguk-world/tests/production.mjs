// Public, unauthenticated smoke test. Check the shader binary, GLB, navigation
// graph, browser bundle and disclosure files against the local build.
import {readFile} from 'node:fs/promises'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const base=new URL(process.argv[2]||'https://dongguk-world.vercel.app/')
const hash=data=>createHash('sha256').update(data).digest('hex')
const html=await readFile('dist/index.html','utf8')
const bundles=[...html.matchAll(/(?:src|href)="\/(assets\/[^"]+\.(?:js|css))"/g)].map(m=>m[1])
assert.ok(bundles.some(f=>f.endsWith('.js'))&&bundles.some(f=>f.endsWith('.css')))
const files=[...bundles,'index.html','assets/walk.wasm','assets/student.bin','assets/paths.bin','assets/roofs.bin',...['plaza','center','around','ground','south','north','east'].map(z=>'assets/'+z+'.bin'),'assets/sky.webp',
  'three-license.txt','fflate-license.txt','vercel-analytics-license.txt']
for(const file of files){
  const dest=file==='index.html'?'':file
  const res=await fetch(new URL(dest,base),{signal:AbortSignal.timeout(25000)})
  assert.equal(res.status,200,file)
  if(file.endsWith('.wasm'))assert.equal(res.headers.get('content-type').split(';')[0],'application/wasm')
  const bytes=Buffer.from(await res.arrayBuffer())
  const digest=hash(bytes)
  assert.equal(digest,hash(await readFile('dist/'+file)),file)
  console.log(file,bytes.length,digest.slice(0,12))
}
