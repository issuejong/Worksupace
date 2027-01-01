"""Things built over and beside the walks: the arches of wisteria on the steep ramp to Hakrimgwan, the roofs behind that
building, the walls of the side gate, the court below the library, the garden behind Manhae hall and the stair house of
the business building. Measured in the aerial view of 2025 and compared with walking videos of 2021 to 2025."""
import math
import random

import layout
from facade import glazing
from kit import Kit, frame
from manhae import boulder
from outdoor import RAILS, Way, along, hedge, post, railing, risers
from terrain import ground


def slab(k, mat, way, s0, s1, o0, o1, h0, h1, step=2.5):
    """Long box that follows a way, between two offsets and two heights. Heights may be functions of s."""
    f, g = (h if callable(h) else (lambda s, h=h: h) for h in (h0, h1))
    n = max(1, math.ceil((s1 - s0) / step))
    marks = sorted({*(s0 + (s1 - s0) * i / n for i in range(n + 1)), *(a for a in way.at if s0 < a < s1)})
    for a, b in zip(marks, marks[1:]):
        P = lambda s, o, h: way(s, o, h(s))
        for o, turn in ((o0, 1), (o1, 0)):
            q = [P(a, o, f), P(b, o, f), P(b, o, g), P(a, o, g)]
            k.quad(mat, *(q if turn else q[::-1]))
        k.quad(mat, P(a, o0, g), P(b, o0, g), P(b, o1, g), P(a, o1, g))
    for s in (s0, s1):
        k.quad(mat, way(s, o0, f(s)), way(s, o1, f(s)), way(s, o1, g(s)), way(s, o0, g(s)))


def arbour(k):
    """Steel arches over the whole ramp with a concrete wall on the side of the square. The railing on the other side has
    green keys near the gymnasium and plain tubes further up."""
    w = Way(layout.ARBOUR)
    s0, s1, n = 2.6, w.length - 1.2, 14
    bay = (s1 - s0) / n
    west, east, eave = -1.74, 1.76, 2.45
    arc = [(west + (east - west) * (1 - math.cos(t)) / 2, eave + 1.12 * math.sin(t)) for t in (i * math.pi / 8 for i in range(9))]
    for i in range(n + 1):
        s = s0 + bay * i
        for o in (west, east):
            k.tube('alu', [w(s, o, -.1), w(s, o, eave)], .045, 6, cap=False)
        k.tube('alu', [w(s, west, eave), w(s, east, eave)], .024, 5, cap=False)
        k.tube('alu', [w(s, 0, eave), w(s, 0, eave + 1.1)], .016, 4, cap=False)
        for j in range(3 if i < n else 1):
            k.tube('greysteel', [w(s + bay * j / 3, o, h) for o, h in arc], .02, 4, cap=False)
        if i == n:
            break
        for o, h in arc:
            k.tube('greysteel', [w(s, o, h), w(s + bay, o, h)], .014, 3, cap=False)
        for o in (west, east):
            for h in (eave - .52, eave):
                k.tube('alu', [w(s, o, h), w(s + bay, o, h)], .024, 4, cap=False)
            m = 9
            for j in range(m):                         # bent rods between the two tubes
                a = s + bay * (j + .12) / m
                k.tube('greysteel', [w(a, o, eave), w(a, o, eave - .36), w(a + .09, o, eave - .47), w(a + .19, o, eave - .47), w(a + .28, o, eave - .36), w(a + .28, o, eave)], .011, 3, cap=False)
    # Retaining wall with its handrails. It loses height towards the plaza.
    tops = [1.05, 1.3, 1.9, 2.65, 3., 3.25, 3.3, 3.3, 3.1]
    top = lambda s: next(a + (b - a) * (s - p) / (q - p) for p, q, a, b in zip(w.at, w.at[1:], tops, tops[1:]) if s <= q + 1e-6)
    slab(k, 'exposed', w, 1.2, w.length + 3.2, -2.26, -1.9, -1.2, lambda s: top(min(s, w.length)))
    for h in (.92, 1.26):
        k.tube('alu', w.run(s0, s1, -1.8, h), .022, 5, cap=False)
    # Kerb and railing on the open side.
    slab(k, 'exposed', w, 1.2, s1, 1.66, 1.95, -1.1, .26)
    change = 25.
    for i in range(3):
        k.tube('alu', w.run(2.6, change, 1.8, (.56, .88, 1.2)[i]), .026, 5, cap=False)
    RAILS['key'](k, w.run(change, s1, 1.8, .24, 3.6), h=.98, mat='fencegreen', bay=.9)
    for o in (-1.82, 1.74):
        line = [w(s, o) for s in w.at]
        for a, b in zip(line, line[1:]):
            l = math.dist((a[0], a[2]), (b[0], b[2]))
            n_ = (-(b[2] - a[2]) / l * .06, (b[0] - a[0]) / l * .06)
            k.walk.wall([(a[0] - n_[0], a[2] - n_[1]), (b[0] - n_[0], b[2] - n_[1]), (b[0] + n_[0], b[2] + n_[1]), (a[0] + n_[0], a[2] + n_[1])], max(a[1], b[1]) + 1.2)
    r = random.Random(1906)
    for i in range(23):                                # the vines
        s = s0 + (s1 - s0) * (i + .5) / 23
        v = r.uniform(.86, 1.14)
        k.put('vine_a' if i % 2 else 'vine_b', *w(s, 0, 0), w.bearing(s) + math.pi, r.uniform(.98, 1.04), (v * r.uniform(.95, 1.25), v, v * .8))
    for s in (9, 21, 33, 45):                          # globe lamps behind the railing
        x, y, z = w(s, 2.7)
        g = k.ground.y(x, z, y)
        k.tube('alu', [(x, g - .3, z), (x, y + 2.35, z)], .05, 6)
        k.lathe('lamp', x, z, [(.05, y + 2.32), (.2, y + 2.42), (.27, y + 2.6), (.2, y + 2.78), (0, y + 2.86)], 12)
    for o in (-1.25, 1.2):                             # short bollards at the upper end
        x, y, z = w(-.1, o)
        k.lathe('exposed', x, z, [(.19, y - .2), (.19, y + .5)], 14)
        k.lathe('yellow', x, z, [(.2, y + .42), (.2, y + .53), (0, y + .54)], 14)
        k.walk.post(x, z, .2, y + .55)
    # Dark timber seat platform between the pines at the upper end.
    x0, x1, z0, z1 = -57.9, -54.6, -99.4, -95.9
    y = max(k.ground.y(x, z, -5) for x in (x0, x1) for z in (z0, z1)) + .25
    k.box('darkplank', x0, x1, y - 1.4, y, z0, z1, skip='b')
    c = [(x0, y, z1), (x0, y, z0), (x1, y, z0), (x1, y, z1)]
    RAILS['dark'](k, c, h=1.05)
    for a, b in zip(c, c[1:]):                         # crossed braces
        m = max(1, round(math.dist(a, b) / 1.7))
        for i in range(m):
            p, q = along(a, b, i / m), along(a, b, (i + 1) / m)
            for u, v in ((.12, .96), (.96, .12)):
                k.tube('darkplank', [(p[0], y + u, p[2]), (q[0], y + v, q[2])], .03, 4, cap=False)


