"""Paint on the roads and the cars parked along them, read from the aerial view of 2025.
Every road was straightened along its centre line first, so places are given as metres travelled and metres to the right.
Colours and types of the cars are read as far as the picture allows; what stands under trees is left out."""
import bisect
import math

import layout
from kit import Kit, frame
from terrain import ground

STEP = .25
WHITE, SILVER, GREY, BLACK, NAVY, CREAM = (.58, .58, .57), (.46, .47, .48), (.15, .155, .165), (.022, .022, .025), (.035, .055, .12), (.62, .57, .46)
TONE = dict(w=WHITE, s=SILVER, g=GREY, k=BLACK, n=NAVY, c=CREAM)


class Road:
    """Centre line with its corners rounded over three metres, as in the straightened view."""

    def __init__(self, line):
        q, rest = [], 0.
        for (a, b, _), (c, d, _) in zip(line, line[1:]):
            l = math.dist((a, b), (c, d))
            t = rest
            while t < l:
                q.append((a + (c - a) * t / l, b + (d - b) * t / l))
                t += STEP
            rest = t - l
        m = 12
        w = [q[0]] * m + q + [q[-1]] * m
        self.p = [(sum(v[0] for v in w[i:i + 2 * m + 1]) / (2 * m + 1), sum(v[1] for v in w[i:i + 2 * m + 1]) / (2 * m + 1)) for i in range(len(q))]

    def way(self, s):
        i = min(max(s / STEP, 0), len(self.p) - 1.001)
        a, b = self.p[max(0, int(i) - 4)], self.p[min(len(self.p) - 1, int(i) + 5)]
        l = math.dist(a, b)
        return (b[0] - a[0]) / l, (b[1] - a[1]) / l

    def __call__(self, s, o=0.):
        i = min(max(s / STEP, 0), len(self.p) - 1.001)
        j, f = int(i), i - int(i)
        (a, b), (c, d) = self.p[j], self.p[j + 1]
        u = self.way(s)
        over = s - i * STEP                           # straight on beyond either end
        return a + (c - a) * f + u[0] * over - u[1] * o, b + (d - b) * f + u[1] * over + u[0] * o


ROADS = {n: Road(getattr(layout, n)) for n in ('NORTH', 'HILL', 'UPPER', 'BACK', 'WEST', 'SOUTH', 'CROSS', 'AVENUE', 'GATE', 'RIDGE')}
# Open sides of the two rows of bays below Sangnokwon, the outer edge of the red margin and the lane beside Myeongjingwan.
ROADS.update({n: Road([(x, z, 0) for x, z in line]) for n, line in dict(
    BAYS_W=[(-49.2, 100.9), (-49.1, 105.6), (-47.8, 111), (-45.4, 115.8), (-43.5, 123), (-42.9, 126), (-42.9, 147)], BAYS_E=[(-41.9, 93.4), (-41.3, 100), (-39.4, 117)],
    MARGIN=[(-46.72, 45.8), (-47.2, 47.4), (-47.2, 84.4), (-46.6, 86.2), (-44.8, 87), (-36.8, 87)], HALL=[(49.1, 54), (49., 84), (48.6, 97), (48.4, 108)]).items()})


