"""Science building (1958) and Sangnokwon dining hall (1999).

The science building carries deep concrete sunshades on every floor. Sangnokwon is a drum of exposed
concrete with a free-standing stair of round landings. Plans from the aerial view, storey heights
from the number of floors; the sides towards the hill are estimates."""
import math

from facade import curtain, edges, glazing, pane, parapet, reveal
from kit import Kit, frame
from layout import FOOT

YARD, PITCH = 2.7, 3.65


def science(k):
    pts = FOOT['science']
    roof = YARD + 4 * PITCH
    for i, (fr, L) in enumerate(edges(pts)):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % len(pts)]
        end = L < 12.5 or x0 == x1                  # narrow ends keep mostly closed walls
        north = z0 == z1 == 97.3
        low = -2 if not north and max(z0, z1) > 98 else 0
        floors = [YARD + n * PITCH for n in range(low, 4)]
        holes = []
        n = max(1, round(L / 3.5))
        for y in floors:
            up = (y - YARD) / PITCH
            for j in range(n):
                m = L * (j + .5) / n
                if end and not (j in (0, n - 1) and up >= (2 if z0 == z1 == 127.5 else 1 if x0 == x1 == -27.5 else 0)):
                    continue
                if up >= 2:                          # upper floors: two narrow windows between fins
                    holes += [(m - 1.5, m - .28, y + 1.15, y + 2.75), (m + .28, m + 1.5, y + 1.15, y + 2.75)]
                else:
                    holes.append((m - 1.35, m + 1.35, y + (.95 if up >= 0 else 1.3), y + 2.85))
        if x0 == x1 == -27.5:                        # row of barred windows beside the walk to Sangnokwon, a door near its end
            at = lambda z: (z - z0) * (1 if z1 > z0 else -1)
            holes += [(at(z) - .55, at(z) + .55, YARD + .95, YARD + 2.65) for z in (100.4 + i * 1.72 for i in range(12))]
        base = floors[0] - 5
        k.wall('whitewall', fr, 0, L, base, roof + .3, holes, cell=5.)
        for a, b, c, d in holes:
            reveal(k, fr, a, b, c, d, -.18, 'whitewall')
            glazing(k, fr, a, b, c, d, 2 if b - a < 2 else 4, (c + (d - c) * .32,), -.18, 'glass', 'steel', .05, .06, 1)
            if (north or x0 == x1 == -27.5) and c < YARD + 2:              # iron bars on the ground floor
                for q in range(int((b - a) / .16)):
                    k.bar('iron', fr, a + .08 + q * .16, a + .1 + q * .16, c, d, -.06, -.04)
        # Ledges all round, fins on the two upper floors.
        for y in [f for f in floors if f > YARD - .1] + [roof]:
            k.bar('whitewall', fr, -.75, L + .75, y - .12, y + .12, 0, .78)
            k.bar('whitewall', fr, -.75, L + .75, y + .12, y + .30, .66, .78)
        if not end:
            for y in floors:
                up = (y - YARD) / PITCH
                if up < 0:
                    continue
                m = n * (2 if up >= 2 else 1)
                for j in range(m + 1):
                    x = L * j / m
                    k.bar('whitewall', fr, x - .07, x + .07, y + .1, y + PITCH - .1, 0, .60 if up >= 2 else .34)
            for x in [L * j / 7 for j in range(1, 7)] if L > 40 else [L / 2]:
                k.tube('downpipe', [fr(x, base + 2, .9), fr(x, roof + .7, .9)], .07, 6, cap=False)
                for y in floors[2:]:
                    k.bar('downpipe', fr, x - .1, x + .1, y - .2, y - .14, .75, .98)
    # Open galleries with railings across the east end.
    fr, L = frame(40.5, 118, 0, -1), 20.7
    for n in range(1, 5):
        y = YARD + n * PITCH
        k.bar('whitewall', fr, -.3, L + .6, y - .34, y + .04, 0, 2.)
        if n < 4:
            for h in (.35, .68, 1.02):
                k.tube('alu', [fr(.1, y + h, 0), fr(.1, y + h, 1.9), fr(L + .4, y + h, 1.9), fr(L + .4, y + h, 0)], .025, 5, cap=False)
            for i in range(14):
                x = .1 + i * (L + .3) / 13
                k.tube('alu', [fr(x, y, 1.9), fr(x, y + 1.02, 1.9)], .022, 4, cap=False)
            k.bar('charcoal', fr, L - 3.4, L - 2.4, y + .04, y + 2.2, 0, .04)
    for x in (.1, L * .36, L * .7, L + .3):
        k.bar('whitewall', fr, x - .12, x + .12, -1, roof, 1.7, 1.94)
    parapet(k, pts, roof, .75, .3, 'whitewall', 'roofleaf')
    k.box('roofgreen', 30.6, 39.9, roof, roof + .05, 98.2, 109.6, skip='b')
    k.box('whitewall', 8.4, 14.6, roof, roof + 3.1, 101.4, 109.8, skip='b')
    k.box('whitewall', 33.4, 38.6, roof, roof + 3.1, 110.4, 117, skip='b')
    k.box('roofgreen', -26.8, -20.4, roof, roof + .05, 116.5, 126.8, skip='b')
    for x, z in ((-22, 103), (-17, 110), (2, 108), (18, 112), (24, 103)):
        k.lathe('alu', x, z, [(1.7, roof), (1.7, roof + .5), (0, roof + .8)], 14)
    # Entrance on the yard behind Myeongjingwan.
    fr = frame(-27.5, 97.3, 1, 0)
    fr = frame(40.5, 97.3, -1, 0)
    a, b = 43.2, 47.6
    k.bar('whitewall', fr, a - .7, b + .7, YARD + 3.05, YARD + 3.4, 0, 2.6)
    for x in (a - .4, b + .4):
        k.bar('whitewall', fr, x - .14, x + .14, YARD, YARD + 3.05, 2.1, 2.4)
    glazing(k, fr, a, b, YARD, YARD + 2.9, 4, (YARD + 2.3,), .04, 'glass', 'alu', .08, .08, 2)
    k.bar('granite', fr, a - .6, b + .6, YARD - .3, YARD + .15, 0, 1.7)


