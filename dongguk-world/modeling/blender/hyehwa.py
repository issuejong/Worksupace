"""Hyehwagwan (1963, refaced) and its annex (2000). The long front has white bands over charcoal bays; the entrance
bay is a closed white panel with slots. Six storeys counted from the avenue. Front from the school photograph taken
on the roof opposite; the west side repeats it and is an estimate."""
import math

from facade import curtain, edges, glazing, pane, parapet, reveal
from kit import Kit, frame
from layout import FOOT

G, PITCH = -17.3, 3.56
TOP = G + 6 * PITCH


def bands(k, fr, L, low, n, skip=(), first=0):
    """Charcoal wall with wide windows between projecting white bands."""
    w = L / n
    holes = [(j * w + .45, (j + 1) * w - .45, G + f * PITCH + .95, G + f * PITCH + 2.75) for j in range(n) for f in range(first, 6) if not any(a < (j + .5) * w < b for a, b in skip)]
    k.wall('charcoal', fr, 0, L, low, TOP, holes, cell=5.)
    for a, b, c, d in holes:
        reveal(k, fr, a, b, c, d, -.18, 'charcoal')
        glazing(k, fr, a, b, c, d, max(2, round((b - a) / 1.15)), (c + .55,), -.18, 'glass_film', 'steel', .05, .06, 2)
    for f in range(1, 7):
        y = G + f * PITCH
        k.bar('panel_white', fr, -.02, L + .02, y - .72, y + .82 if f < 6 else y + .95, -.1, .42)
    if low < G - 1:
        k.bar('charcoal', fr, 0, L, low, G + .3, -.05, .1)


