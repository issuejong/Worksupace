"""New engineering building, D1, and the Namsan dormitory (2012). The slope hides eight storeys towards the
library: its court meets the ninth floor, the street in front of the dormitory the first. Plan from the aerial view,
facades from the school photographs and the entrance from a photograph of 2026-05; storeys are counted, not measured."""
import math
import random

from facade import curtain, edges, glazing, pane, parapet, reveal
from kit import Kit, frame

COURT, STREET, H = -3.3, -32.0, 3.7
TOP = COURT + 2 * H + .6                           # roof of the laboratories
DORM = STREET + 10 * 3.05 + 1.5                    # roof of the dormitory
R = random.Random(2012)


def louvres(k, fr, x0, x1, y0, y1, mat='louvre', d=.42):
    """Sun screen: a frame with close horizontal slats, set off the wall."""
    for a, b in ((x0, x0 + .06), (x1 - .06, x1)):
        k.bar(mat, fr, a, b, y0, y1, d - .03, d + .05)
    n = max(2, round((y1 - y0) / .215))
    for i in range(n + 1):
        y, h = y0 + (y1 - y0 - .11) * i / n, .115
        P = lambda x, y, d: fr(x, y, d)
        k.quad(mat, P(x0, y, d + .04), P(x1, y, d + .04), P(x1, y + h, d + .04), P(x0, y + h, d + .04))
        k.quad(mat, P(x0, y, d - .02), P(x1, y, d - .02), P(x1, y, d + .04), P(x0, y, d + .04))


def screens(k, fr, L, base, low, floors, pitch, bay=3.3, tint=True):
    """Upper storeys of both buildings: peach wall, windows, white fins and loose ochre screens."""
    top = low + floors * pitch
    n = max(1, round(L / bay))
    w = L / n
    holes = [(j * w + .35, j * w + w * .62, low + f * pitch + .75, low + f * pitch + pitch - .4) for j in range(n) for f in range(floors)] if L > 3 else []
    k.wall('peach', fr, 0, L, low, top, holes, cell=6.)
    if base < low:
        k.wall('whitewall', fr, 0, L, base, low, cell=6.)
        k.bar('whitewall', fr, 0, L, low - .2, low + .08, 0, .5)
    for a, b, c, d in holes:
        reveal(k, fr, a, b, c, d, -.14, 'whitewall')
        glazing(k, fr, a, b, c, d, 2, (c + .75,), -.14, 'glass_film', 'alu', .05, .06, 1)
    for j in range(n + 1):
        x = min(max(j * w, .1), L - .1)
        k.bar('whitewall', fr, x - .1, x + .1, low, top + .3, 0, .62)
    k.bar('whitewall', fr, -.05, L + .05, top, top + .55, -.4, .62)
    if L < 3:
        return
    for j in range(n):
        f = 0
        while f < floors:                             # runs of screens of uneven length
            run = R.choice((1, 1, 2, 2, 3, 4))
            if R.random() < .60:
                b = min(floors, f + run)
                mat = 'louvre_lilac' if tint and R.random() < .07 else 'louvre'
                louvres(k, fr, j * w + w * .64, j * w + w - .14, low + f * pitch + .1, low + b * pitch - .06, mat)
                if R.random() < .4:
                    louvres(k, fr, j * w + .16, j * w + w * .40, low + f * pitch + .1, low + (f + 1) * pitch - .06, mat)
                f = b
            else:
                f += 1


def labs(k, fr, L, low, floors, wide=7.6):
    """Laboratory floors: large windows with many bars in a plain white wall."""
    n = max(1, round(L / wide))
    w = L / n
    holes = [(j * w + .5, (j + 1) * w - .5, low + f * H + .7, low + f * H + H - .5) for j in range(n) for f in range(floors)] if L > 3 else []
    top = low + floors * H
    k.wall('whitewall', fr, 0, L, low - 5, top + .6, holes, cell=6.)
    for a, b, c, d in holes:
        reveal(k, fr, a, b, c, d, -.2, 'whitewall')
        glazing(k, fr, a, b, c, d, max(2, round((b - a) / 1.15)), (c + (d - c) * .33, c + (d - c) * .66), -.2, 'glass_teal', 'alu', .05, .07, 1)


