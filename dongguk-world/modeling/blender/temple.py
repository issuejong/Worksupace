"""Jeonggagwon, the throne hall of Gyeonghuigung moved here in 1926 and to this site in 1977, the bell pavilion and
the centennial stone. Carpentry follows the school photographs; the painted beams are simplified into colour bands."""
import math
import random

from facade import glazing
from kit import Kit, frame
from manhae import boulder
from outdoor import railing
from terrain import ground

BASE = -6.4
X0, X1, Z0, Z1 = 99.6, 119.4, 49.1, 63.9            # column lines of the hall before it is turned
TURN = -4.9                                         # the hall and its stairs stand a little askew
CX, CZ = (X0 + X1) / 2, (Z0 + Z1) / 2


def sag(t, a):
    """Roof profile: height share at a distance t from the eave, hollow like a hanging rope."""
    return t - a * t * (1 - t)


def tiles(k, P, m, n, rib=.32):
    """Curved roof surface with rows of round tiles. P(u, t) gives a point, u along the eave and t up the slope."""
    for i in range(m):
        for j in range(n):
            q = [P(i / m, j / n), P((i + 1) / m, j / n), P((i + 1) / m, (j + 1) / n), P(i / m, (j + 1) / n)]
            k.quad('tile', *q)
    rows = max(2, round(math.dist(P(0, 0), P(1, 0)) / rib))
    for r in range(rows + 1):
        u, w = r / rows, .10 / max(1, math.dist(P(0, 0), P(1, 0)))
        for j in range(n):
            a, b = P(u, j / n), P(u, (j + 1) / n)
            c, d = P(max(0, u - w), j / n), P(max(0, u - w), (j + 1) / n)
            e, f = P(min(1, u + w), j / n), P(min(1, u + w), (j + 1) / n)
            up = lambda p: (p[0], p[1] + .095, p[2])
            k.quad('tile', c, up(a), up(b), d)
            k.quad('tile', up(a), e, f, up(b))
        p = P(u, 0)
        k.box('tile', p[0] - .06, p[0] + .06, p[1] - .06, p[1] + .1, p[2] - .06, p[2] + .06)


def ridge(k, line, w, h):
    for a, b in zip(line, line[1:]):
        k.bar_line('tile', a, b, w, h, -.05)
        k.bar_line('limeline', a, b, w + .02, .05, h * .45)


