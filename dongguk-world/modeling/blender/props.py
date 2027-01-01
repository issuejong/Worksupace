"""Things that stand in many places. Each function models one of them around the origin, facing +z.
The web draws every copy from a single set of meshes."""
import math
import random

import cars
import furniture
from flora import GOLDEN, Grove
from kit import Kit

ROUND = ('leafdark', 'pinedark', 'hedgecore', 'carpaint')              # shaded as one smooth surface


class Tree(Grove):
    """Leaf cards become triangles here, in random order, so that any part of them still covers the crown."""
    preview, keep = True, False

    def __init__(self, seed):
        super().__init__(seed)
        self.queue = []

    def card(self, mat, c, face, w, h, light=1.):
        self.queue.append((mat, c, face, w, h, light))

    def finish(self):
        self.r.shuffle(self.queue)
        for q in self.queue:
            super().card(*q)
        return self

    def core(self, mat, c, r, rows=5, sides=9, low=-1.):
        """Uneven middle of a clump, so that no round ball shows between the leaves."""
        a0, n = math.asin(low), max(1, round(math.tau * max(r[0], r[2]) / 1.5))
        bump = {(i, j): self.r.uniform(.72, 1.22) for i in range(rows + 1) for j in range(sides)}

        def P(i, j):
            t, a, b = a0 + (math.pi / 2 - a0) * i / rows, (j + .5 * (i % 2)) * math.tau / sides, bump[i, 0 if i in (0, rows) else j % sides]
            return c[0] + r[0] * b * math.cos(t) * math.cos(a), c[1] + r[1] * b * math.sin(t), c[2] + r[2] * b * math.cos(t) * math.sin(a)
        for i in range(rows):
            for j in range(sides):
                q, t = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], [(j * n / sides, i * .6), (j * n / sides, i * .6 + .6), ((j + 1) * n / sides, i * .6 + .6), ((j + 1) * n / sides, i * .6)]
                self.poly(mat, q[:2] + q[3:] if i == rows - 1 else q, t[:2] + t[3:] if i == rows - 1 else t)

    def crown(self, leaf, core, blobs, count, size, flat=1., loose=.26):
        """blobs are (x, y, z, radius, height, shade). The first ones also get an opaque middle."""
        cy = sum(b[1] for b in blobs) / len(blobs)
        for i, (x, y, z, r, h, shade, solid) in enumerate(blobs):
            if solid:
                self.core(core, (x, y, z), (r * .50, h * .52, r * .50), 4 if i == 0 else 3, 8 if i == 0 else 6, -.8)
            n = max(5, round(count * r * r))
            out = (x, (y - cy) * .8 + .4, z)
            self.clump(leaf, (x, y, z), (r, h, r), n, size, out if x or z else (0, 1, 0), -.86, shade, loose, flat)


def broad(seed, h, R, low=.30, rings=((.40, .60, 5, .46), (.60, .70, 6, .44), (.79, .42, 4, .42), (.93, 0, 1, .40)), leaf='leaf_broad', size=1.36, lean=.03):
    """Round-headed broadleaf tree."""
    k = Tree(seed)
    r = k.r
    top = lambda t: (h * lean * math.sin(t * 3 + seed), h * t, h * lean * math.cos(t * 2.4 + seed))
    k.trunk([(0, -.3, 0)] + [top(t) for t in (.12, low, .62)], h * .021 + .06, .05, sides=6)
    blobs = [(0, h * .64, 0, R * .66, h * .27, .62, True)]
    for i, (t, f, m, c) in enumerate(rings):
        for j in range(m):
            a = (j + i * .5) * math.tau / m + r.uniform(-.25, .25)
            d = R * f * r.uniform(.88, 1.12)
            p = (d * math.cos(a), h * (t + r.uniform(-.03, .03)), d * math.sin(a))
            rad = R * c * r.uniform(.88, 1.1)
            blobs.append((*p, rad, rad * .84, .74 + .34 * t, j % 2 == 0 and i < 3))
            if i < 2 and j % 2 == 0:
                q = top(max(low, t - .22))
                k.trunk([q, ((q[0] + p[0]) / 2, (q[1] + p[1]) / 2 + .1, (q[2] + p[2]) / 2), p], .05 + h * .006, .03, 'twig', 4)
    k.crown(leaf, 'leafdark', blobs, 5.2, size)
    return k.finish()


def pine(seed, h, R, n=8, low=.42):
    """Red pine: a bare bent trunk under flat pads."""
    k = Tree(seed)
    r = k.r
    a0 = r.random() * math.tau
    bend = lambda t: (h * .075 * math.sin(t * 4.6) * math.cos(a0) + h * .05 * t, h * t, h * .075 * math.sin(t * 3.8) * math.sin(a0))
    k.trunk([(0, -.3, 0)] + [bend(t) for t in (.15, .32, .52, .74, .92)], h * .018 + .07, .05, 'pinebark', 6)
    blobs = []
    for i in range(n):
        t = low + (.97 - low) * i / (n - 1)
        a, d = a0 + i * GOLDEN, R * (1 - .8 * max(0, t - .55) / .45) * r.uniform(.5, .9) * (i < n - 1)
        q, rad = bend(t), R * r.uniform(.34, .48)
        p = (q[0] + d * math.cos(a), h * t, q[2] + d * math.sin(a))
        blobs.append((*p, rad, rad * .46, .80 + .32 * t, True))
        if d > .4:
            s = bend(max(low - .1, t - .07))
            k.trunk([s, p], .035 + .012 * d, .025, 'pinebark', 4)
    k.crown('leaf_pine', 'pinedark', blobs, 11., .98, .86, .2)
    return k.finish()


