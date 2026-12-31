"""Find the roofs of the quarter below the campus in the aerial view: python -X utf8 research/town.py research/local

Regions of even colour become boxes when they fill most of the smallest rectangle around them. Only the place, the size and
the colour family of a roof are kept, in modeling/blender/town.npz. Heights are guesses from the size of the plot."""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RAW = Path(sys.argv[1])
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAW / 'air2'))
from frame2 import PX  # noqa: E402

X0, X1, Z0, Z1, K = -330, 290, -330, 62, 2.5          # metres and pixels per metre
W, H = int((X1 - X0) * K), int((Z1 - Z0) * K)
im = Image.open(RAW / 'air2/mosaic.png').convert('RGB')
p0 = np.array(PX(X0, Z0))
px, pz = (np.array(PX(X0 + 1, Z0)) - p0) / K, (np.array(PX(X0, Z0 + 1)) - p0) / K
view = im.transform((W, H), Image.AFFINE, (px[0], pz[0], p0[0], px[1], pz[1], p0[1]), Image.BICUBIC)
a = np.asarray(view.filter(ImageFilter.MedianFilter(5))).astype(int)
layout = (ROOT / 'modeling/blender/layout.py').read_text(encoding='utf8')
town = eval(re.search(r"shape\('north town', 'townfloor', (\[.*?\]), soft", layout).group(1))
mask = Image.new('1', (W, H))
ImageDraw.Draw(mask).polygon([((x - X0) * K, (z - Z0) * K) for x, z in town], fill=1)
free = np.asarray(mask) & (a.sum(2) > 30)

# Streets and car parks that look like roofs.
for q in ([(138, -180), (176, -196), (178, -140), (136, -150)], [(176, -196), (300, -186), (300, -150), (178, -140)], [(58, -248), (84, -238), (104, -222), (80, -214), (62, -226)], [(-62, -262), (-38, -276), (-30, -256), (-52, -250)], [(-172, -262), (-120, -276), (-118, -232), (-176, -232)]):
    ImageDraw.Draw(mask).polygon([((x - X0) * K, (z - Z0) * K) for x, z in q], fill=0)
free = np.asarray(mask) & (a.sum(2) > 30)

# Buildings that open data already knows.
C, S = math.cos(math.radians(17.656)), math.sin(math.radians(17.656))
known = Image.new('1', (W, H))
for w in json.load(open(RAW / 'around/buildings.json', encoding='utf8'))['elements']:
    p = [((g['lon'] - 127.0001746) * 88270, -(g['lat'] - 37.5582283) * 110990) for g in w.get('geometry', ())]
    p = [(C * e + S * s, -S * e + C * s) for e, s in p]
    if len(p) > 3 and all(X0 < x < X1 and Z0 < z < Z1 for x, z in p):
        ImageDraw.Draw(known).polygon([((x - X0) * K, (z - Z0) * K) for x, z in p], fill=1)
free &= ~np.asarray(known)

# Grow regions of even colour.
lab = np.zeros((H, W), int)
flat, open_ = a.reshape(-1, 3).tolist(), free.ravel().tolist()
seen = [0] * (W * H)
regions = []
for start in range(W * H):
    if seen[start] or not open_[start]:
        continue
    seen[start] = 1
    todo, cells = [start], []
    m = list(map(float, flat[start]))
    while todo:
        q = todo.pop()
        cells.append(q)
        c = flat[q]
        n = min(len(cells), 400)
        for i in range(3):
            m[i] += (c[i] - m[i]) / n
        x = q % W
        for o in (q - W, q + W, q - 1 if x else -1, q + 1 if x < W - 1 else -1):
            if 0 <= o < W * H and not seen[o] and open_[o]:
                e = flat[o]
                if abs(e[0] - m[0]) + abs(e[1] - m[1]) + abs(e[2] - m[2]) < 44 and abs(e[0] - c[0]) + abs(e[1] - c[1]) + abs(e[2] - c[2]) < 24:
                    seen[o] = 1
                    todo.append(o)
    if 26 < len(cells) / K / K < 1500:
        regions.append((np.array(cells), m))
print('regions', len(regions))


