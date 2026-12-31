// Zones modelled in Blender. The pack holds geometry and baked sky visibility;
// this file gives every material its maps, colour and shader family.
import * as T from 'three'

// name: [shader family, linear colour or gain, colour map, normal map, ARM map]
const finish={
  mj_wall:[0,[1.06,1.02,.95],'mj_wall','mj_wall_n','mj_wall_arm'],
  mj_panel:[0,[1.12,1.1,1.05],'mj_panel','mj_panel_n'],
  mj_paver:[9,[.98,.96,.92],'mj_paver','mj_paver_n'],
  mj_path:[9,[.98,.95,.9],'mj_paver','mj_paver_n'],
  mj_court:[9,[.93,.9,.85],'mj_paver','mj_paver_n'],
  mj_lattice:[9,[.92,1.02,.84],'mj_lattice','mj_lattice_n'],
  granite:[9,[.93,.91,.87],'mj_panel','mj_panel_n'],
  dressed:[17,[.47,.44,.385]],render:[0,[.44,.41,.35]],
  grass:[3,[.84,1.67,.67],'grass','lawn_n'],
  soil:[9,[.86,.74,.62],'grass','lawn_n'],
  asphalt:[4,[1.19,1.125,1.086],'asphalt','road_n','road_arm'],
  pebble:[9,[2.1,2,1.8],'asphalt','road_n'],
  chalk:[26,[.7,.7,.68]],yellow:[26,[.7,.45,.08]],redway:[24,[.26,.1,.07]],nosing:[9,[.2,.19,.17]],
  steel:[10,[.035,.037,.04]],iron:[10,[.02,.02,.022]],alu:[10,[.45,.46,.46]],lampgold:[10,[.18,.11,.04]],
  gutter:[10,[.13,.15,.135]],downpipe:[10,[.36,.34,.31]],roofing:[10,[.27,.295,.26]],membrane:[0,[.62,.64,.66]],
  glass:[5,[.022,.026,.03]],glass_film:[5,[.03,.06,.085]],glass_lit:[5,[.1,.11,.1]],glass_violet:[5,[.075,.055,.13]],
  dark:[0,[.012,.012,.012]],lamp:[0,[.9,.85,.7]],
  bronze:[17,[.1,.085,.055]],patina:[17,[.05,.16,.13]],plaque:[17,[.13,.12,.09]],
  elephant:[0,[1.5,1.45,1.3],'mj_patina','mj_patina_n'],tusk:[0,[.06,.065,.06]],
  rock:[0,[.13,.12,.105]],oldstone:[17,[.33,.31,.27]],polished:[25,[.02,.024,.022]],water:[25,[.03,.045,.04]],
  plank:[22,[.24,.12,.06]],
  bark:[7,[.46,.42,.36],'bark'],twig:[7,[.42,.36,.28],'bark'],pinebark:[7,[.62,.4,.27],'bark'],leafcore:[0,[.035,.05,.018]],
  leaf_ginkgo:[6,[1,1,1],'leaf_ginkgo'],leaf_pine:[6,[1,1,1],'leaf_pine'],
  leaf_broad:[6,[1,1,1],'leaf_broad'],leaf_hedge:[6,[1,1,1],'leaf_hedge']
}
export const zoneMaps=[...new Set(Object.values(finish).flatMap(f=>f.slice(2)))]
const made=new Map()
function material(name,maps){
  if(!made.has(name)){
    if(!finish[name])throw Error('Unknown finish '+name)
    const [kind,colour,map,normal,arm]=finish[name]
    const m=new T.MeshLambertMaterial({color:new T.Color(...colour),map:maps[map]??null,side:T.DoubleSide,alphaTest:kind===6?.37:0})
    Object.assign(m.userData,{kind,detail:maps[normal],arm:maps[arm]})
    made.set(name,m)
  }
  return made.get(name)
}
// Vertex colour multiplies the albedo, so baked visibility is eased towards white.
const light=v=>.34+.66*Math.min(1,v*1.12)**.75
export function addZone(scene,zone,maps){
  for(const {name,geometry} of zone.meshes){
    const sky=geometry.attributes.sky,tint=new Float32Array(sky.count*3)
    for(let i=0;i<sky.count;i++)tint.fill(light(sky.getX(i)),i*3,i*3+3)
    geometry.setAttribute('color',new T.BufferAttribute(tint,3))
    geometry.deleteAttribute('sky')
    const mesh=new T.Mesh(geometry,material(name,maps))
    mesh.name='zone:'+name;mesh.castShadow=mesh.receiveShadow=true
    scene.add(mesh)
  }
  const plane=new T.PlaneGeometry(1,1),at=new T.Object3D(),shade=new T.Color()
  for(const {name,cards} of zone.leaves){
    // Instances are grouped by place, which keeps the cost of dense foliage local.
    const cells=new Map()
    for(const card of cards){
      const key=Math.floor(card[0]/32)+','+Math.floor(card[2]/32)
      if(!cells.has(key))cells.set(key,[])
      cells.get(key).push(card)
    }
    for(const batch of cells.values()){
      const mesh=new T.InstancedMesh(plane,material(name,maps),batch.length)
      batch.forEach(([x,y,z,w,h,turn,tilt,gain],i)=>{
        at.position.set(x,y,z);at.rotation.set(tilt,turn,.22*Math.sin(turn*3),'YXZ');at.scale.set(w,h,1);at.updateMatrix()
        mesh.setMatrixAt(i,at.matrix);mesh.setColorAt(i,shade.setScalar(gain))
      })
      mesh.castShadow=mesh.receiveShadow=true
      scene.add(mesh)
    }
  }
}
