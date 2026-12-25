"""The mountains behind the snow slope: ridges, water that carves them, snow where it can lie.  Periodic in x.
uv run --with pillow --with numpy --with scipy python blender/worlds/sparks_peaks.py  -> build/sparks/tex/peaks.npy (heights, metres), peaks_diff.jpg (snow and rock)"""
import sys, os, time, numpy as np, scipy.ndimage as nd
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); O = f'{R}/blender/build/sparks/tex'; t0 = time.time()
NX, NZ, W, D = 1536, 768, 200., 100.; CELL = W / NX; rg = np.random.default_rng(5)       # metres; z = 0 is the front
U, V_ = np.meshgrid(np.arange(NX) / NX, np.arange(NZ) / NZ)          # u along x (wraps), v into the picture
def noise(fx, seed, u=U, v=V_, wu=0., wv=0.):
    """soft noise, fx cells across the width, same cells in depth"""
    fz = max(2, round(fx * D / W)); a = np.random.default_rng(seed).normal(0, 1, (fz + 6, fx)); a = np.clip(a, -2, 2); return nd.map_coordinates(a, [(v + wv) * fz + 2.5, ((u + wu) * fx) % fx], order=3, mode='grid-wrap')
wx = .012 * noise(9, 90) + .005 * noise(30, 91); wy = .03 * noise(9, 92) + .010 * noise(30, 93)
def ridged(fx, seed, oct_=7):
    h = 0; w = 1.; k = 1.
    for o in range(oct_): s = (1 - np.abs(noise(fx * 2 ** o, seed + o, wu=wx, wv=wy)) * .72); s = np.clip(s, 0, 1) ** 2 * w; h = h + s * k; w = np.clip(s * 1.7, 0, 1); k *= .47
    return h
# single big mountains: pyramids with sharp arms, on two chains; low country in front
h = np.zeros((NZ, NX)); P = [(.07, .52, 30, 1.), (.20, .66, 23, .9), (.345, .50, 31, 1.2), (.46, .70, 27, 1.), (.585, .56, 25, .85), (.70, .62, 33, 1.3), (.80, .48, 22, .8), (.905, .68, 29, 1.1)]
for i, (cx, cz, H, s) in enumerate(P):
    dx = ((U - cx + wx * 1.4 + .5) % 1 - .5) * W; dz = (V_ - cz + wy * .5) * D; a = np.arctan2(dz, dx); d = np.hypot(dx, dz * 1.05); r = rg.uniform(0, 6.28); arms = .80 + .20 * np.cos(a * 3 + r) + .10 * np.cos(a * 5 + r * 2.3); p = H * np.maximum(0, 1 - d / (H * 1.25 * s * arms)) ** 1.12; h = np.maximum(h, p) + .18 * np.minimum(h, p)
b = ridged(7, 11); b = (b - b.min()) / np.ptp(b); env = np.clip((V_ - .04) / .40, 0, 1) ** 1.1; h = h * (.62 + .55 * b) * np.clip((V_ - .02) / .2, 0, 1) + 11 * env * b + 1.6 * noise(12, 60) * env; h += .35 * noise(60, 61) * env + .15 * noise(140, 62) * env
def thermal(h, n, lim):
    """what is steeper than lim (rise over run) slides down"""
    T = lim * CELL
    for _ in range(n):
        for ax, d in ((1, 1), (1, -1), (0, 1), (0, -1)):
            q = np.roll(h, d, ax); e = np.clip(h - q - T, 0, None) * .22
            if ax == 0: e[0 if d == 1 else -1] = 0
            h = h - e + np.roll(e, -d, ax)
    return h
def rain(h, n, steps, seed, cap=3., ero=.22, dep=.25, inert=.08):
    """drops run down, take rock along where they are fast and drop it where they are slow (all drops at once)"""
    r = np.random.default_rng(seed); x = r.uniform(0, NX, n); y = r.uniform(2, NZ - 3, n); dx = np.zeros(n); dy = np.zeros(n); v = np.ones(n); w = np.ones(n); s = np.zeros(n); flow = np.zeros_like(h).ravel(); H = (h / CELL).ravel()
    for _ in range(steps):
        ix = x.astype(int) % NX; iy = np.clip(y.astype(int), 0, NZ - 2); fx = x - np.floor(x); fy = y - iy; i0 = iy * NX + ix; i1 = iy * NX + (ix + 1) % NX; i2 = i0 + NX; i3 = i1 + NX; a, b, c, d = H[i0], H[i1], H[i2], H[i3]
        gx = (b - a) * (1 - fy) + (d - c) * fy; gy = (c - a) * (1 - fx) + (d - b) * fx; z = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy; dx = dx * inert - gx * (1 - inert); dy = dy * inert - gy * (1 - inert); l = np.hypot(dx, dy) + 1e-9; dx /= l; dy /= l
        nx = (x + dx) % NX; ny = np.clip(y + dy, 1, NZ - 2.01); jx = nx.astype(int) % NX; jy = ny.astype(int); ex = nx - np.floor(nx); ey = ny - jy; j0 = jy * NX + jx; j1 = jy * NX + (jx + 1) % NX; z2 = (H[j0] * (1 - ex) + H[j1] * ex) * (1 - ey) + (H[j0 + NX] * (1 - ex) + H[j1 + NX] * ex) * ey; dz = z2 - z
        C = np.maximum(-dz, .02) * v * w * cap; up = dz > 0; put = np.where(up, np.minimum(dz, s), np.where(s > C, (s - C) * dep, 0)); take = np.where(~up & (s <= C), np.minimum((C - s) * ero, -dz), 0); m = put - take; s = s - m
        H += np.clip(sum(np.bincount(i, m * k * .55, H.size) for i, k in ((i0, (1 - fx) * (1 - fy)), (i1, fx * (1 - fy)), (i2, (1 - fx) * fy), (i3, fx * fy))), -.06, .04)
        flow += np.bincount(i0, w, H.size); v = np.sqrt(np.maximum(.05, v * v - dz * 1.2)); v = np.minimum(v, 5); w *= .985; x, y = nx, ny
    return H.reshape(NZ, NX) * CELL, flow.reshape(NZ, NX)
