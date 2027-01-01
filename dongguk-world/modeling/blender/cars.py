"""Parked cars and street furniture for props.py. Each stands around the origin and faces +z. Shapes follow common Korean
models of the last years without copying one: a saloon, a sport utility, a people carrier and a small hatchback."""
import math

from kit import Kit

# Cross-sections from tail to nose: z, half width, underside, shoulder, top. Then the cabin: belt and roof lines.
SHAPES = dict(
    sedan=dict(body=[(-2.35, .72, .42, .82, .90), (-2.22, .84, .28, .92, 1.02), (-1.75, .90, .20, .97, 1.05), (-.9, .915, .17, .97, 1.02), (.2, .915, .17, .95, .99), (1.0, .912, .17, .92, .965), (1.6, .90, .18, .87, .925), (2.05, .86, .22, .77, .84), (2.28, .76, .30, .66, .72), (2.36, .62, .36, .58, .62)],
               cabin=(-1.80, -1.02, .36, 1.22, .80, .60, 1.0, 1.44), wheel=.33, axles=(-1.36, 1.42), pillar=-.30),
    suv=dict(body=[(-2.36, .78, .46, .98, 1.08), (-2.26, .90, .32, 1.06, 1.14), (-1.6, .935, .24, 1.08, 1.13), (-.6, .94, .22, 1.06, 1.11), (.5, .94, .22, 1.03, 1.08), (1.15, .935, .22, 1.0, 1.05), (1.7, .92, .24, .97, 1.02), (2.1, .88, .28, .88, .95), (2.3, .80, .36, .76, .82), (2.38, .66, .42, .66, .70)],
             cabin=(-2.22, -1.86, .34, 1.26, .84, .67, 1.1, 1.69), wheel=.36, axles=(-1.38, 1.42), pillar=-.36),
    van=dict(body=[(-2.56, .86, .42, 1.06, 1.16), (-2.48, .96, .30, 1.14, 1.20), (-1.4, .99, .22, 1.14, 1.18), (0, .995, .22, 1.12, 1.16), (1.2, .99, .22, 1.08, 1.12), (1.9, .96, .24, 1.0, 1.05), (2.3, .90, .28, .88, .95), (2.5, .80, .36, .74, .80), (2.57, .68, .42, .64, .68)],
             cabin=(-2.50, -2.28, .78, 1.86, .90, .76, 1.16, 1.80), wheel=.35, axles=(-1.52, 1.54), pillar=.02),
    hatch=dict(body=[(-1.78, .68, .42, .92, 1.0), (-1.70, .77, .30, .98, 1.05), (-1.0, .80, .20, .98, 1.03), (0, .80, .19, .96, 1.01), (.7, .795, .20, .93, .98), (1.25, .78, .22, .88, .94), (1.6, .72, .28, .76, .83), (1.76, .62, .36, .64, .68)],
               cabin=(-1.70, -1.42, .28, 1.06, .71, .56, 1.0, 1.5), wheel=.29, axles=(-1.18, 1.20), pillar=-.22),
)


