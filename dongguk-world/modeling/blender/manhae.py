"""Manhae Square with its stage, the poem stone on the hill behind the main hall and the back gate.
The stage follows a photograph of 2026-12-26; the ground is plain concrete there, no longer the green court of the
school's older picture."""
import math
import random

import layout
from facade import glazing
from kit import Kit, frame
from outdoor import Way, bar_rail, emblem, railing
from terrain import ground

FIELD = -9.9


def stage(k):
    fr = frame(-111.6, -97.6, -13.2, -11)              # x runs north-west for someone facing the stage
    y, L = FIELD, 15.6
    k.bar('exposed', fr, -3.4, L + 3.4, y - 1, y + .95, -7.2, 0)
    for i in range(4):
        k.bar('exposed', fr, 1.2, L - 1.2, y - 1, y + .95 - i * .24, 0 if i == 0 else .2 + (i - 1) * .34, .2 + i * .34)
    k.wall('dark', frame(*[fr(0, 0, -5.4)[q] for q in (0, 2)], -13.2, -11), 0, L, y + .95, y + 5.6)
    for x in (0, L):
        k.quad('whitewall', fr(x, y + .95, 0), fr(x, y + .95, -5.4), fr(x, y + 5.8, -5.4), fr(x, y + 5.8, 0))
        for o in (-.55, .15) if x == 0 else (-.15, .55):   # twin fins above the roof
            k.bar('whitewall', fr, x + o - .2, x + o + .2, y + 5., y + 8.4, -3.2, -1.2, back=True)
    for a, b in ((-3.4, 0), (L, L + 3.4)):                 # side rooms
        k.bar('whitewall', fr, a, b, y + .95, y + 3.7, -5.4, -1.6)
        k.bar('dark', fr, (a + b) / 2 - .5, (a + b) / 2 + .5, y + .95, y + 3., -1.6, -1.57)
    k.bar('whitewall', fr, .6, L - .6, y + 6.3, y + 7.7, -2.6, -2.3, back=True)
    for x in (1., L - 1.):
        p, _, q = fr(x, 0, -.4)
        k.lathe('alu', p, q, [(.34, y + .9), (.34, y + 5.7)], 18)
        k.walk.post(p, q, .5)
    # Curved metal eave.
    n = 7
    prof = [(1.9 * math.cos(t) * .9 - .2, y + 5.95 - .62 * math.sin(t) + .3) for t in (i * math.pi / 2 / n for i in range(n + 1))]
    prof = [(-5.6, y + 6.25)] + [(1.55, y + 6.25)] + [(1.75 - .1 * i * i / 4, y + 6.1 - i * .12) for i in range(6)] + [(-5.6, y + 5.5)]
    for (d, h), (e, g) in zip(prof, prof[1:]):
        k.quad('metalpanel', fr(-1.8, h, d), fr(L + 1.8, h, d), fr(L + 1.8, g, e), fr(-1.8, g, e))
    for x in (-1.8, L + 1.8):
        k.poly('metalpanel', [fr(x, h, d) for d, h in prof])
    k.walk.wall([(a, c) for a, _, c in (fr(-3.4, 0, .95), fr(L + 3.4, 0, .95), fr(L + 3.4, 0, -7.2), fr(-3.4, 0, -7.2))], y + 1)


