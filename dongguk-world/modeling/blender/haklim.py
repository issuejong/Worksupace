"""Hakrimgwan (1973), the gymnasium (1974), Geumganggwan (1978), Banyagwan (2013) and Myeongsimgwan (2014).
Plans from the aerial view, fronts from the school photographs. Sides that no photograph shows, among them the
outside of the gymnasium, are estimates."""
import math

from facade import curtain, edges, glazing, pane, parapet, reveal
from kit import Kit, frame
from layout import FOOT

Y0, PITCH = -21.9, 3.62
TOP = Y0 + 5 * PITCH + .3


def grid(k, fr, L, low, n, first=0, floors=5):
    """Sand-coloured frame: piers, two spandrel bands per floor and paired windows."""
    w = L / n
    holes = [(j * w + .42, (j + 1) * w - .42, Y0 + f * PITCH + 1.05, Y0 + f * PITCH + 2.75) for j in range(n) for f in range(first, floors)]
    k.wall('sandpanel', fr, 0, L, low, TOP, holes, cell=5.)
    for a, b, c, d in holes:
        reveal(k, fr, a, b, c, d, -.3, 'sandpanel')
        glazing(k, fr, a, b, c, d, max(2, round((b - a) / 1.)), (d - .55,), -.3, 'glass_film', 'alu', .06, .07, 1)
        k.bar('sandpanel', fr, (a + b) / 2 - .14, (a + b) / 2 + .14, c, d, -.3, .0)
    for j in range(n + 1):
        x = min(max(j * w, .28), L - .28)
        k.bar('sandpanel', fr, x - .28, x + .28, low, TOP, 0, .34)
    for f in range(first, floors + 1):
        y = Y0 + f * PITCH
        k.bar('sandpanel', fr, 0, L, y + .55, y + .72, 0, .16)
        k.bar('sandpanel', fr, 0, L, y - .5, y - .36, 0, .12)
    k.bar('sandpanel', fr, -.1, L + .1, TOP - .05, TOP + .75, -.4, .36)


