"""Information and Culture buildings P (1999, D7) and Q (1999). P bends along the road below Manhae Square with
silver louvres above and below a brick band; Q is a plain brick building with a concrete porch. Plans from the
aerial view, bands from the school photograph taken above the road. Storey heights are estimates."""
import math

from facade import curtain, edges, glazing, pane, parapet, reveal, ribbon
from kit import Kit, frame
from layout import FOOT
from outdoor import board

FRONT = [(-177.5, -121.8), (-172.8, -116.7), (-168.9, -111), (-166.1, -105), (-164.3, -99), (-163.3, -93), (-163.4, -87), (-164.4, -81), (-166.8, -74.8)]
BODY = FRONT + [(-177, -73), (-182, -84), (-196, -116.2)]
ROOF, HALL = -5.6, -15.6


def slats(k, fr, L, y0, y1, step=.44, reach=.42):
    n = round((y1 - y0) / step)
    for i in range(n + 1):
        y = y0 + (y1 - y0) * i / n
        k.bar('alu', fr, 0, L, y - .035, y + .035, .02, reach)


def p_hall(k):
    for i, (fr, L) in enumerate(edges(BODY)):
        (x0, z0), (x1, z1) = BODY[i], BODY[(i + 1) % len(BODY)]
        if i < 8:                                    # along the road
            k.wall('exposed', fr, 0, L, -24, -17.9)
            for a, b in ((-17.9, -14.3), (-10.0, -7.2)):
                glazing(k, fr, 0, L, a, b, 4, (a + 1.1, b - .9), -.05, 'glass_teal', 'alu', .05, .06, 1)
                slats(k, fr, L, a + .3, b - .1)
            holes = [(L * (j + .5) / 3 - .42, L * (j + .5) / 3 + .42, -12.5, -11.4) for j in range(3)] if 1 < i < 7 else [(1., L - 1., -13.1, -10.7)] if i == 7 else []
            k.wall('brickwall', fr, 0, L, -14.3, -10, holes, cell=3.)
            for h in holes:
                reveal(k, fr, *h, -.2, 'brickwall')
                glazing(k, fr, *h, 1 if h[1] - h[0] < 1 else 4, (), -.2, 'glass', 'steel', .05, .05)
            if i == 7:
                k.bar('railblue', fr, .9, L - .9, -12.1, -12.02, .3, .36)
                for j in range(12):
                    k.bar('railblue', fr, 1 + j * (L - 2) / 11, 1.04 + j * (L - 2) / 11, -13.1, -12.1, .3, .34)
            k.bar('metalpanel', fr, -.05, L + .05, -7.2, ROOF + .3, -.6, .62)
            k.bar('alu', fr, -.05, L + .05, -7.3, -7.18, -.6, .7)
        elif i == 8:                                 # south end in grey panels
            holes = [(1.2, 4.2, y, y + 1.9) for y in (-9.4, -13.0)] + [(5.6, 9.2, y, y + 2.3) for y in (-9.4, -13.0, -16.8)]
            k.wall('panel_grey', fr, 0, L, -24, ROOF + .3, holes, cell=3.)
            for h in holes:
                reveal(k, fr, *h, -.2, 'panel_grey')
                glazing(k, fr, *h, 3, (h[2] + .6,), -.2, 'glass_teal', 'alu', .05, .06)
            for y in (-13, -16.8):
                f = lambda x, h, d: fr(x + 5.6, h, d)
                slats(k, f, 3.6, y + .2, y + 2.2, .4, .3)
        else:                                        # lane between both buildings
            n = max(1, round(L / 3.6))
            holes = [(L * (j + .5) / n - 1.05, L * (j + .5) / n + 1.05, y, y + 1.7) for j in range(n) for y in (-19., -15.4, -11.8, -8.6)]
            k.wall('brickwall', fr, 0, L, -26, ROOF + .3, holes, cell=3.)
            for h in holes:
                reveal(k, fr, *h, -.2, 'whitestone')
                glazing(k, fr, *h, 2, (h[2] + .5,), -.2, 'glass', 'alu', .05, .06, 1)
                k.bar('whitestone', fr, h[0] - .08, h[1] + .08, h[2] - .12, h[2], -.05, .08)
            k.bar('metalpanel', fr, 0, L, ROOF - .5, ROOF + .3, -.3, .12)
    parapet(k, BODY, ROOF, .35, .4, 'metalpanel', 'roofleaf')
    # Leaning concrete wall at the south-east corner.
    a, b = (-167.6, -74.2), (-166.75, -72.1)
    for s in (-.18, .18):
        k.poly('exposed', [(a[0] + s, -24, a[1]), (b[0] + s, -24, b[1]), (b[0] + s, -13.4, b[1]), (a[0] + s, -11.4, a[1])])
    k.quad('exposed', (a[0] - .18, -11.4, a[1]), (b[0] - .18, -13.4, b[1]), (b[0] + .18, -13.4, b[1]), (a[0] + .18, -11.4, a[1]))
    k.quad('exposed', (b[0] - .18, -24, b[1]), (b[0] + .18, -24, b[1]), (b[0] + .18, -13.4, b[1]), (b[0] - .18, -13.4, b[1]))
    k.walk.wall([(a[0] - .2, a[1]), (b[0] - .2, b[1]), (b[0] + .2, b[1]), (a[0] + .2, a[1])], -14)
    # Roof garden: a row of small glass pyramids between paths.
    for i in range(7):
        t = i / 6
        x, z = -183.4 + 10.6 * t, -114 + 23.4 * t
        k.box('panel_grey', x - 1.3, x + 1.3, ROOF, ROOF + .3, z - 1.3, z + 1.3, skip='b')
        c = [(x - 1.1, z - 1.1), (x + 1.1, z - 1.1), (x + 1.1, z + 1.1), (x - 1.1, z + 1.1)]
        for (p, q), (u, v) in zip(c, c[1:] + c[:1]):
            k.poly('glass_film', [(u, ROOF + .3, v), (p, ROOF + .3, q), (x, ROOF + 1.25, z)])
    for d in (-3.2, 3.2):
        q = lambda t, e: (-183.4 + 10.6 * t + e * .91, -114 + 23.4 * t - e * .41)
        k.sheet('roofdeck', [q(-.1, d - .6), q(1.1, d - .6), q(1.1, d + .6), q(-.1, d + .6)], ROOF + .03)
    for x, z, w, d, h in ((-172.6, -79, 3., 2.6, 2.2), (-176, -81.6, 2.4, 3.6, 1.8), (-178.8, -86, 1.8, 5.6, 1.6), (-187.4, -103, 1.6, 9, 1.2)):
        k.box('alu', x - w / 2, x + w / 2, ROOF, ROOF + h, z - d / 2, z + d / 2, skip='b')


