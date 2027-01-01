"""Law building with Manhae Hall on the east side of the plaza, and Dahyang Hall on the north.
Plans from the aerial view. Heights of the plaza fronts were computed from the photograph of 2022-07-01."""
from facade import curtain, edges, glazing, pane, parapet, punched, reveal
from kit import Kit, frame
from outdoor import emblem

LAW = [(51, -35), (72, -35), (72, -12.5), (108, -12.5), (108, 7), (87, 7), (87, 29), (51, 29)]
MANHAE = [(69.5, 29), (87, 29), (87, 76.5), (69.5, 76.5)]
NORTH = [(50.6, -39.6), (72.2, -39.6), (72.2, -35), (50.6, -35)]
ROOF, LOW = 19.0, 14.6
DAHYANG = [(-29.5, -57), (-20, -57), (-20, -64), (-8, -64), (-5, -57), (22, -56), (33, -52), (33, -45), (-5, -45), (-5, -46.5), (-19, -46.5), (-19, -47.6), (-29.5, -47.6)]
TOP = 7.3


def law_front(k):
    """Two window rows between piers, then two continuous ribbons of teal glass."""
    fr = frame(51, -35, 0, 1)
    L, bays = 64., 14
    p = L / bays
    openings = [(i * p + .48, (i + 1) * p - .48, a, b) for i in range(bays) for a, b in ((2.0, 4.3), (6.0, 8.5)) if not (a < 3 and i in (6, 7))]
    ribbons = [(1.1, L - 1.1, 10.2, 12.6), (1.1, L - 1.1, 14.4, 18.0)]
    k.wall('whitestone', fr, 0, L, .9, ROOF + .5, openings + ribbons + [(6 * p + .3, 8 * p - .3, 1.05, 4.3)], cell=4.)
    for a, b, c, d in openings:
        reveal(k, fr, a, b, c, d, -.38, 'whitestone')
        glazing(k, fr, a, b, c, d, 3, (c + .62,), -.38, 'glass_film' if c > 5 else 'glass_blind', 'alu', .05, .07)
    for a, b, c, d in ribbons:
        reveal(k, fr, a, b, c, d, -.26, 'whitestone')
        glazing(k, fr, a, b, c, d, 50, (c + (.62 if d < 13 else 1.05), *((d - .75,) if d > 13 else ())), -.26, 'glass_teal', 'alu', .045, .06, 1)
    for y in (4.95, 9.35, 13.3):
        k.bar('dressed', fr, 0, L, y, y + .07, -.02, .05)
    k.bar('whitestone', fr, -.1, L + .1, ROOF - .1, ROOF + .55, -.4, .22)
    # Doors, canopy on two columns, steps and ramps cut into the plinth.
    a, b = 6 * p + .3, 8 * p - .3
    glazing(k, fr, a, b, 1.05, 4.3, 6, (3.4,), -1.2, 'glass', 'alu', .07, .09)
    reveal(k, fr, a, b, 1.05, 4.3, -1.2, 'whitestone')
    k.bar('whitestone', fr, a - 1.6, b + 1.6, 4.45, 5.15, 0, 3.7)
    for x in (a - .9, b + .9):
        k.bar('whitestone', fr, x - .28, x + .28, 0, 4.45, 2.9, 3.46)
    k.bar('granite', fr, 0, a - .6, 0, 1.05, 0, 3.0)
    k.bar('granite', fr, b + .6, L, 0, 1.05, 0, 3.0)
    for i in range(6):
        k.bar('granite', fr, a - .6, b + .6, 0, 1.05 - i * .175, 0 if i == 0 else 1.6 + (i - 1) * .32, 1.6 + i * .32)
    for x0, x1 in ((.2, a - .8), (b + .8, L - .2)):
        for y in (1.55, 2.0):
            k.bar('alu', fr, x0, x1, y, y + .04, 2.86, 2.90)
        for i in range(int((x1 - x0) / 1.9) + 1):
            k.bar('alu', fr, x0 + i * 1.9, x0 + i * 1.9 + .04, 1.05, 2.0, 2.86, 2.90)