def main_hall(k):
    pts = FOOT['hyehwa']
    for i, (fr, L) in enumerate(edges(pts)):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % len(pts)]
        east = x0 == x1 == 170.5
        # Seen from the avenue x runs north, starting at z = 57.
        bands(k, fr, L, G - 3 if east or z0 == z1 == 57 else -21, max(1, round(L / 3.9)), ((33.2, 43.4),) if east else ())
        if z0 == z1 == 57:                            # south end: pale green render around a white block with slots
            k.wall('palegreen', fr, 0, L, G - 4, TOP + .6, (), cell=5.)
            k.bar('palegreen', fr, 13.6, L, G - 4, TOP + .3, 0, .9)
            k.bar('panel_white', fr, 4.6, 13.6, G - 4, TOP + 1.6, 0, 1.5)
            for f in range(2, 6):
                k.bar('dark', fr, 7.6, 10.6, G + f * PITCH + 1., G + f * PITCH + 2.5, 1.5, 1.53)
                k.bar('panel_white', fr, 7.4, 10.8, G + f * PITCH + 1.7, G + f * PITCH + 1.8, 1.5, 1.6)
        if not east:
            continue
        a, b = 33.2, 43.4
        k.bar('panel_white', fr, a, b, G + PITCH - .7, TOP + 1.1, -.1, .62)
        for f in range(1, 6):
            for j in range(4):
                c = a + 1.7 + j * 2.2
                y = G + f * PITCH + .7
                k.bar('dark', fr, c, c + .42, y, y + 1.9, .6, .635)
        glazing(k, fr, a + .8, b - .8, G, G + 2.8, 7, (G + 2.2,), .04, 'glass', 'alu', .09, .08, 2)
        k.bar('panel_white', fr, a - .8, b + .8, G + 3., G + 3.9, 0, 5.)
        k.bar('panel_white', fr, a + .4, b - .4, G + 3.9, G + 4.9, 0, 3.4)
        for c in (a - .2, b + .2):
            k.bar('panel_white', fr, c - .22, c + .22, G - .3, G + 3., 4.2, 4.64)
            p, _, q = fr(c, 0, 4.42)
            k.walk.post(p, q, .34, G + 3)
        k.label(fr, '혜화관', (a + b) / 2, G + 3.46, 5.05, 2.4, .5, '#33393d')
        k.bar('granite', fr, a, b, G - .4, G + .12, 0, 4.6)
    parapet(k, pts, TOP, .95, .4, 'panel_white', 'roofleaf')
    y = TOP
    for a, b, c, d, h, mat in ((151, 169.6, -34, -26, .1, 'roofwhite'), (151, 164, -25, -17, 1.6, 'panel_white'), (152, 160.6, 10.4, 22.4, 3.3, 'panel_white'), (150.4, 155.4, 25, 28.6, 2.6, 'panel_white'), (154, 163, 32, 46.6, .12, 'plank'), (151.4, 161, -14, 2, .12, 'plank'), (165.4, 168.6, -6, 4, 2.6, 'panel_white'), (163.6, 166.4, -24, 4, .1, 'channel')):
        k.box(mat, a, b, y, y + h, c, d, skip='b')
    for i in range(24):                               # railing along the roof garden
        z = -35 + i * 3.96
        k.box('alu', 170., 170.05, y + .95, y + 2., z, z + .05, skip='tb')
    for h in (1.4, 1.98):
        k.box('alu', 170., 170.05, y + h, y + h + .04, -35, 56.4)
    # Cafe at the south end and the two lift houses in the front garden.
    cafe = [(155, 57), (166.4, 57), (165, 65.6), (156.6, 65.6)]
    for i, (fr, L) in enumerate(edges(cafe)):
        if i:
            curtain(k, fr, 0, L, G - .6, G + 3.6, 1.4, 2.1, 0, 'glass', 'steel', .08, .09, 3)
            k.wall('charcoal', fr, 0, L, G - 4, G - .6)
            k.bar('panel_white', fr, -.4, L + .4, G + 3.6, G + 4.3, -.5, .5)
    k.sheet('roofwhite', cafe, G + 4.28)
    k.sign('HOLLYS', (160.8, G + 3.96, 66.16), 0, 2.6, .5, '#b3121b')
    for x0, x1, z0, z1 in ((177, 181.4, -16.8, -4),):
        k.box('exposed', x0 - .5, x1 + .5, G + 2.9, G + 3.35, z0 - .5, z1 + .5)
        k.box('exposed', x0, x1, G - .3, G + 2.9, z0, z0 + 3.4, skip='tb')
        for fr, L in ((frame(x1, z1, 0, -1), z1 - z0 - 3.4), (frame(x0, z0 + 3.4, 0, 1), z1 - z0 - 3.4), (frame(x0, z1, 1, 0), x1 - x0)):
            glazing(k, fr, 0, L, G + .1, G + 2.9, max(2, round(L / 1.5)), (G + 2.2,), 0, 'glass', 'alu', .07, .08, 2)
        k.walk.block(x0, x1, z0, z1, G + 3.4)
    underground(k)
    k.walk.wall(pts, TOP)
    k.walk.wall(cafe, G + 4.3)
    k.walk.draw('building', pts)
    k.walk.draw('building', cafe)


def underground(k):
    """Concrete head of the stairs to the underground hall, across the avenue: a corner cut out behind red and white pillars."""
    x0, x1, z0, z1, m = 206.1, 210.1, -17., -8.6, -12.4
    k.box('exposed', x0, x1, G + 3.1, G + 4.4, z0, z1)
    k.box('exposed', x0 + 1.9, x1, G - .4, G + 3.1, z0, z1, skip='tb')
    k.box('exposed', x0, x0 + 1.9, G - .4, G + 3.1, m, z1, skip='tb')
    fr = frame(x0 + 1.9, z0, 0, 1)
    glazing(k, fr, 1.2, 3.6, G + .1, G + 2.5, 2, (G + 2.1,), .04, 'glass_teal', 'greysteel', .08, .08)
    for z, mat in ((-16.75, 'vermilion'), (-16.3, 'panel_white'), (-15.5, 'redpanel'), (-15.05, 'vermilion'), (-14.6, 'panel_white'), (-13.8, 'redpanel')):
        k.lathe(mat, x0 + .28, z, [(.15, G - .2), (.15, G + 3.1)], 14)
    k.box('glass_teal', x0 + .4, x1 - .4, G + 4.4, G + 4.8, m, z1 - .4, skip='b')
    k.sign('사회과학관', (x0 - .03, G + 3.74, -10.6), -90, 3.1, .56, '#a32a22')
    k.box('granite', x0, x0 + 1.5, G - .2, G + .55, -8.3, -5.4, skip='b')
    k.sheet('soil', [(x0 + .15, -8.15), (x0 + 1.35, -8.15), (x0 + 1.35, -5.55), (x0 + .15, -5.55)], G + .56)
    for i in range(4):
        k.put('bush_a', x0 + .75, G + .45, -7.8 + i * .7, i, .7, (1., .95, .7))
    k.walk.block(x0 + 1.9, x1, z0, z1, G + 4)
    k.walk.block(x0, x0 + 1.9, m, z1, G + 4)
    k.walk.block(x0, x0 + 1.5, -8.3, -5.4, G + .6)
    k.walk.post(x0 + .28, -16.5, .3, G + 3)
    k.walk.post(x0 + .28, -14.9, .5, G + 3)
    k.walk.draw('building', [(x0, z0), (x1, z0), (x1, z1), (x0, z1)])