def hull(p):
    p = sorted(map(tuple, p))
    def half(q):
        out = []
        for v in q:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (v[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (v[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(v)
        return out[:-1]
    return half(p) + half(p[::-1])


found = []
for cells, m in regions:
    x, z = X0 + (cells % W + .5) / K, Z0 + (cells // W + .5) / K
    area = len(cells) / K / K
    q = np.array(hull(np.column_stack([x, z])[::max(1, len(x) // 1500)]))
    best = None
    for i in range(len(q)):
        d = q[(i + 1) % len(q)] - q[i]
        t = math.atan2(d[1], d[0])
        c, s = math.cos(t), math.sin(t)
        u, v = q[:, 0] * c + q[:, 1] * s, -q[:, 0] * s + q[:, 1] * c
        w, h = np.ptp(u), np.ptp(v)
        if best is None or w * h < best[0]:
            mu, mv = (u.max() + u.min()) / 2, (v.max() + v.min()) / 2
            best = (w * h, mu * c - mv * s, mu * s + mv * c, w, h, t)
    box, cx, cz, w, h, t = best
    r, g, b = m
    light = (r + g + b) / 3
    fill = area / box
    leafy = g > r + 3 and g > b + 8 and light < 100
    road = max(m) - min(m) < 14 and light < 118 and (fill < .72 or max(w, h) > 3.2 * min(w, h))
    if min(w, h) < 4.2 or fill < .56 or leafy or road:
        continue
    kind = 0 if g > r + 7 and g > b - 4 else 1 if b > r + 16 else 2 if r > g + 22 else 3 if light > 165 else 4 if light < 96 else 5
    found.append((area * fill, cx, cz, w + .9, h + .9, t, kind))
found.sort(reverse=True)
kept = []
for f in found:
    _, cx, cz, w, h, t, kind = f
    c, s = math.cos(t), math.sin(t)
    pts = [(cx + u * w * c - v * h * s, cz + u * w * s + v * h * c) for u in (-.4, -.2, 0, .2, .4) for v in (-.4, -.2, 0, .2, .4)]
    hit = 0
    for x, z in pts:
        for g in kept:
            d, e = x - g[1], z - g[2]
            cc, ss = math.cos(g[5]), math.sin(g[5])
            if abs(d * cc + e * ss) < g[3] / 2 and abs(-d * ss + e * cc) < g[4] / 2:
                hit += 1
                break
    if hit < 6:
        kept.append(f)
# Large blocks read by hand: middle, size, angle in degrees, colour family, height.
BIG = [(131, -198, 60, 40, 14, 3, 16), (116, -258, 34, 24, 50, 5, 72), (92, -276, 46, 20, 38, 4, 46), (-91, -256, 66, 10.5, -34.5, 0, 15), (-97, -260, 9, 15, -34.5, 0, 14), (-33.5, -279, 11, 35, -9, 3, 14), (-50, -287, 23, 11, -31, 3, 12),
       (-235, -20, 27, 13, -39, 2, 12), (-233, 3, 13, 36, -33, 2, 12), (235, -196, 12, 19, -14, 3, 19), (250, -198, 8.5, 19, -14, 3, 19), (264, -205, 8.5, 21, -14, 3, 19), (276, -207, 8.5, 17, -14, 3, 19), (-137, -247.5, 13, 11, -15, 3, 8), (-14, -181, 23, 13, -3, 0, 12), (-12, -209, 18, 20, 0, 2, 9)]
clear = []
for f in kept:
    if not any(math.dist(f[1:3], b[:2]) < min(b[2:4]) * .55 for b in BIG):
        clear.append((*f[1:7], 0))
kept = [(x, z, w, h, math.radians(t), kind, high) for x, z, w, h, t, kind, high in BIG] + clear

# Second pass: whatever is neither street, green nor taken gets a plain house turned like its neighbour.
raw = np.asarray(view.filter(ImageFilter.GaussianBlur(1.2))).astype(int)
r, g, b = raw[..., 0], raw[..., 1], raw[..., 2]
light, spread = raw.sum(2) / 3, raw.max(2) - raw.min(2)
rest = free & ~((g > r + 2) & (g > b + 6) & (light < 100)) & ~((spread < 15) & (light > 62) & (light < 108)) & (light > 34)
taken = Image.new('1', (W, H))
pen = ImageDraw.Draw(taken)


def corners(x, z, w, h, t, grow=0.):
    c, s = math.cos(t), math.sin(t)
    w, h = w + grow, h + grow
    return [((x + u * w * c - v * h * s - X0) * K, (z + u * w * s + v * h * c - Z0) * K) for u, v in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]


for f in kept:
    pen.polygon(corners(*f[:5], .8), fill=1)
rest &= ~np.asarray(taken)
size = [(12, 10), (10, 9), (9, 7.5), (7.5, 6.5)]
for w, h in size:
    for z in np.arange(Z0 + 6, Z1 - 6, 1.6):
        for x in np.arange(X0 + 6, X1 - 6, 1.6):
            i, j = int((x - X0) * K), int((z - Z0) * K)
            if not rest[j, i]:
                continue
            near = min(kept, key=lambda f: (f[0] - x)**2 + (f[1] - z)**2)
            if math.dist(near[:2], (x, z)) > 60:
                continue
            q = corners(x, z, w, h, near[4])
            lo, hi = [int(min(v[n] for v in q)) for n in (0, 1)], [int(max(v[n] for v in q)) + 1 for n in (0, 1)]
            if lo[0] < 0 or lo[1] < 0 or hi[0] >= W or hi[1] >= H:
                continue
            stamp = Image.new('1', (hi[0] - lo[0], hi[1] - lo[1]))
            ImageDraw.Draw(stamp).polygon([(u - lo[0], v - lo[1]) for u, v in q], fill=1)
            m = np.asarray(stamp)
            part = rest[lo[1]:hi[1], lo[0]:hi[0]]
            if part[m].mean() < .80:
                continue
            c = raw[lo[1]:hi[1], lo[0]:hi[0]][m].mean(0)
            v = c.mean()
            kind = 0 if c[1] > c[0] + 5 and c[1] > c[2] - 4 else 1 if c[2] > c[0] + 14 else 2 if c[0] > c[1] + 20 else 3 if v > 150 else 4 if v < 90 else 5
            kept.append((x, z, w, h, near[4], kind, 0))
            grown = Image.new('1', (hi[0] - lo[0], hi[1] - lo[1]))
            ImageDraw.Draw(grown).polygon([(u - lo[0], v - lo[1]) for u, v in corners(x, z, w, h, near[4], 1.0)], fill=1)
            rest[lo[1]:hi[1], lo[0]:hi[0]] &= ~np.asarray(grown)
# Beyond the edge of the picture: plain houses on the same street pattern.
import random  # noqa: E402
r_ = random.Random(5)
inside, unseen = np.asarray(mask), a.sum(2) < 3
for i in range(-30, 30):
    for j in range(-30, 30):
        if i % 5 == 0 or j % 6 == 0:
            continue
        u, v = i * 15 + r_.uniform(-2, 2), j * 14 + r_.uniform(-2, 2)
        x, z = .953 * u - .303 * v - 20, .303 * u + .953 * v - 150
        if not (X0 + 8 < x < X1 - 8 and Z0 + 8 < z < Z1 - 8):
            continue
        q = [(int((x + d - X0) * K), int((z + e - Z0) * K)) for d in (-6, 0, 6) for e in (-6, 0, 6)]
        if all(inside[n, m] and unseen[n, m] for m, n in q) and all(math.dist(f[:2], (x, z)) > 11 for f in kept):
            kept.append((x, z, r_.uniform(8, 13), r_.uniform(7.5, 11), .308, r_.choice((0, 0, 3, 4, 5, 5, 1)), 0))
rows = np.array(kept, 'f4')
np.savez_compressed(ROOT / 'modeling/blender/town.npz', roofs=np.round(rows, 2))
print('roofs', len(rows), (ROOT / 'modeling/blender/town.npz').stat().st_size, 'bytes')
if len(sys.argv) > 2:
    d = ImageDraw.Draw(view)
    for x, z, w, h, t, kind, _ in rows:
        q = corners(x, z, w, h, t)
        d.line(q + q[:1], fill=('lime', 'cyan', 'red', 'white', 'orange', 'yellow')[int(kind)], width=2)
    view.save(sys.argv[2], quality=88)
