"""Main hall, C1 (1958, rebuilt fronts). Plan from the aerial view, heights from the photographs of
2022-07-01 and 2026-06-15. The west side drops one storey and a half to the lower road."""
from facade import edges, glazing, pane, parapet, reveal
from kit import Kit, frame

E, W, N, S = -46.3, -86.4, -44.3, 18.2
BASE, SECOND, BAND, ROOF = .35, 4.15, 7.45, 12.3
LOW = -8.5                                        # below the lower road
UP = (-56.6, -46.75, -29.6, 9.4)                  # top storey: west, east, north, south
BODY = [(-85.4, -36), (-81.5, -41.0), (-57.3, -41.0), (-57.3, N), (E, N), (E, S), (-85.8, S), (-89.8, 15.3), (-89.8, 6.6), (W, 6.6), (W, -36)]


def east(k):
    """Plaza front: a recessed ground floor, a glazed upper floor between white piers and the terrace band."""
    fr = frame(E, S, 0, -1)                        # x from the south end
    L, bays = S - N, 10
    p = L / bays
    for i in range(bays):
        a, b = i * p + .28, (i + 1) * p - .28
        # Upper floor.
        glazing(k, fr, a, b, SECOND + .75, BAND - .55, 4, (SECOND + 1.35,), -.34, 'glass', 'alu', .07, .10, 2)
        reveal(k, fr, a, b, SECOND + .75, BAND - .55, -.34, 'whitewall')
        for j in range(3):
            y = BAND - .50 + j * .17
            k.bar('steel', fr, a, b, y, y + .075, -.16, -.02)
        k.bar('panel_grey', fr, a, b, BAND - .55, BAND, -.5, -.3)
        # Ground floor stands back behind the piers.
        door = i in (1, 2)
        if not door:
            k.bar('whitewall', fr, a, b, 0, .95, -1.05, -.92)
            glazing(k, fr, a, b, .95, 3.35, 4, (1.55,), -.98, 'glass_film' if i % 3 else 'glass', 'alu', .06, .09, 3)
        else:
            glazing(k, fr, a, b, .12, 3.35, 4, (2.45,), -.98, 'glass', 'alu', .07, .09)
        k.bar('whitewall', fr, a, b, 3.35, 3.65, -1.05, -.92)
        k.quad('whitewall', fr(a, 3.65, -1.05), fr(b, 3.65, -1.05), fr(b, 3.65, 0), fr(a, 3.65, 0))
    for i in range(bays + 1):
        a, b = max(0, i * p - .28), min(L, i * p + .28)
        k.bar('whitewall', fr, a, b, 0, BAND, -1.05, .02)
    k.bar('whitewall', fr, 0, L, 3.65, SECOND + .75, -1.05, .06)
    k.bar('whitewall', fr, -.05, L + .05, BAND, 8.35, -.5, .30)
    k.bar('gutter', fr, -.05, L + .05, 8.35, 8.42, -.5, .33)
    k.bar('dressed', fr, 0, L, 0, .16, -.9, .05)
    # Entrance canopy with its glazed roof, south of the middle.
    a, b = 6.1, 16.3
    k.bar('whitewall', fr, a, b, 3.50, 3.92, .02, 3.15)
    k.bar('roofleaf', fr, a + .2, b - .2, 3.92, 3.95, .1, 3.0)
    for x in (a + .35, b - .35):
        k.bar('whitewall', fr, x - .16, x + .16, 0, 3.5, 2.62, 2.94)
    k.bar('granite', fr, a, b, 0, .12, .0, 3.0)


def top(k):
    """Set-back storey: teal ribbon glazing under a wide flat eave."""
    w, e, n, s = UP
    pts = [(w, n), (e, n), (e, s), (w, s)]
    for i, (fr, L) in enumerate(edges(pts)):
        m = 6 if L > 20 else 2
        for j in range(m):
            a, b = L * j / m + .22, L * (j + 1) / m - .22
            glazing(k, fr, a, b, 8.75, 11.35, 6 if L > 20 else 4, (9.35, 10.75), -.18, 'glass_teal', 'alu', .05, .08)
        for j in range(m + 1):
            x = min(max(L * j / m, .22), L - .22)
            k.bar('panel_grey', fr, x - .22, x + .22, 8.35, 11.35, -.25, .0)
        k.bar('panel_grey', fr, 0, L, 8.0, 8.75, -.25, .02)
        k.bar('panel_grey', fr, -.1, L + .1, 11.35, 11.75, -.3, .06)
    out = [(w - .3, n - .7), (e + .75, n - .7), (e + .75, s + .7), (w - .3, s + .7)]
    k.prism('panel_grey', out, 11.75, 12.05, bottom=True)
    k.prism('gutter', [(x * 1 + (0 if x < -50 else -.12), z) for x, z in out], 12.05, ROOF, top='roofwhite')