def car(kind):
    k = Kit()
    q = SHAPES[kind]
    body = q['body']

    def ring(s):
        z, w, low, side, top = s
        half = [(w * .82, low), (w * .97, low + .10), (w, (low + side) / 2), (w * .985, side), (w * .90, top - .012), (w * .5, top + .012)]
        return [(-x, y, z) for x, y in half] + [(x, y, z) for x, y in half[::-1]]
    rings = [ring(s) for s in body]
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a) - 1):
            k.quad('carpaint', a[i], b[i], b[i + 1], a[i + 1])
        k.quad('dark', a[-1], b[-1], b[0], a[0])
    k.poly('carpaint', rings[0])
    k.poly('carpaint', rings[-1][::-1])
    # Cabin: painted frame, dark panes just outside it, roof with a slight dome.
    zb, zt, ft, fb, wb, wt, yb, yt = q['cabin']
    low = {(s, e): (s * wb, yb - .03, z) for s in (-1, 1) for e, z in ((0, zb), (1, fb))}
    high = {(s, e): (s * wt, yt - .035, z) for s in (-1, 1) for e, z in ((0, zt), (1, ft))}

    def face(a, b, c, d, panes):
        """a and b below, c and d above. panes are shares of the face: left, right, bottom, top."""
        k.quad('carpaint', a, b, c, d)
        n = [(b[i] - a[i], d[i] - a[i]) for i in range(3)]
        n = (n[1][0] * n[2][1] - n[2][0] * n[1][1], n[2][0] * n[0][1] - n[0][0] * n[2][1], n[0][0] * n[1][1] - n[1][0] * n[0][1])
        l = math.sqrt(sum(v * v for v in n))
        P = lambda u, v: tuple((a[i] + (b[i] - a[i]) * u) * (1 - v) + (d[i] + (c[i] - d[i]) * u) * v + n[i] / l * .008 for i in range(3))
        for u0, u1, v0, v1 in panes:
            k.quad('carglass', P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1))
    split = (q['pillar'] - zb) / (fb - zb)
    face(low[-1, 1], low[1, 1], high[1, 1], high[-1, 1], [(.05, .95, .06, .95)])
    face(low[1, 0], low[-1, 0], high[-1, 0], high[1, 0], [(.08, .92, .14, .93)])
    face(low[1, 1], low[1, 0], high[1, 0], high[1, 1], [(.08, 1 - split - .015, .10, .90), (1 - split + .015, .90, .10, .90)])
    face(low[-1, 0], low[-1, 1], high[-1, 1], high[-1, 0], [(.10, split - .015, .10, .90), (split + .015, .92, .10, .90)])
    m = (zt + ft) / 2
    lines = [[(x * wt, yt - .035 + .035 * (1 - abs(x) * .55) * h, z) for x in (-1, -.5, 0, .5, 1)] for z, h in ((zt, .35), (m, 1.), (ft, .35))]
    for a, b in zip(lines, lines[1:]):
        for i in range(4):
            k.quad('carpaint', a[i], b[i], b[i + 1], a[i + 1])
    for s in (-1, 1):                                 # close the gap under the dome
        side = [l[0 if s < 0 else 4] for l in lines]
        k.poly('carpaint', side if s > 0 else side[::-1])
    for line, turn in ((lines[0], 1), (lines[2], -1)):
        k.poly('carpaint', line[::turn])
    # Wheels in dark arches, rims with five spokes.
    r = q['wheel']
    w = max(s[1] for s in body)
    for z in q['axles']:
        for s in (-1, 1):
            disc = lambda x, R, n: [(x, r + R * math.sin(i * math.tau / n), z + R * math.cos(i * math.tau / n) * -s) for i in range(n)]
            k.poly('dark', disc(s * (w + .003), r + .06, 18))
            k.tube('tyre', [(s * (w - .20), r, z), (s * (w + .012), r, z)], r, 18)
            for i in range(5):
                a = i * math.tau / 5
                p = lambda R, t: (s * (w + .016), r + R * math.sin(a + t), z + R * math.cos(a + t) * -s)
                k.quad('alu', p(r * .16, -.9), p(r * .68, -.24), p(r * .68, .24), p(r * .16, .9))
            ring_ = disc(s * (w + .015), r * .70, 18), disc(s * (w + .015), r * .62, 18)
            for i in range(18):
                j = (i + 1) % 18
                k.quad('alu', ring_[1][i], ring_[0][i], ring_[0][j], ring_[1][j])
    # Lights, grille, number plates and mirrors.
    n, t = body[-1], body[0]
    nose, tail = n[0], t[0]
    wide = body[-3][1]
    front, back = body[-3], body[1]
    for s in (-1, 1):
        a, b = sorted((s * wide * .52, s * wide * .93))
        k.box('headlight', a, b, front[3] - .10, front[3] + .02, nose - .42, nose - .075, skip='b')
        a, b = sorted((s * back[1] * .55, s * back[1] * .97))
        k.box('brakelight', a, b, t[3] - .06, t[3] + .10, tail + .02, tail + .22, skip='b')
        a, b = sorted((s * (wb + .02), s * (wb + .24)))
        k.box('carpaint', a, b, yb + .02, yb + .17, fb - .42, fb - .30)
    k.box('dark', -n[1] * .72, n[1] * .72, n[2] + .02, n[3] + .03, nose - .05, nose + .008, skip='b')
    k.box('panel_white', -.26, .26, n[2] + .05, n[2] + .16, nose, nose + .016, skip='b')
    k.box('panel_white', -.26, .26, t[3] - .24, t[3] - .13, tail - .016, tail + .02, skip='b')
    k.box('dark', -t[1] * .9, t[1] * .9, t[2] - .06, t[2] + .08, tail - .006, tail + .12, skip='b')
    return k


