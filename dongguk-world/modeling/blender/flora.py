"""Trees, clipped shrubs and bank planting. Positions and heights were solved from photographs."""
import math
import random
from collections import defaultdict

from kit import Kit
from plaza import BANKS, BEDS, CANOPY, COURT, ISLAND, bank_height, bed_height, within

# (x, z, height, crown radius)
GINKGO = [(14.7, -20.3, 13.7, 4.4), (-14.7, -23.6, 13.4, 4.2), (12.7, 5.3, 14.6, 4.5), (-14.4, 6.1, 11.8, 3.4), (18.3, 14.1, 12.2, 3.6), (-17.9, 18.3, 9.2, 2.9)]
PINE = [(-9.2, -27.0, 6.9, 4.1), (-5.8, -30.5, 3.4, 2.0), (4.6, -31.2, 4.1, 2.7), (12.7, 29.5, 8.8, 4.0), (11.6, 28.2, 6.0, 2.6), (14.1, 18.7, 3.7, 1.5), (-7.2, 30.4, 3.4, 2.0), (-20.3, 28.6, 5.6, 2.8)]
BANK_PINE = [(-9.5, 43.6, 9.4, 3.9), (-14.6, 42.4, 6.2, 2.9), (-20.5, 43.8, 8.0, 3.5), (-27.0, 43.0, 7.0, 3.2), (9.6, 43.4, 9.6, 4.0), (15.2, 42.2, 6.4, 3.0), (21.4, 43.8, 8.4, 3.6), (28.0, 42.8, 6.6, 3.0), (-41.2, 49.6, 7.0, 3.0), (41.8, 48.6, 7.4, 3.1)]
ROUND = [(15.3, -4.4, 4.9, 3.0), (10.1, 18.8, 2.4, 1.7), (-14.2, -5.0, 3.6, 2.8), (-20.0, -5.5, 3.8, 2.7), (-27.0, -5.4, 3.7, 2.6), (29.4, 21.7, 3.6, 2.6), (30.0, -4.6, 3.6, 2.5), (-27.9, -20.1, 4.4, 2.6)]
SPREAD = [(22.0, 4.3, 4.4, 2.9), (25.9, 4.4, 4.0, 2.7), (28.5, 13.5, 4.6, 3.0), (30.9, -13.3, 4.2, 3.1), (-28.2, -13.5, 4.8, 3.2), (-27.8, 18.7, 4.8, 3.0), (-27.5, 7.7, 4.6, 3.0), (-20.4, 2.6, 4.9, 3.1), (23.0, 26.6, 4.6, 3.1), (-22.6, 24.4, 4.2, 2.7), (-34.8, 50.6, 5.2, 3.0), (36.9, 50.6, 5.6, 3.1)]


