"""office: the rug, the moon.  uv run --with pillow --with numpy --with scipy python blender/worlds/office_tex.py -> build/office/tex"""
import os, math, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O = f'{R}/blender/build/office/tex'; os.makedirs(O, exist_ok=True); rng = np.random.default_rng(8)
def noise(h, w, s): n = nd.gaussian_filter(rng.standard_normal((h, w)), s, mode='wrap'); return n / n.std()
# ---- a knotted rug, 1024 x 640: four mirrored quarters
W, H = 256, 160; RED, NAVY, CREAM, GOLD, TEAL, DARK = (122, 30, 26), (28, 38, 66), (205, 184, 146), (178, 122, 52), (52, 92, 92), (46, 18, 20); q = Image.new('RGB', (W, H), RED); d = ImageDraw.Draw(q); f = lambda *b: d.rectangle(b[:4], fill=b[4])
def dia(x, y, r, c, k=1.): d.polygon([(x - r, y), (x, y - r * k), (x + r, y), (x, y + r * k)], fill=c)
for i in range(14):
    for j in range(9): x, y = 44 + i * 17, 44 + j * 15; c = (NAVY, CREAM, GOLD)[(i * 2 + j) % 3]; dia(x + (j % 2) * 8, y, 5, c); dia(x + (j % 2) * 8, y, 2, DARK)
cx, cy = W, H
for r, c in ((118, DARK), (112, NAVY), (92, GOLD), (87, RED), (62, CREAM), (57, TEAL), (34, GOLD), (28, DARK), (16, CREAM)): dia(cx, cy, r, c, .78)
for a in range(5): dia(cx - 100 + a * 6, cy - 6 - a * 14, 7, (CREAM, GOLD)[a % 2]); dia(cx - 40 - a * 9, cy - 64 + a * 3, 4, CREAM)
for i, (w, c) in enumerate(((36, DARK), (33, CREAM), (31, NAVY), (10, GOLD), (8, DARK), (5, RED))): d.rectangle((0, 0, W, w), fill=c); d.rectangle((0, 0, w, H), fill=c)
for i in range(20): x = 22 + i * 14; dia(x, 20.5, 7, (RED, GOLD, CREAM)[i % 3]); dia(x, 20.5, 3, NAVY); dia(20.5, x, 7, (RED, GOLD, CREAM)[i % 3]); dia(20.5, x, 3, NAVY)
q = np.asarray(q, 'f4'); a = np.concatenate([q, q[:, ::-1]], 1); a = np.concatenate([a, a[::-1]], 0); a = np.kron(a, np.ones((4, 4, 1))); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype('f4'); jx, jy = noise(h, w, 6) * 1.3, noise(h, w, 6) * 1.3; a = np.dstack([nd.map_coordinates(a[..., k], [np.clip(y + jy, 0, h - 1), np.clip(x + jx, 0, w - 1)], order=1) for k in range(3)])
knot = .86 + .14 * np.sin(x * math.pi / 2) * np.sin(y * math.pi / 2); wear = np.clip(noise(h, w, 70) * .5 + noise(h, w, 9) * .35, -.2, 1.6) * .16; rowv = 1 + .05 * noise(h, 1, 3); a = a * knot[..., None] * rowv[..., None] * (1 + .06 * noise(h, w, 1.2))[..., None]; g = a.mean(-1, keepdims=True); a = a * (1 - wear[..., None]) + (g * .5 + 62) * wear[..., None]; Image.fromarray(np.clip(a, 0, 255).astype('u1')).save(f'{O}/rug_diff.png')
hgt = (knot + .1 * noise(h, w, 2)) * 1.6; gy, gx = np.gradient(hgt); n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=-1, keepdims=True); Image.fromarray(((n * .5 + .5) * 255).astype('u1')).save(f'{O}/rug_nor.png')
# ---- moon
S = 768; y, x = np.mgrid[-1:1:S * 1j, -1:1:S * 1j] * 1.06; r = np.hypot(x, y); z = np.sqrt(np.clip(1 - r * r, 0, 1)); m = np.clip(noise(S, S, 62) * .55 + noise(S, S, 26) * .4 + noise(S, S, 7) * .12 - x * .5 + .2, -1, 1.2); al = .86 - .30 * np.clip(m, 0, 1) ** .8 + .03 * noise(S, S, 2)
for _ in range(240):
    a, b = rng.uniform(0, 2 * math.pi), math.sqrt(rng.uniform(0, .96)); cx, cy = b * math.cos(a), b * math.sin(a); s = rng.pareto(2.2) * .010 + .008; s = min(s, .075); k = math.sqrt(max(.08, 1 - b * b)); dx, dy = (x - cx), (y - cy); u = (dx * math.cos(a) + dy * math.sin(a)) / k; v = -dx * math.sin(a) + dy * math.cos(a); e = np.hypot(u, v) / s; al += .10 * np.exp(-((e - 1) / .22) ** 2) - .07 * (e < .85) + (.05 * np.exp(-e / 5) if s > .04 else 0)
al = al * (.80 + .20 * z); aa = np.clip((1 - r) * S / 2.12 / 1.5, 0, 1); Image.fromarray((np.dstack([np.clip(al * c, 0, 1) for c in (1., .97, .90)] + [aa]) * 255).astype('u1'), 'RGBA').save(f'{O}/moon_diff.png')
c = Image.new('RGB', (1792, 640), (16, 22, 44)); c.paste(Image.open(f'{O}/rug_diff.png').resize((1024, 640)), (0, 0)); mm = Image.open(f'{O}/moon_diff.png').resize((640, 640)); c.paste(mm, (1100, 0), mm); c.save(f'{O}/_look.jpg')
