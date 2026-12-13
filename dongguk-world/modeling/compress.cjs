// Build the small mobile material set. Normal and ARM maps use linear sample values on the GPU.
const sharp=require('sharp')
const files=require('node:fs').readdirSync('modeling/materials')
Promise.all(files.filter(k=>k.endsWith('.jpg')).map(async file=>{
  const target='public/assets/'+file.replace('.jpg','.webp')
  const surface=file.includes('_n.')
  const dim=file.includes('_arm.')?384:surface?640:/^(bark|slab|brick|granite|polished)\./.test(file)?768:1024
  const {width,height,size}=await sharp('modeling/materials/'+file).resize(dim,dim)
    .webp({quality:surface?92:86,effort:6,smartSubsample:true}).toFile(target)
  console.log(target,width,height,size)
})).catch(err=>{console.error(err);process.exitCode=1})
