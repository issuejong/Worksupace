"""Social science and business buildings (1982, refaced): three glazed storeys with stone string courses over a
recessed ground floor, wrapped around a court. Plan from the aerial view, fronts from the school photographs."""
import math

from facade import curtain, edges, glazing, pane, parapet, reveal
from kit import Kit, frame
from layout import FOOT
from outdoor import railing
from terrain import ground

G, COURT, H = -17.3, -20.9, 4.05
FIRST = G + 3.75                                    # underside of the glazed storeys
TOP = FIRST + 3 * H


def glass_floors(k, fr, a, b, end=.0):
    """Full-height panes with a double stone course under every floor."""
    for f in range(3):
        y = FIRST + f * H
        glazing(k, fr, a, b, y + .35, y + H - .2, max(1, round((b - a) / 1.35)), (y + 2.45,), 0, 'glass_teal', 'alu', .05, .08, 1)
        k.bar('sandpanel', fr, a - end, b + end, y - .2, y + .06, -.1, .34)
        k.bar('sandpanel', fr, a - end, b + end, y + .16, y + .36, -.1, .26)
    k.bar('panel_grey', fr, a - end, b + end, TOP - .2, TOP + .7, -.4, .3)


def framed(k, fr, L, low, margin=1.7):
    """Pale panel wall with three wide windows, as around the court."""
    m = max(1, round((L - 2 * margin) / 4.6))
    w = (L - 2 * margin) / m
    lower = [(margin + j * w + .5, margin + (j + 1) * w - .5, COURT + .1, COURT + 3.3) for j in range(m)] + [(margin + j * w + .5, margin + (j + 1) * w - .5, COURT + 4.5, COURT + 6.6) for j in range(m)]
    k.wall('panel_grey', fr, 0, L, low, TOP + .6, [(margin, L - margin, FIRST + f * H + .4, FIRST + f * H + H - .45) for f in range(3)] + (lower if L > 12 else []), cell=4.)
    for h in lower if L > 12 else []:                 # ground floor behind white fins
        reveal(k, fr, *h, -.5, 'panel_grey')
        glazing(k, fr, *h, 3, (h[2] + 2.3,) if h[3] - h[2] > 3 else (), -.5, 'glass', 'alu', .06, .08, 1)
        k.bar('panel_white', fr, h[0] - .32, h[0] - .06, COURT, FIRST, 0, .55)
    for f in range(3):
        y = FIRST + f * H
        h = (margin, L - margin, y + .4, y + H - .45)
        reveal(k, fr, *h, -.3, 'panel_grey')
        glazing(k, fr, *h, max(2, round((L - 2 * margin) / 1.3)), (y + 1.4,), -.3, 'glass_teal', 'alu', .05, .07, 1)


def old_wing(k, fr, L, low, floors=4):
    """Northern wing: charcoal bays, orange fins between the windows."""
    n = max(1, round(L / 4.4))
    w = L / n
    holes = [(j * w + .5, (j + 1) * w - .9, G + f * 3.95 + 1.0, G + f * 3.95 + 3.) for j in range(n) for f in range(-1 if low < G - 6 else 0, floors)]
    k.wall('panel_grey', fr, 0, L, low, TOP + .6, holes, cell=5.)
    for a, b, c, d in holes:
        reveal(k, fr, a, b, c, d, -.25, 'panel_grey')
        glazing(k, fr, a, b, c, d, 3, (c + .6,), -.25, 'glass_film', 'alu', .05, .06, 1)
    for f in range(floors + 1):
        k.bar('sandpanel', fr, 0, L, G + f * 3.95 - .1, G + f * 3.95 + .15, 0, .2)
    for j in range(1, n, 4):                           # some bays wear a bright frame, two storeys at a time
        for f in ((0, 2) if j % 8 == 1 else (1,)):
            a, b, c, d = j * w + .3, (j + 1) * w - .7, G + f * 3.95 + .75, G + (f + 1) * 3.95 + 3.2
            for u in (a, b):
                k.bar('markred', fr, u - .09, u + .09, c, d, 0, .42)
            for v in (c, d):
                k.bar('markred', fr, a - .09, b + .09, v - .09, v + .09, 0, .42)


