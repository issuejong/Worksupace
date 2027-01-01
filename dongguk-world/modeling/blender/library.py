"""Central library, C10 (2002, extended 2009). Levels and the front were solved from the photographs of
2025-03-18 and 2026-06-15, the plan from the aerial view. The curved west side is only known from above."""
import math

from facade import box_wall, curtain, edges, glazing, pane, parapet, reveal, ribbon
from kit import Kit, frame
from layout import FOOT

E, N, S = -58.8, 34., 97.5
SOFFIT, DECK, ROOF, TOP = 6.65, 7.8, 10.55, 11.2
PORCH = (-69., 45.6)                              # back wall and side wall of the entrance porch
SET = -61.3                                       # upper wall behind the open terrace
EYE = (-64.4, 40.), 3.1                           # round opening above the porch


def grid(k, fr, x0, x1, low=0):
    """Green grid glazing between the floor and the stone band: clear panes at eye level, three rows of green panels, dark
    glass above. low leaves out that many rows at the foot."""
    n, rows = max(1, round((x1 - x0) / 1.12)), (.35, .95, 1.6, 2.2, 2.85, 3.5, 4.25, 5., 5.75, 6.1)
    for a, b, mat in ((0, 2, 'glass_teal'), (2, 5, 'emerald'), (5, 9, 'glass_film')):
        a = max(a, low)
        if a < b:
            glazing(k, fr, x0, x1, rows[a], rows[b], n, rows[a + 1:b], -.2, mat, 'greysteel', .07, .1)
    k.quad('whitestone', fr(x0, 6.1, 0), fr(x1, 6.1, 0), fr(x1, 6.1, -.3), fr(x0, 6.1, -.3))
    for x in (x0, x1):
        k.quad('whitestone', fr(x, rows[low], -.3), fr(x, rows[low], 0), fr(x, 6.1, 0), fr(x, 6.1, -.3))
    k.quad('whitestone', fr(x0, rows[low], -.3), fr(x1, rows[low], -.3), fr(x1, rows[low], 0), fr(x0, rows[low], 0))


def panes(k, fr, x0, x1, y0, y1, win, doors=()):
    """Stone wall with upright windows of two by three panes. doors are left open."""
    k.wall('whitestone', fr, x0, x1, y0, y1, [*win, *doors])
    for w in win:
        reveal(k, fr, *w, -.2, 'whitestone')
        h = (w[3] - w[2]) / 3
        glazing(k, fr, *w, 2 if w[1] - w[0] > .8 else 1, (w[2] + h, w[2] + 2 * h) if h > .4 else (), -.2, 'glass_teal', 'greysteel', .07, .09)


def doorway(k, fr, a, b, y=.3):
    """Recessed glass door under a flat canopy."""
    k.bar('greysteel', fr, a, b, y, y + 2.5, -.3, -.24)
    glazing(k, fr, a + .1, b - .1, y, y + 2.4, 2 if b - a < 2.4 else 3, (y + 2.05,), -.22, 'glass', 'alu', .08, .08)
    k.bar('panel_white', fr, a - .5, b + .5, y + 2.55, y + 2.85, 0, 1.5)


