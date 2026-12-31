"""Student hall, D9 (1971), and Gyesan halls A and B (1980, 1981). The hall is stained cement with long window
bands and a pink hexagonal stair tower under a flared roof, as in the photographs of 2026-06 and the school's
winter view. Storey heights are estimates; which side of Gyesan A carries the bays is not confirmed."""
import math

from facade import curtain, edges, glazing, pane, parapet, reveal, ribbon
from kit import Kit, frame
from layout import FOOT

YARD, PITCH = -20.5, 3.42
TOP = YARD + 6 * PITCH + .5
TX, TZ = -197., -152.


def hall(k):
    pts = [(-229.5, -157), (-203, -157), (-203, -149), (-197, -146.6), (-197, -135), (-229.5, -136.5)]
    for i, (fr, L) in enumerate(edges(pts)):
        low = YARD - 10
        if i in (0, 4):                               # long fronts: ribbons with rose sills
            rows = [(YARD + n * PITCH + 1.15, YARD + n * PITCH + 2.75) for n in range(-2, 6)]
            a, b = (3.6, L - .5) if i == 4 else (.5, L - 3.6)
            holes = [(a, b, c, d) for c, d in rows]
            small = L - 2.2 if i == 0 else 2.2
            holes += [(small - .75, small + .75, c + .3, d - .1) for c, d in rows[2:]]
            k.wall('cement', fr, 0, L, low, TOP + .3, holes, cell=5.)
            for h in holes:
                reveal(k, fr, *h, -.18, 'cement')
                glazing(k, fr, *h, max(1, round((h[1] - h[0]) / 1.15)), (h[2] + .5,), -.18, 'glass_film', 'steel', .05, .06, 1)
                k.bar('rosy', fr, h[0] - .05, h[1] + .05, h[2] - .16, h[2], -.05, .14)
            x = L - 3.1 if i == 0 else 3.1
            k.bar('rosy', fr, x - .35, x + .35, low, TOP + .3, 0, .35)
            for j in range(7):
                q = a + (b - a) * (j + .5) / 7
                k.bar('alu', fr, q - .45, q + .45, rows[j % 6 + 1][0] - .85, rows[j % 6 + 1][0] - .25, .1, .5)
        elif i == 3:                                  # east front with the door
            holes = [(x - 1.3, x + 1.3, YARD + n * PITCH + 1.05, YARD + n * PITCH + 2.75) for n in range(1, 6) for x in (3., 8.4)]
            k.wall('cement', fr, 0, L, low, TOP + .3, holes, cell=4.)
            for h in holes:
                reveal(k, fr, *h, -.18, 'cement')
                glazing(k, fr, *h, 3, (h[2] + .5,), -.18, 'glass_film', 'steel', .05, .06, 1)
                k.bar('rosy', fr, h[0] - .05, h[1] + .05, h[2] - .16, h[2], -.05, .14)
            glazing(k, fr, 3.4, 8.2, YARD, YARD + 2.7, 5, (YARD + 2.1,), .04, 'glass', 'alu', .08, .08, 2)
            k.bar('rosy', fr, 2.2, 9.4, YARD + 2.95, YARD + 3.6, 0, 3.2)
            for x in (2.6, 9.0):
                k.bar('rosy', fr, x - .18, x + .18, YARD - .5, YARD + 2.95, 2.6, 2.96)
            k.label(fr, '학생회관 D9', 5.8, YARD + 3.27, 3.24, 3.3, .46, '#3a3f42')
            k.bar('granite', fr, 2.4, 9.2, YARD - .5, YARD + .1, 0, 2.5)
            a, _, c = fr(2.6, 0, 2.78)
            b, _, d = fr(9., 0, 2.78)
            k.walk.post(a, c, .26, YARD + 3)
            k.walk.post(b, d, .26, YARD + 3)
            k.bar('plank', fr, 10.1, 12., YARD + .9, YARD + 2.3, .02, .12)       # notice board
        else:
            n = max(1, round(L / 4))
            holes = [(L * (j + .5) / n - 1., L * (j + .5) / n + 1., YARD + f * PITCH + 1.15, YARD + f * PITCH + 2.75) for j in range(n) for f in range(-1, 6)] if L > 8 else []
            k.wall('cement', fr, 0, L, low, TOP + .3, holes, cell=5.)
            for h in holes:
                reveal(k, fr, *h, -.18, 'cement')
                glazing(k, fr, *h, 2, (), -.18, 'glass_film', 'steel', .05, .06)
        k.bar('cement', fr, -.05, L + .05, TOP - .1, TOP + .55, -.35, .14)
    parapet(k, pts, TOP, .5, .35, 'cement', 'roofleaf')
    for i in range(12):                               # curved bench of the roof garden
        a = math.pi * (.95 + .1 * i / 12 * 9)
        x, z = -215 + 7 * math.cos(a), -148 - 5 * math.sin(a)
        k.box('panel_white', x - .5, x + .5, TOP, TOP + .5, z - .35, z + .35, skip='b')
    k.box('cement', -209.6, -204.4, TOP, TOP + 2.7, -156, -152, skip='b')
    # Letters on the roof edge, facing the slope to the north.
    k.sign('동국대학교', (-216, TOP + 1.5, -156.6), 180, 9.6, 1.6, '#8d959b')
    for x in (-220.4, -211.6):
        k.box('steel', x - .05, x + .05, TOP, TOP + 1.2, -156.5, -156.4, skip='tb')