def hall(k):
    y = BASE + 1.05
    k.box('granite', X0 - 1.9, X1 + 1.9, BASE - 1, y, Z0 - 1.9, Z1 + 1.9, skip='b')
    ring = [(X0 - 1.9, Z0 - 1.9), (X1 + 1.9, Z0 - 1.9), (X1 + 1.9, Z1 + 1.9), (X0 - 1.9, Z1 + 1.9)]
    k.walk.floor(ring, y)
    for s in range(6):
        k.box('granite', CX - 1.9, CX + 1.9, BASE - .4, y - .175 * s, Z1 + 1.9, Z1 + 2.1 + .3 * s, skip='b')
        k.walk.floor([(CX - 1.9, Z1 + 1.9), (CX + 1.9, Z1 + 1.9), (CX + 1.9, Z1 + 2.1 + .3 * s), (CX - 1.9, Z1 + 2.1 + .3 * s)], y - .175 * s)
    for x in (CX - 2.14, CX + 1.9):                   # cheek stones with a drum at the lower end
        line = [(Z1 + 1.9, y + .16), (Z1 + 2.5, y + .1), (Z1 + 3.1, y - .36), (Z1 + 3.5, y - .58), (Z1 + 3.86, y - .56), (Z1 + 4.05, y - .8), (Z1 + 4.05, BASE - .3)]
        for (p, h), (q, g) in zip(line, line[1:]):
            k.quad('whitegranite', (x, h, p), (x, g, q), (x + .24, g, q), (x + .24, h, p))
        for o in (0, .24):
            k.poly('whitegranite', [(x + o, BASE - .3, Z1 + 1.9)] + [(x + o, h, p) for p, h in line])
        k.walk.block(x, x + .24, Z1 + 1.9, Z1 + 4.05, y + .2)
    eave = y + 4.5
    nx, nz = 5, 4
    xs = [X0 + (X1 - X0) * i / nx for i in range(nx + 1)]
    zs = [Z0 + (Z1 - Z0) * i / nz for i in range(nz + 1)]
    for x in xs:
        for z in (Z0, Z1):
            k.lathe('vermilion', x, z, [(.26, y), (.24, y + 3.5)], 12)
    for z in zs[1:-1]:
        for x in (X0, X1):
            k.lathe('vermilion', x, z, [(.26, y), (.24, y + 3.5)], 12)
    for fr, L, n in ((frame(X0, Z1, 1, 0), X1 - X0, nx), (frame(X1, Z0, -1, 0), X1 - X0, nx), (frame(X1, Z1, 0, -1), Z1 - Z0, nz), (frame(X0, Z0, 0, 1), Z1 - Z0, nz)):
        w = L / n
        k.wall('dancheong', fr, 0, L, y + 2.72, eave + .2)
        k.bar('vermilion', fr, 0, L, y + 2.62, y + 2.8, -.1, .16)
        k.bar('jade', fr, 0, L, y + 3.0, y + 3.32, -.05, .2)
        k.bar('vermilion', fr, 0, L, y + 3.36, y + 3.44, -.05, .24)
        k.bar('jade', fr, 0, L, y + 3.5, y + 3.62, -.05, .3)
        for j in range(n):
            a, b = j * w + .26, (j + 1) * w - .26
            k.bar('vermilion', fr, a, b, y, y + .34, -.08, .08)
            m = 4
            for d in range(m):                        # lattice doors
                p, q = a + (b - a) * d / m, a + (b - a) * (d + 1) / m
                k.bar('jade', fr, p, q, y + .34, y + 2.62, -.06, .02)
                k.quad('latticework', fr(p + .07, y + .95, .03), fr(q - .07, y + .95, .03), fr(q - .07, y + 2.5, .03), fr(p + .07, y + 2.5, .03))
                for h in (.62, .88, 2.54):
                    k.bar('jadedark', fr, p + .04, q - .04, y + h, y + h + .05, .02, .05)
                for v in (p + .02, q - .06):
                    k.bar('jadedark', fr, v, v + .04, y + .36, y + 2.6, .02, .05)
        # Brackets on and between the columns.
        for j in range(2 * n + 1):
            x = min(max(j * w / 2, .1), L - .1)
            for s, (h, d) in enumerate(((3.62, .34), (3.84, .62), (4.06, .92))):
                k.bar('jade' if s % 2 else 'vermilion', fr, x - .10, x + .10, y + h, y + h + .16, -.1, d)
                k.bar('jade', fr, x - .42 - s * .1, x + .42 + s * .1, y + h + .05, y + h + .17, d - .12, d - .02)
    # Couplet boards and the name board on the south front.
    fr = frame(X0, Z1, 1, 0)
    for j in range(nx + 1):
        x = (X1 - X0) * j / nx
        k.bar('panel_white', fr, x - .13, x + .13, y + .7, y + 2.7, .26, .3)
    k.bar('dark', fr, (X1 - X0) / 2 - 1.25, (X1 - X0) / 2 + 1.25, y + 3.0, y + 3.86, .5, .6)
    k.label(fr, '正覺院', (X1 - X0) / 2, y + 3.43, .63, 2.2, .72, '#d9b23a')
    # Hip-and-gable roof. Eaves rise towards the corners.
    o, top = 2.9, eave + 5.6
    ex0, ex1, ez0, ez1 = X0 - o, X1 + o, Z0 - o, Z1 + o
    half, gx = (ez1 - ez0) / 2, 4.2                    # depth of a slope, distance of the gables from the ends
    lift = lambda u: .85 * abs(2 * u - 1)**3.2
    split = gx / half
    H = top - eave
    for s in (1, -1):
        def slope(u, t, s=s):
            # Below the gable foot the outline is a hip, above it a straight gable.
            e = min(t * half, gx)
            x = (ex0 + e) + (ex1 - ex0 - 2 * e) * u
            z = CZ + s * (half - t * half)
            return x, eave + H * sag(t, .52) + lift(u) * (1 - t)**2, z
        tiles(k, slope, 26, 8)
        k.quad('jade', (ex0 + .2, eave - .12 + .8, CZ + s * (half - .1)), (CX, eave - .14, CZ + s * (half - .1)), (CX, eave + .1, CZ + s * (half - 1.9)), (ex0 + 1.6, eave + .3, CZ + s * (half - 1.9)))
        k.quad('jade', (CX, eave - .14, CZ + s * (half - .1)), (ex1 - .2, eave - .12 + .8, CZ + s * (half - .1)), (ex1 - 1.6, eave + .3, CZ + s * (half - 1.9)), (CX, eave + .1, CZ + s * (half - 1.9)))
        for i in range(56):                           # rafters
            u = (i + .5) / 56
            x = ex0 + (ex1 - ex0) * u
            h = eave - .16 + lift(u)
            k.bar_line('vermilion' if i % 2 else 'jade', (x, h, CZ + s * (half - .15)), (X0 + (X1 - X0) * u, eave + .16, CZ + s * (half - o)), .11, .12)
    for s in (1, -1):
        def side(u, t, s=s):
            e = t * gx
            z = (ez0 + e) + (ez1 - ez0 - 2 * e) * u
            q = e / half
            return CX + s * ((ex1 - ex0) / 2 - e), eave + H * sag(q, .52) + lift(u) * (1 - q)**2, z
        tiles(k, side, 18, 4)
        for i in range(36):
            u = (i + .5) / 36
            z = ez0 + (ez1 - ez0) * u
            k.bar_line('vermilion' if i % 2 else 'jade', (CX + s * ((ex1 - ex0) / 2 - .15), eave - .16 + lift(u), z), (CX + s * (X1 - X0) / 2, eave + .16, Z0 + (Z1 - Z0) * u), .11, .12)
        # Gable field with its barge boards.
        x = CX + s * ((ex1 - ex0) / 2 - gx - .35)
        zg = half - gx
        h0 = eave + H * sag(split, .52)
        k.poly('dancheong', [(x, h0, CZ - zg), (x, h0, CZ + zg), (x, top - .2, CZ)])
        for r in (1, -1):
            n = 5
            line = [(x + s * .4, eave + H * sag(split + (1 - split) * j / n, .52) + .05, CZ + r * (zg - zg * j / n)) for j in range(n + 1)]
            ridge(k, line, .34, .42)
            hip = [(CX + s * ((ex1 - ex0) / 2 - gx * j / 5), eave + H * sag(gx * j / 5 / half, .52) + .85 * (1 - gx * j / 5 / half)**2, CZ + r * (half - gx * j / 5)) for j in range(6)]
            ridge(k, hip, .34, .40)
    n = 10
    L = (ex1 - ex0) / 2 - gx + .3
    ridge(k, [(CX - L + 2 * L * j / n, top + .30 * abs(2 * j / n - 1)**2.4, CZ) for j in range(n + 1)], .42, .85)
    k.sheet('soffit', [(X0, Z0), (X1, Z0), (X1, Z1), (X0, Z1)], eave + .12)
    k.walk.block(X0 - .3, X1 + .3, Z0 - .3, Z1 + .3, top)
    k.walk.draw('building', [(X0 - 1, Z0 - 1), (X1 + 1, Z0 - 1), (X1 + 1, Z1 + 1), (X0 - 1, Z1 + 1)])
    # Long bench at the back of the yard.
    for i in range(4):
        fr = frame(101 + i * 3.4, 37.2 + abs(i - 1.5) * .22, 1, 0)
        k.bar('plank', fr, 0, 3.3, BASE + .42, BASE + .5, -.5, 0, back=True)
        k.bar('plank', fr, 0, 3.3, BASE + .62, BASE + .98, -.56, -.5, back=True)
        k.bar('steel', fr, .3, .4, BASE, BASE + .42, -.45, -.05, back=True)
    k.walk.block(100.8, 115, 36.5, 37.8, BASE + 1)


