"""Main gate towards Jangchungdan Park and the Hyehwa gate below the avenue, after the school photographs and walking
videos of 2021 and 2024. Places are read from the aerial view of 2025, sizes are estimates."""
import math
import random

import layout
from facade import edges, glazing, reveal
from kit import Kit, frame
from manhae import boulder
from outdoor import Way, emblem, hedge, railing
from terrain import ground


def curb(k, fr, x0, x1, y, d0, d1):
    """Traffic island with a yellow and black edge."""
    k.bar('exposed', fr, x0, x1, y - .4, y + .16, d0, d1, back=True)
    n = max(2, round((d1 - d0) / .55))
    for i in range(n):
        a, b = d0 + (d1 - d0) * i / n, d0 + (d1 - d0) * (i + 1) / n
        k.bar('dark' if i % 2 else 'yellow', fr, x0 - .015, x1 + .015, y + .01, y + .17, a, b, back=True)


def main_gate(k):
    g = ground()
    # Sign wall on the south side, turned towards visitors who come up from the park.
    fr = frame(287.6, 117.4, -4., -7.9)
    L = 8.85
    base = g.y(286.6, 113.6, -37)
    top = base + 3.05
    k.bar('ledgestone', fr, 0, L, base - 3, top, -.5, 0, back=True)
    k.bar('granite', fr, -.08, L + .08, top, top + .1, -.58, .08, back=True)
    k.bar('granite', fr, L, L + .12, base - .5, top + .05, -.56, .06, back=True)
    k.label(fr, '학교법인 동국대학교', 2.5, base + 2.62, .07, 3.3, .40, '#7c8084')
    k.label(fr, '동국대학교', 3.95, base + 1.72, .09, 4.9, 1.0, '#a9b0b6')
    k.label(fr, 'dongguk university', 3.95, base + .98, .09, 4.8, .52, '#a9b0b6')
    k.label(fr, 'founded in 1906', 7.5, base + .5, .07, 1.9, .24, '#7f9fb0')
    emblem(k, fr, 7.65, base + 1.65, .82, .16)
    p = [fr(a, 0, d)[::2] for a, d in ((0, 0), (L, 0), (L, -.5), (0, -.5))]
    k.walk.wall(p, top)
    k.walk.draw('building', p)
    for d, a, b in ((1.1, 1.0, L + .5), (2.6, .6, L - .1), (4.1, .6, L - 1.2)):
        line = [fr(a + (b - a) * i / 4, 0, d) for i in range(5)]
        hedge(k, [(x, g.y(x, z, base), z) for x, _, z in line], 1.15, .62)
    # Barriers. x runs north across the road, d runs down towards the park.
    cx, cz = 284.2, 104.4
    fr = frame(cx, cz, -.256, -.967)
    y = g.y(cx, cz, -36.8)
    at = lambda x, d: g.y(*fr(x, 0, d)[::2], y)
    for x0, x1, d0, d1 in ((-.5, .5, -4.4, 4.6), (4.5, 6.1, -2.6, 6.4)):
        for i in range(5):                            # the islands step down with the road
            a, b = d0 + (d1 - d0) * i / 5, d0 + (d1 - d0) * (i + 1) / 5
            curb(k, fr, x0, x1, at((x0 + x1) / 2, (a + b) / 2), a, b)
        k.walk.wall([fr(x, 0, d)[::2] for x, d in ((x0, d1), (x1, d1), (x1, d0), (x0, d0))], y + .2)
    x0, x1, n = -1.3, 5.2, 9
    arc = lambda i: (x0 + (x1 - x0) * i / n, y + 3.05 + 1.35 * math.sin(math.pi * (.06 + .80 * i / n)))
    for i in range(n):                                # curved roof, brown translucent sheets between dark ribs
        (a, h), (b, e) = arc(i), arc(i + 1)
        k.quad('polycarbonate', fr(a, h, -3), fr(b, e, -3), fr(b, e, 3), fr(a, h, 3))
        for j in range(5):
            d = -3 + j * 1.5
            k.tube('dark', [fr(a, h - .04, d), fr(b, e - .04, d)], .055, 5, cap=False)
    for i in range(0, n + 1):
        a, h = arc(i)
        k.tube('dark', [fr(a, h + .02, -3), fr(a, h + .02, 3)], .03, 4, cap=False)
    for x, d in ((-.2, -2.2), (-.2, 2.2), (4.9, -2.2), (4.9, 2.2)):
        h = min((arc(i) for i in range(n + 1)), key=lambda q: abs(q[0] - x))[1]
        k.bar('dark', fr, x - .07, x + .07, at(x, d), h, d - .07, d + .07, back=True)
    for x, d, s in ((-.1, 3.6, -1), (.1, -3.4, 1), (4.95, 3.4, -1)):      # ticket machines and arms
        h = at(x, d) + .16
        k.bar('dark', fr, x - .22, x + .22, h, h + 1.45, d - .2, d + .2, back=True)
        k.bar('panel_grey', fr, x - .16, x + .16, h + .85, h + 1.25, d + .2, d + .215)
        k.bar('dark', fr, x - .17, x + .17, h, h + 1.05, d - 1.3, d - .95, back=True)
        for i in range(6):
            k.tube('yellow' if i % 2 else 'panel_white', [fr(x + s * (.2 + i * .5), h + .92, d - 1.12), fr(x + s * (.7 + i * .5), h + .92, d - 1.12)], .04, 5)
        p = fr(x, 0, d)
        k.walk.post(p[0], p[2], .3, h + 1.4)
    h = at(5.3, 4.6) + .16                            # booth
    k.bar('panel_grey', fr, 4.6, 6.0, h, h + 1.0, 3.4, 5.6, back=True)
    k.bar('glass', fr, 4.64, 5.96, h + 1.0, h + 2.1, 3.44, 5.56, back=True)
    for x in (4.6, 5.94):
        for d in (3.4, 5.54):
            k.bar('panel_grey', fr, x, x + .06, h + 1., h + 2.1, d, d + .06, back=True)
    k.bar('panel_white', fr, 4.4, 6.2, h + 2.1, h + 2.35, 3.1, 5.9, back=True)
    k.label(fr, 'dongguk UNIVERSITY', 5.3, h + .55, 5.63, 1.2, .26, '#5a4335')
    k.walk.wall([fr(x, 0, d)[::2] for x, d in ((4.6, 5.6), (6., 5.6), (6., 3.4), (4.6, 3.4))], h + 2.3)
    x, z = fr(-2.7, 0, 5.2)[::2]                      # traffic cone
    h = g.y(x, z, y)
    k.lathe('markorange', x, z, [(.17, h + .03), (.04, h + .7), (0, h + .7)], 12)
    k.lathe('panel_white', x, z, [(.118, h + .32), (.085, h + .46)], 12)
    k.box('dark', x - .2, x + .2, h, h + .04, z - .2, z + .2, skip='b')


