"""Myeongjingwan (1958). Plan from aerial measurement, heights and bays from calibrated photographs.
See research/2026-12-31/README.md for the source of each number."""
import math

from kit import Kit, frame

FRONT = 55.5                    # z of the tower face
COURT = 2.5                     # forecourt level
WING, PAV, END = 5.1, 31.4, 42.3
WING_Z, WING_BACK = FRONT + 3.85, FRONT + 13.9
PAV_Z, PAV_BACK = FRONT + .5, FRONT + 27.1
EAVE, GABLE_EAVE, RIDGE, APEX = 15.45, 15.1, 17.75, 18.07
LEVELS = [(3.50, 5.93), (7.43, 9.85), (11.45, 13.87)]
LIGHT, MULLION = .91, .29
RECESS = .30


def span(n):
    return n * LIGHT + (n - 1) * MULLION


def window(k, fr, mid, n, y0, y1, surround=True, detail=True, seed=0):
    """n steel lights between stone mullions. Returns the opening for the wall cutter."""
    w = span(n)
    a, b = mid - w / 2, mid + w / 2
    # Dressed reveal.
    p = lambda x, y, d: fr(x, y, d)
    k.quad('dressed', p(a, y0, 0), p(a, y1, 0), p(a, y1, -RECESS), p(a, y0, -RECESS))
    k.quad('dressed', p(b, y0, -RECESS), p(b, y1, -RECESS), p(b, y1, 0), p(b, y0, 0))
    k.quad('dressed', p(a, y1, 0), p(b, y1, 0), p(b, y1, -RECESS), p(a, y1, -RECESS))
    k.quad('dressed', p(a, y0, -RECESS), p(b, y0, -RECESS), p(b, y0 - .03, .02), p(a, y0 - .03, .02))
    if surround:
        s, t, out = .235, .085, .045
        for x0, x1, u0, u1 in ((a - s, a, y0 - s, y1 + s), (b, b + s, y0 - s, y1 + s), (a, b, y1, y1 + s), (a, b, y0 - s, y0)):
            k.bar('dressed', fr, x0, x1, u0, u1, -.01, out - .035)
        # The raised outer fillet reads as a double line in raking light.
        for x0, x1, u0, u1 in ((a - s, a - t, y0 - s, y1 + s), (b + t, b + s, y0 - s, y1 + s), (a - t, b + t, y1 + t, y1 + s), (a - t, b + t, y0 - s, y0 - t)):
            k.bar('dressed', fr, x0, x1, u0, u1, 0, out)
    h = y1 - y0
    for i in range(n):
        l = a + i * (LIGHT + MULLION)
        r = l + LIGHT
        if i:
            k.bar('dressed', fr, l - MULLION, l, y0, y1, -RECESS, -.045)
            if detail:
                k.bar('dressed', fr, l - MULLION * .76, l - MULLION * .24, y0, y1, -.05, -.005)
        rails = (y1 - .39 * h, y1 - .625 * h)
        code = (seed * 7 + i * 5) % 11
        for j, (lo, hi) in enumerate(((rails[0], y1), (rails[1], rails[0]), (y0, rails[1]))):
            pane = 'glass_film' if j == 2 and code % 3 else 'glass_lit' if code == 4 and j < 2 else 'glass'
            k.quad(pane, p(l, lo, -.275), p(r, lo, -.275), p(r, hi, -.275), p(l, hi, -.275))
        f = .05
        for x0, x1, u0, u1 in ((l, l + f, y0, y1), (r - f, r, y0, y1), (l, r, y1 - f, y1), (l, r, y0, y0 + f * 1.3)):
            k.bar('steel', fr, x0, x1, u0, u1, -.29, -.215)
        for y in rails:
            k.bar('steel', fr, l, r, y - .028, y + .028, -.29, -.205)
        if detail and code % 2:
            k.bar('steel', fr, (l + r) / 2 - .018, (l + r) / 2 + .018, y0, rails[1], -.29, -.225)
    return a, b, y0, y1


