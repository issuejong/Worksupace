"""Houses and shops below the campus on the north and west. Places, sizes and roof colours come from the aerial view
(research/town.py), heights are guesses. Walls carry the drawn windows of the far town."""
import math
import random
from pathlib import Path

import numpy as np

from kit import Kit
from layout import FOOT
from terrain import ground, within

ROOFS = ('townroof0', 'roofblue', 'roofrust', 'roofwhite', 'towndark', 'townroof1')


def standing():
    """Outlines that already carry a building: the campus and the mapped blocks of around.py."""
    data = np.load(Path(__file__).with_name('around.npz'))
    points = data['points'] / 10
    mapped = [points[int(f):int(f + n)].tolist() for f, n, *_ in data['towns']]
    return [q for q in [*FOOT.values(), *mapped] if math.dist(np.mean(q, 0), (20, 20)) < 460]


def clash(ring, outlines, share=.12):
    """True where a good part of the box lies in one of the outlines."""
    u, v = (a.ravel() for a in np.meshgrid(np.linspace(.05, .95, 7), np.linspace(.05, .95, 7)))
    (a, b), (c, d), _, (e, f) = ring
    x, z = a + (c - a) * u + (e - a) * v, b + (d - b) * u + (f - b) * v
    return any(within(x, z, q).mean() > share for q in outlines)


def build():
    k, g, others = Kit(), ground(), standing()
    open_ = [s['pts'] for s in g.shapes if s['walk']]
    for i, (cx, cz, w, d, t, kind, high) in enumerate(np.load(Path(__file__).with_name('town.npz'))['roofs'].tolist()):
        r = random.Random(i * 7919)
        c, s = math.cos(t), math.sin(t)
        at = lambda u, v: (cx + u * w * c - v * d * s, cz + u * w * s + v * d * c)
        ring = [at(-.5, -.5), at(.5, -.5), at(.5, .5), at(-.5, .5)]
        base = [g.y(x, z, None) for x, z in ring + [(cx, cz)]]
        base = [b for b in base if b is not None]
        if not base or clash(ring, others) or clash(ring, open_, .02):
            continue
        low, size = min(base), w * d
        top = max(base) + (high or 3.1 * r.choice((2, 2, 3) if size < 75 else (2, 3, 3, 4) if size < 170 else (3, 4, 4, 5)) + r.uniform(.2, .9))
        wall = f'town{r.randrange(6)}'
        rim = .5 if kind != 2 else 0.
        for (a, b), (e, f) in zip(ring, ring[1:] + ring[:1]):
            k.quad(wall, (e, low - 1.5, f), (a, low - 1.5, b), (a, top + rim, b), (e, top + rim, f))
        roof = ROOFS[int(kind)]
        if kind == 2:                                  # tiled roof with a ridge along the longer side
            along = w >= d
            p, q = (at(-.5, 0), at(.5, 0)) if along else (at(0, -.5), at(0, .5))
            rise = min(w, d) * .28
            for a, b, e, f in (((0, 1), p, q, 1), ((2, 3), q, p, 1)) if along else (((1, 2), p, q, 1), ((3, 0), q, p, 1)):
                m, n = ring[a[0]], ring[a[1]]
                k.quad(roof, (n[0], top, n[1]), (m[0], top, m[1]), (b[0], top + rise, b[1]), (e[0], top + rise, e[1]))
            for m, n, o in (((3, 0, p), (1, 2, q)) if along else ((0, 1, p), (2, 3, q))):
                k.poly(wall, [(ring[n][0], top, ring[n][1]), (ring[m][0], top, ring[m][1]), (o[0], top + rise, o[1])])
        else:
            k.sheet(roof, ring, top)
            if size > 48:                              # stair head and water tank
                u, v = r.choice((-.3, .3)), r.choice((-.28, .28))
                a, b = min(.36, 3.4 / w), min(.36, 3.2 / d)
                q = [at(u + e * a / 2, v + f * b / 2) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                k.prism('townroof1' if kind == 3 else 'roofwhite', q, top, top + 2.5)
                if r.random() < .55:
                    x, z = at(-u * .9, v * .8)
                    k.lathe('roofblue' if r.random() < .5 else 'tank', x, z, [(.75, top), (.75, top + 1.5), (0, top + 1.75)], 8)
    return k