def vault(k, way, half, eave, rise, frame_mat='framebrown', pace=1.5, over=.25, legs=True):
    """Arched roof of milky sheets along a way; legs carry it on both sides down to the floor of the way."""
    n = max(1, round(way.length / pace))
    arc = [(-half * math.cos(t), eave + rise * math.sin(t)) for t in (i * math.pi / 8 for i in range(9))]
    for i in range(n + 1):
        s = way.length * i / n
        k.tube(frame_mat, [way(s, o, h) for o, h in arc], .035, 4, cap=False)
        if legs and i % 2 == 0:
            for o in (-half + .05, half - .05):
                p = way(s, o)
                post(k, frame_mat, p, -.2, eave, .055)
        if i < n:
            t = way.length * (i + 1) / n
            for (o, h), (p, q) in zip(arc, arc[1:]):
                k.quad('sheeting', way(s, o, h + .03), way(t, o, h + .03), way(t, p, q + .03), way(s, p, q + .03))
    for o, h in arc:
        k.tube(frame_mat, [way(s, o, h) for s in way.at], .028 if 0 < h - eave else .05, 4, cap=False)


def hakrim(k):
    """Door, roofs and terraces behind Hakrimgwan."""
    fr = frame(-94.2, -210.03, -1, 0)
    k.bar('whitewall', fr, -.3, 6.2, -25.6, -22.6, -.1, .06)
    glazing(k, fr, .5, 5.4, -25.6, -23., 6, (-23.5,), .08, 'glass', 'alu', .08, .07, 2)
    k.bar('panel_white', fr, -.4, 6.3, -22.7, -22.4, 0, 1.5)
    vault(k, Way([(-97.2, -213.4, -25.6), (-97.2, -218.5, -25.6)]), 3.55, 2.75, .95)
    vault(k, Way([(-92.9, -221.1, -25.6), (-101, -221.1, -25.6), (-106.1, -221.1, -28.5), (-107.4, -221.1, -28.5)]), 2.5, 2.8, .8)
    vault(k, Way([(-92.6, -221, -25.6), (-77, -221, -25.6)]), 1.7, 2.7, .6)
    vault(k, Way([(-74, -222.6, -25.6), (-74, -212.1, -25.6)]), 2.3, 2.7, .7)
    fr = frame(-71.64, -212.4, 0, -1)
    glazing(k, fr, .6, 3.4, -25.6, -23.3, 3, (), .03, 'glass', 'alu', .08, .07, 1)
    # Steep rows of concrete that climb to the wall of the building, with low shrubs above them.
    y = k.ground.y(-113, -215.2, -29.7)
    for i in range(10):
        k.box('bench', -117.8, -108.5, y - .6 + i * .33, y + (i + 1) * .33, -214 + i * .36, -213.64 + i * .36, skip='bs' if i < 9 else 'b')
    k.box('bench', -117.8, -108.5, y - .6, y + 3.3, -210.5, -210, skip='b')
    k.walk.block(-117.8, -108.5, -214, -210, y + 3.3)
    for i in range(6):
        k.put('bush_a', -117 + i * 1.5, y + 3.2, -210.25, i * 1.1, .7, (.9, .95, .8))
    # Coping and planting on the wall of river stones.
    w = Way([(x, z, h + 3.1) for x, z, h in layout.STONES])
    slab(k, 'exposed', w, 0, w.length, -.34, .06, -.1, .12)
    r = random.Random(7)
    for i in range(int(w.length / 1.25)):
        x, y, z = w(.6 + i * 1.25, -r.uniform(.9, 1.9))
        k.put(r.choice(('bush_a', 'bush_b')), x, k.ground.y(x, z, y) - .1, z, r.uniform(0, 6), r.uniform(.7, 1.), (r.uniform(.8, 1.05), .95, .75))


def side_gate(k):
    """Granite stairs between the information building and the annex of Wonheunggwan, a brick wall on one side and a low
    rendered wall on the other."""
    line = next(s['line'] for s in layout.STEPS if s['name'] == 'side gate steps')
    w = Way(line)
    slab(k, 'brickwall', w, -.2, w.length, 1.62, 1.9, -1.4, 1.9)
    slab(k, 'granite', w, -.2, w.length, 1.58, 1.94, 1.9, 1.98)
    slab(k, 'creamwall', w, .2, w.length + .6, -1.95, -1.62, -1.4, .95)
    slab(k, 'granite', w, .2, w.length + .6, -2., -1.58, .95, 1.03)
    for a, b in ((0, 6), (7.5, 12.4)):
        railing(k, w.run(a, b, -1.5, .1), 1.5, 'steel', 1.6, 1)
    # Steps at the southern mouth of the alley: the first tread is painted yellow.
    a = Way(next(s['line'] for s in layout.STEPS if s['name'] == 'alley steps'))
    k.quad('yellow', a(-.02, -2.25, .012), a(-.02, 2.25, .012), a(.34, 2.25, .012), a(.34, -2.25, .012))


