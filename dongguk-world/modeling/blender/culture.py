"""Culture building with the round theatre front (1997), the academic building beside it, the museum and the
building site of the Lotus hall as it stands in 2026. Fronts from the school photographs, the round tower also from a
newspaper photograph of 2026-06. Sides towards the park are estimates."""
import math
import random

from facade import curtain, edges, glazing, pane, parapet, reveal
from kit import Kit, frame
from layout import FOOT
from outdoor import railing
from terrain import ground

ALLEY, COURT, H = -27.4, -32.4, 4.15
TOP = ALLEY + 4 * H + .4
DX, DZ, R = 258.3, -88.5, 8.3                       # the round front


def deep_grid(k, fr, L, low, top, bay=3.5):
    """Concrete frame with set-back windows, as along the lane."""
    n = max(1, round(L / bay))
    w = L / n
    floors = max(1, int((top - low - 1) / H))
    k.wall('exposed', fr, 0, L, low - 4, top - floors * H)
    for f in range(floors):
        y = top - (f + 1) * H
        for j in range(n):
            a, b = j * w + .22, (j + 1) * w - .22
            k.bar('exposed', fr, a, b, y, y + 1.0, -.9, -.6)
            glazing(k, fr, a, b, y + 1.0, y + H - .35, 3, (y + 1.6,), -.72, 'glass_film', 'steel', .05, .06, 1)
        k.bar('exposed', fr, 0, L, y + H - .35, y + H, -.9, .1)
        k.bar('exposed', fr, 0, L, y - .12, y + .12, -.9, .16)
    for j in range(n + 1):
        x = min(max(j * w, .22), L - .22)
        k.bar('exposed', fr, x - .22, x + .22, low - 4, top, -.9, .22)
    k.bar('exposed', fr, -.05, L + .05, top - .1, top + .7, -.5, .3)


