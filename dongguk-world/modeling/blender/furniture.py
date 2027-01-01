"""Small things along the walks, each modelled once around the origin and facing +z: posts that keep cars out, tubs,
picnic tables, notice boards and the leaves of the arbour. After walking videos of 2021 to 2025; sizes are estimates."""
import math

from kit import Kit


def delineator():
    """Flexible orange post with white bands."""
    k = Kit()
    k.lathe('dark', 0, 0, [(.11, 0), (.11, .025), (.045, .05)], 10)
    k.lathe('markorange', 0, 0, [(.04, .04), (.04, .72), (.03, .75), (0, .75)], 10)
    for y in (.34, .52):
        k.lathe('panel_white', 0, 0, [(.0415, y), (.0415, y + .07)], 10)
    return k


def tub():
    """Round concrete bowl with low flowers."""
    k = Kit()
    k.lathe('cement', 0, 0, [(.42, 0), (.60, .30), (.72, .55), (.74, .62), (.66, .62), (.64, .56), (0, .56)], 20)
    for i in range(15):
        a = i * 2.4
        r = .06 + .5 * math.sqrt(i / 15)
        x, z, h = r * math.cos(a), r * math.sin(a), .16 + .05 * math.sin(i * 1.7)
        k.box('hedgecore', x - .13, x + .13, .54, .56 + h, z - .13, z + .13, skip='b')
    return k


def barrel():
    """Round tub of dark upright slats with shrubs, as in front of the theatre."""
    k = Kit()
    k.lathe('soil', 0, 0, [(.7, .5), (0, .5)], 16)
    for i in range(22):
        a, b = i * math.tau / 22, (i + .86) * math.tau / 22
        p = lambda t, r, y: (r * math.cos(t), y, r * math.sin(t))
        k.quad('darkplank', p(b, .8, 0), p(a, .8, 0), p(a, .8, .62), p(b, .8, .62))
        k.quad('darkplank', p(b, .8, .62), p(a, .8, .62), p(a, .72, .62), p(b, .72, .62))
    for i in range(12):
        a, r = i * 2.4, .1 + .48 * math.sqrt(i / 12)
        x, z, h = r * math.cos(a), r * math.sin(a), .24 + .07 * math.sin(i * 2.1)
        k.box('hedgecore', x - .17, x + .17, .48, .5 + h, z - .17, z + .17, skip='b')
    return k


def picnic():
    """Weathered timber table with fixed benches."""
    k = Kit()
    for i in range(5):
        k.box('darkplank', -.95, .95, .72, .765, -.38 + i * .153, -.24 + i * .153)
    for s in (-1, 1):
        for i in range(2):
            k.box('darkplank', -.95, .95, .42, .46, s * .68 - .15 + i * .155, s * .68 - .01 + i * .155)
        for x in (-.66, .66):
            a, b = (x, .72, s * .18), (x, 0, s * .62)
            k.tube('darkplank', [a, b], .045, 4)
    for x in (-.66, .66):
        k.box('darkplank', x - .03, x + .03, .34, .42, -.84, .84)
        k.box('darkplank', x - .03, x + .03, .65, .72, -.36, .36)
    return k