class Painter:
    def __init__(self):
        self.k, self.g = Kit(), ground()
        self.road = {s['name'] for s in self.g.shapes if s['mat'] == 'asphalt'}      # nothing else is painted

    def y(self, x, z):
        return self.g.y(x, z, None)

    def patch(self, mat, a, b, c, d, lift=.018, step=.8, rise=0.):
        """Four corners in order around the patch. The paint follows the surface under it."""
        n = max(1, math.ceil(max(math.dist(a, b), math.dist(d, c)) / step))
        m = max(1, math.ceil(max(math.dist(a, d), math.dist(b, c)) / step))
        if rise:
            m = max(m, 5)

        def P(i, j):
            u, v = i / n, j / m
            x = (a[0] * (1 - u) + b[0] * u) * (1 - v) + (d[0] * (1 - u) + c[0] * u) * v
            z = (a[1] * (1 - u) + b[1] * u) * (1 - v) + (d[1] * (1 - u) + c[1] * u) * v
            spot = self.g.at(x, z)
            return None if spot is None or spot[1] not in self.road else (x, spot[0] + lift + rise * math.sin(math.pi * v), z)
        grid = [[P(i, j) for j in range(m + 1)] for i in range(n + 1)]
        for i in range(n):
            for j in range(m):
                q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
                if None in q or max(p[1] for p in q) - min(p[1] for p in q) > .22 * step + .06:
                    continue
                turn = (q[1][0] - q[0][0]) * (q[2][2] - q[0][2]) - (q[2][0] - q[0][0]) * (q[1][2] - q[0][2])
                self.k.quad(mat, *(q if turn < 0 else q[::-1]))

    def line(self, road, pts, mat='chalk', width=.13, dash=None):
        """Line through (s, o) points. dash holds the painted and the empty length."""
        r = ROADS[road]
        ss = [p[0] for p in pts]

        def o(s):
            i = min(max(bisect.bisect_right(ss, s) - 1, 0), len(pts) - 2)
            (a, b), (c, d) = pts[i], pts[i + 1]
            return b + (d - b) * (s - a) / (c - a)
        s, end = ss[0], ss[-1]
        while s < end - .05:
            e = min(end, s + (dash[0] if dash else 1.5))
            self.patch(mat, r(s, o(s) - width / 2), r(e, o(e) - width / 2), r(e, o(e) + width / 2), r(s, o(s) + width / 2))
            s = e + (dash[1] if dash else 0)

    def cross(self, road, s0, s1, o0, o1, mat='chalk'):
        """Bar across the road, such as a stop line. The ends may lie at different distances."""
        r = ROADS[road]
        self.patch(mat, r(s0, o0), r(s1, o1), r(s1 + .3, o1), r(s0 + .3, o0))

    def zebra(self, a, b, width, bar=.45, gap=.45, mat='chalk'):
        """Crossing whose middle line people walk along from a to b."""
        l = math.dist(a, b)
        u = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        n = (-u[1] * width / 2, u[0] * width / 2)
        m = round((l + gap) / (bar + gap))
        for i in range(m):
            t = (l - m * (bar + gap) + gap) / 2 + i * (bar + gap)
            p, q = (a[0] + u[0] * t, a[1] + u[1] * t), (a[0] + u[0] * (t + bar), a[1] + u[1] * (t + bar))
            self.patch(mat, (p[0] - n[0], p[1] - n[1]), (q[0] - n[0], q[1] - n[1]), (q[0] + n[0], q[1] + n[1]), (p[0] + n[0], p[1] + n[1]))

    def hump(self, road, s0, s1, o0, o1):
        """Low speed hump, yellow and white bars along the road."""
        r = ROADS[road]
        n = max(3, round((o1 - o0) / .5))
        for i in range(n):
            a, b = o0 + (o1 - o0) * i / n, o0 + (o1 - o0) * (i + 1) / n
            self.patch('chalk' if i % 2 else 'yellow', r(s0, a), r(s0, b), r(s1, b), r(s1, a), rise=.07)

    def arrow(self, road, s, o, back=False):
        """Straight arrow that points along the direction of travel."""
        r = ROADS[road]
        q = (lambda u, v: r(s - v, o - u)) if back else (lambda u, v: r(s + v, o + u))
        self.patch('chalk', q(-.08, -1.7), q(.08, -1.7), q(.08, .5), q(-.08, .5))
        self.patch('chalk', q(-.36, .4), q(.36, .4), q(.02, 1.8), q(-.02, 1.8))

    def car(self, kind, x, z, bearing, tone, level=None):
        """bearing is where the nose points, in radians from +z towards +x. level is set on the plaza, which is flat."""
        h = self.y(x, z) if level is None else level
        if h is None:
            return
        f = (math.sin(bearing), math.cos(bearing))
        ends = [self.g.y(x + f[0] * d, z + f[1] * d, h) for d in (-1.3, 1.3)]
        self.k.put(kind, x, sum(ends) / 2 + .005, z, bearing, 1., tone)
        l, w = dict(sedan=(2.42, .98), suv=(2.45, 1.0), van=(2.65, 1.06), hatch=(1.85, .86))[kind]
        off = [n for a, b in ((-l, -w), (l, -w), (l, w), (-l, w)) for n in [self.g.at(x + f[0] * a * .9 - f[1] * b * .8, z + f[1] * a * .9 + f[0] * b * .8)] if n is None or n[1] not in self.road]
        if off and level is None:
            print('NOTE car', round(x, 1), round(z, 1), 'stands on', {n and n[1] for n in off})
        self.k.walk.wall([(x + f[0] * a - f[1] * b, z + f[1] * a + f[0] * b) for a, b in ((-l, -w), (l, -w), (l, w), (-l, w))], h + 1.45)

    def bays(self, road, s0, n, pitch, o0, o1, cars='', slant=0., lines=True, kinds='', nose=True, open_=True):
        """Row of bays along the road from s0. o0 is the open side, o1 the kerb. cars holds one letter per bay."""
        r = ROADS[road]
        for i in range(n + 1):
            if lines:
                s = s0 + i * pitch
                a, b = r(s, o0), r(s + slant, o1)
                l = math.dist(a, b)
                v = (-(b[1] - a[1]) / l * .05, (b[0] - a[0]) / l * .05)
                self.patch('chalk', (a[0] - v[0], a[1] - v[1]), (b[0] - v[0], b[1] - v[1]), (b[0] + v[0], b[1] + v[1]), (a[0] + v[0], a[1] + v[1]))
        if lines and open_:
            self.line(road, [(s0, o0), (s0 + n * pitch, o0)], width=.10)
        for i, c in enumerate(cars):
            if c in TONE:
                a, b = r(s0 + (i + .5) * pitch, o0), r(s0 + (i + .5) * pitch + slant, o1)
                l = math.dist(a, b)
                t = min(.5, 2.75 / l) if l > 5.6 else .5
                at = math.atan2(b[0] - a[0], b[1] - a[1]) + (0 if nose else math.pi)
                self.car(dict(s='sedan', u='suv', v='van', h='hatch').get(kinds[i:i + 1], ('sedan', 'suv', 'sedan', 'suv', 'hatch', 'van')[(i * 7 + n) % 6]), a[0] + (b[0] - a[0]) * (1 - t), a[1] + (b[1] - a[1]) * (1 - t), at, TONE[c])

    def along(self, road, s, o, kind, tone, back=False):
        """Car parked parallel to the kerb."""
        r = ROADS[road]
        u = r.way(s)
        self.car(kind, *r(s, o), math.atan2(u[0], u[1]) + (math.pi if back else 0), TONE[tone])