def library_court(k):
    """Court below the plaza of the library: the basement front of the timber shop, the tree in its granite tub, the bed with
    a small waterfall and the barrier in front of the road under the new engineering building."""
    y = -3.3
    fr = frame(-60.43, 28.3, 0, -1)                    # x runs north for someone who stands in the court
    k.bar('mj_panel', fr, 0, 3.8, y - .2, y + 3.3, -.1, .03)
    k.bar('fencegreen', fr, .4, 1.35, y, y + 2.15, .03, .08)
    glazing(k, fr, 1.75, 3.5, y + .9, y + 2.2, 3, (y + 1.75,), .05, 'glass', 'steel', .06, .06, 1)
    # Tub and tree.
    k.box('mj_panel', -76.6, -73.2, y - .2, y + .62, 24.55, 27.2, skip='b')
    k.box('soil', -76.3, -73.5, y + .5, y + .64, 24.85, 26.9, skip='b')
    k.walk.block(-76.6, -73.2, 24.5, 27.2, y + .65)
    k.put('broad_b', -74.9, y + .55, 25.9, .6, .92, (1.08, 1., .8))
    # Waterfall between rocks and shrubs.
    r = random.Random(33)
    g = k.ground
    for i in range(7):
        h, z = -7.35 + i * .36, 24.15 + i * .42
        for j in range(5):                             # strands of white water over each ledge, a dark basin above it
            a = -97.06 + j * .15
            k.quad('foam', (a, h, z), (a + .1, h, z), (a + .11, h + .34, z + .12), (a + .01, h + .34, z + .12))
        k.quad('rock', (-97.1, h, z + .04), (-96.3, h, z + .04), (-96.3, h + .34, z + .15), (-97.1, h + .34, z + .15))
        k.quad('water', (-97.1, h + .34, z + .12), (-96.3, h + .34, z + .12), (-96.3, h + .355, z + .43), (-97.1, h + .355, z + .43))
        for s in (-1, 1):
            x = -96.7 + s * r.uniform(.6, .95)
            boulder(k, x, z + .1, h - .4, r.uniform(.5, .9), r.uniform(.4, .7), r.uniform(.6, 1.), i * 3 + s, 'rock', r.uniform(0, 3), .5)
    for i in range(18):                                # low wall of boulders along the kerb
        t = i / 17
        x = -103.2 + 13.2 * t
        z = 25.55 - 1.95 * min(1, t * 1.28)
        if abs(x + 96.7) > .8:
            boulder(k, x, z, g.y(x, z, -7.4) - .25, r.uniform(.6, .95), r.uniform(.45, .7), r.uniform(.5, .8), 60 + i, 'rock', r.uniform(0, 3), .5)
    for i in range(40):
        x, z = r.uniform(-103, -91.6), r.uniform(24.4, 26.3)
        if abs(x + 96.7) > 1.2 and (g.at(x, z) or ('', ''))[1] == 'library bed':
            k.put(r.choice(('bush_a', 'bush_a', 'ball', 'bush_b')), x, g.y(x, z) - .1, z, r.uniform(0, 6), r.uniform(.55, .95), (r.uniform(.8, 1.2), .95, .75))
    for x in (-93.4, -95.1):                           # round stone tubs at the kerb
        h = g.y(x, 22.6, -7.3)
        k.lathe('exposed', x, 22.6, [(.42, h), (.46, h + .55), (.36, h + .56), (0, h + .5)], 16)
        k.walk.post(x, 22.6, .46, h + .6)
    # Blue arrows on the risers show which side goes up.
    w = Way(next(s['line'] for s in layout.STEPS if s['name'] == 'walkway steps'))
    for i, text in ((3, '↓↑'), (8, '↓↑'), (14, '↓↑')):
        for t, o in zip(text, (-.9, .9)):
            d = w.length * (i + .0) / 20
            x, h, z = w(w.length - d, o)
            h = -3.3 + 3.3 * (i + .5) / 20
            k.sign(t, (x - .012, h, z), -90, .15, .15, '#ffffff', '#1f6fd0')
    # Chain and cones where the road goes on below the building.
    for z in (18.4, 21.2, 24.2):
        h = g.y(-102.9, z, -7.5)
        k.lathe('markorange', -102.9, z, [(.17, h + .03), (.04, h + .7), (0, h + .7)], 12)
        k.lathe('panel_white', -102.9, z, [(.118, h + .32), (.085, h + .46)], 12)
        k.box('dark', -103.1, -102.7, h, h + .04, z - .2, z + .2, skip='b')
        k.walk.post(-102.9, z, .22, h + .8)
    for a, b in ((18.4, 21.2), (21.2, 24.2)):
        h = g.y(-102.9, (a + b) / 2, -7.5) + .6
        k.tube('yellow', [(-102.9, h, a), (-102.9, h - .12, (a + b) / 2), (-102.9, h, b)], .018, 4, cap=False)


def numbers(k):
    """Plates on every tenth riser of the long stairs, counted from the foot, as in photographs of 2022 and 2025."""
    step = 0
    for name in ('long steps foot', 'long steps', 'long steps top'):
        s = next(s for s in layout.STEPS if s['name'] == name)
        line = s['line'][::-1]
        for p, q, n in zip(line, line[1:], risers(line, s['count'])):
            l = math.dist(p[:2], q[:2])
            u = ((q[0] - p[0]) / l, (q[1] - p[1]) / l)
            for i in range(n):
                step += 1
                if step % 10 == 0:
                    a, rise = l * i / n - .014, (q[2] - p[2]) / n
                    k.sign(str(step), (p[0] + u[0] * a + u[1] * .6, p[2] + rise * (i + .5), p[1] + u[1] * a - u[0] * .6), math.degrees(math.atan2(-u[0], -u[1])), .21, .108, '#ffffff', '#3f5566')


def annex(k):
    """Timber terrace at the western end of Wonheunggwan annex."""
    y = -17.5
    k.sheet('darkplank', [(-149.6, -24), (-145.3, -24), (-145.3, -14), (-149.6, -14)], y + .03)
    for a, b in (((-149.5, y, -24), (-149.5, y, -22.5)), ((-149.5, y, -19.9), (-149.5, y, -14))):
        RAILS['dark'](k, [a, b], h=1.05)
        k.walk.block(-149.55, -149.45, a[2], b[2], y + 1.1)


def limit(k, x, y, z, t, more=''):
    """Speed limit of ten on a post. t is the bearing it faces."""
    k.tube('greysteel', [(x, y - .2, z), (x, y + 2.75, z)], .03, 6)
    n = (math.sin(t), math.cos(t))
    for r, d, mat in ((.3, .045, 'markred'), (.235, .055, 'panel_white')):
        k.poly(mat, [(x + n[0] * d + n[1] * r * math.cos(a), y + 2.4 + r * math.sin(a), z + n[1] * d - n[0] * r * math.cos(a)) for a in (i * math.tau / 20 for i in range(20))])
    k.sign('10', (x + n[0] * .07, y + 2.4, z + n[1] * .07), math.degrees(t), .34, .24, '#151515')
    for i, text in enumerate(['교내서행', *([more] if more else [])]):
        k.sign(text, (x + n[0] * .06, y + 1.94 - i * .22, z + n[1] * .06), math.degrees(t), .56, .17, '#1d1d1d', '#f4f4f2')
    k.walk.post(x, z, .06, y + 3)


def north_road(k):
    """Notice boards, posts and hedges along the red pavement that leads down from the plaza, and the rocks that hold the bank
    further down."""
    g = k.ground
    w = Way([(x, z, 0.) for x, z in layout.NORTH_OUT])
    near = lambda x, z, a, b: abs((x - a[0]) * (b[1] - a[1]) - (z - a[1]) * (b[0] - a[0])) / math.dist(a, b) < 2.3
    for i in range(23):
        x, _, z = w(5 + i * 3.5, -2.05)
        if near(x, z, (-40, -46.8), (-33.4, -46.8)) or near(x, z, (-93.4, -76.6), (-87.2, -67.6)) and x < -84:
            continue
        k.put('delineator', x, g.y(x, z, -3) - .01, z, 0, 1., (1., 1., 1.))
        k.walk.post(x, z, .07, 2)
    for s in (39.6, 44.8, 50.6):
        x, _, z = w(s, .85)
        edge = w(s, .1)
        t = w.bearing(s) + math.pi / 2
        k.put('notice', x, max(g.y(x, z, -4), g.y(edge[0], edge[2], -4) - .3), z, t, 1., (1., 1., 1.))
        c, d = math.cos(t), math.sin(t)
        k.walk.wall([(x + c * u + d * v, z - d * u + c * v) for u, v in ((-1.35, -.3), (1.35, -.3), (1.35, .3), (-1.35, .3))], 1)
    for s, o in ((35.6, .45), (71, .45)):              # speed limit
        x, _, z = w(s, o)
        limit(k, x, g.y(x, z, -4), z, w.bearing(s) + math.pi)
    r = random.Random(61)
    for i in range(20):                                # low hedge above the square
        x, _, z = w(w.length - 33 + i * 1.45, 1.05 + r.uniform(-.1, .2))
        if (g.at(x, z) or ('', ''))[1] == 'wood':
            k.put('bush_a', x, g.y(x, z, -7) - .1, z, r.uniform(0, 6), r.uniform(.7, .95), (r.uniform(.85, 1.1), .95, .7))
    w = Way([(x, z, 0.) for x, z in layout.HILL_OUT])
    for i in range(50):
        s = 36 + i * 1.22
        x, _, z = w(s, .75 + r.uniform(-.12, .15))
        if math.dist((x, z), (-155.3, -110.2)) < 2.1:          # foot of the steps to the Dongwoo tower
            continue
        boulder(k, x, z, g.y(*w(s, -.2)[::2], -15) - .25, r.uniform(1., 1.5), r.uniform(.7, 1.), r.uniform(.9, 1.7), 500 + i, 'quarry', w.bearing(s) + math.pi / 2 + r.uniform(-.3, .3), .6)