def east(k):
    fr = frame(E, S, 0, -1)                        # x runs north
    s = lambda z: S - z
    a, b, c = s(54.2), s(PORCH[1]), s(35.1)
    # Glazed corner, a pier, then upright windows below a band of glass, and a bay glazed to the ground. Read from a
    # walking video of November 2024.
    k.wall('whitestone', fr, 0, a, -1.6, .35)
    grid(k, fr, .3, 5.9)
    k.wall('whitestone', fr, 0, .3, .35, 6.1)
    k.wall('whitestone', fr, 5.9, 7.5, .35, 6.1)
    band = a - 5.6
    grid(k, fr, 7.5, band, 4)
    grid(k, fr, band, a - .2)
    panes(k, fr, 7.5, band, .35, 2.85, [(x, x + 1.3, .6, 2.55) for x in (8.6 + i * 3.62 for i in range(8))])
    k.wall('whitestone', fr, a - .2, a, .35, 6.1)
    k.wall('whitestone', fr, 0, a, 6.1, 7.2)
    glazing(k, fr, .1, a - .1, 7.2, ROOF, round(a / 2.4), (), -.12, 'channel', 'alu', .05, .06)
    k.bar('alu', fr, 0, a, 7.2, 7.27, -.15, .06)
    # Plain wall beside the porch with the side entrance.
    win = [(s(z) - .4, s(z) + .4, 5.05, 5.85) for z in (51.9, 48.1)] + [(s(z) - .3, s(z) + .3, 1.2, 1.85) for z in (48.8, 46.9)]
    door = s(53.4), s(50.6)
    k.wall('whitestone', fr, a, b, -1.2, DECK, win + [(*door, .05, 2.6)])
    reveal(k, fr, *door, .05, 2.6, -.3, 'whitestone')
    doorway(k, fr, *door, .1)
    for w in win:
        reveal(k, fr, *w, -.3, 'whitestone')
        pane(k, fr, *w, -.3, 'glass')
    k.label(fr, '중앙도서관', s(49.9), 1.5, .03, 1.5, .3, '#a98d4a')
    # Lintel, terrace edge and the open white frame above it.
    k.bar('whitestone', fr, b, c + 1.1, SOFFIT, DECK, -.5, 0)
    k.bar('whitestone', fr, a, c + 1.1, DECK, DECK + .12, -.5, .04)
    for x, d in ((E, 0), (E - 2.3, 0)):
        k.box('panel_white', x - .24, x + .06, 10.62, 11.24, 35.1, 54.2)
    for i in range(9):
        z = 36.2 + i * 2.2
        k.box('panel_white', E - 2.3, E - .2, 10.8, 11.0, z - .08, z + .08, skip='we')
    k.box('panel_white', E - .24, E + .06, DECK, 11.24, 53.8, 54.2)
    k.bar('panel_white', fr, 0, a, ROOF, TOP, -.4, .10)
    # Cloth banner next to the porch.
    k.bar('banner', fr, s(47.65), s(45.95), 1.0, 7.1, .05, .09)


