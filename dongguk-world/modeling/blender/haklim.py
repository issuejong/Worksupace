"""Hakrimgwan (1973), the gymnasium (1974), Geumganggwan (1978), Banyagwan (2013) and Myeongsimgwan (2014).
Plans from the aerial view, fronts from the school photographs. Sides that no photograph shows, among them the
outside of the gymnasium, are estimates."""
import math

from facade import curtain, edges, glazing, pane, parapet, reveal
from kit import Kit, frame
from layout import FOOT
from outdoor import emblem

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
            elif b == 0 and i == 3:                  # plain tiles towards Gyesan hall A, one window a floor
                holes = [(14.6, 16.4, Y0 + f * PITCH + 1.2, Y0 + f * PITCH + 2.6) for f in range(1, 5)]
                k.wall('tilewall', fr, 0, L, -34, TOP + .7, holes, cell=5.2)
                for h in holes:
                    reveal(k, fr, *h, -.14, 'tilewall')
                    glazing(k, fr, *h, 2, (), -.14, 'glass_teal', 'alu', .05, .06)
            else:
                n = max(2, round(L / 4.8))
                if south or b == 2 and i == 1:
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
    k.walk.wall(pts, TOP)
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
    """Dormitory of the sports teams. Its door stands in the corner of the southern yard, next to the short wing."""
    pts = [(-59.5, -142.6), (-25, -145), (-23.8, -125), (-31.5, -125), (-32, -132.3), (-57, -131.5)]
    top, y, g, band = -7.6, -20.6, -17.4, -13.9
    for i, (fr, L) in enumerate(edges(pts)):
        n = max(1, round(L / 3.9))
        yard = i in (3, 4)
        spots = [L * (j + .5) / n for j in range(n)] if L > 5 else []
        if i == 4:
            spots = [2.2 + j * 4. for j in range(5)]
        rows = [f for f in (1.0, 4.4, 7.7, 10.6) if not (yard and f < 2) and not (i == 5 and y + f < -15.5)]
        holes = [(x - 1.45, x + 1.45, y + f, y + f + (1.9 if f < 5 else 1.6)) for x in spots for f in rows]
        k.wall('mint', fr, 0, L, -30, band, [h for h in holes if h[3] < band], cell=4.)
        k.wall('ivorytile', fr, 0, L, band, top, [h for h in holes if h[2] > band] + ([(21.4, 23.4, -12.6, -11.)] if i == 4 else []), cell=4.)
        for h in holes + ([(21.4, 23.4, -12.6, -11.)] if i == 4 else []):
            wall = 'mint' if h[3] < band else 'ivorytile'
            reveal(k, fr, *h, -.18, wall)
            glazing(k, fr, *h, 3, (h[3] - .5,) if h[2] < -14 else (), -.18, 'glass_film', 'steel', .06, .06, 1)
        k.bar('ivorytile', fr, -.05, L + .05, top - .1, top + .5, -.3, .1)
        if i != 4:
            continue
        for j in range(6):                            # flat piers of the ground floor
            k.bar('mint', fr, max(0, .2 + j * 4 - .25), .2 + j * 4 + .25, -20, band, 0, .16)
        k.bar('exposed', fr, 18.2, L, g + 2.95, g + 3.8, 0, 2.3)
        k.bar('dark', fr, 20.5, L - .1, g, g + 2.95, .005, .02)
        glazing(k, fr, 21.2, L - .2, g, g + 2.8, 4, (g + 2.15,), .05, 'glass', 'steel', .07, .07)
        k.bar('darkgranite', fr, 20.2, 20.9, g - .3, g + 2.95, 0, .5)
        k.label(fr, '금|강|관', 20.55, g + 1.9, .53, .34, 1.1, '#8fae7c')
        for s in range(2):
            k.bar('granite', fr, 19.4 - s * .1, L, g - .6, g + .3 - s * .15, 0, 1.9 + s * .35)
        for x in (19.9, 24.4):                       # small guardian beasts
            k.bar('oldstone', fr, x - .16, x + .16, g + .3, g + .72, 1.1, 1.55, back=True)
            k.bar('oldstone', fr, x - .13, x + .13, g + .66, g + .92, 1.32, 1.6, back=True)
    parapet(k, pts, top, .45, .3, 'ivorytile', 'roofleaf')
    for i in range(6):
        k.box('plank', -47.4 + i * 1.9, -46.2 + i * 1.9, top, top + .5, -140.6 + i * .6, -137.4 + i * .6, skip='b')
    k.walk.wall(pts, top)
    k.walk.draw('building', pts)


