"""Trees of the whole campus: a belt of single trees beside every path, closed canopy behind it, and
the planted rows and gardens that can be told apart in the aerial view."""
import math
import random

import numpy as np

import layout
from kit import Kit
from terrain import AROUND, CX, CZ, GRID, LOW, REACH, ground, within

# Planted rows: (kind, height, from, to, number). Read from the aerial view.
ROWS = [
    ('pine_a', 6.2, (-34, 101.6), (-33.7, 118), 4), ('bush_b', 1.3, (-32.4, 102), (-32.4, 119), 8), ('cherry', 6.6, (-54.6, 112), (-49.6, 128), 4), ('broad_c', 7.6, (-88.7, -14), (-88.7, 4), 4),
    ('broad_c', 8, (188.6, -26), (188.6, -4), 4), ('broad_c', 8, (188.6, 4), (188.6, 22), 3), ('broad_c', 8, (189, 37), (189, 74), 6), ('broad_c', 7.6, (201.1, -28), (201.1, -15.5), 3), ('broad_c', 7.6, (201.1, -2), (201.1, 19.5), 5), ('bush_b', 1.25, (201.2, -30.6), (201.2, -14.4), 11), ('bush_b', 1.25, (201.2, -3), (201.2, 21.6), 16), ('bush_a', 1.1, (200.4, -2.4), (200.4, 21), 13), ('bush_b', 1.3, (207, -33), (207, -18.6), 9), ('bush_b', 1.3, (207, -2), (207, 24), 15), ('bush_b', 1.2, (189.1, 36.2), (189.1, 52.4), 11), ('bush_b', 1.3, (186.6, -31), (186.8, .5), 18), ('broad_c', 8.4, (199.6, 36), (199.6, 76), 7),
    ('broad_c', 6.8, (52.2, 56), (54.2, 92), 8), ('cherry', 6, (51.8, 66), (52.6, 104), 5), ('ginkgo_a', 13, (63.4, 44.6), (66.6, 68.6), 5), ('ginkgo_a', 12.5, (-127.4, -70.4), (-147.8, -85.4), 6), ('ginkgo_a', 11, (240.4, -138.6), (215.2, -95), 8), ('broad_a', 10, (187.8, -46.6), (184.6, -44.6), 1), ('cherry', 7, (-76, -44.6), (-60, -46.4), 4),
    ('broad_a', 9, (-44.9, -57.6), (-44.9, -57.6), 1), ('pine_a', 6.8, (-152.4, -147), (-152.4, -147), 1), ('pine_a', 6.4, (-140.6, -143.6), (-140.6, -143.6), 1), ('pine_b', 5.6, (-149, -151.4), (-143, -151.6), 2), ('pine_a', 7, (-70, 21), (-61.6, 21.8), 3), ('broad_c', 7, (-9, 86.6), (22, 86.6), 5), ('cherry', 7, (-23.4, 84.4), (-23.4, 84.4), 1), ('cherry', 7, (-26, 81.47), (-20, 72.4), 2), ('broad_a', 9.5, (-14, 74.6), (24, 74.6), 5),
    ('spire', 13, (208.6, -8), (208.6, 20), 4), ('pine_a', 7.4, (176, -28), (184, -14), 3), ('pine_b', 5.6, (174, 34), (182, 50), 4), ('cherry', 6, (173, -4), (183, -2), 2), ('broad_c', 6.4, (175, 44), (180, 36), 2),
    ('pine_b', 5.4, (94.6, 101), (98.6, 99.4), 1), ('pine_b', 4.6, (96.6, 64.4), (96.6, 50), 3), ('pine_b', 4.6, (121.4, 64.4), (121.4, 50), 3),
    ('spire', 3.2, (-153.6, -58.7), (-153.6, -58.7), 1), ('spire', 4.6, (-157.4, -60.1), (-157.4, -60.1), 1), ('spire', 3.6, (-162, -61.9), (-162, -61.9), 1),
    ('broad_c', 7, (-123, -181.6), (-111, -181.6), 0), ('pine_b', 5, (-139, -181.8), (-97, -181.8), 6),
]
# Open ground in the photographs: beside the temple stairs, around the centennial stone and the bell, at both gates and in
# front of the theatre.
CLEAR = [
    [(98, 68), (123, 66), (125, 84), (116, 90), (100, 92)], [(77, 99), (95, 99), (96, 110), (79, 110)], [(66, 76), (92, 76), (92, 84), (84, 92), (82, 101), (74, 101), (66, 90)],
    [(279, 106), (296, 103), (298, 113), (290, 121), (282, 113)], [(243, -152), (273, -148), (274, -131), (240, -135)], [(249, -122), (263, -122), (263.4, -95), (249, -95)],
    [(-153.2, -58.), (-165.3, -62.7), (-162.8, -69.2), (-150.9, -64.)], [(-150, -13), (-150, -25), (-139, -26), (-130, -22), (-130, -13)],      # hedges and yard of Wonheunggwan
    [(-151.6, -150.6), (-141.4, -150.6), (-141.2, -138.4), (-146, -137.4), (-151.8, -141.4)],      # terrace of the Dongwoo tower
    [(175, 171), (246, 168), (246, 186), (184.4, 187.4), (184.4, 201), (180, 201)],      # sculpture studio
    [(-105.8, -96.7), (-125.5, -113.1), (-134.6, -102.2), (-115, -85.8)],      # behind the stage
    [(-166, -242), (-140, -242), (-142, -236), (-146, -228), (-160, -226), (-164, -232)], [(217.5, -58.4), (216.8, -42), (238, -42), (240.5, -80), (241.5, -94), (236.4, -95.5), (226, -76)],
    layout.strip(layout.flat(layout.ARBOUR), -3.4, 3.4), layout.strip(layout.flat(layout.BOARDS), -2.6, 3.6), layout.strip(layout.flat(layout.LANE), -3.6, 4), [(-110, -226.5), (-70, -226.5), (-70, -209), (-110, -209)],
    *(layout.strip(layout.flat(s['line']), -s['width'] / 2 - 2, s['width'] / 2 + 2) for s in layout.STEPS if s['name'] in
      ('dongwoo path', 'dongwoo steps', 'business stairs', 'side gate steps', 'social side steps', 'ridge steps', 'garden steps', 'century steps', 'annex west steps', 'forest steps', 'gate steps', 'manhae rear steps')),
]
# Ground in front of lettering, with the height of its lower edge. The aerial view shows no trees there.
SIGHT = [
    (.6, [(-46.4, -53.2), (-43.6, -56), (-39, -51.4), (-41.8, -48.6)]),      # name of the Manhae hill
    (3.4, [(-176.9, -122.4), (-184.9, -130.7), (-180.4, -135), (-172.4, -126.8)]), (3.4, [(201.5, -14), (208, -14), (208, -7), (201.5, -7)]),      # information and social science halls
]
FULL = dict(broad_a=10.5, broad_b=12.5, broad_c=8.2, cherry=7.6, pine_a=9.4, pine_b=7., spire=13., ginkgo_a=11.5, bush_a=1.1, bush_b=1.7)
# Banks where only small trees stand, so that the front above them shows as in the photographs.
LOW_TREES = [[(40.8, 96), (62, 110), (61, 131), (22, 130), (22, 118.4), (40.8, 118.4)], [(-116, -184), (-80, -184), (-80, -172), (-116, -172)]]
# Hill behind the main hall, where pines stand round the poem stone.
PINES = [[(-70, -79), (-50, -76), (-43, -55), (-47, -47), (-74, -46)]]
NORTH = -242.
GARDENS = [('hyehwa lawn', 5.4), ('hyehwa lawn south', 5.6), ('school lawn', 5.8)]


