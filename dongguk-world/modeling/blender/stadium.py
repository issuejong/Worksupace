"""Great playing field: striped turf with its markings and lettering, goals, the green ball fence and the small courts
in the east. Lines follow the aerial view."""
import math

from facade import glazing
from kit import Kit, frame

Y = -10.3
X0, X1, Z0, Z1 = 49.4, 139.4, 144.9, 204.6          # touch lines
TURF = Y + .05


def paint(k):
    y = TURF + .014
    line = lambda a, b, c, d: k.quad('chalk', (a, y, c), (b, y, c), (b, y, d), (a, y, d))
    w = .13
    n = 14
    for i in range(0, n, 2):                          # mowing stripes run along the field
        a, b = X0 - 3.6 + (X1 - X0 + 7.2) * i / n, X0 - 3.6 + (X1 - X0 + 7.2) * (i + 1) / n
        k.quad('turfdark', (a, TURF + .006, Z0 - 2.4), (b, TURF + .006, Z0 - 2.4), (b, TURF + .006, Z1 + 2.8), (a, TURF + .006, Z1 + 2.8))
    for a, b, c, d in ((X0, X1, Z0, Z0 + w), (X0, X1, Z1 - w, Z1), (X0, X0 + w, Z0, Z1), (X1 - w, X1, Z0, Z1)):
        line(a, b, c, d)
    xm, zm = (X0 + X1) / 2, (Z0 + Z1) / 2
    line(xm - w / 2, xm + w / 2, Z0, Z1)

    def ring(x, z, r, a0=0, a1=360):
        m = max(6, round((a1 - a0) / 7.5))
        for i in range(m):
            t, u = math.radians(a0 + (a1 - a0) * i / m), math.radians(a0 + (a1 - a0) * (i + 1) / m)
            k.quad('chalk', *((x + q * math.cos(v), y, z + q * math.sin(v)) for q, v in ((r, t), (r + w, t), (r + w, u), (r, u))))
    ring(xm, zm, 9.15)
    for s, x in ((1, X0), (-1, X1)):
        for depth, half in ((16.5, 20.15), (5.5, 9.16)):
            a, b = sorted((x, x + s * depth))
            line(a, b, zm - half, zm - half + w)
            line(a, b, zm + half - w, zm + half)
            line(*sorted((x + s * depth, x + s * (depth - w))), zm - half, zm + half)
        ring(x + s * 11, zm, 9.15, -53 if s > 0 else 127, 53 if s > 0 else 233)
        ring(x + s * 11, zm, .12)
        goal(k, x, zm, s)


def letters(k):
    """DONGGUK UNIVERSITY outside both touch lines, each read from its own side."""
    for x, z, turn in ((105.7, 206.1, 0), (83.2, 143.2, 180)):
        k.sign('DONGGUK UNIVERSITY', (x, TURF + .022, z), turn, 17.6, 1.5, '#e3e6e0', lie=True)


def goal(k, x, z, s):
    P = lambda d, h, o: (x - s * d, TURF + h, z + o)
    for o in (-3.66, 3.66):
        k.tube('panel_white', [P(0, 0, o), P(0, 2.44, o)], .06, 6)
        k.tube('panel_white', [P(0, 2.44, o), P(.9, 2.44, o), P(1.9, 0, o)], .03, 4, cap=False)
    k.tube('panel_white', [P(0, 2.44, -3.66), P(0, 2.44, 3.66)], .06, 6)
    k.tube('panel_white', [P(1.9, .04, -3.66), P(1.9, .04, 3.66)], .03, 4, cap=False)
    for i in range(13):
        o = -3.66 + i * .61
        k.tube('netting', [P(.05, 2.44, o), P(.9, 2.44, o), P(1.9, 0, o)], .008, 3, cap=False)
    for d, h in ((.45, 2.44), (.9, 2.44), (1.15, 1.83), (1.4, 1.22), (1.65, .61)):
        k.tube('netting', [P(d, h, -3.66), P(d, h, 3.66)], .008, 3, cap=False)
    a, b = sorted((x, x - s * 2))
    k.walk.block(a, b, z - 3.8, z + 3.8, TURF + 2.4)


def fence(k):
    """Green posts and netting along the road and the eastern bank."""
    line = [(88, 129.9), (157.3, 129.2), (158.2, 144), (160, 157), (163.8, 177), (168.6, 194)]
    for a, b in zip(line, line[1:]):
        h = 6.2 if a[0] == 88 else 5.
        l = math.dist(a, b)
        fr = frame(a[0], a[1], b[0] - a[0], b[1] - a[1])
        n = max(1, round(l / 3.6))
        for i in range(n + 1):
            k.bar('fencegreen', fr, l * i / n - .05, l * i / n + .05, Y - .3, Y + h, -.05, .05, back=True)
        for y in (.15, h * .34, h * .67, h - .05):
            k.bar('fencegreen', fr, 0, l, Y + y - .03, Y + y + .03, -.03, .03, back=True)
        m = round(l / .55)
        for i in range(m):
            k.bar('fencegreen', fr, l * i / m, l * i / m + .018, Y + .1, Y + h, -.009, .009, back=True)
        for j in range(int(h / .62)):
            k.bar('fencegreen', fr, 0, l, Y + .4 + j * .62, Y + .416 + j * .62, -.009, .009, back=True)
        k.walk.wall([(a[0] - .08, a[1] - .08), (b[0] - .08, b[1] - .08), (b[0] + .08, b[1] + .08), (a[0] + .08, a[1] + .08)], Y + h)