def bell(k):
    """Square pavilion with a pyramid roof on a battered stone podium."""
    x, z, y = 75.2, 86.1, -3.95
    a, b = 4.3, 4.9
    c = lambda r: [(x - r, z - r), (x + r, z - r), (x + r, z + r), (x - r, z + r)]
    for (p, q), (u, v), (e, f), (g, h) in zip(c(a), c(a)[1:] + c(a)[:1], c(b), c(b)[1:] + c(b)[:1]):
        k.quad('mj_wall', (e, -10, f), (g, -10, h), (u, y - .25, v), (p, y - .25, q))
    k.box('granite', x - a - .3, x + a + .3, y - .28, y, z - a - .3, z + a + .3)
    k.sheet('granite', c(a), y + .01)
    for s in (-1, 1):
        for t in (-1, 1):
            k.lathe('vermilion', x + s * 2.35, z + t * 2.35, [(.42, y), (.42, y + .16), (.31, y + .2), (.31, y + 3.3)], 16)
    for p, q in zip(c(a - .25), c(a - .25)[1:] + c(a - .25)[:1]):
        l = math.dist(p, q)
        fr = frame(p[0], p[1], q[0] - p[0], q[1] - p[1])
        for h in (.18, .55, .95):
            k.bar('vermilion', fr, 0, l, y + h, y + h + .06, -.04, .04, back=True)
        for i in range(int(l / .26) + 1):
            k.bar('vermilion', fr, i * .26, i * .26 + (.09 if i % 6 == 0 else .04), y, y + (1.05 if i % 6 == 0 else .95), -.03, .03, back=True)
    e, top, o = y + 3.95, y + 6.7, 4.0
    k.box('panel_white', x - 2.7, x + 2.7, y + 3.3, y + 3.7, z - 2.7, z + 2.7)
    for s, t, w in ((1, 0, 0), (-1, 0, 0), (0, 1, 1), (0, -1, 1)):
        def slope(u, q, s=s, t=t):
            r = o * (1 - q)
            v = -r + 2 * r * u
            h = e + (top - e) * sag(q, .50) + .55 * abs(2 * u - 1)**2.6 * (1 - q)**2
            return (x + s * r, h, z + v) if s else (x + v, h, z + t * r)
        tiles(k, slope, 14, 6, .30)
        P = lambda r, h, v: (x + s * r, h, z + v) if s else (x + v, h, z + t * r)
        for i in range(8):                             # white plastered underside
            u, w_ = -1 + i / 4, -1 + (i + 1) / 4
            hh = lambda g: e - .1 + .55 * abs(g)**2.6
            k.quad('panel_white', P(o - .05, hh(u), u * o), P(o - .05, hh(w_), w_ * o), P(2.7, y + 3.5, w_ * 2.7), P(2.7, y + 3.5, u * 2.7))
    for s in (1, -1):
        for t in (1, -1):
            ridge(k, [(x + s * o * (1 - j / 6), e + (top - e) * sag(j / 6, .50) + .55 * (1 - j / 6)**2, z + t * o * (1 - j / 6)) for j in range(7)], .3, .34)
    k.lathe('tile', x, z, [(.62, top - .1), (.62, top + .25), (.42, top + .4), (.5, top + .62), (.3, top + .75), (.36, top + .95), (.2, top + 1.05), (.24, top + 1.25), (.04, top + 1.6)], 16)
    # Bronze bell on its beam.
    k.box('dark', x - 1.6, x + 1.6, y + 3.0, y + 3.25, z - .12, z + .12)
    k.lathe('bronze', x, z, [(0, y + 2.5), (.38, y + 2.48), (.56, y + 2.3), (.66, y + 1.6), (.74, y + .9), (.76, y + .55), (.70, y + .5), (.0, y + .52)], 28)
    k.lathe('bronze', x, z, [(.12, y + 2.45), (.14, y + 3.05)], 8)
    k.walk.block(x - b, x + b, z - b, z + b, y + 1)
    k.walk.draw('building', c(o))
    for i in range(3):
        k.box('granite', x - 1.2, x + 1.2, y - .3 - .18 * (i + 1), y - .18 * i - .1, z - a - .6 - .32 * i, z - a - .28 - .32 * i, skip='b')


