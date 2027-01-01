"""Canopy and Buddha, elephant island, stone pagodas and the small furniture of the plaza."""
import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

from kit import Kit, frame, mesh, weld
from plaza import CANOPY, CURB, COURT, ISLAND, within

# Cross-shaped canopy turned 45 degrees: half-length and half-width of an arm.
ARM, WIDE, FLOOR, LINTEL, TOP = 2.86, 1.14, 1.05, 8.37, 9.12
CX, CZ = CANOPY
Q = math.sqrt(.5)


def turned(a):
    """Local (u along the arm, v across it) to plan coordinates for arm a = 0..3."""
    t = math.pi / 4 + a * math.pi / 2
    c, s = math.cos(t), math.sin(t)
    return lambda u, v: (CX + u * c - v * s, CZ + u * s + v * c)


def canopy(k):
    k.walk.post(CX, CZ, 2.98, TOP)                 # columns and the chains between them
    cross = []
    for a in range(4):
        p = turned(a)
        cross += [p(WIDE, -WIDE), p(ARM, -WIDE), p(ARM, WIDE)]
    n, hole = 40, .62
    ring = [(CX + hole * math.cos(i * math.tau / n), CZ + hole * math.sin(i * math.tau / n)) for i in range(n)]
    # Slab with a round opening: fans between the oculus and the outline.
    from mathutils.geometry import delaunay_2d_cdt
    pts = [Vector(p) for p in cross + ring]
    edges = [(i, (i + 1) % 12) for i in range(12)] + [(12 + i, 12 + (i + 1) % n) for i in range(n)]
    v, _, f, *_ = delaunay_2d_cdt(pts, edges, [], 0, 1e-5)
    for t in f:
        q = [tuple(v[i]) for i in t]
        c = (sum(p[0] for p in q) / 3, sum(p[1] for p in q) / 3)
        if not within(c, cross) or math.dist(c, CANOPY) < hole * .985:
            continue
        uv = [((x - CX) * Q / 1.2 + (z - CZ) * Q / 1.2, (z - CZ) * Q / 1.2 - (x - CX) * Q / 1.2) for x, z in q]
        k.poly('mj_panel', [(x, LINTEL, z) for x, z in q], uv)
        k.poly('dressed', [(x, TOP + .07, z) for x, z in q])
    for i in range(n):
        (a, b), (c, d) = ring[i], ring[(i + 1) % n]
        k.quad('mj_panel', (a, LINTEL, b), (c, LINTEL, d), (c, TOP + .07, d), (a, TOP + .07, b), uv=((i * .08, 0), (i * .08 + .08, 0), (i * .08 + .08, .7), (i * .08, .7)))
    for i in range(12):
        (a, b), (c, d) = cross[i], cross[(i + 1) % 12]
        w = math.dist((a, b), (c, d)) / 1.2
        k.quad('mj_panel', (a, LINTEL, b), (c, LINTEL, d), (c, TOP, d), (a, TOP, b), uv=((0, 0), (w, 0), (w, .625), (0, .625)))
        nx, nz = (d - b), -(c - a)
        l = math.hypot(nx, nz)
        nx, nz = nx / l * .035, nz / l * .035
        k.quad('dressed', (a + nx, TOP, b + nz), (c + nx, TOP, d + nz), (c + nx, TOP + .07, d + nz), (a + nx, TOP + .07, b + nz))
    C = .62                                       # column side
    for a in range(4):
        p = turned(a)
        for s in (-1, 1):
            q = [p(ARM - C, s * WIDE), p(ARM, s * WIDE), p(ARM, s * (WIDE - C)), p(ARM - C, s * (WIDE - C))]
            for i in range(4):
                (x, z), (u, w) = q[i], q[(i + 1) % 4]
                h = (LINTEL - FLOOR) / 1.2
                k.quad('mj_panel', (x, FLOOR, z), (u, FLOOR, w), (u, LINTEL, w), (x, LINTEL, z), uv=((.02, 0), (.52, 0), (.52, h), (.02, h)))
        # Sill wall below the bronze screen, then the screen itself.
        i0, i1, m = -(WIDE - C), WIDE - C, ARM - C / 2
        q = [p(m - .14, i0), p(m + .14, i0), p(m + .14, i1), p(m - .14, i1)]
        k.prism('mj_panel', q, FLOOR, 2.0, top='dressed')
        screen(k, lambda v, y, d: (lambda t: (t[0], y, t[1]))(p(m + d, v)), i0, i1)
        # Low stone apron reaching into the hedge.
        tip, half = 5.15, WIDE
        o = [p(ARM - .2, -half), p(tip, -half), p(tip, half), p(ARM - .2, half)]
        y = (1.0, .84, .84, 1.0)
        k.quad('dressed', *[(x, h, z) for (x, z), h in zip(o, y)])
        for i in range(3):
            (x, z), (u, w) = o[i], o[i + 1]
            k.quad('dressed', (x, .05, z), (u, .05, w), (u, y[i + 1], w), (x, y[i], z))
    # Paved floor between the columns and four flights of steps on the main axes.
    oct_ = [(CX + 3.0 * math.cos(math.radians(22.5 + i * 45)), CZ + 3.0 * math.sin(math.radians(22.5 + i * 45))) for i in range(8)]
    k.sheet('mj_panel', oct_, FLOOR)
    for a in range(4):
        t = a * math.pi / 2
        c, s = math.cos(t), math.sin(t)
        P = lambda u, v, y: (CX + u * c - v * s, y, CZ + u * s + v * c)
        rise = (FLOOR - CURB) / 5
        for i in range(5):
            r0, y1 = 4.72 - i * .38, CURB + (i + 1) * rise
            w = 1.22
            k.quad('granite', P(r0, -w, y1 - rise), P(r0, w, y1 - rise), P(r0, w, y1), P(r0, -w, y1))
            inner = r0 - .38 if i < 4 else 2.2
            k.walk.floor([(p[0], p[2]) for p in (P(r0, -w, 0), P(r0, w, 0), P(inner, w, 0), P(inner, -w, 0))], y1)
            k.quad('granite', P(r0, -w, y1), P(r0, w, y1), P(inner, w, y1), P(inner, -w, y1))
        k.quad('mj_paver', P(6.62, -1.22, CURB), P(6.62, 1.22, CURB), P(4.7, 1.22, CURB), P(4.7, -1.22, CURB))
        # Hedge and apron between two flights.
        t0 = math.asin(1.3 / 6.65)
        k.walk.wall([(p[0], p[2]) for p in [P(6.65 * math.cos(q), 6.65 * math.sin(q), 0) for q in (t0 + j * (math.pi / 2 - 2 * t0) / 8 for j in range(9))]
                     + [P(1.27, 3.1, 0), P(1.27, 1.27, 0), P(3.1, 1.27, 0)]], 1.15)
        # Rosettes and chain across each opening.
        hang = [P(3.02, v, FLOOR + .98 - .52 * (1 - (v / .98)**2)) for v in [-.98 + j * .14 for j in range(15)]]
        for i in range(14):
            k.tube('patina', [hang[i], hang[i + 1]], .024 if i % 2 else .034, 5, cap=False)
        for v in (-1.0, 1.0):
            x, y, z = P(3.0, v, FLOOR + .98)
            disc(k, 'patina', (x, y, z), (c, 0, s), .15, .05)
    hedge_ring(k)
    # Octagonal pedestal in three courses on a wider foot.
    for r, y0, y1 in ((1.0, FLOOR, FLOOR + .16), (.76, FLOOR + .16, FLOOR + .58), (.70, FLOOR + .58, FLOOR + .92), (.69, FLOOR + .93, FLOOR + 1.22)):
        q = [(CX + r * math.cos(math.radians(22.5 + i * 45)), CZ + r * math.sin(math.radians(22.5 + i * 45))) for i in range(8)]
        k.prism('granite', q, y0, y1)