def surroundings(k):
    g = ground()
    # Solid panels between steel posts along the road side, mesh above them.
    line = [(-148.3, -129.4), (-141, -118), (-130.6, -102.6), (-126.6, -99.2)], [(-108.4, -85.6), (-105, -83.4), (-101, -81.4)]
    for part in line:
        for a, b in zip(part, part[1:]):
            l = math.dist(a, b)
            fr = frame(a[0], a[1], b[0] - a[0], b[1] - a[1])
            k.bar('panel_grey', fr, 0, l, FIELD - .6, FIELD + 2.1, -.05, .05, back=True)
            for i in range(int(l / 2.4) + 1):
                k.bar('steel', fr, i * 2.4 - .05, i * 2.4 + .05, FIELD - .4, FIELD + 4.2, -.08, .08)
            for y in (2.8, 3.5, 4.15):
                k.bar('steel', fr, 0, l, FIELD + y, FIELD + y + .04, -.03, .03)
            k.walk.wall([(a[0] - .1, a[1] - .1), (b[0] - .1, b[1] - .1), (b[0] + .1, b[1] + .1), (a[0] + .1, a[1] + .1)], FIELD + 4)
    # Faint markings that survive on the concrete.
    def ring(c, r, w, a0=0, a1=360, mat='fadedwhite'):
        n = max(8, round((a1 - a0) / 9))
        for i in range(n):
            t, u = math.radians(a0 + (a1 - a0) * i / n), math.radians(a0 + (a1 - a0) * (i + 1) / n)
            k.quad(mat, *((c[0] + q * math.cos(v), FIELD + .012, c[1] + q * math.sin(v)) for q, v in ((r, t), (r + w, t), (r + w, u), (r, u))))
    fr = frame(-104, -94, -.77, -.64)
    for a, b, d, e in ((2, 34, 3, 3.1), (2, 34, 22, 22.1), (2, 2.1, 3, 22), (34, 34.1, 3, 22), (18, 18.1, 3, 22), (6, 12, 10.6, 10.7), (6, 12, 14.4, 14.5), (24, 30, 10.6, 10.7), (24, 30, 14.4, 14.5)):
        k.quad('fadedwhite', fr(a, FIELD + .012, d), fr(b, FIELD + .012, d), fr(b, FIELD + .012, e), fr(a, FIELD + .012, e))
    x, _, z = fr(18, 0, 12.5)
    ring((x, z), 1.8, .09)
    # Movable basketball stands beside the stage.
    for x, z, turn in ((-131.4, -110.6, .8), (-134.4, -114.8, .8), (-137.2, -119, .9), (-139.8, -123.2, .9), (-104.2, -88.4, .7), (-99.4, -84.8, .6)):
        hoop(k, x, z, FIELD, math.pi - turn)
    for x, z in ((-129.6, -100.4), (-102.4, -80.6), (-149.2, -131.4), (-80.6, -128), (-116, -152.6)):
        mast(k, x, z, g.y(x, z, FIELD), 15)


def hoop(k, x, z, y, turn):
    c, s = math.cos(turn), math.sin(turn)
    P = lambda a, h, d: (x + a * c + d * s, y + h, z - a * s + d * c)
    for a in (-.75, .75):
        k.tube('alu', [P(a, .1, -1.1), P(a * .5, 2.7, 0)], .05, 5)
        k.tube('alu', [P(a, .1, .5), P(a * .5, 2.7, 0)], .05, 5)
        k.tube('alu', [P(a, .1, -1.1), P(a, .1, .6)], .05, 5)
    k.tube('alu', [P(0, 2.7, 0), P(0, 3.4, .9)], .06, 5)
    k.quad('glass_lit', P(-.9, 2.9, 1.), P(.9, 2.9, 1.), P(.9, 3.95, 1.), P(-.9, 3.95, 1.))
    for a, b in (((-.9, 2.9), (.9, 2.9)), ((.9, 2.9), (.9, 3.95)), ((.9, 3.95), (-.9, 3.95)), ((-.9, 3.95), (-.9, 2.9))):
        k.tube('panel_white', [P(a[0], a[1], 1.01), P(b[0], b[1], 1.01)], .035, 4, cap=False)
    ring = [P(.23 * math.cos(t), 3.05, 1.3 + .23 * math.sin(t)) for t in (i * math.tau / 10 for i in range(11))]
    k.tube('louvre', ring, .014, 4, cap=False)
    k.walk.post(x, z, .95, y + 2)


def mast(k, x, z, y, h):
    k.lathe('alu', x, z, [(.2, y - .5), (.11, y + h)], 8)
    for r in range(2):
        yy = y + h - .2 - r * .8
        k.box('steel', x - 1.7, x + 1.7, yy, yy + .07, z - .04, z + .04)
        for i in range(5):
            a = x - 1.5 + i * .75
            k.box('steel', a - .2, a + .2, yy + .08, yy + .5, z - .12, z + .14)
            k.quad('lamp', (a - .17, yy + .11, z + .15), (a + .17, yy + .11, z + .15), (a + .17, yy + .46, z + .15), (a - .17, yy + .46, z + .15))
    k.walk.post(x, z, .3, y + h)


