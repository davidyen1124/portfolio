"""typeface: printed sheets, the station clock's face, inked wood, dusty glass.  uv run --with pillow --with numpy --with scipy python blender/worlds/typeface_tex.py -> build/typeface/tex"""
import os, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O = f'{R}/blender/build/typeface/tex'; F = f'{R}/.cache/fonts'; P = f'{R}/assets/ph/tex'; os.makedirs(O, exist_ok=True); rng = np.random.default_rng(5)
def noise(h, w, s, a=0): n = nd.gaussian_filter(rng.standard_normal((h, w)), s, mode='wrap'); return n / n.std()
f = lambda n, s: ImageFont.truetype(f'{F}/{n}.ttf', s)
def ink(base, mask, col, wear=.35):
    """printing ink: thin in places, a dark edge where it was squeezed out"""
    m = np.asarray(mask, 'f4') / 255; h, w = m.shape; n = noise(h, w, 1.1) * .5 + noise(h, w, 9) * .6; a = np.clip(1.08 - wear * np.clip(n + .1, 0, 3) * .5, .35, 1) * m; e = np.clip(m - nd.gaussian_filter(m, 3), 0, 1); a = np.clip(a + e * .5, 0, 1); return base * (1 - a[..., None]) + base * np.array(col, 'f4') / 255 * a[..., None]
def text(m, xy, t, font, anchor='mm'): ImageDraw.Draw(m).text(xy, t, 255, font, anchor=anchor)
RED, BLK, BLU, YEL, GRN = (196, 38, 24), (30, 27, 28), (22, 62, 122), (232, 168, 28), (26, 92, 62); W, H = 512, 768
def sheet(i):
    n = noise(H, W, 30) * 3 + noise(H, W, .8) * 1.6; b = np.array([(238, 228, 204), (230, 218, 190), (240, 234, 216)][i % 3], 'f4') + n[..., None]; M = lambda: Image.new('L', (W, H)); L = []
    if i == 0: m = M(); text(m, (256, 270), 'g', f('serif', 760)); L = [(m, RED)]
    if i == 1: m = M(); text(m, (256, 340), '&', f('alfa-slab-one', 560)); k = M(); [ImageDraw.Draw(k).rectangle((50, 640 + 22 * j, 462, 646 + 22 * j), 255) for j in range(4)]; L = [(m, BLK), (k, RED)]
    if i == 2:
        m = M(); 
        for j, t in enumerate(('ABCD', 'EFGH', 'IJKL', 'MNOP', 'QRST', 'UVW', 'XYZ')): text(m, (256, 74 + 103 * j), t, f('alfa-slab-one', 118))
        L = [(m, BLK)]
    if i == 3: m, k = M(), M(); text(m, (256, 210), '123', f('bebas-neue', 370)); text(k, (256, 540), '456', f('bebas-neue', 370)); L = [(m, BLU), (k, RED)]
    if i == 4: m, k = M(), M(); text(m, (210, 340), 'A', f('limelight', 520)); text(k, (300, 470), 'a', f('alfa-slab-one', 520)); L = [(m, YEL), (k, BLU)]
    if i == 5:
        m, k = M(), M(); d, e = ImageDraw.Draw(m), ImageDraw.Draw(k)
        for y in range(6):
            for x in range(4):
                q = (x * 116 + 26, y * 118 + 32); c = (d, e)[(x + y) % 2]; s = 110; [lambda: c.pieslice((q[0], q[1], q[0] + 2 * s, q[1] + 2 * s), 180, 270, 255), lambda: c.ellipse((q[0] + 8, q[1] + 8, q[0] + s - 8, q[1] + s - 8), 255), lambda: c.polygon([(q[0], q[1] + s), (q[0] + s, q[1]), (q[0] + s, q[1] + s)], 255)][(x * 2 + y) % 3]()
        L = [(m, RED), (k, BLK)]
    if i == 6: m = M(); text(m, (256, 380), '?!', f('titan-one', 430)); L = [(m, GRN)]
    if i == 7: m, k = M(), M(); ImageDraw.Draw(m).rectangle((36, 36, 476, 732), 255); text(k, (256, 384), 'R', f('alfa-slab-one', 600)); m = Image.fromarray(np.where(np.asarray(k) > 0, 0, np.asarray(m)).astype('u1')); L = [(m, RED)]
    for m, c in L: b = ink(b, m, c)
    x = np.linspace(-1, 1, W)[None, :]; y = np.linspace(-1, 1, H)[:, None]; b *= (1 - .07 * np.maximum(np.abs(x) ** 8, np.abs(y) ** 10))[..., None]; return np.clip(b, 0, 255)