def louvre(k, fr, mid, y0, y1):
    a, b = mid - .93, mid + .93
    for i in range(3):
        l = mid - .72 + i * .56
        k.quad('dark', fr(l, y0, -.2), fr(l + .32, y0, -.2), fr(l + .32, y1, -.2), fr(l, y1, -.2))
        for j in range(5):
            y = y0 + (j + .5) * (y1 - y0) / 5
            k.quad('steel', fr(l, y - .07, -.06), fr(l + .32, y - .07, -.06), fr(l + .32, y + .05, -.17), fr(l, y + .05, -.17))
    for l, r in ((a, mid - .72), (mid - .40, mid - .16), (mid + .16, mid + .40), (mid + .72, b)):
        k.bar('dressed', fr, l, r, y0, y1, -.2, .02)
    k.bar('dressed', fr, a, b, y1, y1 + .2, -.2, .035)
    k.bar('dressed', fr, a, b, y0 - .2, y0, -.2, .05)
    return a, b, y0 - .2, y1 + .2


def gable(k, fr, x0, x1, eave, apex, hole, mat):
    """Triangular wall above the eaves, pierced by the small triple louvre."""
    from kit import TILE
    t, m = TILE[mat], (x0 + x1) / 2
    top = lambda x: eave + (apex - eave) * (1 - abs(x - m) / ((x1 - x0) / 2))
    a, b, c, d = hole
    xs = sorted({x0, (x0 + a) / 2, a, m, b, (x1 + b) / 2, x1})
    for l, r in zip(xs, xs[1:]):
        bands = [(eave, eave, top(l), top(r))]
        if a - 1e-6 <= l and r <= b + 1e-6:
            bands = [(eave, eave, c, c), (d, d, top(l), top(r))]
        for u0, u1, v0, v1 in bands:
            q = [(l, u0), (r, u1), (r, v1), (l, v0)]
            q = [e for i, e in enumerate(q) if i == 0 or e != q[i - 1]]
            if len(q) > 2:
                k.poly(mat, [fr(x, y, 0) for x, y in q], [(x / t, y / t) for x, y in q])


def plinth(k, fr, x0, x1, y0):
    k.bar('mj_wall', fr, x0, x1, y0, 3.06, -.02, .10)
    k.bar('dressed', fr, x0, x1, 3.06, 3.20, -.02, .13)


def roof(k, x0, x1, z0, z1, eave, ridge, along):
    """Standing-seam gable roof. along is the ridge axis."""
    over, seam = .28, .46
    if along == 'x':
        mid, half = (z0 + z1) / 2, (z1 - z0) / 2 + over
        P = lambda s, t, side: (s, ridge - (ridge - eave) * t, mid + side * half * t)
        lo, hi = x0, x1
    else:
        mid, half = (x0 + x1) / 2, (x1 - x0) / 2 + over
        P = lambda s, t, side: (mid + side * half * t, ridge - (ridge - eave) * t, s)
        lo, hi = z0, z1
    n = round((hi - lo) / seam)
    for side in (-1, 1):
        for i in range(n):
            a, b = lo + (hi - lo) * i / n, lo + (hi - lo) * (i + 1) / n
            k.quad('roofing', P(a, 1, side), P(b, 1, side), P(b, 0, side), P(a, 0, side))
            c, d, h = a - .013, a + .013, .055
            q = [P(c, 1, side), P(d, 1, side), P(d, 0, side), P(c, 0, side)]
            u = [(x, y + h, z) for x, y, z in q]
            k.quad('roofing', *u)
            k.quad('roofing', q[0], u[0], u[3], q[3])
            k.quad('roofing', q[1], q[2], u[2], u[1])
            k.quad('roofing', q[0], q[1], u[1], u[0])
        # Gutter and fascia close the eaves.
        g = lambda s, dy, out: tuple(map(sum, zip(P(s, 1, side), (0, dy, side * out) if along == 'x' else (side * out, dy, 0))))
        k.quad('gutter', g(lo, .05, .1), g(hi, .05, .1), g(hi, -.13, .1), g(lo, -.13, .1))
        k.quad('gutter', g(lo, .05, -.02), g(hi, .05, -.02), g(hi, .05, .1), g(lo, .05, .1))
        k.quad('gutter', g(lo, -.13, .1), g(hi, -.13, .1), g(hi, -.13, -.32), g(lo, -.13, -.32))
    k.tube('gutter', [P(lo, 0, 1), P(hi, 0, 1)], .075, 6, cap=False)