def boulder(k, x, z, y, w, d, h, seed, mat='poemstone', turn=0., slim=1.):
    """Upright natural stone: an uneven shaft that narrows and leans a little."""
    r = random.Random(seed)
    n, m = 12, 9
    wob = [[r.uniform(-1, 1) for _ in range(n)] for _ in range(m + 1)]
    c, s = math.cos(turn), math.sin(turn)

    def P(i, j):
        t = i / m
        a = j % n * math.tau / n
        q = (1 - .30 * t**2.2 * slim) * (1 + .10 * math.sin(3.1 * t + seed)) * (.55 if i == m else 1)
        e = 1 + .07 * (wob[i][j % n] + wob[max(0, i - 1)][j % n])
        u, v = w / 2 * q * e * math.copysign(abs(math.cos(a))**.75, math.cos(a)), d / 2 * q * e * math.copysign(abs(math.sin(a))**.75, math.sin(a))
        u += .06 * w * math.sin(2.6 * t + seed)
        return x + u * c + v * s, y + h * t, z - u * s + v * c
    for i in range(m):
        for j in range(n):
            k.quad(mat, P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1))
    k.poly(mat, [P(m, j) for j in range(n)][::-1])


def poem(k):
    """Poem stone of Han Yong-un among pines, granite benches on both sides."""
    g = ground()
    ax, az = -47., -54.
    bx, bz = -59.5, -71.5
    l = math.dist((ax, az), (bx, bz))
    u = ((bx - ax) / l, (bz - az) / l)
    n = (-u[1], u[0])
    at = lambda s, o: (ax + u[0] * s + n[0] * o, az + u[1] * s + n[1] * o)
    x, z = at(l - 3.6, 0)
    y = g.y(x, z, -1.4)
    turn = math.atan2(-u[0], -u[1])
    k.lathe('granite', x, z, [(1.6, y - .3), (1.6, y + .16), (0, y + .16)], 26)
    k.walk.floor([(x + 1.6 * math.cos(i * math.tau / 14), z + 1.6 * math.sin(i * math.tau / 14)) for i in range(14)], y + .16)
    boulder(k, x, z, y + .14, 1.5, .8, 3.6, 7, 'poemstone', turn)
    k.walk.post(x, z, 1.05)
    fx, fz = x - u[0] * .5, z - u[1] * .5
    k.sign('萬|海|韓|龍|雲|詩|碑', (fx, y + 2.0, fz), math.degrees(turn), .5, 2.7, '#2c2925')
    for o in (-2.6, 2.6):
        for i in range(7):
            s = 2.4 + i * 2.35
            a, b = at(s, o), at(s + 2.2, o)
            fr = frame(a[0], a[1], b[0] - a[0], b[1] - a[1])
            yy = g.y(*at(s + 1.1, o * .75), y)
            k.bar('granite', fr, 0, 2.2, yy - .4, yy + .42, -.28, .28, back=True)
            if i % 2:
                k.bar('darkgranite', fr, .2, 1.1, yy + .42, yy + .68, -.26, .24, back=True)
            k.walk.wall([at(s, o - .3), at(s + 2.2, o - .3), at(s + 2.2, o + .3), at(s, o + .3)], yy + .7)
    for s in (0, 1, 2):
        a = at(l - .7, -1.7 + s * 1.7)
        k.box('granite', a[0] - .6, a[0] + .6, y - .3, y + .5, a[1] - .4, a[1] + .4, skip='b')
        k.walk.block(a[0] - .6, a[0] + .6, a[1] - .4, a[1] + .4, y + .5)


