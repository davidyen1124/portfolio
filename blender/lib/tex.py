"""Surfaces from the Poly Haven sets (assets/ph/tex) -> build/<world>/tex/<name>_{diff,nor,arm}.jpg.  Used by worlds/<id>_tex.py: from tex import *"""
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); P = f'{R}/assets/ph/tex'; O = f"{R}/blender/build/{os.environ['WORLD']}/tex"; os.makedirs(O, exist_ok=True)
def lin(a): a = np.asarray(a, 'f4'); return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def enc(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055)
def save(a, p): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(p, quality=94)
def src(s, k, n=None, res='2k'):
    p = f'{P}/{s}/{res}/{k}.jpg'; p = p if os.path.exists(p) else f'{P}/{s}/1k/{k}.jpg'
    if not os.path.exists(p): return None
    i = Image.open(p).convert('RGB'); return np.asarray(i.resize((n, n), Image.LANCZOS) if n else i) / 255.
def blobs(n, cells, seed=1):
    """seamless soft noise 0…1"""
    r = np.random.default_rng(seed); a = r.random((cells, cells)); c = (np.arange(n) + .5) / n * cells - .5; b = nd.map_coordinates(a, np.meshgrid(c, c, indexing='ij'), order=3, mode='grid-wrap'); return np.clip((b - b.min()) / (b.max() - b.min()), 0, 1)
def relief(d, nor, l, k=1., lo=.35, hi=1.5):
    """draws the small shadows of the light l = (right, up on the picture, out of the surface) into the colour, from the normal map"""
    v = nor * 2 - 1; v[..., :2] *= k; v /= np.linalg.norm(v, axis=-1, keepdims=True); l = np.array(l, float); l /= np.linalg.norm(l); return d * np.clip(.35 + .65 * np.maximum(v @ l, 0) / l[2], lo, hi)[..., None]
def surf(name, s, n=1024, tint=None, keep=1., gain=1., maps='', sat=1., light=None, bump=1., stain=0., cells=5, crop=None, f=None):
    """tint: mean colour (sRGB 0-255) the surface gets; keep: how much of its contrast stays; maps: 'n' normal, 'a' roughness; light: see relief; stain: soft large blotches; f(linear) last touch"""
    d = lin(src(s, 'diff')); nr = src(s, 'nor') if light is not None or 'n' in maps else None
    if crop: q = d.shape[0]; a, b, c, e = [int(v * q) for v in crop]; d = d[b:e, a:c]; nr = nr[b:e, a:c] if nr is not None else None
    g = d.mean(-1, keepdims=True)
    if tint is not None: t = lin(np.array(tint) / 255.); d = t * np.maximum(0, 1 + (g / g.mean() - 1) * keep)
    else: d = (g + (d - g) * sat) * gain
    if light is not None and nr is not None: d = relief(d, nr, light, bump)
    if stain: d = d * (1 + stain * (blobs(d.shape[0], cells, len(name))[: d.shape[0], : d.shape[1], None] * 2 - 1))
    if f: d = f(d)
    im = np.stack([np.asarray(Image.fromarray(d[..., i].astype('f4')).resize((n, n), Image.BOX if d.shape[0] >= n * 2 else Image.LANCZOS)) for i in range(3)], -1); save(enc(im), f'{O}/{name}_diff.jpg')
    for k, m in (('n', 'nor'), ('a', 'arm')):
        if k in maps:
            x = src(s, m)
            if x is not None: save(np.asarray(Image.fromarray((x * 255).astype('u1')).resize((min(n, 1024),) * 2, Image.LANCZOS)) / 255., f'{O}/{name}_{m}.jpg')
    return name, [round(float(v), 3) for v in im.mean((0, 1))]
def run(jobs):
    with ThreadPoolExecutor(8) as ex:
        for r in ex.map(lambda j: surf(*j[0], **j[1]), jobs): print('TEX', *r, flush=True)
def S(*a, **k): return (a, k)