def law_rest(k):
    """Back of the law building after two school photographs: blue and teal bands under the roof letters on the east of
    the front block, a cream rear wing with small windows and slots at its end, a lower ochre wing on the north."""
    for i, (fr, L) in enumerate(edges(LAW)):
        (x0, z0), (x1, z1) = LAW[i], LAW[(i + 1) % len(LAW)]
        if x0 == x1 in (51, 87):                      # the front, and the side that Manhae Hall continues
            continue
        if x0 == x1 == 72:
            bands(k, fr, 0, L, -.9, ROOF - .5, 6)
            k.wall('whitestone', fr, 0, L, -5, -.9)
        elif x0 == x1 == 108:                         # closed end with two groups of slots
            slots = [(L * c + d, L * c + d + .34, a, b) for c in (.38, .58) for d in (-.95, -.17, .61) for a, b in ((2.2, 5.0), (7.6, 10.6), (13., 15.6))]
            k.wall('creamwall', fr, 0, L, -7.5, ROOF, slots, cell=5.)
            for h in slots:
                reveal(k, fr, *h, -.3, 'creamwall')
                pane(k, fr, *h, -.3, 'glass_film')
        else:
            low = -7.5 if max(x0, x1) > 73 else -.6
            m = max(1, round(L / 4.6))
            rows = [(1.6, 3.6), (5.7, 7.7), (9.8, 11.8), (13.9, 15.9)] + ([(-3.0, -1.)] if low < -5 else [])
            punched(k, fr, L, low, ROOF, [(L * (j + .5) / m - .95, L * (j + .5) / m + .95, a, b) for j in range(m) for a, b in rows], 'creamwall' if low < -5 else 'whitestone', -.25, 2, (.3,), 'glass_teal', 'steel', 'creamwall' if low < -5 else 'dressed')
        k.bar('whitestone', fr, 0, L, ROOF - .1, ROOF + .5, -.4, .14)
    # Glass stair at the inner corner, low wing towards the road, letters on the roof.
    for fr, L in ((frame(79, -15.8, 0, 1), 0), (frame(79, -15.8, -1, 0), 3.7), (frame(75.3, -15.8, 0, 1), 3.3), (frame(79, -12.5, 0, -1), 3.3)):
        if L:
            curtain(k, fr, 0, L, -4.5, ROOF + 1.6, 1.2, 1.6, 0, 'glass_teal', 'alu', .06, .07)
    k.box('roofgreen', 75.2, 79.1, ROOF + 1.6, ROOF + 1.8, -15.9, -12.4)
    for i, (fr, L) in enumerate(edges(NORTH)):
        if i == 2:
            continue
        m = max(1, round(L / 5.4))
        punched(k, fr, L, -5, LOW, [(L * (j + .5) / m - 1.1, L * (j + .5) / m + 1.1, a, a + 1.9) for j in range(m) for a in (2., 6., 10.)], 'whitestone' if i == 3 else 'ochrewall', -.25, 2, (.3,), 'glass_film', 'steel', 'dressed')
    parapet(k, NORTH, LOW, .5, .3, 'ochrewall', 'roofgreen')
    k.walk.wall(NORTH, LOW)
    fr = frame(71.7, -16, 0, -1)                       # read from the east; x runs north
    for j in range(8):
        k.bar('steel', fr, .1 + j * 2.1, .2 + j * 2.1, ROOF, ROOF + 4.1, -.5, -.42, back=True)
        k.tube('steel', [fr(.15 + j * 2.1, ROOF + 3.4, -.46), fr(.15 + j * 2.1, ROOF + .3, -2.2)], .04, 4)
    for y in (.9, 2.3, 4.05):
        k.bar('steel', fr, 0, 14.9, ROOF + y, ROOF + y + .07, -.5, -.42, back=True)
    k.label(fr, 'dongguk', 5.2, ROOF + 2.85, -.3, 9.4, 1.9, '#f3f3f0')
    k.label(fr, 'UNIVERSITY', 5.2, ROOF + 1.45, -.3, 9.4, 1.1, '#f3f3f0')
    emblem(k, fr, 12.4, ROOF + 2.5, 1.9, -.25)
    parapet(k, LAW, ROOF - .25, .7, .4, 'whitestone', 'roofleaf')
    # Glass roof of the atrium and the plant room above the joint with Manhae Hall.
    for s in (-1, 1):
        k.quad('glass_teal', *((75, ROOF + 1.7, -3), (75, ROOF + 1.7, 18), (75 + s * 4, ROOF + .2, 18), (75 + s * 4, ROOF + .2, -3))[::s])
        for i in range(15):
            z = -3 + i * 1.5
            k.tube('alu', [(75, ROOF + 1.74, z), (75 + s * 4, ROOF + .24, z)], .04, 4, cap=False)
    k.box('whitestone', 69, 82.5, ROOF - .3, ROOF + 3.6, 18, 28.5, skip='b')