def century(k):
    """Centennial stone on a terrace of granite. Towards the road the terrace ends in steps, which the rising pavement
    swallows one by one; a wall holds the slope behind."""
    g = ground()
    x, z, y = 83.9, 103.3, -12.4                       # its long side runs north and south in the aerial view
    bearing = 98.
    turn = math.radians(bearing)
    n, t = (math.sin(turn), math.cos(turn)), (math.cos(turn), -math.sin(turn))
    at = lambda u, v: (x + t[0] * u + n[0] * v, z + t[1] * u + n[1] * v)
    for a, b, h in ((1.85, 1.25, .28), (1.6, 1.0, .58)):
        k.prism('whitegranite', [at(u * a, v * b) for u, v in ((-1, -.8), (-.8, -1), (.8, -1), (1, -.8), (1, .8), (.8, 1), (-.8, 1), (-1, .8))], y - .3, y + h)
    boulder(k, x, z, y + .5, 2.9, 1.25, 4.3, 3, 'basalt', turn, .9)
    k.sign('東|國|百|年|碑', (x + n[0] * .74, y + 2.75, z + n[1] * .74), bearing, .85, 3.5, '#0c0c0c')
    q = at(1.35, 1.04)
    k.sign('동국백년비', (q[0], y + .42, q[1]), bearing, .9, .2, '#e9e6dd', '#55544f')
    k.walk.wall([at(u, v) for u, v in ((-1.85, -1.25), (1.85, -1.25), (1.85, 1.25), (-1.85, 1.25))], y + 4)
    x0, x1, z0, z1 = 80.6, 92., 101.3, 107.6
    for i in range(6):                                 # treads that go round the corner
        o, h = .34 * (i + 1), y - .172 * (i + 1)
        for a, b, c, d in ((x1, x1 + o, z0, z1 + o), (86, x1, z1, z1 + o)):
            k.box('granite', a, b, h - .9, h, c, d, skip='bw' if a == x1 else 'bn')
            k.walk.floor([(a, c), (b, c), (b, d), (a, d)], h)
        e = o - .04
        k.quad('nosing', (x1 + e, h + .002, z0), (x1 + o, h + .002, z0), (x1 + o, h + .002, z1 + o), (x1 + e, h + .002, z1 + o))
        k.quad('nosing', (86, h + .002, z1 + e), (x1 + o, h + .002, z1 + e), (x1 + o, h + .002, z1 + o), (86, h + .002, z1 + o))
    for c in (86.8, 88.8, 90.8):                       # dark squares in the paving
        k.quad('darkgranite', (c - .5, y + .012, 106.9), (c + .5, y + .012, 106.9), (c + .5, y + .012, 105.9), (c - .5, y + .012, 105.9))
    # Wall of granite blocks behind, with a pier where the steps end.
    k.box('whitegranite', 79.4, x1 + .1, y - 1, y + 1.12, z0 - .42, z0 + .02, skip='b')
    k.box('granite', 79.35, x1 + .1, y + 1.12, y + 1.24, z0 - .48, z0 + .07)
    k.box('whitegranite', x1 + .1, x1 + 2.5, y - 2, y + .35, z0 - .5, z0 + .02, skip='b')
    k.box('granite', x1 + .05, x1 + 2.55, y + .35, y + .47, z0 - .55, z0 + .07)
    k.walk.block(79.4, x1 + 2.5, z0 - .45, z0 + .04, y + 1.2)
    r = random.Random(100)
    for i in range(15):
        a, b = 79.6 + i * .86, z0 - 1.15 - r.uniform(0, .5)
        k.put(('ball', 'bush_a')[i % 4 == 0], a, max(g.y(a, b, -11), y + .9) - .15, b, r.uniform(0, 6), r.uniform(.6, .85), (r.uniform(.9, 1.2), .95, .75))
    # Dark bands across the pavement in front, two metres apart.
    for i in range(8):
        a = 81.6 + i * 2.03
        q = [(a, 109.6), (a + .62, 109.6), (a + .62, 111.5), (a, 111.5)]
        h = [g.at(*p) for p in q]
        if all(p and p[1] == 'road walk' for p in h):
            k.quad('nosing', *((p[0], e[0] + .012, p[1]) for p, e in zip(q[::-1], h[::-1])))