def banya(k):
    """Seen from the street in the east: a tall granite base that levels the slope, a set-back storey under a red
    soffit, two floors of windows over it on the left and a terrace with the name of the university on the right."""
    foot, deck, block, roof = -36.2, -29., -25.2, -17.3
    base, body = [(-18, -219.5), (-3, -219.5), (-3, -197.3), (-18, -197.3)], [(-34.5, -229.5), (-18, -229.5), (-18, -205), (-34.5, -205)]
    front = [(-18, -214), (-6, -214), (-6, -197.3), (-18, -197.3)]
    for i, (fr, L) in enumerate(edges(base)):          # x runs north along the street
        holes = [(3., 7.4, foot + 4.6, foot + 6.), (14.8, 16.6, foot + 3.6, foot + 6.1), (8.9, 13.3, foot - .6, foot + 6.2), (19.2, 22., foot - 1.6, foot + 3.6)] if i == 1 else []
        k.wall('whitestone', fr, 0, L, -40, deck, holes, cell=4.)
        if i != 1:
            continue
        for h in holes[:2]:
            reveal(k, fr, *h, -.2, 'charcoal')
            glazing(k, fr, *h, 1 if h[1] - h[0] < 2 else 3, (), -.2, 'glass', 'steel', .09, .07)
        k.bar('charcoal', fr, 8.2, 8.9, foot - 1.2, deck + .1, -.2, .22)
        k.bar('charcoal', fr, 13.3, 14., foot - 1.6, deck + .1, -.2, .22)
        k.bar('charcoal', fr, 8.2, 14., foot + 6.2, deck + .1, -.2, .22)
        for q in range(7):                             # timber fins on both sides of the portal
            for x in (7.55 + q * .09, 14.02 + q * .05):
                k.bar('plank', fr, x, x + .035, foot - .9, deck, .02, .2)
        k.label(fr, '동국대학교 DUICA', 10.7, foot + 6.72, .25, 3.6, .46, '#f1f1ee')
        emblem(k, fr, 13., foot + 6.72, .3, .26)
        reveal(k, fr, 8.9, 13.3, foot - .6, foot + 6.2, -4., 'charcoal')
        for q in range(16):                            # steps inside the portal
            k.bar('charcoal', fr, 8.9, 13.3, foot - 1.2, foot - .3 + q * .17, -4., -.1 - q * .2)
        k.bar('dark', fr, 8.9, 13.3, foot + 2.2, foot + 6.2, -4., -3.9)
        glazing(k, fr, 9.6, 12.6, foot + 2.3, foot + 4.9, 3, (), -3.86, 'glass_lit', 'steel', .08, .06)
        reveal(k, fr, *holes[3], -3., 'redpanel')
        k.bar('dark', fr, 19.2, 22., foot - 1.6, foot + 3.6, -3., -2.9)
    k.sheet('roofdeck', base, deck)
    for i, (fr, L) in enumerate(edges(front)):         # upper block over the recessed storey
        n = max(1, round(L / 4.1))
        holes = [(L * (j + .5) / n - w / 2, L * (j + .5) / n + w / 2, y, y + 2.3) for j in range(n) for y, w in ((block + 1., 1.9), (block + 4.6, 2.2)) if i != 3]
        k.wall('greystone', fr, 0, L, block, roof, holes, cell=4.)
        for h in holes:
            reveal(k, fr, *h, -.2, 'greystone')
            glazing(k, fr, *h, 2, (h[2] + .6,), -.2, 'glass_teal', 'steel', .07, .07, 1)
        g = frame(*[fr(0, 0, -1.6)[q] for q in (0, 2)], *[fr(1, 0, 0)[q] - fr(0, 0, 0)[q] for q in (0, 2)])
        if i != 3:
            glazing(k, g, 1.6, L - 1.6, deck, block, max(2, round(L / 1.4)), (deck + 2.6,), 0, 'glass', 'steel', .06, .06, 3)
    k.sheet('redpanel', front, block)
    parapet(k, front, roof, .5, .3, 'greystone', 'roofleaf')
    k.quad('glass_film', (-3.1, deck, -219.4), (-3.1, deck, -197.4), (-3.1, deck + 1.1, -197.4), (-3.1, deck + 1.1, -219.4))
    k.box('alu', -3.16, -3.04, deck + 1.1, deck + 1.16, -219.4, -197.4)
    # Terrace on the right with its wall, letters and pergola.
    k.box('greystone', -18, -3.6, block - .4, block + 2.2, -219.3, -214, skip='')
    fr = frame(-3.55, -214, 0, -1)
    k.label(fr, 'dongguk', 2., block + 3.5, .02, 2.9, .72, '#f4f3ef')
    k.label(fr, 'UNIVERSITY', 2., block + 2.8, .02, 2.9, .44, '#f4f3ef')
    emblem(k, fr, 4.3, block + 3.1, .62, .06)
    for i in range(10):
        k.box('steel', -17 + i * 1.2, -16.9 + i * 1.2, block + 4.7, block + 4.8, -219, -214.4)
    for x in (-16.8, -6.4):
        for z in (-218.8, -214.8):
            k.box('steel', x - .06, x + .06, block + 2.2, block + 4.7, z - .06, z + .06, skip='tb')
    # Rear body towards the slope, dark top floor and stair head.
    for i, (fr, L) in enumerate(edges(body)):
        n = max(1, round(L / 4.))
        holes = [(L * (j + .5) / n - 1., L * (j + .5) / n + 1., y, y + 2.2) for j in range(n) for y in (-28., -24.2, -20.4)]
        k.wall('greystone', fr, 0, L, -38, roof + .2, holes, cell=5.)
        for h in holes:
            reveal(k, fr, *h, -.2, 'greystone')
            glazing(k, fr, *h, 2, (h[2] + .6,), -.2, 'glass_teal', 'steel', .06, .07, 1)
    parapet(k, body, roof + .1, .5, .3, 'greystone', 'roofdeck')
    k.box('charcoal', -26, -9.4, roof, roof + 2.9, -212, -199.4, skip='b')
    k.box('whitewall', -21, -14, roof + 2.9, roof + 4.4, -209.5, -202, skip='b')
    for q, top in ((base, deck), (front, roof), (body, roof)):
        k.walk.wall(q, top)
        k.walk.draw('building', q)
    myeongsim(k)


