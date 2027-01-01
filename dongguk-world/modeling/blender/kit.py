"""Mesh helpers shared by the campus models. Coordinates are metres with y up:
x runs along Myeongjingwan (east positive), z runs from the plaza towards the hall."""
import math
from collections import defaultdict

import bmesh
import bpy
from mathutils import Vector

# Texture repeat in metres. Materials that are missing here use one metre.
TILE = dict(mj_wall=4.2, mj_panel=1.2, mj_paver=2.72, mj_path=2.4, mj_court=3.6, mj_lattice=1.2,
            granite=1.2, asphalt=7., grass=4.8, redway=5.2, dressed=2.4, render=3.1, bark=1.1,
            wood=5.6, soil=4.8, forest=5.6, retain=2.6, redpave=2.72, checker=2.72, slab=3.6, stepstone=1.6, bench=2.4, cobble=1.9, setts=1.05, rampway=1.1, townfloor=9., tilewall=1.3)


class Walk:
    """What the web needs to know about a place besides its looks: where visitors can stand,
    slopes that only stop the camera, posts and walls to walk around, and shapes for the map."""

    def __init__(self):
        self.floors, self.banks, self.posts, self.walls, self.plan = [], [], [], [], []

    def floor(self, pts, y=0., bank=False):
        """Polygon of (x, z). y is a number, one value per point, or a function of (x, z)."""
        h = [y(*p) for p in pts] if callable(y) else list(y) if hasattr(y, '__len__') else [y] * len(pts)
        for t in triangles(pts):
            (self.banks if bank else self.floors).append([(pts[i][0], h[i], pts[i][1]) for i in t])

    def ring(self, outer, inner, y=0.):
        """Polygon with one hole."""
        from mathutils.geometry import tessellate_polygon
        q = outer + inner
        for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in p] for p in (outer, inner)]):
            self.floors.append([(q[i][0], y, q[i][1]) for i in t])

    def post(self, x, z, r, top=90.):
        """Round obstacle. top is its upper edge; the camera may pass above it."""
        self.posts.append((x, z, r, top))

    def wall(self, pts, top=90.):
        self.walls.append((top, list(pts)))

    def block(self, x0, x1, z0, z1, top=90.):
        self.wall([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], top)

    def draw(self, kind, pts):
        self.plan.append((kind, list(pts)))

    def merge(self, other):
        for k, v in vars(other).items():
            getattr(self, k).extend(v)


