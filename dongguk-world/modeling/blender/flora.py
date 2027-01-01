"""Trees, clipped shrubs and bank planting. Positions and heights were solved from photographs.

A crown is a set of clumps. Every clump has an opaque, leafy core and leaf cards that face away
from its middle, so sunlight models the volume and nothing shows through."""
import math
import random
from collections import defaultdict

from kit import Kit
from plaza import BANKS, BEDS, COURT, ISLAND, CANOPY, bank_height, bed_height, kind, within

# (x, z, height, crown radius, fullness)
GINKGO = [(14.7, -20.3, 13.7, 5.2, 1.), (-14.7, -23.6, 13.6, 4.9, .74), (12.7, 5.3, 14.6, 4.4, .8), (-14.4, 6.1, 9.6, 2.9, .75)]
# (x, z, height, crown radius, style)
PINE = [(-9.2, -27.0, 6.9, 4.4, 'umbrella'), (-5.8, -30.5, 3.4, 2.1, 'cloud'), (4.6, -31.2, 4.1, 2.9, 'cloud'), (12.7, 29.5, 8.8, 4.0, 'umbrella'), (11.6, 28.2, 6.0, 2.6, 'cloud'), (14.1, 18.7, 3.7, 1.7, 'cloud'),
        (-7.2, 30.4, 3.4, 2.0, 'cloud'), (-20.3, 28.6, 5.6, 2.8, 'cloud')]
BANK_PINE = [(-9.5, 43.6, 9.4, 3.9), (-14.6, 42.4, 6.2, 2.9), (-20.5, 43.8, 8.0, 3.5), (-27.0, 43.0, 7.0, 3.2), (9.6, 43.4, 9.6, 4.0), (15.2, 42.2, 6.4, 3.0), (21.4, 43.8, 8.4, 3.6), (28.0, 42.8, 6.6, 3.0), (-41.6, 48.4, 7.4, 3.2), (41.4, 49.2, 8.6, 3.2)]
DOME = [(15.3, -4.4, 4.9, 3.0), (-14.2, -5.0, 3.6, 2.7), (-20.0, -5.5, 3.8, 2.7), (-27.0, -5.4, 3.7, 2.6), (29.4, 21.7, 3.6, 2.6), (30.0, -4.6, 3.6, 2.5), (-27.9, -20.1, 4.4, 2.6)]
BALL = [(10.1, 18.8, 2.2, 1.35)]
SPREAD = [(22.0, 4.3, 4.4, 2.9), (25.9, 4.4, 4.0, 2.7), (28.5, 13.5, 4.6, 3.0), (30.9, -13.3, 4.2, 3.1), (-28.2, -13.5, 4.8, 3.2), (-27.8, 18.7, 4.8, 3.0), (-27.5, 7.7, 4.6, 3.0), (-20.4, 2.6, 4.9, 3.1), (23.0, 26.6, 4.6, 3.1),
          (-34.8, 50.6, 5.2, 3.0), (36.9, 50.6, 5.6, 3.1)]
GOLDEN = math.pi * (3 - math.sqrt(5))