def annex(k):
    """Grey granite wedge and a white portal at the south, slatted windows along the west."""
    y, top = -14.5, -.6
    main = [(134, 30), (149, 28), (149, 60), (134, 60)]
    for i, (fr, L) in enumerate(edges(main)):
        if i in (1, 2):
            continue
        k.wall('panel_grey', fr, 0, L, -22, y + .8)
        curtain(k, fr, .3, L - .3, y + .8, top - 1., 1.25, 1.55, -.1, 'glass_teal', 'alu', .05, .07, 1)
        k.bar('panel_white', fr, 0, L, top - 1., top + .4, -.4, .35)
        if i == 3:
            for j in range(int(L / .9)):               # close vertical fins
                k.bar('panel_white', fr, .3 + j * .9, .42 + j * .9, y + .4, top - 1., .1, .7)
    k.sheet('roofdeck', main, top)
    k.box('charcoal', 138.6, 146.6, top, top + .1, 31, 59, skip='b')
    head = [(134.5, 60), (151, 60), (151, 71), (134.5, 71)]
    for i, (fr, L) in enumerate(edges(head)):
        if i == 0:
            continue
        if i != 2:
            k.wall('greygranite', fr, 0, L, -20, top + .8, [(2.6, 4., y + 7, y + 8.2)] if i == 1 else (), cell=4.)
            continue
        # South face, x runs east: a low slanted block, the tall pier and the framed glass.
        k.bar('greygranite', fr, 0, 4.4, -20, y + 7.6, -3, 1.1)
        glazing(k, fr, 4.4, 6.2, y, y + 9.6, 1, [y + 1.6 * j for j in range(1, 6)], -.5, 'glass', 'steel', .07, .08)
        k.bar('panel_white', fr, 0, 6.4, y + 9.6, y + 10.1, -3, .8)
        k.bar('greygranite', fr, 6.2, 9.6, -20, top + 1.6, -4, 2.2)
        k.bar('dark', fr, 8.2, 9., y + 8.6, y + 9.6, 2.18, 2.22)
        curtain(k, fr, 9.6, 15.6, y + .2, top - .6, 1.5, 1.45, -.9, 'glass_film', 'alu', .06, .08)
        k.bar('panel_white', fr, 15.6, 16.8, -18, top + 2.2, -1.4, 1.2)
        k.bar('panel_white', fr, 9.4, 16.8, top - .6, top + 2.2, -1.4, 1.2)
        glazing(k, fr, 10., 15.2, y, y + 2.7, 4, (y + 2.1,), -.8, 'glass', 'alu', .09, .09, 2)
        k.label(fr, '혜화별관', 12.8, top + .9, 1.24, 3.2, .8, '#4a5054')
        for j in range(1, 9):
            for a, b, d in ((0, 4.4, 1.1), (6.2, 9.6, 2.2)):
                if j < 5 or d > 2:
                    k.bar('dark', fr, a, b, y + j * 1.5, y + j * 1.5 + .05, d - .01, d + .012)
    k.sheet('roofwhite', head, top + .7)
    k.walk.wall([(134, 30), (149, 28), (149, 60), (151, 60), (151, 71), (144.1, 71), (144.1, 73.2), (140.7, 73.2), (140.7, 72.1), (134.5, 72.1), (134, 60)], top)
    k.walk.draw('building', FOOT['hyehwab'])


def build():
    k = Kit()
    main_hall(k)
    annex(k)
    return k