def south(p):
    """From the law building down to the main gate."""
    p.zebra((51.3, 46.8), (58.6, 46.8), 4.4)
    p.cross('SOUTH', 12, 12, -2.4, 3.6)
    p.line('SOUTH', [(9.5, -2.4), (40, -2.2), (68, -2.6), (76, -3.4)])
    p.line('SOUTH', [(8.5, 4.), (40, 4.), (55, 4.3), (63, 5.2), (71, 6.7), (75.5, 7.6)])
    p.line('SOUTH', [(13, .8), (40, 1.), (55, 1.2), (66, 2.2), (72, 2.9)], 'yellow')
    p.hump('SOUTH', 36, 38.8, -2.2, 3.9)
    p.cross('SOUTH', 72.6, 71.2, 2.9, 6.8)
    p.zebra((71.2, 118.8), (81.2, 111.8), 4.8)
    p.cross('SOUTH', 85.2, 86.4, -2.1, 2.1)
    p.line('SOUTH', [(83.6, -2.1), (110, -2.1), (112, -3.), (113, -4.4)])
    p.line('SOUTH', [(86.6, 2.2), (98, 1.9), (110, 1.6)], 'yellow')
    p.line('SOUTH', [(80.5, 7.4), (90, 6.), (110, 5.2), (120, 4.5), (140, 3.7), (164.6, 3.1)])
    p.cross('SOUTH', 110.2, 110.2, 1.7, 5.)
    p.line('SOUTH', [(111, 1.4), (113, .3), (115, -1.8), (117, -4.6)], dash=(.6, .6))
    p.line('SOUTH', [(118.2, -4.4), (120, -1.8), (122.4, .2), (125, 1.)], dash=(.6, .6))
    p.zebra((109, 109.3), (119.6, 109.3), 2.8)
    p.cross('SOUTH', 124.7, 124.7, -2.8, .6)
    p.line('SOUTH', [(121.6, -5.2), (123, -3.6), (125, -2.9), (140, -3.6), (163, -4.1), (170, -5.2)])
    p.line('SOUTH', [(125, .4), (140, -.4), (165.6, -.5)], 'yellow')
    for i in range(7):
        s = 124.6 + i * 5.9
        p.cross('SOUTH', s, s, 4.3 - (s - 124) * .03, 5.8 - (s - 124) * .03)
    for i in range(6):                                 # hatched ground beside the waiting car
        s = 113 + i * .9
        r = ROADS['SOUTH']
        p.patch('yellow', r(s, 5.3), r(s + .16, 5.3), r(s + .96, 6.5), r(s + .8, 6.5))
    p.along('SOUTH', 107.4, 4.1, 'suv', 'n')
    p.hump('SOUTH', 156.4, 158, -5.2, 2.9)
    p.cross('SOUTH', 165.4, 165.4, -.4, 3.1)
    p.zebra((173.5, 111.2), (173.5, 121.2), 1.8)
    p.zebra((175.7, 111.2), (175.7, 121.2), 1.8)
    p.cross('SOUTH', 181.6, 181.6, -3.6, -1.3)
    p.line('SOUTH', [(182, -1.2), (196, -1.2)], 'yellow')
    p.line('SOUTH', [(197, -1.1), (208, -1.1)], 'yellow', dash=(.8, .8))
    p.line('SOUTH', [(208.6, -1.1), (240, -1.5), (270, -2.2)], 'yellow')
    p.line('SOUTH', [(180.6, -5.4), (199, -5.6)])
    p.hump('SOUTH', 187, 190, -1., 4.5)
    p.cross('SOUTH', 197, 197, -.9, 4.2)
    p.zebra((197.2, 111.2), (205.4, 111.2), 1.8)
    p.cross('SOUTH', 208.2, 208.2, -6.6, -1.2)
    p.arrow('SOUTH', 212.4, -3.8, True)
    p.hump('SOUTH', 214.6, 217.4, -2.6, 3.9)
    p.hump('SOUTH', 274.4, 278.4, .3, 3.6)
    p.line('SOUTH', [(291, -.4), (306, .3), (311, .9)], 'yellow')
    p.line('SOUTH', [(291, 2.6), (309, 3.4)], dash=(2.4, 3.6))
    p.line('SOUTH', [(286, 6.1), (300, 6.5), (311, 6.7)])
    p.arrow('SOUTH', 298, -2.8, True)
    p.cross('SOUTH', 310.4, 311, .9, 6.5)
    p.zebra((315.6, 90.8), (311.2, 98.6), 4.2)
    p.hump('SOUTH', 319.4, 321.8, -2.6, .2)
    p.cross('SOUTH', 327, 327.4, -3.6, 1.8)


