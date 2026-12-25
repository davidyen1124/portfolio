"""Surfaces of the midnight forest, and its sky (moon, thin clouds, wooded ridges) painted here.  blender/w.sh dcard tex"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'lib'))
from tex import *
W = (.35, .5, .6); G = (.4, .55, .6)
def fbm(n, c, seed, o=5, g=.5): a = sum(blobs(n, min(n // 4, c * 2 ** i), seed + i) * g ** i for i in range(o)); return (a - a.min()) / (a.max() - a.min())
def mossy(amount, col=(80, 98, 58), seed=3, grain=None):
    """moss grows into the surface: patches with a soft fringe, more where the relief is low"""
    def f(d):
        n = 1024; d = np.stack([np.asarray(Image.fromarray(d[..., i].astype('f4')).resize((n, n), Image.BOX)) for i in range(3)], -1); m = fbm(n, 5, seed, 6, .62); l = d.mean(-1) / d.mean(); k = np.clip((m + .10 * (1 - l) - (1 - amount) + .05) / .24, 0, 1)[..., None]; t = lin(src(grain or 'forrest_ground_01', 'diff', n)); t = t.mean(-1, keepdims=True) / t.mean(); g = lin(np.array(col) / 255.) * (.45 + .55 * t ** 1.4) * (.75 + .5 * fbm(n, 9, seed + 9, 3)[..., None]); sh = 1 - .45 * np.clip(nd.gaussian_filter(k[..., 0], 6, mode='wrap') - k[..., 0], 0, 1)[..., None]; return d * sh * (1 - k) + g * k
    return f
run([S('bark', 'japanese_cedar_bark', tint=(143, 118, 98), keep=1.2, light=W, bump=1.4, f=mossy(.42)), S('bark2', 'bark_willow_02', tint=(134, 117, 101), keep=1.25, light=W, bump=1.3, f=mossy(.5, seed=8)), S('rock', 'rock_face_03', tint=(132, 137, 142), keep=1.35, sat=.3, light=W, bump=1.7, f=mossy(.40, seed=5), maps='n'),
    S('moss', 'forrest_ground_01', tint=(88, 110, 64), keep=1.5, light=G, bump=1.8, stain=.25), S('soil', 'rocky_trail', 512, tint=(86, 70, 56), keep=1.2, light=G, bump=1.4), S('planks', 'raw_plank_wall', 512, tint=(152, 128, 102), keep=1.3, light=W, f=mossy(.2, seed=11)), S('timber', 'weathered_brown_planks', 512, tint=(134, 108, 86), keep=1.2, light=W, f=mossy(.18, seed=12)), S('rope', 'rough_linen', 256, tint=(168, 138, 98), keep=1.4),
    S('bronze', 'rusty_metal_04', 512, tint=(150, 136, 94), keep=.7), S('shroom', 'worn_rock_natural_01', 256, tint=(206, 150, 98), keep=.6)])
# the scanned cliff, wet and mossy
p = f'{R}/assets/ph/namaqualand_cliff_02/textures'; q = next(os.path.join(p, f) for f in os.listdir(p) if 'diff' in f.lower()); d = lin(np.asarray(Image.open(q).convert('RGB').resize((1024, 1024), Image.LANCZOS)) / 255.); g = d.mean(-1, keepdims=True); d = lin(np.array([134, 139, 145]) / 255.) * np.maximum(0, 1 + (g / g.mean() - 1) * 1.15); save(enc(mossy(.4, seed=21)(d)), f'{O}/cliffscan_diff.jpg')
def fall():
    """falling water: long bright threads on dark"""
    n = 512; r = np.random.default_rng(4); a = nd.gaussian_filter(r.random((n, n)), (60, 1.6), mode='wrap'); b = nd.gaussian_filter(r.random((n, n)), (22, .8), mode='wrap'); a = (a - a.min()) / np.ptp(a); b = (b - b.min()) / np.ptp(b); v = np.clip(a * .7 + b * .6 - .25, 0, 1) ** 1.5; v = np.clip(v * 1.35, 0, 1); save(enc(np.array([.40, .53, .62]) * (1 - v[..., None]) + np.array([.93, .97, .99]) * v[..., None]), f'{O}/fall_diff.jpg')
fall()
def sky(w=3072, h=1550, rng=1.6):
    T = np.tan(np.radians(50)); u = (np.arange(w) + .5) / w * 2 - 1; v = (1 - (np.arange(h) + .5) / h * 2) * h / w; X, Y = np.meshgrid(u * T, v * T); el = np.degrees(np.arctan(Y / np.sqrt(1 + X ** 2))); D = np.stack([X, Y, -np.ones_like(X)], -1); D /= np.linalg.norm(D, axis=-1, keepdims=True); az, e = np.radians(-9.5), np.radians(9.8); M = np.array([np.sin(az) * np.cos(e), np.sin(e), -np.cos(az) * np.cos(e)]); ang = np.degrees(np.arccos(np.clip(D @ M, -1, 1))); r = np.random.default_rng(2)
    t = np.clip(el / 40, 0, 1)[..., None]; c = np.array([.068, .128, .205]) * (1 - t) ** 1.6 + np.array([.016, .036, .082]) * (1 - (1 - t) ** 1.6)
    st = np.zeros((h, w)); k = 1500; yy, xx = r.integers(0, h, k), r.integers(0, w, k); st[yy, xx] = r.power(.35, k) * 1.4; st = nd.gaussian_filter(st, .7) * 3.2; c += st[..., None] * np.array([.8, .9, 1.])
    N = 3072; f = fbm(N, 3, 40, 7, .55); f2 = fbm(N, 4, 60, 7, .55); ix = np.arange(w); cl = lambda F, sx, sy, o: F[np.clip((np.arange(h) * sy).astype(int) + o, 0, N - 1)][:, (ix * sx).astype(int) % N]
    m = np.clip((cl(f, .42, 2.0, 100) - .40) / .34, 0, 1) * .95 + np.clip((cl(f2, .8, 1.97, 0) - .46) / .34, 0, 1) * .8; m = np.clip(nd.gaussian_filter(m, 1.2), 0, 1)
    lit = .062 + .75 * np.exp(-ang / 5.) + .22 * np.exp(-ang / 18.); c += (np.exp(-ang / 3.2) * .30 + np.exp(-ang / 11.) * .085)[..., None] * np.array([.70, .86, 1.])
    R0 = 4.9; inside = np.clip((R0 - ang) / .035 + .5, 0, 1); right = np.cross(np.array([0, 1, 0]), M); right /= np.linalg.norm(right); up = np.cross(M, right); a, b = -(D @ right) / np.sin(np.radians(R0)), (D @ up) / np.sin(np.radians(R0)); q = 1024; F = fbm(q, 4, 80, 6, .6); mar = np.clip((F - .42) / .26, 0, 1); cr = np.ones((q, q)); gy, gx = np.mgrid[:q, :q]
    for _ in range(90): cx, cy, s = r.uniform(0, q), r.uniform(0, q), 6 + 50 * r.random() ** 5; dd = np.hypot(gx - cx, gy - cy) / s; cr += .10 * np.exp(-((dd - 1) / .16) ** 2) - .06 * (dd < .9)
    for cx, cy, s in ((620, 800, 26), (330, 520, 20), (720, 420, 16)): dd = np.hypot(gx - cx, gy - cy); an = np.arctan2(gy - cy, gx - cx); cr += .28 * np.exp(-dd / (s * 5)) * (.4 + .6 * np.abs(np.sin(an * 7 + np.sin(an * 3) * 2)) ** 3)
    tx = (1.18 - .66 * mar) * cr * (.93 + .14 * fbm(q, 30, 90, 4)); I = lambda z: np.clip((z * .5 + .5) * (q - 1), 0, q - 1); mo = nd.map_coordinates(tx, [I(-b), I(a)], order=1) * (1 - .22 * np.clip(ang / R0, 0, 1) ** 4); c = c * (1 - inside[..., None]) + (mo * .74)[..., None] * np.array([1., .97, .88]) * inside[..., None]
    k = (m * .74)[..., None]; c = c * (1 - k) + (lit[..., None] * np.array([.80, .90, 1.])) * k
    # ridges, each further one paler; the trees on them are teeth of all sizes
    x = np.degrees(np.arctan(u * T)); hz = np.array([.120, .205, .300])
    for i, (e0, amp, tr, hz_k, sd) in enumerate(((2.6, 3.4, .10, .80, 3), (.9, 2.6, .22, .60, 5), (-1.4, 2.0, .45, .38, 7), (-4.6, 1.6, .95, .18, 9))):
        g = np.random.default_rng(sd); p = sum(np.interp(x, np.linspace(-51, 51, 5 * 2 ** o), g.uniform(-1, 1, 5 * 2 ** o)) * .55 ** o for o in range(5)); p = nd.gaussian_filter1d(p, 6); top = e0 + amp * p * .55; n = int(1900 / (tr * 3 + 1)); cx = g.uniform(-51, 51, n); hh = tr * g.uniform(.5, 1.6, n); best = np.zeros(w)
        for a_, b_ in zip(cx, hh): wd = b_ * g.uniform(.15, .24); s = np.abs(x - a_); z = b_ * (1 - s / wd) * (.8 + .2 * np.sin((x - a_) / wd * 23 + a_ * 9)); best = np.maximum(best, np.where(s < wd, z, 0))
        top = top + best; px = np.degrees(1 / (w / 2 / T)); cov = np.clip((top[None] - el) / px + .5, 0, 1)[..., None]; base_ = nd.gaussian_filter1d(top, 90); dep = np.clip((base_[None] - el + .3) / (3.2 + i), 0, 1)[..., None]; near = np.exp(-np.abs(x + 9.5) / 16)[None, :, None]; tone = (.35 + .65 * fbm(N, 160, 100 + i, 3)[:h, :w, None]) if i > 1 else 1.; base = np.array([.024, .044, .054]) * tone; k = np.clip(hz_k * (.55 + .45 * near) + dep * .55, 0, .97); c = c * (1 - cov) + (base * (1 - k) + hz * (.6 + .7 * near) * k) * cov
    c += (r.random((h, w, 1)) - .5) * .0016; os.makedirs(f'{O}/../out', exist_ok=True); s = enc(np.clip(c / rng, 0, 1)); s += (r.random(s.shape) - .5) / 255; save(s, f'{O}/sky.png'); print('SKY painted')
sky()