def disc(k, mat, c, n, r, depth, sides=16):
    c, n = Vector(c), Vector(n).normalized()
    u = n.cross(Vector((0, 1, 0))).normalized()
    v = u.cross(n)
    rim = [c + (u * math.cos(i * math.tau / sides) + v * math.sin(i * math.tau / sides)) * r for i in range(sides)]
    for i in range(sides):
        a, b = rim[i], rim[(i + 1) % sides]
        k.quad(mat, tuple(a), tuple(b), tuple(b + n * depth * .5), tuple(a + n * depth * .5))
        k.poly(mat, [tuple(a + n * depth * .5), tuple(b + n * depth * .5), tuple(c + n * depth)])


def hedge_ring(k):
    for i in range(48):
        a, b = i * math.tau / 48, (i + 1) * math.tau / 48
        m = (a + b) / 2 % (math.pi / 2)
        if min(m, math.pi / 2 - m) < .20:
            continue
        P = lambda r, t, y: (CX + r * math.cos(t), y, CZ + r * math.sin(t))
        k.quad('granite', P(6.6, a, CURB), P(6.6, b, CURB), P(6.6, b, CURB + .2), P(6.6, a, CURB + .2))
        k.quad('granite', P(6.6, a, CURB + .2), P(6.6, b, CURB + .2), P(6.42, b, CURB + .2), P(6.42, a, CURB + .2))
        k.quad('soil', P(6.42, a, CURB + .15), P(6.42, b, CURB + .15), P(4.2, b, CURB + .25), P(4.2, a, CURB + .25))
        for t, u in ((a, a - .1), (b, b + .1)):            # closed ends beside the steps
            u = u % (math.pi / 2)
            if min(u, math.pi / 2 - u) < .20:
                k.quad('granite', P(6.6, t, CURB - .02), P(4.2, t, CURB - .02), P(4.2, t, CURB + .27), P(6.6, t, CURB + .2))
    # Paving below the whole circle shows between the steps and the hedge.
    rim = [(CX + 6.63 * math.cos(i * math.tau / 48), CZ + 6.63 * math.sin(i * math.tau / 48)) for i in range(48)]
    for (a, b), (c, d) in zip(rim, rim[1:] + rim[:1]):
        k.poly('mj_paver', [(CX, CURB - .003, CZ), (c, CURB - .003, d), (a, CURB - .003, b)], [(x / 2.72, z / 2.72) for x, z in ((CX, CZ), (c, d), (a, b))])