class Grove(Kit):
    """cards holds (x, y, z, width, height, turn, tilt, light) per leaf material. turn and tilt are
    the bearing and elevation of the side the card faces. The web draws cards as instances, so
    triangles are only made for the preview render."""
    preview = False
    keep = True

    def __init__(self, seed):
        super().__init__()
        self.r = random.Random(seed)
        self.cards = defaultdict(list)

    def card(self, mat, c, face, w, h, light=1.):
        l = math.sqrt(sum(v * v for v in face)) or 1
        turn, tilt = math.atan2(face[0], face[2]), math.asin(max(-1, min(1, face[1] / l)))
        if self.keep:
            self.cards[mat].append((*c, w, h, turn, tilt, light))
        if self.preview:
            self.tones.setdefault(mat, []).append(min(1., light / 1.15))
            ct, st, cp, sp = math.cos(turn), math.sin(turn), math.cos(tilt), math.sin(tilt)
            P = lambda u, v: (c[0] + u * w * ct - v * h * sp * st, c[1] + v * h * cp, c[2] - u * w * st - v * h * sp * ct)
            self.quad(mat, P(-.5, -.5), P(.5, -.5), P(.5, .5), P(-.5, .5), [(0, 0), (1, 0), (1, 1), (0, 1)])

    def core(self, mat, c, r, rows=5, sides=9, low=-1.):
        """Opaque ellipsoid. low cuts the underside off, -1 keeps it whole."""
        a0 = math.asin(low)
        P = lambda i, j: (c[0] + r[0] * math.cos(a0 + (math.pi / 2 - a0) * i / rows) * math.cos(j * math.tau / sides), c[1] + r[1] * math.sin(a0 + (math.pi / 2 - a0) * i / rows),
                          c[2] + r[2] * math.cos(a0 + (math.pi / 2 - a0) * i / rows) * math.sin(j * math.tau / sides))
        n = max(1, round(math.tau * max(r[0], r[2]) / 1.5))
        T = lambda i, j: (j * n / sides, c[1] + r[1] * 2 * i / rows / 1.5)
        for i in range(rows):
            for j in range(sides):
                q, t = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], [T(i, j), T(i + 1, j), T(i + 1, j + 1), T(i, j + 1)]
                if i == rows - 1:
                    q, t = [q[0], q[1], q[3]], [t[0], t[1], t[3]]
                self.poly(mat, q, t)

    def clump(self, mat, c, r, count, size, out=(0, 1, 0), low=-.7, shade=1., loose=.28, flat=1.):
        """Cards on an ellipsoid. out points from the middle of the crown to this clump."""
        R = self.r
        for i in range(count):
            s = 1 - (1 - low) * (i + .5) / count
            a, q = i * GOLDEN + R.uniform(-.2, .2), math.sqrt(max(0, 1 - s * s))
            d = (q * math.cos(a), s, q * math.sin(a))
            k = R.uniform(.84, 1.08)
            p = tuple(v + e * f * k for v, e, f in zip(c, d, r))
            face = [e / f + R.gauss(0, .30) / max(r) for e, f in zip(d, r)]
            if R.random() < loose:                          # some stand on edge and soften the outline
                face = [-d[2] + R.gauss(0, .3), R.uniform(-.2, .5), d[0] + R.gauss(0, .3)]
            facing = sum(e * o for e, o in zip(d, out))
            light = shade * (.34 + .42 * (.5 + .5 * s) + .34 * max(0, facing)) * R.uniform(.74, 1.22)
            w = size * R.uniform(.82, 1.2)
            self.card(mat, p, face, w, w * flat * R.uniform(.88, 1.06), light)

    def trunk(self, pts, r0, r1, mat='bark', sides=8):
        n = len(pts)
        self.tube(mat, pts, [r0 + (r1 - r0) * i / (n - 1) for i in range(n)], sides, cap=False)

    def limb(self, a, b, r, mat, sag=.06):
        l = math.dist(a, b)
        m = tuple((p + q) / 2 for p, q in zip(a, b))
        self.trunk([a, (m[0], m[1] - l * sag, m[2]), b], r, r * .35, mat, 6 if r > .05 else 5)

    def ginkgo(self, x, z, h, R, full=1., y=.1):
        r = self.r
        low, tall = h * .21, h * .79 - R * .42            # shoots reach above the last ring
        lean = lambda t: (x + .3 * math.sin(t * 4 + x), y + h * t, z + .25 * math.sin(t * 5 + z))
        self.trunk([(x, y - .1, z)] + [lean(i / 7 * .86) for i in range(1, 8)], h * .029 + .02, .05, sides=10)
        for a in range(5):                                  # root flare
            t = a * math.tau / 5 + x
            self.limb((x + .1 * math.cos(t), y + .42, z + .1 * math.sin(t)), (x + h * .05 * math.cos(t), y - .06, z + h * .05 * math.sin(t)), h * .013, 'bark', -.1)
        size = .58 + R * .050
        self.core('leafcore', (x, y + low + tall * .40, z), (R * .60 * full**.5, tall * .38, R * .60 * full**.5), 6, 11)
        self.core('leafcore', (x, y + low + tall * .66, z), (R * .38 * full**.5, tall * .28, R * .38 * full**.5), 5, 9)
        for ring, (t, f, m) in enumerate(((.05, .50, 5), (.19, .84, 8), (.36, .93, 9), (.53, .60 + .28 * full, 9), (.69, .36 + .36 * full, 7), (.83, .18 + .30 * full, 5), (.94, .08 + .12 * full, 3))):
            m = max(1, round(m * (.62 + R * .10)))
            for i in range(m):
                a = (i + ring * .5) * math.tau / m + r.uniform(-.2, .2) + x
                c = R * (.21 + .07 * full) * r.uniform(.88, 1.14)
                d = max(0, R * f * r.uniform(.94, 1.06) - c)
                p = (x + d * math.cos(a), y + low + tall * t + r.uniform(-.3, .3), z + d * math.sin(a))
                self.limb(lean(max(.16, (p[1] - y - d * .55) / h)), p, .03 + .012 * R, 'twig', .10)
                up = 1.12 + .55 * t
                self.clump('leaf_ginkgo', p, (c, c * up, c), int((20 + 16 * full) * (c / 1.2)**1.2), size, (math.cos(a) * .8, .5, math.sin(a) * .8), -.72, .66 + .40 * t)
                # Young shoots stand out of the crown.
                for q in range(2 + int(t * 3)):
                    b, e = a + r.uniform(-.5, .5), r.uniform(.75, 1.25)
                    s = (p[0] + c * .55 * math.cos(b), p[1] + c * up * e, p[2] + c * .55 * math.sin(b))
                    self.card('leaf_ginkgo', s, (math.cos(b) + r.gauss(0, .5), .2, math.sin(b) + r.gauss(0, .5)), size * .62, size * 1.0, .80 + .3 * t)

    def pine(self, x, z, h, R, style='cloud', y=.1):
        r = self.r
        a0, lean = r.random() * math.tau, r.uniform(.05, .11) * h
        core = lambda t: (x + lean * math.sin(t * 5.2) * math.cos(a0) + lean * t * .8, y + h * .90 * t, z + lean * math.sin(t * 4.4 + .8) * math.sin(a0) - lean * .7 * math.sin(a0) * (1 - t))
        self.trunk([(x, y - .1, z)] + [core(i / 8) for i in range(1, 9)], h * .021 + .075, .045, 'pinebark', 9)
        pads = []
        if style == 'umbrella':
            for ring, (t, f, m) in enumerate(((.60, .74, 7), (.74, .62, 6), (.86, .36, 5), (.94, 0, 1))):
                for i in range(m):
                    a = a0 + (i + ring * .5) * math.tau / m + r.uniform(-.25, .25)
                    pads.append((t + r.uniform(-.04, .04), a, R * f * r.uniform(.88, 1.12), R * r.uniform(.29, .37)))
        else:
            n = int(6 + R * 2.6)
            for i in range(n):
                t = .40 + .56 * (i / (n - 1))
                f = (1 - .86 * max(0, t - .5) / .5) * r.uniform(.55, .98)
                pads.append((t, a0 + i * GOLDEN, R * f * .84, (.36 + .15 * R) * r.uniform(.82, 1.14)))
        for t, a, d, p in pads:
            b = core(min(.98, max(.22, t - .06)))
            e = (b[0] + d * math.cos(a), y + h * t, b[2] + d * math.sin(a))
            if d > .3:
                self.limb(b, (e[0], e[1] - p * .15, e[2]), .025 + .014 * d, 'pinebark', .05)
            flat = .50 if style == 'umbrella' else .56
            self.core('pinecore', e, (p * .80, p * flat * .74, p * .80), 4, 8, -.55)
            self.clump('leaf_pine', (e[0], e[1] + p * .03, e[2]), (p * .93, p * flat, p * .93), int(18 + 36 * p * p), .40 + .20 * p, (math.cos(a) * .4, .9, math.sin(a) * .4), -.62, (.52 + .28 * t if style == 'umbrella' else 1.02 + .38 * t), .30, .86)

    def dome(self, x, z, h, R, y=.1):
        """Table pine: many stems under one shallow dome."""
        r = self.r
        for i in range(6):
            a = i * math.tau / 6 + r.uniform(-.3, .3)
            self.trunk([(x + .08 * math.cos(a), y - .08, z + .08 * math.sin(a)), (x + R * .22 * math.cos(a), y + h * .30, z + R * .22 * math.sin(a)), (x + R * .58 * math.cos(a), y + h * .62, z + R * .58 * math.sin(a))], .085, .03, 'pinebark', 6)
        c = (x, y + h * .46, z)
        self.core('pinecore', c, (R * .80, h * .43, R * .80), 5, 11, -.18)
        for ring, (t, m) in enumerate(((.08, 9), (.42, 7), (.78, 4), (1.0, 1))):
            for i in range(m):
                a = (i + ring * .5) * math.tau / m + r.uniform(-.2, .2)
                e, q = math.sin(t * math.pi / 2), math.cos(t * math.pi / 2)
                p = R * r.uniform(.29, .36)
                self.clump('leaf_pine', (x + R * .74 * q * math.cos(a), c[1] + h * .40 * e, z + R * .74 * q * math.sin(a)), (p, p * .74, p), int(12 + 17 * p * p), .44 + .13 * p, (q * math.cos(a), e + .3, q * math.sin(a)), -.4, .72 + .30 * t, .3, .86)

    def spread(self, x, z, h, R, y=.1, mat='leaf_broad'):
        """Low, open crown on several stems."""
        r = self.r
        tips = []
        for ring, (t, f, m) in enumerate(((.60, .74, 7), (.76, .52, 5), (.88, .18, 3))):
            for i in range(m):
                tips.append((t, (i + ring * .5) * math.tau / m + r.uniform(-.25, .25) + x, R * f * r.uniform(.86, 1.12)))
        for i in range(3):
            a = i * math.tau / 3 + z
            k = (x + R * .24 * math.cos(a), y + h * .40, z + R * .24 * math.sin(a))
            self.trunk([(x + .1 * math.cos(a), y - .08, z + .1 * math.sin(a)), (x + .16 * math.cos(a), y + h * .2, z + .16 * math.sin(a)), k], .095, .06, 'twig', 7)
            for t, b, d in tips[i::3]:
                self.limb(k, (x + d * math.cos(b), y + h * t, z + d * math.sin(b)), .04, 'twig', .02)
        for t, a, d in tips:
            p = R * r.uniform(.27, .35)
            c = (x + d * math.cos(a), y + h * t, z + d * math.sin(a))
            self.core('leafcore', c, (p * .72, p * .42, p * .72), 4, 7, -.6)
            self.clump(mat, c, (p, p * .62, p), int(14 + 24 * p * p), .52 + .14 * p, (math.cos(a) * .6, .8, math.sin(a) * .6), -.6, .74 + .30 * t, .32)

    def ball(self, x, z, h, R, y=.1, mat='leaf_hedge', core='leafcore'):
        """Shrub clipped or grown to a dome that reaches the ground."""
        c = (x, y + h * .42, z)
        self.core(core, c, (R * .88, h * .54, R * .88), 4, 9, -.75)
        self.clump(mat, c, (R * .96, h * .58, R * .96), int(16 + R * R * 46 + h * 6), .30 + .14 * R, (0, 1, 0), -.72, .98, .2, .9)

    def hedge(self, path, width, height, y, mat='leaf_hedge', wall=False):
        """Clipped hedge following a path of (x, z), rounded shoulders."""
        r = self.r
        along = 0
        for (a, b), (c, d) in ((path[0], path[1]), (path[-1], path[-2])):       # closed ends
            l, h = math.dist((a, b), (c, d)), y(a, b) if callable(y) else y
            nx, nz, w, t = -(d - b) / l, (c - a) / l, width * .47, height * .95
            self.poly('leafcore', [(a + nx * u, h + v, b + nz * u) for u, v in ((-w, -.05), (w, -.05), (w * .97, t * .74), (w * .66, t), (-w * .66, t), (-w * .97, t * .74))][::-1], [(u / 1.5, v / 1.5) for u, v in ((-w, 0), (w, 0), (w, t * .74), (w * .66, t), (-w * .66, t), (-w, t * .74))][::-1])
            for i in range(int(width * height * 14)):
                u, v, s = r.uniform(-w, w), r.uniform(0, t), r.uniform(.24, .36)
                self.card(mat, (a + nx * u + (a - c) / l * .04, h + v, b + nz * u + (b - d) / l * .04), ((a - c) / l + r.gauss(0, .3), .2, (b - d) / l + r.gauss(0, .3)), s, s * .9, r.uniform(.6, .95))
        for (a, b), (c, d) in zip(path, path[1:]):
            l = math.dist((a, b), (c, d))
            nx, nz = -(d - b) / l, (c - a) / l
            h0, h1 = (y(a, b), y(c, d)) if callable(y) else (y, y)
            w, t = width * .47, height * .95
            q = [(-w, -.05, 0), (-w * .97, t * .74, .7), (-w * .66, t, 1.05), (w * .66, t, 1.6), (w * .97, t * .74, 1.95), (w, -.05, 2.6)]
            for (u, v, s0), (s, e, s1) in zip(q, q[1:]):
                self.quad('leafcore', (a + nx * u, h0 + v, b + nz * u), (a + nx * s, h0 + e, b + nz * s), (c + nx * s, h1 + e, d + nz * s), (c + nx * u, h1 + v, d + nz * u),
                          [(along / 1.5, s0 / 1.5), (along / 1.5, s1 / 1.5), ((along + l) / 1.5, s1 / 1.5), ((along + l) / 1.5, s0 / 1.5)])
            along += l
            for i in range(int(l * (width + 1.5 * height) * 8)):
                f, g = r.random(), r.uniform(-1.5, 1.5)
                top = abs(g) < .62
                u, v = width * .5 * max(-1, min(1, g * 1.62)), height * (1 if top else 1 - (abs(g) - .62) * 1.05)
                s = r.uniform(.26, .40)
                face = (nx * g * (.5 if top else 1.4) + r.gauss(0, .35), 1. if top else .25 + r.gauss(0, .2), nz * g * (.5 if top else 1.4) + r.gauss(0, .35))
                self.card(mat, (a + (c - a) * f + nx * u, h0 + (h1 - h0) * f + v, b + (d - b) * f + nz * u), face, s, s * .9, (.95 if top else .55 + .4 * v / height) * r.uniform(.85, 1.15))