def cap(k, x, z, y, r):
    """Tiled octagonal hat with round tile ends hanging over the edge."""
    k.lathe('tile', x, z, [(r * .98, y - .1), (r, y), (r * .5, y + .42), (.12, y + .72), (.14, y + .95), (0, y + 1.0)], 8, math.pi / 8)
    for i in range(24):
        a = i * math.tau / 24
        q = r * (.93 + .05 * math.cos(8 * a))
        k.tube('tile', [(x + q * math.cos(a), y - .02, z + q * math.sin(a)), (x + .4 * r * math.cos(a), y + .53, z + .4 * r * math.sin(a))], .075, 5)


def pillar(k, x, z, y, r=.95, h=5.4, text=None, turn=0.):
    p = [(r + .14, y - 1.2), (r + .14, y + .42), (r, y + .48), (r, y + h - 1.15), (r + .13, y + h - 1.08), (r + .13, y + h - .74), (r - .02, y + h - .66), (r - .02, y + h - .16), (r + .18, y + h - .06), (r + .18, y + h), (0, y + h)]
    k.lathe('whitegranite', x, z, p, 8, math.pi / 8)
    m = int((h - 1.9) / .62)
    for i in range(m):
        q = y + .48 + (h - 1.63) * (i + 1) / (m + 1)
        k.lathe('nosing', x, z, [(r + .004, q - .018), (r + .004, q + .018)], 8, math.pi / 8)
    cap(k, x, z, y + h, r + .5)
    k.walk.post(x, z, r + .1)
    if text:
        t = math.radians(turn)
        n, s = (math.sin(t), math.cos(t)), (math.cos(t), -math.sin(t))
        fr = lambda u, v, d: (x + n[0] * d + s[0] * u, y + v, z + n[1] * d + s[1] * u)
        d = r * math.cos(math.pi / 8)
        k.bar('lampgold', fr, -.36, .36, 1.0, 4.0, d - .05, d + .05)
        k.bar('jadedark', fr, -.32, .32, 1.04, 3.96, d, d + .06)
        k.sign(text, fr(0, 2.5, d + .08), turn, .54, 2.76, '#b9b18c')


