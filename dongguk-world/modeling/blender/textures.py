"""Surface maps for the plaza and Myeongjingwan, generated from measured module sizes.

Run with the system Python (numpy, Pillow): python modeling/blender/textures.py
Photographs were used to read sizes and average colours. No photo pixels are copied.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parents[2] / 'public/assets'
rng = np.random.default_rng(1956)


def noise(size, cells, seed):
    """Periodic value noise in 0..1. cells may be a pair (x, y)."""
    cx, cy = (cells, cells) if np.isscalar(cells) else cells
    g = np.random.default_rng(seed).random((cy, cx))
    y, x = np.mgrid[0:size, 0:size] / size
    x, y = x * cx, y * cy
    i, j = x.astype(int), y.astype(int)
    f, h = x - i, y - j
    f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h)
    a, b = g[j % cy, i % cx], g[j % cy, (i + 1) % cx]
    c, d = g[(j + 1) % cy, i % cx], g[(j + 1) % cy, (i + 1) % cx]
    return (a * (1 - f) + b * f) * (1 - h) + (c * (1 - f) + d * f) * h


def fractal(size, cells, seed, octaves=5, gain=.5):
    out, amp, total = 0, 1, 0
    for k in range(octaves):
        c = cells * 2**k if np.isscalar(cells) else tuple(v * 2**k for v in cells)
        out = out + amp * noise(size, c, seed + 17 * k)
        total += amp
        amp *= gain
    return out / total


def normals(height, metres):
    """Tangent-space normal map from a periodic height field in metres. +v points up."""
    step = metres / height.shape[0]
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) / (2 * step)
    dy = (np.roll(height, 1, 0) - np.roll(height, -1, 0)) / (2 * step)
    n = np.dstack([-dx, -dy, np.ones_like(dx)])
    return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5


def save(name, rgb, quality=84):
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255 + .5).astype(np.uint8))
    im.save(OUT / (name + '.webp'), quality=quality, method=6)
    print(name, im.size, (OUT / (name + '.webp')).stat().st_size // 1024, 'KB')


def blocks(cells, sizes, seed):
    """Fill a periodic grid with interlocking rectangles. Returns id, x, y, w, h per cell."""
    r = np.random.default_rng(seed)
    grid = -np.ones((cells, cells), int)
    rects = []
    for y in range(cells):
        for x in range(cells):
            if grid[y, x] >= 0:
                continue
            for w, h in [sizes[i] for i in r.permutation(len(sizes))] + [(3, 1), (2, 1), (1, 1)]:
                xs, ys = np.arange(x, x + w) % cells, np.arange(y, y + h) % cells
                if (grid[np.ix_(ys, xs)] < 0).all():
                    grid[np.ix_(ys, xs)] = len(rects)
                    rects.append((x, y, w, h))
                    break
    return grid, np.array(rects)


def block_distance(size, cells, grid, rects):
    """Distance in cell units from each pixel to its own block edge, and block-local coordinates."""
    v, u = (np.mgrid[0:size, 0:size] + .5) * cells / size
    k = grid[v.astype(int), u.astype(int)]
    x, y, w, h = np.moveaxis(rects[k], -1, 0)
    lu, lv = (u - x) % cells, (v - y) % cells
    return k, np.minimum(np.minimum(lu, w - lu), np.minimum(lv, h - lv)), lu / w, lv / h


def ashlar():
    # Rock-faced granite laid in broken courses. 30 x 30 cells of 0.14 m, repeated every 4.2 m.
    size, cells, metres = 1024, 30, 4.2
    sizes = [(4, 1), (5, 1), (6, 1), (4, 1), (5, 1), (7, 1), (4, 1), (4, 2), (3, 2)]
    grid, rects = blocks(cells, sizes, 1954)
    k, d, lu, lv = block_distance(size, cells, grid, rects)
    n = len(rects)
    tone, warm, tilt, bulge = rng.random(n), rng.random(n), rng.normal(0, 1, (n, 2)), rng.random(n)
    d = d * metres / cells                                  # metres
    wobble = (fractal(size, 40, 3) - .5) * .010
    face = np.clip((d + wobble - .006) / .016, 0, 1)
    face = face * face * (3 - 2 * face)
    chips = fractal(size, 22, 5, 5, .56)
    grit = fractal(size, 120, 9, 3)
    height = face * (.009 + .010 * bulge[k]) + (chips - .5) * .030 * face + (grit - .5) * .0028
    height += (tilt[k, 0] * (lu - .5) + tilt[k, 1] * (lv - .5)) * .0035 * face
    stain = fractal(size, (7, 3), 21)
    base = np.array([.640, .625, .590]) * (.955 + .08 * tone[k])[..., None]
    base = base * (1 + (warm[k][..., None] - .5) * np.array([.030, .008, -.024]))
    base *= (.72 + .36 * chips + .15 * grit + .10 * stain)[..., None]
    speck = noise(size, 512, 31)
    base *= (1 - .17 * (speck > .86) + .10 * (speck < .1))[..., None]
    mortar = np.array([.545, .530, .500]) * (.80 + .3 * grit)[..., None]
    f = face[..., None]
    save('mj_wall', mortar * (1 - f) + base * f)
    save('mj_wall_n', normals(height, metres), 88)
    ao = .62 + .38 * np.clip(d / .022, 0, 1)
    save('mj_wall_arm', np.dstack([ao, .86 - .10 * tone[k] * face, np.zeros_like(ao)])[::2, ::2], 80)


def granite(size, seed, base, spread=1.):
    fine, mid = noise(size, size // 2, seed), noise(size, size // 4, seed + 1)
    cloud = fractal(size, 5, seed + 2)
    t = (.90 + .13 * cloud - .20 * spread * (fine > .80) - .13 * spread * (mid > .82) + .11 * spread * (fine < .13))
    return np.array(base) * t[..., None]


def cladding():
    # Honed granite panels on the canopy: 0.60 m courses, two panels per repeat.
    size, metres = 1024, 1.2
    v, u = (np.mgrid[0:size, 0:size] + .5) / size * 2
    d = np.minimum(np.minimum(u % 1, 1 - u % 1), np.minimum(v % 1, 1 - v % 1)) * .6
    joint = np.clip((d - .0025) / .003, 0, 1)
    tone = rng.random((2, 2))[v.astype(int) % 2, u.astype(int) % 2]
    c = granite(size, 40, (.735, .725, .70)) * (.955 + .08 * tone)[..., None]
    save('mj_panel', c * (.52 + .48 * joint)[..., None])
    save('mj_panel_n', normals(joint * .003 + noise(size, 512, 44) * .0004, metres), 86)


def paving():
    # Granite setts, 0.34 m, joints aligned north-south as photographed. 8 x 8 per repeat.
    size, n = 1024, 8
    v, u = (np.mgrid[0:size, 0:size] + .5) / size * n
    iu, iv = u.astype(int), v.astype(int)
    d = np.minimum(np.minimum(u % 1, 1 - u % 1), np.minimum(v % 1, 1 - v % 1)) * .34
    joint = np.clip((d - .0032) / .004, 0, 1)
    tone, beige = rng.random((n, n))[iv, iu], (rng.random((n, n)) > .86)[iv, iu]
    c = granite(size, 60, (.665, .650, .615), .8) * (.90 + .17 * tone)[..., None]
    c = c * np.where(beige[..., None], (1.055, 1.0, .925), (1., 1., 1.))
    c *= (.92 + .15 * fractal(size, 4, 65))[..., None]
    dirt = np.array([.36, .335, .29])
    j = joint[..., None]
    save('mj_paver', dirt * (1 - j) + c * j)
    height = joint * .004 + (noise(size, 340, 66) - .5) * .0009 + (rng.random((n, n))[iv, iu]) * .0016 * joint
    save('mj_paver_n', normals(height, n * .34), 86)


def lattice():
    # Grass blocks: 0.20 m concrete faces on a 0.30 m module, as beside the memorial in September 2026.
    size, n = 512, 4
    v, u = (np.mgrid[0:size, 0:size] + .5) / size * n
    e = (fractal(size, 24, 70) - .5) * .05
    d = np.maximum(np.abs(u % 1 - .5), np.abs(v % 1 - .5)) + e
    top = np.clip((.345 - d) / .03, 0, 1)
    tone = rng.random((n, n))[v.astype(int), u.astype(int)]
    c = granite(size, 72, (.675, .665, .635), .7) * (.90 + .16 * tone)[..., None]
    turf = fractal(size, 60, 75, 3)
    green = np.array([.300, .375, .140]) * (.55 + .95 * turf)[..., None]
    earth = np.array([.300, .245, .155]) * (.55 + .8 * turf)[..., None]
    mix = np.clip(fractal(size, 7, 78) * 2.6 - .7, 0, 1)[..., None]
    t = top[..., None]
    save('mj_lattice', (earth * (1 - mix) + green * mix) * (1 - t) + c * t, 82)
    save('mj_lattice_n', normals(top * .012 + turf * .008 * (1 - top), n * .3), 84)


def patina():
    # Weathered bronze of the elephants: vertical run-off streaks over a blue-grey skin.
    size = 512
    cloud, streak = fractal(size, 6, 90), fractal(size, (46, 3), 95, 4)
    wrinkle = fractal(size, (12, 60), 99, 3)
    t = np.clip(.5 * cloud + .75 * streak - .28, 0, 1)[..., None]
    dark, pale = np.array([.225, .240, .225]), np.array([.560, .600, .565])
    save('mj_patina', dark * (1 - t) + pale * t, 82)
    h = np.abs(wrinkle - .5) * .012 + (cloud - .5) * .006
    save('mj_patina_n', normals(h, 1.6), 84)


if __name__ == '__main__':
    todo = sys.argv[1:] or ['ashlar', 'cladding', 'paving', 'lattice', 'patina']
    for name in todo:
        globals()[name]()