def terrace(k):
    """Timber terrace with lattice sides, red posts and a white awning on the wooded slope opposite Wonheunggwan."""
    u, n = (.639, .769), (-.769, .639)
    at = lambda a, b: (-81.2 + u[0] * a + n[0] * b, -64.8 + u[1] * a + n[1] * b)
    a0, a1, b0, b1 = -.9, 7.8, -2.7, 2.7
    c = [at(a0, b0), at(a1, b0), at(a1, b1), at(a0, b1)]
    y = max(k.ground.y(x, z, -6) for x, z in c) + .15
    k.sheet('darkplank', c, y)
    for p, q in zip(c, c[1:] + c[:1]):
        l = math.dist(p, q)
        fr = frame(*q, p[0] - q[0], p[1] - q[1])
        k.bar('brownwood', fr, 0, l, y - .22, y + .02, -.05, .04, back=True)
        for h0, h1 in ((-1.7, -.25), (.12, .95)):      # lattice below the floor and in the railing
            m = max(2, round(l / .32))
            for i in range(m):
                x0, x1 = l * i / m, l * (i + 1) / m
                k.bar('brownwood', fr, x0, x0 + .035, y + h0, y + h1, -.02, .02, back=True)
            for j in range(round((h1 - h0) / .3) + 1):
                h = y + h0 + j * .3
                k.bar('brownwood', fr, 0, l, h, h + .035, -.02, .02, back=True)
        k.bar('brownwood', fr, 0, l, y + .96, y + 1.04, -.06, .06, back=True)
    for a in (a0 + .1, (a0 + a1) / 2, a1 - .1):
        for b in (b0 + .1, b1 - .1):
            x, z = at(a, b)
            k.lathe('vermilion', x, z, [(.08, y - 1.6), (.08, y + 3.1), (0, y + 3.1)], 8)
    for b in (b0 + .1, b1 - .1):
        k.tube('vermilion', [(*[v for v in (at(a0, b)[0],)], y + 2.95, at(a0, b)[1]), (at(a1, b)[0], y + 2.95, at(a1, b)[1])], .05, 6)
    p = [at(0, -.45), at(6.9, -.45), at(6.9, .45), at(0, .45)]
    k.prism('panel_white', p, y + 3.0, y + 3.08, bottom=True)
    for a in (1.2, 3.5, 5.8):
        x, z = at(a, 1.9)
        k.put('bench', x, y, z, math.atan2(-n[0], -n[1]), 1., (.8, .7, .7))
    k.walk.wall(c, y + 1.1)


def student_front(k):
    """Gilded child Buddha on its pedestal at the edge of the yard of the student hall."""
    x, z = -186.9, -152.3
    y = k.ground.y(x, z, -20.5)
    for a, h0, h1 in ((.62, -.3, .18), (.46, .18, 1.5), (.54, 1.5, 1.64)):
        k.box('greygranite', x - a, x + a, y + h0, y + h1, z - a, z + a, skip='b')
    k.lathe('gilt', x, z, [(.34, y + 1.64), (.38, y + 1.72), (.24, y + 1.78), (.15, y + 1.82), (.19, y + 2.02), (.16, y + 2.3), (.17, y + 2.42), (.07, y + 2.5), (.06, y + 2.53), (.12, y + 2.58), (.14, y + 2.68), (.1, y + 2.8), (0, y + 2.84)], 14)
    k.tube('gilt', [(x + .15, y + 2.42, z), (x + .2, y + 2.66, z + .03), (x + .17, y + 2.96, z + .05)], .035, 6)
    k.tube('gilt', [(x - .15, y + 2.42, z), (x - .21, y + 2.22, z + .03), (x - .19, y + 1.98, z + .05)], .035, 6)
    k.walk.wall([(x - .62, z - .62), (x + .62, z - .62), (x + .62, z + .62), (x - .62, z + .62)], y + 2.9)


def build_north():
    k = Kit()
    k.ground = ground()
    arbour(k)
    hakrim(k)
    side_gate(k)
    north_road(k)
    terrace(k)
    student_front(k)
    return k


def library_side(k):
    """Walk above the road along the library: pines over a clipped hedge, the parapet of its south terrace, and what stands at
    the foot of the stairs."""
    g, r = k.ground, random.Random(2002)
    for a, b in ((46.9, 81.2), (85.6, 97.1)):
        line = [(-51.75, z) for z in (a + (b - a) * i / 8 for i in range(9))]
        hedge(k, [(x, g.y(x, z, -1), z) for x, z in line], 1.05, .82, 'hedgecore')
        for i in range(int((b - a) / .8)):
            z = a + .4 + i * .8
            k.put(('bush_a', 'bush_b')[i % 2], -51.75 + r.uniform(-.12, .12), g.y(-51.75, z, -1) + .1, z, r.uniform(0, 6), r.uniform(.62, .72), (r.uniform(.8, .95), .92, .6))
    for z in (49.2, 53.6, 57.8, 62.2, 66.4, 70.8, 75.2, 79.6, 87.4, 91.4, 95.4):
        k.put(('pine_a', 'pine_b')[int(z) % 2], -52.5, g.y(-52.5, z, -1) - .1, z, r.uniform(0, 6), r.uniform(.68, .8) if int(z) % 2 == 0 else r.uniform(.9, 1.05), (.95, 1., .92))
    # Parapet with a steel rail where the south terrace ends above the slope.
    y = .3
    line = [(-55.1, y, 100.05), (-69.45, y, 100.05), (-69.45, y, 97.6)]
    for p, q in zip(line, line[1:]):
        k.bar_line('granite', (p[0], y - 1.6, p[2]), (q[0], y - 1.6, q[2]), .26, 2.)
        n = (abs(q[2] - p[2]) > 1) * .16, (abs(q[0] - p[0]) > 1) * .16
        k.walk.wall([(p[0] - n[0], p[2] - n[1]), (q[0] - n[0], q[2] - n[1]), (q[0] + n[0], q[2] + n[1]), (p[0] + n[0], p[2] + n[1])])
    railing(k, [(x, h + .4, z) for x, h, z in line], .68, 'greysteel', 1.9, 1)
    for x0, x1, z0, z1 in ((-51.35, -51.05, 81.6, 85.1), (-53.25, -52.95, 97.6, 100.1)):       # gratings at the foot of both stairs
        k.sheet('gutter', [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], lambda x, z: g.y(x, z, -1) + .015)
    for x, z, t, kind, tone in ((-50.5, 86.4, 1.45, 'aframe', None), (-50.3, 92.6, 1.45, 'aframe', None), (-50.4, 96.3, 1.5, 'aframe', None), (-40.7, 43.4, -2.31, 'aframe', None), (40.2, 43.8, 2.36, 'aframe', None),
                                *((-50.35, z, -1.35 + .1 * math.sin(z), 'scooter', c) for z, c in ((50.6, (.55, .05, .04)), (52., (.06, .06, .07)), (53.6, (.62, .62, .6)), (56.4, (.05, .05, .06)), (58.4, (.5, .5, .5)), (63., (.05, .05, .055)), (80.2, (.05, .05, .055))))):
        h = g.y(x, z, 0.)
        k.put(kind, x, h, z, t, 1., tone or (1., 1., 1.))
        a, b = (.35, .8) if kind == 'aframe' else (.95, .3)
        c, s = math.cos(t), math.sin(t)
        k.walk.wall([(x + c * u + s * v, z - s * u + c * v) for u, v in ((-b, -a), (b, -a), (b, a), (-b, a))], h + 1)
    h = g.y(-51.9, 81.2, -1)
    k.lathe('brownwood', -51.5, 81.2, [(.1, h), (.055, h + .3), (.045, h + 3.1)], 8)
    k.lathe('lamp', -51.5, 81.2, [(.08, h + 3.1), (.2, h + 3.25), (.24, h + 3.45), (.2, h + 3.65), (0, h + 3.74)], 14)
    h = g.y(-51.2, 85.6, -1)
    k.tube('greysteel', [(-51.5, h, 85.5), (-51.5, h + 2., 85.5)], .025, 6)
    k.sign('금연구역', (-51.46, h + 1.75, 85.5), 90, .42, .16, '#5b2b78', '#e3cfe9')
    # Parking for disabled visitors at the corner stairs.
    for x, z, w, e, text in ((-53.6, 101.1, 1.15, .8, '장애인 전용 주차구역'), (-54.4, 103.4, .62, .72, 'P6')):
        h = g.y(-52.8, z, 0.)
        k.lathe('concrete', x, z, [(.28, h), (.26, h + .16), (0, h + .18)], 12)
        k.tube('greysteel', [(x, h, z), (x, h + 2.35, z)], .028, 6)
        k.box('bluepanel', x + .03, x + .06, h + 1.6, h + 1.6 + e, z - w / 2, z + w / 2)
        k.sign(text, (x + .075, h + 1.6 + e * (.82 if w > 1 else .5), z), 90, w * .86, .15 if w > 1 else .42, '#ffffff')
        if w > 1:
            k.sign('P', (x + .075, h + 1.6 + e * .38, z), 90, .34, .44, '#ffffff')
        k.walk.post(x, z, .28, h + 2)


