"""Steps, platforms, seating and railings that follow the ground."""
import math

from mathutils import Vector

from layout import strip
from kit import frame


def railing(k, line, h=1.05, mat='alu', step=1.6, mids=2, r=.024):
    """Tubular rail along points on the walking surface."""
    P = [Vector(p) for p in line]
    up = lambda y: [p + Vector((0, y, 0)) for p in P]
    k.tube(mat, up(h), r * 1.25, 5, cap=False)
    for i in range(mids):
        k.tube(mat, up(h * (i + 1) / (mids + 1)), r * .7, 4, cap=False)
    for a, b in zip(P, P[1:]):
        n = max(1, round((b - a).length / step))
        for i in range(n + (b is P[-1] or (b - P[-1]).length < 1e-6)):
            p = a.lerp(b, i / n)
            k.tube(mat, [p - Vector((0, .05, 0)), p + Vector((0, h, 0))], r, 4, cap=False)


def spans(line):
    """Straight pieces of a railing as (frame, length, height gained). Heights are added by lift()."""
    out = []
    for a, b in zip(line, line[1:]):
        l = math.dist((a[0], a[2]), (b[0], b[2]))
        if l > .05:
            out.append((a, b, l))
    return out


def beam(k, mat, a, b, y0, y1, half, l=None):
    """Sloping board between two points: y0 and y1 above the line, half its thickness to either side."""
    l = l or math.dist((a[0], a[2]), (b[0], b[2]))
    n = (-(b[2] - a[2]) / l * half, (b[0] - a[0]) / l * half)
    P = lambda p, h, s: (p[0] + n[0] * s, p[1] + h, p[2] + n[1] * s)
    k.quad(mat, P(a, y0, 1), P(b, y0, 1), P(b, y1, 1), P(a, y1, 1))
    k.quad(mat, P(b, y0, -1), P(a, y0, -1), P(a, y1, -1), P(b, y1, -1))
    k.quad(mat, P(a, y1, 1), P(b, y1, 1), P(b, y1, -1), P(a, y1, -1))
    k.quad(mat, P(a, y0, -1), P(b, y0, -1), P(b, y0, 1), P(a, y0, 1))


def post(k, mat, p, y0, y1, half):
    k.box(mat, p[0] - half, p[0] + half, p[1] + y0, p[1] + y1, p[2] - half, p[2] + half, skip='b')