EAST = [(-142.5, 21), (-123.5, 21), (-123.5, 32), (-119, 32), (-119, 64), (-133.5, 83.2), (-161, 83.4), (-161, 61), (-142.5, 61)]
WEST = [(-177.5, 36), (-161, 36), (-161, 83.4), (-177.5, 83.5)]
NORTH = [(-201, 26.5), (-161.5, 26.5), (-161.5, 36), (-177.5, 36), (-177.5, 42.8), (-191.5, 42.8), (-206, 33)]
SLANT = [(-206, 33), (-191.5, 42.8), (-210, 69), (-224, 59)]
TOWER = [(-161.5, 21), (-155.8, 21), (-155.8, 36), (-161.5, 36)]


def laboratory(k):
    low = STREET + H * .4
    for i, (fr, L) in enumerate(edges(EAST)):
        (x0, z0), (x1, z1) = EAST[i], EAST[(i + 1) % len(EAST)]
        if x0 == x1 == -123.5:
            entrance(k, fr, L)
            continue
        if x0 == x1 == -161:
            continue
        court = (x0, z0) in ((-161, 61), (-142.5, 61))       # faces of the inner court: screens over tall glazing
        if court:
            screens(k, fr, L, low - 3, COURT - 6 * H + .4, 7, 3.55)
            for f in range(2):
                y = COURT - 8 * H + .2 + f * H
                for j in range(max(1, round(L / 7.4))):
                    w = L / max(1, round(L / 7.4))
                    glazing(k, fr, j * w + .5, (j + 1) * w - .5, y, y + 2.7, 6, (y + .9, y + 1.8), .02, 'glass_teal', 'alu', .05, .06, 1)
            continue
        labs(k, fr, L, COURT - 7 * H, 9)
        k.bar('whitewall', fr, -.1, L + .1, TOP - .1, TOP + .5, -.4, .25)
    parapet(k, EAST, TOP - .1, .6, .35, 'whitewall', 'roofdeck')
    k.sheet('roofleaf', [(-141.8, 21.8), (-124.2, 21.8), (-124.2, 32.6), (-119.8, 32.6), (-119.8, 60), (-126, 60), (-126, 37), (-141.8, 37)], TOP - .04)
    for i in range(9):                               # solar panels over the south wing
        for j in range(3):
            x, z = -157.6 + j * 8, 62.6 + i * 2.2
            if x + 6.8 > -134 - (z - 64) * .75:
                continue
            k.quad('solar', (x, TOP + 1., z), (x + 6.9, TOP + 1., z), (x + 6.9, TOP + .35, z + 1.5), (x, TOP + .35, z + 1.5))
    for x, z, w, d, h in ((-134, 40, 3.4, 4.4, 2.2), (-131, 46, 2.2, 5.6, 1.8), (-138.4, 47, 2.4, 14, 1.4), (-159, 70, 4.4, 5.4, 3.2), (-129, 57, 2.6, 2.6, 1.6)):
        k.box('alu' if h < 3 else 'whitewall', x - w / 2, x + w / 2, TOP - .1, TOP + h, z - d / 2, z + d / 2, skip='b')
    k.box('whitewall', *(-161.5, -155.8), STREET - 3, TOP + 3.4, 21, 36, skip='b')
    k.box('retain', -155.8, -142.5, STREET - 3, -17.6, 21, 36, skip='b')
    k.sheet('roofleaf', [(-155.8, 21), (-142.5, 21), (-142.5, 36), (-155.8, 36)], -17.58)


def entrance(k, fr, L):
    """Glazed doors under a wall of horizontal slats, facing the court of the ninth floor. x runs north."""
    y = COURT
    k.wall('whitewall', fr, 0, L, STREET - 3, y)
    k.wall('dark', fr, 0, L, y, y + .02)
    glazing(k, fr, .3, L - .3, y, y + 2.75, 8, (y + 2.15,), -.1, 'glass', 'alu', .09, .1, 2)
    k.bar('steel', fr, 0, L, y + 2.75, y + 3.25, -.2, 2.2)
    k.wall('concrete', fr, 0, L, y + 3.25, TOP + .6)
    for i in range(21):                              # the slats run on past the northern corner
        k.bar('plank', fr, .15, L + 1.1, y + 3.45 + i * .235, y + 3.55 + i * .235, .1, .16, back=True)
    k.bar('steel', fr, -.1, L + .1, TOP + .44, TOP + .52, -.4, .2)
    k.bar('terracotta', fr, -.02, .22, y, y + 3.2, 0, 2.2)
    # Concrete wall on the north side of the court.
    k.box('exposed', -122.5, -112.4, COURT - .9, COURT + 4.4, 17.55, 17.9, skip='b')
    k.walk.block(-122.6, -112.3, 17.4, 18.0, COURT + 4.4)
    for x in (-119.4, -116.2):
        k.box('plank', x - 1.1, x + 1.1, COURT + .40, COURT + .48, 18.5, 18.95)
        for s in (-.8, .8):
            k.box('steel', x + s - .04, x + s + .04, COURT, COURT + .4, 18.55, 18.9, skip='tb')
    k.sign('신공학관 D1', (-123.36, TOP + .93, 22.6), 90, 3.5, .84, '#f7f7f2')
    k.sign('I ♥ DONGGUK', (-116.4, COURT + 1.55, 17.96), 0, 5.2, .8, '#ffffff')


