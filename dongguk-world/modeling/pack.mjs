import {readFileSync,writeFileSync,copyFileSync} from 'node:fs'
import {gzipSync} from 'node:zlib'
// Custom extension avoids accidental Content-Encoding on a static host.
writeFileSync('public/assets/campus.bin',gzipSync(readFileSync('modeling/campus.glb'),{level:9}))
copyFileSync('research/geometry-check/outlines.tsv','public/assets/outlines.tsv')