def myeongsim(k):
    """Small yellow hall beyond the timber steps: window bands with rosy frames that turn the cut corner."""
    y, pts = -37.4, FOOT['myeongsim']
    top = y + 9.
    for i, (fr, L) in enumerate(edges(pts)):
        band, high = (.5, L - .5, y + 2.9, y + 5.1), None
        if i == 1:                                     # along the street; x starts at the northern end
            band, high = (3.2, L - .05, y + 2.9, y + 5.1), [(1.4, 6.4, y + 5.7, y + 8.2), (L - 2.6, L - .05, y + 6.6, y + 7.4)]
        elif i == 2:
            band, high = (.05, L - .4, y + 2.9, y + 5.1), [(.05, L - .4, y + 6.6, y + 7.4)]
        elif i in (0, 4):
            band = (1.2, 2.8, y + 3.4, y + 5.)
        holes = [band] + (high or [])
        k.wall('yellowtile', fr, 0, L, y - 2.5, top, holes, cell=3.)
        for h in holes:
            slim = h[3] - h[2] < 1.
            reveal(k, fr, *h, -.16, 'redpanel' if slim else 'rosy')
            glazing(k, fr, *h, max(1, round((h[1] - h[0]) / 1.05)), () if slim else (h[2] + .6,), -.16, 'glass', 'redpanel' if slim else 'steel', .06, .06, 1)
            for a, b, c, d in ((h[0] - .12, h[1] + .1, h[2] - .12, h[2]), (h[0] - .12, h[1] + .1, h[3], h[3] + .12)):
                k.bar('rosy', fr, a, b, c, d, -.05, .06)
        k.bar('charcoal', fr, -.05, L + .05, y + 1.95, y + 2.1, 0, .1)
        k.bar('redpanel', fr, -.05, L + .05, top - .05, top + .14, -.3, .16)
        for h in (.45, .85):
            k.bar('redpanel', fr, 0, L, top + h, top + h + .05, -.1, -.04, back=True)
        for j in range(int(L / 1.2) + 1):
            k.bar('redpanel', fr, j * 1.2, j * 1.2 + .05, top, top + .9, -.1, -.04, back=True)
        if i == 1:                                     # shutter of the garage and three small windows
            k.bar('charcoal', fr, 6.6, 10., y - .2, y + 1.7, .0, .03)
            for x in (1.2, 2.8, 4.4):
                glazing(k, fr, x, x + 1., y + .8, y + 1.5, 1, (), .02, 'glass', 'panel_white', .06, .05)
            k.label(fr, '동국대학교 DUICA', 6.4, y + 5.62, .3, 3., .42, '#f6f4ee')
            emblem(k, fr, 4.4, y + 5.6, .3, .3)
    k.sheet('roofdeck', pts, top)
    for i in range(24):                                # timber steps between both halls
        k.box('plank', -3.6 - i * .56, -3. - i * .56, y - 1, y + .17 * (i + 1), -223.6, -220, skip='b')
    for z in (-223.6, -220):
        k.tube('steel', [(-3.4, y + 1.1, z), (-17., y + 5.2, z)], .03, 5)
        for i in range(9):
            k.box('steel', -3.6 - i * 1.68, -3.55 - i * 1.68, y + .1 + i * .51, y + 1.1 + i * .51, z - .025, z + .025, skip='tb')
    k.walk.wall(pts, top)
    k.walk.draw('building', pts)


def build():
    k = Kit()
    haklim(k)
    gym(k)
    geumgang(k)
    banya(k)
    return k