class Grove(Kit):
    """Foliage. cards holds (x, y, z, width, height, turn, tilt, light) per leaf material. The web
    draws them as instances, so triangles are only made for the preview render."""
    preview = False

    def __init__(self, seed):
        super().__init__()
        self.r = random.Random(seed)
        self.cards = defaultdict(list)
        self.crown = None                          # light at a point of the plant being built

    def card(self, mat, c, w, h, turn, tilt):
        """Slightly cupped leaf card. The renderer shades it from its centre outwards."""
        self.cards[mat].append((*c, w, h, turn, tilt, self.crown(c) if self.crown else 1.))
        if not self.preview:
            return
        ct, st, cp, sp = math.cos(turn), math.sin(turn), math.cos(tilt), math.sin(tilt)
        P = lambda u, v, d: (c[0] + u * w * ct + (d * cp - v * h * sp) * st, c[1] + v * h * cp + d * sp, c[2] - u * w * st + (d * cp - v * h * sp) * ct)
        dip = -.16 * w
        q = [(-.5, -.5), (0, -.5), (.5, -.5), (-.5, .5), (0, .5), (.5, .5)]
        p = [P(u, v, dip if u else 0) for u, v in q]
        for a, b, e, f in ((0, 1, 4, 3), (1, 2, 5, 4)):
            self.quad(mat, p[a], p[b], p[e], p[f], [(q[i][0] + .5, q[i][1] + .5) for i in (a, b, e, f)])

    def trunk(self, pts, r0, r1, mat='bark', sides=8):
        n = len(pts)
        self.tube(mat, pts, [r0 + (r1 - r0) * i / (n - 1) for i in range(n)], sides, cap=False)

    def ginkgo(self, x, z, h, R, y=.1):
        r = self.r
        top = lambda t: (x + .25 * math.sin(t * 5 + x), y + h * .93 * t, z + .22 * math.cos(t * 4 + z) - .22)
        self.trunk([(x, y - .1, z)] + [top(i / 8) for i in range(1, 9)], h * .021 + .08, .035, sides=10)
        n = int(34 + R * 5)
        for i in range(n):
            t = .20 + .78 * (i + .5) / n
            a = i * 2.4 + r.random() * .5
            # Broad below the middle, narrowing to a pointed leader.
            reach = R * min(1, 1.5 * (t - .13)**.55) * (1 - max(0, t - .42) / .60)**.75 * r.uniform(.72, 1.06)
            b, rise = top(t * .90), reach * r.uniform(.30, .62)
            e = (b[0] + reach * math.cos(a), b[1] + rise, b[2] + reach * math.sin(a))
            m = tuple(p + (q - p) * .5 for p, q in zip(b, e))
            self.trunk([b, (m[0], m[1] - rise * .12, m[2]), e], .028 + .02 * reach, .012, 'twig', 5)
            for j in range(4 + int(reach * 2.6)):
                s = r.uniform(.22, 1.08)
                c = [p + (q - p) * s + r.gauss(0, .16 + .08 * reach) for p, q in zip(b, e)]
                w = r.uniform(.95, 1.45)
                self.card('leaf_ginkgo', c, w, w * r.uniform(.85, 1.05), a + r.uniform(-1.3, 1.3), r.uniform(-.75, .75))

    def pine(self, x, z, h, R, y=.1):
        r = self.r
        lean, a0 = r.uniform(.06, .15) * h, r.random() * math.tau
        core = lambda t: (x + lean * math.sin(t * 2.6) * math.cos(a0) + .10 * h * math.sin(t * 6) * .4, y + h * .88 * t, z + lean * math.sin(t * 2.6) * math.sin(a0))
        self.trunk([(x, y - .1, z)] + [core(i / 7) for i in range(1, 8)], h * .025 + .06, .05, 'pinebark', 9)
        n = max(6, int(h * 1.5 + 2))
        for i in range(n):
            t = .36 + .62 * i / (n - 1)
            a = a0 + i * 2.35 + r.uniform(-.3, .3)
            reach = R * (1 - .72 * max(0, t - .45) / .55) * r.uniform(.66, 1.02) * (.35 if i == n - 1 else 1)
            b = core(t * .96)
            e = (b[0] + reach * .80 * math.cos(a), b[1] + h * r.uniform(.02, .08), b[2] + reach * .80 * math.sin(a))
            m = ((b[0] + e[0]) / 2, (b[1] + e[1]) / 2 - h * .02, (b[2] + e[2]) / 2)
            self.trunk([b, m, e], .03 + .016 * reach, .02, 'pinebark', 6)
            # Flat cloud pads, the signature of trained Korean pines.
            for q in range(2 if reach > 1.2 else 1):
                f = 1 - q * .48
                c = [p + (s - p) * f for p, s in zip(b, e)]
                pad = reach * (.50 - .08 * q) + .25
                for j in range(int(11 + pad * 13)):
                    u, v = r.random() * math.tau, math.sqrt(r.random()) * pad
                    w = r.uniform(.55, .95)
                    self.card('leaf_pine', (c[0] + v * math.cos(u), c[1] + .16 + (pad * .30) * (1 - (v / pad)**2) + r.gauss(0, .05), c[2] + v * math.sin(u)), w, w * .62, u + r.uniform(-1, 1), r.uniform(-1.15, .35))

    def spread(self, x, z, h, R, y=.1, mat='leaf_broad'):
        r = self.r
        stems = 3
        for i in range(stems):
            a = i * math.tau / stems + r.random()
            b = (x + .12 * math.cos(a), y - .08, z + .12 * math.sin(a))
            k = (x + R * .30 * math.cos(a), y + h * .42, z + R * .30 * math.sin(a))
            self.trunk([b, (b[0] + .05, y + h * .2, b[2]), k], .10, .06, 'twig', 7)
            for j in range(5):
                c = a + (j - 2) * .52 + r.uniform(-.2, .2)
                l = R * r.uniform(.55, .98)
                e = (x + l * math.cos(c), y + h * r.uniform(.62, .92), z + l * math.sin(c))
                self.trunk([k, ((k[0] + e[0]) / 2, (k[1] + e[1]) / 2 + .1, (k[2] + e[2]) / 2), e], .05, .015, 'twig', 5)
        for i in range(int(70 + R * R * 13)):
            u, v = i * 2.4, math.sqrt((i + .5) / (70 + R * R * 13))
            w = r.uniform(.75, 1.15)
            self.card(mat, (x + v * R * math.cos(u), y + h * (.60 + .36 * math.sqrt(max(0, 1 - v * v)) * r.uniform(.45, 1.02)), z + v * R * math.sin(u)), w, w * .85, u + r.uniform(-1, 1), r.uniform(-1.0, .5))

    def ball(self, x, z, h, R, y=.1, mat='leaf_pine', stem=True, core='leafcore'):
        """Clipped crown: a dark body with cards standing on its surface."""
        r = self.r
        cy, ry = (y + h * .60, h * .40) if stem else (y + h * .45, h * .55)
        if stem:
            for i in range(4):
                a = i * math.pi / 2 + r.random()
                self.trunk([(x, y - .08, z), (x + R * .22 * math.cos(a), y + h * .3, z + R * .22 * math.sin(a)), (x + R * .5 * math.cos(a), cy, z + R * .5 * math.sin(a))], .09, .03, 'pinebark', 6)
        for i in range(6):
            t0, t1 = -math.pi / 2 + i * math.pi / 6, -math.pi / 2 + (i + 1) * math.pi / 6
            for j in range(10):
                a, b = j * math.tau / 10, (j + 1) * math.tau / 10
                P = lambda t, u: (x + R * .86 * math.cos(t) * math.cos(u), cy + ry * .84 * math.sin(t), z + R * .86 * math.cos(t) * math.sin(u))
                self.quad(core, P(t0, a), P(t1, a), P(t1, b), P(t0, b))
        n = int(40 + R * R * 46)
        for i in range(n):
            s = 1 - 1.72 * (i + .5) / n
            u, q = i * 2.39996, math.sqrt(max(0, 1 - s * s))
            w = r.uniform(.42, .70) * (.8 + .16 * R)
            self.card(mat, (x + R * .93 * q * math.cos(u), cy + ry * .93 * s, z + R * .93 * q * math.sin(u)), w, w * .8, math.pi / 2 - u + r.uniform(-.5, .5), -math.asin(max(-1, min(1, s))) * .9 + r.uniform(-.35, .35))

    def hedge(self, path, width, height, y, mat='leaf_hedge'):
        """Clipped hedge following a path of (x, z)."""
        r = self.r
        for (a, b), (c, d) in zip(path, path[1:]):
            l = math.dist((a, b), (c, d))
            nx, nz = -(d - b) / l, (c - a) / l
            h0, h1 = (y(a, b), y(c, d)) if callable(y) else (y, y)
            w, t = width * .44, height * .9
            q = [(-w, 0), (-w * .94, t * .8), (-w * .6, t), (w * .6, t), (w * .94, t * .8), (w, 0)]
            for (u, v), (s, e) in zip(q, q[1:]):
                self.quad('leafcore', (a + nx * u, h0 + v, b + nz * u), (c + nx * u, h1 + v, d + nz * u), (c + nx * s, h1 + e, d + nz * s), (a + nx * s, h0 + e, b + nz * s))
            for i in range(int(l * (width + 1.6 * height) * 7.5)):
                f, g = r.random(), r.random() * 3.1 - 1.55
                u, v = width * .5 * max(-1, min(1, g * 1.5)), height * (1 if abs(g) < .67 else 1 - (abs(g) - .67) * .95)
                s = r.uniform(.30, .50)
                self.card(mat, (a + (c - a) * f + nx * u, h0 + (h1 - h0) * f + v, b + (d - b) * f + nz * u), s, s * .8, math.atan2(nx * g, nz * g) + r.uniform(-.8, .8), -(1.2 - abs(g)) * .8 + r.uniform(-.4, .4))


