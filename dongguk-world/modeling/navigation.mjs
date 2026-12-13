import {serializeGraph} from '../src/route.js'
import {gzipSync} from 'node:zlib'
import {writeFileSync} from 'node:fs'
const map=gzipSync(serializeGraph(),{level:9})
writeFileSync('public/assets/paths.bin',map)
console.log('compressed walk graph',map.length)
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
const hash=createHash('sha256')
for(const path of ['src/areas.json','src/survey.json','src/walk.js','src/route.js','src/paths.js'])hash.update(readFileSync(path))
writeFileSync('modeling/nav.sha256',hash.digest('hex')+'\n')