def avenue(p):
    p.zebra((190.7, 77), (197.1, 77), 4.2)
    p.cross('AVENUE', 9.8, 9.8, -2.5, -.2)
    for a, b in ((11, 44), (56, 110)):
        p.line('AVENUE', [(a, 0), (b, 0)], 'fadedwhite', .10, (1.6, 1.8))
    p.hump('AVENUE', 24, 27.4, -2.4, 2.4)
    p.hump('AVENUE', 78, 81.4, -2.4, 2.4)
    p.cross('AVENUE', 43.6, 43.6, .1, 2.4)
    p.cross('AVENUE', 58.2, 58.2, -2.4, -.1)
    p.cross('AVENUE', 108.7, 108.7, .1, 2.4)
    p.arrow('AVENUE', 40.4, 1.3)
    p.arrow('AVENUE', 67, -1.2, True)
    p.arrow('AVENUE', 104, 1.3)
    p.zebra((191.6, 33.2), (197.2, 33.2), 4.)
    p.zebra((194.2, 29.), (199.6, 29.), 3.8)
    p.zebra((192.4, -32.4), (201.2, -32.4), 3.6)
    p.along('AVENUE', 57.4, 1.6, 'suv', 'k')


def gate(p):
    p.zebra((192.6, -44.3), (212.4, -42.4), 3.6)
    p.cross('GATE', 6.2, 6.2, -5.8, .1)
    p.line('GATE', [(3.5, .6), (40, .3), (60, .7), (100, .4), (107, 1.)], 'yellow')
    p.line('GATE', [(18, 6.8), (22, 7.2), (40, 6.2), (60, 5.4), (75, 4.6), (100, 4.1), (105.6, 4.4), (107.6, 5.6), (108.6, 8.6)])
    p.line('GATE', [(73, -3.3), (90, -3.5), (108, -4.)])
    p.hump('GATE', 21, 24.4, .9, 6.7)
    p.hump('GATE', 35.4, 37.6, -3.3, .1)
    p.bays('GATE', 4.8, 5, 2.9, -3.7, -8.8, 'xw.wk', -1.5, kinds='.sus')
    p.bays('GATE', 17.2, 5, 2.7, -2.9, -6.6, '', 1.6)
    p.bays('GATE', 31.4, 4, 5.4, -2.6, -4.6, '')
    p.bays('GATE', 3.4, 5, 2.9, 4.6, 9.2, 'w.kg.', 1.6, kinds='s.us')
    p.bays('GATE', 73.8, 6, 2.68, -3.7, -8.6, 'wwkggg', 0, False, 'vssusu')
    k, g = p.k, p.g
    # Tubs across the gate, two staggered rows with a way through.
    for row, (s, o0, m) in enumerate(((113.8, -3.4, 9), (115.4, -2.7, 8))):
        for i in range(m):
            if i == 4:
                continue
            x, z = ROADS['GATE'](s, o0 + i * 1.55)
            u = ROADS['GATE'].way(110)
            k.put('planter', x, g.y(x, z, -34.) - .01, z, math.atan2(u[0], u[1]), 1., (1., 1., 1.))
            k.walk.post(x, z, .62, g.y(x, z, -34.) + .8)


