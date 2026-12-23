"""quick flat-shaded look at the simulated box, no Blender"""
import numpy as np, os
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__));  C = np.array([[200, 160, 110], [200, 160, 110], [185, 145, 100], [185, 145, 100], [150, 120, 80], [215, 178, 130], [215, 178, 130]]); W = Image.new('RGB', (1800, 940), '#8a8a90'); D = ImageDraw.Draw(W)
for k, (vr, key, az, el) in enumerate([(v, 'crush', a, 14) for v in range(4) for a in (-28, 25)]):
    d = np.load(H + f'/../build/tmp/bundle{vr}.npz'); F = d['F']; fid = d['fid']; X = d[key]; a, e = np.radians(az), np.radians(el); x = X[:, 0] * np.cos(a) - X[:, 1] * -np.sin(a) * -1; x = X[:, 0] * np.cos(a) + X[:, 1] * np.sin(a); y = -X[:, 0] * np.sin(a) + X[:, 1] * np.cos(a); u = x; dep = y * np.cos(e) - X[:, 2] * np.sin(e); v = X[:, 2] * np.cos(e) + y * np.sin(e); Q = np.c_[230 + (k % 4) * 450 + u * 130, 410 + k // 4 * 470 - v * 130]
    n = np.cross(X[F[:, 2]] - X[F[:, 0]], X[F[:, 3]] - X[F[:, 1]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; L = np.array((-.55, -.55, .63)); view = np.array((np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e))); s = np.where(n @ view < 0, -1, 1); sh = .3 + .75 * np.clip((n * s[:, None]) @ L, 0, 1)
    for i in np.argsort(-dep[F].mean(1)): D.polygon([tuple(Q[j]) for j in F[i]], fill=tuple(int(min(255, c * sh[i])) for c in C[fid[i]]))
W.save(H + '/../build/tmp/bundle.png')
