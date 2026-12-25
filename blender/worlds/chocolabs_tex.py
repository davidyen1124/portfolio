"""chocolabs: wet asphalt with puddles, awning cloth, train windows, road paint.  uv run --with pillow --with numpy --with scipy python blender/worlds/chocolabs_tex.py -> build/chocolabs/tex"""
import os, math, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O = f'{R}/blender/build/chocolabs/tex'; P = f'{R}/assets/ph/tex'; os.makedirs(O, exist_ok=True); rng = np.random.default_rng(12)
def noise(h, w, s):
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]; n = np.fft.irfft2(np.fft.rfft2(rng.standard_normal((h, w))) * np.exp(-2 * (math.pi * s) ** 2 * (fx ** 2 + fy ** 2)), (h, w)); return n / n.std()
def save(n, a): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(f'{O}/{n}.png')
fp = lambda t, k: next(f for f in (f'{P}/{t}/{r}/{k}.jpg' for r in ('1k', '2k')) if os.path.exists(f))
rd = lambda t, k, s=1024: np.asarray(Image.open(fp(t, k)).convert('RGB').resize((s, s)), 'f4') / 255
# ---- wet asphalt, 10 m: water in the hollows, damp everywhere
S = 2048; d, n, a = (np.tile(rd('asphalt_02', k), (2, 2, 1)) for k in ('diff', 'nor', 'arm')); h = noise(S, S, 95) * .75 + noise(S, S, 34) * .5 + noise(S, S, 9) * .16; pud = np.clip((h - .72) * 5, 0, 1); damp = np.clip((h + .5) * 1.1, 0, 1); d = d * (.62 - .22 * damp)[..., None] * np.array([.93, .98, 1.06]); d = d * (1 - pud * .62)[..., None]; rough = np.clip(a[..., 1] * .72 - .30 * damp, .16, 1) * (1 - pud) + .10 * pud; n = n * (1 - pud)[..., None] + np.array([.5, .5, 1.]) * pud[..., None]
crack = np.abs(noise(S, S, 60) + noise(S, S, 14) * .14); d *= (1 - .45 * np.exp(-(crack / .012) ** 2) * (1 - pud))[..., None]; save('wetlane_diff', d); save('wetlane_nor', n); save('wetlane_arm', np.dstack([np.ones((S, S)), nd.gaussian_filter(rough, 7, mode='wrap'), np.zeros((S, S))])); print('puddles', round(float(pud.mean()), 2))
# ---- wall tiles with rain marks: three colours of the same house
for name, src, tint in (('tile_cream', 'square_tiled_wall', (.80, .74, .60)), ('tile_green', 'long_white_tiles', (.50, .60, .52)), ('tile_brown', 'rectangular_facade_tiles', (1.0, .86, .78))):
    s = 1024; b = rd(src, 'diff'); L = b.mean(-1, keepdims=True); b = (b * .4 + L * .6) / L.mean() * .62 * np.array(tint); st = nd.gaussian_filter(rng.standard_normal((s, s)), (150, 5), mode='wrap'); st /= st.std(); g = noise(s, s, 60); b *= np.clip(1 - .20 * np.clip(st + .3 * g, 0, 2.2) - .05 * g, .35, 1.1)[..., None]; b += (np.clip(noise(s, s, 3) - 2.3, 0, 1) * .12)[..., None]; save(name + '_diff', b); Image.open(fp(src, 'nor')).resize((1024, 1024)).save(f'{O}/{name}_nor.png')
# ---- canvas
s = 512; w = rd('rough_linen', 'diff', 512).mean(-1); w = .82 + .5 * (w - w.mean()); x = np.arange(s) / s; dirt = np.clip(noise(s, s, 50) * .5 + noise(s, s, 8) * .25 + np.linspace(-.4, .9, s)[:, None], 0, 1.5) * .22
for name, c in (('canvas_a', None), ('canvas_b', (.10, .30, .24)), ('canvas_c', (.62, .34, .05))):
    k = np.where(((x * 7) % 1 < .5)[None, :, None], np.array([.72, .06, .045]), np.array([.82, .77, .66])) * np.ones((s, 1, 1)) if c is None else np.ones((s, s, 1)) * np.array(c); save(name + '_diff', k ** .9 * w[..., None] * (1 - dirt)[..., None])
# ---- what you see in through a train window (4 windows long)
W, H = 1024, 256; im = Image.new('RGB', (W * 2, H * 2), (228, 176, 112)); q = ImageDraw.Draw(im)
q.rectangle((0, 0, W * 2, 70), fill=(255, 232, 190)); q.rectangle((0, 70, W * 2, 110), fill=(150, 104, 62))
for i in range(16): x0 = i * 128 + 20; q.rounded_rectangle((x0, 250, x0 + 92, 520), 22, fill=(58, 74, 118) if i % 2 else (50, 64, 104)); q.rounded_rectangle((x0 + 6, 246, x0 + 86, 300), 14, fill=(214, 206, 190)); q.rectangle((x0 + 100, 110, x0 + 106, 512), fill=(170, 124, 80)) if i % 4 == 3 else None
for i in range(6): x0 = 60 + i * 340; q.rounded_rectangle((x0, 78, x0 + 120, 112), 6, fill=((90, 40, 34), (44, 58, 60), (120, 90, 40))[i % 3])
a = np.asarray(im.resize((W, H), Image.LANCZOS), 'f4') / 255; a = nd.gaussian_filter(a, (1.2, 1.2, 0)); save('trainroom_diff', a * (1 + .05 * noise(H, W, 40))[..., None])
L = [Image.open(f'{O}/{n}_diff.png').convert('RGB').resize((400, 400)) for n in ('wetlane', 'tile_cream', 'tile_green', 'tile_brown', 'canvas_a')] + [Image.open(f'{O}/trainroom_diff.png').resize((800, 200))]; c = Image.new('RGB', (2000, 600)); [c.paste(l, (i * 400, 0)) for i, l in enumerate(L[:5])]; c.paste(L[5], (0, 400)); c.save(f'{O}/_look.jpg')