def plain(k):
    """North, south and west fronts: rows of windows between flat white piers."""
    for i, (fr, L) in enumerate(edges(BODY)):
        (x0, z0), (x1, z1) = BODY[i], BODY[(i + 1) % len(BODY)]
        if x0 == E and x1 == E:
            continue
        west = max(x0, x1) < -80
        low = LOW if min(x0, x1) < -60 else -.6
        k.bar('whitewall', fr, 0, L, 7.45, 8.35, -.4, .12)
        if L < 5:
            k.wall('whitewall', fr, 0, L, low, 7.45)
            continue
        m = max(1, round(L / 5.2))
        rows = [(.95, 3.15), (4.95, 6.95)] + ([(-3.0, -.9), (-6.6, -4.6)] if west else [(-3.0, -.9)] if low < -5 else [])
        holes = [(L * (j + .5) / m - 1.95, L * (j + .5) / m + 1.95, a, b) for j in range(m) for a, b in rows]
        k.wall('whitewall', fr, 0, L, low, 7.45, holes)
        for a, b, c, d in holes:
            reveal(k, fr, a, b, c, d, -.2, 'whitewall')
            glazing(k, fr, a, b, c, d, 4, (c + .6,), -.2, 'glass', 'alu', .05, .06, 2)
        for j in range(m + 1):
            x = min(max(L * j / m, .2), L - .2)
            k.bar('whitewall', fr, x - .2, x + .2, low, 7.45, 0, .14)


def roofs(k):
    parapet(k, BODY, 7.9, .45, .35, 'whitewall', 'roofdeck')
    # Pitched steel roof over the hall behind the top storey, with the pale lean-to on its north.
    x0, x1, xm = -75.7, -56.9, -66.6
    for z0, z1, y, mat in ((-29, 8.5, 11.4, 'roofblue'), (-34.2, -29, 9.6, 'roofpale')):
        k.quad(mat, (x0, y - .55, z1), (xm, y + .45, z1), (xm, y + .45, z0), (x0, y - .55, z0))
        k.quad(mat, (xm, y + .45, z1), (x1, y - .55, z1), (x1, y - .55, z0), (xm, y + .45, z0))
        for z, s in ((z0, 1), (z1, -1)):
            q = [(x0, 7.9, z), (x1, 7.9, z), (x1, y - .55, z), (xm, y + .45, z), (x0, y - .55, z)]
            k.poly('panel_grey', q if s < 0 else q[::-1])
        k.quad('panel_grey', (x0, 7.9, z0), (x0, 7.9, z1), (x0, y - .55, z1), (x0, y - .55, z0))
        for i in range(int((z1 - z0) / 1.2)):
            z = z0 + i * 1.2
            k.box(mat, xm - 9, xm - 8.95, y - .5, y - .42, z, z + .05, skip='bwe')
    for x, z in ((-82, -33), (-80, -24), (-83, -12), (-79.5, 2), (-84, 11), (-79, 13)):
        k.box('alu', x - 1.1, x + 1.1, 7.9, 9.3, z - .7, z + .7, skip='b')
    # Planted terraces at both ends of the plaza front.
    for z0, z1 in ((N + .6, UP[2] - .8), (UP[3] + .8, S - .6)):
        k.box('roofleaf', -56.2, E - .7, 7.9, 8.22, z0, z1, skip='b')


def build():
    k = Kit()
    k.walk.wall(BODY)
    k.walk.draw('building', BODY)
    for z in (S - 6.45, S - 15.95):
        k.walk.post(E + 2.78, z, .22)
    k.sign('대학본관 C1', (E + .80, 11.9, -26.4), 90, 3.6, .46, '#f4f4f0')
    east(k)
    top(k)
    plain(k)
    roofs(k)
    return k