def globes():
    """Bronze lamp with two globes, as around the plaza and beside the law building."""
    k = Kit()
    k.lathe('lampgold', 0, 0, [(.24, 0), (.24, .10), (.15, .2), (.17, .55), (.09, .72), (.065, 2.9), (.09, 3.0), (.05, 3.1), (0, 3.55)], 10)
    for s in (-1, 1):
        k.tube('lampgold', [(0, 2.75, 0), (s * .28, 2.98, 0), (s * .50, 2.92, 0)], .028, 6)
        k.lathe('lampgold', s * .50, 0, [(.05, 2.88), (.13, 2.95), (.12, 3.0)], 10)
        k.lathe('lamp', s * .50, 0, [(.10, 3.0), (.21, 3.1), (.24, 3.2), (.21, 3.31), (.11, 3.38), (0, 3.38)], 12)
        k.lathe('lampgold', s * .50, 0, [(.11, 3.35), (.05, 3.42), (0, 3.52)], 8)
    return k


def mast():
    """Road lamp with one arm towards the carriageway. The size is a guess."""
    k = Kit()
    k.lathe('steel', 0, 0, [(.17, 0), (.17, .06), (.085, .1), (.08, 1.), (.05, 6.2), (0, 6.25)], 10)
    k.tube('steel', [(0, 6.05, 0), (0, 6.35, .5), (0, 6.42, 1.3)], .032, 6)
    k.box('dark', -.12, .12, 6.36, 6.44, 1.05, 1.75)
    k.quad('lamp', (-.10, 6.355, 1.1), (.10, 6.355, 1.1), (.10, 6.355, 1.7), (-.10, 6.355, 1.7))
    return k


def bench():
    k = Kit()
    for i in range(4):
        k.box('plank', -.85, .85, .42, .46, -.20 + i * .11, -.11 + i * .11)
    for i in range(3):
        k.box('plank', -.85, .85, .56 + i * .11, .65 + i * .11, -.27 - i * .015, -.235 - i * .015)
    for x in (-.65, .65):
        k.box('steel', x - .03, x + .03, 0, .42, -.18, -.12, skip='b')
        k.box('steel', x - .03, x + .03, 0, .42, .14, .20, skip='b')
        k.box('steel', x - .03, x + .03, .38, .42, -.24, .22)
        k.box('steel', x - .03, x + .03, .38, .88, -.31, -.27)
    return k


def bollard():
    k = Kit()
    k.lathe('alu', 0, 0, [(.06, 0), (.06, .82), (.05, .85), (0, .86)], 12)
    k.lathe('yellow', 0, 0, [(.063, .62), (.063, .72)], 12)
    return k


def guard():
    """Green post with yellow bands that keeps cars off a square."""
    k = Kit()
    k.lathe('alu', 0, 0, [(.13, 0), (.13, .04), (.07, .1)], 12)
    k.lathe('fencegreen', 0, 0, [(.065, .05), (.065, .82), (.05, .86), (0, .87)], 12)
    for y in (.5, .62, .74):
        k.lathe('yellow', 0, 0, [(.068, y), (.068, y + .05)], 12)
    return k


def planter():
    """Long concrete tub with a clipped shrub, two rows of which close the Hyehwa gate to cars."""
    k = Kit()
    k.box('cement', -.62, .62, 0, .50, -.26, .26, skip='bt')
    k.quad('soil', (-.6, .45, -.24), (-.6, .45, .24), (.6, .45, .24), (.6, .45, -.24))
    for s in range(6):
        a, b = -.56 + s * .187, -.56 + (s + 1) * .187
        h = .34 + .05 * math.sin(s * 2.3)
        k.box('hedgecore', a, b, .44, .44 + h, -.20, .20, skip='b')
    return k


MAKE = dict(sedan=lambda: car('sedan'), suv=lambda: car('suv'), van=lambda: car('van'), hatch=lambda: car('hatch'), globes=globes, mast=mast, bench=bench, bollard=bollard, guard=guard, planter=planter)
