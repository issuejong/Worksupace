"""Ground of the Eightfold Path plaza, the roads around it and the raised forecourt.
Every boundary below was read from the rectified aerial plan (0.125 m per pixel) and
cross-checked against calibrated photographs. Metres; x = 0 is the shared axis of the
tower, the Buddha canopy, the bronze plaque and the elephant island."""
import json
import math
from pathlib import Path

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

import layout
from facade import glazing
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
BAYS = {-1: (63., 75.9), 1: (63., 73.3)}          # where the terrace stands out over the road, from and to along z
WEST_RAMP = [(-41.1, 44.3), (-37.5, 41.4), (-30.7, 47.1), (-34.3, 50.5)]
EAST_RAMP = [(36.0, 41.7), (40.7, 44.6), (34.3, 49.7), (30.5, 47.2)]
STEPS = [(39.2, 8), (43.3, 10)]                  # start and number of risers in each flight
RISE, TREAD = COURT / 18, .32


def court(k):
    deck = [(-STAIR, 46.2), (STAIR, 46.2), (5.2, 46.5), (14, 47.1), (22, 46.8), (30.5, 47.2), (34.3, 49.7), (40.6, 52.6), (45.2, 52.8), (45.2, 84.2), (-45.3, 84.2),
            (-45.3, 53.4), (-39.5, 53.4), (-34.3, 50.5), (-30.7, 47.1), (-24, 46.6), (-14.7, 47.6), (-8, 46.9)]
    k.sheet('mj_court', deck, COURT)
    # The terrace over the lower floor runs round both flanks: to the yard of the science building in the east, to the garden in the west.
    for side, back in ((1, 84.4), (-1, 84.)):
        k.walk.floor([(side * 42.6, 55.6), (side * 45.1, 55.6), (side * 45.1, back), (side * 42.6, back)], COURT)
        k.walk.floor([(side * 31.4, 69.3), (side * 42.6, 69.3), (side * 42.6, back), (side * 31.4, back)], COURT)
        bay = [(side * 45.1, BAYS[side][0] + .3), (side * 46.2, BAYS[side][0] + .3), (side * 46.2, BAYS[side][1] - .3), (side * 45.1, BAYS[side][1] - .3)]
        k.walk.floor(bay, COURT)
        k.sheet('mj_court', [(x + side * .2 * (abs(x) > 46), z) for x, z in bay], COURT + .003)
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
            k.walk.floor([p for p, _ in q], [foot + (COURT - foot) * v for _, v in q])
            for e, f, mat in ((0, .21, 'granite'), (.21, .79, 'setts'), (.79, 1, 'granite')):
                at = [(mix(mix(a, b, g), mix(d, c, g), v), v) for g, v in ((e, t), (f, t), (f, u), (e, u))]
                across, along = math.dist(a, b), math.dist(a, d)
                k.poly(mat, [(p[0], foot + (COURT - foot) * v, p[1]) for p, v in at], [(g * across / TILE.get(mat, 1.), v * along / TILE.get(mat, 1.)) for g, v in ((e, t), (f, t), (f, u), (e, u))])
        way = ((d[0] - a[0]) / math.dist(a, d), (d[1] - a[1]) / math.dist(a, d))
        k.sheet('gutter', [(p[0] - way[0] * o, p[1] - way[1] * o) for p, o in ((a, 0), (b, 0), (b, .3), (a, .3))], foot + .012)
        for p, q in ((a, d), (b, c)):
            dx, dz = q[0] - p[0], q[1] - p[1]
            l = math.hypot(dx, dz)
            nx, nz = -dz / l * .15, dx / l * .15
            for o in (-1, 1):
                k.quad('granite', (p[0] + o * nx, -.3, p[1] + o * nz), (q[0] + o * nx, -.3, q[1] + o * nz), (q[0] + o * nx, COURT + .16, q[1] + o * nz), (p[0] + o * nx, .16, p[1] + o * nz))
            k.quad('granite', (p[0] - nx, .16, p[1] - nz), (q[0] - nx, COURT + .16, q[1] - nz), (q[0] + nx, COURT + .16, q[1] + nz), (p[0] + nx, .16, p[1] + nz))


BANKS = [[(-36.6, 39.15), (-4.55, 39.15), (-4.55, 46.1), (-8, 46.9), (-14.7, 47.6), (-24, 46.6), (-30.7, 47.1), (-37.5, 41.4)],
         [(4.55, 39.15), (34.2, 39.15), (36.0, 41.7), (30.5, 47.2), (22, 46.8), (14, 47.1), (5.2, 46.5), (4.55, 46.1)]]