def along(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def timber_rail(k, line, h=1.0, mat='plank'):
    """Square posts with a flat hand board and two planks below it."""
    for a, b, l in spans(line):
        n = max(1, round(l / 1.7))
        for i in range(n + 1):
            post(k, mat, along(a, b, i / n), -.3, h, .05)
        beam(k, mat, a, b, h, h + .05, .075, l)
        for y in (.32, .64):
            beam(k, mat, a, b, y, y + .10, .02, l)


def bar_rail(k, line, h=1.0, mat='greysteel', hand='plank'):
    """Steel balusters between two flats under a wooden handrail."""
    for a, b, l in spans(line):
        n = max(1, round(l / 1.5))
        for i in range(n + 1):
            post(k, mat, along(a, b, i / n), -.3, h, .025)
        m = max(1, round(l / .13))
        for i in range(m):
            p = along(a, b, (i + .5) / m)
            k.box(mat, p[0] - .009, p[0] + .009, p[1] + .1, p[1] + h - .06, p[2] - .009, p[2] + .009, skip='tb')
        for y in (.08, h - .08):
            beam(k, mat, a, b, y, y + .03, .018, l)
        beam(k, hand, a, b, h, h + .045, .035, l)


def key_rail(k, line, h=1.1, mat='keystone', bay=1.25):
    """Square steel tubes bent into a key pattern, one figure per bay, as on the bridge to the temple."""
    for a, b, l in spans(line):
        n = max(1, round(l / bay))
        for i in range(n + 1):
            post(k, mat, along(a, b, i / n), -.25, h, .03)
        for y in (.1, h - .05):
            beam(k, mat, a, b, y, y + .05, .025, l)
        for i in range(n):
            at = lambda u: along(a, b, (i + u) / n)
            for u0, u1, y in ((.16, .84, .28), (.16, .62, h - .24), (.38, .84, .5), (.38, .62, .68)):
                beam(k, mat, at(u0), at(u1), y, y + .035, .016)
            for u, y0, y1 in ((.16, .28, h - .2), (.84, .28, .53), (.62, .68, h - .2), (.38, .5, .71), (.84, h - .24, h - .05), (.38, .12, .28)):
                p = at(u)
                k.box(mat, p[0] - .016, p[0] + .016, p[1] + y0, p[1] + y1, p[2] - .016, p[2] + .016, skip='tb')


def glass_rail(k, line, h=1.1, mat='alu', glass='frosted'):
    """Milky panes between steel posts under a round rail."""
    for a, b, l in spans(line):
        n = max(1, round(l / 1.35))
        for i in range(n + 1):
            post(k, mat, along(a, b, i / n), -.15, h, .024)
        for i in range(n):
            p, q = along(a, b, (i + .05) / n), along(a, b, (i + .95) / n)
            k.quad(glass, (p[0], p[1] + .12, p[2]), (q[0], q[1] + .12, q[2]), (q[0], q[1] + h - .14, q[2]), (p[0], p[1] + h - .14, p[2]))
        k.tube(mat, [(a[0], a[1] + h, a[2]), (b[0], b[1] + h, b[2])], .03, 6, cap=False)


class Way:
    """Middle line with heights. way(s, o, h) lies s metres along it, o metres to the right and h above."""

    def __init__(self, line):
        self.line, self.at = line, [0.]
        for p, q in zip(line, line[1:]):
            self.at.append(self.at[-1] + math.dist(p[:2], q[:2]))
        side = strip([p[:2] for p in line], 1., 1.)[:len(line)]
        self.out = [(a - p[0], b - p[1]) for (a, b), p in zip(side, line)]
        self.length = self.at[-1]

    def __call__(self, s, o=0., h=0.):
        i = max(0, min(len(self.line) - 2, next((j for j, a in enumerate(self.at) if a >= s - 1e-6), len(self.at) - 1) - 1))
        f = (s - self.at[i]) / (self.at[i + 1] - self.at[i])
        p, q = (tuple(c + o * n for c, n in zip(self.line[j][:2], self.out[j])) for j in (i, i + 1))
        return p[0] + (q[0] - p[0]) * f, self.line[i][2] + (self.line[i + 1][2] - self.line[i][2]) * f + h, p[1] + (q[1] - p[1]) * f

    def bearing(self, s):
        """Direction of travel from +z towards +x."""
        a, b = self(max(0, s - .5)), self(min(self.length, s + .5))
        return math.atan2(b[0] - a[0], b[2] - a[2])

    def run(self, s0, s1, o=0., h=0., step=2.5):
        """Points from s0 to s1, with one at every bend."""
        n = max(1, math.ceil(abs(s1 - s0) / step))
        marks = sorted({*(s0 + (s1 - s0) * i / n for i in range(n + 1)), *(a for a in self.at if min(s0, s1) < a < max(s0, s1))})
        return [self(s, o, h) for s in (marks if s1 > s0 else marks[::-1])]


def edges(line, width):
    side = strip([(p[0], p[1]) for p in line], -width / 2, width / 2)
    n = len(line)
    return side[:n], side[n:][::-1]


def risers(line, total=None):
    """Number of steps on every stretch of a stair, none on a ramp or landing. A fixed total is shared out by height."""
    rise = [abs(q[2] - p[2]) if abs(q[2] - p[2]) / math.dist(p[:2], q[:2]) >= 1 / 14 else 0. for p, q in zip(line, line[1:])]
    if not total:
        return [max(1, math.ceil(r / .172 - 1e-6)) if r else 0 for r in rise]
    want = [r * total / sum(rise) for r in rise]
    n = [int(w) for w in want]
    for i in sorted(range(len(n)), key=lambda i: n[i] - want[i])[:total - sum(n)]:
        n[i] += 1
    return n


def flight(k, s, g):
    """Steps along a line of (x, z, y). Heights of the ends come from the ground they meet."""
    line = [list(p) for p in s['line']]
    for i, j, key in ((0, 1, 'a'), (-1, -2, 'b')):
        if s['snap'] in ('both', key):
            (x, z, y), (v, w, _) = line[i], line[j]
            l = math.dist((x, z), (v, w))
            near = g.at(x + (x - v) / l * .3, z + (z - w) / l * .3)
            if near and near[1] != 'wood' and abs(near[0] - y) < 1.6:
                line[i][2] = near[0]
    L, R = edges(line, s['width'])
    mat, stone = s['mat'], s['mat'] == 'granite'
    centre = lambda i, t: (line[i][0] + (line[i + 1][0] - line[i][0]) * t, line[i][1] + (line[i + 1][1] - line[i][1]) * t)

    def foot(p, i, t, y):
        """Where the side of a step ends: a little below the soil beside it."""
        c = centre(i, t)
        l = math.dist(p, c) or 1
        return min(y - .95, g.y(p[0] + (p[0] - c[0]) / l * .5, p[1] + (p[1] - c[1]) / l * .5, y) - .4)
    mix = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for i, n in enumerate(risers(line, s['count'])):
        (x, z, y), (v, w, h) = line[i], line[i + 1]
        l, rise = math.dist((x, z), (v, w)), h - y
        E = lambda t: (mix(L[i], L[i + 1], t), mix(R[i], R[i + 1], t))
        if not n:
            (a, b), (c, d) = E(0), E(1)
            k.quad(mat, (a[0], y, a[1]), (b[0], y, b[1]), (d[0], h, d[1]), (c[0], h, c[1]))
            k.walk.floor([a, b, d, c], [y, y, h, h])
            for p, q in ((a, c), (b, d)):
                k.quad('retain', (p[0], foot(p, i, 0, y), p[1]), (q[0], foot(q, i, 1, h), q[1]), (q[0], h, q[1]), (p[0], y, p[1]))
            continue
        for j in range(n):
            t0, t1 = j / n, (j + 1) / n
            lev = y + rise * (j + 1 if rise > 0 else j) / n
            low, top = (lev - rise / n, lev) if rise > 0 else (lev + rise / n, lev)
            (a, b), (c, d) = E(t0), E(t1)
            k.quad(mat, (a[0], lev, a[1]), (b[0], lev, b[1]), (d[0], lev, d[1]), (c[0], lev, c[1]))
            k.walk.floor([a, b, d, c], lev)
            p, q = (a, b) if rise > 0 else (c, d)
            k.quad(mat, (p[0], low, p[1]), (q[0], low, q[1]), (q[0], top, q[1]), (p[0], top, p[1]))
            if stone:
                o = (E(t0 + .05 / l) if rise > 0 else E(t1 - .05 / l))
                k.quad('nosing', (p[0], top + .003, p[1]), (q[0], top + .003, q[1]), (o[1][0], top + .003, o[1][1]), (o[0][0], top + .003, o[0][1]))
            for u, o in ((a, c), (b, d)):
                k.quad('retain' if stone else mat, (u[0], foot(u, i, t0, lev), u[1]), (o[0], foot(o, i, t1, lev), o[1]), (o[0], lev, o[1]), (u[0], lev, u[1]))
    if s['cheek'] and stone:
        inner = edges(line, s['width'] + .02)
        outer = edges(line, s['width'] + (.5 if s['cheek'] is True else 2 * s['cheek']))
        up = .2 if s['cheek'] is True else .42
        for a, b in zip(inner, outer):
            for i in range(len(line) - 1):
                y, h = line[i][2] + up, line[i + 1][2] + up
                p, q, u, v = a[i], a[i + 1], b[i], b[i + 1]
                k.quad('granite', (p[0], y, p[1]), (q[0], h, q[1]), (v[0], h, v[1]), (u[0], y, u[1]))
                for e, f in ((p, q), (u, v)):
                    k.quad('granite', (e[0], min(y - 1.5, foot(e, i, 0, y)), e[1]), (f[0], min(h - 1.5, foot(f, i, 1, h)), f[1]), (f[0], h, f[1]), (e[0], y, e[1]))
                k.walk.wall([p, q, v, u], max(y, h))
            for i in (0, -1):
                y, p, u = line[i][2] + up, a[i], b[i]
                k.quad('granite', (p[0], y - 1.5, p[1]), (u[0], y - 1.5, u[1]), (u[0], y, u[1]), (p[0], y, p[1]))
    inset = edges(line, s['width'] - .16)
    draw, tone = RAILS[s['style']], s['tone'] or ('alu' if stone or s['rail'] == 'middle' else 'steel')
    tone = dict(mat=tone) if s['style'] == 'tube' else dict(hand=s['tone']) if s['tone'] else {}
    wide = s['cheek'] is not True and s['cheek'] or 0
    if wide:
        inset = edges(line, s['width'] + wide)
    for name, side in zip(('left', 'right'), inset):
        if s['rail'] in ('both', 'all', name):
            draw(k, [(p[0], q[2] + .02 + (.42 if wide else 0), p[1]) for p, q in zip(side, line)], h=.62 if wide else .92, **tone)
            for (p, v), (q, w) in zip(zip(side, line), zip(side[1:], line[1:])):
                l = math.dist(p, q) or 1
                n = (-(q[1] - p[1]) / l * .03, (q[0] - p[0]) / l * .03)
                k.walk.wall([(p[0] - n[0], p[1] - n[1]), (q[0] - n[0], q[1] - n[1]), (q[0] + n[0], q[1] + n[1]), (p[0] + n[0], p[1] + n[1])], max(v[2], w[2]) + .95)
    if s['rail'] in ('middle', 'all'):
        # People keep to one side of the rail. It stops at every landing.
        for (x, z, y), (v, w, h) in zip(line, line[1:]):
            l = math.dist((x, z), (v, w))
            if abs(h - y) / l < 1 / 14 or l < 1:
                continue
            railing(k, [(x, y + .02, z), (v, h + .02, w)], .92, 'alu', 1.7, 1)
            n = (-(w - z) / l * .04, (v - x) / l * .04)
            k.walk.wall([(x - n[0], z - n[1]), (v - n[0], w - n[1]), (v + n[0], w + n[1]), (x + n[0], z + n[1])], max(y, h) + .9)


def deck(k, d, g):
    """Slab on columns with rails along its open edges."""
    pts, t = d['pts'], d['thick']
    ys = d['y'] if isinstance(d['y'], list) else [d['y']] * len(pts)
    level = {p: y for p, y in zip(pts, ys)}
    flat = min(ys) == max(ys)
    lift = lambda x, z: level.get((x, z), ys[0])
    k.sheet(d['mat'], pts, lift)
    k.sheet('concrete', pts, lambda x, z: lift(x, z) - t)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        y, h = level[a], level[b]
        k.quad('concrete', (a[0], y - t, a[1]), (b[0], h - t, b[1]), (b[0], h, b[1]), (a[0], y, a[1]))
    k.walk.floor(pts, ys)
    for line in (d['rail'], d['rail2']):
        if len(line) > 1:
            at = [(x, lift(x, z) if (x, z) in level else ys[0], z) for x, z in line]
            for a, b in zip(at, at[1:]):
                k.bar_line('concrete', a, b, .24, .16)
            RAILS[d['style']](k, [(x, y + .15, z) for x, y, z in at], h=1.)
            for (x, z), (v, w) in zip(line, line[1:]):
                l = math.dist((x, z), (v, w))
                n = (-(w - z) / l * .09, (v - x) / l * .09)
                k.walk.wall([(x - n[0], z - n[1]), (v - n[0], w - n[1]), (v + n[0], w + n[1]), (x + n[0], z + n[1])], max(ys) + 1.1)
    for x, z in d['posts']:
        y = g.y(x, z, ys[0] - 9)
        top = (ys[0] + (ys[1] - ys[0]) * (x - pts[0][0]) / (pts[1][0] - pts[0][0]) if not flat else ys[0]) - t
        if top - y > .6:
            k.box('concrete', x - .32, x + .32, y - .5, top, z - .32, z + .32, skip='bt')


class Stand:
    """Rows of seating that run parallel to an inner line until they meet the outline behind them."""

    def __init__(self, s):
        self.s, self.line, self.outline = s, s['inner'], s['inner'] + s['outer'][::-1]
        self.rows = s['rows']
        self.at = [0.]                                 # metres along the inner line at each of its points
        for p, q in zip(self.line, self.line[1:]):
            self.at.append(self.at[-1] + math.dist(p, q))
        n = len(self.line)
        unit = strip(self.line, 1., 1.)[:n]
        out = [(u[0] - p[0], u[1] - p[1]) for u, p in zip(unit, self.line)]
        m = n // 2
        side = 1 if self.holds(self.line[m][0] + out[m][0] * 2, self.line[m][1] + out[m][1] * 2) else -1
        self.out = [(a * side, b * side) for a, b in out]
        self.depth, self.level = [0.], []
        for tread, rise in self.rows:
            self.level.append((self.level[-1] if self.level else s['low']) + rise)
            self.depth.append(self.depth[-1] + tread)

    def holds(self, x, z):
        ok, p = False, self.outline
        for (a, b), (c, d) in zip(p, p[1:] + p[:1]):
            if (b > z) != (d > z) and x < (c - a) * (z - b) / (d - b) + a:
                ok = not ok
        return ok

    def __call__(self, t, d):
        """Place t metres along the inner line and d metres behind it."""
        i = max(0, min(len(self.line) - 2, next((j for j, a in enumerate(self.at) if a >= t - 1e-6), len(self.at) - 1) - 1))
        f = (t - self.at[i]) / (self.at[i + 1] - self.at[i])
        p, q = ((self.line[j][0] + self.out[j][0] * d, self.line[j][1] + self.out[j][1] * d) for j in (i, i + 1))
        return p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f

    def near(self, x, z):
        """Metres along the inner line next to a place."""
        best = None
        for (a, b), (c, d), t, u in zip(self.line, self.line[1:], self.at, self.at[1:]):
            f = min(1., max(0., ((x - a) * (c - a) + (z - b) * (d - b)) / ((c - a)**2 + (d - b)**2)))
            away = math.dist((x, z), (a + (c - a) * f, b + (d - b) * f))
            if best is None or away < best[0]:
                best = away, t + (u - t) * f
        return best[1]


def stand(k, s, g):
    """Seating people can climb: rows in level steps, with aisles whose steps are half as high. An open aisle starts
    on the field and cuts through the wall at the foot."""
    q, half = Stand(s), s['aisle'] / 2
    lanes = sorted((q.near(x, z), entry) for x, z, entry in s['aisles'])
    cuts = {*q.at, *(t + e for t, _ in lanes for e in (-half, half))}
    marks = sorted(c for c in cuts if 0 <= c <= q.at[-1])
    fine = []
    for a, b in zip(marks, marks[1:]):
        n = max(1, math.ceil((b - a) / s['piece'])) if b - a > .02 else 0
        fine += [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]
    lane = lambda a, b: next((entry for t, entry in lanes if abs((a + b) / 2 - t) < half), None)
    kept = [[q.holds(*q((a + b) / 2, (d + e) / 2)) for d, e in zip(q.depth, q.depth[1:])] for a, b in fine]

    def step(a, b, d, e, y, low, mat, left, right):
        """Level piece between a and b along the stand, d and e behind its front, with a face down to low."""
        p, u, v, w = q(a, d), q(b, d), q(b, e), q(a, e)
        k.quad(mat, (p[0], y, p[1]), (u[0], y, u[1]), (v[0], y, v[1]), (w[0], y, w[1]))
        k.quad('concrete', (p[0], low, p[1]), (u[0], low, u[1]), (u[0], y, u[1]), (p[0], y, p[1]))
        for on, m, n in ((left, p, w), (right, u, v)):
            if on is not None:
                k.quad('concrete', (m[0], on, m[1]), (n[0], on, n[1]), (n[0], y, n[1]), (m[0], y, m[1]))
        k.walk.floor([p, u, v, w], y)
    wall = s['low'] > s['foot'] + .1
    for i, (a, b) in enumerate(fine):
        entry = lane(a, b)
        beside = [lane(*fine[j]) if 0 <= j < len(fine) else None for j in (i - 1, i + 1)]
        if entry:                                      # steps from the field up to the row that lies at their height
            y, d, r = s['foot'], 0., 0
            while d < q.depth[-1] and (r == 0 or y < q.level[r - 1] - .01):
                d += .29
                r = next((n for n, e in enumerate(q.depth) if e > d + 1e-6), len(q.level))
                top = q.level[min(r - 1, len(q.level) - 1)]
                y = min(y + .19, top)
                step(a, b, d - .29, d, y, y - .19, 'granite', None, None)
            first, cut = r, d
        else:
            first, cut = 0, 0.
        for r, (d, e, y) in enumerate(zip(q.depth, q.depth[1:], q.level)):
            if not kept[i][r] or e <= cut + .01:
                continue
            low = y - s['rows'][r][1]
            side = [None if 0 <= j < len(fine) and kept[j][r] and not (lane(*fine[j]) and entry is None) else min(y - 1.3, s['foot'] if d < 5 else y - 1.3) for j in (i - 1, i + 1)]
            step(a, b, max(d, cut), e, y, low if r or not wall else s['foot'], s['mat'], *side)
            if r + 1 == len(q.level) or not kept[i][r + 1]:          # back of the last row
                p, u = q(a, e), q(b, e)
                k.quad('retain', (u[0], y - 2.5, u[1]), (p[0], y - 2.5, p[1]), (p[0], y, p[1]), (u[0], y, u[1]))
            elif entry is not None and e - .42 >= cut:
                h = y + s['rows'][r + 1][1] / 2
                step(a, b, e - .4, e, h, y, 'granite', y, y)
        if not entry and entry is not None and not wall:             # half step up to the first row
            h = s['foot'] + s['rows'][0][1] / 2
            step(a, b, -.4, 0, h, s['foot'] - .2, 'granite', s['foot'] - .2, s['foot'] - .2)
        if wall and not entry:
            p, u = q(a, 0), q(b, 0)
            k.quad('retain', (p[0], s['foot'] - .3, p[1]), (u[0], s['foot'] - .3, u[1]), (u[0], q.level[0], u[1]), (p[0], q.level[0], p[1]))
            k.walk.wall([p, u, q(b, .05), q(a, .05)], q.level[0])


def chains(parts):
    """Join short edges into polylines."""
    key = lambda p: tuple(round(c, 2) for c in p)
    ends = {}
    for a, b in parts:
        ends.setdefault(key(a), []).append((a, b))
        ends.setdefault(key(b), []).append((b, a))
    used, out = set(), []
    for start in sorted(ends, key=lambda p: len(ends[p])):
        for a, b in ends[start]:
            if (key(a), key(b)) in used:
                continue
            line = [a, b]
            used |= {(key(a), key(b)), (key(b), key(a))}
            while True:
                nxt = [q for p, q in ends[key(line[-1])] if (key(p), key(q)) not in used]
                if len(nxt) != 1:
                    break
                used |= {(key(line[-1]), key(nxt[0])), (key(nxt[0]), key(line[-1]))}
                line.append(nxt[0])
            out.append(line)
    return out


def emblem(k, fr, x, y, r, d=.1):
    """The university mark in a few plain blades: yellow, orange and red around an open middle."""
    for a, reach, wide, mat in ((-60, .66, .15, 'yellow'), (-29, .80, .19, 'markorange'), (-4, .98, .17, 'markred'), (27, 1.05, .20, 'yellow'), (61, .80, .20, 'markred'), (112, .80, .18, 'yellow'), (167, .92, .19, 'markred'), (231, .66, .19, 'markorange')):
        t = math.radians(a)
        u, v = (math.sin(t), math.cos(t)), (math.cos(t), -math.sin(t))
        p = [(u[0] * q * r + v[0] * w * r, u[1] * q * r + v[1] * w * r) for q, w in ((.16, -wide * .45), (.16, wide * .45), (reach * .82, wide), (reach, wide * .72), (reach * .94, -wide * .86))]
        k.poly(mat, [fr(x + a_, y + b_, d) for a_, b_ in p][::-1])
        for (a_, b_), (c_, e_) in zip(p, p[1:] + p[:1]):
            k.quad(mat, fr(x + a_, y + b_, d - .16), fr(x + c_, y + e_, d - .16), fr(x + c_, y + e_, d), fr(x + a_, y + b_, d))


def board(k, fr, x, y, d, title, w=.94, h=2.9):
    """Name board of a building: grey-brown panel under a white head with the mark of the university."""
    k.bar('boardgrey', fr, x - w / 2, x + w / 2, y - .4, y + h - .62, d - .1, d, back=True)
    k.bar('panel_white', fr, x - w / 2 - .02, x + w / 2 + .02, y + h - .62, y + h, d - .12, d + .02, back=True)
    k.label(fr, 'dongguk', x - .12, y + h - .24, d + .04, w * .6, .2, '#6b6460')
    k.label(fr, 'UNIVERSITY', x - .12, y + h - .42, d + .04, w * .6, .14, '#6b6460')
    emblem(k, fr, x + w * .3, y + h - .32, .13, d + .05)
    k.label(fr, title, x, y + h - .98, d + .02, w * .88, .22, '#ffffff', '#6f6660')
    p, _, q = fr(x, 0, d)
    k.walk.post(p, q, .5, y + h)


def hedge(k, line, width, height, mat='leafcore', sink=.3):
    """Clipped hedge with rounded shoulders. line holds (x, y, z) of the ground along its middle."""
    prof = [(-.5, -sink), (-.5, height * .72), (-.36, height * .95), (0, height * 1.02), (.36, height * .95), (.5, height * .72), (.5, -sink)]
    for (ax, ay, az), (bx, by, bz) in zip(line, line[1:]):
        l = math.dist((ax, az), (bx, bz))
        n = (-(bz - az) / l * width, (bx - ax) / l * width)
        for (o, h), (q, g) in zip(prof, prof[1:]):
            m = max(1, round(l / 1.4))
            for i in range(m):
                t, s = i / m, (i + 1) / m
                P = lambda u, w, e: (ax + (bx - ax) * u + n[0] * w, ay + (by - ay) * u + e, az + (bz - az) * u + n[1] * w)
                k.quad(mat, P(t, o, h), P(s, o, h), P(s, q, g), P(t, q, g))
    for (x, y, z), (qx, _, qz) in ((line[0], line[1]), (line[-1], line[-2])):
        l = math.dist((x, z), (qx, qz))
        n = (-(qz - z) / l * width, (qx - x) / l * width)
        k.poly(mat, [(x + n[0] * o, y + h, z + n[1] * o) for o, h in prof])


RAILS = dict(tube=lambda k, line, h=1.05, mat='alu': railing(k, line, h, mat, 1.7, 1 if h < 1 else 2), timber=timber_rail, brown=lambda k, line, h=1., mat='brownwood': timber_rail(k, line, h, mat),
             dark=lambda k, line, h=1., mat='darkplank': timber_rail(k, line, h, mat), bars=bar_rail, key=key_rail, frosted=glass_rail)