def haklim(k):
    pts = FOOT['haklim']
    blocks = [[(-143.5, -218), (-124, -218), (-124, -197.5), (-143.5, -197.5)], [(-124, -210), (-71.5, -210), (-71.5, -199), (-124, -199)], [(-71.5, -219.5), (-52.5, -219.5), (-52.5, -199.4), (-71.5, -199.4)]]
    for b, body in enumerate(blocks):
        for i, (fr, L) in enumerate(edges(body)):
            south = i == 2
            if b == 1:
                if i in (1, 3):
                    continue
                if not south:
                    grid(k, fr, L, -34, 11, -2)
                    continue
                # South front; x runs east from x = -124. The glazed middle sits behind the canopy.
                m0, m1 = 20.6, 30.4
                grid(k, fr, m0, Y0 - 1, 4)
                g = frame(*[fr(m1, 0, 0)[q] for q in (0, 2)], 1, 0)
                grid(k, g, L - m1, Y0 - 1, 4)
                for a, c in ((m0 + .3, (m0 + m1) / 2 - .35), ((m0 + m1) / 2 + .35, m1 - .3)):
                    curtain(k, fr, a, c, Y0 + 4.1, TOP - .5, 1.12, 1.22, .06, 'glass_teal', 'alu', .06, .08, 1)
                k.wall('sandpanel', fr, m0, m1, Y0 - 1, TOP)
                for x in (m0, (m0 + m1) / 2, m1):
                    k.bar('sandpanel', fr, x - .32, x + .32, Y0 - 1, TOP, 0, .5)
                k.bar('sandpanel', fr, m0, m1, TOP - .5, TOP + .75, -.4, .5)
                glazing(k, fr, m0 + .4, m1 - .4, Y0, Y0 + 3., 8, (Y0 + 2.4,), .05, 'glass', 'alu', .09, .08, 2)
                # Canopy with a deep fascia on square piers.
                a, c = m0 - 1., m1 + 1.
                k.bar('sandpanel', fr, a, c, Y0 + 3.35, Y0 + 4.35, .3, 8.2)
                k.bar('roofgreen', fr, a + .3, c - .3, Y0 + 4.3, Y0 + 4.37, .5, 7.9)
                for x in (a + .7, c - .7):
                    for d in (7.2,):
                        k.bar('sandpanel', fr, x - .42, x + .42, Y0 - .5, Y0 + 3.35, d - .42, d + .42)
                        p, _, q = fr(x, 0, d)
                        k.walk.post(p, q, .55, Y0 + 4)
                k.label(fr, '학림관', (m0 + m1) / 2, Y0 + 3.86, 8.26, 2.6, .55, '#4b443c')
                k.bar('granite', fr, m0, m1, Y0 - .5, Y0 + .12, 0, 2.2)
            else:
                n = max(2, round(L / 4.8))
                if south or i == (3 if b == 0 else 1):
                    # Ends towards the road wear a wide strip of green glass.
                    s = 6.4 if south else 5.
                    a = (L - s - .6 if b == 2 else .6) if south else .8
                    grid(k, fr, L, Y0 - 9 if not south else Y0 - 1, n, 0 if south else -1)
                    k.bar('sandpanel', fr, a - .3, a + s + .3, Y0 - .5, TOP, .3, .44)
                    curtain(k, fr, a, a + s, Y0 + .4, TOP - .3, 1.1, 1.22, .5, 'glass_teal', 'alu', .06, .08, 1)
                else:
                    grid(k, fr, L, -34, n, -2)
        parapet(k, body, TOP, .65, .4, 'sandpanel', 'roofgreen' if b == 0 else 'roofleaf')
    # Lift tower with a glazed face, small roof pergola and lower wings behind.
    for x0, x1, z0, z1, h, glass in ((-101.6, -93.4, -213.4, -203.2, 5.8, True), (-124, -115.4, -207, -199, 2.9, False), (-80.6, -71.5, -207.4, -199, 2.9, False)):
        k.box('sandpanel', x0, x1, TOP, TOP + h, z0, z1, skip='b')
        k.sheet('roofwhite', [(x0 + .3, z0 + .3), (x1 - .3, z0 + .3), (x1 - .3, z1 - .3), (x0 + .3, z1 - .3)], TOP + h + .01)
        if glass:
            for fr, l in ((frame(x0, z1, 1, 0), x1 - x0), (frame(x0, z0, 0, 1), z1 - z0), (frame(x1, z1, 0, -1), z1 - z0)):
                curtain(k, fr, .35, l - .35, TOP + .7, TOP + h - .35, 1.2, 1.2, .06, 'glass_teal', 'alu', .06, .07, 1)
    for i in range(7):
        k.box('plank', -88 + i * .7, -87.8 + i * .7, TOP + 2.5, TOP + 2.62, -206.4, -202.4)
    for x in (-88, -83.8):
        for z in (-206, -202.8):
            k.box('plank', x - .08, x + .08, TOP, TOP + 2.5, z - .08, z + .08, skip='tb')
    for x, z in ((-108, -205), (-104.6, -205), (-111.4, -205), (-66, -205), (-61, -205), (-66, -213), (-58, -217)):
        k.box('alu', x - 1.2, x + 1.2, TOP, TOP + 1.2, z - .7, z + .7, skip='b')
    k.box('roofgreen', -163, -143.6, -26.5, -18.2, -214.6, -203.4, skip='b')     # workshop beside the slope
    k.walk.wall(pts, TOP)
    k.walk.block(-163, -143.5, -214.6, -203.4, -18)
    k.walk.draw('building', pts)