# Stone walls that hold the corner beds, from the foot of each ramp round to the terrace: (x, z, top of the stretch that starts here).
WALLS = {-1: [(-41.1, 44.3, 1.5), (-42.4, 44.75, 1.5), (-43.6, 45.45, 1.5), (-44.5, 46.35, 1.5), (-45.1, 47.5, 1.5), (-45.35, 48.7, 1.5), (-45.35, 49.6, 1.95), (-45.35, 53.4, 0)],
         1: [(40.7, 44.6, 1.5), (42.4, 44.75, 1.5), (43.6, 45.45, 1.5), (44.5, 46.35, 1.5), (45.05, 47.5, 1.5), (45.25, 48.6, 1.5), (45.25, 49.4, 1.93), (45.25, 51.3, 2.28), (45.25, 52.8, 0)]}
BEDS = [[(x, z) for x, z, _ in WALLS[-1]] + [(-39.5, 53.4), (-34.3, 50.5)], [(x, z) for x, z, _ in WALLS[1]] + [(40.6, 52.6), (34.3, 49.7)]]


def bank_height(x, z):
    t = max(0., min(1., (z - 39.5) / 6.9))
    return .34 + (COURT - .26) * (t * t * (3 - 2 * t) * .45 + t * .55) + .06 * math.sin(x * .9) * math.sin(z * 1.3)


def bed_height(x, z):
    # Corner beds lie level behind their walls, then rise to the forecourt. Beside the ramp they keep up with it.
    w = WEST_RAMP if x < 0 else EAST_RAMP
    a, d = w[0], w[3]
    t = ((x - a[0]) * (d[0] - a[0]) + (z - a[1]) * (d[1] - a[1])) / ((d[0] - a[0])**2 + (d[1] - a[1])**2)
    return max(1.38 + 1.06 * max(0., min(1., (z - 49.2) / 3.6)), (COURT - .04) * min(1., t))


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
            if math.dist((a, b), (c, d)) < .3 or h is bed_height and i < n - 3:      # the walls of the beds follow below
                continue
            y0, y1 = h(a, b), h(c, d)
            if min(b, d) > 49 and abs(a - c) > 1:          # along the forecourt the edging covers its rim
                y0, y1 = max(y0, COURT + .04), max(y1, COURT + .04)
            l = math.dist((a, b), (c, d))
            nx, nz = -(d - b) / l * .09, (c - a) / l * .09
            for o in (-1, 1):
                k.quad('mj_wall' if h is bed_height and i == n - 1 else 'granite', (a + o * nx, -.3, b + o * nz), (c + o * nx, -.3, d + o * nz), (c + o * nx, y1 + .07, d + o * nz), (a + o * nx, y0 + .07, b + o * nz))
            k.quad('granite', (a - nx, y0 + .07, b - nz), (c - nx, y1 + .07, d - nz), (c + nx, y1 + .07, d + nz), (a + nx, y0 + .07, b + nz))
    # Narrow bed along the foot of the facade.
    for s in (-1, 1):
        a, b = sorted((s * 5.9, s * 31.0))
        k.sheet('soil', [(a, 57.95), (b, 57.95), (b, 59.35), (a, 59.35)], COURT + .06)
        k.box('granite', a, b, COURT, COURT + .13, 57.83, 57.97)
        k.walk.block(a, b, 57.83, 59.4, COURT + .8)


HEAD = 2.08                                       # underside of the terrace