def build():
    k = Kit()
    g = ground()
    pts = FOOT['social']
    for i, (fr, L) in enumerate(edges(pts)):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % len(pts)]
        if x0 == x1 == 216:                          # avenue front; x runs south from z = -34
            old_wing(k, frame(216, -34, 0, 1), 58, G - 3)
            f = frame(216, 24, 0, 1)
            glass_floors(k, f, 0, 21, .02)
            k.wall('sandpanel', frame(219.4, 24, 0, 1), 0, 17.6, G - 1, FIRST - .2)
            glazing(k, frame(219.4, 24, 0, 1), 6.4, 16.6, G + .3, FIRST - .3, 8, (G + 2.8,), .05, 'glass', 'alu', .09, .08, 2)
        elif z0 == z1 == 45:                         # south front of the bar; x runs east from x = 216
            f = frame(216, 45, 1, 0)
            glass_floors(k, f, 0, 14.5, .02)
            framed(k, frame(230.5, 45, 1, 0), 28, COURT - 1, 1.2)
            k.wall('sandpanel', frame(219.4, 41.6, 1, 0), 0, 11, G - 1, FIRST - .2)
        elif x0 == x1 == 258.5 or (x0, z0) in ((258.5, 70), (247, 77)):
            framed(k, fr, L, COURT - 4)
        elif x0 == x1 == 235.5 or z0 == z1 == 26 or z0 == z1 == -34:
            old_wing(k, fr, L, -30)
        else:                                        # towards the park
            old_wing(k, fr, L, -34)
        k.bar('panel_grey', fr, -.05, L + .05, TOP - .1, TOP + .75, -.4, .2)
    parapet(k, pts, TOP, .7, .4, 'panel_grey', 'roofleaf')
    k.quad('soffit', (216, FIRST - .2, 24), (230.5, FIRST - .2, 24), (230.5, FIRST - .2, 45), (216, FIRST - .2, 45))
    # Recessed entrance at the corner: steps, piers and a stone flank.
    for a, b, c, d in ((230.45, 45, 230.45, 41.6), (219.4, 24.2, 216, 24.2)):
        k.quad('sandpanel', (a, G - 1, b), (c, G - 1, d), (c, FIRST - .2, d), (a, FIRST - .2, b))
    for s in range(4):
        k.box('granite', 215.6 + s * .36, 230.6, G - .6, G + .15 * (s + 1), 24.2 + 0 * s, 45.4 - s * .36, skip='b')
    for x, z in ((217.1, 43.9), (217.1, 34.4), (217.1, 25.4), (224.2, 43.9), (229.6, 43.9)):
        k.box('sandpanel', x - .55, x + .55, G - .5, FIRST - .2, z - .55, z + .55, skip='tb')
        k.walk.block(x - .55, x + .55, z - .55, z + .55)
    k.box('panel_white', 219.3, 219.42, G + 1.3, G + 2.5, 25.6, 29.4)
    k.sign('사회과학관', (215.62, FIRST - .06, 38.6), -90, 3.2, .34, '#4b453c')
    k.sign('경영관', (237.8, FIRST - .3, 45.36), 0, 1.9, .4, '#4b453c')
    # Court level: glazed ground floor behind piers.
    for i in range(6):
        k.box('panel_grey', 232 + i * 5.0, 232.8 + i * 5.0, COURT - 1, FIRST, 45, 45.5, skip='tb')
    glazing(k, frame(236, 45.05, 1, 0), 0, 22, COURT, COURT + 3.4, 16, (COURT + 2.4,), .02, 'glass', 'alu', .07, .08, 2)
    y = TOP
    for a, b, c, d, h, mat in ((229.6, 234.8, -30, 24, .5, 'alu'), (217.4, 220.4, -28, 24, .3, 'roofdeck'), (235.6, 239, 20.6, 29.6, 2.6, 'panel_white'), (274.6, 284, 36, 44.6, 3.2, 'panel_grey'), (274.6, 283.6, 45, 51.6, 2.2, 'roofgreen'), (271, 275, 67, 72, 2.4, 'panel_white'), (250, 252, 26, 36, 1.8, 'panel_grey')):
        k.box(mat, a, b, y, y + h, c, d, skip='b')
    k.box('roofdeck', 220, 230, y, y + .1, 30, 42, skip='b')
    # Stair tower on the north side.
    for fr, L in edges([(224, -38.4), (233, -38.4), (233, -34), (224, -34)])[:4:1]:
        if L > 5 and fr(0, 0, 1)[2] > -34:
            continue
        k.wall('panel_grey', fr, 0, L, -30, y + 2.2, [(L / 2 - .7, L / 2 + .7, G - 1, y + .8)], cell=5.)
        curtain(k, fr, L / 2 - .7, L / 2 + .7, G - 1, y + .8, 1.4, 1.5, -.15, 'glass_teal', 'alu', .06, .07)
    k.box('roofwhite', 223.9, 233.1, y + 2.2, y + 2.4, -38.5, -34)
    k.walk.wall([(224, -38.4), (233, -38.4), (233, -34), (224, -34)], y)
    # Granite bollards between the court and the lawn.
    for i in range(9):
        t = i / 8
        x, z = 202.4 + 10.6 * t + .2, 51.8 + 7.2 * t
        h = g.y(x, z, G)
        k.box('whitegranite', x - .21, x + .21, h - .1, h + .62, z - .21, z + .21, skip='b')
        k.walk.post(x, z, .24, h + .6)
    k.walk.wall(pts[:-3] + [(258.5, 45), (230.6, 45), (230.6, 41.6), (219.4, 41.6), (219.4, 24.2), (216, 24.2)], TOP)
    for s in range(4):
        k.walk.floor([(215.6 + s * .36, 24.2), (230.6, 24.2), (230.6, 45.4 - s * .36), (215.6 + s * .36, 45.4 - s * .36)], G + .15 * (s + 1))
    # Ramp with steel rails beside the steps.
    a, b, c, d, y = 211.4, 216.7, 25.2, 26.8, g.y(211.2, 26, G)
    k.quad('granite', (a, y + .01, c), (a, y + .01, d), (b, G + .6, d), (b, G + .6, c))
    for z in (c, d):
        k.poly('granite', [(a, y - .2, z), (b, y - .2, z), (b, G + .6, z), (a, y + .01, z)])
        railing(k, [(a + .1, y, z), (b, G + .6, z)], .95, 'alu', 1.7, 1)
        k.walk.wall([(a, z - .05), (b, z - .05), (b, z + .05), (a, z + .05)], G + 1.5)
    k.walk.floor([(a, c), (b, c), (b, d), (a, d)], [y + .01, G + .6, G + .6, y + .01])
    # Two beds of rough stone around trees beside the avenue.
    for z in (56, 62.7):
        y = g.y(199.5, z, G)
        for x0, x1, z0, z1 in ((198.4, 200.9, z - 1.5, z - 1.2), (198.4, 200.9, z + 1.2, z + 1.5), (198.4, 198.7, z - 1.2, z + 1.2), (200.6, 200.9, z - 1.2, z + 1.2)):
            k.box('ledgestone', x0, x1, y - .2, y + .46, z0, z1, skip='b')
        k.sheet('soil', [(198.6, z - 1.3), (200.7, z - 1.3), (200.7, z + 1.3), (198.6, z + 1.3)], y + .38)
        k.walk.block(198.4, 200.9, z - 1.5, z + 1.5, y + .5)
    k.walk.draw('building', pts)
    return k
