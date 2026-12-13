// Encode just the upper hemisphere for the WebGL sky shader. The original HDR
// reaches over 70,000. Values above 7 are reconstructed by the analytic sun.
import {readFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import {createRequire} from 'node:module'
import {FloatType} from 'three'
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js'
const sharp=createRequire(import.meta.url)('sharp')
const bytes=readFileSync('modeling/materials/sky.hdr')
if(createHash('md5').update(bytes).digest('hex')!=='2eba3a4d7eeb23cbfbeca364c97e7980')throw Error('Sky checksum')
const {data,width,height}=new HDRLoader().setDataType(FloatType).parse(bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.length))
const rgb=Buffer.alloc(width*height*3/2)
let peak=0
for(let i=0;i<width*height/2;i++){
  if(data[4*i]>data[4*peak])peak=i
  for(let j=0;j<3;j++)rgb[i*3+j]=Math.round(255*Math.min(1,Math.log2(1+data[4*i+j]*8)/6))
}
console.log('Sun longitude',((peak%width)+.5)/width,'elevation',90-180*(Math.floor(peak/width)+.5)/height)
console.log(await sharp(rgb,{raw:{width,height:height/2,channels:3}}).webp({quality:94,effort:6,smartSubsample:true}).toFile('public/assets/sky.webp'))
