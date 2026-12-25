"""After the bake.  fill: empty texels take their nearest baked neighbour (before the denoiser).  lm: light files + ranges -> out/<id>_<atlas>.webp, _key.webp, lm.json
uv run … python blender/lib/post.py <id> fill|lm"""
import os, sys, json, numpy as np, OpenEXR
from PIL import Image
from scipy import ndimage as nd
W, step = sys.argv[1:3]; B = f"{os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))}/blender/build/{W}"; K = f'{B}/bake'; rng = np.random.default_rng(1)
def rd(p):
    ch = OpenEXR.File(p).channels(); k = [c for c in ch if c in ('RGB', 'RGBA')]; return np.nan_to_num((ch[k[0]].pixels[..., :3] if k else np.stack([ch[c].pixels for c in 'RGB'], -1)).astype('f4')).clip(0)
def wr(p, a): OpenEXR.File({'compression': OpenEXR.ZIP_COMPRESSION, 'type': OpenEXR.scanlineimage}, {'RGB': np.ascontiguousarray(a.astype('f4'))}).write(p)
L = np.array([.2126, .7152, .0722])
if step == 'fill':
    for a in ('strip', 'kit'):
        if not os.path.exists(f'{K}/{a}_all.exr'): continue
        m = np.load(f'{K}/{a}_mask.npy'); i = nd.distance_transform_edt(~m, return_distances=False, return_indices=True)
        for n in ('all', 'key'):
            if os.path.exists(f'{K}/{a}_{n}.exr'): x = rd(f'{K}/{a}_{n}.exr'); wr(f'{K}/{a}_{n}_f.exr', x[i[0], i[1]])
        print('filled', a, round(float((~m).mean()), 3))
else:
    J = json.load(open(f'{B}/lm.json')); J['range'] = {}; os.makedirs(f'{B}/out', exist_ok=True)
    for a in ('strip', 'kit'):
        p = f'{K}/{a}_all_f_dn.exr'
        if not os.path.exists(p): continue
        x = rd(p); m = np.load(f'{K}/{a}_mask.npy'); l = x.max(-1); q = l[m]; r = float(max(1., min(np.percentile(q, 99.7), 2.5 * np.percentile(q, 97)))); w = J['white'][a]; n = x.shape[0]; h = max(4, int(w['half'] * n)); cx, cy = int(w['uv'][0] * n), int((1 - w['uv'][1]) * n)
        y = x / np.maximum(r, l)[..., None]; y[cy - h:cy + h + 1, cx - h:cx + h + 1] = 1 / r; s = np.where(y <= .0031308, y * 12.92, 1.055 * np.maximum(y, 1e-9) ** (1 / 2.4) - .055) * 255 + (rng.random(l.shape) - .5)[..., None] * (y > .002)
        o = f'{B}/out/{W}_{a}.webp'; Image.fromarray(np.clip(s + .5, 0, 255).astype('u1')).save(o, quality=86, method=6, use_sharp_yuv=True); kp = f'{K}/{a}_key_f_dn.exr'
        k = np.clip((rd(kp) @ L) / np.maximum(x @ L, 1e-4), 0, 1) if os.path.exists(kp) else np.zeros(l.shape); k[cy - h:cy + h + 1, cx - h:cx + h + 1] = 0; k = np.asarray(Image.fromarray(k.astype('f4')).resize((n // 2, n // 2), Image.BOX)); Image.fromarray((np.clip(k, 0, 1) * 255 + .5).astype('u1')).save(f'{B}/out/{W}_{a}_key.webp', quality=78, method=6)
        J['range'][a] = round(r, 4); print(a, x.shape, 'range', round(r, 3), 'median', round(float(np.median(q)), 3), 'clipped', round(float((q > r).mean()), 4), 'key share', round(float(k.mean()), 3), os.path.getsize(o) >> 10, 'KB')
    json.dump(J, open(f'{B}/lm.json', 'w'))