def dormitory(k):
    for pts, low, part in ((WEST, STREET, 'w'), (NORTH, STREET, 'n'), (SLANT, STREET, 's')):
        for i, (fr, L) in enumerate(edges(pts)):
            (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % len(pts)]
            if part == 'w' and (x0 == x1 == -161 or z0 == z1 == 36) or part == 'n' and ((x0, z0) in ((-161.5, 26.5), (-161.5, 36), (-177.5, 36), (-191.5, 42.8))) or part == 's' and i == 0:
                continue
            front = part == 's' and i == 3
            if part == 's' and i == 2:                     # narrow end towards the hill: blue curtain wall
                k.wall('peach', fr, 0, L, low - 3, DORM + .6, [(1.2, L - 4.4, low + 3.4, DORM - .4)], cell=6.)
                curtain(k, fr, 1.2, L - 4.4, low + 3.4, DORM - .4, 1.4, 1.5, -.1, 'glass_film', 'alu', .06, .08, 1)
                k.bar('whitewall', fr, 0, L, DORM, DORM + .6, -.4, .3)
                continue
            screens(k, fr, L, low - 4, low + (4.6 if front else 3.4), 9, (DORM - low - (4.6 if front else 3.4)) / 9, 3.1)
        parapet(k, pts, DORM, .55, .35, 'whitewall', 'roofdeck')
    # Striped granite front with the name, on the street.
    fr = edges(SLANT)[3][0]
    L = math.dist(SLANT[3], SLANT[0])
    y = STREET
    k.bar('granite', fr, -1.2, L + .8, y - 2, y + 4.5, 0, 1.5)
    k.walk.wall([fr(a, 0, d)[::2] for a, d in ((-1.2, 1.5), (L + .8, 1.5), (L + .8, 0), (-1.2, 0))], y + 4.5)
    for i in range(6):
        k.bar('darkgranite', fr, -1.22, 4.6, y + .15 + i * .74, y + .52 + i * .74, 1.48, 1.52)
        k.bar('darkgranite', fr, L - 3.6, L + .82, y + .15 + i * .74, y + .52 + i * .74, 1.48, 1.52)
    k.bar('dark', fr, 6.4, L - 5, y, y + 2.75, 1.44, 1.51)
    glazing(k, fr, 6.4, L - 5, y, y + 2.7, 9, (y + 2.15,), 1.53, 'glass', 'alu', .08, .08, 3)
    k.bar('darkgranite', fr, 5.2, L - 4, y + 2.75, y + 3.05, 1.4, 2.6)
    k.label(fr, '동국대학교', 11.6, y + 3.74, 1.56, 5., .86, '#25282b')
    k.label(fr, '남산학사 · 신공학관', 20.6, y + 3.68, 1.56, 4.8, .5, '#25282b')
    for x, z in ((-193, 33), (-186, 33), (-180, 33), (-173, 33), (-166, 33), (-172, 47), (-172, 54), (-172, 60), (-172, 72), (-200, 46), (-207, 54), (-214, 60)):
        k.lathe('alu', x, z, [(.6, DORM), (.6, DORM + .5), (0, DORM + .7)], 8)
    for z0 in (39, 47, 55):
        k.box('alu', -166.6, -164.8, DORM, DORM + 1.5, z0, z0 + 6.6, skip='b')


def build():
    k = Kit()
    laboratory(k)
    dormitory(k)
    pts = [(-206, 33), (-201, 26.5), (-161.5, 26.5), (-161.5, 21), (-123.5, 21), (-123.5, 32), (-119, 32), (-119, 64), (-133.5, 83.2), (-177.5, 83.5), (-177.5, 42.8), (-191.5, 42.8), (-210, 69), (-224, 59)]
    k.walk.wall(pts, TOP)
    k.walk.draw('building', pts)
    return k