def p_entrance(k):
    """Lower wing at the student yard: concrete stair, glazed hall under a deep canopy, coffee shop."""
    y = -20.5
    tower = [(-195.6, -129.2), (-187, -132.2), (-183.6, -121.2), (-192.6, -118.4)]
    for i, (fr, L) in enumerate(edges(tower)):
        holes = [(L * .5 - .5, L * .5 + .5, y + 1.2, HALL + 3.6)] if i == 0 else []
        k.wall('exposed', fr, 0, L, y - 5, HALL + 4.6, holes, cell=4.)
        for h in holes:
            reveal(k, fr, *h, -.25, 'exposed')
            glazing(k, fr, *h, 1, [h[2] + j * 1.4 for j in range(1, 6)], -.25, 'glass_teal', 'alu', .05, .05)
    k.sheet('roofdeck', tower, HALL + 4.5)
    hall = [(-187, -132.2), (-177.2, -121.9), (-183.6, -121.2)]
    k.sheet('roofdeck', [(-187, -132.2), (-176.4, -122.3), (-177.5, -120.6), (-184, -119.8)], HALL)
    fr = frame(-177.2, -121.9, -9.8, -10.3)          # x runs north-west along the front
    L = math.hypot(9.8, 10.3)
    glazing(k, fr, .3, 8.4, y, HALL - 1.1, 6, (y + 2.5,), -1.3, 'glass', 'alu', .08, .09, 2)
    k.wall('exposed', frame(fr(8.4, 0, -1.3)[0], fr(8.4, 0, -1.3)[2], -9.8, -10.3), 0, L - 8.4, y - 3, HALL - 1.1)
    k.bar('exposed', fr, -1.2, L + .6, HALL - 1.1, HALL + .35, -1.8, 1.7)
    for x in (.2, 5.4, 10.6):
        k.bar('exposed', fr, x - .22, x + .22, y - 1, HALL - 1.1, .6, 1.04)
    k.label(fr, '정보문화관 P   D7', 5.2, HALL - .36, 1.74, 6.6, .82, '#fbfaf4')
    # Coffee shop in the western part of the hall.
    k.bar('dark', fr, 9., L - .2, y + 2.55, y + 3.3, -1.3, -1.18)
    k.label(fr, '컴포즈커피', 11.5, y + 2.92, -1.12, 3.2, .52, '#ffcb2e', '#25221e')
    glazing(k, fr, 9.2, L - .6, y + .5, y + 2.5, 4, (), -1.26, 'glass', 'steel', .06, .06, 3)
    for s in range(8):
        a, b = 9.1 + s * .62, 9.1 + (s + 1) * .62
        k.quad('yellow' if s % 2 else 'cloth', fr(a, y + 2.6, -1.2), fr(b, y + 2.6, -1.2), fr(b, y + 2.1, -.2), fr(a, y + 2.1, -.2))
    k.walk.wall([(a, c) for a, _, c in (fr(-.2, 0, -1.4), fr(L + .4, 0, -1.4), fr(L + .4, 0, -4), fr(-.2, 0, -4))], HALL)
    for x in (.2, 5.4, 10.6):
        a, _, c = fr(x, 0, .82)
        k.walk.post(a, c, .3)


