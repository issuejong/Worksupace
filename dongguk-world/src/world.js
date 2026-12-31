import * as T from 'three'
import {gunzipSync} from 'three/addons/libs/fflate.module.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
import {flowerpots,ground,treesOnSite,lamps} from './walk.js'
import {deckY,floorY,inside,extraTrees,parkedCars,grove,planters,outlines,posts,plan} from './paths.js'
import {unpack} from './pack.js'
import {addZone,zoneMaps} from './zones.js'
import {area} from './renderer.js'

let seed = 623
function rand(){ seed = (Math.imul(seed,1664525)+1013904223)>>>0; return seed/4294967296 }
const TAU = Math.PI*2
const {sin,cos,PI} = Math
function mapTexture(size,paint){
  const el=document.createElement('canvas')
  el.width=el.height=size
  paint(el.getContext('2d'),size)
  const texture=new T.CanvasTexture(el)
  texture.colorSpace=T.SRGBColorSpace
  return texture
}
// Draw a hierarchy of sprays. Gaps between the twigs let both skylight
// and the shadow pass through the crown. Each group uses a separate seed.
function leafMap(pine){
  return mapTexture(512,c=>{
    function stem(x,y,u,v,w){
      c.strokeStyle='rgb(87 74 57)';c.lineWidth=w;c.beginPath()
      c.moveTo(x,y);c.lineTo(u,v);c.stroke()
    }
    for(let b=0;b<17;b++){
      const a=b*2.399+.41*rand(),r=48+rand()*122
      const x=256+cos(a)*r,y=258+sin(a)*r
      stem(256,291,x,y,3.5)
      for(let j=0;j<5;j++){
        const t=a+rand()*2.6-1.3,dist=14+rand()*50
        const ox=x+dist*cos(t),oy=y+dist*sin(t)
        stem(x,y,ox,oy,1.61)
        const light=.55+rand()*.39+(260-oy)*.00049
        for(let k=0;k<(pine?81:41);k++){
          let phi=k*2.399+rand()*.54
          const f=Math.sqrt(rand())*(pine?40:47)
          let px=ox+f*cos(phi),py=oy+f*sin(phi)
          const gain=light*(.62+rand()*.54+.24*(oy-py)/36)
          const len=pine?5+rand()*12:4+rand()*5.3
          const width=pine?.91+rand()*1.8:2.35+rand()*2.15
          const dir=pine?Math.atan2(py-oy-14,px-ox)+.36*rand():phi
          c.fillStyle='rgb('+[236*gain,245*gain,208*gain].join(',')+')'
          c.beginPath();c.ellipse(px,py,len,width,dir,0,TAU);c.fill()
        }
      }
    }
  })
}
const materialCache=new Map()
function material(code){
  if(code.isMaterial)return code
  if(!materialCache.has(code))materialCache.set(code,new T.MeshLambertMaterial({color:code}))
  return materialCache.get(code)
}
const unit=new T.BoxGeometry(), oval=new T.SphereGeometry(1,16,12),up=new T.Vector3(0,1,0)
function shape(group,g,m,x,y,z,w=1,h=1,d=1){
  const obj=new T.Mesh(g,material(m))
  obj.position.set(x,y,z);obj.scale.set(w,h,d)
  obj.castShadow=obj.receiveShadow=true
  group.add(obj)
  return obj
}
function box(g,m,x,y,z,w,h,d){return shape(g,unit,m,x,y,z,w,h,d)}
function ball(g,m,x,y,z,w,h,d=w){return shape(g,oval,m,x,y,z,w,h,d)}
function rod(g,m,p,q,r,t=r,n=8){
  const a=new T.Vector3(...p),b=new T.Vector3(...q),o=a.clone().lerp(b,.5)
  const obj=shape(g,new T.CylinderGeometry(t,r,a.distanceTo(b),n),m,o.x,o.y,o.z)
  obj.quaternion.setFromUnitVectors(up,b.sub(a).normalize())
  return obj
}
function cylinder(g,m,x,y,z,r,h,t=r,n=32){return rod(g,m,[x,y,z],[x,y+h,z],r,t,n)}
function combine(g,scene){
  const groups=new Map()
  g.updateMatrixWorld(true)
  g.traverse(o=>{
    if(!o.isMesh)return
    if(!groups.has(o.material))groups.set(o.material,[])
    groups.get(o.material).push(o.geometry.clone().applyMatrix4(o.matrixWorld))
  })
  for (const [m,geos] of groups){
    const mesh=shape(scene,mergeGeometries(geos.some(o=>!o.index)?geos.map(o=>o.index?o.toNonIndexed():o):geos),m,0,0,0)
    mesh.frustumCulled=true
    geos.forEach(g=>g.dispose())
  }
}
function plaque(g,text,x,y,z,w,h,angle=PI,background='#343a3c',color='#f6f1db',subtitle=''){
  const sheet=document.createElement("canvas");sheet.width=768;sheet.height=Math.round(768*h/w)
  {const ctx=sheet.getContext("2d"),s=768
    if(background){ctx.fillStyle=background;ctx.fillRect(0,0,s,s)}
    else{
      ctx.shadowColor='#252b31';ctx.shadowOffsetX=3;ctx.shadowOffsetY=5;ctx.shadowBlur=4
    }
    ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle=color
    ctx.font=(background?'600 ':'800 ')+Math.round(sheet.height*(subtitle?.55:background?.63:.79))+'px system-ui,sans-serif'
    if(!background){
      ctx.fillStyle='#464649'
      for(let i=8;i>=2;i-=2)ctx.fillText(text,s/2+i*.45,sheet.height*.50+i,s*.93)
      ctx.fillStyle=color;ctx.shadowColor='transparent'
      ctx.lineWidth=2;ctx.strokeStyle='#515458'
      ctx.strokeText(text,s/2,sheet.height*.50,s*.93)
    }
    ctx.fillText(text,s/2,sheet.height*(subtitle?.372:.50),s*.93)
    if(subtitle){
      ctx.font='500 '+Math.round(sheet.height*.205)+'px system-ui,sans-serif'
      ctx.fillText(subtitle,s/2,sheet.height*.801,s*.94)
      ctx.fillStyle='#dc8f4e';ctx.fillRect(0,0,8,sheet.height)
    }
  }
  const map=new T.CanvasTexture(sheet);map.colorSpace=T.SRGBColorSpace;map.anisotropy=8
  const obj=shape(g,new T.PlaneGeometry(w,h),new T.MeshLambertMaterial({map}),x,y,z)
  if(!background)obj.material.userData.kind=13
  obj.rotation.y=angle
}
function trees(g,scene,bark){
  const temp=new T.Object3D(),color=new T.Color()
  const leaf=leafMap(false),needles=leafMap(true)
  const cards=[],pines=[],bushes=[]
  const trunk=new T.MeshLambertMaterial({map:bark,color:0xb4a791})
  const barkTwigs=new T.MeshLambertMaterial({map:bark,color:0xa49488})
  // Separate the near branches from the low-detail ridgeline and keep the
  // placement of the distant scenery independent of changes to the foreground.
  function tree(x,z,h,pine=false,back=false){
    const y=typeof back==='number'?back:ground(x,z)
    const foliage=pine?pines:cards
    const base=pine?0x557938:rand()>.37?0xa1b94c:0x6f8b3f
    if(back){
      rod(g,0x554236,[x,y-.16,z],[x+.34,y+.65*h,z+.2],h*.016,h*.006,6)
      for(let i=0;i<6;i++){
        const a=i*2.399+rand()*.3,r=h*(.168-.023*i),w=h*(.314+rand()*.147)
        for(let j=0;j<3;j++)foliage.push([x+cos(a)*r,y+h*(.48+.083*i),z+sin(a)*r,
          w,w*(pine?.54:.88),a+j*1.05,rand()-.5,base,.68+i*.15])
      }
      return
    }
    // Exposed trunks and crooked laterals, then smaller terminal shoots.
    const low=pine&&h<6.3
    const trunkR=Math.max(.109,h*(pine?.027:.021))
    const angle=rand()*TAU,lean=(pine?.095:.039)*h
    function core(t){
      const r=t*lean
      return [x+r*cos(angle+t*3),y+t*h,z+r*sin(angle+t*2)]
    }
    // Buttress roots fade into the turf; avoid the paved tree grates.
    if(z<51&&x> -36)for(let i=0;i<5;i++){
      const a=angle+i*1.257
      rod(g,barkTwigs,core(.053),[x+cos(a)*trunkR*2.3,y-.04,z+sin(a)*trunkR*2.3],trunkR*.69,.036,5)
    }
    let last=core(0);last[1]-=.085
    for(let i=1;i<=7;i++){
      const next=core(i*.114)
      rod(g,trunk,last,next,trunkR*(1.17-.121*(i-1)),trunkR*(1.17-.121*i),9)
      last=next
    }
    const n=pine?11:14
    for(let i=0;i<n;i++){
      const f=i/(n-1),a=angle+i*2.4+rand()*.48
      const confined=x< -104&&z<40
      const spread=(low?(confined?.248:.413):pine?.30:.154)*h
      const r=spread*(.76+rand()*.42)*(1-.71*f*f)
      const baseY=(low?.44:pine?.34:.26)+.45*f
      const foot=core(baseY)
      const oy=y+h*((low?.63:pine?.49:.42)+(low?.26:pine?.422:.524)*f+(rand()-.5)*.062)
      const elbow=[foot[0]+cos(a+.28)*r*.52,foot[1]+(oy-foot[1])*(pine?.74:.52),foot[2]+sin(a+.28)*r*.52]
      const fork=[foot[0]+cos(a)*r*.82,oy-h*.05,foot[2]+sin(a)*r*.82]
      const radius=trunkR*(.478-.295*f)
      rod(g,trunk,foot,elbow,radius,radius*.76,6)
      rod(g,trunk,elbow,fork,radius*.76,radius*.51,6)
      for(let j=0;j<3;j++){
        const dir=a+(j-1)*1.035
        const reach=(.173+rand()*.32)*r
        const X=fork[0]+cos(dir)*reach,Z=fork[2]+sin(dir)*reach
        const Y=oy+(.5-rand())*h*(pine?.069:.17)
        rod(g,barkTwigs,fork,[X,Y,Z],radius*.51,.014,5)
        const w=h*(.194+rand()*.122)*(low?(confined?1.01:1.47):1)
        const H=w*(pine?(low?.315:.414):1.07)
        const gain=(.59+.72*f+rand()*.49)*(pine?1.16:1.)
        // Canted leaf fans avoid the four identical cuts of a crossed quad.
        for(let k=0;k<3;k++){
          const turn=dir+k*1.0472+.37*rand()
          foliage.push([X+.06*w*cos(turn),Y+H*(rand()-.5)*.35,Z+.073*w*sin(turn),
            w,H,turn,(rand()-.5)*(pine?.98:1.74),base,gain])
        }
      }
    }
  }
  seed=623
  for(const a of treesOnSite)tree(...a)
  seed=31473
  // Pines lining the raised strip between the northern windows and parking.
  for(let k=0;k<14;k++)tree(-23.65+3.76*k,-46.22,5.73+rand()*2.41,true,.36)
  for(let k=0;k<96;k++){
    let a=k*2.4,r=67+rand()*28
    const x=cos(a)*r,z=sin(a)*r
    if(z< -64&&x> -24||x>52)tree(x,z,7+rand()*7,false,true)
  }
  // Wooded ridge above the food hall and lower vegetation along the library wall.
  for(let i=0;i<7;i++){
    tree(-121.2+rand()*2,43+i*6.5,12+rand()*7,false,-12.1)
    tree(-105+i*5,-9+rand()*5,9+rand()*6,false,-13.3)
    tree(-102+i*7,20+rand()*2,7+rand()*4,i%2===0,-4.5)
    tree(-54-rand()*6,124+i*5.7,11+rand()*7,false,-3.1)
  }
  for(let i=0;i<64;i++){
    const x=-50+rand()*110,z=165+rand()*39
    tree(x,z,8+rand()*10,rand()<.28,(z-160)*.34+1.66)
  }
  for(let j=0;j<11;j++){
    tree(-121+rand()*8,-13+j*3.36,10+rand()*4,j%4===0,-8.55)
    tree(-102+j*4,114+rand()*4,10+rand()*5,j%3===0,-8.8)
  }
  for(let i=0;i<18;i++){
    const x=-98+rand()*24,z=111+rand()*19
    tree(x,z,7+rand()*9,i%4===0,-8.7)
  }
  function bush(x,y,z,w,h){
    bushes.push([x,y,z,w,h])
    for(let j=0;j<13;j++){
      const a=j*2.399,r=.64*Math.sqrt(j/13),tilt=rand()-.5
      cards.push([x+r*w*cos(a),y+h*(.61-r*r*1.41),z+r*w*sin(a),
        .76*w,.77*h,a+1.57,tilt,0x54682d,.74+rand()*.46])
    }
  }
  for(let i=0;i<42;i++)bush(-54.8,ground(-54.8,47.2+i*1.19)+.41,47.2+i*1.19,.9,.62)
  for(let i=0;i<24;i++){
    const x=-54+i*1.52,z=161.8+rand()*5
    if(x> -31.6&&x< -26.1)continue
    tree(x,z,9+rand()*6,i%3===0,2.9)
    bush(x,3.87,z,1.8,1.37)
  }
  for(let i=0;i<21;i++)bush(-40.82,3.46,134+i*1.19,1.24,.79)
  for(const [x,y,z] of planters)bush(x,y+.24,z,.81,.68+rand()*.43)
  for(const [x,y,z] of grove){
    tree(x,z,8.36+rand()*4.2,false,y-1.18)
    for(let j=0;j<4;j++)bush(x+1.1*cos(2.4*j),y-.71,z+sin(2.4*j),1.37,.83+rand()*.44)
  }
  // A static, world-aligned contact mask supplements the height buffer:
  // it can see the ground under a crown, a bench or a parked car.
  const shade=mapTexture(1536,(c,size)=>{
    c.fillStyle='white';c.fillRect(0,0,size,size)
    c.scale(size/area.size,size/area.size);c.translate(area.size/2-area.x,area.size/2-area.z)
    function shadeAt(x,z,rx,rz,opacity){
      c.save();c.translate(x,z);c.scale(rx,rz)
      const fill=c.createRadialGradient(0,0,.06,0,0,1)
      fill.addColorStop(0,'rgba(0,0,0,'+opacity+')')
      fill.addColorStop(.41,'rgba(0,0,0,'+opacity*.43+')')
      fill.addColorStop(1,'rgba(0,0,0,0)')
      c.fillStyle=fill;c.fillRect(-1,-1,2,2);c.restore()
    }
    // Ground-level contact shadows follow the actual facade directions.
    for(const {kind,pts} of [...outlines.slice(15,19),...plan]){
      if(kind!=='building')continue
      c.beginPath()
      for(const [x,z] of pts)c.lineTo(x,z)
      c.closePath()
      for(const width of [4.2,2.4,1.5,.82]){
        c.strokeStyle='rgba(0,0,0,.17)';c.lineWidth=width;c.stroke()
      }
    }
    for(const [x,z] of flowerpots)shadeAt(x,z,.91,.91,.85)
    for(const [x,,z] of grove)shadeAt(x,z,1.61,1.61,.71)
    for(const [x,z,h] of treesOnSite)shadeAt(x,z,.44+.112*h,.44+.112*h,.75)
    for(const [x,,z,r] of bushes)shadeAt(x,z,r*1.33,r*1.33,.46)
    for(const [x,z] of lamps)shadeAt(x,z,.64,.64,.63)
    for(const [x,z,r] of posts)shadeAt(x,z,r*1.35+.42,r*1.35+.42,.6)
    for(const [l,r,a,b] of parkedCars){
      for(let i=-1;i<=1;i++)shadeAt((l+r)*.5+i*1.25,(a+b)*.5,1.79,1.34,.79)
    }
  })
  shade.name='groundShade';shade.flipY=false;shade.userData.linear=true
  scene.userData.groundShade=shade
  const mottled=mapTexture(256,(ctx,s)=>{
    ctx.fillStyle='#303f1e';ctx.fillRect(0,0,s,s)
    for(let j=0;j<12600;j++){
      let t=.22+rand()*.87
      ctx.fillStyle='rgb('+[103*t,125*t,59*t].join(',')+')'
      ctx.beginPath();ctx.ellipse(rand()*s,rand()*s,.73+rand()*2,.54+rand()*.94,rand()*PI,0,TAU);ctx.fill()
    }
  })
  const inner=new T.InstancedMesh(new T.SphereGeometry(1,14,8),new T.MeshLambertMaterial({map:mottled}),bushes.length)
  bushes.forEach(([x,y,z,w,h],i)=>{
    temp.position.set(x,y,z);temp.scale.set(w*.83,h*.76,w*.83);temp.updateMatrix();inner.setMatrixAt(i,temp.matrix)
  })
  inner.castShadow=inner.receiveShadow=true;scene.add(inner)
  for(let [list,tex] of [[cards,leaf],[pines,needles]]){
    const mat=new T.MeshLambertMaterial({map:tex,side:T.DoubleSide,alphaTest:.37})
    // Bucket by location. This keeps the cost of the denser foliage local.
    const cells=new Map()
    for(const entry of list){
      const key=Math.floor(entry[0]/48)+','+Math.floor(entry[2]/48)
      if(!cells.has(key))cells.set(key,[])
      cells.get(key).push(entry)
    }
    const plane=new T.PlaneGeometry(1,1,2,2)
    const position=plane.attributes.position
    for(let i=0;i<position.count;i++){
      const x=position.getX(i),y=position.getY(i)
      position.setZ(i,.11-.37*(x*x+y*y))
    }
    plane.computeVertexNormals()
    for(const batch of cells.values()){
      const leaves=new T.InstancedMesh(plane,mat,batch.length)
      batch.forEach(([x,y,z,w,h,a,p,col,gain],i)=>{
        temp.position.set(x,y,z);temp.rotation.set(p,a,.11*sin(a),'YXZ');temp.scale.set(w,h,Math.min(w,h));temp.updateMatrix()
        leaves.setMatrixAt(i,temp.matrix);leaves.setColorAt(i,color.setHex(col).multiplyScalar(gain))
      })
      leaves.castShadow=leaves.receiveShadow=true
      scene.add(leaves)
    }
  }
}
// Tufts that catch the light just above the lawn. Each patch is small enough for
// the renderer to skip it outside the near field.
function lawnDetail(scene){
  seed=21399
  const geo=new T.BufferGeometry(),xyz=[],tint=[],normals=[]
  for(let j=0;j<5;j++){
    const a=j*2.399,x=.043*cos(a),z=.043*sin(a),w=.009+rand()*.005
    xyz.push(x-z*w*23,-.005,z+x*w*23,x+z*w*23,-.005,z-x*w*23,x*1.61,.022+rand()*.026,z*1.61)
    for(let k=0;k<3;k++){
      const gain=k===2?1.5:.62
      tint.push(.155*gain,.205*gain,.030*gain)
      normals.push(.34*cos(a),.95,.34*sin(a))
    }
  }
  geo.setAttribute('position',new T.Float32BufferAttribute(xyz,3))
  geo.setAttribute('color',new T.Float32BufferAttribute(tint,3))
  geo.setAttribute('normal',new T.Float32BufferAttribute(normals,3))
  const mat=new T.MeshLambertMaterial({side:T.DoubleSide,vertexColors:true})
  mat.userData.kind=27
  const at=new T.Object3D(),cells=new Map(),lawns=plan.filter(({kind})=>kind==='grass')
  // The last shape drawn on the plan decides what covers a spot.
  const turf=(x,z)=>{let kind;for(const shape of plan)if(inside(x,z,shape.pts))kind=shape.kind;return kind==='grass'}
  for(const {pts} of lawns){
    const xx=pts.map(p=>p[0]),zz=pts.map(p=>p[1]),l=Math.min(...xx),t=Math.min(...zz),w=Math.max(...xx)-l,h=Math.max(...zz)-t
    for(let i=0;i<w*h*8;i++){
      const x=l+rand()*w,z=t+rand()*h
      if(floorY(x,z)===null||!turf(x,z))continue
      const key=Math.floor(x/12)+','+Math.floor(z/12)
      if(!cells.has(key))cells.set(key,[])
      cells.get(key).push([x,floorY(x,z)+.03,z])
    }
  }
  for(const batch of cells.values()){
    const tufts=new T.InstancedMesh(geo,mat,batch.length)
    batch.forEach(([x,y,z],i)=>{
      at.position.set(x,y,z);at.scale.setScalar(.6+rand()*.7);at.rotation.y=rand()*TAU
      at.updateMatrix();tufts.setMatrixAt(i,at.matrix)
    })
    scene.add(tufts)
  }
}
function furniture(g){
  for(let [x,z] of lamps){
    const pole=new T.Group(),silver=0xa5aeb3
    pole.position.y=ground(x,z);g.add(pole)
    cylinder(pole,silver,x,0,z,.125,4.27,.065,12)
    for(const d of [-1,1]){
      rod(pole,silver,[x,3.62,z],[x+.57*d,4.06,z],.041)
      cylinder(pole,silver,x+.57*d,4,z,.064,.28,.19,16)
      cylinder(pole,0xfff8da,x+.57*d,4.28,z,.19,.107,.39,16)
      cylinder(pole,silver,x+.57*d,4.38,z,.42,.088,.16,16)
    }
  }
}
export async function world(scene,progress){
  const maps={},loader=new T.TextureLoader()
  const textures={
    path:['path','pavers_n','pavers_arm'],granite:['ashlar','ashlar_n','ashlar_arm'],
    grass:['grass','lawn_n'],asphalt:['asphalt','road_n','road_arm'],tile:['tile'],brick:['brick','brick_n'],
    limestone:['polished','polished_n'],retaining:['granite','wall_n'],pale:['walkway','walkway_n'],sill:['slab']
  }
  const files=[...new Set([...Object.values(textures).flat(),...zoneMaps,'bark','sky'])]
  progress(0,files.length+4)
  const load=async name=>{
    const response=await fetch('/assets/'+name+'.bin')
    if(!response.ok)throw new Error('Model HTTP '+response.status)
    return new Uint8Array(await response.arrayBuffer())
  }
  const zone=name=>load(name).then(bytes=>{const parts=unpack(bytes);progress();return parts})
  const [{scene:site},plaza,around,center]=await Promise.all([load('campus').then(async bytes=>{
    const model=await new GLTFLoader().parseAsync(gunzipSync(bytes).buffer,'')
    progress();return model
  }),zone('plaza'),zone('around'),zone('center'),...files.map(async k=>{
    const t=maps[k]=await loader.loadAsync('/assets/'+k+'.webp')
    if(k==='sky')t.flipY=false
    t.userData.linear=k==='sky'||/_n$|_arm$/.test(k)
    t.name=k;t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;progress()
  })])
  const pal={aluminum:0xb1bbc0,spandrel:0x426173,warm:0xfff0c8,brick:0xac6b53,limestone:0xd4cebf,retaining:0x949084,pale:0xe6e4e0,trim:0xcfcfc8,base:0x726d63,roof:0x58636c,metal:0x27282c,sill:0xc3c2bb,glass:0x162331,lit:0x435660,brass:0xd9ad56,yellow:0xe7af3c,red:0x9e5847}
  Object.assign(pal,{
    sand:0xcbb693,buff:0xcfc1ae,rose:0xc48a73,sunflower:0xffbd16,
    inox:0xb4bcc0,panel:0xede7db,cast:0x9c9da0,enamel:0xe8e6e2,sandstone:0xd4bfaa,
    ochre:0xd3a469,lilac:0xb798bf,slate:0x3c4149,fluted:0x8abdc0,seafoam:0x6db5ae,
    smokePane:0x244c4d,lightPane:0x507573,inlay:0x98714b,cedar:0x764333,
    libraryPane:0x44897d,awning:0xc93337,roofRose:0xc9857a,terracotta:0xb85d3d,edgepaint:0xb75a52,
    pearl:0xe2e3e1,graphite:0x252a31,silverCar:0x81888d,wheelstop:0x427567,chalk:0xecebe3,flagstone:0xbcb3a0
  })
  const finishes={libraryPane:21,edgepaint:24,pearl:25,silverCar:25,graphite:25,chalk:26,yellow:26,inox:10,smokePane:5,lightPane:5,panel:18,enamel:18,sandstone:18,
    buff:19,rose:19,sand:19,cast:19,ochre:10,lilac:10,fluted:20,seafoam:21,cedar:22,flagstone:23,inlay:22}
  const gain={granite:[1.18,1.16,1.21],sill:[2.86,3.28,3.9],brick:[1.73,1.11,.96],limestone:[5.86,5.81,5.72],pale:[1.95,2.28,2.79],retaining:[1.73,2.04,2.65],tile:[11.4,10.9,9.7],grass:[.84,1.67,.67],path:[2,2.19,2.44],asphalt:[1.19,1.125,1.086]}
  for (const m of site.children){
    const name=m.name
    let col=gain[name]?new T.Color(...gain[name]):new T.Color(pal[name])
    const [photo,normal,arm]=textures[name]||[]
    const mat=new T.MeshLambertMaterial({color:col,map:maps[photo]||null,side:T.DoubleSide})
    mat.userData.detail=maps[normal]
    mat.userData.arm=maps[arm]
    if(finishes[name])mat.userData.kind=finishes[name]
    if(name==='brick')mat.userData.kind=12
    if(name==='limestone')mat.userData.kind=11
    if(name==='pale'||name==='sill'||name==='retaining')mat.userData.kind=9
    if(name==='aluminum')mat.userData.kind=10
    m.material=mat;m.receiveShadow=true;m.castShadow=true
  }
  scene.environment=maps.sky
  scene.add(site)
  const g=new T.Group()
  // Lettering that belongs to the Blender zones.
  for(const {text,at:[x,y,z],turn,size:[w,h],ink,back} of [plaza,center].flatMap(p=>p.signs??[]))plaque(g,text,x,y,z,w,h,turn*PI/180,back,ink)
  southScene(g);furniture(g);trees(g,scene,maps.bark)
  combine(g,scene)
  addZone(scene,plaza,maps)
  addZone(scene,around,maps)
  addZone(scene,center,maps)
  lawnDetail(scene)
}

