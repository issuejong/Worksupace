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


def spray(name, draw_leaf, twigs, leaves, spread, base, seed, bark=(96, 78, 60)):
    """Twigs radiate from below the centre; leaves cluster along them, darker inside."""
    r = random.Random(seed)
    n = SIZE * K
    im = Image.new('RGBA', (n, n), (*[int(c * .75) for c in base], 0))
    d = ImageDraw.Draw(im)
    tips = []
    for i in range(twigs):
        a = i * 2.39996 + r.random() * .5
        l = n * spread * (.35 + .65 * math.sqrt((i + 1) / twigs))
        x, y = n / 2 + l * math.cos(a), n / 2 + l * math.sin(a) * .94
        d.line([(n / 2, n * .56), ((n / 2 + x) / 2 + r.uniform(-20, 20), (n * .56 + y) / 2), (x, y)], fill=(*bark, 255), width=4 * K)
        tips.append((x, y, a, l))
    todo = []
    for x, y, a, l in tips:
        for _ in range(leaves):
            t = r.random()**.6
            px = n / 2 + (x - n / 2) * t + r.gauss(0, n * .035)
            py = n * .53 + (y - n * .53) * t + r.gauss(0, n * .035)
            todo.append((r.random(), px, py, a))
    for depth, px, py, a in sorted(todo):
        draw_leaf(d, r, px, py, a, .62 + .55 * depth + .12 * (n / 2 - py) / n, base, n)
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


def needles(d, r, x, y, a, g, base, n):
    for _ in range(9):
        t = -math.pi / 2 + r.gauss(0, .95)
        s = n * r.uniform(.030, .052)
        d.line([(x, y), (x + s * math.cos(t), y + s * math.sin(t))], fill=shade(base, g * r.uniform(.8, 1.2)), width=K + 1)


if __name__ == '__main__':
    spray('leaf_ginkgo', fan, 19, 34, .40, (158, 184, 66), 3)
    spray('leaf_pine', needles, 21, 24, .39, (92, 124, 62), 5, (120, 84, 62))
    spray('leaf_broad', oval(.48, .016, .026), 21, 44, .40, (112, 142, 62), 7)
    spray('leaf_hedge', oval(.55, .010, .017), 26, 74, .42, (96, 122, 48), 9)