def build():
    k = Grove(1906)
    for t in GINKGO:
        k.ginkgo(*t)
        k.walk.post(t[0], t[1], t[2] * .021 + .12)
    for t in PINE:
        k.pine(*t)
        k.walk.post(t[0], t[1], t[2] * .025 + .12)
    for x, z, h, R in BANK_PINE:
        k.pine(x, z, h, R, (bed_height if abs(x) > 38 else bank_height)(x, z))
    for t in ROUND:
        k.ball(*t)
        k.walk.post(t[0], t[1], t[3] * .62)
    for x, z, h, R in SPREAD:
        k.spread(x, z, h, R, COURT if z > 48 else .1)
        k.walk.post(x, z, .34)
    # Four clipped sectors around the canopy.
    for q in range(4):
        for rad, w in ((5.75, 1.25), (4.75, .95)):
            path = [(CANOPY[0] + rad * math.cos(a), CANOPY[1] + rad * math.sin(a)) for a in (q * math.pi / 2 + .27 + i * (math.pi / 2 - .54) / 7 for i in range(8))]
            k.hedge(path, w, .86, .22)
    # Azalea masses on the banks, thinner towards the top.
    r = random.Random(77)
    for bank in BANKS:
        lo, hi = min(p[0] for p in bank), max(p[0] for p in bank)
        for row, (z, w, h) in enumerate(((40.3, 1.5, .62), (42.0, 1.4, .72), (44.4, 1.3, .60), (45.7, .9, .50))):
            path = [(x, z + .22 * math.sin(x * .8 + row)) for x in (lo + 1.4 + i * 1.6 for i in range(int((hi - lo - 2.4) / 1.6) + 1)) if within((x, z), bank)]
            if len(path) > 1:
                k.hedge(path, w, h * r.uniform(.9, 1.1), bank_height)
    for bed in BEDS:
        for i in range(26):
            x, z = r.uniform(min(p[0] for p in bed), max(p[0] for p in bed)), r.uniform(min(p[1] for p in bed), max(p[1] for p in bed))
            if within((x, z), bed):
                k.ball(x, z, r.uniform(.7, 1.2), r.uniform(.5, .85), bed_height(x, z), 'leaf_hedge', stem=False)
    for s in (-1, 1):
        for i in range(17):
            x = s * (6.6 + i * 1.46)
            k.ball(x, 58.7, .8 if i % 4 else 2.2, .46 if i % 4 else .50, COURT, 'leaf_hedge', stem=False)
    # Island planting behind the elephants, low tufts beside the water.
    for i in range(40):
        a = math.radians(r.uniform(196, 344))
        d = r.uniform(3.6, 7.3)
        k.ball(ISLAND[0] + d * math.cos(a), ISLAND[1] + d * math.sin(a), r.uniform(.55, 1.35), r.uniform(.42, .85), .5 + .5 * max(0, 1 - abs(d - 4.4) / 3), 'leaf_hedge' if i % 3 else 'leaf_broad', stem=False)
    for deg, d in ((18, 7.5), (160, 7.4), (176, 7.3), (4, 7.4), (202, 6.0), (338, 6.2)):
        a = math.radians(deg)
        k.ball(ISLAND[0] + d * math.cos(a), ISLAND[1] + d * math.sin(a), 1.0, .62, .3, 'leaf_broad', stem=False)
    return k