def verge(k, fr, x0, x1, eave, apex):
    """Metal coping along a gable, with the small return at each eave."""
    m = (x0 + x1) / 2
    for s in (-1, 1):
        e = m + s * ((x1 - x0) / 2 + .28)
        slope = (apex - eave) / ((x1 - x0) / 2)
        y = eave - slope * .28
        for d0, d1, h0, h1, mat in ((-.3, .17, .02, .10, 'gutter'), (-.02, .11, -.16, .02, 'dressed')):
            a, b = (e, y + h0), (m, apex + h0)
            c, f = (m, apex + h1), (e, y + h1)
            q = [fr(*v, d1) for v in (a, b, c, f)]
            k.quad(mat, *q)
            k.quad(mat, fr(*f, d1), fr(*c, d1), fr(*c, d0), fr(*f, d0))
            k.quad(mat, fr(*a, d0), fr(*b, d0), fr(*b, d1), fr(*a, d1))
        k.bar('gutter', fr, min(e, e - s * .5), max(e, e - s * .5), y - .10, y + .06, -.02, .2)


def pipe(k, fr, x, y0, y1):
    k.bar('downpipe', fr, x - .12, x + .12, y1 - .32, y1, .03, .26)
    k.bar('downpipe', fr, x - .05, x + .05, y0, y1 - .32, .06, .16)
    for i in range(4):
        y = y0 + (i + .6) * (y1 - y0) / 4.4
        k.bar('downpipe', fr, x - .075, x + .075, y, y + .05, .0, .17)


def wings(k):
    front = frame(0, WING_Z, -1, 0)
    back = frame(0, WING_BACK, 1, 0)
    bays = [(7.285, 2), (11.28, 3), (15.87, 3), (20.44, 3), (25.0, 3), (28.98, 2)]
    for s in (-1, 1):
        lo, hi = sorted((s * WING, s * PAV))
        holes = [window(k, front, s * x, n, y0, y1, seed=i * 3 + j + (s > 0) * 19)
                 for i, (x, n) in enumerate(bays) for j, (y0, y1) in enumerate(LEVELS)]
        k.wall('mj_wall', front, lo, hi, 0, EAVE, holes)
        plinth(k, front, lo, hi, 1.)
        k.bar('dressed', front, lo, hi, EAVE - .30, EAVE - .08, 0, .07)
        for x in (13.6, 22.7, 31.18):
            pipe(k, front, s * x, 2.5, 14.9)
        # Towards the garden the two upper floors are rendered.
        a, b = (WING, PAV) if s > 0 else (-PAV, -WING)
        rear = [window(k, back, s * x, 3, y0, y1, surround=j == 0, detail=False, seed=i + j * 5)
                for i, x in enumerate((8.6, 13.2, 17.8, 22.4, 27.0)) for j, (y0, y1) in enumerate(LEVELS)]
        k.wall('mj_wall', back, a, b, -1.5, 7.0, [h for h in rear if h[3] < 7])
        k.wall('render', back, a, b, 7.0, EAVE, [h for h in rear if h[2] > 7])
        k.bar('dressed', back, a, b, 6.86, 7.06, 0, .10)
        for x in (10.9, 24.7):
            pipe(k, back, s * x, 0, 14.9)
        x0, x1 = sorted((s * WING, s * (PAV + END) / 2))
        roof(k, x0, x1, WING_Z, WING_BACK, EAVE, RIDGE, 'x')