def bands(k, fr, a, b, y0, y1, n, ledge=0.):
    """Glass front in floors: a blue spandrel under a teal window row, white ledges where ledge says how deep."""
    h, m = (y1 - y0) / n, max(2, round((b - a) / 1.25))
    for f in range(n):
        y = y0 + f * h
        pane(k, fr, a, b, y, y + .95, -.06, 'bluepanel')
        for j in range(m + 1):
            x = min(max(a + (b - a) * j / m, a + .03), b - .03)
            k.bar('alu', fr, x - .025, x + .025, y, y + .95, -.06, 0)
        glazing(k, fr, a, b, y + .95, y + h, m, (y + 1.55,), -.08, 'glass_teal', 'alu', .05, .07, 1)
        if ledge:
            k.bar('whitestone', fr, a, b, y - .14, y + .14, -.2, ledge)
            k.bar('alu', fr, a, b, y + 1.9, y + 1.95, 0, .06)


def manhae(k):
    """White frame, a deep concrete grid towards the hall and the garden, blue bands on the south above a recessed
    ground floor. South and west after the school photograph taken beside the bell pavilion."""
    low, n, h = -6.5, 5, (ROOF - 1.2) / 5
    for i, (fr, L) in enumerate(edges(MANHAE)):
        if i == 0:
            continue
        west, south = i == 3, i == 2
        if i == 1:                                    # runs on along the law building; x starts at the south
            fr, L = frame(87, 76.5, 0, -1), 69.5
        glazed = [(L - 5.6, L)] if west else [(0, L)] if south else [(0, 2.6)]
        under = [(2.6 + j * 6.7 + .75, 2.6 + j * 6.7 + 5.95, y, y + 1.65) for j in range(7) for y in ((-1.3,) if j > 2 else (-1.3, -4.1)) if 2.6 + j * 6.7 + 6.7 < L] if i == 1 else []
        k.wall('panel_grey' if i == 1 else 'whitestone', fr, 0, L, low if not south else -.35, 1.0, under, cell=4.)
        for q in under:                               # green windows of the lower floors between heavy piers
            reveal(k, fr, *q, -.4, 'panel_grey')
            glazing(k, fr, *q, 3, (q[2] + .5,), -.38, 'glass_teal', 'panel_white', .07, .07)
        if i == 1:
            for j in range(11):
                x = 2.6 + j * 6.7
                if x < L:
                    k.bar('panel_grey', fr, x - .42, x + .42, low - 1, ROOF - .5, -.6, .62)
        k.quad('whitestone', fr(0, 1., 0), fr(L, 1., 0), fr(L, 1., -.66), fr(0, 1., -.66))
        for a, b in ([(0, L - 5.6)] if west else [] if south else [(2.6, L)]):
            m = max(1, round((b - a) / 3.3))
            for j in range(m):
                u, v = a + (b - a) * j / m, a + (b - a) * (j + 1) / m
                for f in range(n):
                    y = 1.0 + f * h
                    glazing(k, fr, u + .2, v - .2, y + 1.0, y + h - .3, 2, (y + 1.5,), -.62, 'glass_film' if west else 'glass_teal', 'steel' if west else 'alu', .05, .07)
                    k.bar('whitestone', fr, u, v, y, y + 1.0, -.66, -.45)
                    k.bar('whitestone', fr, u, v, y + h - .3, y + h, -.66, .02)
                k.bar('whitestone', fr, u - .2, u + .2, 1.0, ROOF, -.66, .05)
        for a, b in glazed:
            bands(k, fr, a, b, 1.0, 1.0 + n * h, n, .55 if south else 0)
        if south:
            for x in (.55, L * .42, L * .58, L - 1.1):
                k.bar('whitestone', fr, x - .17, x + .17, 1.0, ROOF - .4, -.1, .62)
            # Recessed ground floor under a deep white edge.
            k.bar('whitestone', fr, -.3, L + .3, -.4, 1.0, -.4, .75)
            k.quad('soffit', fr(0, -.4, -3.2), fr(L, -.4, -3.2), fr(L, -.4, .1), fr(0, -.4, .1))
            holes = [(1.4, 8., -2.9, -1.4), (9.4, 15.6, -2.9, -1.4)]
            k.wall('whitestone', lambda x, y, d, f=fr: f(x, y, d - 3.2), 0, L, -6.5, -.3, holes)
            for q in holes:
                glazing(k, lambda x, y, d, f=fr: f(x, y, d - 3.2), *q, 5, (), -.12, 'glass', 'alu', .06, .07, 1)
            for x in (.5, L * .35, L * .65, L - .5):
                k.bar('whitestone', fr, x - .36, x + .36, -6.5, -.3, -1.05, -.33, back=True)
                p, _, q = fr(x, 0, -.7)
                k.walk.block(p - .38, p + .38, q - .38, q + .38, -.3)
            # Floor of dark flags on a granite kerb.
            k.quad('flagstone', fr(0, -4.46, -3.2), fr(L, -4.46, -3.2), fr(L, -4.46, .35), fr(0, -4.46, .35))
            k.bar('granite', fr, 0, L, -6.6, -4.45, .35, .62)
            k.tread(fr, 0, L, -3.15, .62, -4.45)
            for j in range(1, 6):                      # beams of the coffered ceiling
                k.bar('soffit', fr, L * j / 6 - .06, L * j / 6 + .06, -.52, -.38, -3.2, .1)
        k.bar('whitestone', fr, -.1, L + .1, ROOF - .5, ROOF + .5, -.7, .3)
        for x in (0, L):
            k.bar('whitestone', fr, max(0, x - .35), min(L, x + .35), low if not south else -.35, ROOF, -.7, .28 if not glazed or x == 0 and west else .06)
    parapet(k, MANHAE, ROOF - .25, .7, .4, 'whitestone', 'roofleaf')