def porch(k):
    back, side = PORCH
    # Corner pier: long towards the west below, slender above the terrace.
    k.box('whitestone', -64.2, E, -1.2, SOFFIT + .1, N, 35.1)
    k.box('whitestone', -60.2, E, SOFFIT, 11.72, N, 35.1)
    for i in range(13):
        y = .1 + i * .56
        k.box('dressed', -64.215, E + .015, y, y + .07, N - .015, 35.115, skip='tb')
    # Side wall with the name, and the glazed back.
    fr = frame(E, side, -1, 0)
    k.wall('whitestone', fr, 0, E - back, -1.2, SOFFIT, [])
    for i in range(12):
        k.bar('dressed', fr, .1, E - back, .1 + i * .56, .15 + i * .56, 0, .012)
    fr = frame(back, side, 0, -1)
    curtain(k, fr, 0, side - N - 1, .05, SOFFIT, 1.62, 1.62, 0, 'glass_teal', 'steel', .07, .10)
    for a, b in ((4.6, 6.5), (6.5, 8.4)):           # doors
        glazing(k, fr, a, b, .05, 2.5, 2, (), .06, 'glass', 'alu', .09, .06)
    k.bar('steel', fr, 4.4, 8.6, 2.5, 2.72, 0, 1.3)
    # Slab with the round opening: soffit, terrace and the ring between them.
    (cx, cz), r = EYE
    ring = [(cx + r * math.cos(i * math.tau / 40), cz + r * math.sin(i * math.tau / 40)) for i in range(40)]
    outer = [(back, N), (E, N), (E, side), (back, side)]
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    q = outer + ring
    for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in p] for p in (outer, ring)]):
        for mat, y in (('soffit', SOFFIT), ('roofdeck', DECK)):
            k.poly(mat, [(q[i][0], y, q[i][1]) for i in t])
    for i in range(40):
        (a, b), (c, d) = ring[i - 1], ring[i]
        k.quad('panel_white', (a, SOFFIT - .05, b), (c, SOFFIT - .05, d), (c, DECK + .4, d), (a, DECK + .4, b))
        m = 1.09
        A, B = (cx + (a - cx) * m, cz + (b - cz) * m), (cx + (c - cx) * m, cz + (d - cz) * m)
        k.quad('panel_white', (a, DECK + .4, b), (c, DECK + .4, d), (B[0], DECK + .4, B[1]), (A[0], DECK + .4, A[1]))
        k.quad('panel_white', (A[0], DECK, A[1]), (B[0], DECK, B[1]), (B[0], DECK + .4, B[1]), (A[0], DECK + .4, A[1]))
    # Lamps in the ceiling.
    for x in (-67.6, -61.2):
        for z in (36.8, 43.6):
            k.lathe('lamp', x, z, [(.16, SOFFIT - .02), (0, SOFFIT - .021)], 10)
    # Upper walls around the terrace.
    fr = frame(SET, 54.2, 0, -1)
    win = [(1.2, 2.05, 8.5, 9.35), (5.0, 5.85, 8.5, 9.35)]
    k.wall('whitestone', fr, 0, 54.2 - side, DECK, TOP, win)
    for w in win:
        reveal(k, fr, *w, -.25, 'whitestone')
        pane(k, fr, *w, -.25, 'glass_lit')
    k.wall('whitestone', frame(SET, side, -1, 0), 0, SET - back, DECK, TOP)
    k.sheet('roofdeck', [(SET, side), (E, side), (E, 54.2), (SET, 54.2)], DECK)
    k.wall('whitestone', frame(E, 54.2, -1, 0), 0, E - SET, DECK, TOP)
    fr = frame(back, side, 0, -1)
    k.wall('whitestone', fr, 0, 5.6, DECK, TOP)
    curtain(k, fr, 5.6, side - N - .3, DECK, TOP, 1.5, 3.4, 0, 'channel')
    k.bar('steel', fr, 6.6, 7.3, DECK + .2, TOP - .3, 0, .06)


def north(k):
    fr = frame(E, N, -1, 0)                        # x runs west
    w = lambda x: E - x
    # Overhang along the walk, glazing set back behind it. The ground falls away towards the west.
    k.bar('whitestone', fr, 0, w(-85), SOFFIT, DECK, -1.1, 0)
    g = frame(-64.2, N + 1, -1, 0)
    curtain(k, g, 0, 20.8, .1, SOFFIT, 1.6, 1.3, 0, 'glass_teal', 'steel', .07, .1)
    k.box('whitestone', -85, -69, -9, .1, N - .5, N + 1.02, skip='b')
    k.box('whitestone', -69, -64.2, -1, .06, N + .9, N + 1.02, skip='b')
    glazing(k, fr, w(-60.2), w(-85), DECK, ROOF + .2, 17, (), -.10, 'channel', 'alu', .05, .06)
    k.bar('panel_white', fr, w(-60.2), w(-85), ROOF + .2, TOP, -.4, .10)
    # Lower north-west wing under a rust-red roof.
    ribbon(k, frame(-85, N, -1, 0), 19.4, -11, 8.2, [(-1.4, 1.2), (3.0, 5.6)], 'whitestone', 1.5, -.2, 'glass_teal', 'alu', .8, (.35,), 1)
    curtain(k, fr, w(-85), w(-104.4) - .3, 8.2, 10.6, 1.3, 2.4, -.2)
    k.quad('roofrust', (-85, 11.5, N - .9), (-105.3, 11.5, N - .9), (-105.3, 11.9, 39.6), (-85, 11.9, 39.6))
    k.box('panel_white', -105.3, -85, 10.6, 11.5, N - .9, N - .6)
    k.box('panel_white', -105.3, -105, 10.6, 11.7, N - .9, 39.6)
    k.quad('soffit', (-85, 10.62, N - .8), (-105.2, 10.62, N - .8), (-105.2, 10.62, N), (-85, 10.62, N))
    k.box('whitestone', -85.4, -84.8, SOFFIT, TOP + .1, N - .05, 39.6)