def screen(k, P, v0, v1):
    """Pierced bronze panel. A free drawing of a standing figure in a halo, not a copy of the original relief."""
    w, m = v1 - v0, (v0 + v1) / 2
    y0, y1 = 2.0, 5.25
    r = .026
    L = lambda pts, q=r: k.tube('patina', [P(m + x * w / 2, y0 + y * (y1 - y0), 0) for x, y in pts], q, 4, cap=False)
    L([(-.96, 0), (-.96, .93)], .035); L([(.96, 0), (.96, 1)], .035); L([(-1, .012), (1, .012)], .035)
    L([(-.96, .93), (-.5, .985), (0, .96), (.5, 1.0), (.96, .97)])
    # Halo and head.
    for q in (.60, .47):
        L([(q * math.cos(t), .76 + q * .165 * math.sin(t)) for t in (i * math.tau / 20 for i in range(21))])
    plate(k, P, m, w, y0, y1, [(.24 * math.cos(t), .765 + .058 * math.sin(t)) for t in (i * math.tau / 14 for i in range(14))])
    for i in range(12):
        t = i * math.tau / 12
        L([(.60 * math.cos(t), .76 + .099 * math.sin(t)), (.80 * math.cos(t), .76 + .135 * math.sin(t))], .012)
    # Robe as overlapping leaf-shaped plates with open slits between them.
    for x, a, b, bend, fat in ((0, .70, .16, .0, .17), (-.36, .69, .05, -.22, .13), (.36, .69, .05, .22, .13), (-.66, .60, .02, -.10, .09), (.66, .60, .02, .10, .09), (-.16, .42, .0, -.10, .08), (.18, .42, .0, .12, .08)):
        n = 9
        left, right = [], []
        for i in range(n + 1):
            t = i / n
            c = x + bend * math.sin(math.pi * t) * .8
            h = fat * math.sin(math.pi * min(.97, t + .06))**.6
            y = a + (b - a) * t
            left.append((c - h, y)); right.append((c + h, y))
        plate(k, P, m, w, y0, y1, left + right[::-1])
    for s in (-1, 1):
        L([(s * .24, .69), (s * .62, .60), (s * .70, .50), (s * .30, .46), (s * .06, .50)], .03)
        L([(s * .92, .30), (s * .60, .36), (s * .76, .44), (s * .92, .46)])
        L([(s * .92, .12), (s * .72, .20), (s * .88, .24)])
    # Leaves hanging from the lintel.
    y0, y1 = 7.25, LINTEL
    L = lambda pts, q=r: k.tube('patina', [P(m + x * w / 2, y0 + y * (y1 - y0), 0) for x, y in pts], q, 4, cap=False)
    L([(-.97, .10), (-.97, 1), (.97, 1), (.97, .10)], .03)
    rnd = random.Random(5)
    for i in range(15):
        x = -.9 + i * .128
        d = .25 + .55 * abs(x)**1.5 + rnd.random() * .12
        L([(x, 1), (x + .08, 1 - d * .5), (x - .02, 1 - d)], .014)
        plate(k, P, m, w, y0, y1, [(x - .02 + .10 * math.cos(t), 1 - d + .085 * math.sin(t)) for t in (j * math.tau / 7 for j in range(7))])


def plate(k, P, m, w, y0, y1, pts, d=.018):
    q = [(m + x * w / 2, y0 + y * (y1 - y0)) for x, y in pts]
    c = (sum(p[0] for p in q) / len(q), sum(p[1] for p in q) / len(q))
    for i in range(len(q)):
        a, b = q[i], q[(i + 1) % len(q)]
        for s in (-d, d):
            k.poly('patina', [P(*a, s), P(*b, s), P(*c, s)])
        k.quad('patina', P(*a, -d), P(*b, -d), P(*b, d), P(*a, d))


# Sculpture --------------------------------------------------------------------
def ellipsoid(bm, c, r, turn=None, seg=20):
    m = Matrix.Translation((c[0], -c[2], c[1])) @ (turn or Matrix.Identity(4)) @ Matrix.Diagonal((r[0], r[2], r[1], 1))
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 2, radius=1, matrix=m)


def limb(bm, path, radii, squash=1., sides=14):
    k = Kit()
    k.tube('x', path, radii, sides, squash=squash)
    v, f, _ = k.parts['x']
    vs = [bm.verts.new((x, -z, y)) for x, y, z in v]
    for q in f:
        if len(set(q)) > 2:
            bm.faces.new([vs[i] for i in q])
    for i in (0, -1):
        ellipsoid(bm, path[i], (radii[i] if isinstance(radii, list) else radii,) * 3, seg=10)


def fuse(name, mat, bm, voxel, smooth, target):
    """Union by voxel remesh, relax, then reduce to a triangle budget."""
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    a = ob.modifiers.new('r', 'REMESH'); a.mode, a.voxel_size = 'VOXEL', voxel
    b = ob.modifiers.new('s', 'SMOOTH'); b.factor, b.iterations = .5, smooth
    apply(ob)
    n = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    if n > target:
        d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = target / n
        apply(ob)
    from kit import material
    ob.data.materials.clear()
    ob.data.materials.append(material(mat))
    ob.data.shade_smooth()
    return ob


def apply(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)


def unwrap(ob, tile):
    """Box projection is enough for the cloudy patina maps."""
    me = ob.data
    uv = me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    for p in me.polygons:
        n = p.normal
        ax = 0 if abs(n.x) > max(abs(n.y), abs(n.z)) else 1 if abs(n.y) > abs(n.z) else 2
        for i in p.loop_indices:
            c = me.vertices[me.loops[i].vertex_index].co
            uv.data[i].uv = ((c.y if ax == 0 else c.x) / tile, 1 - (c.z if ax < 2 else c.y) / tile)