def culture(k):
    body = [(246.6, -81.9), (269.4, -81.9), (269.5, -50), (271.5, 18), (246.6, 18)]
    for i, (fr, L) in enumerate(edges(body)):
        if i == 4:                                    # along the lane
            deep_grid(k, fr, L, ALLEY, TOP)
        elif i == 0:
            k.wall('beigepanel', fr, 0, L, -34, TOP + .5)
        else:
            low = COURT if i in (1, 2) else ALLEY
            n = max(1, round(L / 5.6))
            rows = [TOP - H * (j + 1) + 1. for j in range(4 if low == ALLEY else 5)]
            holes = [(L * (j + .5) / n - 1.8, L * (j + .5) / n + 1.8, y, y + 1.9) for j in range(n) for y in rows]
            k.wall('beigepanel', fr, 0, L, -38, TOP + .5, holes, cell=5.)
            for h in holes:
                reveal(k, fr, *h, -.25, 'beigepanel')
                glazing(k, fr, *h, 3, (h[2] + .6,), -.25, 'glass_film', 'alu', .05, .06, 1)
    parapet(k, body, TOP, .6, .4, 'beigepanel', 'roofleaf')
    k.box('beigepanel', 254.4, 261.6, TOP - .1, TOP + .7, -82, 14, skip='bt')
    k.sheet('roofgreen', [(254.7, -82), (261.3, -82), (261.3, 13.7), (254.7, 13.7)], TOP + .66)
    # Two drums: a wide one with a slatted roof edge and a taller one inside it.
    y = -31.3
    low, high = TOP - 3.6, TOP + 2.4
    n = 40
    for r, y0, y1 in ((R, y - 3, low), (5.9, low - .5, high)):
        for i in range(n):
            a, b = i * math.tau / n, (i + 1) * math.tau / n
            p, q = (DX + r * math.cos(a), DZ + r * math.sin(a)), (DX + r * math.cos(b), DZ + r * math.sin(b))
            m = max(1, round((y1 - y0) / 1.25))
            for j in range(m):
                c, d = y0 + (y1 - y0) * j / m, y0 + (y1 - y0) * (j + 1) / m
                k.quad('beigepanel', (q[0], c, q[1]), (p[0], c, p[1]), (p[0], d, p[1]), (q[0], d, q[1]))
        for h in ([y + 3.4, y + 7.6, y + 11.8] if r > 7 else [low + 2.4]):
            k.lathe('rosy', DX, DZ, [(r + .02, h), (r + .02, h + .22)], n)
    k.lathe('alu', DX, DZ, [(R, low), (R + .15, low + .1), (R + .15, low + .4), (R - .2, low + .45), (6.2, low + .9)], n)
    for i in range(48):
        a = i * math.tau / 48
        k.tube('dark', [(DX + 8.2 * math.cos(a), low + .47, DZ + 8.2 * math.sin(a)), (DX + 6.2 * math.cos(a), low + .95, DZ + 6.2 * math.sin(a))], .07, 4, cap=False)
    k.lathe('alu', DX, DZ, [(5.9, high), (6.05, high + .1), (6.05, high + .4), (5.7, high + .45), (0, high + .45)], n)
    k.sheet('roofgreen', [(DX + 5.6 * math.cos(i * math.tau / 28), DZ + 5.6 * math.sin(i * math.tau / 28)) for i in range(28)], high + .47)
    for x0, x1 in ((247, 253.8), (262.2, 269)):        # stair heads on both sides of the drum
        k.box('roofwhite', x0, x1, TOP, TOP + .7, -81.6, -75.6, skip='b')
    # Theatre entrance towards the gate: steps, a rolled metal canopy on leaning struts, letters that follow the curve.
    fr = frame(261.3, DZ - R, -1, 0)                   # x runs west for someone facing the drum
    f, w = y + .62, 6.4
    for s in range(4):
        k.bar('granite', fr, -.36 * s, w + .36 * s, y - 1.2, f - s * .155, -3, 5.8 + s * .38)
    k.bar('dark', fr, .5, 5.9, f, f + 3.0, -.8, .1)
    k.bar('lampgold', fr, .55, 5.85, f + 2.12, f + 2.2, .1, .2)
    glazing(k, fr, .6, 5.8, f, f + 2.9, 4, (f + 2.16,), .14, 'glass', 'alu', .10, .09, 2)
    prof = [(3.75, f + 3.55), (3.3, f + 3.72), (2.5, f + 3.66), (1.6, f + 3.42), (.8, f + 3.12), (.15, f + 2.86)]
    for (a, b), (c, d) in zip(prof, prof[1:]):
        k.quad('metalpanel', fr(.35, b, a), fr(6.05, b, a), fr(6.05, d, c), fr(.35, d, c))
        k.quad('metalpanel', fr(6.05, b - .1, a), fr(.35, b - .1, a), fr(.35, d - .1, c), fr(6.05, d - .1, c))
    k.tube('alu', [fr(-.35, f + 3.55, 3.75), fr(6.75, f + 3.55, 3.75)], .17, 12)
    for x in (.12, 6.28):
        for d, e in ((3.05, 3.62), (3.55, 3.75)):
            k.tube('alu', [fr(x, f, d), fr(x - .1, f + 3.5, e)], .085, 8)
        p, _, q = fr(x, 0, 3.3)
        k.walk.post(p, q, .4, f + 3.4)
    for i in range(4):
        k.lathe('lamp', *fr(1.3 + i * 1.25, 0, 2.2)[::2], [(0, f + 3.5), (.12, f + 3.5)], 10)

    def around(parts, height, width, h, ink):
        """Words on the curve. width is the length of the whole line."""
        n = sum(len(p) for p in parts)
        at = -width / 2
        for p in parts:
            l = width * len(p) / n
            t = (at + l / 2) / (R + .1)
            if p.strip():
                k.sign(p, (DX - (R + .16) * math.sin(t), f + height, DZ - (R + .16) * math.cos(t)), 180 + math.degrees(t), l * .98, h, ink)
            at += l
    around('이해랑예술극장', 5.34, 5.5, .76, '#59636b')
    around(['Dongguk', 'University', 'International', 'Seon Center'], 6.0, 5.7, .36, '#d0601f')
    around('동국대학교 국제선센터', 6.62, 5.9, .66, '#59636b')
    k.walk.wall([(246.6, -81.9), (253.1, -82), (250.7, -85.2), (250, -88.5), (251.2, -92.8), (254, -95.6), (258.3, -96.8), (262.6, -95.6), (265.4, -92.8), (266.6, -88.5), (265.9, -85.2), (263.5, -82), (269.4, -81.9), (269.5, -50), (271.5, 18), (246.6, 18)], TOP)
    flat = lambda rows: [fr(x, 0, d)[::2] for x, d in rows]
    k.walk.floor(flat([(0, 5.8), (w, 5.8), (w, -.2), (0, -.2)]), f)
    for s in range(1, 4):
        k.walk.floor(flat([(-.36 * s, 5.8 + s * .38), (w + .36 * s, 5.8 + s * .38), (w + .36 * s, 5.42 + s * .38), (-.36 * s, 5.42 + s * .38)]), f - s * .155)
        for a, b in ((-.36 * s, -.36 * s + .36), (w + .36 * s - .36, w + .36 * s)):
            k.walk.floor(flat([(a, 5.42 + s * .38), (b, 5.42 + s * .38), (b, 0), (a, 0)]), f - s * .155)
    k.walk.draw('building', FOOT['culture'])
    # Glass bridges to the neighbours.
    for x0, x1, z0, z1, h in ((256.8, 260.4, 18, 26, TOP - 2 * H), (269.4, 280, -68, -64.4, TOP - H)):
        k.box('panel_white', x0, x1, h - .4, h, z0, z1)
        k.box('panel_white', x0, x1, h + 3.1, h + 3.4, z0, z1)
        for fr, L in ((frame(x0, z0, 0, 1), z1 - z0), (frame(x1, z1, 0, -1), z1 - z0)) if z1 - z0 > 5 else ((frame(x1, z0, -1, 0), x1 - x0), (frame(x0, z1, 1, 0), x1 - x0)):
            glazing(k, fr, 0, L, h, h + 3.1, max(2, round(L / 1.2)), (h + 1.,), -.05, 'glass_teal', 'alu', .06, .07)
    k.box('panel_white', 269, 283, COURT + 4.6, COURT + 5, -61, -50, skip='')     # glazed roof over the lower court
    for i in range(9):
        k.box('glass_teal', 269.6 + i * 1.45, 270.9 + i * 1.45, COURT + 5, COURT + 5.1, -60.4, -50.6)