def rest(k):
    """South and west: the slope falls sixteen metres, so three basement floors look out over the woods."""
    pts = FOOT['library']
    for i, (fr, L) in enumerate(edges(pts[::-1] if False else pts)):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % len(pts)]
        if x0 == E and x1 == E or z0 == N and z1 == N or z0 == S and z1 == S:
            continue
        rows = [(y, y + 2.2) for y in (-14.4, -10.2, -6.0, -1.6, 2.6)]
        ribbon(k, fr, L, -19, 6.1, rows, 'whitestone', 1.35, -.22, 'glass_teal', 'alu', .55 if L > 4 else .2, (.3,), 1)
        k.wall('whitestone', fr, 0, L, 6.1, 7.2)
        glazing(k, fr, .1, L - .1, 7.2, ROOF, max(1, round(L / 2.4)), (), -.1, 'channel', 'alu', .05, .06)
        k.bar('panel_white', fr, 0, L, ROOF, TOP, -.4, .1)
    south(k)


def south(k):
    """Front above the terrace: the corner glass turns round, the band runs on above a wall with the south door."""
    fr, L = frame(-78, S, 1, 0), 19.2
    c = lambda m: L - m                            # metres from the corner
    k.wall('whitestone', fr, 0, L, -6, .35)
    grid(k, fr, c(2.5), c(.3))
    k.wall('whitestone', fr, c(.3), L, .35, 6.1)
    grid(k, fr, c(8.2), c(2.5), 4)
    door = c(10.2), c(8.4)
    panes(k, fr, c(8.2), c(2.5), .35, 2.85, [(c(5), c(3.9), .6, 2.55), (c(7.4), c(6.3), .6, 2.55)])
    panes(k, fr, 0, c(8.2), .35, 6.1, [(c(12.6), c(11.5), .6, 2.55), (c(16.4), c(15.3), .6, 2.55), (c(14), c(12.9), 3.9, 5.5)], [(*door, .35, 2.85)])
    reveal(k, fr, *door, .35, 2.85, -.3, 'whitestone')
    doorway(k, fr, *door, .3)
    k.wall('whitestone', fr, 0, L, 6.1, 7.2)
    glazing(k, fr, c(8), L - .1, 7.2, ROOF, 4, (), -.12, 'channel', 'alu', .05, .06)
    k.wall('whitestone', fr, 0, c(8), 7.2, ROOF)
    k.bar('panel_white', fr, 0, L, ROOF, TOP, -.4, .1)


