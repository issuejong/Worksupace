"""Steps, platforms, seating and railings that follow the ground."""
import math

from mathutils import Vector

from layout import strip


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


def edges(line, width):
    side = strip([(p[0], p[1]) for p in line], -width / 2, width / 2)
    n = len(line)
    return side[:n], side[n:][::-1]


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
    for i in range(len(line) - 1):
        (x, z, y), (v, w, h) = line[i], line[i + 1]
        l, rise = math.dist((x, z), (v, w)), h - y
        E = lambda t: (mix(L[i], L[i + 1], t), mix(R[i], R[i + 1], t))
        if abs(rise) / l < 1 / 14:
            (a, b), (c, d) = E(0), E(1)
            k.quad(mat, (a[0], y, a[1]), (b[0], y, b[1]), (d[0], h, d[1]), (c[0], h, c[1]))
            k.walk.floor([a, b, d, c], [y, y, h, h])
            for p, q in ((a, c), (b, d)):
                k.quad('retain', (p[0], foot(p, i, 0, y), p[1]), (q[0], foot(q, i, 1, h), q[1]), (q[0], h, q[1]), (p[0], y, p[1]))
            continue
        n = max(1, math.ceil(abs(rise) / .172))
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
        outer = edges(line, s['width'] + .5)
        for a, b in zip(inner, outer):
            for i in range(len(line) - 1):
                y, h = line[i][2] + .2, line[i + 1][2] + .2
                p, q, u, v = a[i], a[i + 1], b[i], b[i + 1]
                k.quad('granite', (p[0], y, p[1]), (q[0], h, q[1]), (v[0], h, v[1]), (u[0], y, u[1]))
                for e, f in ((p, q), (u, v)):
                    k.quad('granite', (e[0], min(y - 1.5, foot(e, i, 0, y)), e[1]), (f[0], min(h - 1.5, foot(f, i, 1, h)), f[1]), (f[0], h, f[1]), (e[0], y, e[1]))
            for i in (0, -1):
                y, p, u = line[i][2] + .2, a[i], b[i]
                k.quad('granite', (p[0], y - 1.5, p[1]), (u[0], y - 1.5, u[1]), (u[0], y, u[1]), (p[0], y, p[1]))
    inset = edges(line, s['width'] - .16)
    for name, side in zip(('left', 'right'), inset):
        if s['rail'] in ('both', name):
            railing(k, [(p[0], q[2] + .02, p[1]) for p, q in zip(side, line)], .92, s.get('tone') or ('alu' if stone else 'steel'), 1.7, 1)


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
            railing(k, [(x, y + .15, z) for x, y, z in at], .95, 'alu', 1.5, 3)
            for (x, z), (v, w) in zip(line, line[1:]):
                l = math.dist((x, z), (v, w))
                n = (-(w - z) / l * .09, (v - x) / l * .09)
                k.walk.wall([(x - n[0], z - n[1]), (v - n[0], w - n[1]), (v + n[0], w + n[1]), (x + n[0], z + n[1])], max(ys) + 1.1)
    for x, z in d['posts']:
        y = g.y(x, z, ys[0] - 9)
        top = (ys[0] + (ys[1] - ys[0]) * (x - pts[0][0]) / (pts[1][0] - pts[0][0]) if not flat else ys[0]) - t
        if top - y > .6:
            k.box('concrete', x - .32, x + .32, y - .5, top, z - .32, z + .32, skip='bt')


def stand(k, s, g):
    """Rows of seating between two lines with the same number of points."""
    a, b, n = s['inner'], s['outer'], s['rows']
    mix = lambda i, t: (a[i][0] + (b[i][0] - a[i][0]) * t, a[i][1] + (b[i][1] - a[i][1]) * t)
    rise = (s['top'] - s['low']) / n
    mat = s['mat']
    for i in range(len(a) - 1):
        if s['low'] > s['foot'] + .1:
            p, q = a[i], a[i + 1]
            k.quad('retain', (p[0], s['foot'], p[1]), (q[0], s['foot'], q[1]), (q[0], s['low'], q[1]), (p[0], s['low'], p[1]))
            k.walk.wall([p, q, mix(i + 1, .02), mix(i, .02)], s['low'])
        for r in range(n):
            y = s['low'] + rise * (r + 1)
            p, q, u, v = mix(i, r / n), mix(i + 1, r / n), mix(i + 1, (r + 1) / n), mix(i, (r + 1) / n)
            k.quad(mat, (p[0], y, p[1]), (q[0], y, q[1]), (u[0], y, u[1]), (v[0], y, v[1]))
            k.quad('concrete', (p[0], y - rise, p[1]), (q[0], y - rise, q[1]), (q[0], y, q[1]), (p[0], y, p[1]))
            k.walk.banks.append([(p[0], y, p[1]), (q[0], y, q[1]), (u[0], y, u[1])])
            k.walk.banks.append([(p[0], y, p[1]), (u[0], y, u[1]), (v[0], y, v[1])])
        # Aisles with half steps.
        l = math.dist(a[i], a[i + 1])
        m = int(l // 13)
        for j in range(max(1, m) if l > 6 else 0):
            t = (j + .5) / max(1, m)
            f = lambda o, w: (mix(i, w)[0] * (1 - t - o / l) + mix(i + 1, w)[0] * (t + o / l), mix(i, w)[1] * (1 - t - o / l) + mix(i + 1, w)[1] * (t + o / l))
            for r in range(n):
                y0 = s['low'] + rise * r
                p, q, u, v = f(-.6, (r - .45) / n), f(.6, (r - .45) / n), f(.6, r / n), f(-.6, r / n)
                if r == 0:
                    continue
                k.quad('granite', *((c[0], y0 + rise / 2, c[1]) for c in (p, q, u, v)))
                for e, h in ((p, q), (q, u), (v, p)):
                    k.quad('granite', (e[0], y0, e[1]), (h[0], y0, h[1]), (h[0], y0 + rise / 2, h[1]), (e[0], y0 + rise / 2, e[1]))
    for i in (0, len(a) - 1):
        for r in range(n):
            y = s['low'] + rise * (r + 1)
            p, q = mix(i, r / n), mix(i, (r + 1) / n)
            k.quad('retain', (p[0], s['foot'] - 1, p[1]), (q[0], s['foot'] - 1, q[1]), (q[0], y, q[1]), (p[0], y, p[1]))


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
