"""Pack the Blender models of one zone for the web.

  blender -b --factory-startup -P modeling/blender/build.py -- plaza

Every zone is a list of modules with a build(). Meshes are grouped by material, sky visibility
is baked per corner with Cycles, and the result is written as quantised, delta-coded streams.
src/pack.js reads the file. Leaf cards travel as instances instead of triangles."""
import gzip
import importlib
import json
import math
import os
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy
import numpy as np

from kit import MATERIALS, Walk, weld

ASSETS = HERE.parents[1] / 'public/assets'
ZONES = dict(plaza=('myeongjin', 'plaza', 'monuments', 'flora'), around=('around',), center=('bongwan', 'lawhall'),
             ground=('terrain', 'woods', 'marks', 'town'), south=('library', 'science', 'engineering', 'wonheung', 'passages:build_south'), north=('info', 'student', 'haklim', 'manhae', 'passages:build_north'), east=('hyehwa', 'social', 'culture', 'temple', 'gates', 'stadium', 'passages:build_east'))
REACH = 4.5                                       # metres that count towards sky visibility
LIMIT = 65000                                     # vertices per mesh, so indices stay 16 bit
DRAFT = 'DRAFT' in os.environ                     # skip the light pass while shaping a model


def corners(ob):
    """Triangle corners of one object as arrays: position, normal, uv and the way to the middle of a flat face."""
    me = ob.data
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    loops, poly = np.empty(n * 3, 'i4'), np.empty(n, 'i4')
    me.loop_triangles.foreach_get('loops', loops)
    me.loop_triangles.foreach_get('polygon_index', poly)
    co = np.empty(len(me.vertices) * 3, 'f4')
    me.vertices.foreach_get('co', co)
    vi, nrm = np.empty(len(me.loops), 'i4'), np.empty(len(me.loops) * 3, 'f4')
    me.loops.foreach_get('vertex_index', vi)
    me.corner_normals.foreach_get('vector', nrm)
    uv = np.zeros(len(me.loops) * 2, 'f4')
    if me.uv_layers:
        me.uv_layers[0].data.foreach_get('uv', uv)
    mid, smooth = np.empty(len(me.polygons) * 3, 'f4'), np.empty(len(me.polygons), '?')
    me.polygons.foreach_get('center', mid)
    me.polygons.foreach_get('use_smooth', smooth)
    M = np.array(ob.matrix_world, 'f4')
    p = co.reshape(-1, 3)[vi[loops]] @ M[:3, :3].T + M[:3, 3]
    c = mid.reshape(-1, 3)[np.repeat(poly, 3)] @ M[:3, :3].T + M[:3, 3]
    q = nrm.reshape(-1, 3)[loops] @ np.linalg.inv(M[:3, :3])
    q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9)
    t = uv.reshape(-1, 2)[loops]
    return p, q, np.column_stack([t[:, 0], 1 - t[:, 1]]), np.where(np.repeat(smooth[poly], 3)[:, None], 0, c - p)


def visibility(points, normals, samples=64):
    """Unoccluded share of the hemisphere above each point, measured on tiny probe triangles."""
    n = len(points)
    a = np.where(np.abs(normals[:, 2:]) < .9, (0, 0, 1), (1, 0, 0))
    u = np.cross(a, normals)
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    v = np.cross(normals, u)
    e = 4e-4
    verts = np.stack([points + u * e, points + v * e, points - (u + v) * e], 1).reshape(-1, 3)
    me = bpy.data.meshes.new('probe')
    me.vertices.add(n * 3)
    me.vertices.foreach_set('co', verts.astype('f4').ravel())
    me.loops.add(n * 3)
    me.loops.foreach_set('vertex_index', np.arange(n * 3, dtype='i4'))
    me.polygons.add(n)
    me.polygons.foreach_set('loop_start', np.arange(0, n * 3, 3, dtype='i4'))
    me.update()
    layer = me.color_attributes.new('ao', 'FLOAT_COLOR', 'CORNER')
    me.color_attributes.active_color = layer
    ob = bpy.data.objects.new('probe', me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(bpy.data.materials.new('probe'))
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('CUDA',):                       # OptiX kernels fail to load on this Pascal card
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            for d in prefs.devices:
                d.use = d.type == kind
            if any(d.use for d in prefs.devices):
                s.cycles.device = 'GPU'
                break
        except TypeError:
            pass
    s.cycles.samples = samples
    s.cycles.use_denoising = False
    s.world = s.world or bpy.data.worlds.new('World')
    s.world.light_settings.distance = REACH
    s.render.bake.target = 'VERTEX_COLORS'
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type='AO')
    out = np.empty(n * 12, 'f4')
    me.color_attributes['ao'].data.foreach_get('color', out)
    bpy.data.objects.remove(ob)
    return out.reshape(n, 3, 4)[:, :, 0].mean(1)


