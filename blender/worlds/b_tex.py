"""our own tiling pictures out of Poly Haven ones → build/b/tex.   uv run --with pillow --with numpy --with scipy python blender/worlds/b_tex.py [name…]"""
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); P = f'{R}/assets/ph/tex'; O = f'{R}/blender/build/b/tex'; os.makedirs(O, exist_ok=True); W = sys.argv[1:]
def rd(t, k, n=1024): return np.asarray(Image.open(f'{P}/{t}/1k/{k}.jpg').convert('RGB').resize((n, n), 3), 'f4') / 255
def sv(n, k, a): Image.fromarray((a.clip(0, 1) * 255 + .5).astype('u1')).save(f'{O}/{n}_{k}.jpg', quality=93, subsampling=0)
def noise(n, lo, hi, seed, p=1.):
    """tiling noise, 0-1 by rank: features between n/hi and n/lo pixels"""
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((n, n))); k = np.hypot(*np.meshgrid(np.fft.fftfreq(n) * n, np.fft.fftfreq(n) * n)); k[0, 0] = 1; w = (k >= lo) * k ** -(1 + p) * np.exp(-(k / hi) ** 2); a = np.fft.ifft2(f * w).real; return a.ravel().argsort().argsort().reshape(n, n) / (n * n)
def ss(a, x, y): t = ((a - x) / (y - x)).clip(0, 1); return t * t * (3 - 2 * t)
def nrm(h, s): gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s; n = np.stack([-gx, gy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def mixn(a, b): x = a * 2 - 1; c = np.stack([x[..., 0] + b[..., 0], x[..., 1] + b[..., 1], x[..., 2] * b[..., 2]], -1); return c / np.linalg.norm(c, axis=-1, keepdims=True) * .5 + .5
def wetfelt():       # 6 m: mineral felt in 1 m rolls, tarred laps, puddles
    n = 1024; d = rd('tarred_gravel', 'diff'); nn = rd('tarred_gravel', 'nor'); g = d.mean(-1, keepdims=True); y = np.arange(n)[:, None] / n * 6 + (noise(n, 1, 9, 3) - .5) * .05; f = y % 1.; roll = np.floor(y % 6).astype(int)
    tone = np.array([.92, 1.06, .97, 1.1, .9, 1.02])[roll]; col = (g * .8 + d * .2) * np.array([.92, .98, 1.08]) * tone[..., None] * (.75 + .5 * noise(n, 2, 40, 5)[..., None])
    lap = ss(np.abs(f - .5), .5 - .012 - .02 * noise(n, 4, 60, 9), .5 - .006); smear = ss(noise(n, 3, 60, 11), .62, .8) * ss(np.abs(f - .5), .40, .47); tar = np.maximum(lap, smear); pat = np.zeros((n, n)); 
    for x0, y0, w, h in ((120, 260, 190, 150), (640, 700, 130, 210), (800, 90, 160, 120)): pat[y0:y0 + h, x0:x0 + w] = 1
    pe = np.abs(nd.gaussian_filter(pat, 2, mode='wrap') - .5) < .3; col = col * (1 - .55 * tar[..., None]) * (1 - .22 * pat[..., None]) * (1 - .4 * pe[..., None])
    pud = noise(n, 1.5, 34, 21, 1.4) * .85 + .15 * noise(n, 8, 90, 22); wet = ss(pud, .52, .60); deep = ss(pud, .60, .66); col = col * (1 - .38 * wet[..., None]) * (1 - .25 * deep[..., None])
    grit = noise(n, 60, 500, 33, .2); col = col * (.93 + .14 * grit[..., None]); h = tar * .35 + pat * .3 + nd.gaussian_filter(f, 1) * .0; nm = mixn(nn, nrm(h, 1.2)); flat = np.array([.5, .5, 1.]); nm = nm * (1 - deep[..., None]) + flat * deep[..., None]
    ro = .86 - .1 * tar - .42 * wet; ro = ro * (1 - deep) + .045 * deep; sv('wetfelt', 'diff', col * .8); sv('wetfelt', 'nor', nm); sv('wetfelt', 'arm', np.stack([np.ones_like(ro), ro, np.zeros_like(ro)], -1))
def wetroad():       # 8 m of wet asphalt
    n = 1024; d = rd('asphalt_02', 'diff'); nn = rd('asphalt_02', 'nor'); pud = noise(n, 1.5, 24, 5, 1.3); w = ss(pud, .35, .55); dp = ss(pud, .62, .7); col = d * .55 * (1 - .4 * w[..., None]); ro = (.55 - .3 * w) * (1 - dp) + .05 * dp; nm = nn * (1 - dp[..., None]) + np.array([.5, .5, 1]) * dp[..., None]; sv('wetroad', 'diff', col); sv('wetroad', 'nor', nm); sv('wetroad', 'arm', np.stack([np.ones_like(ro), ro, ro * 0], -1))
def neutral(name, src, k=.78, sat=1., g=1., ro=None):       # a real painted plate without its colour: the material's tint gives it back
    d = rd(src, 'diff') ** 2.2; m = np.median(d.reshape(-1, 3), 0); c = (d / m) ** g; l = c.mean(-1, keepdims=True); c = l + (c - l) * sat; sv(name, 'diff', (c * k).clip(0, 1) ** (1 / 2.2)); sv(name, 'nor', rd(src, 'nor')); a = rd(src, 'arm').copy(); a[..., 2] = 0
    if ro: a[..., 1] = a[..., 1] * ro[0] + ro[1]
    sv(name, 'arm', a)
def scuffed(): neutral('scuffed', 'green_metal_rust', .62, .8)
def rusted(): neutral('rusted', 'blue_metal_plate', .6, .5)
def smudge():        # glossy plastic: nearly even colour, fingerprints and fine scratches only in the shine
    n = 1024; b = noise(n, 1, 20, 51); r = np.random.default_rng(5); s = np.zeros((n, n))
    for i in range(420):
        x, y, a, l = r.integers(0, n), r.integers(0, n), r.random() * 6.28, r.integers(20, 160); t = np.arange(l); s[(y + t * np.sin(a)).astype(int) % n, (x + t * np.cos(a)).astype(int) % n] = r.random() * .8 + .2
    s = nd.gaussian_filter(s, .6, mode='wrap') * 1.6; sm = ss(noise(n, 5, 70, 52), .6, .8); col = np.ones((n, n, 3)) * (.93 + .05 * b[..., None]) * (1 + .05 * s[..., None]) * (1 - .015 * sm[..., None]); ro = .10 + .10 * sm + .28 * s + .05 * b; sv('smudge', 'diff', col); sv('smudge', 'nor', nrm(s * .3 + b * .4, .8) * .5 + .5); sv('smudge', 'arm', np.stack([np.ones_like(ro), ro, ro * 0], -1))
for f in (wetfelt, wetroad, scuffed, rusted, smudge):
    if not W or f.__name__ in W: f(); print(f.__name__, flush=True)
