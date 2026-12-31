"""Ground of the Eightfold Path plaza, the roads around it and the raised forecourt.
Every boundary below was read from the rectified aerial plan (0.125 m per pixel) and
cross-checked against calibrated photographs. Metres; x = 0 is the shared axis of the
tower, the Buddha canopy, the bronze plaque and the elephant island."""
import json
import math
from pathlib import Path

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from kit import Kit, TILE

W, E, N, S = -31.9, 33.9, -33.9, 31.5            # inner edge of the kerb
SLAB = 8.15                                      # half-width of the central paving
APRON = 11.65
CANOPY, ISLAND = (0, 16.15), (0, -18.3)
CURB, LAWN, COURT = .08, .11, 2.5
STAIR = 4.1
# Paths as (point, direction, half-width). The northern diagonals are wider.
R2 = math.sqrt(.5)
PATHS = [((0, .22), (R2, -R2), 1.72, 'SW'), ((0, -1.85), (R2, R2), 1.70, 'SE'),
         ((0, -2.17), (R2, R2), 2.02, 'NW'), ((0, .35), (R2, -R2), 2.05, 'NE'),
         ((0, -.65), (1, 0), 1.56, 'W'), ((0, -.65), (1, 0), 1.56, 'E'),
         ((0, 0), (0, 1), 2.12, 'N'), ((0, 0), (0, 1), 2.30, 'S')]
BORDER = .6                                      # two rows of grass blocks along each path


def outline(grow=0.):
    """Rounded plaza edge, clockwise from the north-west."""
    c = [(W, N, 7.6), (E, N, 8.4), (E, S, 5.4), (W, S, 5.5)]
    sx, sz = (1, -1, -1, 1), (1, 1, -1, -1)
    out = []
    for i, (x, z, r) in enumerate(c):
        cx, cz = x + sx[i] * r, z + sz[i] * r
        r += grow
        a0 = [180, 270, 0, 90][i]
        for j in range(9):
            a = math.radians(a0 + j * 11.25)
            out.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return out


def within(p, poly):
    x, z, ok = p[0], p[1], False
    for i in range(len(poly)):
        (a, b), (c, d) = poly[i], poly[i - 1]
        if (b > z) != (d > z) and x < (c - a) * (z - b) / (d - b) + a:
            ok = not ok
    return ok


def side(p, path):
    """Offset of p from the path axis if it lies on the named half of the plaza."""
    (x, z), (dx, dz), half, name = path
    u, v = p[0] - x, p[1] - z
    good = dict(SW=p[0] < 0 < p[1], SE=p[0] > 0 < p[1], NW=p[0] < 0 > p[1], NE=p[0] > 0 > p[1],
                W=p[0] < 0, E=p[0] > 0, N=p[1] < -20, S=p[1] > 20)[name]
    return abs(u * dz - v * dx) if good else 1e9


INNER, KERB, RED = outline(), outline(.45), outline(2.05)


def kind(p):
    """Surface at a point as (material, texture turn in degrees, height), or None."""
    x, z = p
    rs, rn = math.dist(p, CANOPY), math.dist(p, ISLAND)
    if rs < 6.6 or rn < 8.35:
        return None
    if within(p, INNER):
        if rs < SLAB or rn < 9.25 or (abs(x) < SLAB and ISLAND[1] < z < CANOPY[1]):
            return 'mj_paver', 0, CURB
        for path in PATHS:
            d = side(p, path)
            if d < path[2]:
                if path[3] in 'NS':
                    return 'mj_lattice', 0, CURB
                return 'mj_path', {'SW': 45, 'NE': 45, 'SE': -45, 'NW': -45}.get(path[3], 0), CURB
        if abs(x) < APRON and -12 < z < 12:
            # Slim strips of grass blocks separate each path from the apron.
            if any(side(p, q) < q[2] + .32 for q in PATHS[:6]):
                return 'mj_lattice', 0, CURB
            return 'mj_path', 0, CURB
        for path in PATHS[:6]:
            if side(p, path) < path[2] + BORDER:
                return 'mj_lattice', {'SW': 45, 'NE': 45, 'SE': -45, 'NW': -45}.get(path[3], 0), CURB
        if (rs < 11.4 and z > 13) or (rn < 12.2 and ISLAND[1] - 1 < z < -12):
            return 'mj_lattice', 0, CURB
        return 'grass', 0, LAWN
    if within(p, KERB):
        return 'granite', 0, CURB + .02
    if within(p, RED) and (z < N + 7.6 or z > S - 5.6):
        return 'redway', 0, 0
    return 'asphalt', 0, 0