def roof(k):
    y = TOP - .35
    main = [(SET, 54.2), (E, 54.2), (E, S), (-78, S), (-78, 91.5), (-85.5, 91), (-92, 83), (-99, 72), (-103.5, 62), (-106.3, 48), (-106, 46), (-104.4, 46), (-104.4, 39.6), (-85, 39.6), (-85, N), (-69, N), (-69, 45.6), (SET, 45.6)]
    k.sheet('roofleaf', main, y)
    lift = lambda mat, a, b, c, d, h=.06: k.box(mat, a, b, y, y + h, c, d, skip='b')
    lift('roofdeck', -104, -86.5, 40, 49.5)
    lift('plank', -77, -61.5, 60.6, 62.2)
    lift('plank', -85.8, -77.2, 47.4, 49)
    for a, b, c, d in ((-85.2, -77.3, 50, 90), (-67.7, -63.8, 65.3, 85.7), (-97, -89.2, 59.4, 63.4), (-84.9, -77.2, 34.8, 46.6)):   # white kerbs
        for box in ((a, b, c, c + .4), (a, b, d - .4, d), (a, a + .4, c, d), (b - .4, b, c, d)):
            k.box('panel_white', box[0], box[1], y, y + .55, box[2], box[3], skip='b')
    # Atrium roof with a flat ridge.
    for s in (-1, 1):
        for i in range(20):
            z0, z1 = 50.4 + i * 1.96, 50.4 + (i + 1) * 1.96
            q = ((-81.25 + s * 3.55, y + .5, z0), (-81.25 + s * 3.55, y + .5, z1), (-81.25, y + 1.5, z1), (-81.25, y + 1.5, z0))
            k.quad('glass_teal', *q)
            k.tube('alu', [q[0], q[3]], .035, 4, cap=False)
    k.box('glass', -67.3, -64.2, y - .1, y + .12, 65.7, 85.3, skip='b')
    # Shelter: a square slatted roof on four posts.
    a, b, c, d = -72, -63.9, 89.3, 97
    for x in (a + .8, b - .8):
        for z in (c + .8, d - .8):
            k.box('panel_white', x - .09, x + .09, y, 14.1, z - .09, z + .09, skip='tb')
    m = ((a + b) / 2, (c + d) / 2)
    for i in range(6):
        t, u = i / 6, (i + 1) / 6
        P = lambda f, h: [(p + (m[0] - p) * f, h, q + (m[1] - q) * f) for p, q in ((a, c), (b, c), (b, d), (a, d))]
        lo, hi = P(t, 14.1 + t * 1.6), P(u * .97, 14.1 + u * 1.6 - .05)
        for j in range(4):
            k.quad('panel_white', lo[j], lo[(j + 1) % 4], hi[(j + 1) % 4], hi[j])
    # Machines and the curved screen near the north edge.
    for x, z, w, dd, h in ((-99, 43, 3.4, 2.2, 1.7), (-94, 45.5, 2.6, 2.6, 1.5), (-70.9, 44.6, 2.6, 2.4, 1.6), (-72.4, 40.6, 1.8, 2.6, 1.3), (-90.6, 72, 1.6, 3.6, 1.8), (-61.6, 92, 1.4, 1.4, 1.1), (-61.8, 58, 1.2, 1.2, 1.)):
        k.box('alu', x - w / 2, x + w / 2, y, y + h, z - dd / 2, z + dd / 2, skip='b')
    for i in range(10):
        t, u = i / 10 * 1.7, (i + 1) / 10 * 1.7
        p = lambda a: (-80.8 + 2.9 * math.cos(a + .35), y + .2 + 3.0 * math.sin(a * .92))
        k.quad('alu', (p(t)[0], p(t)[1], 40.5), (p(t)[0], p(t)[1], 45.5), (p(u)[0], p(u)[1], 45.5), (p(u)[0], p(u)[1], 40.5))
    for i in range(14):                             # timber louvres along the curve
        t = i / 13
        x, z = -101 + 9.4 * t**1.25, 59 + 21 * t
        k.box('plank', x - 1.9, x + 1.9, y + 2.3, y + 2.45, z - .16, z + .16)
    for t in (0, .33, .66, 1):
        x, z = -101 + 9.4 * t**1.25, 59 + 21 * t
        for s in (-1.7, 1.7):
            k.box('steel', x + s - .05, x + s + .05, y, y + 2.3, z - .05, z + .05, skip='tb')


def skylights(k):
    """Low sloping glass that lights the basement, between the walk along the wall and the pines on the road."""
    x0, x1, high, low = -56.3, -53.5, 1.5, .62
    for z0, z1 in ((46.8, 81.3), (85.4, 97.2)):
        n = round((z1 - z0) / 1.25)
        for i in range(n):
            a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
            k.quad('glass_teal', (x0, high, a), (x0, high, b), (x1, low, b), (x1, low, a))
            k.tube('alu', [(x0, high + .03, a), (x1, low + .03, a)], .03, 4, cap=False)
        k.box('whitestone', x1 - .1, x1 + .14, -1.9, low - .12, z0, z1, skip='b')
        k.box('alu', x1 - .12, x1 + .17, low - .12, low + .05, z0, z1, skip='b')
        k.box('alu', x0 - .1, x0 + .05, -.4, high + .05, z0, z1, skip='b')
        for z in (z0, z1):
            k.poly('panel_white', [(x0, -1.9, z), (x1, -1.9, z), (x1, low + .01, z), (x0, high + .01, z)])
        k.walk.block(x0 - .1, x1 + .15, z0, z1, high)