def cross_road(p):
    p.cross('CROSS', 6.4, 6.4, -5.2, 1.2)
    p.arrow('CROSS', 10, -3.6, True)
    p.arrow('CROSS', 10, -.6, True)
    p.line('CROSS', [(3.4, 3.), (10, 3.5), (20, 4.4), (38, 3.8)], 'yellow')
    p.line('CROSS', [(7, 1.4), (15, 1.), (22, .5), (34, .2)])
    for i in range(5):                                 # ladder crossing below the temple stairs
        x = 105.4 + i * 1.32
        p.patch('chalk', (x, 90.8 - i * .1), (x + .5, 90.8 - i * .1), (x + .5, 95.4 - i * .1), (x, 95.4 - i * .1))
    p.bays('CROSS', 39.9, 1, 2.9, .7, -3.9)
    r = ROADS['CROSS']
    p.patch('playgreen', r(40., .6), r(42.7, .6), r(42.7, -3.8), r(40., -3.8), .012)
    p.bays('CROSS', 42.8, 13, 2.46, .7, -3.9, '.wkn..gs.s.gg', kinds='.ssu..us.s.hs')
    p.hump('CROSS', 88, 90, -3.2, 2.8)


def north(p):
    p.zebra((-40, -46.8), (-33.4, -46.8), 3.)
    p.line('NORTH', [(8, -3.5), (14, -3.2), (22, -4.), (30, -5.2), (38, -5.8), (48, -4.6), (56, -3.8), (66, -4.), (76, -4.2), (80, -5.6)])
    p.hump('NORTH', 20.2, 21.4, -3.4, 2.4)
    p.hump('NORTH', 82.6, 83.8, -4.2, 2.6)
    p.zebra((-93.4, -76.6), (-87.2, -67.6), 3.2)
    p.bays('HILL', 18, 7, 3.05, -2.9, -6., 'kwg.w..', 3.2, kinds='suv.s')
    p.hump('HILL', 33.6, 34.8, -2.2, 2.4)
    p.zebra((-149., -104.6), (-155.6, -96.7), 3.)
    p.hump('HILL', 85, 86.2, -2.6, 1.4)
    for s, o, kind, tone in ((49.4, -2.9, 'van', 'k'), (61.8, -2.4, 'sedan', 'w'), (67.6, -2.3, 'suv', 'w'), (85.2, -1.9, 'van', 'g')):
        p.along('HILL', s, o, kind, tone)
    for s, o, kind, tone in ((98.4, 4.4, 'suv', 'k'), (101.2, 4.9, 'sedan', 'w'), (104., 5.5, 'sedan', 'g'), (106.8, 6., 'suv', 'k')):
        x, z = ROADS['HILL'](s, o)
        u = ROADS['HILL'].way(s)
        p.car(kind, x, z, math.atan2(-u[1], u[0]) + .25, TONE[tone])