A = np.zeros((H * 2, W * 4, 3), 'f4')
for i in range(8): A[(i // 4) * H:(i // 4 + 1) * H, (i % 4) * W:(i % 4 + 1) * W] = sheet(i)
Image.fromarray(A.astype('u1')).save(f'{O}/prints_diff.png')
# ---- station clock
S = 1024; m = Image.new('RGB', (S * 2, S * 2), (236, 230, 214)); d = ImageDraw.Draw(m); c = S
for i in range(60):
    a = math.radians(6 * i); r0, r1, w = (740, 920, 46) if i % 5 == 0 else (850, 920, 15); u, v = math.sin(a), -math.cos(a); d.line((c + u * r0, c + v * r0, c + u * r1, c + v * r1), (24, 22, 22), w)
d.ellipse((c - 975, c - 975, c + 975, c + 975), outline=(24, 22, 22), width=14); m = np.asarray(m.resize((S, S), Image.LANCZOS), 'f4'); y, x = np.mgrid[-1:1:S * 1j, -1:1:S * 1j]; r = np.hypot(x, y); g = noise(S, S, 60) * .03 + np.clip(r - .7, 0, 1) ** 2 * 1.2 + np.clip(noise(S, S, 14) - 1.6, 0, 1) * .12 * (r > .5); Image.fromarray(np.clip(m * (1 - np.clip(g, 0, .5))[..., None] * np.array([1, .97, .88]), 0, 255).astype('u1')).save(f'{O}/dial_diff.png')
# ---- wood type: scanned boards under worn ink
for n, col, src in (('ink_black', (38, 34, 34), 'wood_table_worn'), ('ink_red', (176, 34, 22), 'wood_table_worn')):
    w = np.asarray(Image.open(f'{P}/{src}/1k/diff.jpg').convert('RGB'), 'f4'); s = w.shape[0]; l = w.mean(-1); w = (w * .6 + l[..., None] * .4) * 1.45 + 12; an = lambda sy, sx: (lambda n: n / n.std())(nd.gaussian_filter(rng.standard_normal((s, s)), (sy, sx), mode='wrap')); q = noise(s, s, 40) * .55 + an(1.2, 26) * .55 + an(.6, 7) * .5 + noise(s, s, 1.) * .3; a = np.clip((2.1 - q) * 1.5, .06, 1); a = nd.gaussian_filter(a, .7); a = a * (.93 + .07 * np.clip(noise(s, s, 3), -1, 1)); k = np.array(col, 'f4') * (.8 + .35 * (l / l.mean()))[..., None] + noise(s, s, 40)[..., None] * 4; Image.fromarray(np.clip(w * 1.1 * (1 - a[..., None]) + k * a[..., None], 0, 255).astype('u1')).save(f'{O}/{n}_diff.png'); print(n, round(float(a.mean()), 2))
    rr = np.clip(.72 - .34 * a + .05 * noise(s, s, 6), .2, 1); Image.fromarray((np.dstack([np.ones_like(rr), rr, np.zeros_like(rr)]) * 255).astype('u1')).save(f'{O}/{n}_arm.png'); Image.open(f'{P}/{src}/1k/nor.jpg').save(f'{O}/{n}_nor.png')
# ---- dusty panes, 6 x 10
w, h, nx, ny = 768, 1280, 6, 10; al = np.zeros((h, w)); col = np.zeros((h, w, 3)); r = random.Random(4); dirt = noise(h, w, 22) * .5 + noise(h, w, 4) * .25
for j in range(ny):
    for i in range(nx):
        s = 128; y, x = np.mgrid[0:s, 0:s] / (s - 1.); e = np.maximum(np.abs(x - .5), np.abs(y - .5)) * 2; q = r.random(); sl = (slice(j * s, j * s + s), slice(i * s, i * s + s)); a = .13 + .10 * r.random() + .45 * e ** 5 + .22 * np.clip(y - .55, 0, 1) + dirt[sl] * .06; c = np.array((.86, .80, .68)) * (.85 + .2 * r.random())
        if q < .035: a = np.where((np.hypot(x - .5, y - .45) < .3 + .12 * np.sin(np.arctan2(y - .45, x - .5) * 7 + 3 * r.random())), 0, a)
        elif q < .058: a = np.full((s, s), 1.); c = np.array((.30, .24, .17))
        elif q < .13: a = a + .3; c = np.array((.62, .72, .62))
        al[sl] = a; col[sl] = c
al = np.clip(al, 0, 1); Image.fromarray((np.dstack([np.clip(col, 0, 1), al]) * 255).astype('u1'), 'RGBA').save(f'{O}/glassdust_diff.png')
bg = np.array([170, 190, 210.]); Image.fromarray((np.hstack([A[:, :, :], np.asarray(Image.open(f'{O}/dial_diff.png').resize((1536, 1536)), 'f4')])).astype('u1')).resize((1792, 768)).save(f'{O}/_look1.jpg'); Image.fromarray(np.hstack([np.asarray(Image.open(f'{O}/ink_black_diff.png').convert('RGB').resize((768, 768))), np.asarray(Image.open(f'{O}/ink_red_diff.png').convert('RGB').resize((768, 768))), np.clip(col * al[..., None] * 255 + bg * (1 - al[..., None]), 0, 255).astype('u1')[:768]])).resize((1536, 512)).save(f'{O}/_look2.jpg')
# ---- the cut edge of a pile of paper
s = 512; l = (lambda n: n / n.std())(nd.gaussian_filter(rng.standard_normal((s, s)), (.7, 40), mode='wrap')) * 9 + (lambda n: n / n.std())(nd.gaussian_filter(rng.standard_normal((s, s)), (5, 90), mode='wrap')) * 7 + noise(s, s, 30) * 4; k = (rng.random(s) > .965)[:, None] * -28.; Image.fromarray(np.clip(np.array((214, 203, 176.))[None, None] + (l + k)[..., None] * np.array((1, 1.02, 1.1)), 0, 255).astype('u1')).save(f'{O}/paperedge_diff.png')