def bush(seed, h, R, leaf='leaf_hedge'):
    k = Tree(seed)
    k.crown(leaf, 'leafdark', [(0, h * .42, 0, R, h * .60, .96, True)], 34 / R / R, .52 + .22 * R, .9, .2)
    return k.finish()


def ball(seed, R=.85, h=1.5):
    """Clipped round shrub: a closed dome with short shoots all over."""
    k = Tree(seed)
    rows, sides = 6, 12
    P = lambda i, j: (R * .97 * math.cos(-.35 + 1.92 * i / rows) * math.cos(j * math.tau / sides), h * .46 + h * .52 * math.sin(-.35 + 1.92 * i / rows), R * .97 * math.cos(-.35 + 1.92 * i / rows) * math.sin(j * math.tau / sides))
    for i in range(rows):
        for j in range(sides):
            q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
            t = [(j * .55, i * .4), (j * .55, i * .4 + .4), (j * .55 + .55, i * .4 + .4), (j * .55 + .55, i * .4)]
            k.poly('hedgecore', q if i < rows - 1 else q[:2] + q[3:], t if i < rows - 1 else t[:2] + t[3:])
    k.clump('leaf_hedge', (0, h * .46, 0), (R * .98, h * .52, R * .98), 46, .46, (0, .3, 0), -.5, .62, .1, 1.)
    return k.finish()


def spire(seed, h, R):
    """Dawn redwood and young conifers: a narrow cone."""
    k = Tree(seed)
    k.trunk([(0, -.3, 0), (0, h * .5, 0), (0, h * .95, 0)], h * .016 + .05, .03, sides=5)
    blobs = [(0, h * .42, 0, R * .8, h * .3, .66, True)]
    for i in range(7):
        t = .2 + .74 * i / 6
        w = R * (1.06 - .92 * t)
        for j in range(3 if i < 5 else 1):
            a = (j + i * .4) * math.tau / 3
            d = w * .55 if i < 5 else 0
            blobs.append((d * math.cos(a), h * t, d * math.sin(a), w * .62, h * .085, .72 + .34 * t, i % 2 == 0 and j == 0))
    k.crown('leaf_broad', 'leafdark', blobs, 7., 1.1)
    return k.finish()


def vine(seed, stem):
    """Two metres and a half of wisteria over the arches of passages.arbour: leaves on the hoops and shoots that hang in."""
    k = Tree(seed)
    r = k.r
    half, eave, rise = 1.78, 2.45, 1.12
    for i in range(210):
        t, z = r.uniform(-.25, math.pi + .25), r.uniform(-1.4, 1.4)
        c, s = math.cos(t), math.sin(t)
        out = r.uniform(.03, .34) if r.random() < .82 else -r.uniform(.05, .35)
        p = (-(half + out) * c, eave + (rise + out) * s - (.25 if s < 0 else 0), z)
        face = (-c + r.gauss(0, .4), s + .2 + r.gauss(0, .4), r.gauss(0, .5)) if out > 0 else (r.gauss(0, 1), -.3, r.gauss(0, 1))
        w = r.uniform(.5, .82)
        k.card('leaf_broad', p, face, w, w, (.62 + .5 * max(0, s)) * r.uniform(.8, 1.2) * (1 if out > 0 else .62))
    if stem:
        for i in range(2):                             # twisted stems climb on the open side
            x, z, a = 2.05 + i * .12, -.5 + i * .7, r.uniform(0, 6)
            pts = [(x + .09 * math.sin(a + j * 1.5), j * .42 - .3, z + .11 * math.cos(a + j * 1.5)) for j in range(7)] + [(1.5, 3.0, z + .2), (.7, 3.5, z + .7)]
            k.trunk(pts, .075, .03, 'twig', 5)
    return k.finish()


MAKE = dict(
    broad_a=lambda: broad(3, 10.5, 4.3), broad_b=lambda: broad(8, 12.5, 4.6, .26), broad_c=lambda: broad(21, 8.2, 3.7, .24),
    cherry=lambda: broad(14, 7.6, 4.4, .22, ((.44, .66, 6, .40), (.64, .66, 6, .40), (.84, .30, 3, .40))),
    pine_a=lambda: pine(5, 9.4, 3.9), pine_b=lambda: pine(12, 7., 3.2, 7), spire=lambda: spire(4, 13, 2.6),
    ginkgo_a=lambda: broad(31, 11.5, 3.4, .22, ((.30, .55, 5, .46), (.48, .66, 6, .44), (.66, .52, 5, .42), (.82, .30, 3, .40), (.96, 0, 1, .34)), 'leaf_ginkgo', 1.2),
    vine_a=lambda: vine(41, True), vine_b=lambda: vine(52, False),
    bush_a=lambda: bush(2, 1.1, .8), bush_b=lambda: bush(9, 1.7, 1.1, 'leaf_broad'), ball=lambda: ball(6), **cars.MAKE, **furniture.MAKE,
)
