"""Condense open data around the campus into modeling/blender/around.npz.

  python research/around.py path/to/raw

raw holds buildings.json (Overpass: way["building"](37.5475,126.9850,37.5700,127.0150);out geom;),
campus.json (the same service, with way 268230784, the campus boundary),
near/ and far/ (AWS Terrain Tiles, Terrarium PNG, named z_x_y.png at zoom 14 and 11).
Map data (c) OpenStreetMap contributors, ODbL 1.0. Terrain: Mapzen / AWS Terrain Tiles, from SRTM and other public sources."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

RAW = Path(sys.argv[1])
OUT = Path(__file__).resolve().parents[1] / 'modeling/blender/around.npz'
LAT, LON, DATUM = 37.5582283, 127.0001746, 82.39          # model origin, plaza level above the sea
AXIS = math.radians(17.656)                               # bearing of the plaza axis against true north
C, S = math.cos(AXIS), math.sin(AXIS)
MX, MY = 88270., 110990.                                  # metres per degree
CENTRE = (20., 20.)


def model(lat, lon):
    e, s = (lon - LON) * MX, -(lat - LAT) * MY
    return C * e + S * s, -S * e + C * s


class Terrain:
    def __init__(self, folder, zoom):
        files = {tuple(map(int, f.stem.split('_')[1:])): f for f in folder.glob(f'{zoom}_*.png')}
        xs, ys = sorted({k[0] for k in files}), sorted({k[1] for k in files})
        self.a = np.zeros((len(ys) * 256, len(xs) * 256))
        for (x, y), f in files.items():
            p = np.asarray(Image.open(f).convert('RGB'), float)
            i, j = (x - xs[0]) * 256, (y - ys[0]) * 256
            self.a[j:j + 256, i:i + 256] = p[:, :, 0] * 256 + p[:, :, 1] + p[:, :, 2] / 256 - 32768
        bad = self.a < -5                                  # a few broken samples
        self.a[bad] = 20
        n = 2**zoom
        self.x = ((LON + 180) / 360 * n - xs[0]) * 256
        self.y = ((1 - math.asinh(math.tan(math.radians(LAT))) / math.pi) / 2 * n - ys[0]) * 256
        self.res = 156543.034 * math.cos(math.radians(LAT)) / n

    def smooth(self, times):
        for _ in range(times):
            p = np.pad(self.a, 1, 'edge')
            self.a = (p[1:-1, 1:-1] * 4 + (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) * 2 + p[:-2, :-2] + p[:-2, 2:] + p[2:, :-2] + p[2:, 2:]) / 16
        return self

    def __call__(self, x, z):
        u, v = np.asarray(x, float), np.asarray(z, float)
        px, py = self.x + (C * u - S * v) / self.res - .5, self.y + (S * u + C * v) / self.res - .5
        i, j = np.clip(np.floor(px).astype(int), 0, self.a.shape[1] - 2), np.clip(np.floor(py).astype(int), 0, self.a.shape[0] - 2)
        f, g = np.clip(px - i, 0, 1), np.clip(py - j, 0, 1)
        a = self.a
        return (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - g) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * g - DATUM


def simplify(p, tolerance):
    """Douglas-Peucker on a closed ring."""
    def walk(q):
        if len(q) < 3:
            return q
        a, b = np.array(q[0]), np.array(q[-1])
        n = np.array([a[1] - b[1], b[0] - a[0]])
        l = np.hypot(*n)
        d = [abs(np.dot(np.array(v) - a, n)) / l if l > 1e-6 else math.dist(v, a) for v in q]
        k = int(np.argmax(d))
        return walk(q[:k + 1])[:-1] + walk(q[k:]) if d[k] > tolerance else [q[0], q[-1]]
    k = max(range(len(p)), key=lambda i: math.dist(p[0], p[i]))
    return walk(p[:k + 1])[:-1] + walk(p[k:] + p[:1])[:-1]


near, far = Terrain(RAW / 'near', 14), Terrain(RAW / 'far', 11)
ground = Terrain(RAW / 'near', 14).smooth(14)
# Polar height field. Rings widen with distance, bearings are measured from +x towards +z.
rings = np.array([300, 345, 395, 450, 515, 590, 675, 770, 870, 980, 1090, 1200, 1310, 1430, 1580, 1780, 2050, 2400, 2850.])
turns = 240
a = np.arange(turns) * math.tau / turns
X, Z = CENTRE[0] + rings[:, None] * np.cos(a), CENTRE[1] + rings[:, None] * np.sin(a)
bearing = np.degrees(np.arctan2(-X, Z))                   # degrees west of the plaza axis
hill = near(X, Z)
flat = ground(X, Z)
# Namsan and its spur towards Jangchungdan are wooded. Everything else is town.
wood = ((flat > 6) & (bearing > -42) & (bearing < 76) & (rings[:, None] < 2300)) | (flat > 75)
height = np.where(wood, hill, flat)
# The street that leads from the back gate towards Chungmuro runs downhill; the radar heights carry the roofs beside it.
side = np.clip((np.abs(X + 151 + (Z + 260) * -.12) - 14) / 26, 0, 1)
lane = (Z < -250) & (Z > -640)
height = np.where(lane, np.minimum(height, -37 + side * 60), height)
height = np.where((Z < -245) & (Z > -400) & (np.abs(X + 150) < 95), np.minimum(height, -35.5), height)
# Mountains beyond the far plane become silhouettes that keep their angle of view.
layers = []
for lo, hi in ((2900, 5200), (5200, 8200), (8200, 15000)):
    r = np.arange(lo, hi, 60.)
    h = far(CENTRE[0] + r[:, None] * np.cos(a), CENTRE[1] + r[:, None] * np.sin(a)) - r[:, None]**2 / 1.5e7
    layers.append((h / r[:, None]).max(0))
campus = next(w for w in json.load(open(RAW / 'campus.json', encoding='utf8'))['elements'] if w['id'] == 268230784)
campus = [model(g['lat'], g['lon']) for g in campus['geometry']]


def inside(x, z):
    ok = False
    for (a, b), (c, d) in zip(campus, campus[1:] + campus[:1]):
        if (b > z) != (d > z) and x < (c - a) * (z - b) / (d - b) + a:
            ok = not ok
    return ok


rows, points = [], []
for w in json.load(open(RAW / 'buildings.json', encoding='utf8'))['elements']:
    p = [model(g['lat'], g['lon']) for g in w['geometry']][:-1]
    if len(p) < 3:
        continue
    cx, cz = sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p)
    area = abs(sum(p[i][0] * p[i - 1][1] - p[i - 1][0] * p[i][1] for i in range(len(p)))) / 2
    r = math.dist((cx, cz), CENTRE)
    t = w['tags']
    try:
        h = float(t.get('height', '').split()[0]) if t.get('height') else float(t['building:levels']) * 3.4 + 1
    except (KeyError, ValueError, IndexError):
        # Without a tag, taller blocks are assumed on larger plots and along the main roads.
        h = 7 + min(26, area**.5 * .62) + (w['id'] * 2654435761 % 97) / 97 * 6
    if inside(cx, cz) or t.get('building') == 'roof' or area < 30 or r > 1650 or (r > 850 and h < 24) or (r > 550 and area < 70):
        continue
    q = simplify(p, 1.2 if r < 500 else 2.2)
    if len(q) < 3:
        continue
    y = float(ground(cx, cz))
    if y > 40 and r > 600 and -40 < math.degrees(math.atan2(-cx, cz)) < 76:
        continue                                           # behind the ridge, its height is uncertain
    rows.append((len(points), len(q), y, h, w['id'] % 997, r))
    points += q
np.savez_compressed(OUT, rings=rings.astype('f4'), height=np.rint(height * 10).astype('i2'), wood=wood, layers=np.array(layers, 'f4'),
                    towns=np.array(rows, 'f4'), points=np.rint(np.array(points) * 10).astype('i2'))
# The share of the open data that the model uses, offered under the same licence (ODbL 1.0).
with open(OUT.parents[2] / 'public/assets/around.tsv', 'w', encoding='utf8', newline='\n') as f:
    f.write('# Buildings around the campus, (c) OpenStreetMap contributors, ODbL 1.0. Metres on the plaza axes of the model; heights without a tag are guesses.\n')
    f.write('ground\theight\toutline x,z\n')
    for first, n, y, h, *_ in rows:
        f.write(f"{y:.1f}\t{h:.1f}\t{' '.join(f'{px:.1f},{pz:.1f}' for px, pz in points[first:first + n])}\n")
print('buildings', len(rows), 'corners', len(points), OUT.stat().st_size // 1024, 'KB')
for b in range(0, 60, 10):
    k = int(round(math.degrees(math.atan2(math.cos(math.radians(b)), -math.sin(math.radians(b)))) / 360 * turns)) % turns
    print(b, 'W', round(float(np.degrees(np.arctan2(height[:, k] + 12, rings)).max()), 1), end=' | ')
