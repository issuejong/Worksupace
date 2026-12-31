import {serializeGraph} from '../src/route.js'
import {gzipSync} from 'node:zlib'
import {createHash} from 'node:crypto'
import {readFileSync,readdirSync,writeFileSync} from 'node:fs'
const map=gzipSync(serializeGraph(),{level:9})
writeFileSync('public/assets/paths.bin',map)
console.log('compressed walk graph',map.length)
// Every survey file and the code that reads them. tests/route.test.js repeats this.
const hash=createHash('sha256')
for(const name of readdirSync('src').filter(f=>/\.json$|^(walk|route|paths)\.js$/.test(f)).sort())hash.update(readFileSync('src/'+name))
writeFileSync('modeling/nav.sha256',hash.digest('hex')+'\n')
