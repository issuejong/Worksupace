"""Wonheunggwan 1 (1964/1982) with its west wing, Wonheunggwan 2 (1969) and the brick annex (2002).
Plans from the aerial view, window rhythm and entrances from the school photographs. Heights follow the number of storeys."""
import math

from facade import curtain, edges, glazing, pane, parapet, reveal
from kit import Kit, frame
from layout import FOOT
from outdoor import hedge
from terrain import ground

YARD = -15.                                        # forecourt of Wonheunggwan 2
ROOF1, ROOF1E, ROOF1W, ROOF2, ROOFB = 4.2, -1.4, -5.2, -4.4, -5.6
MAIN = [(-176, -66), (-131, -49), (-138.6, -27.6), (-187, -45)]
END = [(-131, -49), (-130, -44), (-121.6, -43), (-117.2, -40.2), (-112.3, -28.5), (-112.3, -25.6), (-121, -20), (-138.6, -27.6)]
ANNEX = -17.5


def ladder(k, fr, L, low, roof, pitch, skip=0):
    """White wall between flat piers, two windows in every bay of every floor, dark blinds at the foot."""
    n = max(1, round(L / 3.5))
    w = L / n
    rows = []
    y = roof - pitch + .25
    while y > low + .6:
        rows.append(y)
        y -= pitch
    holes = [(j * w + a, j * w + a + (w - .95) / 2, y + .75, y + .75 + pitch * .52) for j in range(n) for y in rows for a in (.40, .55 + (w - .95) / 2)] if L > 3 else []
    k.wall('whitewall', fr, 0, L, low - 5, roof + .3, holes, cell=5.)
    for a, b, c, d in holes:
        reveal(k, fr, a, b, c, d, -.16, 'whitewall')
        glazing(k, fr, a, b, c, d, 2, (c + (d - c) * .3,) if c > rows[-1] + 1.2 else (c + .4, c + .8, c + 1.2), -.16, 'glass', 'steel', .055, .06, 1)
    for j in range(n + 1):
        x = min(max(j * w, .2), L - .2)
        k.bar('whitewall', fr, x - .2, x + .2, low - 3, roof - .1, 0, .34)
    k.bar('whitewall', fr, -.1, L + .1, roof - .12, roof + .5, -.4, .40)


def first(k):
    for name, pts, roof, low, pitch in (('main', MAIN, ROOF1, -19.4, 3.32), ('end', END, ROOF1E, -17, 3.36), ('west', FOOT['wonheung1w'], ROOF1W, -21.5, 3.35)):
        for i, (fr, L) in enumerate(edges(pts)):
            if name == 'end' and i in (3, 7):         # the entrance front, and the joint with the main block
                continue
            south = name == 'main' and i == 2 or name == 'end' and i == 6 or name == 'west' and i in (4, 5)
            ladder(k, fr, L, low - (5 if south else 0), roof, pitch)
        parapet(k, pts, roof - .1, .6, .35, 'whitewall', 'roofleaf')
    # Timber fence and paths of the roof garden, machines at the east end.
    for a, b in ((MAIN[0], MAIN[1]), (MAIN[2], MAIN[3])):
        l = math.dist(a, b)
        fr = frame(b[0], b[1], a[0] - b[0], a[1] - b[1])
        for i in range(5):
            k.bar('plank', fr, .6, l - .6, ROOF1 + .55 + i * .24, ROOF1 + .7 + i * .24, -.7, -.64)
    fr = frame(-131, -49, -45, -17)
    for a, b, d0, d1 in ((9, 26, -15, -13), (9, 11, -15, -6), (26, 34, -9, -7)):
        k.bar('roofdeck', fr, a, b, ROOF1 - .1, ROOF1 + .06, d0, d1)
    for a in (2, 6.2, 10.4):
        k.bar('alu', fr, a, a + 3.4, ROOF1, ROOF1 + 1.9, -6, -2.6)
    k.bar('whitewall', fr, 38, 46, ROOF1, ROOF1 + 3., -8, -3)
    k.sheet('roofgreen', [(-120.6, -28), (-114, -28.6), (-114, -25.8), (-120.8, -21.6)], ROOF1E + .03)
    # White barrel roof along the street side of the west wing.
    a, b = (-205.3, -81.5), (-194, -55)
    l = math.dist(a, b)
    fr = frame(a[0], a[1], b[0] - a[0], b[1] - a[1])
    for i in range(8):
        t, u = i / 8, (i + 1) / 8
        y = lambda v: ROOF1W + .4 + 1.5 * math.sin(math.pi * v)
        k.quad('roofwhite', fr(.3, y(t), -.3 - 5 * t), fr(l - .3, y(t), -.3 - 5 * t), fr(l - .3, y(u), -.3 - 5 * u), fr(.3, y(u), -.3 - 5 * u))
    # Covered door on the drive north of the building.
    fr = frame(-131, -49, -45, -17)
    k.bar('dark', fr, 17.4, 23.4, -19.2, -16.2, -.1, .02)
    glazing(k, fr, 17.6, 23.2, -19.2, -16.4, 5, (-17,), .04, 'glass', 'steel', .08, .07, 2)
    k.bar('whitewall', fr, 16.6, 24.2, -16.2, -15.8, 0, 2.7)
    for x in (16.9, 23.9):
        k.bar('whitewall', fr, x - .15, x + .15, -19.4, -16.2, 2.3, 2.6)
    k.label(fr, '원흥관1', 20.4, -15.99, 2.74, 2.4, .34, '#30363a')