// Mount signs relative to the wall, so the text rotates with the footprint.
function entranceSigns(g){
  function wall(id,index,side){
    const pts=outlines[id].pts,[x,z]=pts[index],[u,v]=pts[(index+1)%pts.length]
    const angle=Math.atan2((v-z)*side,(x-u)*side)
    return (text,d,y,depth,w,h,bg=null,ink='#f8f8f3',subtitle='')=>{
      plaque(g,text,x-d*cos(angle)*side+depth*sin(angle),y,z+d*sin(angle)*side+depth*cos(angle),w,h,angle,bg,ink,subtitle)
    }
  }
  const p=wall(15,10,-1),q=wall(16,5,1),student=wall(17,9,1)
  p('정보문화관 P   D7',7.04,-9.72,.215,7.9,1.06)
  wall(15,9,-1)('컴포즈커피',2.72,-16.97,.671,3.27,.54,'#25221e','#ffcc28')
  q('DONGGUK',7.71,-20.14,1.053,.81,.21,null,'#665953')
  q('Q',10.8,-18.78,1.007,.72,.72,null,'#353534')
  q('정보문화관(Q)',7.71,-20.54,1.044,.91,.29,'#483c33','#fff','Information Culture Building Q')
  student('학생회관  D9',7.38,-1.41,.34,6.18,.82)
  student('학생회관',4.64,-16.46,3.156,2.93,.54,null,'#393e41')
}
function southScene(g){
  entranceSigns(g)
  for(const [x,z] of flowerpots){
    const y=ground(x,z)
    cylinder(g,0xdfddd2,x,y,z,.305,.56,.434,14)
    cylinder(g,0xf4f2eb,x,y+.55,z,.446,.085,.446,14)
    cylinder(g,0x4a3d2a,x,y+.63,z,.411,.012,.411,14)
    for(let i=0;i<15;i++){
      const a=2.399*i,r=.37*Math.sqrt(i/15)
      const t=x+r*cos(a),u=z+r*sin(a),h=y+.821-r*.29
      ball(g,i%2?0x5c8a3d:0x405f28,t,h,u,.133,.14)
      ball(g,i%4===1?0xe59398:0xffeee4,t,h+.139,u,.053,.043)
    }
  }
  const steel=0x646c71,lead=0x444d50,wood=0x926040,sand=0xb4ae9c
  // Signs are original text treatments, not logo reproductions.
  plaque(g,'중앙도서관 C10',-52.586,8.26,35.82,4.93,.83,PI/2,null,'#ffffff')
  plaque(g,'중앙도서관',-58.48,4.07,33.64,2.49,.55,0,null,'#7c553a')
  plaque(g,'신공학관',-121.415,1.24,34.1,4.2,.635,PI/2,null,'#ffffff')
  plaque(g,'과학관',-3.55,4.68,96.73,5.6,.89,PI+.060,'#364541','#ffffff','SCIENCE HALL')
  for(const [x,z,h] of extraTrees){
    let y=deckY(x,z)??0
    const r=h<6?.59:.83
    cylinder(g,0x4e4d43,x,y+.008,z,r,.025,r,20)
    cylinder(g,0x5e513c,x,y+.036,z,r-.07,.014,r-.07,20)
    for(let i=0;i<10;i++){
      const a=TAU*i/10
      rod(g,lead,[x+r*.33*cos(a),y+.061,z+r*.33*sin(a)],[x+(r-.09)*cos(a),y+.061,z+(r-.09)*sin(a)],.017)
    }
  }
  for(let [x,z,yaw] of [[-91.4,27.4,0],[-85.6,27.4,0],[-31.3,152,PI],[9,95.7,PI]]){
    const b=new T.Group();b.position.set(x,deckY(x,z)??0,z);b.rotation.y=yaw;g.add(b)
    for(let j=0;j<5;j++){
      box(b,wood,0,.47,-.26+j*.116,2.46,.062,.096)
      if(j!==4)box(b,wood,0,.64+j*.109,-.26-j*.017,2.46,.091,.061)
    }
    for(let j of [-1,1]){
      box(b,lead,.89*j,.232,.06,.09,.485,.27)
      box(b,steel,.89*j,.512,-.267,.071,.968,.094).rotation.x=-.11
    }
  }
  for(let [x,z] of [[-120,30.6],[-120,37.8],[-28.1,136.3],[-28.1,138.44]]){
    const y=ground(x,z)
    if(z>130){
      box(g,0xe1dfd7,x,y+.29,z,1.21,.58,1.61)
      box(g,0x51493a,x,y+.584,z,1.11,.023,1.51)
    }else{
      cylinder(g,sand,x,y,z,.502,.476,.657,18);cylinder(g,0x51493a,x,y+.47,z,.62,.031)
    }
    for(let k=0;k<14;k++){
      const a=k*2.3999,l=Math.sqrt(k/14)*.56
      ball(g,k%3?0x436a38:0x638746,x+l*cos(a),y+.577,z+l*sin(a),.207,.196)
      for(let j=0;j<2;j++){
        const q=a+j*2.2
        ball(g,k%3?0xda625b:0xe4b7c5,x+l*cos(a)+.11*sin(q),y+.757,z+l*sin(a)+.113*cos(q),.054,.043)
      }
    }
  }
}