CX, CZ, R1, R2 = -7., 148.1, 17.4, 18.9
LEVELS = (3., 7.2, 11.4, 15.6)


def polar(r, deg):
    a = math.radians(deg)
    return CX + r * math.cos(a), CZ + r * math.sin(a)


def arc(k, mat, r0, r1, y0, y1, d0, d1, n=24, caps=True):
    """Ring segment between two radii. Angles are measured from +x towards +z."""
    P = [d0 + (d1 - d0) * i / n for i in range(n + 1)]
    for a, b in zip(P, P[1:]):
        (p, q), (s, t), (u, v), (w, z) = polar(r0, a), polar(r0, b), polar(r1, b), polar(r1, a)
        k.quad(mat, (w, y0, z), (u, y0, v), (u, y1, v), (w, y1, z))
        k.quad(mat, (s, y0, t), (p, y0, q), (p, y1, q), (s, y1, t))
        k.quad(mat, (p, y1, q), (w, y1, z), (u, y1, v), (s, y1, t))
        k.quad(mat, (w, y0, z), (p, y0, q), (s, y0, t), (u, y0, v))
    if caps:
        for d in (d0, d1):
            (p, q), (w, z) = polar(r0, d), polar(r1, d)
            k.quad(mat, (p, y0, q), (w, y0, z), (w, y1, z), (p, y1, q))


def drum(k):
    """Three floors behind curved bands of concrete, garden on the roof."""
    a, b = -52, 142                                  # east round to south-west
    for n, y in enumerate(LEVELS[:3]):
        arc(k, 'exposed', R1 - .4, R1, y - (6 if n == 0 else .5), y + 1.15, a, b, 34)
        arc(k, 'exposed', R1 - .4, R1, y + 3.35, y + 4.2 - .5, a, b, 34)
        # Glass set back between them.
        m = 46
        for i in range(m):
            d0, d1 = a + (b - a) * i / m, a + (b - a) * (i + 1) / m
            p, q = polar(R1 - .3, d0), polar(R1 - .3, d1)
            k.quad('glass_teal' if (i * 5 + n) % 7 else 'glass_lit', (p[0], y + 1.15, p[1]), (q[0], y + 1.15, q[1]), (q[0], y + 3.35, q[1]), (p[0], y + 3.35, p[1]))
            s, t = polar(R1 - .18, d0)
            k.box('alu', s - .04, s + .04, y + 1.15, y + 3.35, t - .04, t + .04, skip='tb')
    arc(k, 'whitewall', R1 - 2.3, R1 + .15, LEVELS[3] - .5, LEVELS[3] + .35, a, b, 40)
    inner = [polar(R1 - 2.2, d) for d in range(0, 360, 9)]
    k.sheet('roofleaf', inner, LEVELS[3] - .1)
    k.sheet('roofdeck', [polar(R2 - .2, d) for d in range(222, 319, 6)] + [polar(R1 - 3, d) for d in range(318, 221, -8)], LEVELS[3] - .12)