def second(k):
    """Entrance group at the end of the forecourt: canopy, two stepped blocks and a metal-clad shaft."""
    pts = FOOT['wonheung2']
    for i, (fr, L) in enumerate(edges(pts)):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % len(pts)]
        if x0 == x1 == -103:                         # along the road only the parapet shows
            k.wall('whitewall', fr, 0, L, -20, ROOF2 + .3)
            for j in range(9):
                a = 1.8 + j * 4.1
                glazing(k, fr, a, a + 2.9, -6.7, -5.2, 3, (), .02, 'glass', 'steel', .05, .05)
            continue
        ladder(k, fr, L, -17.6, ROOF2, 3.4)
    parapet(k, pts, ROOF2, .7, .35, 'whitewall', 'roofleaf')
    k.box('alu', -128.6, -121.4, ROOF2, ROOF2 + 1.3, -10.6, -3.6, skip='b')
    for i in range(9):
        k.box('solar', -128.8 + i % 3 * 1.3, -127.7 + i % 3 * 1.3, ROOF2 + .3, ROOF2 + .4, .6 + i // 3 * 4.1, 4.2 + i // 3 * 4.1)
    # The doors face the forecourt on a slant, between the end of the first building and the slope. x runs north.
    y = YARD
    fr = frame(-112.3, -28.5, -4.9, -11.7)
    k.wall('whitewall', fr, 0, 12.7, y - 3, y + 3.3)
    glazing(k, fr, 1.6, 8.6, y, y + 2.7, 7, (y + 2.1,), .04, 'glass', 'alu', .09, .08, 2)
    glazing(k, fr, 9.5, 11.6, y + .9, y + 2.5, 3, (y + 1.5,), .04, 'glass', 'steel', .06, .06)
    # Canopy with cut corners.
    out = [(-.9, 0), (-.9, 2.2), (.2, 3.5), (12.4, 3.5), (13.5, 2.2), (13.5, 0)]
    for (a, d), (b, e) in zip(out, out[1:]):
        k.quad('metalpanel', fr(a, y + 2.95, d), fr(b, y + 2.95, e), fr(b, y + 4.15, e), fr(a, y + 4.15, d))
    k.poly('roofwhite', [fr(a, y + 4.1, d) for a, d in out])
    k.poly('soffit', [fr(a, y + 2.98, d) for a, d in out[::-1]])
    # Stepped blocks above it: three windows on the left, two under a glass balustrade in the middle.
    k.wall('whitewall', fr, 0, 12.7, y + 3.3, ROOF1E + .3)
    for a, b, top, d, rows in ((.4, 4.4, y + 13.4, 1.6, 3), (6.6, 10., y + 10.2, 1.3, 2)):
        k.bar('whitewall', fr, a, b, y + 3.3, top, -.4, d)
        for r in range(rows):
            c = y + 4.7 + r * 3.3
            glazing(k, fr, a + .6, b - .6, c, c + 1.9, 5, (c + .6,), d + .02, 'glass', 'steel', .06, .06)
    k.quad('glass_film', fr(4.4, y + 10.2, 1.3), fr(10, y + 10.2, 1.3), fr(10, y + 11.3, 1.3), fr(4.4, y + 11.3, 1.3))
    k.bar('alu', fr, 4.4, 10, y + 11.3, y + 11.36, 1.27, 1.33)
    # Metal-clad lift shaft at the north end.
    k.bar('metalpanel', fr, 12.9, 16.6, y - 4, y + 17.2, -2.6, 1.1, back=True)
    for i in range(1, 15):
        k.bar('steel', fr, 12.88, 16.62, y + i * 1.18, y + i * 1.18 + .025, -2.62, 1.12)
    q = [fr(x, 0, d) for x, d in ((12.9, 1.1), (16.6, 1.1), (16.6, -2.6), (12.9, -2.6))]
    k.sheet('metalpanel', [(a, c) for a, _, c in q], y + 17.2)
    k.walk.wall([(a, c) for a, _, c in q])
    k.label(fr, '원흥관2', 6.2, y + 3.56, 3.54, 2.6, .5, '#f5f5f0')
    # Footbridge from the pavement to the top floor, along the edge of the forecourt.
    k.box('plank', -111.6, -100.4, -8.55, -8.4, -28.9, -26.9)
    for zz in (-28.85, -26.95):
        k.bar_line('railblue', (-111.6, -8.4, zz), (-100.6, -8.4, zz), .06, 1.05)


def annex(k):
    """Brick annex. Its front looks north over a paved yard: a glazed stair with fins on the left, two windows
    and a slanted glass porch on the right, where the aerial view shows its pale roof."""
    pts, top, y = FOOT['wonheungb'], ROOFB, ANNEX
    for i, (fr, L) in enumerate(edges(pts)):
        if i == 0:                                    # x runs west
            holes = [(.5, 4.7, y, top - 1.)] + [(6., 9.6, y + h, y + h + 2.2) for h in (4.9, 8.5)]
            k.wall('brickwall', fr, 0, L, y - 4, top, holes, cell=3.)
            glazing(k, fr, .5, 4.7, y, top - 1., 4, [y + j * 1.3 for j in range(1, 9)], -.15, 'glass_teal', 'alu', .05, .06, 1)
            for j in range(17):
                k.bar('alu', fr, .4, 4.8, y + .7 + j * .62, y + .76 + j * .62, 0, .28)
            k.bar('whitestone', fr, .4, 4.8, top - 1., top - .45, -.1, .05)
            for a, b, c, d in holes[1:]:
                reveal(k, fr, a, b, c, d, -.16, 'whitestone')
                glazing(k, fr, a, b, c, d, 3, (c + .6,), -.16, 'glass_teal', 'alu', .06, .07)
                k.bar('whitestone', fr, a - .2, b + .2, d, d + .6, -.05, .06)
        else:
            n = max(1, round(L / 4.2))
            holes = [(L * (j + .5) / n - 1.1, L * (j + .5) / n + 1.1, y + h, y + h + 2.) for j in range(n) for h in (1.1, 4.9, 8.5)]
            k.wall('brickwall', fr, 0, L, y - 5, top, holes, cell=3.)
            for a, b, c, d in holes:
                reveal(k, fr, a, b, c, d, -.16, 'whitestone')
                glazing(k, fr, a, b, c, d, 2, (c + .6,), -.16, 'glass_film', 'alu', .05, .06)
                k.bar('whitestone', fr, a - .1, b + .1, d, d + .4, -.05, .05)
        for h in range(3, 12):
            for a, b in ((0, .4), (4.8, L)) if i == 0 else ((0, L),):
                k.bar('brickdark', fr, a, b, y + h, y + h + .05, 0, .02)
        k.bar('whitestone', fr, -.05, L + .05, top - .1, top + .35, -.35, .06)
    parapet(k, pts, top - .1, .4, .3, 'whitestone', 'roofleaf')
    # Porch: glass on a slanted plan below a wider stone-faced roof.
    roof = [(-145.2, -13.6), (-145.2, -15.2), (-141.1, -18.2), (-137.4, -15.4), (-139.2, -13.6)]
    k.prism('whitestone', roof, y + 2.9, y + 3.6, top='roofwhite')
    k.sheet('soffit', roof, y + 2.89)
    line = [(-144.9, -13.6), (-144.9, -15.), (-141.2, -17.6), (-139.5, -16.3), (-139.5, -13.6)]
    for (a, b), (c, d) in zip(line, line[1:]):
        l = math.dist((a, b), (c, d))
        glazing(k, frame(c, d, a - c, b - d), 0, l, y, y + 2.9, max(1, round(l / 1.35)), (y + 2.25,), 0, 'glass', 'alu', .09, .09)
    k.box('whitestone', -139.7, -139.35, y, y + 2.9, -16.5, -16.1, skip='tb')
    k.walk.wall(line, y + 3.5)
    k.box('panel_white', -146.3, -144.8, y - .5, y + 2.7, -.8, 7., skip='b')      # lean-to on the west side
    k.walk.block(-146.3, -144.8, -.8, 7., y + 2.7)
    yard(k, y)


def parasol(k, x, z, y, mat):
    k.tube('alu', [(x, y, z), (x, y + 2.5, z)], .03, 5)
    for i in range(8):
        a, b = i * math.tau / 8, (i + 1) * math.tau / 8
        k.poly(mat, [(x, y + 2.7, z), (x + 1.4 * math.cos(b), y + 2.1, z + 1.4 * math.sin(b)), (x + 1.4 * math.cos(a), y + 2.1, z + 1.4 * math.sin(a))])
    k.lathe('panel_white', x, z, [(.45, y + .72), (0, y + .74)], 10)
    k.walk.post(x, z, .42, y + 1.)


def yard(k, y):
    """Parasols, a roofed notice board, a brick planter with a blue rail and the timber deck in the west."""
    parasol(k, -135.4, -17.6, y, 'tarp')
    parasol(k, -132.6, -18.4, y, 'fencegreen')
    for x in (-138.4, -136.9):
        k.box('plank', x - .06, x + .06, y, y + 2., -15.36, -15.24, skip='b')
    k.box('cloth', -138.3, -137., y + .8, y + 1.75, -15.33, -15.27)
    for s in (-1, 1):
        k.quad('roofbrown', (-138.8, y + 2.35, -15.3), (-136.5, y + 2.35, -15.3), (-136.5, y + 1.95, -15.3 + s * .55), (-138.8, y + 1.95, -15.3 + s * .55))
    k.walk.block(-138.5, -136.8, -15.5, -15.1, y + 2)
    k.box('brickwall', -139.4, -134.6, y - .3, y + .55, -21.7, -21.3, skip='b')
    k.box('whitestone', -139.5, -134.5, y + .55, y + .67, -21.8, -21.2)
    k.tube('railblue', [(-139.4, y + .95, -21.5), (-134.6, y + .95, -21.5)], .05, 6)
    for x in (-139.2, -137., -134.8):
        k.box('railblue', x - .03, x + .03, y + .67, y + .95, -21.53, -21.47, skip='tb')
    k.walk.block(-139.5, -134.5, -21.8, -21.2, y + .9)
    for i in range(14):                               # deck boards run north to south
        k.box('plank', -149.4 + i * .4, -149.03 + i * .4, y - .1, y + .025, -23.2, -14.6, skip='b')
    for x in (-148.4, -146.2):
        k.box('plank', x - .22, x + .22, y + .38, y + .45, -21.6, -16.2)
        for z in (-21.2, -18.9, -16.6):
            k.box('steel', x - .18, x + .18, y, y + .38, z - .05, z + .05, skip='tb')
        k.walk.block(x - .25, x + .25, -21.7, -16.1, y + .5)


def garden(k):
    """Three rows of clipped hedge between the door of the first building and the parked cars."""
    g = ground()
    P = lambda s, d: (-131 - .934 * s + .357 * d, -49 - .357 * s - .934 * d)
    for d, a, b, w in ((2.2, 25.2, 35.4, 1.3), (3.9, 24.6, 35.8, 1.4), (5.7, 24.2, 36.4, 1.6)):
        line = [P(a + (b - a) * i / 5, d) for i in range(6)]
        hedge(k, [(x, g.y(x, z, -19.6), z) for x, z in line], w, .95, 'hedgecore')
        k.walk.wall([P(a, d - w / 2), P(b, d - w / 2), P(b, d + w / 2), P(a, d + w / 2)], -18.4)


def build():
    k = Kit()
    first(k)
    second(k)
    annex(k)
    garden(k)
    for pts, top in ((MAIN, ROOF1), (END, ROOF1E), (FOOT['wonheung1w'], ROOF1W), (FOOT['wonheung2'], ROOF2), (FOOT['wonheungb'], ROOFB)):
        k.walk.wall(pts, top)
        k.walk.draw('building', pts)
    return k