def academic(k):
    pts = FOOT['academic']
    top = COURT + 4.55 * H
    for i, (fr, L) in enumerate(edges(pts)):
        deep = i in (9, 10, 12)
        if i == 12:                                   # the long stone front; x runs away from the pointed end
            holes = [(3.6, 6.8, COURT + .1, COURT + 4.6), (3.6, 6.8, COURT + 5.5, COURT + 8.6), (3.6, 6.8, COURT + 9.5, COURT + 12.6), (3.6, 6.8, COURT + 13.5, COURT + 16.2)]
            holes += [(x, x + 2.3, COURT + .9 + f * H, COURT + 3.2 + f * H) for x in (10.4, 14.6) for f in range(4)]
        elif i == 11:                                 # recessed end with wide windows over brown bands
            holes = [(.7, L - .7, COURT + f * H + 1.2, COURT + f * H + 3.3) for f in range(4)]
        elif deep:
            n = max(1, round(L / 4.6))
            holes = [(L * (j + .5) / n - 1.2, L * (j + .5) / n + 1.2, COURT + f * H + .8, COURT + f * H + 3.2) for j in range(n) for f in range(4)]
        else:
            n = max(1, round(L / 4.4))
            holes = [(L * (j + .5) / n - 1.5, L * (j + .5) / n + 1.5, COURT + f * H + 1., COURT + f * H + 2.9) for j in range(n) for f in range(-1, 4)] if L > 5 else []
        holes = [h for h in holes if h[3] < top - .3]
        k.wall('greystone', fr, 0, L, -44, top + .5, holes, cell=4.)
        back = -.75 if deep else -.25
        for h in holes:
            reveal(k, fr, *h, back, 'greygranite' if deep else 'greystone')
            glazing(k, fr, *h, 2 if h[1] - h[0] < 2.6 else 3, (h[2] + 1.,), back, 'glass', 'steel', .07, .08, 1)
            if i == 11:
                k.bar('roofbrown', fr, h[0], h[1], h[2] - .75, h[2] - .08, -.02, .06)
                k.bar('panel_white', fr, L / 2 - .16, L / 2 + .16, h[2] - .9, h[3] + .1, -.2, .12)
        if i == 12:
            for u in (3.35, 6.8):
                k.bar('metalpanel', fr, u, u + .25, COURT, COURT + 4.85, -.05, .16)
            k.bar('metalpanel', fr, 3.35, 7.05, COURT + 4.6, COURT + 4.85, -.05, .16)
        for f in range(3):
            k.bar('rosy', fr, 0, L, COURT + 3.9 + f * H, COURT + 4.02 + f * H, -.01, .015)
        k.bar('panel_white', fr, -.05, L + .05, top + .1, top + .9, -.5, .12)
    parapet(k, pts, top, .8, .5, 'panel_white', 'roofleaf')
    for i in range(12):
        z = -84 + i * 1.7
        k.box('plank', 293 + i * .22, 298 + i * .22, top + 2.4, top + 2.52, z, z + .18)
    k.box('panel_white', 296.6, 301.6, top, top + 3., -56.6, -50.4, skip='b')
    k.box('alu', 291, 299, top, top + 1.5, -46, -36, skip='b')
    k.walk.wall(pts, top)
    k.walk.draw('building', pts)


def museum(k):
    pts = FOOT['museum']
    top = -8.4
    for i, (fr, L) in enumerate(edges(pts)):
        n = max(1, round(L / 4.4))
        holes = [(L * (j + .5) / n - .7, L * (j + .5) / n + .7, y, y + 1.6) for j in range(n) for y in (-16.4, -12.8)]
        k.wall('beigepanel', fr, 0, L, -24, top, holes, cell=4.)
        for h in holes:
            reveal(k, fr, *h, -.3, 'beigepanel')
            glazing(k, fr, *h, 1, (), -.3, 'glass', 'steel', .06, .06)
        k.bar('beigepanel', fr, -.2, L + .2, top - .6, top + .5, -.4, .5)
    parapet(k, pts, top, .5, .4, 'beigepanel', 'roofleaf')
    k.walk.wall(pts, top)
    k.walk.draw('building', pts)