def pavilions(k):
    mid, half = (PAV + END) / 2, (END - PAV) / 2
    for s in (-1, 1):
        c = s * mid
        front, back = frame(c, PAV_Z, -1, 0), frame(c, PAV_BACK, 1, 0)
        holes = [window(k, front, x, n, y0, y1, seed=i + j * 4 + (s > 0) * 7)
                 for i, (x, n) in enumerate(((-3.34, 1), (0, 3), (3.34, 1))) for j, (y0, y1) in enumerate(LEVELS)]
        k.wall('mj_wall', front, -half, half, 0, GABLE_EAVE, holes)
        gable(k, front, -half, half, GABLE_EAVE, APEX, louvre(k, front, 0, 15.30, 16.35), 'mj_wall')
        plinth(k, front, -half, half, 1.)
        verge(k, front, -half, half, GABLE_EAVE, APEX)
        # Rear gable: rock-faced ground floor, string course, smooth artificial stone above.
        holes = [window(k, back, x, n, y0, y1, surround=j == 0, seed=i + j * 4 + 31)
                 for i, (x, n) in enumerate(((-3.34, 1), (0, 3), (3.34, 1))) for j, (y0, y1) in enumerate(LEVELS)]
        k.wall('mj_wall', back, -half, half, -3, 6.95, [h for h in holes if h[3] < 7])
        k.wall('render', back, -half, half, 6.95, GABLE_EAVE, [h for h in holes if h[2] > 7])
        gable(k, back, -half, half, GABLE_EAVE, APEX, louvre(k, back, 0, 15.30, 16.35), 'render')
        k.bar('dressed', back, -half - .08, half + .08, 6.83, 7.05, 0, .11)
        verge(k, back, -half, half, GABLE_EAVE, APEX)
        # Outer flank: windows either side of the stair bay.
        side = frame(s * END, PAV_Z if s < 0 else PAV_BACK, 0, 1 if s < 0 else -1)
        L = PAV_BACK - PAV_Z
        spots = [(1.9, 1), (5.0, 3), (8.1, 1), (L - 8.1, 1), (L - 5.0, 3), (L - 1.9, 1)]
        holes = [window(k, side, x, n, y0, y1, seed=i + j * 6 + 11) for i, (x, n) in enumerate(spots) for j, (y0, y1) in enumerate(LEVELS)]
        k.wall('mj_wall', side, 0, L, -3, EAVE - .3, holes)
        plinth(k, side, 0, L, 1.)
        a, b = L / 2 - 3.3, L / 2 + 3.3
        k.bar('mj_wall', side, a, b, 1, 14.3, 0, .55)
        k.bar('dressed', side, a - .06, b + .06, 14.3, 14.5, 0, .64)
        for i in range(4):
            x = a + .45 + i * (b - a - .9) / 3
            k.bar('mj_wall', side, x - .42, x + .42, 1, 13.4, .55, 1.0)
            k.bar('dressed', side, x - .46, x + .46, 13.4, 13.62, .5, 1.05)
            if i < 3:
                u = x + .72
                w = x + (b - a - .9) / 3 - .72
                k.quad('glass', side(u, 4.1, .57), side(w, 4.1, .57), side(w, 13.1, .57), side(u, 13.1, .57))
                for y in [4.1 + j * .9 for j in range(11)]:
                    k.bar('steel', side, u, w, y - .025, y + .025, .55, .61)
                for q in (u, (u + w) / 2, w):
                    k.bar('steel', side, q - .025, q + .025, 4.1, 13.1, .55, .62)
        for x in (3.3, 10.1, L - 10.1, L - 3.3):
            pipe(k, side, x, 2.5, 14.7)
        # Garden side of the pavilion, beyond the wing.
        inner = frame(s * PAV, PAV_BACK if s < 0 else WING_BACK, 0, -1 if s < 0 else 1)
        D = PAV_BACK - WING_BACK
        holes = [window(k, inner, x, 3, y0, y1, surround=j == 0, detail=False, seed=i + j) for i, x in enumerate((3.2, 8.6)) for j, (y0, y1) in enumerate(LEVELS)]
        k.wall('mj_wall', inner, 0, D, -1.5, 7, [h for h in holes if h[3] < 7])
        k.wall('render', inner, 0, D, 7, EAVE - .3, [h for h in holes if h[2] > 7])
        k.bar('dressed', inner, 0, D, 6.86, 7.06, 0, .10)
        # Short return between pavilion and wing on the plaza side.
        ret = frame(s * PAV, WING_Z if s < 0 else PAV_Z, 0, -1 if s < 0 else 1)
        k.wall('mj_wall', ret, 0, WING_Z - PAV_Z, 0, EAVE)
        x0, x1 = sorted((s * PAV, s * END))
        roof(k, x0, x1, PAV_Z, PAV_BACK, GABLE_EAVE, APEX, 'z')