def sangnok_front(k):
    """South wall of the science building opposite Sangnokwon: a long notice board under a small roof, the door round the
    corner, a lamp with banners and the emergency post beside the walk."""
    g, r = k.ground, random.Random(1958)
    fr = frame(-27.5, 127.5, 1, 0)
    y = g.y(-23, 128.4, 3)
    k.bar('darkplank', fr, .9, 9.4, y + .82, y + 2.3, 0, .1)
    k.quad('shingle', fr(.6, y + 2.3, .62), fr(9.7, y + 2.3, .62), fr(9.7, y + 2.66, 0), fr(.6, y + 2.66, 0))
    k.bar('darkplank', fr, .6, 9.7, y + 2.22, y + 2.3, .5, .6)
    for a in (.95, 3.7, 6.5, 9.2):
        k.bar('darkplank', fr, a, a + .14, y, y + 2.3, .05, .17)
    x = 1.25
    while x < 8.8:
        w, h = r.uniform(.42, .7), r.uniform(.6, 1.02)
        if r.random() < .8:
            k.quad(r.choice(('panel_white', 'panel_white', 'bluepanel', 'yellowtile', 'markorange', 'mint', 'lilac')), *(fr(a, b, .115) for a, b in ((x, y + 1.06), (x + w, y + 1.06), (x + w, y + 1.06 + h), (x, y + 1.06 + h))))
            k.quad('boardgrey', *(fr(a, b, .12) for a, b in ((x + .07, y + 1.2), (x + w - .07, y + 1.2), (x + w - .07, y + 1.28), (x + .07, y + 1.28))))
        x += w + .09
    fr = frame(-27.5, 97.3, 0, 1)
    y = g.y(-28.4, 125, 3)
    k.bar('greysteel', fr, 26.9, 27.9, y + .1, y + 2.25, 0, .05)
    k.bar('cement', fr, 26.6, 28.2, y - .2, y + .12, 0, .8)
    x, z = -28.6, 128.8
    y = g.y(x, z, 3)
    k.put('globes', x, y - .02, z, math.pi / 2, 1., (1., 1., 1.))
    k.walk.post(x, z, .2, y + 3)
    for s in (-1, 1):
        k.box('cloth', x + .04, x + .07, y + 1.15, y + 2.5, *sorted((z + s * .09, z + s * .62)))
        k.sign('가을 축전', (x + .085, y + 1.95, z + s * .355), 90, .44, .14, '#3f4f9c')
        k.sign('가을 축전', (x + .025, y + 1.95, z + s * .355), -90, .44, .14, '#3f4f9c')
    x, z = -32.3, 121.8
    y = g.y(x, z, 2.6)
    k.box('panel_white', x - .2, x + .2, y - .2, y + 3.3, z - .14, z + .14, skip='b')
    k.box('bluepanel', x - .21, x + .21, y + 2.7, y + 3.05, z - .15, z + .15, skip='b')
    k.sign('비상벨', (x + .215, y + 2.87, z), 90, .24, .12, '#ffffff')
    k.walk.post(x, z, .28, y + 3)


def hall_lane(k):
    """North tip of the bank between the lane beside Myeongjingwan and the road down to the field."""
    g = k.ground
    at = lambda x, z: g.y(x, z, -.4)
    limit(k, 51.1, at(51.1, 52.9), 52.9, math.pi * .97, '이륜차절대서행')
    k.put('globes', 50.5, at(50.5, 53.5) - .02, 53.5, math.pi, 1., (1., 1., 1.))
    k.walk.post(50.5, 53.5, .2, 3)
    h = at(49.9, 52.9)
    k.box('darkgranite', 49.55, 50.15, h - .1, h + 1.75, 52.55, 52.67)
    k.sign('신한은행', (49.85, h + 1.35, 52.54), 180, .44, .12, '#e8ecef')
    for i in range(4):
        k.box('boardgrey', 49.65, 50.05, h + .62 + i * .12, h + .66 + i * .12, 52.535, 52.552)
    k.walk.block(49.5, 50.2, 52.45, 52.75, h + 1.8)


def build_south():
    k = Kit()
    k.ground = ground()
    library_court(k)
    library_side(k)
    sangnok_front(k)
    hall_lane(k)
    numbers(k)
    annex(k)
    for x, z in ((-31.9, 130.4), (-32.4, 137.8), (-32.4, 141.6)):       # slatted tubs in front of Sangnokwon
        y = k.ground.y(x, z, 3)
        k.put('barrel', x, y - .01, z, 0, 1., (2., 1.9, 1.6))
        k.put('ball', x, y + .35, z, 0, .62, (1.15, 1.1, .7))
        k.walk.post(x, z, .82, y + 1)
    return k


def solid(k, way, s0, s1, o, top=1.2, half=.05):
    """Keeps visitors off a railing or wall beside a way."""
    marks = [s0, *(a for a in way.at if s0 < a < s1), s1]
    for a, b in zip(marks, marks[1:]):
        p, q, u, v = way(a, o - half), way(b, o - half), way(b, o + half), way(a, o + half)
        k.walk.wall([(c[0], c[2]) for c in (p, q, u, v)], max(p[1], q[1]) + top)