def ring(mask, steps):
    """Distance to the mask in cells, counted up to steps."""
    d = np.where(mask, 0, steps + 1)
    now = mask.copy()
    for n in range(1, steps + 1):
        p = np.pad(now, 1)
        grown = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:] | now
        if n % 2 == 0:
            grown |= p[:-2, :-2] | p[:-2, 2:] | p[2:, :-2] | p[2:, 2:]
        d[grown & ~now] = n
        now = grown
    return d


def tint(r, kind):
    v = r.uniform(.78, 1.14)
    if kind.startswith('pine'):
        return (.95 * v, 1. * v, .95 * v)
    warm = r.uniform(-.10, .16)
    return ((1 + warm) * v, v, (.92 - warm * .5) * v)


def build():
    k = Kit()
    g = ground()
    r = random.Random(1906)
    names = [s['name'] for s in g.shapes]
    leafy = [-1] + [names.index(n) for n in ('park', 'school lawn south')]
    skip = int(round(NORTH - LOW[1]))                      # nothing is planted beyond the back gate
    X, Z, label = g.X[skip:], g.Z[skip:], g.label[skip:]
    wood = np.isin(label, leafy)
    walked = np.isin(label, [i for i, s in enumerate(g.shapes) if not s['soft']]) | (label == -2)
    for d in layout.DECKS:                                 # nothing grows through a platform
        x, z = [p[0] for p in d['pts']], [p[1] for p in d['pts']]
        wood[(X > min(x) - 2.5) & (X < max(x) + 2.5) & (Z > min(z) - 2.5) & (Z < max(z) + 2.5)] = False
    for pts in CLEAR:
        wood &= ~within(X, Z, pts)
    small, pines = (np.any([within(X, Z, pts) for pts in areas], 0) for areas in (LOW_TREES, PINES))
    gap = ring(~wood, 14)                                  # to anything that is not forest floor
    near = ring(walked, 24)                                # to anything people pass
    cell = lambda x, z: (int(round((z - NORTH) / GRID)), int(round((x - LOW[0]) / GRID)))
    taken = {}

    def free(x, z, d):
        i, j = int(x // 6), int(z // 6)
        return all(math.dist((x, z), q) >= d for a in range(-1, 2) for b in range(-1, 2) for q in taken.get((i + a, j + b), ()))

    def put(kind, x, y, z, turn, size, tone):
        """Leave out what would hide lettering. By now its random numbers are drawn, so all other plants stay where they
        are; an entry in CLEAR would deal them anew."""
        if not any(size * FULL[kind] > low and within(x, z, pts) for low, pts in SIGHT):
            k.put(kind, x, y, z, turn, size, tone)

    def plant(kind, x, z, h):
        taken.setdefault((int(x // 6), int(z // 6)), []).append((x, z))
        put(kind, x, g.y(x, z) - .05, z, r.uniform(0, math.tau), h / FULL[kind], tint(r, kind))

    for kind, h, a, b, n in ROWS:
        for i in range(n):
            t = (i + .5) / n
            x, z = a[0] + (b[0] - a[0]) * t + r.uniform(-.4, .4), a[1] + (b[1] - a[1]) * t + r.uniform(-.4, .4)
            spot = g.at(x, z)
            if spot:
                plant(kind, x, z, h * r.uniform(.88, 1.12))
                i = names.index(spot[1]) if spot[1] in names else -1
                if i >= 0 and g.shapes[i]['walk']:
                    k.walk.post(x, z, .2, spot[0] + 5)
    for name, d in GARDENS:
        s = g.shapes[names.index(name)]
        xs, zs = [p[0] for p in s['pts']], [p[1] for p in s['pts']]
        for _ in range(400):
            x, z = r.uniform(min(xs), max(xs)), r.uniform(min(zs), max(zs))
            spot = g.at(x, z)
            if spot and spot[1] == name and free(x, z, d) and near[cell(x, z)] >= 0:
                kind = r.choice(('pine_b', 'broad_c', 'cherry', 'pine_a', 'bush_b'))
                plant(kind, x, z, dict(pine_b=5, broad_c=6.6, cherry=5.4, pine_a=7.4, bush_b=1.6)[kind] * r.uniform(.8, 1.2))
    # Belt of single trees.
    far = (Z > 95) | (X > 268)                         # Namsan and the park, too deep to plant tree by tree
    spots = np.argwhere(wood & (gap >= 2) & (near <= 24) & ((gap <= 11) & (near <= 17) | ~far))
    for i in r.sample(range(len(spots)), len(spots)):
        j, c = spots[i]
        x, z = g.xs[c] + r.uniform(-.5, .5), Z[j, 0] + r.uniform(-.5, .5)
        front = gap[j, c] <= 4
        if not free(x, z, 4.8 if front else 6.2):
            continue
        south = z > 90 or x > 240
        kind = r.choices(('broad_a', 'broad_b', 'broad_c', 'pine_a', 'pine_b', 'cherry', 'bush_b'), (3, 1.4, 3, 1.4, .8, 1.6, 1.6) if front else (4, 3 if south else 1.6, 2.4, 1.6, .4, .4, .5))[0]
        h = dict(broad_a=10, broad_b=12.4, broad_c=8, pine_a=9, pine_b=6.6, cherry=7, bush_b=1.8)[kind]
        if pines[j, c]:
            kind, h = ('pine_a', 'pine_b', 'pine_a', 'bush_b')[int(x) % 4], (8.4, 6.2, 7.2, 1.6)[int(x) % 4]
        if small[j, c]:
            kind, h = ('cherry', 'pine_b', 'bush_b')[int(x) % 3], (4.4, 4., 1.8)[int(x) % 3]
        plant(kind, x, z, h * r.uniform(.78, 1.16))
    # Low growth along the edges hides where the soil meets the kerb.
    spots = np.argwhere(wood & (gap >= 1) & (gap <= 3) & (near <= 3))
    for i in r.sample(range(len(spots)), int(len(spots) * .12)):
        j, c = spots[i]
        x, z = g.xs[c] + r.uniform(-.4, .4), Z[j, 0] + r.uniform(-.4, .4)
        spot = g.at(x, z)
        if spot and spot[1] in ('wood', 'park', 'school lawn south'):
            put(r.choice(('bush_a', 'bush_b')), x, spot[0] - .1, z, r.uniform(0, 6), r.uniform(.6, 1.05), tint(r, 'bush'))
    canopy(k, g, gap, near, wood)
    return k


def canopy(k, g, gap, near, wood):
    """Closed crowns seen from above and from afar. It starts behind the belt and meets the surrounding hills."""
    step = 6.
    n = int(REACH * 2 / step) + 2
    r = np.random.default_rng(11)
    x0, z0 = CX - n * step / 2, CZ - n * step / 2
    P = np.stack(np.meshgrid(x0 + np.arange(n + 1) * step, z0 + np.arange(n + 1) * step), -1) + r.uniform(-1.6, 1.6, (n + 1, n + 1, 2))
    turns = AROUND['height'].shape[1]
    H = np.zeros((n + 1, n + 1))
    ok = np.zeros((n + 1, n + 1), bool)
    names = [s['name'] for s in g.shapes]
    for j in range(n + 1):
        for i in range(n + 1):
            x, z = P[j, i]
            d = math.dist((x, z), (CX, CZ))
            if d > REACH - .5 or g.at(x, z) is None:       # beyond the ground there is nothing to stand on
                continue
            c, b = int(round((x - LOW[0]) / GRID)), int(round((z - NORTH) / GRID))
            inner = 0 <= c < wood.shape[1] and 0 <= b < wood.shape[0]
            if inner:
                ok[j, i] = wood[b, c] and gap[b, c] >= 8 and (z > 95 or x > 268)
            else:
                spot = g.at(x, z)
                ok[j, i] = spot is not None and spot[1] in ('wood', 'park')
            if ok[j, i]:
                H[j, i] = g.y(x, z) + 7.4 + r.uniform(-1.3, 1.9)
    y = lambda j, i: (float(P[j, i, 0]), float(H[j, i]), float(P[j, i, 1]))
    for j in range(n):
        for i in range(n):
            c = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]
            if all(ok[q] for q in c):
                k.quad('hill', *(y(*q) for q in c))
    # Close the sides down to the ground.
    whole = np.zeros((n + 2, n + 2), bool)
    whole[1:-1, 1:-1] = ok[:-1, :-1] & ok[1:, :-1] & ok[1:, 1:] & ok[:-1, 1:]
    for j in range(n):
        for i in range(n):
            if not whole[j + 1, i + 1]:
                continue
            for (dj, di), a, b in (((-1, 0), (j, i), (j, i + 1)), ((1, 0), (j + 1, i), (j + 1, i + 1)), ((0, -1), (j, i), (j + 1, i)), ((0, 1), (j, i + 1), (j + 1, i + 1))):
                if not whole[j + 1 + dj, i + 1 + di]:
                    p, q = y(*a), y(*b)
                    k.quad('hill', (p[0], p[1] - 9.5, p[2]), (q[0], q[1] - 9.5, q[2]), q, p)
    # Edge of the surrounding hills, which are drawn at the height of their crowns.
    for i in range(turns):
        a, b = i * math.tau / turns, (i + 1) * math.tau / turns
        if AROUND['wood'][1, i] and AROUND['wood'][1, (i + 1) % turns]:
            p, q = ((CX + REACH * math.cos(t), CZ + REACH * math.sin(t)) for t in (a, b))
            u, v = (float(AROUND['height'][1, t % turns]) / 10 for t in (i, i + 1))
            k.quad('hill', (p[0], u - 2, p[1]), (q[0], v - 2, q[1]), (q[0], v + 9, q[1]), (p[0], u + 9, p[1]))