def tower(k):
    fr = frame(0, FRONT, -1, 0)
    T, B = 5.05, FRONT + 16.1
    top, wall_top = 25.2, 24.0
    pier, chamfer = 2.12, .30
    for s in (-1, 1):
        a, b = sorted((s * pier, s * (T - chamfer)))
        k.wall('mj_wall', fr, a, b, 0, top - .25)
        # Splayed corner with a thin roll moulding on either side.
        c0, c1 = fr(s * (T - chamfer), 0, 0), fr(s * T, 0, -chamfer)
        w = chamfer * math.sqrt(2) / 4.2
        k.quad('mj_wall', c0, c1, (c1[0], top - .25, c1[2]), (c0[0], top - .25, c0[2]), uv=((0, 0), (w, 0), (w, 6), (0, 6)))
        k.tube('dressed', [(c0[0], 0, c0[2]), (c0[0], top - .3, c0[2])], .045, 6, cap=False)
        k.tube('dressed', [(c1[0], 0, c1[2]), (c1[0], top - .3, c1[2])], .045, 6, cap=False)
        # Return of the pier into the central recess.
        k.quad('mj_wall', fr(s * pier, 0, 0), fr(s * pier, top - .25, 0), fr(s * pier, top - .25, -.42), fr(s * pier, 0, -.42))
        # Pier block above the parapet.
        x0, x1 = sorted((s * (pier - .03), s * (T + .06)))
        for y0, y1, g in ((top - .25, top - .12, .07), (top - .12, top, .02)):
            k.box('dressed', min(-x0, -x1) - g + .03, max(-x0, -x1) + g - .03, y0, y1, FRONT - g, FRONT + 2.9)
        k.box('mj_wall', *sorted((s * pier, s * (T - .02))), wall_top - 1, top - .2, FRONT + .1, FRONT + 2.8)
        k.box('mj_wall', *sorted((s * (T - 3.0), s * (T - .02))), wall_top - 1, top - .35, B - 3.6, B - .02)
        k.box('dressed', *sorted((s * (T - 3.05), s * (T + .05))), top - .35, top - .15, B - 3.65, B + .05)
        # Flank with single and triple slits under a shallow crenellated parapet.
        side = frame(s * T, FRONT if s < 0 else B, 0, 1 if s < 0 else -1)
        L = B - FRONT
        at = (lambda n: n) if s < 0 else (lambda n: L - n)
        holes = []
        for n in (4.12, 6.6, 7.46, 8.32, 10.86):
            a, b = sorted((at(n - .27), at(n + .27)))
            for y0, y1 in ((18.85, 21.15),):
                holes.append((a, b, y0, y1))
                k.quad('glass', side(a, y0, -.3), side(b, y0, -.3), side(b, y1, -.3), side(a, y1, -.3))
                for x0, x1, u0, u1 in ((a - .12, a, y0 - .1, y1 + .12), (b, b + .12, y0 - .1, y1 + .12), (a, b, y1, y1 + .12), (a, b, y0 - .1, y0)):
                    k.bar('dressed', side, x0, x1, u0, u1, -.3, .035)
                k.bar('steel', side, a, b, (y0 + y1) / 2 - .03, (y0 + y1) / 2 + .03, -.3, -.22)
        k.wall('mj_wall', side, .3 if s < 0 else 0, L if s < 0 else L - .3, 0, wall_top + .15, holes)
        i, n = 0, 9
        w = (L - 6.6) / n
        for i in range(n):
            a = 2.9 + i * w
            u, v = sorted((at(a + .16), at(a + w - .16)))
            k.bar('mj_wall', side, u, v, wall_top + .15, wall_top + .62, -.45, 0, back=True)
            k.bar('dressed', side, u - .03, v + .03, wall_top + .62, wall_top + .74, -.48, .04, back=True)
        u, v = sorted((at(2.9), at(L - 3.6)))
        k.bar('dressed', side, u, v, wall_top + .02, wall_top + .17, -.45, .04, back=True)
        pipe(k, side, at(2.75), 16, 23.6)
        pipe(k, side, at(12.4), 16, 23.6)
        # Angle buttress in two stages, each with a sloping weathering.
        for x0, x1, d, y0, y1 in ((3.36, 4.66, .55, 0, 17.35), (3.22, 4.80, 1.0, 0, 9.75)):
            u, v = sorted((s * x0, s * x1))
            k.bar('mj_wall', fr, u, v, y0, y1, 0, d)
            weathering(k, fr, u - .05, v + .05, y1, d + .06, .42)
        for n0, n1, d, y1 in ((.35, 1.75, .72, 17.1), (.25, 1.95, 1.1, 9.5)):
            u, v = sorted((at(n0), at(n1)))
            k.bar('mj_wall', side, u, v, 0, y1, 0, d)
            weathering(k, side, u - .05, v + .05, y1, d + .06, .5)
        k.bar('dressed', fr, *sorted((s * 3.12, s * 4.9)), 3.02, 3.2, 0, 1.12)
        k.bar('mj_wall', fr, *sorted((s * 3.14, s * 4.88)), 1, 3.02, 0, 1.1)
    # Rear face and flat roof.
    back = frame(0, B, 1, 0)
    holes = [window(k, back, x, 3, y0, y1, surround=False, detail=False, seed=3) for x in (-2.3, 2.3) for y0, y1 in LEVELS + [(16.2, 18.4)]]
    k.wall('mj_wall', back, -T, T, -1.5, wall_top + .6, holes)
    for i in range(5):
        for j in range(8):
            a, b, c, d = -T + i * T * .4, -T + (i + 1) * T * .4, FRONT + j * (B - FRONT) / 8, FRONT + (j + 1) * (B - FRONT) / 8
            k.quad('membrane', *((x, wall_top - .4, z) for x, z in ((a, d), (b, d), (b, c), (a, c))))
    recess = lambda x, y, d: fr(x, y, d - .42)
    tall_window(k, recess, fr)


