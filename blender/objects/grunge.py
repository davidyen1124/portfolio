"""Tileable wear maps for the kit (2048 px = 2 u = 20 cm of real surface): uv run --no-project --with pillow --with numpy python -I blender/objects/grunge.py
-> blender/build/grunge/{scratch,smudge,dust,pits,brush}.png, all grey, 0 = nothing"""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
R = np.random.default_rng(7); N = 2048; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'build', 'grunge'); os.makedirs(D, exist_ok=True)
def save(a, n): Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(f'{D}/{n}.png')
def fbm(n, beta=2., ax=1., ay=1., seed=0):
    r = np.random.default_rng(seed); f = np.fft.fft2(r.normal(size=(n, n))); fx = np.fft.fftfreq(n)[None] * n * ax; fy = np.fft.fftfreq(n)[:, None] * n * ay
    k = np.sqrt(fx * fx + fy * fy); k[0, 0] = 1; o = np.real(np.fft.ifft2(f / k ** (beta / 2))); o -= o.mean(); return o / o.std()
def wraplines(im, pts, w, v):
    d = ImageDraw.Draw(im); n = im.width
    for ox in (-n, 0, n):
        for oy in (-n, 0, n):
            q = [(x + ox, y + oy) for x, y in pts]
            if max(p[0] for p in q) < 0 or min(p[0] for p in q) > n or max(p[1] for p in q) < 0 or min(p[1] for p in q) > n: continue
            d.line(q, fill=v, width=w)
# hairline scratches, few deep ones
S = 2; acc = np.zeros((N * S, N * S), 'float32')
for g in range(4):
    im = Image.new('L', (N * S, N * S), 0)
    for _ in range([900, 700, 260, 40][g]):
        x, y = R.uniform(0, N * S, 2); a = R.uniform(0, 6.283) if R.random() < .6 else R.normal(.5, .25); L = R.exponential([110, 200, 420, 700][g]) + 20; c = R.normal(0, .5) / L; p = []
        for t in np.linspace(0, L, 14): p.append((x, y)); x += np.cos(a) * L / 13; y += np.sin(a) * L / 13; a += c * L / 13
        wraplines(im, p, [1, 1, 2, 3][g], int(R.uniform(60, 255)))
    acc = np.maximum(acc, np.asarray(im, 'float32') / 255 * [.45, .65, .9, 1][g])
a = np.asarray(Image.fromarray((acc * 255).astype('uint8')).resize((N, N), Image.BOX), 'float32') / 255
brk = np.clip(fbm(N, 2.2, seed=1) * .5 + .7, 0, 1); save(a * brk * 1.5, 'scratch')
# smudges: wiping streaks + fingerprints
s = np.clip(fbm(N, 2.6, .35, 1.6, 2) * .22 + .3, 0, 1) * .55 + np.clip(fbm(N, 1.6, 1.2, .3, 3) * .15, 0, .4)
yy, xx = np.mgrid[0:N, 0:N].astype('float32')
for i in range(60):
    cx, cy = R.uniform(0, N, 2); r = R.uniform(60, 95); h = 170; ys = (np.arange(-h, h) + int(cy)) % N; xs = (np.arange(-h, h) + int(cx)) % N
    v, u = np.mgrid[-h:h, -h:h].astype('float32'); t = R.uniform(0, 6.28); u, v = u * np.cos(t) - v * np.sin(t), u * np.sin(t) + v * np.cos(t)
    q = np.sqrt((u / .72) ** 2 + (v + .25 * np.abs(u)) ** 2) + 9 * np.sin(u / 31 + i) + 7 * np.sin(v / 27 + 2 * i); ridge = .5 + .5 * np.sin(q * 6.283 / 7.5)
    m = np.clip(1.25 - np.sqrt((u / (.74 * r)) ** 2 + (v / r) ** 2), 0, 1) ** .6; m *= np.clip(fbm(2 * h, 2.2, seed=100 + i) * .35 + .75, 0, 1) * R.uniform(.35, 1)
    s[np.ix_(ys, xs)] = np.maximum(s[np.ix_(ys, xs)], m * (.25 + .75 * ridge) * .95)
save(s, 'smudge')
# dust specks + fibres
im = Image.new('L', (N * 2, N * 2), 0); d = ImageDraw.Draw(im)
for _ in range(5200):
    x, y = R.uniform(0, N * 2, 2); r = min(R.exponential(1.1) + .6, 6); d.ellipse((x - r, y - r * R.uniform(.6, 1), x + r, y + r), fill=int(R.uniform(90, 255)))
for _ in range(70):
    x, y = R.uniform(0, N * 2, 2); a = R.uniform(0, 6.28); p = []
    for t in range(24): p.append((x, y)); a += R.normal(0, .28); x += 7 * np.cos(a); y += 7 * np.sin(a)
    wraplines(im, p, 2, int(R.uniform(90, 200)))
save(np.asarray(im.resize((N, N), Image.BOX), 'float32') / 255, 'dust')
# pits: small casting holes, soft
im = Image.new('L', (N * 2, N * 2), 0); d = ImageDraw.Draw(im)
for _ in range(2600):
    x, y = R.uniform(0, N * 2, 2); r = min(R.exponential(2.4) + 1.5, 16); d.ellipse((x - r, y - r, x + r, y + r), fill=int(R.uniform(120, 255)))
save(np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)).resize((N, N), Image.BOX), 'float32') / 255, 'pits')
# brushed metal, along x
b = fbm(N, .55, 14., .5, 9); save(b * .16 + .5, 'brush')
