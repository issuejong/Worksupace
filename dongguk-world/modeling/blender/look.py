"""Preview materials and calibrated cameras, used only to compare the model with photographs."""
import math
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ASSETS = Path(__file__).resolve().parents[2] / 'public/assets'
FLAT = dict(steel=(.035, .037, .04), glass=(.02, .028, .035), glass_film=(.03, .06, .085), glass_lit=(.10, .11, .10), glass_violet=(.075, .055, .13),
            dark=(.012, .012, .012), roofing=(.27, .295, .26), gutter=(.13, .15, .135), downpipe=(.36, .34, .31), membrane=(.62, .64, .66),
            alu=(.45, .46, .46), lamp=(.9, .85, .7), dressed=(.47, .44, .385), render=(.44, .41, .35), granite=(.45, .44, .41))
MAPS = dict(mj_wall=('mj_wall', 'mj_wall_n'), mj_panel=('mj_panel', 'mj_panel_n'), mj_paver=('mj_paver', 'mj_paver_n'), mj_path=('mj_paver', 'mj_paver_n'),
            mj_court=('mj_paver', 'mj_paver_n'), leafcore=('mass_broad', 'lawn_n'), pinecore=('mass_pine', 'lawn_n'), mj_lattice=('mj_lattice', 'mj_lattice_n'), grass=('grass', 'lawn_n'), asphalt=('asphalt', 'road_n'))


LEAVES = ('leaf_ginkgo', 'leaf_pine', 'leaf_broad', 'leaf_hedge')
FLAT.update(bronze=(.10, .085, .055), patina=(.05, .16, .13), elephant=(.20, .215, .20), tusk=(.06, .065, .06), rock=(.13, .12, .105), soil=(.11, .085, .05), pebble=(.22, .21, .19),
            water=(.03, .045, .04), oldstone=(.33, .31, .27), polished=(.02, .024, .022), plank=(.24, .12, .06), iron=(.02, .02, .022), lampgold=(.18, .11, .04), plaque=(.13, .12, .09),
            chalk=(.7, .7, .68), yellow=(.7, .45, .08), redway=(.26, .10, .07), nosing=(.2, .19, .17), bark=(.12, .09, .065), twig=(.13, .10, .075), pinebark=(.20, .11, .07), leafcore=(.035, .05, .018))


def image(name, data=False):
    im = bpy.data.images.load(str(ASSETS / (name + '.webp')), check_existing=True)
    if data:
        im.colorspace_settings.name = 'Non-Color'
    return im


def dress():
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        n, l = m.node_tree.nodes, m.node_tree.links
        b = n.get('Principled BSDF')
        if b is None:
            continue
        if m.name in MAPS:
            colour, normal = MAPS[m.name]
            uv = n.new('ShaderNodeUVMap')
            flip = n.new('ShaderNodeMapping')
            flip.inputs['Scale'].default_value = (1, -1, 1)
            l.new(uv.outputs[0], flip.inputs[0])
            t = n.new('ShaderNodeTexImage'); t.image = image(colour)
            l.new(flip.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs['Base Color'])
            q = n.new('ShaderNodeTexImage'); q.image = image(normal, True)
            nm = n.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = 1.
            l.new(flip.outputs[0], q.inputs[0]); l.new(q.outputs[0], nm.inputs[1]); l.new(nm.outputs[0], b.inputs['Normal'])
            b.inputs['Roughness'].default_value = .85
        elif m.name in LEAVES:
            uv = n.new('ShaderNodeUVMap')
            flip = n.new('ShaderNodeMapping'); flip.inputs['Scale'].default_value = (1, -1, 1)
            t = n.new('ShaderNodeTexImage'); t.image = image(m.name)
            l.new(uv.outputs[0], flip.inputs[0]); l.new(flip.outputs[0], t.inputs[0])
            l.new(t.outputs[0], b.inputs['Base Color']); l.new(t.outputs[1], b.inputs['Alpha'])
            b.inputs['Roughness'].default_value = .8
        elif m.name in FLAT:
            b.inputs['Base Color'].default_value = (*FLAT[m.name], 1)
            glossy = m.name.startswith('glass')
            b.inputs['Roughness'].default_value = .08 if glossy else .75
            if glossy:
                b.inputs['IOR'].default_value = 1.6


def sun(azimuth, altitude, strength=3.2):
    """azimuth is degrees clockwise from true north. The plaza axis (+z) points to 197.7 degrees."""
    a = math.radians(azimuth - 197.656)
    # Direction towards the sun in model space: +z is south-south-west, +x is east-south-east.
    h = math.cos(math.radians(altitude))
    x, z, y = -math.sin(a) * h, math.cos(a) * h, math.sin(math.radians(altitude))
    ob = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    ob.data.energy, ob.data.angle = strength, math.radians(.6)
    ob.rotation_euler = Vector((x, -z, y)).to_track_quat('Z', 'Y').to_euler()
    bpy.context.scene.collection.objects.link(ob)
    w = bpy.context.scene.world or bpy.data.worlds.new('World')
    bpy.context.scene.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.50, .66, .90, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = .75


def camera(pos, yaw, pitch, roll, focal, width, height, shift=(0, 0)):
    """yaw: degrees from +z towards +x (east). focal and shift in pixels of the source photograph."""
    ob = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
    y, p = math.radians(yaw), math.radians(pitch)
    f = Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p)))
    q = f.to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(roll), 4, 'Z')
    ob.matrix_world = Matrix.Translation((pos[0], -pos[2], pos[1])) @ q
    c = ob.data
    c.sensor_width, c.sensor_fit = 36, 'HORIZONTAL'
    c.lens = focal / width * 36
    c.shift_x, c.shift_y = -shift[0] / width, shift[1] / width
    c.clip_end = 2000
    s = bpy.context.scene
    s.collection.objects.link(ob)
    s.camera = ob
    s.render.resolution_x, s.render.resolution_y = width, height
    return ob