def shrubs(k):
    """Slope beside the stairs: low spreading pines and mounds of azalea on the lawn, two lanterns carried by lions at the
    landing, two plain ones at the foot with a black notice stone. The clipped yews of older pictures are gone in 2021."""
    g = ground()
    a, b = (110.23, 68.4), (111.9, 85.6)
    l = math.dist(a, b)
    u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
    n = (u[1], -u[0])
    at = lambda s, o: (a[0] + u[0] * s + n[0] * o, a[1] + u[1] * s + n[1] * o)
    r = random.Random(21)
    for side in (-1, 1):
        for s, o, size in ((2.2, 4.6, .48), (5.4, 6.2, .55), (10.6, 6.6, .5), (13.4, 5.6, .44), (15.8, 8.6, .6), (8.2, 9.4, .62), (3.4, 9.2, .55)):
            x, z = at(s + r.uniform(-.5, .5), side * (o + r.uniform(-.3, .3)))
            k.put('pine_b', x, g.y(x, z, -7) - .1, z, r.uniform(0, 6), size, (.95, 1.05, .85))
        for i in range(17):
            s, o = .9 + i * .93, 3.9 + 1.5 * math.sin(i * 1.3) ** 2 + (1.1 if s_wide(i) else 0)
            x, z = at(s, side * o)
            if abs(s - 8.8) < 1.5 and o < 6.4:         # room for the lanterns
                continue
            k.put('bush_a', x, g.y(x, z, -7) - .32, z, r.uniform(0, 6), r.uniform(1., 1.5), (r.uniform(.8, 1.05), .95, .62))
        x, z = at(8.9, side * 4.7)
        k.put('lions', x, g.y(x, z, -10) - .1, z, math.atan2(u[0], u[1]), 1., (1., 1., 1.))
        k.put('lantern', *(lambda p: (p[0], g.y(*p, -14) - .02, p[1]))(at(18.1, side * 3.85)), 0, .95, (1., 1., 1.))
        k.walk.post(*at(18.1, side * 3.85), .36, -11)
    x, z = at(19.3, -4.5)
    y = g.y(x, z, -14)
    k.box('darkgranite', x - .28, x + .28, y - .1, y + 1.35, z - .07, z + .07, skip='b')
    k.sign('정각원', (x, y + 1., z + .08), 0, .36, .16, '#e9e6dd')
    k.walk.post(x, z, .3, y + 1.3)
    for o in (4.6, 5.1):
        x, z = at(19.2, o)
        y = g.y(x, z, -14)
        k.box('darkplank', x - .09, x + .09, y - .1, y + .95, z - .09, z + .09, skip='b')
        k.walk.post(x, z, .12, y + 1)


def s_wide(i):
    return i > 7                                       # the lower flight is wider


def build():
    k = Kit()
    q = Kit()
    hall(q)
    k.add(q, CX, CZ, TURN)
    bell(k)
    century(k)
    shrubs(k)
    return k