def q_hall(k):
    A = [(-230.5, -121), (-226, -132.5), (-204.5, -130), (-201.5, -119.8), (-212.5, -118.8), (-228.5, -112)]
    B = [(-213.6, -119), (-203.4, -118.8), (-190.3, -92.5), (-199.5, -88.5)]
    top = -12.6
    for pts in (A, B):
        for i, (fr, L) in enumerate(edges(pts)):
            if pts is B and i == 0:
                continue
            low = -23 if pts is B and i == 1 else -31
            n = max(1, round(L / 3.4))
            rows = [y for y in (-28.4, -24.8, -21.2, -17.6, -14.9) if y > low + 1.4][-3 if low > -30 else -5:]
            holes = [(L * (j + .5) / n - 1.1, L * (j + .5) / n + 1.1, y, y + (1.7 if y < -15 else 1.3)) for j in range(n) for y in rows] if L > 4 else []
            if pts is B and i == 1:                   # leave room for the porch
                holes = [h for h in holes if not (h[2] < -19 and 12.4 < (h[0] + h[1]) / 2 < 19.6)]
            k.wall('brickwall', fr, 0, L, low, top + .3, holes, cell=3.)
            for h in holes:
                reveal(k, fr, *h, -.2, 'brickwall')
                glazing(k, fr, *h, 2, (h[2] + .5,), -.2, 'glass', 'alu', .05, .06, 1)
                k.bar('exposed', fr, h[0] - .1, h[1] + .1, h[2] - .14, h[2], -.05, .08)
            k.bar('exposed', fr, -.05, L + .05, top - .15, top + .5, -.35, .08)
        parapet(k, pts, top, .45, .35, 'exposed', 'roofgreen')
    k.lathe('exposed', -227, -125, [(2.4, top), (2.4, top + 2.6), (2., top + 2.6), (2., top)], 24)
    k.box('exposed', -228.4, -213, top, top + .7, -119.6, -117.6, skip='b')
    # Porch: a raw concrete frame with the letter Q on its lintel.
    fr = edges(B)[1][0]
    y, a, b = -21.7, 13, 19
    k.bar('exposed', fr, a, a + .5, y - 1, y + 3.1, 0, 2.7)
    k.bar('exposed', fr, b - .5, b, y - 1, y + 3.1, 0, 2.7)
    k.bar('exposed', fr, a, b, y + 2.75, y + 3.5, 0, 2.7)
    glazing(k, fr, a + .5, b - .5, y, y + 2.75, 4, (y + 2.15,), 1.1, 'glass', 'alu', .1, .1, 2)
    k.bar('granite', fr, a - .4, b + .4, y - 1, y + .06, 0, 3.4)
    k.label(fr, 'Q', a + 1.7, y + 3.92, 2.6, .8, .9, '#56534e')
    board(k, fr, b + .1, y, 3.3, '정보문화관(Q)')
    q = [fr(x, 0, d) for x, d in ((a, 0), (b, 0), (b, 1.2), (a, 1.2))]
    k.walk.wall([(u, w) for u, _, w in q], y + 3.4)
    for x in (a + .25, b - .25):
        u, _, w = fr(x, 0, 2.3)
        k.walk.post(u, w, .32, y + 3)


def build():
    k = Kit()
    p_hall(k)
    p_entrance(k)
    q_hall(k)
    k.walk.wall(BODY, ROOF)
    k.walk.wall([(-195.6, -129.2), (-187, -132.2), (-184.6, -124.6), (-183.6, -121.2), (-192.6, -118.4)], HALL + 4.5)
    k.walk.wall(FOOT['q'], -12)
    k.walk.draw('building', FOOT['p'])
    k.walk.draw('building', FOOT['q'])
    return k