def notice():
    """Notice board between pairs of timber posts under a small roof of shingles."""
    k = Kit()
    for x in (-1.25, 1.25):
        for z in (-.24, .24):
            k.box('brownwood', x - .07, x + .07, -.6, 2.12, z - .07, z + .07, skip='b')
        k.box('brownwood', x - .05, x + .05, 1.96, 2.1, -.42, .42)
    k.box('brownwood', -1.3, 1.3, .78, .88, -.05, .05)
    k.box('brownwood', -1.3, 1.3, 1.98, 2.1, -.05, .05)
    k.box('boardgrey', -1.18, 1.18, .88, 1.98, -.03, .03, skip='tbwe')
    for i, (x, y, w, h, mat) in enumerate(((-.9, 1.05, .42, .6, 'panel_white'), (-.4, 1.15, .42, .6, 'bluepanel'), (.1, 1.02, .42, .6, 'panel_white'), (.56, 1.12, .5, .66, 'yellowtile'))):
        for s in (-1, 1):
            z = s * .034
            q = [(x, y, z), (x + w, y, z), (x + w, y + h, z), (x, y + h, z)]
            k.quad(mat, *(q if s > 0 else q[::-1]))
    for s in (-1, 1):
        for i in range(7):                             # courses of shingles on a steep gable
            a, b = i / 7, (i + 1) / 7
            P = lambda x, t, o: (x * s, 2.02 + .78 * t + o, s * .78 * (1 - t))
            k.quad('shingle', P(-1.75, a, .05), P(1.75, a, .05), P(1.75, b, .015), P(-1.75, b, .015))
            k.quad('shingle', P(-1.75, a, 0), P(1.75, a, 0), P(1.75, a, .05), P(-1.75, a, .05))
        k.quad('brownwood', (1.72 * s, 1.98, s * .76), (-1.72 * s, 1.98, s * .76), (-1.72 * s, 2.74, 0), (1.72 * s, 2.74, 0))
    k.box('shingle', -1.78, 1.78, 2.76, 2.86, -.07, .07)
    return k


def lantern():
    """Granite lantern beside a stair: a pillar on a lotus foot, the light box and its roof."""
    k = Kit()
    k.lathe('whitegranite', 0, 0, [(.34, 0), (.34, .12), (.28, .16), (.20, .30), (.13, .36), (.13, 1.05), (.24, 1.14), (.27, 1.22), (.2, 1.24)], 8, math.pi / 8)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        x, z = .2 * math.cos(a), .2 * math.sin(a)
        k.box('whitegranite', x - .045, x + .045, 1.24, 1.58, z - .045, z + .045, skip='tb')
    k.lathe('lamp', 0, 0, [(.1, 1.26), (.1, 1.56)], 8)
    k.lathe('whitegranite', 0, 0, [(.2, 1.57), (.40, 1.60), (.37, 1.68), (.16, 1.84), (.09, 1.9), (.1, 2.0), (.03, 2.1), (0, 2.1)], 8, math.pi / 8)
    return k


def lions():
    """Tall granite lantern whose shaft is a pair of lions standing back to back."""
    k = Kit()
    m = 'whitegranite'
    k.lathe(m, 0, 0, [(.52, 0), (.52, .14), (.46, .2), (.34, .3), (.30, .36), (0, .36)], 8, math.pi / 8)
    for s in (-1, 1):
        k.tube(m, [(0, .34, s * .2), (0, .8, s * .24), (0, 1.2, s * .2), (0, 1.48, s * .1)], [.13, .17, .15, .1], 8)     # body
        k.lathe(m, 0, s * .27, [(0, 1.32), (.13, 1.36), (.17, 1.48), (.14, 1.6), (0, 1.66)], 10)                            # head
        for t in (-1, 1):
            k.tube(m, [(t * .12, .34, s * .27), (t * .14, .62, s * .34), (t * .1, .86, s * .26)], .07, 6)                   # legs
            k.tube(m, [(t * .12, 1.22, s * .22), (t * .2, 1.5, s * .26), (t * .17, 1.78, s * .14)], .055, 6)                # paws that hold the lamp
    k.lathe(m, 0, 0, [(.16, 1.66), (.34, 1.82), (.42, 1.92), (.30, 1.97)], 12)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        x, z = .24 * math.cos(a), .24 * math.sin(a)
        k.box(m, x - .06, x + .06, 1.96, 2.36, z - .06, z + .06, skip='tb')
    k.lathe('dark', 0, 0, [(.12, 1.97), (.12, 2.36)], 8)
    k.lathe(m, 0, 0, [(.28, 2.35), (.60, 2.38), (.56, 2.48), (.24, 2.68), (.12, 2.74), (.15, 2.84), (.1, 2.94), (0, 3.0)], 16)
    return k


MAKE = dict(lions=lions, delineator=delineator, tub=tub, barrel=barrel, picnic=picnic, notice=notice, lantern=lantern)
