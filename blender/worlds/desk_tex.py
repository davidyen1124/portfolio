"""desk: key legends, a notebook page.  uv run --with pillow --with numpy --with scipy python blender/worlds/desk_tex.py -> build/desk/tex"""
import os, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O = f'{R}/blender/build/desk/tex'; F = f'{R}/.cache/fonts'; os.makedirs(O, exist_ok=True); rng = np.random.default_rng(4); f = lambda s: ImageFont.truetype(f'{F}/poppins.ttf', s)
C = 128; K = list('QWERTYUIOPASDFGHJKLZXCVBNM1234567890-=[];\'\\,./`') + ['esc', 'tab', 'caps', 'shift', 'fn', 'ctrl', 'alt', 'return', 'delete', '']
a = Image.new('RGB', (C * 8, C * 8), (24, 25, 28)); d = ImageDraw.Draw(a)
for i, k in enumerate(K): d.text(((i % 8 + .5) * C, (i // 8 + .5) * C), k, (226, 228, 232), f(58 if len(k) < 2 else 26), anchor='mm')
m = np.asarray(a, 'f4'); g = nd.gaussian_filter(rng.standard_normal(m.shape[:2]), 7); g /= g.std(); y, x = np.mgrid[0:C * 8, 0:C * 8]; q = np.hypot((x % C) / C - .5, (y % C) / C - .5); m = m + (np.clip(g, 0, 3) * 2.2 * (1 - q * 1.4))[..., None]; Image.fromarray(np.clip(m, 0, 255).astype('u1')).save(f'{O}/keys_diff.png')
W, H = 768, 1024; p = Image.new('RGB', (W, H), (240, 234, 216)); d = ImageDraw.Draw(p); [d.line((0, 90 + i * 38, W, 90 + i * 38), (150, 176, 204), 2) for i in range(25)]; d.line((96, 0, 96, H), (214, 120, 116), 2); r = random.Random(6)
for i in range(3, 22):          # a line of quick handwriting that says nothing
    x, y = 112, 90 + i * 38 - 6; end = r.uniform(.45, .97) * W if i not in (8, 15) else 0; pts = []; t = r.random() * 9
    while x < end: x += 3.1; t += .72 + .3 * math.sin(x * .05 + i); u = 6 + 5 * math.sin(x * .11 + i * 2) ** 2; pts.append((x, y - 7 - u * math.sin(t) - (9 if r.random() < .03 else 0))); 
    [d.line(pts[j:j + r.randint(12, 30)], (34, 44, 98), 3, joint='curve') for j in range(0, len(pts), 26)]
for cx, cy, s in ((600, 700, 1.),): [d.line([(cx + s * (60 + 9 * j) * math.cos(q), cy + s * (44 + 7 * j) * math.sin(q)) for q in np.linspace(0, 6.2, 40)], (196, 60, 48), 4) for j in range(2)]
b = np.asarray(p, 'f4'); n = nd.gaussian_filter(rng.standard_normal((H, W)), 40); n /= n.std(); b = b + n[..., None] * 3 + rng.standard_normal((H, W))[..., None] * 1.5; b *= (1 - .12 * np.exp(-np.arange(W) / 26.))[None, :, None]; Image.fromarray(np.clip(b, 0, 255).astype('u1')).save(f'{O}/page_diff.png')
s = Image.new('RGB', (1024 + 768, 1024)); s.paste(Image.open(f'{O}/keys_diff.png'), (0, 0)); s.paste(Image.open(f'{O}/page_diff.png'), (1024, 0)); s.save(f'{O}/_look.jpg')
# the cut edge of a book: hundreds of sheets, v = up
n = rng.standard_normal((512, 512)); n = nd.gaussian_filter(n, (.7, 60)); n /= n.std(); g = nd.gaussian_filter(rng.standard_normal((512, 512)), (3, 90)); g /= g.std(); e = np.array([214, 200, 168], 'f4') + (n * 15 + g * 9)[..., None] * np.array([1, 1, .95]); Image.fromarray(np.clip(e, 0, 255).astype('u1')).save(f'{O}/edge_diff.png')
