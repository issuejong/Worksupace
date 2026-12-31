"""Leaf cards for the web renderer: one spray of foliage per image, centred on the card.

Run with the system Python: python modeling/blender/leaves.py
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parents[2] / 'public/assets'
SIZE, K = 512, 2                                  # final size, supersampling


def shade(rgb, g):
    return tuple(max(0, min(255, int(c * g))) for c in rgb) + (255,)


def spray(name, draw_leaf, sprigs, leaves, spread, tight, base, seed, bark=(96, 78, 60)):
    """Sprigs fanned over the card. Each has its own brightness, so the card still reads as
    separate tufts when it is only a few dozen pixels wide."""
    r = random.Random(seed)
    n = SIZE * K
    im = Image.new('RGBA', (n, n), (*[int(c * .55) for c in base], 0))
    d = ImageDraw.Draw(im)
    tips = []
    for i in range(sprigs):
        a = i * 2.39996 + r.uniform(-.25, .25)
        l = n * spread * math.sqrt((i + .55) / sprigs) * r.uniform(.94, 1.06)
        x, y = n / 2 + l * math.cos(a), n / 2 + l * math.sin(a)
        d.line([(n / 2, n * .54), ((n / 2 + x) / 2 + r.uniform(-20, 20), (n * .54 + y) / 2), (x, y)], fill=(*bark, 255), width=4 * K)
        tips.append((r.random(), x, y, a))
    for order, x, y, a in sorted(tips):
        g = .46 + .74 * order + .16 * (n / 2 - y) / n
        for j in range(leaves):
            t = j / leaves                               # inner leaves first, bright ones last
            q, u = r.gauss(0, tight * n), r.gauss(0, tight * n)
            draw_leaf(d, r, x + q, y + u, a, g * (.60 + .55 * t - .9 * u / (n * .2) * .25), base, n)
    im = im.resize((SIZE, SIZE), Image.LANCZOS)
    # Spread leaf colour under the transparent area so mipmaps do not darken the edges.
    alpha = im.getchannel('A')
    fill = im.convert('RGB').filter(ImageFilter.GaussianBlur(9))
    rgb = Image.composite(im.convert('RGB'), fill, alpha.point(lambda v: 255 if v > 100 else 0))
    rgb.putalpha(alpha)
    rgb.save(OUT / (name + '.webp'), quality=82, method=6, exact=True)
    print(name, (OUT / (name + '.webp')).stat().st_size // 1024, 'KB')


def fan(d, r, x, y, a, g, base, n):
    """Ginkgo: a notched fan on a thin stalk."""
    s = n * r.uniform(.020, .031)
    t = r.uniform(0, math.tau)
    pts = [(x, y)]
    for i in range(9):
        u = t - 1.05 + i * 2.1 / 8
        q = s * (1.0 if i != 4 else .72) * (1 + .07 * math.sin(i * 2.7))
        pts.append((x + q * math.cos(u), y + q * math.sin(u)))
    d.polygon(pts, fill=shade(base, g * r.uniform(.88, 1.14)))
    d.line([(x, y), (x - s * .8 * math.cos(t), y - s * .8 * math.sin(t))], fill=shade(base, g * .7), width=K)


def oval(ratio, lo, hi):
    def leaf(d, r, x, y, a, g, base, n):
        s, t = n * r.uniform(lo, hi), r.uniform(0, math.tau)
        c, q = math.cos(t), math.sin(t)
        pts = [(x + s * u * c - s * ratio * v * q, y + s * u * q + s * ratio * v * c) for u, v in ((-1, 0), (-.5, .85), (.2, .9), (1, 0), (.2, -.9), (-.5, -.85))]
        d.polygon(pts, fill=shade(base, g * r.uniform(.84, 1.16)))
    return leaf


def burst(d, r, x, y, a, g, base, n):
    """Pine: long needles radiating from a shoot, dark at the base and bright at the tips."""
    for _ in range(34):
        t = r.uniform(0, math.tau)
        s = n * r.uniform(.050, .088)
        c, q = math.cos(t), math.sin(t)
        k = r.uniform(.8, 1.2) * (1 - .22 * q)             # upper needles catch the sky
        d.line([(x, y), (x + s * .55 * c, y + s * .55 * q)], fill=shade(base, g * .52 * k), width=K + 1)
        d.line([(x + s * .45 * c, y + s * .45 * q), (x + s * c, y + s * q)], fill=shade(base, g * 1.12 * k), width=K)


def mass(name, draw_leaf, count, base, seed):
    """Opaque, tileable foliage for the inside of crowns and for clipped hedges."""
    r = random.Random(seed)
    n = SIZE * K
    im = Image.new('RGB', (n, n), tuple(int(c * .16) for c in base))
    d = ImageDraw.Draw(im)
    for i in range(count):
        g = .24 + .86 * (i / count)**1.5
        x, y, state = r.random() * n, r.random() * n, r.getstate()
        for dx in (-n, 0, n):
            for dy in (-n, 0, n):
                if -.1 * n < x + dx < 1.1 * n and -.1 * n < y + dy < 1.1 * n:
                    r.setstate(state)
                    draw_leaf(d, r, x + dx, y + dy, 0, g, base, n)
    im.resize((SIZE, SIZE), Image.LANCZOS).save(OUT / (name + '.webp'), quality=80, method=6)
    print(name, (OUT / (name + '.webp')).stat().st_size // 1024, 'KB')


if __name__ == '__main__':
    spray('leaf_ginkgo', fan, 17, 40, .36, .036, (138, 164, 62), 3)
    spray('leaf_pine', burst, 26, 3, .37, .012, (106, 128, 62), 5, (96, 74, 58))
    spray('leaf_broad', oval(.48, .016, .026), 17, 46, .36, .037, (116, 140, 62), 7)
    spray('leaf_hedge', oval(.55, .012, .020), 24, 44, .39, .031, (112, 130, 54), 9)
    mass('mass_broad', oval(.55, .014, .024), 5200, (104, 124, 54), 21)
    mass('mass_pine', burst, 520, (88, 110, 54), 22)