def tower(k):
    hexa = lambda r, t=0: [(TX + r * math.cos(math.radians(60 * i + t)), TZ + r * math.sin(math.radians(60 * i + t))) for i in range(6)]
    P = hexa(6.1)
    lift = TOP + 1.5
    for i, (fr, L) in enumerate(edges(P)):
        holes = [(L / 2 - .75, L / 2 + .75, YARD + 1.2, lift - 1.4)] if i % 2 == 0 else [(L / 2 - 1.0, L / 2 + 1.0, YARD + 1.2, lift - 1.4)]
        k.wall('rosy', fr, 0, L, YARD - 10, lift, holes, cell=5.)
        for h in holes:
            reveal(k, fr, *h, -.35, 'cement')
            glazing(k, fr, *h, 1 if h[1] - h[0] < 1.6 else 2, [h[2] + j * 1.62 for j in range(1, 13) if h[2] + j * 1.62 < h[3] - .3], -.35, 'glass_film', 'steel', .06, .08)
    # Balcony, lookout and the flared roof.
    a, b, c, d = hexa(7.2), hexa(5.4), hexa(6.0), hexa(8.7)
    k.prism('rosy', a, lift, lift + .28, bottom=True)
    for (x, z), (u, w) in zip(a, a[1:] + a[:1]):
        k.bar_line('alu', (x, lift + .28, z), (u, lift + .28, w), .05, .06, .85)
        for j in range(7):
            t = j / 7
            k.box('alu', x + (u - x) * t - .02, x + (u - x) * t + .02, lift + .28, lift + 1.15, z + (w - z) * t - .02, z + (w - z) * t + .02, skip='tb')
    for fr, L in edges(b):
        k.wall('rosy', fr, 0, L, lift, lift + 2.7, [(.5, L - .5, lift + 1.1, lift + 2.3)])
        glazing(k, fr, .5, L - .5, lift + 1.1, lift + 2.3, 4, (), -.1, 'glass', 'steel', .06, .07)
    for i in range(6):
        p, q, u, w = c[i], c[(i + 1) % 6], d[(i + 1) % 6], d[i]
        k.quad('rosy', (q[0], lift + 2.6, q[1]), (p[0], lift + 2.6, p[1]), (w[0], lift + 4.3, w[1]), (u[0], lift + 4.3, u[1]))
        k.quad('rosy', (u[0], lift + 4.3, u[1]), (w[0], lift + 4.3, w[1]), (w[0], lift + 4.7, w[1]), (u[0], lift + 4.7, u[1]))
        k.poly('soffit', [(p[0], lift + 2.6, p[1]), (q[0], lift + 2.6, q[1]), (TX, lift + 2.6, TZ)])
    k.sheet('roofdeck', d, lift + 4.6)
    k.walk.wall(hexa(6.1), lift)