def bridge(k):
    """Western end of the bridge to Hyehwagwan: steps on one side, a ramp on the other, a granite lantern at either corner."""
    g = k.ground
    for z in (22.3, 28.3):
        y = g.y(119.1, z, -3.3)
        k.put('lantern', 119.1, max(y, -3.5) - .05, z, math.pi / 2, 1.1, (1., 1., 1.))
        k.walk.post(119.1, z, .42, -1)
    for z, x0, x1 in ((25.2, 114, 119.3), (22.78, 113.9, 119.6)):
        h = lambda x: -2.1 - 1.15 * (x - 113.8) / 5.9
        railing(k, [(x0, h(x0), z), (x1, h(x1), z)], 1., 'alu', 1.7, 1)
        k.walk.block(x0, x1, z - .04, z + .04, -1)
    k.box('exposed', 113.8, 119.7, -5, -2.75, 27.95, 28.2, skip='b')
    k.walk.block(113.8, 119.7, 27.95, 28.2, -2.7)


def garden(k):
    """Entrance and garden on the eastern side of Manhae hall, the lane along the building and its clipped yews."""
    g = k.ground
    fr = frame(87.04, 28.3, 0, -1)
    glazing(k, fr, 0, 3.6, -.05, 2.75, 4, (2.15,), .08, 'glass', 'alu', .09, .08, 2)
    k.box('panel_white', 86.9, 91.9, 2.8, 3.08, 24.1, 28.9)
    for z in (24.5, 28.4):
        k.box('panel_white', 91.3, 91.55, -.1, 2.8, z - .12, z + .12, skip='tb')
        k.walk.post(91.42, z, .16, 3)
    r = random.Random(1981)
    trees = [(99, 20.2), (104.6, 18.9), (110, 20.4), (97.2, 30.9), (103.5, 31), (109.4, 30.6), (100.6, 23.3)]
    for i, (x, z) in enumerate(trees):
        y = g.y(x, z, -2)
        k.put(('broad_c', 'cherry')[i % 2], x, y - .05, z, r.uniform(0, 6), r.uniform(.82, 1.02), (r.uniform(1., 1.3), 1., .7))
        if z < 29:
            k.box('exposed', x - .75, x + .75, y - .1, y + .06, z - .75, z + .75, skip='b')
            k.box('soil', x - .62, x + .62, y - .1, y + .08, z - .62, z + .62, skip='b')
            k.walk.post(x, z, .28, y + 4)
    for x, z, b in ((96.6, 22.7, 0), (103.4, 22.4, 0), (107.6, 21.9, 0), (99.6, 29.7, 180), (106.4, 29.4, 180)):
        k.put('bench', x, g.y(x, z, -2) - .01, z, math.radians(b), 1., (1., 1., 1.))
        k.walk.post(x, z, .6, -1)
    for i in range(18):                                # big clipped yews between the lane and the yard of the temple
        z = 33.4 + i * 1.72
        if abs(z - 64.6) < 1.9:
            continue
        x = 93.2 + r.uniform(-.12, .12)
        k.put('ball', x, g.y(x, z, -3) - .12, z, r.uniform(0, 6), r.uniform(1.15, 1.5), (r.uniform(.85, 1.02), .98, .78))
    for z in (38.5, 54):
        x = 89.05
        k.put('globes', x, g.y(x, z, -3) - .02, z, math.pi / 2, .9, (1., 1., 1.))
        k.walk.post(x, z, .16, 1)


def century_stairs(k):
    """Rocks and shrubs that line the timber stairs down to the centennial stone."""
    w = Way(next(s['line'] for s in layout.STEPS if s['name'] == 'century steps'))
    wild = lambda s, o: all((k.ground.at(*w(s, o + e)[::2]) or ('', ''))[1] in ('wood', 'grass', 'soil') for e in (-.5, 0, .5))
    r = random.Random(1906)
    for side in (-1, 1):
        for i in range(9):
            s, o = .9 + i * 1.08, side * (1.75 + r.uniform(0, .2))
            if wild(s, o + side * .3):
                x, y, z = w(s, o)
                boulder(k, x, z, min(y, k.ground.y(x, z, y)) - .35, r.uniform(.7, 1.1), r.uniform(.5, .8), r.uniform(.7, 1.), 700 + i + 20 * (side > 0), 'rock', r.uniform(0, 3), .5)
            s, o = .6 + i * 1.08, side * (2.7 + r.uniform(0, .5))
            if wild(s, o + side * .2):
                x, y, z = w(s, o)
                k.put(('bush_b', 'bush_a', 'ball')[i % 3], x, k.ground.y(x, z, y) - .1, z, r.uniform(0, 6), r.uniform(.8, 1.1), (r.uniform(.95, 1.3), 1.05, .7))