def lower(k, fr, parts, ground, low=-1.7):
    """Front of the floor below the terrace: piers of stone with open bays, windows, louvres, doors and the bank between
    them. parts are (from, to, out, what) along the wall, ground is the height of the road there."""
    flat = lambda mat, a, b, y, e, d: k.quad(mat, fr(a, y, d), fr(b, y, d), fr(b, e, d), fr(a, e, d))
    for a, b, out, what in parts:
        k.bar('dressed', fr, a, b, HEAD, HEAD + .15, -.5, out + .07)
        k.bar('dressed', fr, a, b, HEAD + .15, HEAD + .32, -.5, out + .15)
        k.bar('mj_wall', fr, a, b, HEAD + .32, COURT + .42, out - .36, out + .02, back=True)
        k.bar('dressed', fr, a, b, COURT + .42, COURT + .5, out - .4, out + .07, back=True)
        if what == 'stone':
            k.bar('mj_wall', fr, a, b, low, HEAD, -.6, out)
            continue
        g, m, back = ground((a + b) / 2), (a + b) / 2, out - (2.1 if what == 'open' else .34)
        flat('cement', a, b, low, HEAD, back)
        k.quad('soffit', fr(a, HEAD, back), fr(b, HEAD, back), fr(b, HEAD, out), fr(a, HEAD, out))
        k.bar('cement', fr, a, b, low, g + .13, back, out + .2)
        if what == 'open':                             # passage behind two piers, closed by a grille
            d = out - 1.3
            for i in range(int((b - a) / .17)):
                k.bar('iron', fr, a + .08 + i * .17, a + .10 + i * .17, g + .13, HEAD - .25, d, d + .02)
            for y in (g + .2, g + 1.3, HEAD - .28):
                k.bar('iron', fr, a, b, y, y + .05, d - .01, d + .03)
            k.bar('charcoal', fr, m - .9, m + .2, g + .13, g + 2.2, back, back + .06)
        elif what in ('door', 'blue'):
            k.bar('greysteel', fr, m - .56, m + .56, g + .13, g + 2.24, back, back + .05)
            k.bar('gateblue' if what == 'blue' else 'charcoal', fr, m - .5, m + .5, g + .15, g + 2.18, back + .03, back + .07)
            k.bar('alu', fr, m + .34, m + .42, g + 1.05, g + 1.2, back + .07, back + .11)
        elif what == 'louvre':
            for p, q, y, e in ((m - 1.5, m + .3, HEAD - 1.05, HEAD - .12), (b - .8, b - .25, g + .3, g + 1.)):
                k.bar('greysteel', fr, p, q, y, e, back, back + .05)
                for i in range(int((e - y) / .1)):
                    k.quad('alu', fr(p + .05, y + .03 + i * .1, back + .09), fr(q - .05, y + .03 + i * .1, back + .09), fr(q - .05, y + .1 + i * .1, back + .055), fr(p + .05, y + .1 + i * .1, back + .055))
        elif what == 'window':
            glazing(k, fr, a + .04, b - .04, HEAD - .95, HEAD - .06, max(2, round((b - a) / .95)), (), back + .05, 'glass_film', 'greysteel', .06, .06)
        elif what in ('poster', 'white'):
            k.bar('greysteel', fr, a + .05, b - .05, g + .2, HEAD - .1, back, back + .12)
            flat('bluepanel' if what == 'poster' else 'panel_white', a + .12, b - .12, g + .28, HEAD - .18, back + .13)
            flat('panel_white' if what == 'poster' else 'markred', a + .12, b - .12, g + .28, g + .6, back + .135)
        elif what == 'bank':
            k.bar('markred', fr, a + .04, b - .04, g + .13, g + 2.34, back, back + .1)
            glazing(k, fr, a + .2, b - .2, g + .16, g + 2.2, 2, (), back + .12, 'glass', 'alu', .07, .05)
            k.bar('dark', fr, m - .03, m + .03, g + .9, g + 1.3, back + .17, back + .22)
    # Railing on the coping. It follows the wall round the part that stands out.
    runs = []
    for a, b, out, _ in parts:
        if runs and runs[-1][2] == out:
            runs[-1][1] = b
        else:
            runs.append([a, b, out])
    y, line = COURT + .5, []
    for i, (a, b, out) in enumerate(runs):
        line += [(a + .12 * (i > 0 and out > runs[i - 1][2]) - .12 * (i > 0 and out < runs[i - 1][2]), out - .12), (b - .12 * (i < len(runs) - 1 and out > runs[i + 1][2]) + .12 * (i < len(runs) - 1 and out < runs[i + 1][2]), out - .12)]
    for (a, d), (b, e) in zip(line, line[1:]):
        rail(k, fr(a, y, d), fr(b, y, e), .66)
        (x, _, z), (v, _, w) = fr(a, 0, d), fr(b, 0, e)
        l = math.dist((x, z), (v, w))
        n = (-(w - z) / l * .16, (v - x) / l * .16)
        k.walk.wall([(x - n[0], z - n[1]), (v - n[0], w - n[1]), (v + n[0], w + n[1]), (x + n[0], z + n[1])])


