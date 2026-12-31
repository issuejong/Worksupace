"""Condense heights inside the campus into modeling/blender/terrain.npz.

  python research/ground.py path/to/raw

raw holds lines.npy and spots.npy, the 5 m contours and spot heights of the Seoul contour map
(https://data.seoul.go.kr/dataList/OA-22241/F/1/datasetView.do, survey of 2023) in model
coordinates, field.npy made from them, and the folder near/ described in around.py.
The result is one height every 3 m in centimetres above the plaza (82.39 m)."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'modeling/blender/terrain.npz'
AROUND = np.load(HERE.parent / 'modeling/blender/around.npz')
RAW = Path(sys.argv[1])
LOW, HIGH, STEP = -330., 375., 3.

field = np.load(RAW / 'dem/field.npy')
FX, FZ = -320., -300.                                     # corner of the 1 m field


def seoul(x, z):
    x, z = np.clip(x - FX, 0, field.shape[1] - 1.01), np.clip(z - FZ, 0, field.shape[0] - 1.01)
    i, j = x.astype(int), z.astype(int)
    f, g = x - i, z - j
    return (field[j, i] * (1 - f) + field[j, i + 1] * f) * (1 - g) + (field[j + 1, i] * (1 - f) + field[j + 1, i + 1] * f) * g


def ring(x, z):
    """Heights of the surrounding terrain model, so that both meet without a step."""
    r, h = AROUND['rings'], AROUND['height'] / 10
    d, a = np.hypot(x - 20, z - 20), np.arctan2(z - 20, x - 20) % (2 * np.pi) / (2 * np.pi) * h.shape[1]
    k = np.clip(np.searchsorted(r, d) - 1, 0, 4)
    t = np.clip((d - r[k]) / (r[k + 1] - r[k]), 0, 1)
    i = a.astype(int) % h.shape[1]
    f, n = a - np.floor(a), (i + 1) % h.shape[1]
    return (h[k, i] * (1 - f) + h[k, n] * f) * (1 - t) + (h[k + 1, i] * (1 - f) + h[k + 1, n] * f) * t


axis = np.arange(LOW, HIGH + .1, STEP)
X, Z = np.meshgrid(axis, axis)
edge = np.minimum.reduce([X - FX, FX + field.shape[1] - 1 - X, Z - FZ, FZ + field.shape[0] - 1 - Z])
w = np.clip((np.hypot(X - 20, Z - 20) - 285) / 55, 0, 1)
w = np.maximum(w * w * (3 - 2 * w), np.clip(1 - edge / 25, 0, 1))
h = seoul(X, Z) * (1 - w) + ring(X, Z) * w
np.savez_compressed(OUT, height=np.rint(h * 100).astype('i2'), low=LOW, step=STEP)
print(h.shape, round(float(h.min()), 1), round(float(h.max()), 1), OUT.stat().st_size // 1024, 'KB')