def build():
    for x, z, *_ in GINKGO + PINE + DOME + SPREAD:
        if z < 32 and kind((x, z))[0] != 'grass':
            raise ValueError(f'A tree stands on a path at {x}, {z}')
    k = Grove(1906)
    for x, z, h, R, full in GINKGO:
        k.ginkgo(x, z, h, R, full)
        k.walk.post(x, z, h * .029 + .08)
    for x, z, h, R, style in PINE:
        k.pine(x, z, h, R, style)
        k.walk.post(x, z, h * .021 + .14)
    for x, z, h, R in BANK_PINE:
        k.pine(x, z, h, R, 'umbrella' if h > 7.5 else 'cloud', (bed_height if abs(x) > 38 else bank_height)(x, z))
    for t in DOME:
        k.dome(*t)
        k.walk.post(t[0], t[1], t[3] * .55)
    for t in BALL:
        k.ball(*t, mat='leaf_pine', core='pinecore')
        k.walk.post(t[0], t[1], t[3] * .95, t[2])
    for x, z, h, R in SPREAD:
        k.spread(x, z, h, R, COURT if z > 48 else .1)
        k.walk.post(x, z, .34)
    # Four clipped sectors around the canopy.
    for q in range(4):
        path = [(CANOPY[0] + 5.35 * math.cos(a), CANOPY[1] + 5.35 * math.sin(a)) for a in (q * math.pi / 2 + .29 + i * (math.pi / 2 - .58) / 7 for i in range(8))]
        k.hedge(path, 2.15, .80, .22)
    # Azalea masses on the banks, thinner towards the top.
    r = random.Random(77)
    for bank in BANKS:
        lo, hi = min(p[0] for p in bank), max(p[0] for p in bank)
        for row, (z, w, h) in enumerate(((40.4, 1.9, .62), (42.2, 1.7, .72), (44.3, 1.6, .60), (45.7, .9, .50))):
            path = [(x, z + .22 * math.sin(x * .8 + row)) for x in (lo + 1.4 + i * 1.6 for i in range(int((hi - lo - 2.4) / 1.6) + 1)) if within((x, z), bank)]
            if len(path) > 1:
                k.hedge(path, w, h * r.uniform(.9, 1.1), bank_height)
    # Corner beds: azaleas along the wall, a clipped row above the bank in the east, one large dome in each.
    for s, rows, domes in ((-1, [[(40.6, 45.2), (42.2, 45.7), (43.4, 46.4), (44.2, 47.4), (44.5, 48.6), (44.5, 50)]], [(43.5, 52., 2.3, 1.55), (38.9, 51.6, 2.1, .8)]),
                           (1, [[(40.6, 45.6), (42.2, 45.8), (43.4, 46.5), (44.1, 47.6)], [(44.4, 50.9), (44.4, 52.4)]], [(43.6, 49.2, 1.9, 1.35), (38.4, 51., 1.9, .75)])):
        for row in rows:
            k.hedge([(s * x, z) for x, z in row], 1.25, .72, bed_height)
        for x, z, h, R in domes:
            k.ball(s * x, z, h, R, bed_height(s * x, z), 'leaf_hedge', 'pinecore')
        bed = BEDS[s > 0]
        for i in range(30):
            x, z = r.uniform(min(p[0] for p in bed), max(p[0] for p in bed)), r.uniform(min(p[1] for p in bed), max(p[1] for p in bed))
            if all(within((x + u * .8, z + v * .8), bed) for u, v in ((-1, 0), (1, 0), (0, -1), (0, 1))) and abs(x) < 43 and z > 47:
                k.ball(x, z, r.uniform(.6, 1.0), r.uniform(.5, .85), bed_height(x, z))
    for s in (-1, 1):
        for i in range(17):
            x = s * (6.6 + i * 1.46)
            k.ball(x, 58.7, .8 if i % 4 else 2.2, .50 if i % 4 else .55, COURT)
    # Island planting: a dense bank behind the elephants, tufts between the rocks and beside the water.
    for i in range(120):
        a = math.radians(r.uniform(188, 352))
        d = 7.7 * math.sqrt(r.uniform(.12, 1))
        h = .40 + 1.05 * max(0, -math.sin(a) - .12) * max(0, 1 - abs(d - 4.4) / 3.6)
        size = r.uniform(.40, .85) if d > 6.3 else r.uniform(.5, 1.05) if i % 6 else 1.3
        k.ball(ISLAND[0] + d * math.cos(a), ISLAND[1] + d * math.sin(a), size * r.uniform(1.0, 1.35), size * r.uniform(.72, .95), h, ('leaf_hedge', 'leaf_broad', 'leaf_hedge', 'leaf_pine')[i % 4], 'pinecore' if i % 4 == 3 else 'leafcore')
    for deg, d in ((18, 7.5), (160, 7.4), (176, 7.3), (4, 7.4), (202, 6.0), (338, 6.2), (32, 7.6), (148, 7.6)):
        a = math.radians(deg)
        k.ball(ISLAND[0] + d * math.cos(a), ISLAND[1] + d * math.sin(a), 1.1, .66, .3, 'leaf_broad')
    return k