def gallery(k):
    """Open floors on the north side with pergola ribs, above a glazed ground floor."""
    a, b = 226, 312
    for y in LEVELS[1:3]:
        arc(k, 'exposed', R1 - 3.4, R2, y - .35, y, a, b, 26)
        arc(k, 'exposed', R2 - .18, R2, y, y + 1.12, a, b, 26)
        arc(k, 'steel', R2 - .14, R2 - .06, y + 1.12, y + 1.2, a, b, 26)
    arc(k, 'exposed', R2 - .5, R2, LEVELS[3] - .7, LEVELS[3], a, b, 26)
    for i in range(12):
        d = a + (b - a) * (i + .5) / 12
        p, q = polar(R1 - 3.3, d), polar(R2 - .2, d)
        k.bar_line('exposed', (p[0], LEVELS[3] - .55, p[1]), (q[0], LEVELS[3] - .55, q[1]), .22, .5)
    for i in range(6):
        d = a + 4 + (b - a - 8) * i / 5
        x, z = polar(R2 - .7, d)
        k.lathe('exposed', x, z, [(.36, LEVELS[0] - .5), (.36, LEVELS[1] - .3)], 14)
        for y in LEVELS[1:3]:
            k.lathe('exposed', x, z, [(.22, y), (.22, y + 4)], 10)
        k.walk.post(x, z, .38)
    n = 22
    for y0, y1 in ((LEVELS[0], LEVELS[1] - .35), (LEVELS[1], LEVELS[2] - .35), (LEVELS[2], LEVELS[3] - .5)):
        for i in range(n):
            d0, d1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            p, q = polar(R1 - 3.3, d0), polar(R1 - 3.3, d1)
            fr = frame(q[0], q[1], p[0] - q[0], p[1] - q[1])
            l = math.dist(p, q)
            glazing(k, fr, 0, l, y0, y1, 1, (y0 + 1., y0 + 2.6), 0, 'glass_teal' if i % 4 else 'glass', 'alu', .06, .08)
    under = [polar(R2 - .1, d) for d in range(a, b + 1, 6)] + [polar(R1 - 3.4, d) for d in range(b, a - 1, -6)]
    k.sheet('mj_court', under, LEVELS[0] + .02)
    k.walk.floor(under, LEVELS[0] + .02)
    # Tall fin that closes the gallery beside the stair.
    p, q = polar(R1 - 3.4, 312), polar(R2 + 1.3, 312)
    u, v = ((q[0] - p[0]) / math.dist(p, q), (q[1] - p[1]) / math.dist(p, q))
    for s in (-.16, .16):
        o = (-v * s, u * s)
        k.poly('exposed', [(p[0] + o[0], -1, p[1] + o[1]), (q[0] + o[0] + u * 1.6, -1, q[1] + o[1] + v * 1.6), (q[0] + o[0], LEVELS[3] + .9, q[1] + o[1]), (p[0] + o[0], LEVELS[3] + .9, p[1] + o[1])])
    k.quad('exposed', (q[0] + v * .16, LEVELS[3] + .9, q[1] - u * .16), (q[0] - v * .16, LEVELS[3] + .9, q[1] + u * .16), (q[0] - v * .16 + u * 1.6, -1, q[1] + u * .16 + v * 1.6), (q[0] + v * .16 + u * 1.6, -1, q[1] - u * .16 + v * 1.6))
    # Dark round canopy with the name.
    x, z = -19.4, 132.6
    k.lathe('steel', x, z, [(0, 6.42), (2.7, 6.42), (2.7, 6.40)], 30)
    k.lathe('steel', x, z, [(2.7, 5.55), (2.7, 6.42)], 30)
    k.lathe('soffit', x, z, [(2.68, 5.6), (0, 5.6)], 30)
    fr = frame(-16.4, 134.9, -1, 0)
    glazing(k, fr, 0, 4.6, 3, 5.6, 4, (5.0,), 0, 'glass', 'alu', .08, .08, 2)