def business(k):
    """Café of glass and timber slats beside the stairs of the business building, picnic tables under the pines."""
    g, y = k.ground, -20.9
    a, b, c, d = 222.2, 226.3, 60.2, 66.4              # the closed half with slats
    k.box('brownwood', a + .1, b, y - .5, y + .35, c + .1, d, skip='b')
    for fr, l in ((frame(b, c, -1, 0), b - a), (frame(a, c, 0, 1), d - c), (frame(a, d, 1, 0), b - a)):
        k.bar('brownwood', fr, 0, l, y + .3, y + 3., -.2, -.04)
        for i in range(int(l / .13)):
            k.bar('brownwood', fr, .03 + i * .13, .10 + i * .13, y + .35, y + 2.75, -.04, .03)
        k.bar('yellowtile', fr, 0, l, y + 2.8, y + 3.5, -.15, .0)
        for x in (0, l - .1):
            k.bar('greysteel', fr, x, x + .1, y, y + 3.5, -.1, .05)
    P = lambda x, z, h: (x, y + h + .10 * (x - a) * -1 + .1, z)
    k.quad('charcoal', P(a - .5, d + .5, 4.0), P(b + .3, d + .5, 4.0), P(b + .3, c - .6, 4.0), P(a - .5, c - .6, 4.0))
    k.quad('charcoal', P(a - .5, c - .6, 3.8), P(b + .3, c - .6, 3.8), P(b + .3, d + .5, 3.8), P(a - .5, d + .5, 3.8))
    for p, q in (((a - .5, c - .6), (b + .3, c - .6)), ((a - .5, d + .5), (a - .5, c - .6)), ((b + .3, c - .6), (b + .3, d + .5))):
        k.quad('charcoal', P(*p, 3.8), P(*q, 3.8), P(*q, 4.0), P(*p, 4.0))
    e, f = 230., 61.2                                  # the glazed half
    k.box('granite', b, e + .5, y - .3, y + .16, c - .3, d + .3, skip='b')
    k.box('granite', b, e + .2, y - .3, y + .31, c, d + .1, skip='b')
    for fr, l in ((frame(e, f, -1, 0), e - b), (frame(e, d, 0, -1), d - f), (frame(b, d, 1, 0), e - b)):
        glazing(k, fr, 0, l, y + .3, y + 2.9, max(2, round(l / 1.25)), (y + 2.2,), 0, 'glass', 'greysteel', .08, .08, 3)
        k.bar('greysteel', fr, 0, l, y + 2.9, y + 3.05, -.1, .1)
    Q = lambda x, z, h: (x, y + h + .06 * (x - b), z)
    k.quad('roofdeck', Q(b, d + .4, 3.25), Q(e + .6, d + .4, 3.25), Q(e + .6, f - .7, 3.25), Q(b, f - .7, 3.25))
    k.quad('soffit', Q(b, f - .7, 3.08), Q(e + .6, f - .7, 3.08), Q(e + .6, d + .4, 3.08), Q(b, d + .4, 3.08))
    for p, q in (((b, f - .7), (e + .6, f - .7)), ((e + .6, f - .7), (e + .6, d + .4))):
        k.quad('greysteel', Q(*p, 3.08), Q(*q, 3.08), Q(*q, 3.25), Q(*p, 3.25))
    k.walk.block(a, e, c, d, y + 3.4)
    k.walk.draw('building', layout.FOOT['pavilion'])
    r = random.Random(82)
    for x, z, t in ((230.8, 57.4, .2), (233.2, 58.6, .3), (231.4, 60.1, .2), (239.6, 61.5, 1.4), (240.6, 64, 1.5), (239.4, 66.3, 1.3), (236.4, 60.2, .6)):
        h = g.y(x, z, y)
        k.put('picnic', x, h - .02, z, t, 1., (1., 1., 1.))
        k.walk.post(x, z, .95, h + .8)
    for x, z, s in ((232.6, 62.6, .72), (236.6, 57.9, .6), (238.2, 68.2, .8), (216.6, 48.4, .5), (220.4, 48.3, .42)):
        k.put('pine_b', x, g.y(x, z, y) - .05, z, r.uniform(0, 6), s, (1., 1.05, .9))
        k.walk.post(x, z, .2, y + 4)
    for i in range(9):                                 # boulders at the foot of the stairs, on the side of the café and of the bed
        x, z = (221.2 + i * .55, 57.9 + r.uniform(0, .6)) if i < 5 else (223.1, 47.2 + (i - 5) * .75)
        boulder(k, x, z, g.y(x, z, y) - .3, r.uniform(.7, 1.1), r.uniform(.6, .9), r.uniform(.6, 1.), 200 + i, 'rock', r.uniform(0, 3), .5)
    k.box('greystone', 229.3, 231.2, y, y + 1.15, 55.1, 55.75, skip='b')               # bins
    for i in range(3):
        k.box('dark', 229.4 + i * .6, 229.85 + i * .6, y + .8, y + .98, 55.74, 55.76, skip='b')
    k.walk.block(229.3, 231.2, 55.1, 55.75, y + 1.2)
    x, z = 222.6, 58.6                                 # lamp with two flags
    h = g.y(x, z, y)
    k.put('globes', x, h - .02, z, 0, 1.15, (1., 1., 1.))
    k.walk.post(x, z, .2, h + 3)


def gate_walk(k):
    """Timber walk along the gate road and the stair house it leads to. In reality these stairs turn inside the building;
    here they run straight along its wall, because every spot of the ground can carry only one floor."""
    g = k.ground
    w = Way(layout.BOARDS)
    for o in (-1.04, 1.04):
        RAILS['dark'](k, w.run(1.6, w.length - .1, o, 0, 3.4), h=1.)
        solid(k, w, 1.6, w.length - .1, o)
    r = random.Random(284)
    for i in range(6):                                 # ginkgos between the walk and the road
        x, y, z = w(3.5 + i * 6.3, -1.85)
        k.put('ginkgo_a', x, g.y(x, z, y) - .05, z, r.uniform(0, 6), r.uniform(.8, 1.), (1., 1., 1.))
    for i in range(26):                                # shrubs and stones on the slope behind it
        x, y, z = w(2 + i * 1.55, r.uniform(2.2, 3.5))
        k.put(r.choice(('bush_a', 'bush_a', 'bush_b')), x, g.y(x, z, y) - .1, z, r.uniform(0, 6), r.uniform(.6, .85), (r.uniform(.85, 1.1), .95, .75))
    for i, (x, z) in enumerate(((264., 100.3), (263.2, 100.8), (262.4, 101.3), (263.5, 99.5), (262.5, 100.), (261.8, 100.7), (262.9, 98.9), (261.7, 99.4))):
        boulder(k, x, z, g.y(x, z, -34) - .3, r.uniform(.7, 1.15), r.uniform(.6, .9), r.uniform(.6, 1.1), 300 + i, 'rock', r.uniform(0, 3), .5)
    # High wall that carries the terrace of the building, with its parasols.
    a, b = (259.9, 97.3), (281.5, 86.2)
    l = math.dist(a, b)
    fr, top = frame(*a, b[0] - a[0], b[1] - a[1]), -26.4
    k.wall('creamwall', fr, 0, l, -38, top, cell=3.5)
    k.bar('exposed', fr, -.05, l, top, top + .25, -.3, .08, back=True)
    k.sheet('slab', [a, b, (280.6, 73), (258.8, 94.2)], top + .02)
    railing(k, [fr(.1, top + .25, -.1), fr(l, top + .25, -.1)], .95, 'greysteel', 1.8, 2)
    for x, z, q, mat in ((262.1, 94.9, 1.7, 'markorange'), (267.9, 91.6, 1.4, 'bluepanel'), (271.9, 88.1, 1.3, 'bluepanel'), (274.9, 86.4, 1.3, 'bluepanel')):
        k.tube('alu', [(x, top, z), (x, top + 2.5, z)], .035, 5)
        for i in range(8):
            t, u = i * math.tau / 8, (i + 1) * math.tau / 8
            k.poly(mat, [(x, top + 2.95, z), (x + q * math.cos(u), top + 2.3, z + q * math.sin(u)), (x + q * math.cos(t), top + 2.3, z + q * math.sin(t))])
    # Stair house: granite steps between a rendered wall and the building, then two bays under glass.
    w = Way(next(s['line'] for s in layout.STEPS if s['name'] == 'business stairs'))
    s1, s2, n = 9.2, w.length - .9, 1.47
    slab(k, 'exposed', w, 0, s1, -n - .28, -n, -1.3, .95)
    slab(k, 'granite', w, 0, s1, -n - .33, -n + .04, .95, 1.03)
    slab(k, 'panel_grey', w, 5.2, s1, n, n + .25, -1.5, 3.1)
    solid(k, w, 0, s1, -n - .1, 1.1)
    solid(k, w, 5.2, s1, n + .12, 3.1)
    for o0, o1, inner in ((-n - .2, -n, -n + .012), (n, n + .2, n - .012)):
        slab(k, 'panel_grey', w, s1, s2, o0, o1, -1.5, 1.2 if o0 < 0 else 3.05)
        for h0, h1, mat in ((0, 1.16, 'lilac'),) + (((1.16, 3.0, 'palelime'),) if o0 > 0 else ()):
            marks = [s1, *(v for v in w.at if s1 < v < s2), s2]
            for a, b in zip(marks, marks[1:]):
                q = [w(a, inner, h0), w(b, inner, h0), w(b, inner, h1), w(a, inner, h1)]
                k.quad(mat, *(q if o0 < 0 else q[::-1]))
        solid(k, w, s1, s2, (o0 + o1) / 2, 3, .1)
    m = 12
    for i in range(m + 1):
        s = s1 + (s2 - s1) * i / m
        for o in (-n - .1, n + .1):
            k.tube('panel_white', [w(s, o, 1.1), w(s, o, 3.05)], .05, 5)
        k.tube('panel_white', [w(s, -n - .1, 3.05), w(s, n + .1, 3.05)], .05, 5)
        if i < m:
            t = s1 + (s2 - s1) * (i + 1) / m
            k.quad('glass_film', w(s, -n - .1, 1.25), w(t, -n - .1, 1.25), w(t, -n - .1, 3.), w(s, -n - .1, 3.))
            k.quad('sheeting', w(s, -n - .2, 3.1), w(t, -n - .2, 3.1), w(t, n + .2, 3.1), w(s, n + .2, 3.1))
    for o in (-n - .1, n + .1):
        k.tube('panel_white', w.run(s1, s2, o, 3.06), .07, 5)


