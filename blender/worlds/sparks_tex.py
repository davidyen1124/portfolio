"""Surfaces of the snow slope.  blender/w.sh sparks tex"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'lib'))
from tex import *
G = np.array((.62, -.62, .42)); W = (.62, .4, .6)
def fbm(n, c, seed, o=5, g=.5): a = sum(blobs(n, min(n // 4, c * 2 ** i), seed + i) * g ** i for i in range(o)); return (a - a.min()) / (a.max() - a.min())
def snow(name, n, h, k, blue=.10, sparkle=0, tone=1.):
    """a height picture (seamless) in low sun: white where it faces the sun, blue where it doesn't"""
    gy, gx = np.gradient(np.pad(h, 4, mode='wrap')); gx, gy = gx[4:-4, 4:-4] * k, gy[4:-4, 4:-4] * k; N = np.stack([-gx, gy, np.ones_like(gx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); L = G / np.linalg.norm(G); s = np.clip((N @ L) / L[2], 0, 2.2); s = .52 + .48 * s; s = np.clip(s, .3, 1.22)[..., None]; c = np.array([.76, .79, .84]) * tone * np.where(s < 1, s ** np.array([1.12, 1., .82]), 1 + (s - 1) * .62)
    if sparkle: r = np.random.default_rng(9); m = nd.gaussian_filter((r.random((n, n)) > 1 - sparkle).astype('f4'), .55) * 2.4; c = c + np.clip(m, 0, .5)[..., None]
    save(enc(c), f'{O}/{name}_diff.jpg'); v = np.stack([-gx * .8, -gy * .8, np.ones_like(gx)], -1); v[..., 1] *= -1; v /= np.linalg.norm(v, axis=-1, keepdims=True); save(np.asarray(Image.fromarray(((v * .5 + .5) * 255).astype('u1')).resize((512, 512), Image.LANCZOS)) / 255., f'{O}/{name}_nor.jpg'); print('SNOW', name, c.mean((0, 1)).round(3))
n = 1024; g = src('snow_02', 'disp', n); g = (g.mean(-1) if g is not None else src('snow_02', 'diff', n).mean(-1)); g = (g - g.min()) / np.ptp(g); grain = fbm(n, 128, 4, 2)
snow('snow', n, g * 26 + fbm(n, 5, 1, 7, .55) * 40 + grain * 1.2, .58, sparkle=.0012)
def rip(): y, x = np.mgrid[:n, :n] / n; w = fbm(n, 4, 7, 4); a = np.sin(TAU_ * (x * 9 + .9 * np.sin(TAU_ * y) + 2.6 * w)); s = np.where(a > 0, a, a * .4) * (.35 + .65 * fbm(n, 6, 17, 3)); return s
TAU_ = 2 * np.pi; snow('snow_wind', n, rip() * 5.5 + fbm(n, 6, 3, 7, .55) * 26 + grain * 1.6, .62, sparkle=.0015)
def ski():
    """a slope that has been used: two pairs of tracks along x, scraped snow, footprints would be too much"""
    h = fbm(n, 6, 5, 7, .55) * 24 + grain * 1.5; y = (np.arange(n) + .5)[:, None]; x = np.arange(n)[None] / n
    for c, a, f, w in ((250, 14, 1, 13), (306, 13, 1, 13), (610, 26, 1, 15), (682, 24, 1, 15), (850, 9, 2, 11)): d = np.abs(y - c - a * np.sin(TAU_ * x * f + c)); h = h - 7 * np.clip(1 - (d / w) ** 4, 0, 1) + 4 * np.exp(-((d - w * 1.35) / 5) ** 2) * (.5 + fbm(n, 40, 8, 2))
    return h
snow('snow_track', n, ski(), .56, sparkle=.0012)
def ice():
    a, b = fbm(n, 5, 31, 6, .55), fbm(n, 4, 37, 5, .55); r = np.clip(1 - np.abs(a - .5) / .012, 0, 1) + .6 * np.clip(1 - np.abs(b - .5) / .008, 0, 1); w = np.clip((fbm(n, 6, 41, 5) - .55) / .12, 0, 1); c = np.array([.20, .36, .44]) * (.7 + .6 * fbm(n, 8, 44, 5))[..., None]; c = c + np.clip(r, 0, 1)[..., None] * .28; c = c * (1 - w[..., None] * .8) + np.array([.74, .80, .86]) * w[..., None] * .8; save(enc(c), f'{O}/ice_diff.jpg')
ice()
run([S('rock', 'rock_face_03', tint=(122, 118, 116), keep=1.15, light=W, bump=1.3, maps=''), S('bark', 'knotted_pine_bark' if os.path.exists(f'{P}/knotted_pine_bark') else 'bark_willow_02', 512, tint=(104, 84, 68), keep=1.2, light=W), S('wood', 'weathered_planks', 512, tint=(134, 116, 98), keep=1.2, light=W), S('lacquer', 'lacquered_cherry_wood', 512, tint=(96, 40, 26), keep=1.3), S('lightwood', 'fine_grained_wood', 512, tint=(196, 154, 104), keep=1.1), S('leather', 'brown_leather', 512, tint=(34, 34, 36), keep=1.3, maps='n'), S('bronze', 'rusty_metal_04', 512, tint=(176, 138, 76), keep=.6), S('cloth', 'rough_linen', 256, tint=(236, 234, 228), keep=.5)])
import glob
for a, out in (('namaqualand_boulder_03', 'bould3'), ('namaqualand_boulder_04', 'bould4'), ('boulder_01', 'bould1'), ('namaqualand_boulder_02', 'bould2')):
    p = glob.glob(f'{R}/assets/ph/{a}/textures/*diff*')[0]; d = lin(np.asarray(Image.open(p).convert('RGB').resize((1024, 1024), Image.LANCZOS)) / 255.); q = d.mean(-1, keepdims=True); save(enc(lin(np.array([126, 122, 122]) / 255.) * np.maximum(0, 1 + (q / q.mean() - 1) * 1.1)), f'{O}/{out}_diff.jpg')
import runpy; runpy.run_path(f'{R}/blender/worlds/sparks_peaks.py'); print('done')