def courts(k):
    y = Y + .012
    k.quad('playgreen', (147, y, 159.8), (159, y, 159.8), (159.2, y, 180), (147, y, 180))
    a, b = 149.6, 156.2
    for c, d in ((162., 169.8), (170.4, 178.2)):
        k.quad('playgrey', (a, y + .005, c), (b, y + .005, c), (b, y + .005, d), (a, y + .005, d))
        for p in ((a, b, c, c + .06), (a, b, d - .06, d), (a, a + .06, c, d), (b - .06, b, c, d), ((a + b) / 2 - .03, (a + b) / 2 + .03, c, d), (a, b, (c + d) / 2 - .03, (c + d) / 2 + .03)):
            k.quad('chalk', (p[0], y + .011, p[2]), (p[1], y + .011, p[2]), (p[1], y + .011, p[3]), (p[0], y + .011, p[3]))
        z = (c + d) / 2                                # net
        k.box('netting', a - .3, b + .3, y + .5, y + 1.5, z - .008, z + .008, skip='tb')
        for x in (a - .3, b + .3):
            k.box('steel', x - .03, x + .03, y, y + 1.52, z - .03, z + .03, skip='b')
            k.walk.post(x, z, .1, y + 1.5)
    for z0, z1, x0, x1 in ((154.4, 159.3, 146.6, 159.), (182.1, 190.5, 147.1, 161.9)):   # roofed stands beside the courts
        k.box('sandpanel', x0, x1, Y + 3., Y + 3.2, z0, z1)
        for x in (x0 + .4, (x0 + x1) / 2, x1 - .4):
            for z in (z0 + .4, z1 - .4):
                k.box('steel', x - .06, x + .06, Y, Y + 3., z - .06, z + .06, skip='tb')
                k.walk.post(x, z, .14, Y + 3)
        k.box('plank', x0 + .8, x1 - .8, Y + .4, Y + .48, z0 + 1, z0 + 1.5)
        k.walk.block(x0 + .8, x1 - .8, z0 + .95, z0 + 1.55, Y + .5)
    # Small goals put aside.
    for x, z, along in ((151, 131, True), (166.4, 189, False)):
        w = 3.8 if along else 3.6
        P = lambda u, h, d: (x + u, Y + h, z + d) if along else (x + d, Y + h, z + u)
        k.tube('panel_white', [P(-w, 0, 0), P(-w, 2.2, 0), P(w, 2.2, 0), P(w, 0, 0)], .05, 6)
        for u in (-w, w):
            k.tube('panel_white', [P(u, 2.2, 0), P(u, 0, 1.4)], .03, 4, cap=False)
            k.walk.post(*P(u, 0, .4)[::2], .3, Y + 2)
        k.tube('panel_white', [P(-w, .04, 1.4), P(w, .04, 1.4)], .03, 4, cap=False)
    # Walled yard and stores in the south-east corner.
    for x0, x1, z0, z1 in ((151.6, 169, 193.8, 194.1), (151.6, 151.9, 194.1, 206), (156.6, 156.8, 194.1, 198.6)):
        k.box('cement', x0, x1, Y - .3, Y + 1.7, z0, z1, skip='b')
        k.walk.block(x0, x1, z0, z1, Y + 1.7)
    k.box('panel_white', 154.4, 163.4, Y - .1, Y + 2.7, 209.4, 212.2, skip='b')
    k.box('safetynet', 165.2, 169.4, Y - .1, Y + 2.9, 205.6, 212, skip='b')
    k.box('plank', 152, 154.2, Y, Y + 1.1, 205.6, 207.4, skip='b')
    for q in ((154.4, 163.4, 209.4, 212.2), (165.2, 169.4, 205.6, 212)):
        k.walk.block(*q, Y + 2.8)
        k.walk.draw('building', [(q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3])])
    # Coloured seats on the southern stand, nine rows, and the rostrum between them.
    for x0, x1, mat in ((51.4, 60.6, 'seatyellow'), (61.2, 79.4, 'seatyellow'), (80.2, 87.2, 'seatblue'), (103.8, 111.2, 'seatblue'), (112.2, 120.6, 'seatyellow'), (121.2, 139.6, 'seatyellow')):
        for r in range(6):
            t0, t1 = (r + .25) / 11, (r + .62) / 11
            y = -8.1 + 5.9 * (r + 1) / 11
            n = round((x1 - x0) / .62)
            for i in range(n):
                x = x0 + (x1 - x0) * i / n
                z = lambda t: 212.6 + 13.9 * t
                k.box(mat, x, x + .44, y + .02, y + .3, z(t0), z(t1), skip='bs')
    k.box('roofbrown', 88.2, 102.2, -8.4, -7.2, 212.4, 216.4, skip='b')
    k.box('cement', 88.2, 102.2, -7.2, -6.0, 216.4, 219.8, skip='b')
    for x0, x1 in ((88.8, 94.8), (95.6, 101.8)):
        for r in range(3):
            for i in range(9):
                k.box('panel_white', x0 + i * .66, x0 + i * .66 + .46, -6.0, -5.55, 216.9 + r, 217.3 + r, skip='b')