def stair(k):
    """Round landings stacked at both ends, flights with solid sides between them."""
    A, B, r = (4.5, 124.7), (9.3, 128.6), 2.05
    l = math.dist(A, B)
    u = ((B[0] - A[0]) / l, (B[1] - A[1]) / l)
    n = (-u[1], u[0])
    for c, levels in ((A, (7.2, 11.4, 15.6)), (B, (5.1, 9.3, 13.5))):
        side = 1 if c is A else -1
        for y in levels:
            ring = [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in (i * math.tau / 28 for i in range(28))]
            k.sheet('exposed', ring, y)
            k.sheet('exposed', ring, y - .42)
            for i in range(28):
                (p, q), (s, t) = ring[i - 1], ring[i]
                k.quad('exposed', (p, y - .42, q), (s, y - .42, t), (s, y, t), (p, y, q))
                m = ((p + s) / 2 - c[0], (q + t) / 2 - c[1])
                if (m[0] * u[0] + m[1] * u[1]) * side > r * .55:
                    continue                         # open towards the flights
                k.quad('exposed', (p, y, q), (s, y, t), (s, y + 1.1, t), (p, y + 1.1, q))
                h = lambda a, b: (c[0] + (a - c[0]) * .93, c[1] + (b - c[1]) * .93)
                (e, f), (g, o) = h(p, q), h(s, t)
                k.quad('exposed', (g, y, o), (e, y, f), (e, y + 1.1, f), (g, y + 1.1, o))
                k.quad('exposed', (e, y + 1.1, f), (p, y + 1.1, q), (s, y + 1.1, t), (g, y + 1.1, o))
        for s in (-1, 1):
            x, z = c[0] - u[0] * side * .9 + n[0] * s * 1.1, c[1] - u[1] * side * .9 + n[1] * s * 1.1
            k.lathe('exposed', x, z, [(.38, 0), (.38, levels[0] - .4)], 14)
            for y in levels[:-1]:
                k.lathe('exposed', x, z, [(.2, y), (.2, y + 3.8)], 8)
        k.walk.post(c[0], c[1], r)
    stops = [(A, 3.0), (B, 5.1), (A, 7.2), (B, 9.3), (A, 11.4), (B, 13.5), (A, 15.6)]
    for i, ((p, y), (q, h)) in enumerate(zip(stops, stops[1:])):
        o = .98 if i % 2 else -.98
        d = ((q[0] - p[0]) / l, (q[1] - p[1]) / l)
        a, b = (p[0] + d[0] * 1.2 + n[0] * o, p[1] + d[1] * 1.2 + n[1] * o), (q[0] - d[0] * 1.2 + n[0] * o, q[1] - d[1] * 1.2 + n[1] * o)
        for s in (-.95, .95):
            e, f = (a[0] + n[0] * s, a[1] + n[1] * s), (b[0] + n[0] * s, b[1] + n[1] * s)
            for t in (-.07, .07):
                k.quad('exposed', (e[0] + n[0] * t, y - .4, e[1] + n[1] * t), (f[0] + n[0] * t, h - .4, f[1] + n[1] * t), (f[0] + n[0] * t, h + 1.1, f[1] + n[1] * t), (e[0] + n[0] * t, y + 1.1, e[1] + n[1] * t))
            k.quad('exposed', (e[0] - n[0] * .07, y + 1.1, e[1] - n[1] * .07), (f[0] - n[0] * .07, h + 1.1, f[1] - n[1] * .07), (f[0] + n[0] * .07, h + 1.1, f[1] + n[1] * .07), (e[0] + n[0] * .07, y + 1.1, e[1] + n[1] * .07))
        c = [(a[0] - n[0] * .95, y, a[1] - n[1] * .95), (a[0] + n[0] * .95, y, a[1] + n[1] * .95), (b[0] + n[0] * .95, h, b[1] + n[1] * .95), (b[0] - n[0] * .95, h, b[1] - n[1] * .95)]
        k.quad('exposed', *[(x, v - .4, z) for x, v, z in c])
        m = 12
        for j in range(m):                           # treads
            t0, t1, v = j / m, (j + 1) / m, y + (h - y) * (j + 1) / m
            P = lambda s, t: (c[0][0] + (c[1][0] - c[0][0]) * s + (c[3][0] - c[0][0]) * t, c[0][2] + (c[1][2] - c[0][2]) * s + (c[3][2] - c[0][2]) * t)
            q0, q1, q2, q3 = P(0, t0), P(1, t0), P(1, t1), P(0, t1)
            k.quad('exposed', (q0[0], v, q0[1]), (q1[0], v, q1[1]), (q2[0], v, q2[1]), (q3[0], v, q3[1]))
            k.quad('exposed', (q0[0], v - (h - y) / m, q0[1]), (q1[0], v - (h - y) / m, q1[1]), (q1[0], v, q1[1]), (q0[0], v, q0[1]))
    k.walk.wall([(A[0] + n[0] * s * 2, A[1] + n[1] * s * 2) for s in (-1, 1)] + [(B[0] + n[0] * s * 2, B[1] + n[1] * s * 2) for s in (1, -1)], 16)
    # Lookout: a drum on three columns over the last landing.
    for i in range(3):
        t = i * math.tau / 3 + .5
        k.lathe('exposed', A[0] + 1.3 * math.cos(t), A[1] + 1.3 * math.sin(t), [(.26, 15.6), (.26, 18.3)], 12)
    k.lathe('exposed', *A, [(0, 18.2), (r, 18.2), (r, 19.7), (r - .16, 19.7), (r - .16, 18.6), (0, 18.6)], 28)
    # Links to the open floors.
    for y in (7.2, 11.4):
        p = polar(R2 - .1, 309)
        k.quad('exposed', (A[0] - 1.4, y, A[1] + 1.2), (A[0] + .6, y, A[1] + 1.9), (p[0] + .9, y, p[1] + .6), (p[0] - 1.1, y, p[1] - .1))
        k.quad('exposed', (A[0] - 1.4, y - .35, A[1] + 1.2), (A[0] + .6, y - .35, A[1] + 1.9), (p[0] + .9, y - .35, p[1] + .6), (p[0] - 1.1, y - .35, p[1] - .1))