def gyesan(k):
    # Hall A: white stucco, a two-storey glazed porch and boxed bay windows.
    y = -21.7
    A = [(-166, -181), (-141, -181), (-141, -175), (-166, -175)]
    top = y + 7.
    for i, (fr, L) in enumerate(edges(A)):
        if i == 0:                                    # towards the road; x runs west from the east end
            k.wall('whitewall', fr, 0, L, y - 2, top, [(.7, 6.7, y, y + 5.6)] + [(8.4 + j * 5.4, 11 + j * 5.4, y + .9, y + 2.5) for j in range(3)], cell=4.)
            reveal(k, fr, .7, 6.7, y, y + 5.6, -1.7, 'whitewall')
            k.quad('plank', fr(.7, y + 5.59, 0), fr(6.7, y + 5.59, 0), fr(6.7, y + 5.59, -1.7), fr(.7, y + 5.59, -1.7))
            glazing(k, fr, .7, 6.7, y + .3, y + 5.6, 5, (y + 2.6, y + 3.1), -1.7, 'glass', 'alu', .08, .09, 2)
            k.bar('panel_white', fr, 2.2, 5.2, y + 2.65, y + 3.1, -1.65, -1.5)
            k.label(fr, '계산관A', 3.7, y + 2.87, -1.46, 1.9, .3, '#333a3e')
            for s in range(2):
                k.bar('granite', fr, .5 - s * .1, 6.9 + s * .1, y - .3, y + .3 - s * .15, -1.7, .35 + s * .35)
            for j in range(3):
                a = 8.4 + j * 5.4
                glazing(k, fr, a, a + 2.6, y + .9, y + 2.5, 2, (), -.15, 'glass', 'steel', .06, .06)
                k.bar('ochre', fr, a - .1, a + 2.7, y + 3.1, y + 4.2, 0, .8)
                k.bar('ochre', fr, a - .1, a + 2.7, y + 5.6, y + 6.5, 0, .8)
                k.bar('glass', fr, a, a + 2.6, y + 4.2, y + 5.6, 0, .72)
                for t in (0, .87, 1.73, 2.55):
                    k.bar('alu', fr, a + t, a + t + .06, y + 4.2, y + 5.6, .7, .78)
        else:
            n = max(1, round(L / 4.2))
            holes = [(L * (j + .5) / n - 1., L * (j + .5) / n + 1., y + f, y + f + 1.5) for j in range(n) for f in (.9, 4.4)]
            k.wall('whitewall', fr, 0, L, y - 2, top, holes, cell=4.)
            for h in holes:
                glazing(k, fr, *h, 2, (), -.15, 'glass', 'alu', .05, .06)
        k.bar('whitewall', fr, -.05, L + .05, top - .1, top + .35, -.3, .1)
    parapet(k, A, top, .3, .3, 'whitewall', 'roofwhite')
    # Hall B: dark brick with angular bays, ivy and a thin concrete canopy over granite steps.
    B = [(-171, -174.5), (-160.4, -174.5), (-160.4, -163), (-161.4, -154), (-170.4, -154), (-172.6, -158), (-170.6, -162)]
    top = y + 12.6
    for i, (fr, L) in enumerate(edges(B)):
        n = max(1, round(L / 3.4))
        holes = [(L * (j + .5) / n - .95, L * (j + .5) / n + .95, y + f, y + f + 1.5) for j in range(n) for f in (1.1, 4.5, 7.7, 10.4)] if L > 3 else []
        if i == 6:
            holes = [h for h in holes if h[2] > y + 3]
        k.wall('darkbrick', fr, 0, L, y - 4, top, holes, cell=3.)
        for h in holes:
            reveal(k, fr, *h, -.16, 'darkbrick')
            glazing(k, fr, *h, 2, (h[2] + .45,), -.16, 'glass_film', 'steel', .05, .06, 1)
            k.bar('exposed', fr, h[0] - .08, h[1] + .08, h[3], h[3] + .16, -.05, .1)
        if i in (5, 6):                                # ivy climbs around the porch
            k.bar('leafcore', fr, .1 if i == 5 else L * .55, L - .1, y + 3.6, y + (11 if i == 5 else 7.4), .02, .22)
        k.bar('exposed', fr, -.05, L + .05, top - .1, top + .3, -.3, .08)
    parapet(k, B, top, .25, .3, 'exposed', 'roofwhite')
    fr, L = edges(B)[6]
    glazing(k, fr, 2.4, 7.4, y + .6, y + 3., 5, (y + 2.5,), .04, 'glass', 'alu', .08, .08, 2)
    k.bar('exposed', fr, 1.4, 8.4, y + 3.3, y + 3.55, 0, 2.5)
    for s in range(4):
        k.bar('granite', fr, 1.6, 8.2, y - .6, y + .6 - s * .15, 0, 1.6 + s * .34)
    k.label(fr, '계산관B', 4.9, y + 3.43, 2.54, 1.3, .22, '#3a3f42')
    for pts, t in ((A, y + 7), (B, top)):
        k.walk.wall(pts, t)
        k.walk.draw('building', pts)


def build():
    k = Kit()
    hall(k)
    tower(k)
    gyesan(k)
    k.walk.wall([(-229.5, -157), (-203, -157), (-203, -149), (-197, -146.6), (-197, -135), (-229.5, -136.5)], TOP)
    k.walk.draw('building', FOOT['student'])
    return k