def gym(k):
    """Hall under one shallow vault that runs north to south."""
    x0, x1, z0, z1 = -63.5, -26.2, -192, -146
    eave, crown = -11.6, -7.0
    for i, (fr, L) in enumerate(edges([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])):
        side = i in (1, 3)
        n = round(L / 5.2)
        w = L / n
        low = -34 if i == 1 else -24
        holes = [(j * w + .5, (j + 1) * w - .5, eave - 2.3, eave - .9) for j in range(n)] if side else [(j * w + .6, (j + 1) * w - .6, eave - 3.6, eave - 2.2) for j in range(n)]
        door = i == 3
        if door:
            holes.append((L - 9.4, L - 5.4, -21.9, -18.7))
        k.wall('whitewall', fr, 0, L, low, eave, holes, cell=5.)
        for h in holes:
            reveal(k, fr, *h, -.2, 'whitewall')
            glazing(k, fr, *h, max(2, round((h[1] - h[0]) / 1.1)), (), -.2, 'glass_teal' if h[2] > -16 else 'glass', 'alu', .06, .07, 1)
        for j in range(n + 1):
            x = min(max(j * w, .3), L - .3)
            k.bar('whitewall', fr, x - .3, x + .3, low, eave, 0, .45)
        if door:
            k.bar('exposed', fr, L - 10.2, L - 4.6, -18.5, -18.2, 0, 2.2)
            k.label(fr, '체육관', L - 7.4, -17.55, .5, 2.4, .7, '#3b4448')
        k.bar('exposed', fr, 0, L, -17.6, -17.3, 0, .5)
    n = 18
    xm, half = (x0 + x1) / 2, (x1 - x0) / 2 + .7
    R = (half**2 + (crown - eave)**2) / 2 / (crown - eave)
    P = lambda t: (xm + half * t, crown - R + math.sqrt(R * R - (half * t)**2))
    za, zb = z0 + 3.6, z1 - 3.6
    for i in range(n):
        (a, y), (b, h) = P(-1 + 2 * i / n), P(-1 + 2 * (i + 1) / n)
        k.quad('ribbed', (a, y, zb), (b, h, zb), (b, h, za), (a, y, za))
        for z, s in ((za, 1), (zb, -1)):
            q = [(a, eave - .1, z), (b, eave - .1, z), (b, h, z), (a, y, z)]
            k.quad('whitewall', *(q if s < 0 else q[::-1]))
    for z0_, z1_ in ((z0, za), (zb, z1)):
        k.box('whitewall', x0, x1, eave - .2, eave + .35, z0_, z1_, skip='b')
        k.sheet('roofgreen', [(x0 + .4, z0_ + .3), (x1 - .4, z0_ + .3), (x1 - .4, z1_ - .3), (x0 + .4, z1_ - .3)], eave + .36)
    for i in range(7):
        z = za + 4 + i * (zb - za - 8) / 6
        k.lathe('alu', xm, z, [(.7, crown - .1), (.7, crown + .5), (1., crown + .6), (0, crown + 1.)], 12)
    k.walk.wall([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], crown)
    k.walk.draw('building', [(x0, z0), (x1, z0), (x1, z1), (x0, z1)])


def geumgang(k):
    pts = [(-59.5, -142.6), (-25, -145), (-23.8, -125), (-31.5, -125), (-32, -132.3), (-57, -131.5)]
    top, y = -7.6, -20.6
    for i, (fr, L) in enumerate(edges(pts)):
        n = max(1, round(L / 3.9))
        holes = [(L * (j + .5) / n - 1.3, L * (j + .5) / n + 1.3, y + f, y + f + (1.9 if f < 2 else 1.6)) for j in range(n) for f in (1.0, 4.4, 7.7, 10.6)] if L > 5 else []
        if i == 5:
            holes = [h for h in holes if h[2] > -15.5]
        k.wall('ivorytile', fr, 0, L, -30, top, holes, cell=4.)
        k.bar('mint', fr, 0, L, -30, y + .9, 0, .03)
        for h in holes:
            reveal(k, fr, *h, -.18, 'ivorytile')
            glazing(k, fr, *h, 3, (h[3] - .5,) if h[2] < y + 2 else (), -.18, 'glass_film', 'steel', .06, .06, 1)
        k.bar('ivorytile', fr, -.05, L + .05, top - .1, top + .5, -.3, .1)
    parapet(k, pts, top, .45, .3, 'ivorytile', 'roofleaf')
    for i in range(6):
        k.box('plank', -47.4 + i * 1.9, -46.2 + i * 1.9, top, top + .5, -140.6 + i * .6, -137.4 + i * .6, skip='b')
    # Entrance at the west end, off the path beside the gymnasium.
    fr, L = edges(pts)[5]
    g = -14.6
    k.bar('mint', fr, 1.6, 7.2, g + 2.9, g + 3.7, 0, 2.2)
    glazing(k, fr, 2.6, 6.2, g, g + 2.8, 3, (g + 2.2,), .04, 'glass', 'steel', .08, .08)
    k.bar('darkgranite', fr, 6.3, 7., g - .4, g + 2.9, 0, .5)
    k.bar('granite', fr, 1.8, 7., g - 1.5, g + .06, 0, 1.7)
    k.label(fr, '금강관', 6.65, g + 1.9, .54, .5, .24, '#cfd4c4')
    k.walk.wall(pts, top)
    k.walk.draw('building', pts)


