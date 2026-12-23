# blender/build/sets/<id>_{fill,key}_dn.exr + _env.exr → public/l/<id>.webp (light only: fill + the key's bounce, sRGB 8 bit, ÷ range),
# public/e/<id>.hdr, and the ranges in src/light.json.   uv run --with openexr --with numpy --with pillow python Tools/light.py [id…]
import json, os, sys, numpy as np, OpenEXR
from PIL import Image
B = 'blender/build/sets/'; ids = sys.argv[1:] or [r['id'] for r in json.load(open('src/rooms.json'))]
P = 'src/light.json'; R = json.load(open(P)) if os.path.exists(P) else {}
def exr(f):
    c = OpenEXR.File(f).channels(); k = 'RGB' if 'RGB' in c else 'RGBA' if 'RGBA' in c else None
    return np.asarray(c[k].pixels)[..., :3].astype(np.float32) if k else np.stack([np.asarray(c[x].pixels) for x in 'RGB'], -1).astype(np.float32)
def hdr(f, a):
    h, w, _ = a.shape; m = a.max(2); e = np.where(m > 1e-32, np.ceil(np.log2(np.maximum(m, 1e-32)) + 1e-6), 0); s = np.where(m > 1e-32, 256 / 2 ** e, 0)
    q = np.dstack([np.clip(a * s[..., None], 0, 255).astype(np.uint8), np.where(m > 1e-32, e + 128, 0).astype(np.uint8)])
    open(f, 'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n' + f'-Y {h} +X {w}\n'.encode() + q.tobytes())
for i in ids:
    if not os.path.exists(f'{B}{i}_key_dn.exr'): print(i, 'not baked'); continue
    a = np.maximum(exr(f'{B}{i}_fill_dn.exr') + exr(f'{B}{i}_key_dn.exr'), 0); l = a.max(2); r = float(min(np.percentile(l, 99.7), 2.5 * np.percentile(l, 98)))
    v = np.clip(a / r, 0, 1); v = np.where(v <= .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055); v = np.clip(v * 255 + np.random.default_rng(1).uniform(-.5, .5, v.shape) + .5, 0, 255).astype(np.uint8)
    Image.fromarray(v).save(f'public/l/{i}.webp', quality=90, method=6); R[i] = round(r, 4)
    e = np.minimum(exr(f'{B}{i}_env.exr'), 60); hdr(f'public/e/{i}.hdr', e); print(i, 'range', R[i], 'mean', a.mean().round(3), 'env', e.mean().round(3), os.path.getsize(f'public/l/{i}.webp') // 1024, 'kB')
json.dump(R, open(P, 'w'))
