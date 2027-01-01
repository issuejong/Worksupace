"""Ground of the whole campus: roads, walks, yards and slopes from layout.py, cut into one surface.

Road centre lines carry measured heights. A smooth surface through them gives every paved spot its
level, and the natural slopes bend to meet it. Where two surfaces end at different heights the gap is
closed by a kerb or a retaining wall, so nothing can be seen through."""
import heapq
import math
from pathlib import Path

import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

import layout
from kit import Kit, TILE, mesh
from outdoor import RAILS, Stand, chains, deck, flight, stand

RAW = np.load(Path(__file__).with_name('terrain.npz'))
AROUND = np.load(Path(__file__).with_name('around.npz'))
CX, CZ, REACH = 20., 20., 345.                    # the surrounding model starts at this radius
LOW, HIGH = (-252., -276.), (342., 312.)          # square that holds every paved surface
STREET = [(-196, -247), (-178, -251.5), (-158, -256.4), (-144, -260), (-118, -269)]      # below the back gate
GRID = 1.
BLEND = 11.                                       # metres over which a slope returns to its natural height


def natural(x, z):
    a, low, step = RAW['height'] / 100, float(RAW['low']), float(RAW['step'])
    u, v = np.clip((np.asarray(x, float) - low) / step, 0, a.shape[1] - 1.001), np.clip((np.asarray(z, float) - low) / step, 0, a.shape[0] - 1.001)
    i, j = u.astype(int), v.astype(int)
    f, g = u - i, v - j
    h = (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g
    # The contours leave a hump where the photograph shows a street at the foot of the back gate. Its level is an estimate.
    x, z = np.asarray(x, float), np.asarray(z, float)
    d = np.full(np.shape(h), 99.)
    for (p, q), (r, s) in zip(STREET, STREET[1:]):
        t = np.clip(((x - p) * (r - p) + (z - q) * (s - q)) / ((r - p)**2 + (s - q)**2), 0, 1)
        d = np.minimum(d, np.hypot(x - p - (r - p) * t, z - q - (s - q) * t))
    beyond = z < np.interp(x, [p[0] for p in STREET], [p[1] for p in STREET])
    d = np.where(beyond, np.minimum(d, np.maximum(0, np.maximum(-198 - x, x + 116))), d)
    w = np.clip((26 - d) / 13, 0, 1)
    w = w * w * (3 - 2 * w) * np.clip((REACH - 3 - np.hypot(x - CX, z - CZ)) / 12, 0, 1)
    return h + (-36.8 - h) * w


def within(x, z, pts):
    """Points inside a polygon, for arrays."""
    ok = np.zeros(np.shape(x), bool)
    for (a, b), (c, d) in zip(pts, pts[1:] + pts[:1]):
        if b != d:
            ok ^= ((b > z) != (d > z)) & (x < (c - a) * (z - b) / (d - b) + a)
    return ok


def tread(line, x, z):
    """Height of a flight of steps beside its middle line."""
    best = None
    for (a, b, y), (c, d, h) in zip(line, line[1:]):
        t = min(1., max(0., ((x - a) * (c - a) + (z - b) * (d - b)) / ((c - a)**2 + (d - b)**2)))
        away = math.dist((x, z), (a + (c - a) * t, b + (d - b) * t))
        if best is None or away < best[0]:
            best = away, y + (h - y) * t
    return best[1]


def relax(u, area, fixed, sweeps, screen=0.):
    """Smooth surface over area through the fixed cells. Nothing crosses the outline of the area."""
    pad = lambda a: np.pad(a, 1)
    D = pad(area)
    free = D & ~pad(fixed)
    u = pad(np.where(area, u, 0.))
    near = lambda a: (a[:-2, 1:-1], a[2:, 1:-1], a[1:-1, :-2], a[1:-1, 2:])
    n = sum(q.astype('f8') for q in near(D)) + screen
    j, i = np.indices(area.shape)
    turns = [free[1:-1, 1:-1] & ((i + j) % 2 == k) & (n > 0) for k in (0, 1)]
    n = np.maximum(n, 1)
    core = u[1:-1, 1:-1]
    for _ in range(sweeps):
        for t in turns:
            s = sum(near(u))[t] / n[t]
            core[t] += 1.86 * (s - core[t])
    return core.copy()


class Ground:
    def __init__(self):
        self.shapes = layout.SHAPES
        self.xs, self.zs = np.arange(LOW[0], HIGH[0] + .1, GRID), np.arange(LOW[1], HIGH[1] + .1, GRID)
        self.X, self.Z = np.meshgrid(self.xs, self.zs)
        self.base = natural(self.X, self.Z)
        self.label = np.full(self.X.shape, -1)
        for i, s in enumerate(self.shapes):
            self.stamp(s['pts'], i)
        for p in layout.HOLES:
            self.stamp(p, -2)
        self.levels = {}
        for name in dict.fromkeys(s['level'] for s in self.shapes if not s['soft']):
            self.levels[name] = self.solve(name)
        self.slope()
        self.cut()

    def stamp(self, pts, i):
        x, z = [p[0] for p in pts], [p[1] for p in pts]
        a, b = np.searchsorted(self.xs, (min(x), max(x) + 1e-6))
        c, d = np.searchsorted(self.zs, (min(z), max(z) + 1e-6))
        if a < b and c < d:
            q = within(self.X[c:d, a:b], self.Z[c:d, a:b], pts)
            self.label[c:d, a:b][q] = i

    def cell(self, x, z):
        return int(round((z - LOW[1]) / GRID)), int(round((x - LOW[0]) / GRID))

    def solve(self, name):
        mine = [i for i, s in enumerate(self.shapes) if s['level'] == name and not s['soft']]
        area = np.isin(self.label, mine)
        if all(self.shapes[i]['y'] is not None for i in mine):
            return None
        rows, cols = np.any(area, 1).nonzero()[0], np.any(area, 0).nonzero()[0]
        J, I = slice(max(0, rows[0] - 3), rows[-1] + 4), slice(max(0, cols[0] - 3), cols[-1] + 4)
        u, n = np.zeros(area.shape), np.zeros(area.shape)
        for i in mine:
            s = self.shapes[i]
            if s['y'] is not None:
                q = self.label == i
                u[q], n[q] = s['y'], 1
            for line in s['lines']:
                for (x, z, y), (v, w, h) in zip(line, line[1:]):
                    m = max(1, int(math.dist((x, z), (v, w)) / .5))
                    for t in range(m + 1):
                        c = self.cell(x + (v - x) * t / m, z + (w - z) * t / m)
                        if area[c] and self.shapes[self.label[c]]['y'] is None:
                            u[c] += y + (h - y) * t / m
                            n[c] += 1
        fixed = n > 0
        u = np.where(fixed, u / np.maximum(n, 1), self.base)
        out = np.full(area.shape, np.nan)
        got = relax(u[J, I], area[J, I], fixed[J, I], 420)
        out[J, I] = np.where(area[J, I], got, np.nan)
        return self.spread(out, 4)

    def spread(self, a, times):
        """Carry a surface a few cells beyond its outline so that corners can be read."""
        for _ in range(times):
            p, q = np.pad(np.nan_to_num(a), 1), np.pad(~np.isnan(a), 1).astype(float)
            s = p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]
            n = q[:-2, 1:-1] + q[2:, 1:-1] + q[1:-1, :-2] + q[1:-1, 2:]
            a = np.where(np.isnan(a) & (n > 0), s / np.maximum(n, 1), a)
        return a

    def read(self, a, x, z):
        u, v = np.clip((np.asarray(x, float) - LOW[0]) / GRID, 0, a.shape[1] - 1.001), np.clip((np.asarray(z, float) - LOW[1]) / GRID, 0, a.shape[0] - 1.001)
        i, j = u.astype(int), v.astype(int)
        f, g = u - i, v - j
        w = [(1 - f) * (1 - g), f * (1 - g), (1 - f) * g, f * g]
        p = [a[j, i], a[j, i + 1], a[j + 1, i], a[j + 1, i + 1]]
        s = sum(np.nan_to_num(q) * k for q, k in zip(p, w))
        n = sum(~np.isnan(q) * k for q, k in zip(p, w))
        return s / np.maximum(n, 1e-6)

    def height(self, i, x, z):
        """Height of surface i at points, without its lift. -1 is the natural ground."""
        s = self.shapes[i] if i >= 0 else None
        if s is None or s['soft']:
            return natural(x, z) + self.read(self.shift, x, z)
        return np.full(np.shape(x), float(s['y'])) if s['y'] is not None else self.read(self.levels[s['level']], x, z)

    def slope(self):
        """Offset of the natural ground that makes it meet the paved surfaces."""
        soft = np.isin(self.label, [-1] + [i for i, s in enumerate(self.shapes) if s['soft']])
        d = np.zeros(self.X.shape)
        hard = np.zeros(self.X.shape, bool)
        for i, s in enumerate(self.shapes):
            if s['soft']:
                continue
            q = self.label == i
            d[q] = self.height(i, self.X[q], self.Z[q]) - self.base[q]
            hard |= q
        # Steps and seating carry the slope beside them.
        for s in layout.STEPS:
            if not s['hole']:
                continue
            q = within(self.X, self.Z, layout.step_outline(s))
            for (x, z, y), (v, w, h) in zip(s['line'], s['line'][1:]):
                t = ((self.X - x) * (v - x) + (self.Z - z) * (w - z)) / ((v - x)**2 + (w - z)**2)
                e = q & (t >= -.02) & (t <= 1.02)
                d[e] = (y + (h - y) * np.clip(t[e], 0, 1)) - .12 - self.base[e]
            hard |= q
        for s in layout.STANDS:
            q, rows = within(self.X, self.Z, s['inner'] + s['outer'][::-1]), Stand(s)
            near = np.minimum.reduce([np.hypot(self.X[q] - x, self.Z[q] - z) for a, b in zip(s['inner'], s['inner'][1:]) for x, z in ((a[0] + (b[0] - a[0]) * t / 8, a[1] + (b[1] - a[1]) * t / 8) for t in range(9))])
            d[q] = np.interp(near, rows.depth[1:], rows.level) - .1 - self.base[q]
            hard |= q
        area = soft | hard
        rim = np.zeros(area.shape, bool)
        rim[0], rim[-1], rim[:, 0], rim[:, -1] = True, True, True, True
        got = relax(np.where(hard, d, 0.), area, hard | rim, 260, (GRID / BLEND)**2)
        self.shift = self.spread(np.where(area, got, np.nan), 8)
        self.shift[np.isnan(self.shift)] = 0

    # Cutting -----------------------------------------------------------------------
    def cut(self):
        pts, edges = [], []

        def ring(p, step):
            n = len(pts)
            for (a, b), (c, d) in zip(p, p[1:] + p[:1]):
                m = max(1, math.ceil(math.dist((a, b), (c, d)) / step))
                pts.extend((a + (c - a) * t / m, b + (d - b) * t / m) for t in range(m))
            edges.extend((i, i + 1) for i in range(n, len(pts) - 1))
            edges.append((len(pts) - 1, n))
        turns = AROUND['height'].shape[1]
        ring([(CX + REACH * math.cos(i * math.tau / turns), CZ + REACH * math.sin(i * math.tau / turns)) for i in range(turns)], 99)
        self.rim = len(pts)
        for s in self.shapes:
            far = s['name'] in ('north town', 'park')
            ring(s['pts'], 14. if far else 9. if s['y'] is not None else 3.6)
            for line in s['lines']:
                for (x, z, _), (v, w, _) in zip(line, line[1:]):
                    m = max(1, round(math.dist((x, z), (v, w)) / 3.4))
                    pts.extend((x + (v - x) * t / m, z + (w - z) * t / m) for t in range(m))
        for p in layout.HOLES:
            ring(p, 5.)
        rnd = np.random.default_rng(5)
        for step, near in ((4.6, True), (13., False)):
            gx, gz = np.meshgrid(np.arange(-330, 370, step), np.arange(-330, 370, step))
            gx, gz = (g + rnd.uniform(-.28, .28, g.shape) * step for g in (gx, gz))
            r = np.hypot(gx - CX, gz - CZ)
            i, j = np.clip(((gx - LOW[0]) / GRID).round().astype(int), 0, len(self.xs) - 1), np.clip(((gz - LOW[1]) / GRID).round().astype(int), 0, len(self.zs) - 1)
            lab = self.label[j, i]
            inner = (gx > -238) & (gx < 322) & (gz > -236) & (gz < 232)
            town = np.isin(lab, [k for k, s in enumerate(self.shapes) if s['name'] in ('north town', 'park')])
            soft = np.isin(lab, [-1] + [k for k, s in enumerate(self.shapes) if s['soft']])
            fine = inner & ~town & soft
            q = (fine if near else (~inner | town) & soft) & (r < REACH - step * .6)
            pts.extend(zip(gx[q].tolist(), gz[q].tolist()))
        v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 0, 2e-3)
        self.v = np.array([tuple(p) for p in v])
        self.t = np.array([tuple(q) for q in f])
        c = self.v[self.t].mean(1)
        lab = np.full(len(c), -1)
        for i, s in enumerate(self.shapes):
            lab[within(c[:, 0], c[:, 1], s['pts'])] = i
        for p in layout.HOLES:
            lab[within(c[:, 0], c[:, 1], p)] = -2
        lab[within(c[:, 0], c[:, 1], layout.PLAZA)] = -3          # plaza.py brings its own ground
        keep = lab > -3
        self.t, self.lab = self.t[keep], lab[keep]
        self.under = self.lab == -2
        self.absorb()
        self.extend()
        self.levels_at()

    def extend(self):
        """Carry the surfaces on below the footprints beside them. A wall that stands back from its outline then
        rises from paving or soil instead of a gap. Paving reaches further than soil."""
        edge, near = {}, [[] for _ in self.t]
        for n, t in enumerate(self.t.tolist()):
            for i in range(3):
                edge.setdefault(frozenset((t[i], t[i - 1])), []).append(n)
        for pair in edge.values():
            if len(pair) == 2:
                near[pair[0]].append(pair[1])
                near[pair[1]].append(pair[0])
        mid = self.v[self.t].mean(1).tolist()
        paved = lambda i: i >= 0 and not self.shapes[i]['soft'] and self.shapes[i]['mat'] not in ('grass', 'soil')
        todo = [(0. if paved(self.lab[n]) else 3., n, self.lab[n]) for n in np.nonzero(~self.under)[0].tolist() if any(self.under[m] for m in near[n])]
        heapq.heapify(todo)
        while todo:
            far, n, i = heapq.heappop(todo)
            if self.under[n]:
                if self.lab[n] != -2:
                    continue
                self.lab[n] = i
            for m in near[n]:
                if self.lab[m] == -2:
                    heapq.heappush(todo, (far + math.dist(mid[n], mid[m]), m, i))
        self.lab[self.lab == -2] = -1

    def absorb(self):
        """Hand hair-thin strips of soil between two outlines to the pavement along their longest side."""
        soft = lambda i: i < 0 or self.shapes[i]['soft']
        for _ in range(3):
            edge = {}
            for n, t in enumerate(self.t.tolist()):
                for i in range(3):
                    edge.setdefault(frozenset((t[i], t[i - 1])), []).append(n)
            for n, t in enumerate(self.t.tolist()):
                if self.under[n] or not soft(self.lab[n]):
                    continue
                p = self.v[t]
                sides = sorted(((math.dist(p[i], p[i - 1]), frozenset((t[i], t[i - 1]))) for i in range(3)), key=lambda s: -s[0])
                twice = abs((p[1][0] - p[0][0]) * (p[2][1] - p[0][1]) - (p[2][0] - p[0][0]) * (p[1][1] - p[0][1]))
                if twice / sides[0][0] > .3:
                    continue
                for _, e in sides[:2]:
                    near = [self.lab[m] for m in edge[e] if m != n and not soft(self.lab[m])]
                    if near:
                        self.lab[n] = near[0]
                        break

    def levels_at(self):
        """Height of every triangle corner."""
        self.h = np.zeros(self.t.shape)
        vx, vz, open_ = self.v[:, 0], self.v[:, 1], ~self.under
        for i in np.unique(self.lab):
            q = self.lab == i
            c = self.t[q]
            self.h[q] = self.height(i, vx[c], vz[c])
        # Natural ground takes the exact level of the pavement it touches.
        soft = np.array([i < 0 or self.shapes[i]['soft'] for i in self.lab])
        touch = {}
        for t, h in zip(self.t[~soft & open_], self.h[~soft & open_]):
            for a, y in zip(t, h):
                touch.setdefault(int(a), []).append(y)
        for k in np.nonzero(soft)[0]:
            for j in range(3):
                near = touch.get(int(self.t[k, j]))
                if near:
                    y = min(near, key=lambda q: abs(q - self.h[k, j]))
                    if abs(y - self.h[k, j]) < .8:
                        self.h[k, j] = y
        turns = AROUND['height'].shape[1]
        ring = {}
        r = np.hypot(vx - CX, vz - CZ)
        for a in np.nonzero(r > REACH - .4)[0]:
            i = round(math.atan2(vz[a] - CZ, vx[a] - CX) % math.tau / math.tau * turns) % turns
            ring[int(a)] = float(AROUND['height'][1, i]) / 10 - (0 if AROUND['wood'][1, i] else 1.5)
        for k in range(len(self.t)):
            for j in range(3):
                if int(self.t[k, j]) in ring:
                    self.h[k, j] = ring[int(self.t[k, j])]
        self.h += np.array([self.shapes[i]['lift'] if i >= 0 else 0. for i in self.lab])[:, None]
        self.meet_plaza()
        self.sink()
        # Lookup by place.
        self.grid = {}
        for k, (a, b, c) in enumerate(self.v[self.t]):
            if self.under[k]:
                continue
            for i in range(int(min(a[0], b[0], c[0]) // 8), int(max(a[0], b[0], c[0]) // 8) + 1):
                for j in range(int(min(a[1], b[1], c[1]) // 8), int(max(a[1], b[1], c[1]) // 8) + 1):
                    self.grid.setdefault((i, j), []).append(k)

    def meet_plaza(self):
        """Surfaces that touch the plaza end at its level: zero around the square, the forecourt behind the hall."""
        rim = {}
        P = layout.PLAZA
        for a, (x, z) in enumerate(self.v.tolist()):
            for (p, q), (u, w) in zip(P, P[1:] + P[:1]):
                l = math.dist((p, q), (u, w))
                t = ((x - p) * (u - p) + (z - q) * (w - q)) / l**2
                if -1e-4 < t < 1.0001 and abs((x - p) * (w - q) - (z - q) * (u - p)) / l < 2e-3:
                    rim[a] = 0. if z < 48.41 else 2.5
        for k, t in enumerate(self.t.tolist()):
            lift = self.shapes[self.lab[k]]['lift'] if self.lab[k] >= 0 else 0.
            for j, a in enumerate(t):
                if a in rim and abs(self.h[k, j] - lift - rim[a]) < 1.3:
                    self.h[k, j] = rim[a] + lift

    def sink(self):
        """Levels below buildings and stairs: those of the surface beside them, and always less than the treads."""
        touch = {}
        for k in np.nonzero(~self.under)[0]:
            for a, y in zip(self.t[k].tolist(), self.h[k].tolist()):
                touch.setdefault(a, []).append((self.lab[k], y))
        for k in np.nonzero(self.under)[0]:
            for j, a in enumerate(self.t[k].tolist()):
                same = [y for i, y in touch.get(a, ()) if i == self.lab[k]] or [y for _, y in touch.get(a, ())]
                x, z = self.v[a]
                self.h[k, j] = min(same) if same else float(natural(x, z) + self.read(self.shift, x, z)) - .4
        c = self.v[self.t].mean(1)
        for s in layout.STANDS:
            # A plane from below the field at the front to just under the last row behind.
            rows = Stand(s)
            steep = .65 if any(entry for *_, entry in s['aisles']) else 9.      # steps that start on the field lie lower
            for k in np.nonzero(self.under & within(c[:, 0], c[:, 1], rows.outline))[0]:
                for j, a in enumerate(self.t[k].tolist()):
                    far = math.dist(self.v[a], rows(rows.near(*self.v[a]), 0.))
                    self.h[k, j] = s['foot'] - .3 if far < .05 else min(float(np.interp(far, rows.depth[1:], rows.level)), s['foot'] + far * steep) - .15
        for s in layout.STEPS:
            if not s['hole']:
                continue
            inside = self.under & within(c[:, 0], c[:, 1], layout.step_outline(s))
            for k in np.nonzero(inside)[0]:
                for j, a in enumerate(self.t[k].tolist()):
                    self.h[k, j] = min(self.h[k, j], tread(s['line'], *self.v[a]) - .2)

    def at(self, x, z):
        """Height and surface name at one spot, or None where a building stands."""
        for k in self.grid.get((int(x // 8), int(z // 8)), ()):
            a, b, c = self.v[self.t[k]]
            det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(det) < 1e-9:
                continue
            u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (z - a[1])) / det
            w = ((b[0] - a[0]) * (z - a[1]) - (x - a[0]) * (b[1] - a[1])) / det
            if u > -1e-4 and w > -1e-4 and u + w < 1.0002:
                h = self.h[k]
                i = self.lab[k]
                return float(h[0] + (h[1] - h[0]) * u + (h[2] - h[0]) * w), self.shapes[i]['name'] if i >= 0 else 'wood'
        return None

    def y(self, x, z, other=0.):
        q = self.at(x, z)
        return q[0] if q else other


_ground = None


def ground():
    global _ground
    if _ground is None:
        _ground = Ground()
    return _ground


FACE = dict(wood='forest', soil='forest')


def surface(k, g):
    """Meshes with shared corners, so that slopes shade smoothly, and the walls between levels."""
    sets = {}
    for t, h, i, under in zip(g.t, g.h, g.lab, g.under):
        s = g.shapes[i] if i >= 0 else None
        mat = s['mat'] if s else 'wood'
        at, verts, faces, uvs = sets.setdefault(mat, ({}, [], [], []))
        p = [(float(g.v[a][0]), float(y), float(g.v[a][1])) for a, y in zip(t, h)]
        if (p[1][0] - p[0][0]) * (p[2][2] - p[0][2]) - (p[2][0] - p[0][0]) * (p[1][2] - p[0][2]) > 0:
            p.reverse()
        # Faces that dip below a building or stand up like a kerb keep their own corners, or they would tilt the paving beside them.
        (ux, uy, uz), (vx, vy, vz) = (tuple(c - d for c, d in zip(q, p[0])) for q in p[1:])
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        apart = bool(under), mat not in FACE and abs(ny) < .5 * math.sqrt(nx * nx + ny * ny + nz * nz)
        f = []
        for q in p:
            key = *(round(c, 3) for c in q), apart
            if key not in at:
                at[key] = len(verts)
                verts.append(q)
            f.append(at[key])
        if len(set(f)) < 3:
            continue
        a, tile = math.radians(s['turn'] if s else 0), TILE.get(mat, 1.)
        cs, sn = math.cos(a), math.sin(a)
        faces.append(tuple(f))
        uvs.append([((x * cs + z * sn) / tile, (z * cs - x * sn) / tile) for x, _, z in p])
        if s and s['walk'] and not under:
            k.walk.floors.append([tuple(q) for q in p])
    for mat, (_, verts, faces, uvs) in sets.items():
        k.extra.append(mesh('ground.' + mat, mat, verts, faces, uvs, smooth=True))
    edge = {}
    for n, (t, h) in enumerate(zip(g.t, g.h)):
        for i in range(3):
            a, b = int(t[i]), int(t[i - 1])
            p, q = float(h[i]), float(h[i - 1])
            edge.setdefault((a, b) if a < b else (b, a), []).append((p, q, n) if a < b else (q, p, n))
    rails = {}
    for (a, b), s in edge.items():
        A, B = g.v[a], g.v[b]
        if len(s) == 1:
            # Beside the plaza or the rim: close the gap downwards.
            p, q, n = s[0]
            if math.dist(A, (CX, CZ)) < REACH - 1:
                k.quad('retain', (A[0], p - 1.4, A[1]), (B[0], q - 1.4, B[1]), (B[0], q, B[1]), (A[0], p, A[1]))
                # A lip below the paving of the plaza hides the seam between the two models.
                c, l = g.v[g.t[n]].mean(0), math.dist(A, B) or 1
                u, w = -(B[1] - A[1]) / l * .3, (B[0] - A[0]) / l * .3
                if (c[0] - A[0]) * u + (c[1] - A[1]) * w > 0:
                    u, w = -u, -w
                mat = g.shapes[g.lab[n]]['mat'] if g.lab[n] >= 0 else 'wood'
                k.quad(mat, (A[0], p, A[1]), (B[0], q, B[1]), (B[0] + u, q - .03, B[1] + w), (A[0] + u, p - .03, A[1] + w))
            continue
        (p, q, m), (r, t, n) = s[:2]
        drop = max(abs(p - r), abs(q - t))
        if drop < .004:
            continue
        up, down = (m, n) if p + q > r + t else (n, m)
        kind = g.shapes[g.lab[up]] if g.lab[up] >= 0 else None
        mat = 'granite' if drop < .36 else kind['wall'] if kind and kind['wall'] else 'retain'
        k.quad(mat, (A[0], min(p, r), A[1]), (B[0], min(q, t), B[1]), (B[0], max(q, t), B[1]), (A[0], max(p, r), A[1]))
        beside = any(within((A[0] + B[0]) / 2, (A[1] + B[1]) / 2, d['pts']) or within((A[0] * 3 + B[0]) / 4 + .2, (A[1] * 3 + B[1]) / 4, d['pts']) or within((A[0] + B[0] * 3) / 4 - .2, (A[1] + B[1] * 3) / 4, d['pts']) for d in layout.DECKS)
        if kind and kind['walk'] and kind['rail'] and not beside and not (g.under[m] or g.under[n]) and min(abs(p - r), abs(q - t)) > .75:
            rails.setdefault('tube' if kind['rail'] is True else kind['rail'], []).append(((A[0], max(p, r), A[1]), (B[0], max(q, t), B[1])))
    return rails


def plan(k, g):
    for s in g.shapes:
        if s['draw']:
            k.walk.draw(s['draw'], s['pts'])


def slopes(k, g, step=2.5, reach=5):
    """Coarse copy of the banks that rise beside a walk, so that the camera behind a visitor stays above them."""
    walked = np.isin(g.label, [i for i, s in enumerate(g.shapes) if s['walk']])
    near = sorted(((i, j) for i in range(-reach, reach + 1) for j in range(-reach, reach + 1) if i * i + j * j <= reach * reach), key=lambda q: q[0]**2 + q[1]**2)
    rows, cols = walked.shape
    at = {}

    def height(i, j):
        if (i, j) not in at:
            at[i, j] = g.y(LOW[0] + i * step, LOW[1] + j * step, None)
        return at[i, j]
    n = 0
    for i in range(int((HIGH[0] - LOW[0]) / step)):
        for j in range(int((HIGH[1] - LOW[1]) / step)):
            r, c = int((j + .5) * step), int((i + .5) * step)
            if walked[r, c]:
                continue
            foot = next(((r + a, c + b) for a, b in near if 0 <= r + a < rows and 0 <= c + b < cols and walked[r + a, c + b]), None)
            if foot is None:
                continue
            q = [height(i, j), height(i + 1, j), height(i + 1, j + 1), height(i, j + 1)]
            base = g.y(float(g.xs[foot[1]]), float(g.zs[foot[0]]), None)
            if None in q or base is None or max(q) < base + .7:
                continue
            p = [(LOW[0] + (i + a) * step, y, LOW[1] + (j + b) * step) for (a, b), y in zip(((0, 0), (1, 0), (1, 1), (0, 1)), q)]
            k.walk.banks.extend(([p[0], p[1], p[2]], [p[0], p[2], p[3]]))
            n += 1
    print('NOTE slopes', n)


def build():
    k = Kit()
    g = ground()
    plan(k, g)
    slopes(k, g)
    for style, parts in surface(k, g).items():
        for line in chains(parts):
            RAILS[style](k, line)
            for (x, y, z), (v, h, w) in zip(line, line[1:]):
                l = math.dist((x, z), (v, w)) or 1
                n = (-(w - z) / l * .03, (v - x) / l * .03)
                k.walk.wall([(x - n[0], z - n[1]), (v - n[0], w - n[1]), (v + n[0], w + n[1]), (x + n[0], z + n[1])], max(y, h) + 1.05)
    for s in layout.STEPS:
        flight(k, s, g)
    for d in layout.DECKS:
        deck(k, d, g)
    for s in layout.STANDS:
        stand(k, s, g)
    return k