def dahyang(k):
    for i, (fr, L) in enumerate(edges(DAHYANG)):
        (x0, z0), (x1, z1) = DAHYANG[i], DAHYANG[(i + 1) % len(DAHYANG)]
        box = max(x0, x1) <= -19 and max(z0, z1) > -58
        if box:                                              # glass pavilion with close horizontal fins
            glazing(k, fr, 0, L, -.1, TOP + .5, max(1, round(L / 1.5)), [2.95], -.05, 'glass_teal', 'alu', .06, .06, 1)
            for j in range(9):
                k.bar('alu', fr, -.15, L + .15, 3.05 + j * .52, 3.11 + j * .52, -.05, .24)
            continue
        south = min(z0, z1) >= -46.6
        low = -.4 if south else -7.5
        hole = (.5, L - .5, 3.2, 5.2) if L > 9 else None
        k.wall('whitestone', fr, 0, L, low, TOP + .45, [hole] if hole else [], cell=4.)
        if hole:
            reveal(k, fr, *hole, -.24, 'whitestone')
            glazing(k, fr, *hole, max(3, round(L / 1.35)), (3.75,), -.24, 'glass_film', 'alu', .05, .08, 2)
        for y in (1.1, 2.15, 6.2):
            k.bar('dressed', fr, 0, L, y, y + .035, -.02, .03)
        k.bar('alu', fr, 0, L, TOP + .40, TOP + .50, -.3, .06)
    parapet(k, DAHYANG, TOP, .45, .35, 'whitestone', 'roofbrown')
    for x, z, w, d in ((-13, -59, 3.2, 2.2), (-9, -53, 2.2, 3.4), (-16, -52, 2.4, 1.8)):
        k.box('alu', x - w / 2, x + w / 2, TOP, TOP + 1.5, z - d / 2, z + d / 2, skip='b')
    # Entrance on the west end.
    fr = frame(-29.5, -57, 0, 1)
    k.bar('alu', fr, 2.7, 6.9, 2.75, 3.0, 0, 2.1)
    glazing(k, fr, 3.3, 6.3, 0, 2.7, 3, (2.2,), .03, 'glass', 'alu', .08, .08)
    # Raised bed between the building and the parked cars.
    k.box('granite', -18, 32.8, -.1, .34, -44.9, -43.9, skip='b')
    k.sheet('soil', [(-17.8, -44.8), (32.6, -44.8), (32.6, -44.0), (-17.8, -44.0)], .36)


def build():
    k = Kit()
    k.walk.wall([(47.9, -35), (72, -35), (72, -12.5), (108, -12.5), (108, 7), (87, 7), (87, 73.2), (69.5, 73.2), (69.5, 29), (47.9, 29)])
    for z in (-35 + 6 * 64 / 14 - .6, -35 + 8 * 64 / 14 + .6):
        k.walk.post(47.8, z, .42)
    k.walk.wall(DAHYANG)
    k.walk.block(-18, 32.8, -44.9, -43.9, .5)
    k.walk.draw('building', NORTH[:2] + LAW[1:-2] + [(87, 76.5), (69.5, 76.5), (69.5, 29), (51, 29)])
    k.walk.draw('building', DAHYANG)
    law_front(k)
    law_rest(k)
    manhae(k)
    dahyang(k)
    k.sign('법학관·만해관 C2', (50.72, 13.45, 22.5), -90, 5.4, .62, '#4a4640')
    k.sign('다향관 C6', (-12, 6.75, -46.2), 0, 2.6, .5, '#4a4640')
    return k