def upper(p):
    p.bays('UPPER', 69.6, 8, 2.44, -3.1, -7.8, '.kg.kwwk', kinds='.su.ussu')
    p.bays('UPPER', 90.6, 7, 2.42, -3.1, -7.8, '.gk.n.w', kinds='.us.s.v')
    p.bays('UPPER', 118.2, 7, 2.44, -3.1, -7.6, '..xgkww', kinds='...suus')
    p.bays('UPPER', 10, 2, 5., -2.2, -4.2, '')
    p.bays('UPPER', 114, 3, 5., 1.2, 3.2, '')
    p.along('UPPER', 121.4, 2.2, 'suv', 'w')
    p.along('UPPER', 77, 2.7, 'sedan', 'w')
    p.along('UPPER', 83.4, 2.5, 'van', 's')
    p.along('UPPER', 37.8, -1.9, 'suv', 'w')
    r = ROADS['UPPER']
    p.patch('redway', r(26, -.4), r(28, -.4), r(28, 2.8), r(26, 2.8))


def back(p):
    p.zebra((-98.7, -39.2), (-86.6, -39.2), 3.6)
    p.zebra((-100.2, 14.9), (-92.8, 14.9), 3.6)
    p.bays('BACK', 28, 19, 2.5, -2.7, -7.4, 'x.gkgkgsgkww..w.g..', kinds='...ususushsuv..s')
    p.line('BACK', [(29, .9), (76, .9)], 'fadedwhite', .10, (1.5, 2.6))
    for s, o, kind, tone in ((39.6, 2.6, 'suv', 'w'), (49., 3.8, 'sedan', 'k'), (56.2, 3.6, 'van', 'w')):
        p.along('BACK', s, o, kind, tone)