def west_block(k):
    pts = [(-29, 135), (-20.2, 134.6), (-20.2, 160.4), (-29, 160)]
    top = LEVELS[3] + .3
    for i, (fr, L) in enumerate(edges(pts)):
        if i == 1:
            continue
        panels = [(1.7, 7.0, 3.9, 14.3)] if i == 0 else [(2.2, 9.4, 3.9, 14.3), (12.2, 17.2, 7.9, 14.3)] if i == 3 else [(2., 6.6, 7.9, 14.3)]
        k.wall('exposed', fr, 0, L, -4, top, panels, cell=5.)
        for a, b, c, d in panels:
            reveal(k, fr, a, b, c, d, -.25, 'exposed')
            n, m = round((b - a) / 1.3), round((d - c) / 1.3)
            for r in range(m):
                y0, y1 = c + (d - c) * r / m, c + (d - c) * (r + 1) / m
                glazing(k, fr, a, b, y0, y1, n, (), -.25, 'channel' if r % 3 == 2 else 'glass_teal', 'alu', .05, .07, 1)
        k.bar('whitewall', fr, -.2, L + .2, top, top + .3, -.4, .25)
        k.tube('downpipe', [fr(.7, 3, .1), fr(.7, top, .1)], .06, 6, cap=False)
    k.sheet('roofdeck', pts, top)
    for x, z in ((-27.4, 139.4), (-24.6, 139.6), (-27.4, 143.2), (-24.4, 151), (-27.2, 155.6), (-23.6, 156)):
        k.box('alu', x - 1.1, x + 1.1, top, top + 1.6, z - .9, z + .9, skip='b')
    k.box('whitewall', -26.4, -21.6, top, top + 2.6, 145, 149.6, skip='b')


def build():
    k = Kit()
    science(k)
    drum(k)
    gallery(k)
    stair(k)
    west_block(k)
    k.walk.wall(FOOT['science'], YARD + 4 * PITCH)
    k.walk.wall([(-29, 135), (-20.2, 134.6), *[polar(R1 - 3.4, d) for d in range(226, 313, 8)], *[polar(R1, d) for d in range(308, 503, 12)], (-20.2, 160.4), (-29, 160)], LEVELS[3])
    k.walk.draw('building', FOOT['science'])
    k.walk.draw('building', [(-29, 135), (-20.2, 134.6), *[polar(R2, d) for d in range(226, 313, 8)], *[polar(R1, d) for d in range(312, 503, 12)], (-29, 160)])
    k.walk.block(-5.6, .6, 95.6, 97.3, YARD + .5)
    k.sign('상록원', (-19.4 - 1.5, 5.98, 132.6 - 2.3), -147, 2.5, .62, '#f3f1ea')
    k.sign('과학관', (-4.9, YARD + 3.24, 94.62), 180, 1.9, .32, '#3c4242')
    return k