def weathering(k, fr, x0, x1, y, d, rise):
    p = fr
    k.quad('dressed', p(x0, y, d), p(x1, y, d), p(x1, y + .10, d), p(x0, y + .10, d))
    k.quad('dressed', p(x0, y + .10, d), p(x1, y + .10, d), p(x1, y + rise, 0), p(x0, y + rise, 0))
    for x in (x0, x1):
        k.poly('dressed', [p(x, y, 0), p(x, y, d), p(x, y + .10, d), p(x, y + rise, 0)])
    k.quad('dressed', p(x0, y, 0), p(x1, y, 0), p(x1, y, d), p(x0, y, d))


def tall_window(k, rec, fr):
    y0, y1, W, M = 8.5, 21.11, 1.61, .17
    rows = 17
    h = (y1 - y0) / rows
    tinted = {4, 5, 9, 10, 15}
    for s in (-1, 1):
        # Stepped jamb between the pier and the glass.
        for a, b, d in ((1.98, 2.12, .10), (1.80, 1.98, .02), (W, 1.80, -.07)):
            k.bar('dressed', rec, *sorted((s * a, s * b)), 7.9, y1 + .52, -.3, d)
        for col in range(2):
            a = M + col * (W - M) / 2
            b = a + (W - M) / 2
            u, v = sorted((s * a, s * b))
            for r in range(rows):
                lo = y1 - (r + 1) * h
                k.quad('glass_violet' if r + 1 in tinted else 'glass', *(rec(x, y, -.22) for x, y in ((u, lo), (v, lo), (v, lo + h), (u, lo + h))))
        for x in (M, (M + W) / 2, W):
            k.bar('steel', rec, s * x - .03, s * x + .03, y0, y1, -.24, -.14)
        for r in range(rows + 1):
            k.bar('steel', rec, *sorted((s * M, s * W)), y1 - r * h - .028, y1 - r * h + .028, -.24, -.15)
        # Head moulding, blind tracery, string course and the plain course above.
        a, b = sorted((s * M, s * 2.12))
        for lo, hi, d in ((y1, y1 + .16, -.04), (y1 + .16, y1 + .34, .03), (y1 + .34, y1 + .54, .10)):
            k.bar('dressed', rec, a, b, lo, hi, -.2, d)
        k.bar('dressed', rec, a, b, 21.62, 22.66, -.1, .04)
        for x in (.36, .80, 1.24, 1.68, 2.05):
            k.bar('dressed', rec, s * x - .045, s * x + .045, 21.72, 22.60, .04, .16)
        k.bar('dressed', rec, a, b, 22.60, 22.80, -.1, .20)
        k.bar('mj_wall', rec, a, b, 22.80, 24.0, -.35, .08, back=True)
        for x0, x1 in ((1.74, 2.12), (.78, 1.49), (.17, .52)):
            u, v = sorted((s * x0, s * x1))
            k.bar('mj_wall', rec, u, v, 24.0, 24.72, -.30, .06, back=True)
            k.bar('dressed', rec, u - .04, v + .04, 24.72, 24.90, -.34, .11, back=True)
        k.bar('dressed', rec, a, b, 23.94, 24.06, -.33, .10, back=True)
    # The central rib runs from the door arch to a pinnacle above the parapet.
    for a, d0, d1 in ((M, -.25, .12), (M * .62, .12, .26), (M * .3, .26, .34)):
        k.bar('dressed', rec, -a, a, 7.9, 24.95, d0, d1)
    k.lathe('dressed', *(lambda q: (q[0], q[2]))(rec(0, 0, .1)), [(.20, 24.95), (.22, 25.05), (.12, 25.12), (0, 25.62)], 4, math.pi / 4)
    x, _, z = rec(0, 0, -1.2)
    k.tube('steel', [(x, 24, z), (x, 30.5, z)], [.05, .02], 6)
    k.bar('mj_wall', rec, -2.12, 2.12, 0, 8.5, -.4, -.2)