def west(p):
    p.bays('BAYS_E', 0, 10, 2.38, 0, -4.7, 'kkwg.wwkgw', kinds='ususususvs')
    p.bays('BAYS_W', 0, 2, 2.2, 0, 4.7, 'kw', kinds='us')
    p.bays('BAYS_W', 9.9, 15, 2.46, 0, 4.7, 'wwkkwn.wwk..k.s', kinds='sshsususs..u..v')
    for z0, z1, x0, x1 in ((90.3, 93.3, -41.9, -37.2), (98.3, 100.8, -53., -49.2)):      # bays for disabled visitors
        for a, b in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
            l = math.dist(a, b)
            v = (-(b[1] - a[1]) / l * .05, (b[0] - a[0]) / l * .05)
            p.patch('chalk', (a[0] - v[0], a[1] - v[1]), (b[0] - v[0], b[1] - v[1]), (b[0] + v[0], b[1] + v[1]), (a[0] + v[0], a[1] + v[1]))
        m, n, h = (x0 + x1) / 2, (z0 + z1) / 2, p.y((x0 + x1) / 2, (z0 + z1) / 2)
        p.k.sign('♿', (m, h + .03, n), 90, 1.3, 1.5, '#e9ebea', lie=True)
    for i in range(4):                                 # kept free in front of the stairs down to the woods
        p.patch('chalk', (-53.2 + i * 1.1, 105.9), (-53. + i * 1.1, 105.9), (-52.3 + i * 1.1, 107.9), (-52.5 + i * 1.1, 107.9))
    p.line('WEST', [(26.4, 1.), (61, 1.), (69.6, .9), (77.4, .6)])
    p.line('MARGIN', [(0, 0), (52.6, 0)], 'yellow')
    r = ROADS['WEST']
    for a, b, c, d in ((18, 21, -1.5, -1.38), (18, 21, 3.3, 3.42), (18, 18.12, -1.5, 3.4), (20.9, 21, -1.5, 3.4), (19.45, 19.55, -1.2, 3.1)):
        p.patch('playgreen', r(a, c), r(b, c), r(b, d), r(a, d))


def hall(p):
    """Lane on the lower floor of Myeongjingwan: an edge line along the bank and the cars left there."""
    p.line('HALL', [(0, 0), (54, 0)])
    for x, z, turn, kind, c in ((48., 74.6, math.pi, 'hatch', 'w'), (46.7, 81.2, math.pi, 'sedan', 'k'), (42.9, 105.6, math.pi, 'suv', 'w'), (45.3, 105.4, math.pi, 'sedan', 'w')):
        p.car(kind, x, z, turn, TONE[c])
    for i in range(7):                                 # bays behind the hall, on the level of its terrace
        p.patch('chalk', (27.6 + i * 2.42, 86.2), (27.7 + i * 2.42, 86.2), (27.7 + i * 2.42, 90.5), (27.6 + i * 2.42, 90.5))
    p.patch('chalk', (27.6, 90.4), (42.2, 90.4), (42.2, 90.5), (27.6, 90.5))
    for x, kind, c in ((28.9, 'sedan', 's'), (31.3, 'suv', 'k'), (33.7, 'sedan', 'k'), (36.1, 'suv', 'w'), (40.9, 'van', 'w')):
        p.car(kind, x, 88.3, math.pi, TONE[c])


def plaza(p):
    """Bays on both sides of the plaza and the kerb in front of Dahyang Hall. plaza.py paints the lines."""
    kinds = ('sedan', 'suv', 'sedan', 'suv', 'hatch', 'sedan', 'van')
    for i, c in enumerate('kwwwwwww'):
        p.car(kinds[i % 7], 37., -23.74 + i * 2.32, -math.pi / 2, TONE[c], 0.)
    for i, c in enumerate('gwkkgwsgkww'):
        p.car(kinds[(i * 3 + 1) % 7], 37., 1.78 + i * 2.32, -math.pi / 2, TONE[c], 0.)
    for i, c in enumerate('sgkkwskkw.k'):
        if c in TONE:
            p.car(kinds[(i * 2) % 7], -41.9, -33.29 + i * 2.72, math.atan2(-4.9, 2.2), TONE[c], 0.)
    for x, kind, c in ((-9.7, 'suv', 'w'), (-3.5, 'van', 'w'), (2.5, 'sedan', 's'), (17., 'suv', 'w'), (23., 'sedan', 'g')):
        p.car(kind, x, -42.1, math.pi / 2, TONE[c], 0.)
    p.car('sedan', 7.7, -42.1, math.pi / 2, (.36, .035, .03), 0.)
    p.car('van', 45.4, -19.4, 0., TONE['w'], 0.)