def bank(k):
    """Rocks and clipped shrubs on the bank opposite Manhae hall, along the road down to the field."""
    g = k.ground
    w = Way([(50.1, 52.6, 0.), (51.6, 52.3, 0.), (53.6, 60, 0.), (56, 75, 0.), (57.8, 87.5, 0.), (60.4, 100, 0.), (63.4, 109.6, 0.)])
    wild = lambda x, z: (g.at(x, z) or ('', ''))[1] == 'wood'
    r = random.Random(59)
    for i in range(int(w.length / 1.15)):
        s = .6 + i * 1.15
        x, _, z = w(s, .8 + r.uniform(-.1, .15))
        if wild(x, z):
            boulder(k, x, z, g.y(*w(s, -.3)[::2], -4) - .25, r.uniform(.9, 1.35), r.uniform(.6, .9), r.uniform(.6, 1.15), 800 + i, 'rock', w.bearing(s) + math.pi / 2 + r.uniform(-.3, .3), .5)
        for o in (1.9, 3.3):
            x, _, z = w(s, o + r.uniform(-.25, .25))
            if wild(x, z) and r.random() < .8:
                k.put(('ball', 'bush_a', 'ball', 'bush_b')[(i + int(o)) % 4], x, g.y(x, z, -4) - .12, z, r.uniform(0, 6), r.uniform(.65, .95), (r.uniform(.85, 1.25), .98, .66))


def boards(k):
    """Notice boards in orange frames along the road behind the law building, which step down with it, and two green ones on
    the wall of Hyehwagwan. The row was green in 2021 and orange in a photograph of 2023-09."""
    g = k.ground
    for i in range(10):
        x = 52.4 + i * 1.92
        fr = frame(x, -47.25, 1, 0)
        y = g.y(x + .9, -46.5, -.5)
        for a in (0, 1.86):
            k.bar('orange', fr, a - .05, a + .05, y - .6, y + 2.2, -.05, .05, back=True)
        k.bar('taupe', fr, .05, 1.81, y + .5, y + 2.06, -.03, .03, back=True)
        for h in (.42, 2.05):
            k.bar('orange', fr, 0, 1.86, y + h, y + h + .09, -.04, .05, back=True)
        k.quad('orange', fr(-.1, y + 2.16, .34), fr(1.96, y + 2.16, .34), fr(1.96, y + 2.3, -.12), fr(-.1, y + 2.3, -.12))
        k.bar('orange', fr, -.1, 1.96, y + 2.1, y + 2.17, .28, .34, back=True)
        k.bar('exposed', fr, -.04, 1.9, y - .6, y + .22, -.1, .1, back=True)
        if i % 3 != 1:
            k.bar(('panel_white', 'redpanel')[i % 4 == 2], fr, .3 + .2 * (i % 2), .72 + .2 * (i % 2), y + 1., y + 1.6, .03, .036)
    k.walk.block(52.3, 71.7, -47.4, -47.1, 2)
    fr = frame(168.4, -36.06, -1, 0)
    for a in (.6, 10.2):
        y = -15.3 + (1.1 if a > 5 else 0)
        k.bar('fencegreen', fr, a, a + 3.6, y + .8, y + 2.3, 0, .09)
        k.bar('palegreen', fr, a + .1, a + 3.5, y + .9, y + 2.2, .05, .1)
        for j in range(4):
            k.bar(('panel_white', 'bluepanel')[j % 2], fr, a + .4 + j * .75, a + .8 + j * .75, y + 1.15 + .1 * (j % 2), y + 1.75 + .1 * (j % 2), .1, .106)
    for i in range(12):
        x, z = 153.4 + i * 3., -37.4
        k.put('delineator', x, g.y(x, z, -14) - .01, z, 0, 1., (1., 1., 1.))
        k.walk.post(x, z, .07, -10)


def cafe(k):
    """Terrace of the café at the foot of Hyehwagwan: a concrete platform with a white steel pergola and railing."""
    g = k.ground
    x0, x1, z0, z1 = 152.6, 164.4, 67.4, 74.3
    y = max(g.y(x, z1 + .6, -15.6) for x in (x0, x1)) + .42
    k.box('exposed', x0, x1, y - 3, y, z0, z1, skip='b')
    k.sheet('darkplank', [(x0 + .15, z0), (x1 - .15, z0), (x1 - .15, z1 - .15), (x0 + .15, z1 - .15)], y + .02)
    k.walk.wall([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y + 1)
    for z in (z1 - .2, z0 + .3):
        for i in range(5):
            x = x0 + .3 + (x1 - x0 - .6) * i / 4
            k.box('panel_white', x - .06, x + .06, y, y + 2.75, z - .06, z + .06, skip='b')
        k.box('panel_white', x0, x1, y + 2.75, y + 2.92, z - .07, z + .07)
    for i in range(13):
        x = x0 + .2 + (x1 - x0 - .4) * i / 12
        k.box('panel_white', x - .035, x + .035, y + 2.9, y + 3.02, z0 - .2, z1 + .3)
    k.quad('sheeting', (x0, y + 3.05, z1 - 2.6), (x1, y + 3.05, z1 - 2.6), (x1, y + 3.05, z0), (x0, y + 3.05, z0))
    RAILS['bars'](k, [(x0 + .1, y, z0), (x0 + .1, y, z1 - .1), (x1 - .1, y, z1 - .1), (x1 - .1, y, z0)], h=1., mat='panel_white', hand='panel_white')
    for i in range(3):                                 # long counter with benches
        x = x0 + 1.4 + i * 3.6
        k.put('picnic', x + .6, y, z1 - 2., 0, 1., (1.5, 1.4, 1.3))
    k.put('ginkgo_a', 158.4, y - .4, 70.2, 1.2, .95, (1., 1., 1.))
    k.box('exposed', 145.4, 151.4, y - 3, y + .3, 70.9, 74.3, skip='b')             # planted wall towards the annex
    for i in range(9):
        k.put(('bush_a', 'bush_b')[i % 2], 146 + i * .64, y + .2, 72.4 + .6 * math.sin(i * 2.1), i * 1.3, .8, (.95, .95, .75))
    k.walk.block(145.4, 151.4, 70.9, 74.3, y + .4)


def build_east():
    k = Kit()
    k.ground = ground()
    for part in (bridge, garden, century_stairs, business, gate_walk, bank, boards, cafe):
        part(k)
    return k
