"""Everything beyond the campus: Namsan with the tower, the surrounding town and the far mountains.
Heights and footprints come from around.npz, see research/around.py. Heights of untagged buildings are guesses."""
import math
from pathlib import Path

import numpy as np

from kit import Kit, triangles

DATA = np.load(Path(__file__).with_name('around.npz'))
CX, CZ = 20., 20.
TOWER = (-767., 1087.)                             # 37.55117 N 126.98823 E
FAR = 2920.                                        # silhouettes stand just inside the far plane


def polar(r, i, turns):
    a = i % turns * math.tau / turns
    return CX + r * math.cos(a), CZ + r * math.sin(a)


def terrain(k):
    rings, height, wood = DATA['rings'], DATA['height'] / 10, DATA['wood']
    turns = height.shape[1]
    rnd = np.random.default_rng(7)
    bump = rnd.uniform(-2.2, 3.4, height.shape) * (rings[:, None] > 600)
    # The first ring belongs to terrain.py, which ends where the second begins.
    for j in range(1, len(rings) - 1):
        for i in range(turns):
            q = []
            for a, b in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)):
                b %= turns
                x, z = polar(rings[a], b, turns)
                q.append((x, float(height[a, b] + (9 + bump[a, b] if wood[a, b] else -1.5)), z))
            mat = 'hill' if sum(bool(wood[a, b % turns]) for a, b in ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))) >= 2 else 'townfloor'
            k.quad(mat, *q[::-1])


def mountains(k):
    turns = DATA['layers'].shape[1]
    for n, layer in enumerate(DATA['layers']):
        r = FAR - n * 25
        top = [max(-.004, float(v)) * r for v in layer]
        for i in range(turns):
            (a, b), (c, d) = polar(r, i, turns), polar(r, i + 1, turns)
            if max(top[i], top[(i + 1) % turns]) > 8:
                k.quad(f'far{n}', (a, -70, b), (a, top[i], b), (c, top[(i + 1) % turns], d), (c, -70, d))


def town(k):
    points = DATA['points'] / 10
    for first, n, y, h, seed, r in DATA['towns']:
        p = [tuple(map(float, q)) for q in points[int(first):int(first + n)]]
        name = f'town{int(seed) % 6}'
        s = sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p)))
        if s < 0:
            p.reverse()
        low, top = y - 9, y + h
        for i in range(len(p)):
            (a, b), (c, d) = p[i - 1], p[i]
            k.quad(name, (c, low, d), (a, low, b), (a, top, b), (c, top, d))
        for t in triangles(p):
            k.poly('townroof0' if seed % 5 < 2 else 'townroof1', [(p[i][0], top, p[i][1]) for i in t])
        if h > 9 and r < 700 and n == 4:
            # Stair head on the flat roof.
            mx, mz = sum(q[0] for q in p) / 4, sum(q[1] for q in p) / 4
            q = [(mx + (a - mx) * .32, mz + (b - mz) * .32) for a, b in p]
            for i in range(4):
                (a, b), (c, d) = q[i - 1], q[i]
                k.quad(name, (c, top, d), (a, top, b), (a, top + 2.7, b), (c, top + 2.7, d))
            for t in triangles(q):
                k.poly('townroof1', [(q[i][0], top + 2.7, q[i][1]) for i in t])


def tower(k):
    """N Seoul Tower, 236.7 m on a summit of 243 m."""
    x, z = TOWER
    y = 243 - 82.39
    k.lathe('seoultower', x, z, [(9.5, y - 30), (7.4, y + 8), (5.6, y + 30), (5.0, y + 92)], 14)
    k.lathe('seoultower', x, z, [(5.0, y + 92), (9.6, y + 97), (9.6, y + 101), (14.6, y + 103.5), (15.2, y + 109), (13.4, y + 112)], 20)
    k.lathe('towerglass', x, z, [(13.4, y + 112), (13.4, y + 116.5)], 20)
    k.lathe('seoultower', x, z, [(13.4, y + 116.5), (13.9, y + 118), (11.2, y + 121), (11.2, y + 126), (8.2, y + 128.5), (8.2, y + 134), (4.4, y + 136)], 20)
    k.lathe('towerred', x, z, [(3.4, y + 136), (3.1, y + 152)], 8)
    k.lathe('seoultower', x, z, [(2.5, y + 152), (2.2, y + 172)], 8)
    k.lathe('towerred', x, z, [(1.7, y + 172), (1.5, y + 190)], 6)
    k.lathe('seoultower', x, z, [(1.0, y + 190), (.9, y + 212)], 6)
    k.lathe('towerred', x, z, [(.6, y + 212), (.3, y + 236)], 6)
    # Relay mast on the same summit and the smaller one on the eastern spur.
    for a, b, base, tall in ((x + 62, z + 10, y - 25, 98), (-105., 1160., 128, 42)):
        k.lathe('towerred', a, b, [(1.8, base), (1.1, base + tall * .5)], 5)
        k.lathe('seoultower', a, b, [(1.1, base + tall * .5), (.3, base + tall)], 5)


def build():
    k = Kit()
    k.bake = False
    terrain(k)
    mountains(k)
    town(k)
    tower(k)
    return k