class Kit:
    def __init__(self):
        self.parts = defaultdict(lambda: ([], [], []))     # material -> vertices, faces, uvs
        self.walk = Walk()
        self.extra = []                                    # finished objects, such as sculpture
        self.bake = True                                   # measure sky visibility
        self.signs = []                                    # lettering, drawn by the web as textures
        self.places = {}                                   # copies of the things in props.py
        self.tones = {}                                    # brightness of each leaf card, by material

    def put(self, name, x, y, z, turn=0., size=1., tint=(1., 1., 1.)):
        """One copy of a thing from props.py. turn is the bearing its front faces, from +z towards +x."""
        self.places.setdefault(name, []).append((x, y, z, turn, size, *tint))

    def sign(self, text, at, turn, width, height, ink='#ffffff', back=None, lie=False):
        """Letters centred at a point. turn is the bearing they face, from +z towards +x.
        Letters painted on the ground lie down and are read from that side."""
        self.signs.append(dict(text=text, at=[round(v, 3) for v in at], turn=turn, size=[width, height], ink=ink, back=back, **(dict(lie=True) if lie else {})))

    def tread(self, fr, x0, x1, d0, d1, y):
        """Walking surface of a step or landing in front of a wall."""
        self.walk.floor([fr(x, 0, d)[::2] for x, d in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))], y)

    def label(self, fr, text, x, y, d, width, height, ink='#ffffff', back=None):
        """Letters on a wall frame, centred at x, y and lifted d off the wall."""
        a, b = fr(x, y, d), fr(x, y, d + 1)
        self.sign(text, a, round(math.degrees(math.atan2(b[0] - a[0], b[2] - a[2])), 2), width, height, ink, back)

    def poly(self, mat, pts, uv=None):
        v, f, t = self.parts[mat]
        n = len(v)
        v.extend(pts)
        f.append(tuple(range(n, n + len(pts))))
        if uv is None:
            uv = planar(pts, TILE.get(mat, 1.))
        t.append(uv)

    def quad(self, mat, a, b, c, d, uv=None):
        self.poly(mat, (a, b, c, d), uv)

    def box(self, mat, x0, x1, y0, y1, z0, z1, skip=''):
        """Axis-aligned box. skip lists omitted sides among w e b t n s."""
        a, b, c, d = (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)
        e, f, g, h = (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)
        for k, q in dict(n=(b, a, d, c), s=(e, f, g, h), w=(a, e, h, d), e=(f, b, c, g), b=(a, b, f, e), t=(h, g, c, d)).items():
            if k not in skip:
                self.quad(mat, *q)

    def prism(self, mat, pts, y0, y1, top=None, bottom=False):
        """Vertical prism over a polygon of (x, z). Works for either winding."""
        if area(pts) < 0:
            pts = pts[::-1]
        n = len(pts)
        for i in range(n):
            (x, z), (u, w) = pts[i], pts[(i + 1) % n]
            self.quad(mat, (u, y0, w), (x, y0, z), (x, y1, z), (u, y1, w))
        for tri in triangles(pts):
            self.poly(top or mat, [(pts[i][0], y1, pts[i][1]) for i in tri])
            if bottom:
                self.poly(mat, [(pts[i][0], y0, pts[i][1]) for i in reversed(tri)])

    def sheet(self, mat, pts, height, step=None):
        """Horizontal polygon. height is a number or a function of (x, z)."""
        if area(pts) < 0:
            pts = pts[::-1]
        h = height if callable(height) else (lambda x, z: height)
        for tri in triangles(pts):
            self.poly(mat, [(pts[i][0], h(*pts[i]), pts[i][1]) for i in tri])

    def tube(self, mat, path, radius, sides=8, cap=True, squash=None):
        """Sweep a circle along a path. radius may be a number or one value per point."""
        pts = [Vector(p) for p in path]
        r = [radius] * len(pts) if isinstance(radius, (int, float)) else radius
        rings, side = [], None
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if side is None:
                side = t.cross(Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))).normalized()
            else:
                side = (side - t * side.dot(t)).normalized()
            up = t.cross(side)
            k = squash or 1.
            rings.append([p + (side * math.cos(a) * r[i] + up * math.sin(a) * r[i] * k) for a in
                          (j * math.tau / sides for j in range(sides))])
        along = 0
        tile = TILE.get(mat, 1.)
        for i in range(len(rings) - 1):
            step = (pts[i + 1] - pts[i]).length / tile
            for j in range(sides):
                k = (j + 1) % sides
                u, w = j / sides, (j + 1) / sides
                self.quad(mat, *(tuple(q) for q in (rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j])),
                          uv=((u, along), (w, along), (w, along + step), (u, along + step)))
            along += step
        if cap:
            self.poly(mat, [tuple(p) for p in reversed(rings[0])])
            self.poly(mat, [tuple(p) for p in rings[-1]])

    def lathe(self, mat, x, z, profile, sides=16, turn=0.):
        """Revolve (radius, y) pairs about a vertical axis at x, z."""
        for (r, y), (s, w) in zip(profile, profile[1:]):
            for j in range(sides):
                a, b = turn + j * math.tau / sides, turn + (j + 1) * math.tau / sides
                p = lambda q, t, h: (x + q * math.cos(t), h, z + q * math.sin(t))
                face = [p(r, a, y), p(s, a, w), p(s, b, w), p(r, b, y)]
                if r < 1e-6:
                    face = face[1:]
                    face = [p(0, a, y), face[0], face[1]]
                elif s < 1e-6:
                    face = [face[0], face[1], face[3]]
                self.poly(mat, face)

    def wall(self, mat, frame, x0, x1, y0, y1, holes=(), cell=2.1):
        """Flat wall in a local frame with rectangular openings, cut into cells of similar size."""
        xs, ys = {x0, x1}, {y0, y1}
        for a, b, c, d in holes:
            xs |= {max(x0, a), min(x1, b)}
            ys |= {max(y0, c), min(y1, d)}

        def split(v):
            v = sorted(v)
            out = [v[0]]
            for a, b in zip(v, v[1:]):
                n = max(1, round((b - a) / cell))
                out += [a + (b - a) * i / n for i in range(1, n + 1)]
            return out
        xs, ys = split(xs), split(ys)
        t = TILE.get(mat, 1.)
        for a, b in zip(xs, xs[1:]):
            for c, d in zip(ys, ys[1:]):
                mx, my = (a + b) / 2, (c + d) / 2
                if any(p < mx < q and r < my < s for p, q, r, s in holes):
                    continue
                self.quad(mat, frame(a, c, 0), frame(b, c, 0), frame(b, d, 0), frame(a, d, 0),
                          uv=((a / t, c / t), (b / t, c / t), (b / t, d / t), (a / t, d / t)))

    def bar(self, mat, frame, x0, x1, y0, y1, d0, d1, back=False):
        """Box in a wall frame. d is the distance in front of the wall plane."""
        p = lambda x, y, d: frame(x, y, d)
        self.quad(mat, p(x0, y0, d1), p(x1, y0, d1), p(x1, y1, d1), p(x0, y1, d1))
        self.quad(mat, p(x0, y0, d0), p(x0, y0, d1), p(x0, y1, d1), p(x0, y1, d0))
        self.quad(mat, p(x1, y0, d1), p(x1, y0, d0), p(x1, y1, d0), p(x1, y1, d1))
        self.quad(mat, p(x0, y1, d1), p(x1, y1, d1), p(x1, y1, d0), p(x0, y1, d0))
        self.quad(mat, p(x0, y0, d0), p(x1, y0, d0), p(x1, y0, d1), p(x0, y0, d1))
        if back:
            self.quad(mat, p(x1, y0, d0), p(x0, y0, d0), p(x0, y1, d0), p(x1, y1, d0))

    def bar_line(self, mat, a, b, width, height, y=0.):
        """Upright bar along the segment a-b, resting on it."""
        l = math.hypot(b[0] - a[0], b[2] - a[2])
        nx, nz = -(b[2] - a[2]) / l * width / 2, (b[0] - a[0]) / l * width / 2
        q = lambda p, s, h: (p[0] + s * nx, p[1] + y + h, p[2] + s * nz)
        for s in (-1, 1):
            self.quad(mat, q(a, s, 0), q(b, s, 0), q(b, s, height), q(a, s, height))
        self.quad(mat, q(a, -1, height), q(b, -1, height), q(b, 1, height), q(a, 1, height))
        for p in (a, b):
            self.quad(mat, q(p, -1, 0), q(p, 1, 0), q(p, 1, height), q(p, -1, height))

    def merge(self, other, move=lambda p: p):
        for mat, (v, f, t) in other.parts.items():
            V, F, T = self.parts[mat]
            n = len(V)
            V.extend(move(p) for p in v)
            F.extend(tuple(i + n for i in q) for q in f)
            T.extend(t)

    def add(self, other, cx=0., cz=0., degrees=0.):
        """Take over everything another kit made, turned about (cx, cz). Positive angles turn +x towards +z."""
        a = math.radians(degrees)
        c, s = math.cos(a), math.sin(a)
        at = lambda x, z: (cx + (x - cx) * c - (z - cz) * s, cz + (x - cx) * s + (z - cz) * c)
        lift = lambda p: (lambda q: (q[0], p[1], q[1]))(at(p[0], p[2]))
        self.merge(other, lift)
        w, o = self.walk, other.walk
        w.floors.extend([lift(p) for p in f] for f in o.floors)
        w.banks.extend([lift(p) for p in f] for f in o.banks)
        w.posts.extend((*at(x, z), r, top) for x, z, r, top in o.posts)
        w.walls.extend((top, [at(*p) for p in pts]) for top, pts in o.walls)
        w.plan.extend((kind, [at(*p) for p in pts]) for kind, pts in o.plan)
        self.signs.extend(dict(q, at=[round(v, 3) for v in lift(q['at'])], turn=round(q['turn'] - degrees, 2)) for q in other.signs)
        for name, rows in other.places.items():
            self.places.setdefault(name, []).extend((*lift(p[:3]), p[3] - a, *p[4:]) for p in rows)

    def objects(self, name, smooth=()):
        """One Blender object per material. Faces keep their own corners so edges stay crisp."""
        made = []
        for mat, (v, f, t) in self.parts.items():
            made.append(mesh(name + '.' + mat, mat, v, f, t, mat in smooth))
        return made