def back_gate(k):
    """Wide granite stairs that climb from the street to the campus, the sign wall of split stone on their right and
    dark rocks in the planted slopes. After the school photograph; the street level is an estimate."""
    g = ground()
    y = -36.7
    fr = frame(-158.3, -249.1, -1, 0)                  # x runs west for someone who looks up from the street
    L = 6.7
    k.bar('creamledge', fr, 0, L, y - 1, y + 2.75, -.5, 0, back=True)
    k.label(fr, 'dongguk', 1.95, y + 1.95, .12, 3.3, 1.05, '#8a8478')
    k.label(fr, 'UNIVERSITY', 1.95, y + 1.12, .12, 3.3, .66, '#8a8478')
    emblem(k, fr, 4.75, y + 1.6, 1.08, .2)
    k.walk.wall([fr(a, 0, b)[::2] for a, b in ((0, 0), (L, 0), (L, -.5), (0, -.5))], y + 2.8)
    k.bar('oldstone', fr, -1.0, 0, y - 1, y + 1.75, -.42, -.08, back=True)      # wing with the house number
    k.label(fr, '30', -.45, y + 1.15, -.05, .3, .3, '#ffffff', '#20356b')
    for x in (-157.9, -146.6):                        # posts at the foot and low walls beside both flights
        k.box('granite', x - .27, x + .27, y - 1, y + 1.95, -247.5, -246.96, skip='b')
        k.box('granite', x - .33, x + .33, y + 1.95, y + 2.1, -247.56, -246.9)
        k.walk.block(x - .3, x + .3, -247.55, -246.9, y + 2)
        for (z0, h0), (z1, h1) in (((-246.9, -35.7), (-245.5, -35.3)), ((-245.5, -35.3), (-242.4, -35.3)), ((-242.4, -35.3), (-238.2, -33.1))):
            for o in (-.2, .2):
                k.quad('granite', (x + o, h0 - 3, z0), (x + o, h1 - 3, z1), (x + o, h1, z1), (x + o, h0, z0))
            k.quad('granite', (x - .2, h0, z0), (x + .2, h0, z0), (x + .2, h1, z1), (x - .2, h1, z1))
            k.walk.block(x - .2, x + .2, z0, z1, max(h0, h1))
    for x in (-155.3, -149.1):                        # two pairs of stainless rails with upright bars
        for line in ([(x, -36.75, -246.9), (x, -36.1, -245.5), (x, -36.1, -245.2)], [(x, -36.1, -242.7), (x, -33.9, -238.3), (x, -33.9, -237.9)]):
            bar_rail(k, line, .92, 'alu', 'alu')
            z0, z1 = line[0][2], line[-1][2]
            k.walk.block(x - .04, x + .04, z0, z1, line[-1][1] + 1)
    # Banners on the wall of river stones above the stairs.
    w = Way([(a, b, h + 3.1) for a, b, h in layout.STONES])
    for s, wide, up, tall, text, ink, back in ((w.length - 15.6, 3.4, -1.05, .62, '대학원 신입생 모집', '#ffffff', '#d8703a'), (w.length - 9.6, 4.6, -1.0, .5, '현장실습 설명회', '#23356b', '#eceff2'), (w.length - 9.6, 4.6, -1.58, .5, '학술 세미나', '#4a3a66', '#dfe27a')):
        a, b = w(s - .4), w(s + .4)
        u = math.atan2(-(b[0] - a[0]), b[2] - a[2])
        x, h, z = w(s, .09, up)
        k.sign(text, (x, h, z), round(math.degrees(math.atan2(-(b[2] - a[2]), b[0] - a[0])) + 180, 1), wide, tall, ink, back)
    k.box('panel_grey', -155.6, -155.2, y - .2, y + 1.55, -251., -250.6, skip='b')   # light post on the apron
    k.box('lamp', -155.61, -155.19, y + 1.32, y + 1.46, -251.01, -250.59)
    k.walk.post(-155.4, -250.8, .3, y + 1.5)
    r = random.Random(4)
    for i in range(20):                               # rocks beside the upper flight
        side = -1 if i % 3 else 1
        a, b = -152.2 + side * r.uniform(6.6, 9.4), -246.4 + (i // 2) * .86
        boulder(k, a, b, g.y(a, b, -35) - .35, r.uniform(.9, 1.9), r.uniform(.7, 1.3), r.uniform(.6, 1.25), i, 'rock', r.uniform(0, 3), .5)
    for i in range(46):                               # low clipped shrubs between them
        side = -1 if i % 2 else 1
        a, b = -152.2 + side * r.uniform(6.4, 12), -248.6 + (i // 2) * .46
        if side < 0 and b < -248.2 or not (g.at(a, b) or ('', ''))[1] == 'wood':
            continue
        k.put(('ball', 'bush_a')[i % 3 == 0], a, g.y(a, b, -35) - .15, b, r.uniform(0, 6), r.uniform(.55, .95), (r.uniform(.9, 1.15), .95, .8))


def build():
    k = Kit()
    stage(k)
    surroundings(k)
    poem(k)
    back_gate(k)
    return k