def hyehwa_gate(k):
    """Four pillars across the road at the uphill end of the parking bays, next to the guard house, with the pavement between
    the first two. Places after a walking video of 2024-11 and the aerial view of 2025."""
    g = ground()
    turn = 32.                                         # the boards face people who come up from the street
    for x, z, text in ((239., -100.2, None), (235.9, -102.1, '東|國|大|學|校'), (228.3, -107.4, '東|國|大|學|校'), (225., -109.4, None)):
        pillar(k, x, z, g.y(x, z, -26.5), .84, 4.35, text, 180 - turn)
    # Plan of the campus beside the steps.
    fr = frame(242.9, -101.9, -.852, -.524)
    y = g.y(242, -102.4, -26.5)
    for a in (-.02, 1.7):
        k.bar('greysteel', fr, a, a + .06, y - .5, y + 2.15, -.1, .0, back=True)
    k.bar('panel_white', fr, 0, 1.74, y + .75, y + 2.15, -.02, .04, back=True)
    k.bar('redpanel', fr, 0, 1.74, y + .28, y + .75, -.02, .04, back=True)
    k.label(fr, '캠퍼스 종합안내', .87, y + 1.98, .06, 1.1, .17, '#3b3f42')
    k.label(fr, '동국대학교', .87, y + .5, .06, .8, .2, '#ffffff')
    for i in range(6):
        k.bar('palegreen' if i % 2 else 'panel_grey', fr, .22 + i * .2, .46 + i * .2, y + 1.05 + .09 * (i % 3), y + 1.5 + .11 * (i % 2), .04, .045)
    p = fr(.87, 0, 0)
    k.walk.post(p[0], p[2], .8, y + 2.2)
    # White railing and lamps beside the steps, posts that keep cars off the pavement.
    w = Way(layout.GATE_STEPS)
    for o in (.9,):
        railing(k, w.run(0, w.length, o, .1, 3), 1.05, 'panel_white', 1.5, 2, .03)
    kerb = Way([(x, z, 0.) for x, z in layout.GATE_IN])
    for i in range(18):
        x, _, z = kerb(6 + i * 3.6, -.45)
        k.put('delineator', x, g.y(x, z, -26) - .01, z, 0, 1., (1., 1., 1.))
        k.walk.post(x, z, .07, 0)
    for s, o in ((22, .3), (52.5, .3)):
        x, _, z = kerb(s, o)
        k.put('globes', x, g.y(x, z, -26) - .02, z, 2.6, 1., (1., 1., 1.))
        k.walk.post(x, z, .18, 0)
    # Boulders and shrubs along the bank above the pavement, as far as the hoarding of the building site.
    r = random.Random(97)
    for i in range(6):
        x, _, z = kerb(53.5 + i * 2.1, 3.35 + r.uniform(0, .25))
        boulder(k, x, z, g.y(x, z, -24) - .25, r.uniform(.6, 1.), r.uniform(.5, .7), r.uniform(.45, .8), 400 + i, 'rock', r.uniform(0, 3), .5)
        x, _, z = kerb(54.3 + i * 2.1, 4.4 + r.uniform(0, .5))
        k.put(('ball', 'bush_b', 'bush_a')[i % 3], x, g.y(x, z, -24) - .1, z, r.uniform(0, 6), r.uniform(.8, 1.15), (r.uniform(.8, 1.05), .95, .75))
    # Tall clipped yews behind the parking bays.
    for i in range(13):
        t = i / 12
        x, z = 223.3 + 11.2 * t, -115.2 - 17.2 * t
        for a, b, size in ((0, 0, 1.95), (-1.5, .9, 1.8)):
            x1, z1 = x + a + r.uniform(-.2, .2), z + b + r.uniform(-.2, .2)
            k.put('ball', x1, g.y(x1, z1, -28) - .2, z1, r.uniform(0, 6), size * r.uniform(.92, 1.02), (.92, 1.12, .62))
    # Three notice boards in red frames near the upper end.
    fr = frame(222.85, -70.4, -.46, .888)
    for i in range(3):
        a = i * 1.62
        q = fr(a + .7, 0, 0)
        y = g.y(q[0], q[2], -20.5)
        for b in (a, a + 1.4):
            k.bar('vermilion', fr, b - .045, b + .045, y - .4, y + 2.1, -.045, .045, back=True)
        for h in (.75, 2.0):
            k.bar('vermilion', fr, a, a + 1.4, y + h, y + h + .08, -.03, .03, back=True)
        k.bar('panel_white', fr, a + .05, a + 1.35, y + .83, y + 2., -.02, .02, back=True)
        for c in range(3):
            k.bar(('bluepanel', 'yellowtile', 'palegreen')[(c + i) % 3], fr, a + .13 + c * .4, a + .46 + c * .4, y + 1. + .06 * (c % 2), y + 1.55 + .1 * (c % 2), .02, .026)
        k.walk.post(q[0], q[2], .7, y + 2.1)
    # Guard house of red brick above the gate.
    pts = [(221.5, -107.8), (223.8, -105.7), (218.2, -98.2), (215.9, -100.3)]
    y = min(g.y(x, z, -25) for x, z in pts)
    for i, (fr, L) in enumerate(edges(pts)):
        holes = [(a, a + 1.5, y + 1.25, y + 2.5) for a in ((1., 3.6, 6.4) if L > 5 else (.8,))] + ([(5.2, 6.1, y + .1, y + 2.3)] if i == 1 else [])
        k.wall('brickwall', fr, 0, L, y - 1.5, y + 3.3, holes, cell=4.)
        for h in holes:
            reveal(k, fr, *h, -.15, 'brickwall')
            glazing(k, fr, *h, 2 if h[1] - h[0] > 1 else 1, (), -.14, 'glass', 'panel_white', .07, .07)
        k.bar('panel_white', fr, -.25, L + .25, y + 3.15, y + 3.45, -.3, .25, back=True)
    k.sheet('roofwhite', pts, y + 3.4)
    k.walk.wall(pts, y + 3.4)
    k.walk.draw('building', pts)
    # Stone bowls and slatted tubs on the yard.
    for kind, x, z, q in (('tub', 266.2, -138.2, .74), ('tub', 267.4, -135.2, .74), ('tub', 261., -119.2, .74), ('tub', 263.8, -119.7, .74), ('tub', 266.4, -119.2, .74), ('barrel', 257.4, -120.2, .82), ('barrel', 270.6, -121.4, .82)):
        k.put(kind, x, g.y(x, z, -33.5) - .01, z, 0, 1., (1., 1., 1.))
        k.walk.post(x, z, q, -32)
    # The gate has been closed to cars since 2017: striped barriers and a yellow notice behind the crossing.
    fr = frame(251.4, -133.6, -.93, -.37)              # x runs west for someone who looks up the road
    for x in (-3.4, 3.4):
        p = fr(x, 0, 0)
        y = g.y(p[0], p[2], -33.6)
        for a in (-1.35, 1.35):
            k.bar('yellow', fr, x + a - .035, x + a + .035, y, y + 1.12, -.04, .04, back=True)
            k.bar('yellow', fr, x + a - .035, x + a + .035, y, y + .07, -.4, .4, back=True)
        for i in range(10):
            k.bar('yellow' if i % 2 else 'dark', fr, x - 1.45 + i * .29, x - 1.16 + i * .29, y + 1.02, y + 1.14, -.05, .05, back=True)
            k.bar('yellow' if i % 2 else 'dark', fr, x - 1.45 + i * .29, x - 1.16 + i * .29, y + .28, y + .36, -.04, .04, back=True)
        k.bar('panel_white', fr, x - .92, x + .92, y + .42, y + .94, -.03, .03, back=True)
        k.label(fr, '차량통행금지', x, y + .68, .04, 1.7, .36, '#1f5a49')
        k.walk.wall([fr(a, 0, b)[::2] for a, b in ((x - 1.45, .2), (x + 1.45, .2), (x + 1.45, -.2), (x - 1.45, -.2))], y + 1.1)
    p = fr(0, 0, .6)
    y = g.y(p[0], p[2], -33.6)
    k.poly('yellow', [fr(a, y + b, .6) for a, b in ((-.62, .3), (.62, .3), (.82, .78), (.62, 1.3), (-.62, 1.3), (-.82, .78))])
    k.poly('yellow', [fr(a, y + b, .56) for a, b in ((-.62, .3), (.62, .3), (.82, .78), (.62, 1.3), (-.62, 1.3), (-.82, .78))][::-1])
    k.label(fr, '차량출입금지', 0, y + .82, .63, 1.4, .34, '#1f5a49')
    for a in (-.5, .5):
        k.bar('yellow', fr, a - .03, a + .03, y, y + .32, .3, .8, back=True)
    k.walk.post(p[0], p[2], .7, y + 1.2)


def build():
    k = Kit()
    main_gate(k)
    hyehwa_gate(k)
    return k