def frame(ox, oz, dx, dz):
    """Wall frame at (ox, oz). (dx, dz) runs to the right for someone facing the wall."""
    n = math.hypot(dx, dz)
    dx, dz = dx / n, dz / n
    # Outward normal of the wall: towards the viewer.
    return lambda x, y, d: (ox + dx * x - dz * d, y, oz + dz * x + dx * d)


def area(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2


def triangles(pts):
    from mathutils.geometry import tessellate_polygon
    out = []
    for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in pts]]):
        a, b, c = (pts[i] for i in t)
        # Upward facing with y up: clockwise in (x, z).
        s = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        out.append(tuple(t) if s < 0 else tuple(reversed(t)))
    return out


def planar(pts, tile):
    # Newell's sum also holds for quads whose first corners fall together.
    ax, ay, az = (abs(sum((p[i] - q[i]) * (p[j] + q[j]) for p, q in zip(pts, [*pts[1:], pts[0]]))) for i, j in ((1, 2), (2, 0), (0, 1)))
    if ay >= ax and ay >= az:
        return [(p[0] / tile, -p[2] / tile) for p in pts]
    if ax > az:
        return [(p[2] / tile, p[1] / tile) for p in pts]
    return [(p[0] / tile, p[1] / tile) for p in pts]


MATERIALS = {}


def material(name):
    if name not in MATERIALS:
        m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
        m.use_nodes = True
        MATERIALS[name] = m
    return MATERIALS[name]


def mesh(name, mat, verts, faces, uvs=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, -z, y) for x, y, z in verts], [], faces)
    if uvs:
        layer = me.uv_layers.new(name='UVMap')
        flat = [c for uv in uvs for (u, v) in uv for c in (u, 1 - v)]   # the web loader flips images
        layer.data.foreach_set('uv', flat)
    me.materials.append(material(mat))
    me.validate(clean_customdata=False)
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def weld(ob, distance=1e-4):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=distance)
    bm.to_mesh(ob.data)
    bm.free()
    return ob
