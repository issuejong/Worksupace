"""Plain stand-ins with the right plan, height and window rhythm. A building leaves this list once it has its own model."""
from facade import edges, glazing, parapet, reveal
from kit import Kit, area
from layout import FOOT

# name: (zone, lowest ground, roof, storey, wall, glass, roof finish, bay)
TABLE = dict(
    library=('south', -18, 15.5, 4.2, 'whitestone', 'glass_teal', 'roofleaf', 4.2),
    kiosk=('south', -.4, 3.6, 3.2, 'plank', 'glass', 'roofbrown', 2.4),
    engineering=('south', -33, 5.6, 3.8, 'whitewall', 'glass_teal', 'roofleaf', 3.6),
    science=('south', -3, 17.6, 3.7, 'whitewall', 'glass', 'roofdeck', 3.4),
    sangnok=('south', -2, 15.6, 4.2, 'concrete', 'glass_teal', 'roofleaf', 3.2),
    wonheung1=('south', -23, 3.6, 3.7, 'whitewall', 'glass', 'roofleaf', 3.4),
    wonheung1w=('south', -30, -5.5, 3.7, 'whitewall', 'glass', 'roofleaf', 3.4),
    wonheung2=('south', -18, -4.4, 3.5, 'whitewall', 'glass', 'roofleaf', 3.6),
    wonheungb=('south', -21, -4.2, 3.6, 'brickwall', 'glass_film', 'roofleaf', 3.8),
    p=('north', -23, -5.6, 3.8, 'brickwall', 'glass_teal', 'roofleaf', 3.4),
    q=('north', -31, -12.5, 3.7, 'brickwall', 'glass', 'roofgreen', 3.6),
    student=('north', -29, .4, 3.5, 'concrete', 'glass', 'roofleaf', 3.6),
    gyesan=('north', -23, -12.5, 3.4, 'brickwall', 'glass', 'roofwhite', 3.6),
    haklim=('north', -32, -3.4, 3.7, 'whitestone', 'glass_teal', 'roofleaf', 3.8),
    gym=('north', -33, -8.5, 6., 'whitewall', 'glass', 'roofwhite', 6.),
    geumgang=('north', -24, -8.5, 3.4, 'whitewall', 'glass', 'roofleaf', 3.6),
    banya=('north', -35, -11.5, 4., 'whitestone', 'glass_teal', 'roofdeck', 3.6),
    myeongsim=('north', -33, -21.5, 3.4, 'whitewall', 'glass', 'roofgreen', 3.4),
    hyehwa=('east', -20, 3.9, 3.5, 'whitewall', 'glass', 'roofleaf', 3.6),
    hyehwab=('east', -18, -1.6, 4., 'concrete', 'glass_teal', 'roofdeck', 4.),
    social=('east', -29, -.6, 4.1, 'whitestone', 'glass_teal', 'roofleaf', 4.),
    culture=('east', -35, -8.5, 4.4, 'whitestone', 'glass', 'roofleaf', 4.),
    academic=('east', -38, -13.5, 4.2, 'whitestone', 'glass', 'roofleaf', 4.),
    museum=('east', -20, -8.8, 3.6, 'whitestone', 'glass', 'roofleaf', 4.),
    jeonggak=('east', -7, 1.2, 4.6, 'whitewall', 'dark', 'tile', 4.),
    bell=('east', -8, .2, 4., 'whitewall', 'dark', 'tile', 4.),
    sculpture=('east', -20, -8.2, 3.6, 'concrete', 'glass', 'roofgreen', 4.),
)


def mass(k, name, zone, low, roof, storey, wall, glass, top, bay):
    pts = FOOT[name]
    pts = pts if area(pts) > 0 else pts[::-1]
    for fr, L in edges(pts):
        n = max(1, round(L / bay))
        rows, y = [], roof - storey
        while y > low + 1 and len(rows) < 9:
            rows.append((y + 1., y + storey - .55))
            y -= storey
        holes = [(L * (j + .5) / n - bay * .36, L * (j + .5) / n + bay * .36, a, b) for j in range(n) for a, b in rows] if L > 2.6 else []
        k.wall(wall, fr, 0, L, low, roof, holes, cell=6.)
        for a, b, c, d in holes:
            reveal(k, fr, a, b, c, d, -.2, wall)
            glazing(k, fr, a, b, c, d, 2, (), -.2, glass, 'alu', .06, .07)
    parapet(k, pts, roof - .3, .8, .35, wall, top)
    k.walk.wall(pts, roof)
    k.walk.draw('building', pts)


def zone(which):
    k = Kit()
    for name, (z, *spec) in TABLE.items():
        if z == which:
            mass(k, name, z, *spec)
    return k


south, north, east = (lambda: zone('south')), (lambda: zone('north')), (lambda: zone('east'))