h = thermal(h, 30, 1.9); F = 0
crag = ridged(26, 77, 5); crag = (crag - crag.mean()) / crag.std()
for k in range(8):
    if k in (3, 5): gy, gx = np.gradient(nd.gaussian_filter(h, 2, mode=('nearest', 'wrap')), CELL); h = h + (.55 if k == 3 else .32) * crag * np.clip(np.hypot(gx, gy) - .7, 0, 1)
    h, f = rain(h, 42000, 70, k); h = thermal(h, 3, 1.75); F = F + f
h = np.maximum(h, 0); h[:6] = h[6]; h[-6:] = h[-7]; print('RAIN', round(time.time() - t0, 1), 's  heights', h.max().round(1), flush=True); np.save(f'{O}/peaks.npy', h.astype('f4'))
# ---- the picture on it, twice as fine: rock with layers, snow on what is not too steep and in the gullies
M = 2; N = (NZ * M, NX * M); z = lambda a: nd.zoom(np.pad(np.pad(a, ((0, 0), (4, 4)), mode='wrap'), ((4, 4), (0, 0)), mode='edge'), M, order=1, grid_mode=True, mode='nearest')[4 * M:-4 * M, 4 * M:-4 * M]; H = z(h); U, V_ = np.meshgrid(np.arange(N[1]) / N[1], np.arange(N[0]) / N[0]); wx = wy = 0
vh = (H + V_ * D * .45) / D * 1.3; d1 = noise(200, 70, U, vh); d2 = noise(560, 71, U, vh); d3 = noise(60, 72, U, V_); c = CELL / M; Hs = nd.gaussian_filter(H, 1., mode=('nearest', 'wrap')); gy, gx = np.gradient(Hs, c); slope = np.hypot(gx, gy); low = nd.gaussian_filter(H, 9, mode=('nearest', 'wrap')); curve = (low - H); q = z(np.log1p(F)); q = q / q.max()
s = 1.55 + .30 * d3 + .22 * d1 + .16 * d2 + 1.1 * np.clip(curve, -.4, .6) + .9 * np.clip(q - .35, 0, 1) - .012 * (18 - H).clip(0, 18) - slope; snow = np.clip(s / .16 + .5, 0, 1); snow = snow * snow * (3 - 2 * snow)
lay = np.sin((H * 2.6 + 1.6 * d3 + .6 * d1 + 9 * np.sin(U * 6.283))) * .5 + .5; g = .10 * (1 + .26 * d1 + .30 * d2 + .5 * (lay - .5)); rock = np.stack([g * 1.06, g * 1.0, g * .97], -1); rock = np.clip(rock, .03, .3); sn = np.array([.80, .83, .87]) * (1 + .025 * d1 + .02 * d2)[..., None]; C = rock * (1 - snow[..., None]) + sn * snow[..., None]
enc = lambda a: (np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 1e-6, 1) ** (1 / 2.4) - .055).clip(0, 1) * 255).astype('u1')
Image.fromarray(enc(C)[::-1]).save(f'{O}/peaks_diff.jpg', quality=93); print('SNOW', snow.mean().round(2), round(time.time() - t0, 1), 's')
if 'look' in sys.argv:       # a quick picture without Blender: seen from the front, a little from above
    n = np.stack([-gx, np.ones_like(gx), gy], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); L = np.array([.62, .42, .66]); L /= np.linalg.norm(L); lit = C * (.18 * np.array([.75, .9, 1.2]) + 1.0 * np.array([1, .93, .82]) * np.clip(n @ L, 0, 1)[..., None]); hh = int(46 / c); out = np.zeros((hh, N[1], 3)) + np.array([.25, .45, .8]); X = np.arange(N[1])
    for j in range(N[0] - 1, -1, -1):
        top = ((46 - H[j] - j * c * .035) / c).astype(int).clip(0, hh - 1); m = np.arange(hh)[:, None] >= top[None]; k = .55 * j / N[0]; out = np.where(m[..., None], (lit[j] * (1 - k) + np.array([.55, .7, .92]) * .75 * k)[None], out) if j % 2 == 0 else out
    Image.fromarray(enc(out)).resize((1800, int(1800 * hh / N[1])), Image.LANCZOS).save(f'{O}/peaks_look.jpg')