def portal(k):
    """Shallow porch with a four-centred arch, ribbed parapet and hanging keystone."""
    F, D = frame(0, FRONT - 1.35, -1, 0), 1.35
    pier0, pier1, crown, spring, half = 1.62, 3.05, 6.02, 4.75, 1.42
    for s in (-1, 1):
        a, b = sorted((s * pier0, s * pier1))
        k.bar('mj_wall', F, a, b, COURT - .5, 8.25, -D, .16)
        k.bar('dressed', F, a - .06, b + .06, 8.25, 8.40, -D, .22)
        k.bar('dressed', F, a, b, 8.40, 8.52, -D, .14)
        k.bar('dressed', F, a - .05, b + .05, COURT, 3.06, -D, .26)
        # Lantern beside the door.
        x = s * 2.34
        k.bar('steel', F, x - .05, x + .05, 4.92, 5.0, .16, .36)
        k.bar('lamp', F, x - .10, x + .10, 4.50, 4.88, .22, .42)
        k.bar('steel', F, x - .13, x + .13, 4.88, 4.95, .19, .45)
        k.bar('steel', F, x - .11, x + .11, 4.44, 4.50, .21, .43)
    # Ribbed parapet above the arch.
    k.bar('dressed', F, -pier0, pier0, 6.90, 7.98, -.3, -.04)
    for i in range(11):
        x = -1.5 + i * .3
        if abs(x) > .2:
            k.bar('dressed', F, x - .035, x + .035, 6.98, 7.86, -.04, .05)
    k.bar('dressed', F, -pier0, pier0, 7.86, 8.10, -.35, .12)
    k.bar('dressed', F, -pier0, pier0, 6.72, 6.92, -.3, .10)
    k.bar('dressed', F, -.17, .17, 5.86, 8.12, -.2, .20)
    k.bar('dressed', F, -.10, .10, 5.72, 8.05, .20, .31)

    def arch(r):
        """Tudor profile as (x, y), scaled outwards by r."""
        w, out = half + r, []
        for i in range(25):
            t = math.pi * i / 24
            c, q = math.cos(t), math.sin(t)
            y = q**.82 * (crown + r - spring) * .86 + (1 - abs(c))**1.25 * (crown + r - spring) * .14
            out.append((w * math.copysign(abs(c)**.86, c), spring + y))
        return [(w, COURT)] + out + [(-w, COURT)]
    # Splayed orders of the arch.
    orders = [(0.0, -.62), (.07, -.46), (.09, -.46), (.15, -.26), (.17, -.26), (.22, -.06), (.27, .05)]
    for (r0, d0), (r1, d1) in zip(orders, orders[1:]):
        p, q = arch(r0), arch(r1)
        for i in range(len(p) - 1):
            k.quad('dressed', F(*p[i], d0), F(*p[i + 1], d0), F(*q[i + 1], d1), F(*q[i], d1))
    q, top = arch(.27), 6.74
    for i in range(1, len(q) - 2):
        (a, b), (c, d) = q[i], q[i + 1]
        k.quad('dressed', F(a, b, .02), F(a, top, .02), F(c, top, .02), F(c, d, .02))
    # Soffit from the arch back to the doors.
    p = arch(0)
    for i in range(len(p) - 1):
        k.quad('dressed', F(*p[i], -.62), F(*p[i], -D - .55), F(*p[i + 1], -D - .55), F(*p[i + 1], -.62))
    G = lambda x, y, d: F(x, y, d - D - .5)
    k.bar('dark', G, -1.5, 1.5, 2.9, 6.1, -.12, -.06)
    for x0, x1, a, b in ((-1.36, -.92, 2.95, 4.42), (-.88, -.02, 2.95, 4.42), (.02, .88, 2.95, 4.42), (.92, 1.36, 2.95, 4.42), (-1.36, -.02, 4.54, 5.72), (.02, 1.36, 4.54, 5.72)):
        k.quad('glass', G(x0, a, 0), G(x1, a, 0), G(x1, b, 0), G(x0, b, 0))
    for x in (-1.40, -.90, 0, .90, 1.40):
        k.bar('alu', G, x - .035, x + .035, 2.95, 5.72, -.02, .06)
    for y in (2.98, 4.48, 5.74):
        k.bar('alu', G, -1.42, 1.42, y - .045, y + .045, -.02, .06)
    for x in (-.12, .12):
        k.bar('alu', G, x - .016, x + .016, 3.4, 4.2, .06, .12)
    # Three granite steps from the forecourt.
    for i in range(3):
        k.box('granite', -2.5 + i * .3, 2.5 - i * .3, COURT + i * .15 - .02, COURT + (i + 1) * .15, FRONT - 2.75 + i * .36, FRONT + .7)


def footprint():
    """Outline at walking height, clockwise from the tower."""
    porch, right = FRONT - 1.35, [(5.05, FRONT - .9), (6.1, FRONT - .9), (6.1, WING_Z), (PAV, WING_Z), (PAV, PAV_Z), (END, PAV_Z), (END + 1.05, FRONT + 9), (END + 1.05, PAV_BACK - 9),
                                  (END, PAV_BACK), (PAV, PAV_BACK), (PAV, WING_BACK), (5.05, WING_BACK), (5.05, FRONT + 16.1)]
    right = [(1.5, FRONT + .7), (1.5, porch), (3.2, porch), (3.2, FRONT - 1.05)] + right
    return right + [(-x, z) for x, z in reversed(right)]


def build():
    k = Kit()
    k.walk.wall(footprint())
    k.walk.draw('building', footprint())
    for i in range(3):
        a, b, y = -2.5 + i * .3, FRONT - 2.75 + i * .36, COURT + (i + 1) * .15
        k.walk.floor([(a, b), (-a, b), (-a, FRONT + .7), (a, FRONT + .7)], y)
    wings(k)
    pavilions(k)
    tower(k)
    portal(k)
    return k