def banya(k):
    """Seen from the street in the east: a granite base, set-back floors over a red soffit and a dark attic."""
    street = -32.2
    base = [(-19, -219), (-4, -219), (-4, -197), (-18, -197), (-18, -205), (-19, -205)]
    body = [(-35, -230), (-19, -230), (-6.4, -217.6), (-6.4, -203.5), (-18, -203.5), (-18, -206), (-35, -206)]
    for pts, low, top, rows, part in ((base, -36, street + 4.7, (), 'b'), (body, -36, street + 16.6, (7.3, 11.4), 'u')):
        for i, (fr, L) in enumerate(edges(pts)):
            n = max(1, round(L / 3.6))
            holes = [(L * (j + .5) / n - .95, L * (j + .5) / n + .95, street + f, street + f + 2.5) for j in range(n) for f in rows] if L > 4 else []
            k.wall('whitestone', fr, 0, L, low, top, holes, cell=4.)
            for h in holes:
                reveal(k, fr, *h, -.2, 'whitestone')
                glazing(k, fr, *h, 2, (h[2] + .7,), -.2, 'glass_teal', 'steel', .06, .07, 1)
        parapet(k, pts, top - .1, .5, .3, 'whitestone', 'roofdeck')
    k.box('redpanel', -18, -4.6, street + 5.0, street + 5.2, -218, -198, skip='')
    glazing(k, frame(-6.36, -203.6, 0, -1), 0, 13.8, street + 5.2, street + 6.9, 9, (), .02, 'glass', 'steel', .06, .06, 3)
    k.box('darkgranite', -33, -10.4, street + 16.6, street + 19.8, -226, -208, skip='b')
    fr = frame(-4, -197, 0, -1)                        # street front, x runs north
    k.bar('darkgranite', fr, 7.6, 13.6, street - .6, street + 4.7, 0, .16)
    k.bar('dark', fr, 8.7, 12.5, street, street + 3.4, .12, .18)
    for i in range(9):
        for a in (6.2, 13.7):
            k.bar('plank', fr, a + i * .15, a + .07 + i * .15, street - .4, street + 4.6, .02, .14)
    k.label(fr, '동국대학교 DUICA', 10.6, street + 4.06, .22, 4.4, .5, '#f1f1ee')
    glazing(k, fr, 1.6, 5.4, street + 1.9, street + 3.2, 3, (), .03, 'glass', 'steel', .07, .07)
    glazing(k, fr, 16.2, 17.8, street + 1.1, street + 3.7, 1, (street + 1.8,), .03, 'glass', 'steel', .07, .07)
    # The small yellow hall to the north, beyond timber steps.
    pts = [(-14.6, -233), (-5.2, -231.4), (-4., -224), (-13.6, -224.4)]
    top = street + 8.6
    for i, (fr, L) in enumerate(edges(pts)):
        big = i in (1, 2)
        holes = [(.8, L - .8, street + 2.8, street + 5.0), (1.8, L - 1.6, street + 6.5, street + 7.3)] if big else [(1.2, 2.8, street + 3.2, street + 4.8)]
        k.wall('yellowtile', fr, 0, L, -36, top, holes, cell=3.)
        for h in holes:
            reveal(k, fr, *h, -.16, 'rosy')
            glazing(k, fr, *h, max(2, round((h[1] - h[0]) / 1.05)), (h[2] + .6,) if h[3] - h[2] > 1.4 else (), -.16, 'glass', 'steel', .06, .06, 1)
            for a, b, c, d in ((h[0] - .12, h[1] + .12, h[2] - .12, h[2]), (h[0] - .12, h[1] + .12, h[3], h[3] + .12)):
                k.bar('rosy', fr, a, b, c, d, -.05, .06)
        k.bar('dark', fr, -.05, L + .05, street + 1.6, street + 1.75, 0, .1)
        k.bar('dark', fr, -.05, L + .05, top - .05, top + .16, -.3, .16)
    k.sheet('roofdeck', pts, top)
    k.sign('명심관', (-3.98 + .1, street + 5.7, -227.4), 90, 2., .46, '#6b5a3c')
    for i in range(24):
        k.box('plank', -4.6 - i * .55, -4. - i * .55, street - 1, street + .17 * (i + 1), -223.4, -219.8, skip='b')
    for q, name in ((base, 'b'), (body, 'u'), (pts, 'm')):
        k.walk.wall(q, street + 16)
        k.walk.draw('building', q)


def build():
    k = Kit()
    haklim(k)
    gym(k)
    geumgang(k)
    banya(k)
    return k