def buddha():
    bm = bmesh.new()
    base = FLOOR + 1.22
    # The figure faces north (-z). y is measured from the lotus base.
    body = [(.26, .36, .27), (.34, .385, .29), (.70, .385, .285), (1.10, .395, .28), (1.45, .41, .275), (1.72, .43, .265), (1.95, .455, .25), (2.10, .44, .225), (2.20, .34, .19), (2.28, .16, .14), (2.38, .115, .12)]
    rings = []
    for y, a, b in body:
        rings.append([bm.verts.new((a * math.cos(t), -b * math.sin(t), y)) for t in (i * math.tau / 28 for i in range(28))])
    for p, q in zip(rings, rings[1:]):
        for i in range(28):
            bm.faces.new((p[i], p[(i + 1) % 28], q[(i + 1) % 28], q[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    for s in (-1, 1):
        ellipsoid(bm, (s * .36, 2.02, .0), (.15, .15, .17))
        ellipsoid(bm, (s * .15, .27, -.12), (.10, .05, .19))
    ellipsoid(bm, (0, 2.56, -.01), (.152, .20, .175))
    ellipsoid(bm, (0, 2.745, .02), (.105, .085, .11))
    ellipsoid(bm, (0, 2.62, .03), (.165, .15, .175))
    ellipsoid(bm, (0, 2.53, -.178), (.022, .05, .026), seg=10)
    ellipsoid(bm, (0, 2.455, -.155), (.045, .017, .024), seg=10)
    for s in (-1, 1):
        ellipsoid(bm, (s * .165, 2.50, .01), (.024, .105, .045), seg=10)
        ellipsoid(bm, (s * .075, 2.52, -.13), (.055, .05, .04), seg=10)
    # Raised right hand (east) and lowered left hand, each with a hanging sleeve.
    limb(bm, [(.40, 1.98, .02), (.49, 1.68, .0), (.50, 1.46, -.10), (.50, 1.60, -.32), (.50, 1.78, -.44)], [.13, .125, .115, .085, .06])
    limb(bm, [(.50, 1.78, -.44), (.50, 1.90, -.47), (.50, 2.00, -.46)], [.055, .062, .035], .5)
    limb(bm, [(.47, 1.55, -.16), (.47, 1.20, -.13), (.45, .85, -.08), (.42, .58, -.03)], [.13, .115, .105, .07], .62)
    limb(bm, [(-.40, 1.98, .02), (-.51, 1.66, .01), (-.53, 1.38, -.04), (-.51, 1.20, -.16), (-.49, 1.08, -.27)], [.13, .125, .115, .085, .055])
    limb(bm, [(-.49, 1.08, -.27), (-.49, .98, -.33), (-.49, .90, -.36)], [.05, .058, .03], .5)
    limb(bm, [(-.49, 1.34, -.04), (-.48, 1.0, -.02), (-.45, .72, 0), (-.42, .52, .02)], [.125, .11, .10, .07], .62)
    ob = fuse('buddha', 'bronze', bm, .017, 3, 60000)
    me = ob.data
    normals = [v.normal.copy() for v in me.vertices]
    for v, n in zip(me.vertices, normals):
        x, y, z = v.co.x, v.co.z, -v.co.y
        if .34 < y < 2.02:
            fade = min(1, (y - .34) / .12) * min(1, (2.02 - y) / .10)
            front = max(0, min(1, (-z - .06) / .14))
            # Hanging U-folds over the front, long vertical folds on the flanks and back.
            u = math.sin(math.tau * (y - 1.35 * x * x) / .152)
            f = math.sin(math.atan2(x, -z) * 13 + .7 * math.sin(y * 3))
            wide = max(0, min(1, (.37 - abs(x)) / .08))
            v.co += n * fade * (.017 * u * front * wide + .015 * f * (1 - front * wide))
        elif y > 2.60 and z > -.12 or y > 2.70:
            v.co += n * .009 * (math.sin(x * 118) * math.sin(y * 118) * math.sin(z * 118))
    me.update()
    d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = 17000 / 60000
    apply(ob)
    ob.data.shade_smooth()
    unwrap(ob, 1.6)
    # Double lotus.
    k = Kit()
    k.lathe('bronze', 0, 0, [(.60, 0), (.62, .05), (.55, .09), (.50, .12), (.56, .17), (.55, .235), (.40, .25), (0, .25)], 40)
    for row, (r, y, n, h) in enumerate(((.565, .05, 20, .09), (.54, .15, 20, .09))):
        for i in range(n):
            t = (i + row * .5) * math.tau / n
            c, s = math.cos(t), math.sin(t)
            out = lambda u, v, w: ((r + w) * c - u * s, y + v, (r + w) * s + u * c)
            tip = h if row else -.03
            k.poly('bronze', [out(-.07, 0, 0), out(-.05, tip * .6, .05), out(0, tip, .03), out(.05, tip * .6, .05), out(.07, 0, 0), out(0, tip * .4, .075)])
    lotus = k.objects('lotus')
    for o in [ob] + lotus:
        o.location = (CX, -CZ, base)
    return [ob] + lotus


def elephant(name, place, turn, scale, budget, stride=1.):
    bm = bmesh.new()
    e = lambda c, r: ellipsoid(bm, c, r)
    e((0, 1.47, -.10), (.60, .63, 1.02)); e((0, 1.43, -.86), (.55, .60, .56)); e((0, 1.52, .62), (.54, .66, .50))
    e((0, 1.86, -.12), (.30, .36, .86)); e((0, 1.10, -.05), (.44, .30, .80))
    e((0, 1.66, 1.02), (.40, .50, .42)); e((0, 1.76, 1.44), (.375, .47, .40))
    for s in (-1, 1):
        e((s * .15, 2.07, 1.36), (.205, .20, .23)); e((s * .21, 1.50, 1.58), (.19, .26, .25)); e((s * .25, 1.80, 1.66), (.10, .10, .13))
    e((0, 1.28, 1.42), (.20, .18, .26))
    limb(bm, [(0, 1.72, 1.74), (0, 1.42, 1.96), (.01, 1.05, 2.10), (.03, .70, 2.19), (.07, .40, 2.36), (.13, .20, 2.66), (.20, .13, 2.98), (.25, .17, 3.14)], [.25, .235, .19, .155, .125, .10, .08, .07])
    f = .20 * stride
    for s, d in ((-1, f), (1, -f)):
        limb(bm, [(s * .33, 1.42, .60), (s * .34, .98, .62 + d * .4), (s * .34, .56, .64 + d * .75), (s * .34, .24, .64 + d), (s * .34, .09, .66 + d)], [.29, .235, .185, .165, .205])
        limb(bm, [(s * .32, 1.30, -.86), (s * .335, .90, -.80 - d * .3), (s * .33, .52, -.90 - d * .7), (s * .33, .24, -.96 - d), (s * .33, .09, -.93 - d)], [.36, .27, .175, .155, .195])
    limb(bm, [(0, 1.62, -1.36), (.03, 1.25, -1.50), (.06, .85, -1.52), (.07, .62, -1.50)], [.07, .05, .035, .045])
    ob = fuse(name, 'elephant', bm, .032, 9, budget)
    # Fine wrinkles run across the trunk and legs.
    me = ob.data
    for v, n in zip(me.vertices, [v.normal.copy() for v in me.vertices]):
        x, y, z = v.co.x, v.co.z, -v.co.y
        a = .009 * (noise.noise(Vector((x * 4, y * 3, z * 4))))
        if z > 1.72:
            a += .0065 * math.sin(y * 74 + z * 20)
        elif y < .8:
            a += .004 * math.sin(y * 60)
        v.co += n * a
    unwrap(ob, 1.7)
    k = Kit()
    for s in (-1, 1):
        # Ears: triangular lobes folded over at the top edge.
        grid = [[None] * 8 for _ in range(8)]
        for i in range(8):
            for j in range(8):
                u, v = i / 7, j / 7
                w = .50 * math.sin(math.pi * min(.97, v * .80 + .16))**.75
                yy = 2.02 - v * .74 - .06 * u
                zz = 1.33 - u * w + .10 * v
                xx = .33 + .20 * math.sin(u * 1.9) + .05 * math.sin(v * 5 + u * 3) - .06 * (1 - v)
                grid[i][j] = (s * xx, yy, zz)
        for i in range(7):
            for j in range(7):
                q = (grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1])
                k.quad('elephant', *q, uv=[(p[2] / 1.7, p[1] / 1.7) for p in q])
                k.quad('elephant', *[(p[0] - s * .03, p[1], p[2]) for p in reversed(q)], uv=[(p[2] / 1.7, p[1] / 1.7) for p in reversed(q)])
        if scale > .8:
            k.tube('tusk', [(s * .19, 1.42, 1.74), (s * .23, 1.22, 1.98), (s * .28, 1.04, 2.24), (s * .32, .93, 2.54), (s * .32, .93, 2.84), (s * .28, 1.00, 3.06)], [.062, .066, .060, .050, .036, .008], 10)
        k.lathe('tusk', s * .345, 1.72, [(0, 1.80), (.022, 1.82), (0, 1.84)], 6)
    made = [ob] + k.objects(name + '.parts', smooth=('elephant', 'tusk'))
    m = Matrix.Translation((place[0], -place[2], place[1])) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Scale(scale, 4)
    for o in made:
        o.data.transform(m)
        weld(o, 1e-4)
        o.data.shade_smooth()
    return made


def rock(k, c, r, seed, mat='rock', detail=2):
    """Weathered garden rock: a noisy, upright icosphere."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=1)
    o = Vector((seed * 3.7, seed * 1.9, seed * 2.3))
    for v in bm.verts:
        p = v.co.copy()
        d = 1 + .34 * noise.noise(p * 1.5 + o) + .20 * noise.noise(p * 3.7 + o) + .09 * noise.noise(p * 8 + o)
        q = Vector((round(p.x * 3) / 3, round(p.y * 3) / 3, p.z))
        v.co = p.lerp(q, .35) * d
    faces = [[(c[0] + v.co.x * r[0], c[1] + v.co.z * r[1], c[2] + v.co.y * r[2]) for v in f.verts] for f in bm.faces]
    bm.free()
    for f in faces:
        f.reverse()
        k.poly(mat, f, [((p[0] + p[2]) / 1.5, p[1] / 1.5) for p in f])


def island(k):
    X, Z = ISLAND
    k.walk.post(X, Z, 8.4, .7)
    k.walk.post(X, Z + 1.6, 3.4, 2.6)              # elephants
    P = lambda r, t, y: (X + r * math.cos(t), y, Z + r * math.sin(t))
    n = 72
    # t = 90 degrees points south, to the canopy. The granite wall rises towards the north.
    top = lambda t: .20 + .46 * max(0., min(1., (.35 - math.sin(t)) / .9))
    for i in range(n):
        a, b = i * math.tau / n, (i + 1) * math.tau / n
        ya, yb = top(a), top(b)
        k.quad('granite', P(8.35, a, CURB - .1), P(8.35, b, CURB - .1), P(8.35, b, yb), P(8.35, a, ya))
        k.quad('dressed', P(8.38, a, ya), P(8.38, b, yb), P(7.96, b, yb), P(7.96, a, ya))
        k.quad('dressed', P(8.38, a, ya - .10), P(8.38, b, yb - .10), P(8.38, b, yb), P(8.38, a, ya))
    # Ground: a grass verge, the crescent pond to the south and a planted mound behind the elephants.
    def h(r, t):
        s = math.sin(t)
        verge = max(0., (r - 7.1) / .9)
        pond = math.exp(-((r - 6.55) / .62)**2) * max(0., min(1., (s + .42) / .3))
        mound = max(0., -s - .12) * max(0., 1 - abs(r - 4.4) / 3.6) * 1.15
        return .42 + mound - .62 * pond + (min(top(t), .5) - .44) * min(1., verge) - .02
    rows = [0, 1.2, 2.4, 3.6, 4.6, 5.4, 5.9, 6.3, 6.7, 7.1, 7.5, 7.97]
    for r0, r1 in zip(rows, rows[1:]):
        for i in range(n):
            a, b = i * math.tau / n, (i + 1) * math.tau / n
            m = (r0 + r1) / 2
            s = math.sin((a + b) / 2)
            mat = 'pebble' if 5.7 < m < 7.2 and s > -.38 else 'grass'
            q = [P(r0, a, h(r0, a)), P(r1, a, h(r1, a)), P(r1, b, h(r1, b)), P(r0, b, h(r0, b))]
            if r0 == 0:
                q = q[1:]
            k.poly(mat, q, [(p[0] / (4.8 if mat == 'grass' else 2.4), p[2] / (4.8 if mat == 'grass' else 2.4)) for p in q])
    for i in range(n):
        a, b = i * math.tau / n, (i + 1) * math.tau / n
        if math.sin((a + b) / 2) > -.34:
            k.quad('water', P(5.5, a, .24), P(7.45, a, .24), P(7.45, b, .24), P(5.5, b, .24))
    rnd = random.Random(19)
    for r, deg, size, tall in ((3.0, 262, .50, 1.15), (2.6, 288, .42, .80), (3.5, 244, .34, .95), (3.9, 276, .62, .85), (4.8, 250, .40, 1.25), (5.0, 222, .36, 1.05), (4.4, 300, .55, .60), (5.6, 285, .52, .62),
                               (5.8, 262, .62, .55), (5.4, 312, .42, .70), (6.6, 236, .46, .50), (6.8, 208, .42, .42), (6.5, 330, .50, .40), (7.2, 185, .35, .28), (7.2, 355, .38, .26), (7.0, 152, .36, .22), (6.9, 28, .32, .2), (7.3, 118, .3, .15), (7.25, 66, .34, .18)):
        t = math.radians(deg)
        x, _, z = P(r, t, 0)
        rock(k, (x, h(r, t) + tall * .42, z), (size, tall * .78, size * (.75 + rnd.random() * .4)), deg)


def pagoda(k, x, z, height, tiers, y=.1):
    """Weathered stone pagoda with stepped roofs."""
    k.walk.post(x, z, height * .27, y + height)
    u = height / (1.15 + tiers * .72 + .35)
    b = lambda w, a, c, m='oldstone': k.box(m, x - w * u / 2, x + w * u / 2, y + a * u, y + c * u, z - w * u / 2, z + w * u / 2)
    b(1.75, 0, .22); b(1.40, .22, .72); b(1.62, .72, .86)
    h = .86
    for i in range(tiers):
        s = 1 - i * (.46 / tiers)
        b(.80 * s, h, h + .44)
        w0, w1, y0, y1, y2 = 1.50 * s, .62 * s, h + .44, h + .54, h + .74
        c = lambda w, a: [(x + i_ * w * u / 2, y + a * u, z + j_ * w * u / 2) for i_, j_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        A, B, C = c(w0 * .92, y0), c(w0, y1), c(w1, y2)
        for q in range(4):
            r = (q + 1) % 4
            # Lift the corners slightly for the characteristic roof curve.
            lift = lambda p: (p[0], p[1] + .05 * u, p[2])
            k.quad('oldstone', A[q], A[r], lift(B[r]), lift(B[q]))
            k.quad('oldstone', lift(B[q]), lift(B[r]), C[r], C[q])
        k.poly('oldstone', A[::-1])
        h += .72
    k.lathe('oldstone', x, z, [(.26 * u, y + h * u), (.30 * u, y + (h + .08) * u), (.12 * u, y + (h + .16) * u), (.20 * u, y + (h + .26) * u), (0, y + (h + .42) * u)], 10)


def lantern(k, x, z, height, y=.1):
    k.walk.post(x, z, .28, y + height)
    s = height / 1.9
    P = [(.42, 0), (.44, .12), (.22, .20), (.13, .26), (.12, .92), (.22, 1.0), (.40, 1.06), (.40, 1.12), (.20, 1.14)]
    k.lathe('oldstone', x, z, [(r * s, y + h * s) for r, h in P], 8, math.pi / 8)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        px, pz = x + .19 * s * math.cos(a), z + .19 * s * math.sin(a)
        k.box('oldstone', px - .05 * s, px + .05 * s, y + 1.12 * s, y + 1.46 * s, pz - .05 * s, pz + .05 * s)
    k.lathe('oldstone', x, z, [(.18 * s, y + 1.44 * s), (.50 * s, y + 1.48 * s), (.46 * s, y + 1.58 * s), (.14 * s, y + 1.74 * s), (.10 * s, y + 1.80 * s), (0, y + 1.94 * s)], 8, math.pi / 8)


def poem_stone(k, x, z, turn):
    """2.64 x 1.30 x 0.40 m stone unveiled on 21 September 2026. The inscription is not reproduced."""
    out = [(-1.32, .30), (-1.29, .52), (-1.16, .74), (-.96, .86), (-.76, .95), (-.55, 1.12), (-.30, 1.20), (-.08, 1.28), (.12, 1.30), (.33, 1.22), (.52, 1.10), (.76, 1.02), (.98, .88), (1.18, .66), (1.30, .42), (1.26, .22), (1.08, .10), (.70, .03), (.10, .01), (-.60, .02), (-1.08, .10)]
    a = math.radians(turn)
    P = lambda u, y, d: (x + u * math.cos(a) - d * math.sin(a), .47 + y, z + u * math.sin(a) + d * math.cos(a))
    k.walk.wall([(p[0], p[2]) for p in (P(-1.32, 0, -.34), P(1.32, 0, -.34), P(1.32, 0, .34), P(-1.32, 0, .34))], 1.8)
    cx, cy = 0, .55
    inset = lambda s: [(cx + (u - cx) * s, cy + (v - cy) * s * .97) for u, v in out]
    A, B, C = out, inset(.90), inset(.875)
    n = len(out)
    for i in range(n):
        j = (i + 1) % n
        bump = lambda p, d: P(p[0], p[1], d)
        k.quad('granite', bump(A[i], .13), bump(A[j], .13), bump(B[j], .20), bump(B[i], .20))
        k.quad('dressed', bump(B[i], .20), bump(B[j], .20), bump(C[j], .195), bump(C[i], .195))
        k.quad('granite', bump(A[j], -.16), bump(A[i], -.16), bump(A[i], .13), bump(A[j], .13))
        k.poly('polished', [bump(C[i], .19), bump(C[j], .19), P(cx, cy, .19)])
        k.poly('granite', [bump(A[j], -.16), bump(A[i], -.16), P(cx, cy, -.22)])
    foot = [(-1.03, .0), (-1.0, .30), (-.86, .38), (.0, .40), (.86, .36), (1.0, .26), (1.05, .0)]
    G = lambda u, y, d: (x + u * math.cos(a) - d * math.sin(a), .09 + y, z + u * math.sin(a) + d * math.cos(a))
    for (u, y), (v, w) in zip(foot, foot[1:]):
        k.quad('granite', G(u, y, -.33), G(v, w, -.33), G(v, w, .33), G(u, y, .33))
    for d in (-.33, .33):
        k.poly('granite', [G(u, y, d) for u, y in foot])


def bench(k, x, z, turn, y=.1, stone=False):
    a = math.radians(turn)
    c, s = math.cos(a), math.sin(a)
    T = lambda u, h, v: (x + u * c - v * s, y + h, z + u * s + v * c)
    k.walk.wall([(p[0], p[2]) for p in (T(-1, 0, -.27), T(1, 0, -.27), T(1, 0, .32), T(-1, 0, .32))], y + .95)

    def b(mat, u0, u1, h0, h1, v0, v1):
        p = [T(u, h, v) for h in (h0, h1) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        for q in ((4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3), (7, 6, 5, 4), (0, 1, 2, 3)):
            k.quad(mat, *(p[i] for i in q))
    if stone:
        b('granite', -1.0, 1.0, .34, .46, -.26, .26)
        for u in (-.72, .72):
            b('granite', u - .14, u + .14, 0, .34, -.20, .20)
        return
    for i in range(5):
        b('plank', -.90, .90, .42, .455, -.25 + i * .105, -.16 + i * .105)
    for i in range(3):
        b('plank', -.90, .90, .56 + i * .13, .66 + i * .13, .30 + i * .03, .335 + i * .03)
    for u in (-.78, .78):
        b('iron', u - .025, u + .025, 0, .42, -.24, -.19); b('iron', u - .025, u + .025, 0, .92, .27, .32)
        b('iron', u - .025, u + .025, .36, .42, -.24, .30); b('iron', u - .03, u + .03, .60, .635, -.24, .28)
        b('iron', u - .025, u + .025, .42, .62, -.24, -.20)


def street_lamp(k, x, z, y=0.):
    k.walk.post(x, z, .24)
    k.lathe('lampgold', x, z, [(.24, y), (.24, y + .10), (.15, y + .2), (.17, y + .55), (.09, y + .72), (.065, y + 2.9), (.09, y + 3.0), (.05, y + 3.1), (0, y + 3.55)], 10)
    for s in (-1, 1):
        k.tube('lampgold', [(x, y + 2.75, z), (x + s * .28, y + 2.98, z), (x + s * .50, y + 2.92, z)], .028, 6)
        k.lathe('lampgold', x + s * .50, z, [(.05, y + 2.88), (.13, y + 2.95), (.12, y + 3.0)], 10)
        k.lathe('lamp', x + s * .50, z, [(.11, y + 3.0), (.19, y + 3.13), (.19, y + 3.23), (.10, y + 3.36), (0, y + 3.38)], 12)
        k.lathe('lampgold', x + s * .50, z, [(.11, y + 3.35), (.05, y + 3.42), (0, y + 3.52)], 8)


def court_lamp(k, x, z):
    k.walk.post(x, z, .12)
    y = COURT
    k.lathe('alu', x, z, [(.10, y), (.10, y + .05), (.055, y + .08), (.05, y + 2.75), (.12, y + 2.80), (.12, y + 2.86)], 10)
    k.lathe('lamp', x, z, [(.12, y + 2.86), (.21, y + 3.0), (.21, y + 3.08), (.12, y + 3.2)], 14)
    k.lathe('alu', x, z, [(.17, y + 3.18), (.13, y + 3.26), (0, y + 3.29)], 14)


def bollard(k, x, z):
    k.walk.post(x, z, .09, .9)
    k.lathe('iron', x, z, [(.075, CURB), (.075, .70)], 10)
    k.lathe('lamp', x, z, [(.066, .70), (.066, .80)], 10)
    k.lathe('iron', x, z, [(.08, .80), (.08, .85), (0, .87)], 10)


BENCHES = [(9.3, -26.6, 158), (-10.9, -25.2, 205), (-10.2, 17.4, 118), (9.8, 18.5, 242), (21.3, -17.4, 135)]
COURT_BENCHES = [s * x for s in (-1, 1) for x in (8.6, 13.2, 17.8, 22.4, 27.0)]
# On the kerb beside the mouths of the diagonal paths, as in the aerial view and a photograph of 2026.
STREET_LAMPS = [(-24.5, 31.8), (27.3, 31.8), (-24.7, -34.2), (26.8, -34.1)]
COURT_LAMPS = [(-5.7, 47.2), (5.7, 47.2), (-19.5, 48.8), (19.5, 48.8)]
BOLLARDS = [(8.3, 27.2), (-8.5, 27.8), (-10.5, -16.0), (11.3, -14.5), (-12.2, 9.4), (12.3, 7.6), (-12.3, 2.0), (12.3, 2.0), (2.7, 28.3), (-2.8, 28.3), (-23, -3.0), (24, -3.0), (-23.9, 20.7), (24, 18.4), (21.5, -24.9), (-24.1, -22.5)]
PAGODAS = [(22.9, 8.5, 2.3, 4), (-13.6, -30.0, 2.15, 5), (-13.3, 26.3, 3.9, 5)]
LANTERNS = [(15.4, -30.1, 1.35), (-20.6, 8.6, 1.6), (-23.9, -10.0, 1.5), (18.0, 28.2, 1.5)]
STONES = [(11.6, -23.3, .34, 1.85, .30), (-8.5, -25.8, .60, 1.25, .42), (18.6, 26.6, .95, 1.55, .60), (-22.6, 26.8, .55, .8, .45), (26.4, -8.3, .5, .7, .42)]
POEM = (-16.4, 4.6, 180)


def furniture(k):
    x, z = 0, -.41
    k.lathe('plaque', x, z, [(1.08, CURB), (1.08, CURB + .02), (1.0, CURB + .025), (.98, CURB + .018), (.78, CURB + .018), (.76, CURB + .028), (.60, CURB + .028), (.58, CURB + .016), (.42, CURB + .016), (.40, CURB + .026), (.24, CURB + .026), (.22, CURB + .018), (0, CURB + .018)], 48)
    for i in range(22):
        t = i * math.tau / 26 + .3
        c, s = math.cos(t), math.sin(t)
        k.box('plaque', x + .88 * c - .035, x + .88 * c + .035, CURB + .018, CURB + .03, z + .88 * s - .035, z + .88 * s + .035)
    for b in BENCHES:
        bench(k, *b)
    for bx in COURT_BENCHES:
        bench(k, bx, 56.6, 0, COURT, True)
    for p in STREET_LAMPS:
        street_lamp(k, *p)
    for p in COURT_LAMPS:
        court_lamp(k, *p)
    for p in BOLLARDS:
        bollard(k, *p)
    for p in PAGODAS:
        pagoda(k, *p)
    for p in LANTERNS:
        lantern(k, *p)
    for i, (sx, sz, r, h, d) in enumerate(STONES):
        rock(k, (sx, .1 + h * .42, sz), (r, h * .62, d), i * 11 + 2, detail=3)
        k.walk.post(sx, sz, (r + d) / 2, .1 + h)
    poem_stone(k, *POEM)
    # Uplighters on the wall of the hall and floodlights around the pond.
    for s in (-1, 1):
        for ux in (6.9, 11.3, 15.9, 20.4, 25.0, 29.0):
            k.box('iron', s * ux - .10, s * ux + .10, COURT + .06, COURT + .24, 58.35, 58.5)
    for deg in (70, 110, 150, 30):
        t = math.radians(deg)
        px, pz = ISLAND[0] + 5.0 * math.cos(t), ISLAND[1] + 5.0 * math.sin(t)
        k.box('iron', px - .16, px + .16, .55, .76, pz - .04, pz + .04)
        k.box('iron', px - .02, px + .02, .36, .56, pz - .02, pz + .02)


def build():
    k = Kit()
    canopy(k)
    island(k)
    furniture(k)
    k.extra = buddha()
    k.extra += elephant('elephant.east', (1.45, .40, -15.9), 6, 1.0, 9000)
    k.extra += elephant('elephant.west', (-2.0, .40, -16.2), 14, .98, 9000, -.8)
    k.extra += elephant('elephant.calf', (.45, .42, -19.0), 8, .56, 4500)
    return k