def terrace(k):
    """Both flanks of the hall stand on a lower floor that opens to the roads beside it. After a walking video of November 2024."""
    west, east = BAYS[-1], BAYS[1]
    along = lambda p: lambda z: p[0][1] + (p[1][1] - p[0][1]) * max(0., min(1., (z - p[0][0]) / (p[1][0] - p[0][0])))
    o = 1.08
    lower(k, lambda x, y, d: (-45.45 - d, y, x), [
        (53.4, 55.9, 0, 'stone'), (55.9, 58.8, 0, 'open'), (58.8, 60., 0, 'stone'), (60., west[0], 0, 'open'), (west[0], 64.8, o, 'stone'), (64.8, 67., o, 'door'), (67., 67.8, o, 'stone'), (67.8, 71.6, o, 'louvre'),
        (71.6, 72.4, o, 'stone'), (72.4, 75.1, o, 'window'), (75.1, west[1], o, 'stone'), (west[1], 78.4, 0, 'window'), (78.4, 79.1, 0, 'stone'), (79.1, 82., 0, 'window'), (82., 84.3, 0, 'stone')], along(((54, -.3), (80, -1.03))))
    lower(k, lambda x, y, d: (x, y, 84.28 + d), [
        (-45.45, -41.4, 0, 'stone'), (-41.4, -40., 0, 'window'), (-40., -38.7, 0, 'blue'), (-38.7, -37.7, 0, 'stone'), (-37.7, -36.4, 0, 'blue'), (-36.4, -33.2, 0, 'window'), (-33.2, -31.4, 0, 'stone')], lambda x: -.95)
    parts = [(52.8, 55.4, 0, 'stone'), (55.4, 57., 0, 'poster'), (57., 57.7, 0, 'stone'), (57.7, 60.2, 0, 'bank'), (60.2, east[0], 0, 'door'), (east[0], 64.6, o, 'stone'), (64.6, 66.4, o, 'poster'), (66.4, 67.2, o, 'stone'),
             (67.2, 69.2, o, 'white'), (69.2, 70., o, 'stone'), (70., 72.2, o, 'door'), (72.2, east[1], o, 'stone'), (east[1], 75.8, 0, 'window'), (75.8, 76.6, 0, 'stone'), (76.6, 79.2, 0, 'window'), (79.2, 80., 0, 'stone'), (80., 82.4, 0, 'door'), (82.4, 84.4, 0, 'stone')]
    fr = lambda x, y, d: (45.35 + d, y, -x)
    lower(k, fr, [(-b, -a, out, what) for a, b, out, what in reversed(parts)], lambda x: along(((56, -.3), (80, .1)))(-x))
    k.bar('taupe', fr, -62.9, -56.6, HEAD + .04, COURT + .4, .1, .26)
    k.bar('markorange', fr, -62.9, -56.6, HEAD - .02, HEAD + .04, .1, .27)
    k.label(fr, '신한은행', -59.4, HEAD + .44, .28, 2.5, .5, '#f4f4f2')
    k.label(fr, '동국대학교지점', -56.2, HEAD - .2, .05, 1.1, .17, '#f4f4f2', '#3a3c40')
    k.box('alu', 45.4, 46.1, COURT, COURT + 1.5, 63.5, 64.3, skip='b')                       # air conditioner on the corner
    k.walk.block(45.4, 46.1, 63.5, 64.3, COURT + 1.5)
    # Walls of the corner beds in large coursed blocks.
    for s in (-1, 1):
        for (x, z, top), (v, w, _) in zip(WALLS[s], WALLS[s][1:]):
            k.bar_line('mj_wall', (x, -1.5, z), (v, -1.5, w), .34, top + 1.5)
            k.bar_line('dressed', (x, top, z), (v, top, w), .42, .1)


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
    for pts in ([(-46.6, 39.15), (-36.6, 39.15), (-37.5, 41.4), *((x, z) for x, z, _ in WALLS[-1][:5]), (-45.25, 48), (-46.6, 48)],
                [(34.2, 39.15), (47.8, 39.15), (47.8, 48.4), (45.2, 48.4), *((x, z) for x, z, _ in WALLS[1][4::-1]), (36.0, 41.7)]):
        k.sheet('asphalt', pts, 0.)
        k.walk.floor(pts, 0.)
    # Red band along the foot of the west ramp and its bed, continued by the margin of the west road.
    rim = [(-34.2, 38.1), (-37.3, 38.4), (-40.6, 39.9), (-43.7, 42.2), (-45.8, 44.4), (-46.6, 45.7)]
    k.sheet('redway', [*rim, (-46.6, 48), (-45.2, 48), *((x, z) for x, z, _ in WALLS[-1][4::-1]), (-37.5, 41.4), (-36.6, 39.3), (-34.2, 39.3)], .007)
    k.sheet('yellow', layout.strip(rim, -.06, .06), .012)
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
