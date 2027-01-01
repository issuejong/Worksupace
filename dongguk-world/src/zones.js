// Zones modelled in Blender. The pack holds geometry and baked sky visibility;
// this file gives every material its maps, colour and shader family.
import * as T from 'three'

// name: [shader family, linear colour or gain, colour map, normal map, ARM map]
const finish={
  mj_wall:[0,[1.06,1.02,.95],'mj_wall','mj_wall_n','mj_wall_arm'],
  mj_panel:[0,[1.42,1.40,1.36],'mj_panel','mj_panel_n'],
  mj_paver:[9,[1.12,1.07,.96],'mj_paver','mj_paver_n'],
  mj_path:[9,[1.12,1.06,.94],'mj_paver','mj_paver_n'],
  mj_court:[9,[.93,.9,.85],'mj_paver','mj_paver_n'],
  mj_lattice:[9,[.44,.51,.33],'mj_lattice','mj_lattice_n'],
  granite:[9,[.93,.91,.87],'mj_panel','mj_panel_n'],
  dressed:[17,[.47,.44,.385]],render:[0,[.44,.41,.35]],
  grass:[3,[.80,1.32,.46],'grass','lawn_n'],
  soil:[9,[.86,.74,.62],'grass','lawn_n'],
  asphalt:[4,[1.19,1.125,1.086],'asphalt','road_n','road_arm'],
  pebble:[9,[2.1,2,1.8],'asphalt','road_n'],
  chalk:[26,[.7,.7,.68]],yellow:[26,[.7,.45,.08]],redway:[24,[.26,.1,.07]],nosing:[9,[.2,.19,.17]],
  steel:[10,[.035,.037,.04]],greysteel:[10,[.15,.155,.16]],iron:[10,[.02,.02,.022]],alu:[10,[.45,.46,.46]],lampgold:[10,[.18,.11,.04]],
  gutter:[10,[.13,.15,.135]],downpipe:[10,[.36,.34,.31]],roofing:[10,[.27,.295,.26]],membrane:[0,[.62,.64,.66]],
  glass:[5,[.022,.026,.03]],glass_film:[5,[.03,.06,.085]],glass_lit:[5,[.1,.11,.1]],glass_violet:[5,[.075,.055,.13]],
  dark:[0,[.012,.012,.012]],lamp:[0,[.9,.85,.7]],
  bronze:[17,[.1,.085,.055]],patina:[17,[.05,.16,.13]],plaque:[17,[.13,.12,.09]],
  elephant:[0,[1.5,1.45,1.3],'mj_patina','mj_patina_n'],tusk:[0,[.06,.065,.06]],
  rock:[31,[.185,.178,.165]],oldstone:[17,[.33,.31,.27]],polished:[25,[.02,.024,.022]],water:[25,[.03,.045,.04]],
  plank:[22,[.24,.12,.06]],darkplank:[22,[.095,.062,.045]],brownwood:[22,[.17,.07,.045]],decking:[22,[.40,.19,.125]],
  bark:[7,[.46,.42,.36],'bark'],twig:[7,[.42,.36,.28],'bark'],pinebark:[7,[.52,.42,.34],'bark'],leafcore:[0,[.72,.74,.66],'mass_broad'],pinecore:[0,[1.05,1.08,.8],'mass_pine'],
  whitestone:[18,[.60,.57,.51]],concrete:[19,[.40,.38,.35]],glass_blind:[5,[.10,.115,.055]],roofbrown:[0,[.115,.075,.06]],
  whitewall:[18,[.70,.69,.66]],panel_grey:[18,[.42,.41,.39]],glass_teal:[5,[.055,.19,.18]],frosted:[5,[.27,.35,.34]],
  roofdeck:[0,[.30,.29,.27]],roofwhite:[0,[.55,.55,.54]],roofblue:[10,[.075,.22,.42]],roofpale:[10,[.36,.46,.52]],roofleaf:[0,[.78,.56,.62],'mass_broad'],
  hill:[8,[0,0,0]],far0:[8,[.62,0,0]],far1:[8,[.76,0,0]],far2:[8,[.86,0,0]],townfloor:[4,[1.12,1.10,1.04],'asphalt','road_n'],
  town0:[15,[.52,.49,.44]],town1:[15,[.60,.59,.56]],town2:[15,[.36,.27,.21]],town3:[15,[.44,.44,.43]],town4:[15,[.66,.62,.54]],town5:[15,[.33,.35,.37]],
  townroof0:[0,[.10,.20,.13]],townroof1:[0,[.30,.30,.29]],
  seoultower:[0,[.60,.60,.58]],towerglass:[0,[.10,.12,.14]],towerred:[0,[.42,.12,.08]],
  wood:[9,[.40,.40,.26],'grass','lawn_n'],trail:[9,[.95,.80,.60],'grass','lawn_n'],
  retain:[9,[1.38,1.72,2.5],'granite','wall_n'],redpave:[9,[1.30,.80,.62],'mj_paver','mj_paver_n'],slab:[9,[1.75,2.0,2.4],'walkway','walkway_n'],
  stepstone:[9,[1.15,1.10,1.0],'mj_paver','mj_paver_n'],bench:[9,[.62,.58,.52],'mj_panel','mj_panel_n'],cobble:[9,[1.25,1.22,1.15],'mj_lattice','mj_lattice_n'],
  setts:[9,[.86,.85,.82],'mj_paver','mj_paver_n'],emerald:[25,[.018,.28,.19]],scooterseat:[0,[.03,.03,.032]],
  checker:[29,[.335,.285,.275],'mj_panel','mj_panel_n'],flagstone:[23,[.42,.40,.37]],playground:[9,[1.12,1.13,1.14],'walkway','road_n'],sand:[24,[.42,.35,.25]],
  turf:[3,[.17,.54,.42],'grass','lawn_n'],track:[24,[.33,.095,.055]],brickwall:[12,[1.73,1.11,.96],'brick','brick_n'],tile:[0,[.10,.105,.115]],roofgreen:[0,[.12,.27,.21]],
  railblue:[10,[.085,.22,.34]],peach:[0,[.62,.45,.34]],louvre:[0,[.52,.33,.11]],louvre_lilac:[0,[.40,.24,.42]],metalpanel:[25,[.42,.40,.37]],
  solar:[25,[.012,.018,.045]],darkgranite:[25,[.045,.05,.055]],terracotta:[0,[.42,.13,.06]],brickdark:[0,[.16,.075,.05]],
  rampway:[9,[1.02,1.03,1.05],'asphalt','wall_n'],cement:[9,[1.75,1.80,1.85],'walkway','walkway_n'],rosy:[0,[.52,.31,.24]],ochre:[0,[.30,.17,.075]],darkbrick:[12,[.95,.62,.56],'brick','brick_n'],
  sandpanel:[18,[.47,.40,.31]],ribbed:[20,[.66,.67,.68]],ivorytile:[9,[2.6,2.85,3.3],'walkway','wall_n'],mint:[0,[.55,.62,.58]],redpanel:[0,[.30,.03,.03]],yellowtile:[9,[2.7,2.5,1.9],'walkway','wall_n'],
  fadedwhite:[26,[.52,.50,.46]],poemstone:[31,[.43,.385,.31]],basalt:[31,[.20,.195,.19]],quarry:[31,[.29,.29,.285]],ledgestone:[30,[.40,.375,.33]],riverstone:[33,[.40,.35,.29]],creamledge:[30,[.70,.61,.46]],hedgecore:[0,[.62,.74,.44],'mass_broad'],
  charcoal:[18,[.075,.078,.082]],greygranite:[18,[.17,.172,.17]],greystone:[18,[.40,.40,.38]],beigepanel:[18,[.52,.48,.40]],palepanel:[18,[.58,.565,.52]],orange:[0,[.62,.20,.035]],
  vermilion:[0,[.40,.045,.028]],gymorange:[0,[.52,.058,.026]],framebrown:[0,[.20,.135,.10]],shingle:[0,[.20,.105,.065]],gilt:[10,[.66,.42,.10]],keystone:[0,[.33,.335,.32]],taupe:[0,[.25,.235,.21]],foam:[0,[.58,.66,.68]],sheeting:[0,[.80,.82,.78]],lilac:[0,[.20,.14,.235]],palelime:[0,[.36,.44,.30]],jade:[0,[.030,.17,.125]],jadedark:[0,[.012,.085,.055]],dancheong:[0,[.12,.17,.10]],latticework:[0,[.55,1.9,1.5],'mj_lattice'],limeline:[0,[.42,.41,.38]],
  safetynet:[0,[.10,.34,.24]],rustpost:[0,[.22,.075,.045]],tarp:[0,[.03,.12,.42]],polycarbonate:[5,[.07,.075,.075]],gateblue:[0,[.035,.20,.30]],
  turfdark:[3,[.115,.37,.31],'grass','lawn_n'],fencegreen:[0,[.02,.17,.10]],netting:[0,[.6,.6,.6]],playgreen:[24,[.05,.20,.12]],seatyellow:[0,[.60,.42,.10]],seatblue:[0,[.12,.24,.52]],
  towndark:[0,[.085,.085,.09]],tank:[0,[.55,.42,.12]],
  carpaint:[32,[1,1,1]],carglass:[32,[.016,.020,.023]],tyre:[0,[.022,.022,.023]],headlight:[25,[.80,.82,.84]],brakelight:[25,[.42,.02,.015]],
  markred:[0,[.72,.075,.022]],markorange:[0,[.80,.22,.030]],whitegranite:[17,[.50,.49,.465]],creamwall:[0,[.60,.53,.41]],ochrewall:[0,[.55,.29,.075]],bluepanel:[25,[.016,.15,.32]],palegreen:[18,[.57,.62,.40]],playgrey:[24,[.17,.19,.23]],
  boardgrey:[0,[.145,.128,.118]],tilewall:[9,[2.05,2.2,2.35],'mj_panel','mj_panel_n'],exposed:[19,[.52,.50,.455]],channel:[20,[.20,.42,.38]],panel_white:[18,[.74,.74,.72]],soffit:[18,[.60,.59,.56]],roofrust:[0,[.36,.14,.10]],roofrose:[0,[.45,.27,.22]],banner:[0,[.10,.07,.20]],cloth:[0,[.72,.72,.70]],
  leafdark:[28,[.62,.66,.44],'mass_broad'],pinedark:[28,[.62,.66,.44],'mass_pine'],
  leaf_ginkgo:[6,[1.08,1.1,1.04],'leaf_ginkgo'],leaf_pine:[6,[1.95,1.95,1.3],'leaf_pine'],
  leaf_broad:[6,[1,1,1],'leaf_broad'],leaf_hedge:[6,[.92,.98,.74],'leaf_hedge']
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
const mix=([x,y,z])=>{const v=Math.sin(x*127.1+y*311.7+z*74.7)*43758.5453;return v-Math.floor(v)}
export function addZone(scene,zone,maps){
  for(const {name,geometry} of zone.meshes){
    const mesh=new T.Mesh(geometry,material(name,maps))
    mesh.name='zone:'+name;mesh.castShadow=mesh.receiveShadow=zone.zone!=='around'
    scene.add(mesh)
  }
  const plane=new T.PlaneGeometry(1,1),at=new T.Object3D(),shade=new T.Color()
  // Things that stand in many places are drawn from one set of meshes.
  for(const {meshes,places} of zone.props)(scene.userData.herds??=[]).push({places,meshes:meshes.map(({name,geometry})=>{
    const mesh=new T.Mesh(geometry,material(name,maps))
    mesh.name='prop:'+name;mesh.castShadow=mesh.receiveShadow=true;mesh.updateMatrixWorld()
    return mesh
  })})
  for(const {name,cards} of zone.leaves){
    // Instances are grouped by place, which keeps the cost of dense foliage local.
    const cells=new Map()
    for(const card of cards){
      const key=Math.floor(card[0]/32)+','+Math.floor(card[2]/32)
      if(!cells.has(key))cells.set(key,[])
      cells.get(key).push(card)
    }
    for(const batch of cells.values()){
      // The renderer thins far batches by drawing fewer instances, so any prefix must cover the crown.
      batch.sort((a,b)=>mix(a)-mix(b))
      const mesh=new T.InstancedMesh(plane,material(name,maps),batch.length)
      batch.forEach(([x,y,z,w,h,turn,tilt,gain],i)=>{
        at.position.set(x,y,z);at.rotation.set(-tilt,turn,Math.sin(x*37+z*91)*.8,'YXZ');at.scale.set(w,h,1);at.updateMatrix()
        mesh.setMatrixAt(i,at.matrix);mesh.setColorAt(i,shade.setScalar(gain))
      })
      mesh.castShadow=mesh.receiveShadow=true
      scene.add(mesh)
    }
  }
}