def words(a):
    """Delta, zigzag and byte-plane coding. gzip does the rest."""
    d = np.diff(a.astype('i4'), prepend=0).astype('i2')
    z = ((d << 1) ^ (d >> 15)).astype('u2')
    return (z & 255).astype('u1').tobytes() + (z >> 8).astype('u1').tobytes()


def octets(a):
    d = np.diff(a.astype('i4'), prepend=0).astype('i1')
    return ((d << 1) ^ (d >> 7)).astype('u1').tobytes()


def scale(a, box=None):
    lo, hi = box or (a.min(0), a.max(0))
    span = np.maximum(hi - lo, 1e-6)
    return np.rint((a - lo) / span * 65535).astype('u2'), [round(float(v), 5) for v in (*lo, *span)]


def split(p):
    """Triangle groups that stay below the vertex limit, cut across the longest side."""
    todo, done = [np.arange(len(p) // 3)], []
    while todo:
        t = todo.pop()
        if len(t) * 3 <= LIMIT * 1.4:
            done.append(t)
            continue
        c = p.reshape(-1, 3, 3)[t].mean(1)
        k = int(np.argmax(np.ptp(c, axis=0)))
        o = np.argsort(c[:, k], kind='stable')
        todo += [np.sort(t[o[:len(t) // 2]]), np.sort(t[o[len(t) // 2:]])]
    return done


def streams(groups, meshes, body, shared=True):
    """Append the vertex and index streams of every material and describe them in meshes. Materials share one
    lattice, so that corners which meet stay together after rounding."""
    tris = 0
    lattice = (np.min([g[0].min(0) for g in groups.values()], 0), np.max([g[0].max(0) for g in groups.values()], 0)) if shared else None
    for name, (p, q, t, ao) in sorted(groups.items()):
        for part in split(p):
            i = (part[:, None] * 3 + np.arange(3)).ravel()
            P, box = scale(p[i], lattice)
            T, tile = scale(t[i])
            N = np.rint(q[i] * 127).astype('i1')
            A = np.rint(np.clip(ao[i], 0, 1) * 255).astype('u1')
            key = np.column_stack([P.astype('i4'), T.astype('i4'), N.astype('i4'), A.astype('i4')])
            _, first, inverse = np.unique(key, axis=0, return_index=True, return_inverse=True)
            order = np.argsort(first)                      # keep the modelling order, it compresses well
            rank = np.empty(len(order), 'i4')
            rank[order] = np.arange(len(order))
            use, idx = first[order], rank[inverse.ravel()]
            assert len(use) <= 65535, name
            meshes.append(dict(name=name, vertices=len(use), indices=len(idx), box=box, uv=tile))
            for k in range(3):
                body.append(words(P[use, k]))
            for k in range(3):
                body.append(octets(N[use, k]))
            for k in range(2):
                body.append(words(T[use, k]))
            body.append(octets(A[use]))
            body.append(words(idx))
            tris += len(idx) // 3
    return tris


def pack(zone, groups, cards, signs, props):
    info, body = dict(version=1, zone=zone, meshes=[], leaves=[], props=[], signs=signs), []
    tris = streams(groups, info['meshes'], body, zone != 'around')      # the hills reach too far for one lattice
    for name, c in sorted(cards.items()):
        c = np.array(c, 'f8')
        c = c[np.lexsort((np.floor(c[:, 2] / 6), np.floor(c[:, 0] / 6)))]
        P, box = scale(c[:, :3])
        size = float(c[:, 3:5].max())
        info['leaves'].append(dict(name=name, count=len(c), box=box, size=round(size, 4)))
        for k in range(3):
            body.append(words(P[:, k]))
        body.append(np.rint(c[:, 3] / size * 255).astype('u1').tobytes())
        body.append(np.rint(c[:, 4] / size * 255).astype('u1').tobytes())
        body.append(np.rint(np.mod(c[:, 5], math.tau) / math.tau * 256).astype('i4').astype('u1').tobytes())
        body.append(np.rint(np.clip(c[:, 6], -1.6, 1.6) / 1.6 * 127).astype('i1').tobytes())
        body.append(np.rint(np.clip(c[:, 7], 0, 2) * 127.5).astype('u1').tobytes())
    for name, (parts, places) in sorted(props.items()):
        # A thing that stands in many places: its own meshes once, then where each copy goes.
        c = np.array(places, 'f8')
        c = c[np.lexsort((np.floor(c[:, 2] / 6), np.floor(c[:, 0] / 6)))]
        P, box = scale(c[:, :3])
        meshes = []
        n = streams(parts, meshes, body)
        info['props'].append(dict(name=name, meshes=meshes, count=len(c), box=box))
        for k in range(3):
            body.append(words(P[:, k]))
        body.append(np.rint(np.mod(c[:, 3], math.tau) / math.tau * 256).astype('i4').astype('u1').tobytes())
        for k in range(4, 8):                              # size and tint
            body.append(np.rint(np.clip(c[:, k], 0, 2) * 127.5).astype('u1').tobytes())
        tris += n * len(c)
        print(f'PROP {name}: {n} triangles x {len(c)}')
    head = json.dumps(info, separators=(',', ':'), ensure_ascii=False).encode()
    head += b' ' * (-len(head) % 4)
    raw = len(head).to_bytes(4, 'little') + head + b''.join(body)
    out = ASSETS / (zone + '.bin')
    out.write_bytes(gzip.compress(raw, 9, mtime=0))
    leaves = sum(len(c) for c in cards.values())
    print(f'PACK {zone}: {len(info["meshes"])} meshes, {tris} triangles, {leaves} leaf cards, {len(raw) / 1e6:.2f} -> {out.stat().st_size / 1e6:.2f} MB')


def survey(zone, walk):
    """Walking surfaces, obstacles and map shapes as src/<zone>.json, in centimetre steps."""
    n = lambda v: int(round(v * 100))
    verts = {}
    spot = lambda p: verts.setdefault(tuple(n(c) for c in p), len(verts))
    mesh = lambda faces: [i for t in faces for i in map(spot, t)]
    flat = lambda pts: [n(c) for p in pts for c in p]
    data = dict(floors=mesh(walk.floors), banks=mesh(walk.banks))
    data = dict(points=[c for p in verts for c in p], **data, posts=flat(walk.posts), walls=[[n(top), *flat(w)] for top, w in walk.walls],
                plan=[dict(kind=k, pts=flat(p)) for k, p in walk.plan])
    out = HERE.parents[1] / 'src' / (zone + '.json')
    out.write_text(json.dumps(data, separators=(',', ':')) + '\n', encoding='utf8', newline='\n')
    print(f'WALK {zone}: {len(walk.floors)} floors, {len(walk.banks)} banks, {len(walk.posts)} posts, {len(walk.walls)} walls, {out.stat().st_size // 1024} KB')


def stairs():
    """Middle lines of all stairs for tests/stairs.test.js, which walks every one of them."""
    import layout
    rows = [dict(name=s['name'], width=s['width'], middle=s['rail'] in ('middle', 'all'), line=[[round(c, 2) for c in p] for p in s['line']]) for s in layout.STEPS]
    (HERE.parents[1] / 'tests/stairs.json').write_text('[\n' + ',\n'.join(json.dumps(r, separators=(',', ':')) for r in rows) + '\n]\n', encoding='utf8', newline='\n')


def build(zone):
    start = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATERIALS.clear()
    cards, obs, walk, bake, signs, places = {}, [], Walk(), False, [], {}
    for name in ZONES[zone]:
        name, _, part = name.partition(':')
        made = getattr(importlib.import_module(name), part or 'build')()
        for mat, c in getattr(made, 'cards', {}).items():
            cards.setdefault(mat, []).extend(c)
        obs += made.objects(name) + made.extra
        walk.merge(made.walk)
        bake |= made.bake
        signs += made.signs
        for prop, spots in made.places.items():
            places.setdefault(prop, []).extend(spots)
    bpy.context.view_layer.update()
    groups = {}
    for ob in obs:
        groups.setdefault(ob.data.materials[0].name, []).append(corners(ob))
    groups = {k: [np.concatenate(a) for a in zip(*v)] for k, v in groups.items()}
    print('MODEL', round(time.time() - start, 1), 's')
    groups = light(groups, start) if bake else {k: (upright(p), upright(q), t, np.ones(len(p))) for k, (p, q, t, _) in groups.items()}
    pack(zone, groups, cards, signs, {name: (template(name, start), spots) for name, spots in places.items()})
    if walk.floors or walk.plan:
        survey(zone, walk)
    if zone == 'ground':
        stairs()
    print('DONE', round(time.time() - start, 1), 's')


def template(name, start):
    """Meshes of one repeated thing, lit as if it stood alone on open ground."""
    import props
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    made = props.MAKE[name]()
    groups, tone = {}, {}
    for ob in made.objects(name) + made.extra:
        mat = ob.data.materials[0].name
        if mat in props.ROUND:
            weld(ob).data.shade_smooth()
            if mat == 'carpaint':
                ob.data.set_sharp_from_angle(angle=.62)
        groups.setdefault(mat, []).append(corners(ob))
        if mat in made.tones:
            tone[mat] = np.repeat(np.array(made.tones[mat]), 6)
            bpy.data.objects.remove(ob)               # leaves are too thin to measure
    me = bpy.data.meshes.new('floor')
    me.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)])
    bpy.context.scene.collection.objects.link(bpy.data.objects.new('floor', me))
    bpy.context.view_layer.update()
    groups = {k: [np.concatenate(a) for a in zip(*v)] for k, v in groups.items()}
    leaves = {k: (upright(p), upright(q), t, tone[k]) for k, (p, q, t, _) in groups.items() if k in tone}
    solid = {k: v for k, v in groups.items() if k not in tone}
    return {**(light(solid, start) if solid else {}), **leaves}


def upright(a):
    """Blender axes back to metres with y up."""
    return np.column_stack([a[:, 0], a[:, 2], -a[:, 1]])


def light(groups, start):
    """Sky visibility per corner. Turns faces that look into the masonry and drops buried ones."""
    if DRAFT:
        return {k: (upright(p), upright(q), t, np.ones(len(p))) for k, (p, q, t, _) in groups.items()}
    p, q, way = (np.concatenate([g[i] for g in groups.values()]) for i in (0, 1, 3))
    # Close to the corner, well inside the face, and behind it. Trim often buries the corner itself.
    s = np.concatenate([p + way * .1 + q * .012, p + way * .42 + q * .012, p + way * .1 - q * .012])
    n = np.concatenate([q, q, -q])
    key = np.rint(np.column_stack([s * 200, n * 40])).astype('i4')
    _, first, inverse = np.unique(key, axis=0, return_index=True, return_inverse=True)
    near, deep, back = visibility(s[first], n[first])[inverse.ravel()].reshape(3, -1)
    print('LIGHT', len(first), 'probes', round(time.time() - start, 1), 's')
    front = np.where(near < .05, deep * .85, near * .65 + deep * .35)
    at = hidden = turned = 0
    for k, (p, q, t, _) in groups.items():
        f, b = front[at:at + len(p)].reshape(-1, 3), back[at:at + len(p)].reshape(-1, 3)
        at += len(p)
        flip = (f.max(1) < .02) & (b.max(1) > .05)
        turned += flip.sum()
        ao = np.where(flip[:, None], b, f)
        # Small faces with no light anywhere are buried inside the masonry.
        e = p.reshape(-1, 3, 3)
        small = np.linalg.norm(e - np.roll(e, 1, 1), axis=2).max(1) < 1.6
        keep = np.repeat((ao.max(1) > 0) | ~small, 3)
        hidden += (~keep).sum() // 3
        q = np.where(np.repeat(flip, 3)[:, None], -q, q)
        groups[k] = (upright(p)[keep], upright(q)[keep], t[keep], ao.ravel()[keep])
    print('HIDDEN', hidden, 'triangles dropped,', turned, 'turned')
    return groups


if __name__ == '__main__':
    for z in sys.argv[sys.argv.index('--') + 1:] or ZONES:
        build(z)