def ridge(p):
    p.zebra((185.6, -43.2), (185.6, -39.2), 2.2)
    p.bays('RIDGE', 29.4, 8, 2.5, 1., 5.7, '.wkk.kww', kinds='.susuuvs')
    p.along('RIDGE', 26.4, 1.2, 'sedan', 's')
    for i in range(6):                                 # yard behind the business building
        z = 52. + i * 2.5
        p.patch('chalk', (252., z), (257.2, z), (257.2, z + .1), (252., z + .1))
        if i < 5 and 'w.gk.'[i] in TONE:
            p.car(('sedan', '', 'suv', 'van')[i], 254.7, z + 1.3, math.pi / 2, TONE['w.gk.'[i]])
    p.car('sedan', 145.2, 209.9, 1.5, WHITE)
    p.car('hatch', -165.5, -66.7, 2.776, CREAM)       # beside the hedges of Wonheunggwan
    p.car('suv', -168.2, -67.7, 2.776, SILVER)


def street(p):
    """Lamps beside the carriageway, benches on the lawns, posts where cars must not pass. Spacing is a guess."""
    k, g = p.k, p.g

    def stand(kind, x, z, bearing, r):
        spot = g.at(x, z)
        if spot:
            k.put(kind, x, spot[0] - .01, z, bearing, 1., (1., 1., 1.))
            k.walk.post(x, z, r, spot[0] + 3)
    for road, kind, o, rows in (('SOUTH', 'globes', -3.0, (16, 32, 47.6, 63)), ('AVENUE', 'globes', -3.1, (14, 34, 64, 86, 104)), ('AVENUE', 'globes', 3.1, (24.6, 44.8, 74, 96)),
                                ('SOUTH', 'mast', -3.4, (92, 134, 158)), ('SOUTH', 'mast', -5.6, (188, 220)), ('GATE', 'mast', -4.6, (34, 56, 94)), ('NORTH', 'mast', 5.4, (14, 36, 58, 78)),
                                ('HILL', 'mast', 4.4, (10, 34, 60, 82)), ('UPPER', 'mast', 3.8, (46, 70, 98, 130)), ('BACK', 'mast', 5., (34, 58)), ('WEST', 'mast', -5.4, (70, 104)), ('CROSS', 'mast', 4.2, (24, 52, 80))):
        for s in rows:
            for i in range(24):                        # step back until the post stands beside the carriageway
                x, z = ROADS[road](s, o + math.copysign(.25 * i, o))
                spot = g.at(x, z)
                if spot and spot[1] not in p.road:
                    x, z = ROADS[road](s, o + math.copysign(.25 * i + .3, o))
                    break
            u = ROADS[road].way(s)
            stand(kind, x, z, math.atan2(-u[1], u[0]) + (math.pi if o > 0 else 0) if kind == 'mast' else math.atan2(-u[1], u[0]), .2)
    for x, z, b in ((206.1, -22, 90), (206.3, 1.4, 90), (206.3, 12, 90), (186.6, -10.4, 90), (186.6, -16, 90), (180, 7, 180), (184.6, 31.4, 20), (208, 53.6, 200), (174, 66, 180), (179, 66, 180), (120.4, 38.4, 250)):
        a = math.radians(b)
        stand('bench', x, z, a, .7)
    for kind, x0, z0, x1, z1, n in (('guard', 201.4, 27.4, 200.6, 34, 5), ('guard', 189.6, 28.4, 189., 34.4, 4), ('bollard', -113.6, -57.2, -108.6, -50.6, 5)):
        for i in range(n):
            t = i / (n - 1)
            stand(kind, x0 + (x1 - x0) * t, z0 + (z1 - z0) * t, 0, .1)


def build():
    p = Painter()
    for part in (south, avenue, gate, cross_road, north, upper, back, west, hall, plaza, ridge, street):
        part(p)
    return p.k