def ground(k):
    x0, x1, z0, z1 = -46.6, 47.8, -41.2, 39.15
    pts, edges = [], []

    def line(q, closed=False):
        n = len(pts)
        pts.extend(q)
        edges.extend((n + i, n + i + 1) for i in range(len(q) - 1))
        if closed:
            edges.append((n + len(q) - 1, n))
    circle = lambda c, r, n: [(c[0] + r * math.cos(i * math.tau / n), c[1] + r * math.sin(i * math.tau / n)) for i in range(n)]
    line([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], True)
    for q in (INNER, KERB, RED):
        line(q, True)
    for c, r, n in ((CANOPY, 6.6, 48), (CANOPY, SLAB, 56), (CANOPY, 11.4, 64), (ISLAND, 8.35, 56), (ISLAND, 9.25, 60), (ISLAND, 12.2, 72)):
        line(circle(c, r, n), True)
    for s in (-1, 1):
        line([(s * SLAB, ISLAND[1]), (s * SLAB, CANOPY[1])])
        line([(s * APRON, -12), (s * APRON, 12)])
    for z in (ISLAND[1] - 1, -12, 12, 13):
        line([(-13, z), (13, z)])
    for z in (N + 7.6, S - 5.6):
        line([(x0, z), (W + 1, z)])
        line([(E - 1, z), (x1, z)])
    for (x, z), (dx, dz), half, name in PATHS:
        far = {'W': (0, -40), 'E': (0, 40), 'N': (-45, -20), 'S': (20, 40)}.get(name)
        if far is None:
            far = (0, 50) if name in ('SE', 'NE') else (-50, 0)
        for o in (half, half + BORDER, half + .32):
            for t in (-o, o):
                a = [(x + dx * f - dz * t, z + dz * f + dx * t) for f in far]
                line(a)
    for i in range(int((x1 - x0) / 3)):
        for j in range(int((z1 - z0) / 3)):
            p = (x0 + 1.4 + i * 3 + .2 * math.sin(i * 7 + j), z0 + 1.4 + j * 3 + .2 * math.sin(j * 5 + i))
            pts.append(p)
    v, _, f, *_ = delaunay_2d_cdt([Vector(p) for p in pts], edges, [], 0, 1e-4)
    border = {}
    for tri in f:
        q = [tuple(v[i]) for i in tri]
        c = (sum(p[0] for p in q) / 3, sum(p[1] for p in q) / 3)
        s = kind(c)
        if s is None:
            continue
        mat, turn, h = s
        for i in range(3):
            border.setdefault(tuple(sorted((tri[i], tri[i - 1]))), []).append((h, mat))
        if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1]) > 0:
            q.reverse()
        a, t = math.radians(turn), TILE.get(mat, 1.)
        cs, sn = math.cos(a), math.sin(a)
        # Bank the texture so joints follow each path from its own centre line.
        k.poly(mat, [(x, h, z) for x, z in q], [((x * cs + z * sn) / t, (z * cs - x * sn) / t) for x, z in q])
    for (i, j), sides in border.items():
        lo, hi = min(sides), max(sides)
        if len(sides) == 2 and hi[0] - lo[0] > .005:
            (a, b), (c, d) = v[i], v[j]
            k.quad(hi[1], (a, lo[0], b), (c, lo[0], d), (c, hi[0], d), (a, hi[0], b))
    k.walk.ring([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], KERB)
    k.walk.floor(KERB, CURB)
    k.walk.draw('road', [(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
    k.walk.draw('grass', KERB)
    disc = lambda c, r: [(c[0] + r * math.cos(i * math.tau / 28), c[1] + r * math.sin(i * math.tau / 28)) for i in range(28)]
    for (x, z), (dx, dz), half, name in PATHS:
        a, b = {'W': (0, W), 'E': (0, E), 'N': (N, 0), 'S': (0, S)}.get(name, (0, 44) if name in ('SE', 'NE') else (-44.5, 0))
        k.walk.draw('plaza', [(x + dx * f - dz * t, z + dz * f + dx * t) for f, t in ((a, -half), (b, -half), (b, half), (a, half))])
    k.walk.draw('plaza', [(-APRON, -12), (APRON, -12), (APRON, 12), (-APRON, 12)])
    k.walk.draw('plaza', [(-SLAB, ISLAND[1]), (SLAB, ISLAND[1]), (SLAB, CANOPY[1]), (-SLAB, CANOPY[1])])
    k.walk.draw('plaza', disc(CANOPY, SLAB))
    k.walk.draw('plaza', disc(ISLAND, 9.25))
    k.walk.draw('garden', disc(CANOPY, 6.6))
    k.walk.draw('garden', disc(ISLAND, 8.35))
    for a, b, c, d in ((x0, z0, x1, z0), (x1, z0, x1, z1), (x1, z1, x0, z1), (x0, z1, x0, z0)):
        k.quad('retain', (a, -1.6, b), (c, -1.6, d), (c, -.002, d), (a, -.002, b))      # nothing shows below the rim
    # Kerb faces between the raised plaza and the carriageway.
    for i in range(len(KERB)):
        (a, b), (c, d) = KERB[i], KERB[(i + 1) % len(KERB)]
        k.quad('granite', (a, 0, b), (c, 0, d), (c, CURB + .02, d), (a, CURB + .02, b))


def paint(k):
    y = .012
    strip = lambda mat, a, b, c, d: k.sheet(mat, [(a, c), (b, c), (b, d), (a, d)], y)
    for i in range(5):                                             # main crossing below the stairs
        strip('chalk', -4.25, -.12, 33.55 + i * .86, 34.0 + i * .86)
        strip('chalk', .12, 4.0, 33.35 + i * .86, 33.8 + i * .86)
    for i in range(8):
        strip('chalk', -31.0, -28.0, 32.0 + i * .84, 32.42 + i * .84)
    for i in range(11):
        strip('chalk', -30.6, -27.3, -41.0 + i * .82, -40.58 + i * .82)
    for x0, x1, z0, z1, across in ((-8.8, -6.7, 33.15, 37.85, 0), (6.6, 8.6, 33.15, 37.85, 0), (-43.0, -32.5, 22.4, 23.9, 1), (-40, -32.5, -25.2, -23.7, 1),
                                   (-24.6, -23.4, -40.5, -35.7, 0), (25.9, 27.3, -40.6, -35.7, 0), (39.6, 46.5, 25.8, 27.3, 1)):
        # Speed humps with alternating slanted bands on a low rounded profile.
        n = max(4, round((x1 - x0 if across else z1 - z0) / .52))
        for i in range(n):
            a, b = i / n, (i + 1) / n
            mat = 'yellow' if i % 2 else 'chalk'
            for j in range(4):
                s, t = j / 4, (j + 1) / 4
                h = lambda q: .012 + .065 * math.sin(math.pi * q)
                lean = lambda q: (q - .5) * .28
                if across:
                    P = lambda u, q: (x0 + (x1 - x0) * u + lean(q), h(q), z0 + (z1 - z0) * q)
                    k.quad(mat, P(a, s), P(a, t), P(b, t), P(b, s))
                else:
                    P = lambda u, q: (x0 + (x1 - x0) * q, h(q), z0 + (z1 - z0) * u + lean(q))
                    k.quad(mat, P(a, s), P(b, s), P(b, t), P(a, t))
    # Carriageway edges.
    line = lambda mat, a, b, w=.12: k.sheet(mat, [(a[0], a[1]), (b[0], b[1]), (b[0] + (w if a[0] == b[0] else 0), b[1] + (w if a[1] == b[1] else 0)), (a[0] + (w if a[0] == b[0] else 0), a[1] + (w if a[1] == b[1] else 0))], y)
    line('chalk', (-27.5, 37.95), (-4.6, 37.95), .16)
    line('chalk', (4.6, 37.95), (33.5, 37.95), .16)
    for i in range(len(RED)):
        a, b = RED[i], RED[(i + 1) % len(RED)]
        if (a[1] < N + 7.6 or a[1] > S - 5.6) and (b[1] < N + 7.6 or b[1] > S - 5.6) and math.dist(a, b) > .01:
            n = Vector((b[1] - a[1], a[0] - b[0])).normalized() * .11
            k.quad('yellow', (a[0], y, a[1]), (b[0], y, b[1]), (b[0] - n.x, y, b[1] - n.y), (a[0] - n.x, y, a[1] - n.y))
    # Bays: perpendicular on the east, slanted beside the main hall, parallel on the north.
    for i in range(23):
        z = -24.9 + i * 2.32
        if -4.6 < z < 1:
            continue
        strip('chalk', 34.6, 39.5, z, z + .09)
    strip('chalk', 39.45, 39.55, -25, -4.2)
    strip('chalk', 39.45, 39.55, 1.4, 27)
    for i in range(6):
        k.sheet('chalk', [(34.8, -4.0 + i * .9), (39.4, -2.2 + i * .9), (39.4, -2.05 + i * .9), (34.8, -3.85 + i * .9)], y)
    for i in range(13):
        z = -34.6 + i * 2.72
        k.sheet('chalk', [(-44.4, z + 1.05), (-39.5, z - 1.15), (-39.5, z - 1.05), (-44.4, z + 1.15)], y)
    # Direction arrows.
    for x, z, a in ((-37.0, 29.5, 200), (-37.8, 34.4, 70), (31, 34.6, 90), (43, 33.5, 150), (-36.4, -39.0, 20), (32.5, -37.0, 60)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = lambda u, v: (x + u * c - v * s, z + u * s + v * c)
        k.sheet('chalk', [q(-.09, -1.5), q(.09, -1.5), q(.09, .6), q(-.09, .6)], y)
        k.sheet('chalk', [q(-.42, .5), q(.42, .5), q(0, 1.7)], y)


# Raised forecourt -------------------------------------------------------------
WEST_RAMP = [(-41.1, 44.3), (-37.5, 41.4), (-30.7, 47.1), (-34.3, 50.5)]
EAST_RAMP = [(36.0, 41.7), (40.7, 44.6), (34.3, 49.7), (30.5, 47.2)]
STEPS = [(39.2, 8), (43.3, 10)]                  # start and number of risers in each flight
RISE, TREAD = COURT / 18, .32


def court(k):
    deck = [(-STAIR, 46.2), (STAIR, 46.2), (5.2, 46.5), (14, 47.1), (22, 46.8), (30.5, 47.2), (34.3, 49.7), (40.6, 52.6), (45.2, 52.8), (45.2, 84.2), (-45.3, 84.2),
            (-45.3, 53.4), (-39.5, 53.4), (-34.3, 50.5), (-30.7, 47.1), (-24, 46.6), (-14.7, 47.6), (-8, 46.9)]
    k.sheet('mj_court', deck, COURT)
    # Cars reach the yard behind the hall along its east end. The strip on the west is not confirmed as a path.
    k.walk.floor([(42.6, 55.6), (45.4, 55.6), (45.4, 84.4), (42.6, 84.4)], COURT)
    front = deck[:7] + [(40.6, 52.6), (45.0, 52.8), (45.0, 55.6), (-45.1, 55.6), (-45.1, 53.4)] + deck[12:]
    k.walk.floor(front, COURT)
    k.walk.floor([(-31.4, 55.6), (31.4, 55.6), (31.4, 57.9), (-31.4, 57.9)], COURT)
    k.walk.draw('road', [(-46.6, 39.15), (47.8, 39.15), (47.8, 48.4), (45.2, 52.8), (45.2, 84.2), (-45.3, 84.2), (-45.3, 48)])
    k.walk.draw('plaza', deck)
    k.sheet('granite', [(-STAIR, 45.75), (STAIR, 45.75), (STAIR, 46.25), (-STAIR, 46.25)], COURT + .004)
    y = 0.
    for start, n in STEPS:
        for i in range(n):
            z = start + i * TREAD
            k.quad('granite', (-STAIR, y, z), (STAIR, y, z), (STAIR, y + RISE, z), (-STAIR, y + RISE, z))
            y += RISE
            end = z + TREAD if i < n - 1 else (STEPS[1][0] if start < 40 else 46.0)
            k.quad('granite', (-STAIR, y, z - .02), (STAIR, y, z - .02), (STAIR, y, end), (-STAIR, y, end))
            k.walk.floor([(-STAIR, z), (STAIR, z), (STAIR, end), (-STAIR, end)], y)
            k.quad('nosing', (-STAIR, y + .002, z - .02), (STAIR, y + .002, z - .02), (STAIR, y + .002, z + .035), (-STAIR, y + .002, z + .035))
    for s in (-1, 1):
        # Granite cheek walls with square blocks at the foot, as in the 2022 and 2025 photographs.
        prof = [(39.05, .55), (41.7, 1.66), (43.2, 1.66), (46.3, 2.95)]
        a, b = sorted((s * STAIR, s * (STAIR + .42)))
        for (z0, y0), (z1, y1) in zip(prof, prof[1:]):
            k.quad('granite', (a, y0, z0), (a, y1, z1), (b, y1, z1), (b, y0, z0))
            for x in (a, b):
                k.quad('granite', (x, -.2, z0), (x, -.2, z1), (x, y1, z1), (x, y0, z0))
        k.box('granite', a - .18, b + .18, 0, .82, 38.55, 39.2)
        k.box('granite', a - .06, b + .06, 0, .55, 39.05, 39.1)
    for ramp, foot in ((WEST_RAMP, 0.), (EAST_RAMP, 0.)):
        a, b, c, d = ramp
        n = 9
        mix = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        for i in range(n):
            t, u = i / n, (i + 1) / n
            q = [(mix(a, d, t), t), (mix(b, c, t), t), (mix(b, c, u), u), (mix(a, d, u), u)]
            k.poly('mj_court', [(p[0], foot + (COURT - foot) * v, p[1]) for p, v in q])
            k.walk.floor([p for p, _ in q], [foot + (COURT - foot) * v for _, v in q])
        for p, q in ((a, d), (b, c)):
            dx, dz = q[0] - p[0], q[1] - p[1]
            l = math.hypot(dx, dz)
            nx, nz = -dz / l * .15, dx / l * .15
            for o in (-1, 1):
                k.quad('granite', (p[0] + o * nx, -.3, p[1] + o * nz), (q[0] + o * nx, -.3, q[1] + o * nz), (q[0] + o * nx, COURT + .16, q[1] + o * nz), (p[0] + o * nx, .16, p[1] + o * nz))
            k.quad('granite', (p[0] - nx, .16, p[1] - nz), (q[0] - nx, COURT + .16, q[1] - nz), (q[0] + nx, COURT + .16, q[1] + nz), (p[0] + nx, .16, p[1] + nz))


BANKS = [[(-36.6, 39.15), (-4.55, 39.15), (-4.55, 46.1), (-8, 46.9), (-14.7, 47.6), (-24, 46.6), (-30.7, 47.1), (-37.5, 41.4)],
         [(4.55, 39.15), (34.2, 39.15), (36.0, 41.7), (30.5, 47.2), (22, 46.8), (14, 47.1), (5.2, 46.5), (4.55, 46.1)]]
BEDS = [[(-44.6, 46.3), (-41.1, 44.3), (-34.3, 50.5), (-39.5, 53.4), (-45.3, 53.4)], [(40.7, 44.6), (45.0, 46.5), (45.2, 52.8), (40.6, 52.6), (34.3, 49.7)]]


def bank_height(x, z):
    t = max(0., min(1., (z - 39.5) / 6.9))
    return .34 + (COURT - .26) * (t * t * (3 - 2 * t) * .45 + t * .55) + .06 * math.sin(x * .9) * math.sin(z * 1.3)


def bed_height(x, z):
    # Corner beds rise from the pavement beside each ramp to the forecourt.
    w = WEST_RAMP if x < 0 else EAST_RAMP
    a, d = w[0], w[3]
    t = ((x - a[0]) * (d[0] - a[0]) + (z - a[1]) * (d[1] - a[1])) / ((d[0] - a[0])**2 + (d[1] - a[1])**2)
    return .3 + (COURT - .2) * max(0., min(1., max(t, (z - 45.5) / 7.5)))


def planting(k):
    for poly, h in [(b, bank_height) for b in BANKS] + [(b, bed_height) for b in BEDS]:
        k.walk.draw('grass', poly)
        xs, zs = [p[0] for p in poly], [p[1] for p in poly]
        pts = [Vector(p) for p in poly]
        n = len(pts)
        edge = [(i, (i + 1) % n) for i in range(n)]
        step = .95
        for i in range(int((max(xs) - min(xs)) / step)):
            for j in range(int((max(zs) - min(zs)) / step)):
                p = (min(xs) + .5 + i * step, min(zs) + .5 + j * step)
                if within(p, poly):
                    pts.append(Vector(p))
        v, _, f, *_ = delaunay_2d_cdt(pts, edge, [], 0, 1e-4)
        for tri in f:
            q = [tuple(v[i]) for i in tri]
            if not within((sum(p[0] for p in q) / 3, sum(p[1] for p in q) / 3), poly):
                continue
            if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1]) > 0:
                q.reverse()
            k.poly('soil', [(x, h(x, z), z) for x, z in q], [(x / 2.4, z / 2.4) for x, z in q])
            k.walk.floor(q, h, bank=True)
        # Low granite edging.
        for i in range(n):
            (a, b), (c, d) = poly[i], poly[(i + 1) % n]
            if math.dist((a, b), (c, d)) < .3:
                continue
            y0, y1 = h(a, b), h(c, d)
            if min(b, d) > 49 and abs(a - c) > 1:          # along the forecourt the edging covers its rim
                y0, y1 = max(y0, COURT + .04), max(y1, COURT + .04)
            l = math.dist((a, b), (c, d))
            nx, nz = -(d - b) / l * .09, (c - a) / l * .09
            for o in (-1, 1):
                k.quad('granite', (a + o * nx, -.3, b + o * nz), (c + o * nx, -.3, d + o * nz), (c + o * nx, y1 + .07, d + o * nz), (a + o * nx, y0 + .07, b + o * nz))
            k.quad('granite', (a - nx, y0 + .07, b - nz), (c - nx, y1 + .07, d - nz), (c + nx, y1 + .07, d + nz), (a + nx, y0 + .07, b + nz))
    # Narrow bed along the foot of the facade.
    for s in (-1, 1):
        a, b = sorted((s * 5.9, s * 31.0))
        k.sheet('soil', [(a, 57.95), (b, 57.95), (b, 59.35), (a, 59.35)], COURT + .06)
        k.box('granite', a, b, COURT, COURT + .13, 57.83, 57.97)
        k.walk.block(a, b, 57.83, 59.4, COURT + .8)


def terrace(k):
    """Retaining walls and iron railing where the forecourt wraps both flanks."""
    for x, z0, z1, low, face in ((-45.3, 53.4, 84.2, -1.4, -1), (45.2, 52.8, 84.2, -5., 1)):
        o = face * .22
        k.quad('mj_wall', *[(x + o, y, z) for y, z in ((low, z0), (low, z1), (COURT - .1, z1), (COURT - .1, z0))])
        k.box('dressed', min(x - .12, x + o + face * .08), max(x + .12, x + o + face * .08), COURT - .1, COURT + .12, z0, z1)
        rail(k, (x, COURT + .12, z0), (x, COURT + .12, z1))
        k.walk.block(*sorted((x - face * .2, x + face * .46)), z0, z1 + .2)
        for i in range(int((z1 - z0) / 3.4)):
            z = z0 + 1.6 + i * 3.4
            k.box('mj_wall', *sorted((x + o, x + o + face * .22)), low, COURT - .3, z - .28, z + .28)
    # The yard behind the hall continues level towards the science building; only the west end is a wall.
    k.quad('mj_wall', (-45.3, -1.4, 84.2), (-31.4, -1.4, 84.2), (-31.4, COURT, 84.2), (-45.3, COURT, 84.2))
    rail(k, (-45.3, COURT, 84.1), (-31.4, COURT, 84.1))
    k.walk.block(-45.7, -31.2, 84., 84.4)
    # The roads fall away beside the corner beds, so their outer edges stand on walls.
    for s, x, z0, z1, z2, low in ((-1, 45.52, 46.3, 48., 53.4, -1.), (1, 45.42, 46.5, 48.4, 52.8, -3.)):
        for (a, b, y, e), (c, d, h, f) in zip(((44.6 if s < 0 else 45., z0, .42, 44.4), (x, z1, .85, 44.6)), ((x, z1, .85, 44.6), (x, z2, COURT + .1, 45.1))):
            k.quad('mj_wall', (s * a, low, b), (s * c, low, d), (s * c, h, d), (s * a, y, b))
            k.quad('dressed', (s * a, y, b), (s * c, h, d), (s * f, h, d), (s * e, y, b))     # reaches over the edging


def rail(k, a, b, h=1.05):
    a, b = Vector(a), Vector(b)
    l = (b - a).length
    n = max(1, round(l / 2.1))
    for y in (.12, h - .08):
        k.tube('iron', [a + Vector((0, y, 0)), b + Vector((0, y, 0))], .018, 4, cap=False)
    k.tube('iron', [a + Vector((0, h, 0)), b + Vector((0, h, 0))], .03, 6, cap=False)
    for i in range(n + 1):
        p = a.lerp(b, i / n)
        k.tube('iron', [p, p + Vector((0, h, 0))], .026, 5)
    m = round(l / .14)
    for i in range(m):
        p = a.lerp(b, (i + .5) / m)
        k.tube('iron', [p + Vector((0, .12, 0)), p + Vector((0, h - .08, 0))], .008, 3, cap=False)


def garden(k):
    """Pavement at the foot of both ramps, up to the roads of terrain.py."""
    for pts in ([(-46.6, 39.15), (-36.6, 39.15), (-37.5, 41.4), (-41.1, 44.3), (-44.6, 46.3), (-45.3, 48), (-46.6, 48)],
                [(34.2, 39.15), (47.8, 39.15), (47.8, 48.4), (45.2, 48.4), (45.0, 46.5), (40.7, 44.6), (36.0, 41.7)]):
        k.sheet('asphalt', pts, 0.)
        k.walk.floor(pts, 0.)
    k.walk.floor([(-STAIR, 39.15), (STAIR, 39.15), (STAIR, 39.2), (-STAIR, 39.2)], 0.)


def build():
    k = Kit()
    ground(k)
    paint(k)
    court(k)
    planting(k)
    terrace(k)
    garden(k)
    return k
