"""Window patterns shared by the campus buildings. Every function works in a wall frame (see kit.frame):
x runs to the right for someone facing the wall, y is height, d is the distance in front of the wall."""
from kit import frame


def edges(pts):
    """Wall frames of a footprint listed clockwise from above, each as (frame, length)."""
    import math
    out = []
    for (x0, z0), (x1, z1) in zip(pts, pts[1:] + pts[:1]):
        out.append((frame(x1, z1, x0 - x1, z0 - z1), math.dist((x0, z0), (x1, z1))))
    return out


def pane(k, fr, x0, x1, y0, y1, d, mat='glass'):
    k.quad(mat, fr(x0, y0, d), fr(x1, y0, d), fr(x1, y1, d), fr(x0, y1, d))


def glazing(k, fr, x0, x1, y0, y1, cols, rows=(), d=-.12, mat='glass', bar='alu', size=.055, depth=.07, lit=0):
    """Glass split by vertical bars and by horizontal bars at the given heights. lit panes break the monotony."""
    w = (x1 - x0) / cols
    levels = [y0, *rows, y1]
    for i in range(cols):
        for j, (a, b) in enumerate(zip(levels, levels[1:])):
            code = (i * 7 + j * 5 + round(abs(y0) * 3)) % 11
            pane(k, fr, x0 + i * w, x0 + (i + 1) * w, a, b, d, 'glass_lit' if lit and code < lit else mat)
    for i in range(cols + 1):
        x = min(max(x0 + i * w, x0 + size / 2), x1 - size / 2)
        k.bar(bar, fr, x - size / 2, x + size / 2, y0, y1, d, d + depth)
    for y in levels:
        y = min(max(y, y0 + size / 2), y1 - size / 2)
        k.bar(bar, fr, x0, x1, y - size / 2, y + size / 2, d, d + depth * .85)


def reveal(k, fr, x0, x1, y0, y1, d, mat):
    """Inner faces of an opening that is d deep (d is negative)."""
    k.quad(mat, fr(x0, y0, 0), fr(x0, y1, 0), fr(x0, y1, d), fr(x0, y0, d))
    k.quad(mat, fr(x1, y0, d), fr(x1, y1, d), fr(x1, y1, 0), fr(x1, y0, 0))
    k.quad(mat, fr(x0, y1, 0), fr(x1, y1, 0), fr(x1, y1, d), fr(x0, y1, d))
    k.quad(mat, fr(x0, y0, d), fr(x1, y0, d), fr(x1, y0, 0), fr(x0, y0, 0))


def punched(k, fr, L, y0, y1, openings, wall, d=-.22, cols=2, rows=(), mat='glass', bar='alu', sill=None, trim=None):
    """Wall with rectangular windows. openings are (x0, x1, y0, y1)."""
    k.wall(wall, fr, 0, L, y0, y1, openings)
    for a, b, c, e in openings:
        reveal(k, fr, a, b, c, e, d, trim or wall)
        glazing(k, fr, a, b, c, e, cols, [c + (e - c) * r for r in rows], d, mat, bar)
        if sill:
            k.bar(sill, fr, a - .06, b + .06, c - .09, c, -.02, .07)


def parapet(k, pts, y, height, thick, mat, roof, drop=.0):
    """Flat roof inside a low wall."""
    inner = inset(pts, thick)
    n = len(pts)
    for i in range(n):
        a, b, c, d = pts[i], pts[(i + 1) % n], inner[(i + 1) % n], inner[i]
        k.quad(mat, (b[0], y - drop, b[1]), (a[0], y - drop, a[1]), (a[0], y + height, a[1]), (b[0], y + height, b[1]))
        k.quad(mat, (d[0], y, d[1]), (c[0], y, c[1]), (c[0], y + height, c[1]), (d[0], y + height, d[1]))
        k.quad(mat, (a[0], y + height, a[1]), (d[0], y + height, d[1]), (c[0], y + height, c[1]), (b[0], y + height, b[1]))
    k.sheet(roof, inner, y)


def inset(pts, t):
    """Offset a polygon inwards by t metres. Works for right angles and gentle bends."""
    import math
    from kit import area
    s = 1 if area(pts) > 0 else -1
    out, n = [], len(pts)
    for i in range(n):
        (a, b), (c, d), (e, f) = pts[i - 1], pts[i], pts[(i + 1) % n]
        u, v = (c - a, d - b), (e - c, f - d)
        lu, lv = math.hypot(*u), math.hypot(*v)
        p, q = (-u[1] / lu * s, u[0] / lu * s), (-v[1] / lv * s, v[0] / lv * s)
        m = 1 + p[0] * q[0] + p[1] * q[1]
        out.append((c + (p[0] + q[0]) * t / max(m, .2), d + (p[1] + q[1]) * t / max(m, .2)))
    return out


def curtain(k, fr, x0, x1, y0, y1, cw=1.3, rh=1.3, d=-.1, mat='glass_teal', bar='alu', size=.05, depth=.07, lit=1):
    """Glass wall with an even grid. cw and rh are the wanted pane width and height."""
    n, m = max(1, round((x1 - x0) / cw)), max(1, round((y1 - y0) / rh))
    glazing(k, fr, x0, x1, y0, y1, n, [y0 + (y1 - y0) * j / m for j in range(1, m)], d, mat, bar, size, depth, lit)


def ribbon(k, fr, L, y0, y1, rows, wall, cw=1.3, d=-.2, mat='glass_film', bar='alu', end=.5, split=(.3,), lit=0, cell=4.):
    """Wall with continuous window bands. rows are (sill, head)."""
    k.wall(wall, fr, 0, L, y0, y1, [(end, L - end, a, b) for a, b in rows] if L > 2 * end + .6 else [], cell=cell)
    if L <= 2 * end + .6:
        return
    for a, b in rows:
        reveal(k, fr, end, L - end, a, b, d, wall)
        glazing(k, fr, end, L - end, a, b, max(1, round((L - 2 * end) / cw)), [a + (b - a) * s for s in split], d, mat, bar, .05, .07, lit)


def box_wall(k, mat, x0, x1, y0, y1, z0, z1, skip='b'):
    k.box(mat, min(x0, x1), max(x0, x1), y0, y1, min(z0, z1), max(z0, z1), skip=skip)