SITE = [(216.8, -44.5), (236.4, -44.5), (238.6, -80), (240.4, -92.6), (236.4, -94.6), (232.9, -89.2), (226.5, -75.7), (222.7, -68.2), (217.5, -58.4)]


def site(k):
    """Lotus hall: started in September 2025, due in August 2028. White hoarding on rust-red posts, open ground,
    a drilling rig and an excavator."""
    g = ground()
    base = lambda x, z: g.y(x, z, -24)
    line = SITE + SITE[:1]
    for a, b in zip(line, line[1:]):
        l = math.dist(a, b)
        n = max(1, round(l / 2.))
        for i in range(n):
            p, q = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n), (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
            y = max(base(*p), base(*q))
            fr = frame(p[0], p[1], q[0] - p[0], q[1] - p[1])
            m = math.dist(p, q)
            k.bar('panel_white', fr, .02, m - .02, min(base(*p), base(*q)) - .6, y + 3., -.03, .03, back=True)
            k.bar('safetynet', fr, 0, m, y + 3., y + 4.6, -.01, .01, back=True)
            k.box('rustpost', p[0] - .11, p[0] + .11, y - 1.2, y + 4.7, p[1] - .11, p[1] + .11, skip='b')
        k.walk.wall([(a[0] - .1, a[1] - .1), (b[0] - .1, b[1] - .1), (b[0] + .1, b[1] + .1), (a[0] + .1, a[1] + .1)], -10)
    mid = [(219, -47), (234.4, -47), (236.4, -80), (238.4, -91.5), (236.8, -92.4), (234.4, -88.4), (228, -75), (224.2, -67.4), (219.4, -58)]
    k.sheet('sand', mid, lambda x, z: base(x, z) + .12)
    r = random.Random(9)
    for i in range(14):                               # blue tarpaulins and stacked steel
        x, z = r.uniform(222, 233), r.uniform(-76, -50)
        y = base(x, z)
        if i % 3:
            k.box('tarp', x - 1.6, x + 1.6, y, y + r.uniform(.3, .7), z - .9, z + .9, skip='b')
        else:
            for j in range(5):
                k.box('rustpost', x - 3, x + 3, y + .1 + .22 * (j // 3), y + .28 + .22 * (j // 3), z + j % 3 * .3, z + j % 3 * .3 + .2)
    # Drilling rig.
    x, z = 229.4, -64.
    y = base(x, z) + .1
    for s in (-1, 1):
        k.box('dark', x + s * 1.3 - .35, x + s * 1.3 + .35, y, y + .9, z - 2.4, z + 2.4, skip='b')
    k.box('yellow', x - 1.5, x + 1.5, y + .9, y + 2.7, z - 1., z + 2.6)
    k.box('ivorytile', x - 1.5, x - .3, y + .9, y + 3., z - 2.2, z - 1.)
    k.box('rustpost', x - .3, x + .3, y, y + 19, z - 3.1, z - 2.6)
    k.box('yellow', x - .5, x + .5, y + 4, y + 6.6, z - 3.4, z - 2.5)
    k.tube('steel', [(x, y + .2, z - 3.5), (x, y + 18, z - 3.5)], .22, 8)
    k.tube('steel', [(x, y + 2.6, z + 1.6), (x, y + 13, z - 2.6)], .09, 5)
    # Excavator.
    x, z = 226.2, -54.4
    y = base(x, z) + .1
    for s in (-1, 1):
        k.box('dark', x - 1.9, x + 1.9, y, y + .8, z + s * 1.1 - .28, z + s * 1.1 + .28, skip='b')
    k.box('orange', x - 1.8, x + 1.2, y + .9, y + 2., z - 1.2, z + 1.2)
    k.box('dark', x - .2, x + 1.2, y + 2., y + 2.9, z - 1.1, z - .1)
    k.tube('orange', [(x + 1., y + 1.8, z + .3), (x + 3.4, y + 4.4, z + .3), (x + 5.8, y + 3., z + .3)], .24, 6)
    k.tube('orange', [(x + 5.8, y + 3., z + .3), (x + 5.4, y + .9, z + .3)], .18, 6)
    k.box('dark', x + 4.9, x + 5.9, y + .2, y + 1., z - .3, z + .9)


def build():
    k = Kit()
    culture(k)
    academic(k)
    museum(k)
    site(k)
    return k