def kiosk(k):
    """Timber shop between the library and the main hall."""
    x0, x1, z0, z1 = -60, -52.4, 20.6, 29.2
    k.box('plank', x0, x1, -.3, 2.95, z0, z1, skip='bt')
    for fr, L, spans in ((frame(x1, z1, 0, -1), z1 - z0, ((.6, 3.6), (4.6, 8.0))), (frame(x0, z1, 1, 0), x1 - x0, ((.7, 4.0), (4.4, 6.9)))):
        for a, b in spans:
            glazing(k, fr, a, b, .45, 2.5, max(2, round((b - a) / .85)), (1.95,), .03, 'glass', 'steel', .06, .06, 3)
        k.bar('steel', fr, .3, L - .3, 2.62, 2.74, 0, 1.25)
    m = (z0 + z1) / 2
    for s in (-1, 1):
        k.quad('roofrose', (x0 - .5, 3.95, m), (x1 + .7, 3.95, m), (x1 + .7, 2.95, m + s * 4.95), (x0 - .5, 2.95, m + s * 4.95))
    for x in (x0, x1):
        k.poly('plank', [(x, 2.9, z0), (x, 2.9, z1), (x, 3.9, m)])
    for z in (22.4, 25.2, 28.0):                    # parasols and tables on the east side
        k.tube('alu', [(-50.4, 0, z), (-50.4, 2.5, z)], .03, 5)
        for i in range(8):
            a, b = i * math.tau / 8, (i + 1) * math.tau / 8
            k.poly('cloth', [(-50.4, 2.75, z), (-50.4 + 1.35 * math.cos(b), 2.2, z + 1.35 * math.sin(b)), (-50.4 + 1.35 * math.cos(a), 2.2, z + 1.35 * math.sin(a))])
        k.lathe('panel_white', -50.4, z, [(.45, .72), (0, .74)], 10)
        k.walk.post(-50.4, z, .42, 1.)


def build():
    k = Kit()
    east(k)
    porch(k)
    north(k)
    rest(k)
    roof(k)
    skylights(k)
    kiosk(k)
    # Inside the porch people can walk up to the doors.
    k.walk.wall([(-69, 45.6), (E, 45.6), (E, S), (-78, S), (-78, 91.5), (-85.5, 91), (-92, 83), (-99, 72), (-103.5, 62), (-106.3, 48), (-106, 46), (-104.4, 46), (-104.4, N), (-69, N), (-69, 36), (-68.9, 36)], TOP)
    k.walk.wall([(-64.2, N), (E, N), (E, 35.1), (-64.2, 35.1)], TOP)
    k.walk.wall([(-69, N + .9), (-64.2, N + .9), (-64.2, N + 1.1), (-69, N + 1.1)], SOFFIT)
    k.walk.floor([(-68.98, 34), (E, 34), (E, 45.62), (-68.98, 45.62)], .02)
    k.walk.wall([(-60, 20.6), (-52.4, 20.6), (-52.4, 29.2), (-60, 29.2)], 3.9)
    k.walk.block(-85, -69, N - .52, N, .1)
    k.walk.draw('building', FOOT['library'])
    k.walk.draw('building', FOOT['kiosk'])
    k.sign('중앙도서관 C10', (E + .06, 7.22, 36.9), 90, 4.7, .62, '#fbfbf6')
    k.sign('중앙도서관', (-60.6, 3.35, 45.52), 180, 2.6, .5, '#6b4a34')
    k.quad('mj_court', (-69, .02, 34), (E, .02, 34), (E, .02, 45.6), (-69, .02, 45.6))
    return k