def practice(k):
    """Sand ground below the stadium and the sculpture studio on the terrace above it."""
    y = -22.45
    for a, b in (((191.4, 131.8), (225.8, 131.8)), ((225.8, 131.8), (226.6, 169)), ((226.6, 169), (192.6, 169.6)), ((192.6, 169.6), (191.4, 131.8))):
        l = math.dist(a, b)
        fr = frame(a[0], a[1], b[0] - a[0], b[1] - a[1])
        for i in range(round(l / 4) + 1):
            k.bar('fencegreen', fr, i * 4 - .05, i * 4 + .05, y - .3, y + 4.4, -.05, .05, back=True)
        for h in (.2, 1.5, 2.9, 4.3):
            k.bar('fencegreen', fr, 0, l, y + h - .03, y + h + .03, -.03, .03, back=True)
    k.box('orange', 191.6, 204, y, y + 3.1, 128.6, 130.9, skip='b')          # yellow school bus parked at the edge
    k.box('glass', 191.55, 204.05, y + 1.4, y + 2.4, 128.55, 130.95, skip='tb')
    sculpture(k)


def sculpture(k):
    """Studio of the sculptors, two white concrete storeys with a gallery along the north and west sides.
    After photographs of 2026-08-30."""
    from facade import edges, glazing, parapet
    from outdoor import railing
    pts = [(184.5, 187.5), (244.5, 186), (244.5, 196), (184.5, 198.5)]
    g, up, roof = -14., -10.7, -7.5
    for i, (fr, L) in enumerate(edges(pts)):
        n = max(1, round(L / 5.))
        w = L / n
        rows = ((g + .3, g + 2.6), (up + .5, up + 2.3)) if i in (0, 3) else ((up + .8, up + 2.2),)
        holes = [(j * w + .7, (j + 1) * w - .7, c, d) for j in range(n) for c, d in rows]
        k.wall('exposed', fr, 0, L, -20, roof, holes, cell=5.)
        for h in holes:
            glazing(k, fr, *h, 4, (h[2] + .7,), -.12, 'glass', 'steel', .06, .06, 1)
        if i not in (0, 3):
            continue
        out = 2.6
        a, b = (-.1, L + out) if i == 0 else (-out, L + .1)       # both arms meet in the north-western corner
        for y, t in ((up, .75), (roof + .5, .55)):
            k.bar('whitewall', fr, a, b, y - t, y + .18, -.1, out, back=True)
        for j in range(n + 1):
            x = min(max(j * w, .3), L - .3)
            k.bar('whitewall', fr, x - .28, x + .28, g - 4, roof, out - .5, out + .05, back=True)
        for y in (up + .18, roof + .68):
            line = [fr(x, y, out - .1) for x in ((a + .1, L + out - .1) if i == 0 else (-out + .1, b - .1))]
            railing(k, line, 1.1, 'alu', 1.7, 3)
    # Block wall with a red coping along the lane.
    line = [(172.6, 162, -16.6), (175.1, 172, -15.2), (181., 182.2, -13.6)]
    for (a, b, y), (c, d, h) in zip(line, line[1:]):
        k.quad('whitestone', (a, y - 2, b), (c, h - 2, d), (c, h + 1.1, d), (a, y + 1.1, b))
        k.quad('whitestone', (a + .3, y - 4, b), (c + .3, h - 4, d), (c + .3, h + 1.1, d), (a + .3, y + 1.1, b))
        k.quad('redpanel', (a - .05, y + 1.18, b), (c - .05, h + 1.18, d), (c + .35, h + 1.18, d), (a + .35, y + 1.18, b))
        k.quad('redpanel', (a - .05, y + 1.05, b), (c - .05, h + 1.05, d), (c - .05, h + 1.18, d), (a - .05, y + 1.18, b))
    # Yellow letters on the western gallery.
    k.sign('DONGGUKSCULPTURE', (181.8, up + 1.05, 190.6), -90, 4.4, .66, '#d9a72a')
    parapet(k, pts, roof, .5, .3, 'whitewall', 'roofgreen')
    k.walk.wall([(181.8, 184.9), (244.6, 183.3), (244.6, 196.2), (181.8, 198.7)], roof)
    k.walk.draw('building', pts)


def build():
    k = Kit()
    paint(k)
    letters(k)
    fence(k)
    courts(k)
    practice(k)
    return k
