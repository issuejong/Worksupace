"""Wonheunggwan 1 (1964/1982) with its west wing, Wonheunggwan 2 (1969) and the brick annex (2002).
Plans from the aerial view, window rhythm and entrances from the school photographs. Heights follow the number of storeys."""
import math

from facade import curtain, edges, glazing, pane, parapet, reveal
from kit import Kit, frame
from layout import FOOT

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
    pts = FOOT['wonheungb']
    top = ROOFB
    for i, (fr, L) in enumerate(edges(pts)):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % len(pts)]
        if z0 == z1 == 11.5:                          # south front: glazed stair with fins, brick with two windows
            a = L - 4.4                                # x runs east, the glass is on the west
            fr = frame(-145, 11.5, 1, 0)
            holes = [(.4, 4.6, ANNEX, top - 1.)] + [(6.2, 9.6, ANNEX + y, ANNEX + y + 2.2) for y in (4.9, 8.5)]
            k.wall('brickwall', fr, 0, L, ANNEX - 4, top, holes, cell=3.)
            glazing(k, fr, .4, 4.6, ANNEX, top - 1., 4, [ANNEX + j * 1.3 for j in range(1, 9)], -.15, 'glass_teal', 'alu', .05, .06, 1)
            for j in range(17):
                k.bar('alu', fr, .3, 4.7, ANNEX + .7 + j * .62, ANNEX + .76 + j * .62, 0, .28)
            k.bar('whitestone', fr, .3, 4.7, top - 1., top - .55, -.1, .05)
            for a, b, c, d in holes[1:]:
                reveal(k, fr, a, b, c, d, -.16, 'whitestone')
                glazing(k, fr, a, b, c, d, 3, (c + .6,), -.16, 'glass_teal', 'alu', .06, .07)
                k.bar('whitestone', fr, a - .2, b + .2, d, d + .55, -.05, .06)
            # Glass porch at the corner.
            y = ANNEX
            k.bar('whitestone', fr, 6., 11.8, y + 2.9, y + 3.55, 0, 3.)
            g = frame(-139, 14.4, 1, 0)
            glazing(k, g, .1, 5.6, y, y + 2.9, 3, (y + 2.2,), 0, 'glass', 'alu', .09, .09)
            glazing(k, frame(-133.4, 14.4, 0, -1), 0, 2.9, y, y + 2.9, 2, (y + 2.2,), 0, 'glass', 'alu', .09, .09)
            glazing(k, frame(-139, 11.5, 0, 1), 0, 2.9, y, y + 2.9, 2, (y + 2.2,), 0, 'glass', 'alu', .09, .09)
        else:
            n = max(1, round(L / 4.2))
            holes = [(L * (j + .5) / n - 1.1, L * (j + .5) / n + 1.1, ANNEX + y, ANNEX + y + 2.) for j in range(n) for y in (1.1, 4.9, 8.5)]
            k.wall('brickwall', fr, 0, L, ANNEX - 5, top, holes, cell=3.)
            for a, b, c, d in holes:
                reveal(k, fr, a, b, c, d, -.16, 'whitestone')
                glazing(k, fr, a, b, c, d, 2, (c + .6,), -.16, 'glass_film', 'alu', .05, .06)
                k.bar('whitestone', fr, a - .1, b + .1, d, d + .4, -.05, .05)
        for y in range(3, 12, 1):
            k.bar('brickdark', fr, 0, L, ANNEX + y, ANNEX + y + .05, 0, .02)
        k.bar('whitestone', fr, -.05, L + .05, top - .1, top + .35, -.35, .06)
    parapet(k, pts, top - .1, .4, .3, 'whitestone', 'roofleaf')
    # Skylight of the assembly room to the north.
    for (a, b), (c, d) in (((-146.6, -17), (-143, -20.6)), ((-143, -20.6), (-139.4, -17)), ((-139.4, -17), (-143, -13.4)), ((-143, -13.4), (-146.6, -17))):
        k.poly('glass_film', [(a, -14.6, b), (c, -14.6, d), (-143, -12.6, -17)])
        k.quad('whitewall', (a, -18.5, b), (c, -18.5, d), (c, -14.6, d), (a, -14.6, b))
    k.sign('원흥별관', (-136.4, ANNEX + 3.24, 14.56), 0, 2.2, .38, '#3b4146')


def build():
    k = Kit()
    first(k)
    second(k)
    annex(k)
    for pts, top in ((MAIN, ROOF1), (END, ROOF1E), (FOOT['wonheung1w'], ROOF1W), (FOOT['wonheung2'], ROOF2), (FOOT['wonheungb'], ROOFB)):
        k.walk.wall(pts, top)
        k.walk.draw('building', pts)
    k.walk.wall([(-139, 11.5), (-133.4, 11.5), (-133.4, 14.4), (-139, 14.4)], ANNEX + 3.5)
    return k
