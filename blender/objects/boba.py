"""Bubble tea in a sealed PET cup. cup (tea with pearls baked into its side, clear wall + condensation = glass), lid (sealed film), straw."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('boba', 1024, seed=4); cup = k.part('cup'); lid = k.part('lid', (0, 0, 1.29)); SX, SY = .10, .03; straw = k.part('straw', (SX, SY, 1.29))
wall = rp([(0, .035), (.245, .035, .02), (.262, .0, .012), (.295, .0, .022, 3), (.322, .10, .02), (.412, .98, .02), (.425, .995, .01), (.438, 1.13, .01), (.438, 1.15, .006), (.452, 1.165, .008), (.459, 1.262, .01), (.474, 1.266, .006), (.474, 1.284, .006), (.455, 1.288)], n=1)
def Rw(z): return np.interp(z, [p[1] for p in wall[3:]], [p[0] for p in wall[3:]])
g = lathe(wall, 40, 'wall'); 
# condensation: flattened drops on the wall, a few with a run below them
R = random.Random(3); V, F = [], []
def drop(a, z, r, l=1.):
    rw = Rw(z) - .0005; sl = .105; nx = Vector((cos(a), sin(a), -sl)).normalized(); t = Vector((-sin(a), cos(a), 0)); u = nx.cross(t); c = Vector((rw * cos(a), rw * sin(a), z)); b = len(V); m = 6
    for i in range(m): q = tau * i / m; V.append(c + t * r * cos(q) + u * r * l * sin(q) * (1.15 if sin(q) < 0 else .9))
    for i in range(m): q = tau * i / m; V.append(c + t * r * .66 * cos(q) + u * r * l * .66 * sin(q) + nx * r * .36)
    V.append(c + nx * r * .5)
    for i in range(m): j = (i + 1) % m; F.append((b + i, b + j, b + m + j, b + m + i)); F.append((b + m + i, b + m + j, b + 2 * m))
done = []
for i in range(4000):
    if len(done) > 125: break
    z = R.uniform(.12, .97); a = R.uniform(0, tau); r = min(.007 + R.expovariate(1 / .007), .028)
    if all(hypot((abs((a - b + pi) % tau - pi)) * .37, z - y) > (r + q) * 1.25 for b, y, q in done): done.append((a, z, r)); drop(a, z, r, 1.6 if r > .017 else R.uniform(1, 1.25))
dr = outward(mk('drops', V, F)); k.special(cup, join([g, dr]), 'glass', sharp=60)
# pearls: poured in, settled
rp_ = .08; P = np.random.default_rng(5); n = 62; pos = np.c_[P.uniform(-.2, .2, (n, 2)), P.uniform(.1, 1.6, n)]
for it in range(900):
    pos[:, 2] -= .004
    for _ in range(3):
        d = pos[:, None] - pos[None]; l = np.sqrt((d ** 2).sum(2)) + np.eye(n) * 9; ov = np.clip(2 * rp_ * .985 - l, 0, None); pos += (d / l[..., None] * ov[..., None] * .5).sum(1) * .7
        pos[:, 2] = np.maximum(pos[:, 2], .035 + rp_); rr = np.hypot(pos[:, 0], pos[:, 1]); mx = Rw(pos[:, 2]) - rp_ - .012; s = np.minimum(1, mx / np.maximum(rr, 1e-6)); pos[:, :2] *= s[:, None]
log('pearls top', pos[:, 2].max())
def tea(n, dark=0.):
    x, y, z = n.W(); cl = n.noise((2.6, 2.6, 1.7), 6, .62, 1.6, n.geo()); wz = z + (cl - .5) * .55
    c = n.ramp(n.ss(wz, .1, 1.15, smooth=False), [(0, '#9a6233'), (.22, '#bb8450'), (.45, '#cba377'), (.72, '#d9b993'), (1, '#e3caa9')])
    st = n.ss(n.noise((5, 5, 2.2), 6, .7, 2.6, n.geo()), .55, .78) * n.ss(wz, .95, .25); c = n.mix(st * .6, c, '#8a5227')
    mk_ = n.ss(n.noise((3.4, 3.4, 1.8), 5, .6, 2.2, n.vm('ADD', n.geo(), (3, 1, 2))), .56, .75) * n.ss(z, .5, 1.); c = n.mix(mk_ * .55, c, '#f6e4cb')
    return c
def mtea(n): return out(tea(n), .3, 0, None, 0)
def mcore(n): c = tea(n); return out(n.mix(n.ss(n.ao(.16), .75, .15) * .3, c, '#5a3216'), .3, 0, None, 0)
def mpearl(n):
    x, y, z = n.W(); r = n.m('SQRT', x * x + y * y); rw = n.ss(z, .1, .98, .322 - .012, .412 - .012, smooth=False); dp = n.max(rw - r, 0); f = n.m('EXPONENT', dp * -12.)
    b = n.mix(n.noise(9, 4, .6), '#0a0504', '#170b06'); return out(n.mix(f, n.mix(.25, tea(n), '#3b1d0b'), b), .3, 0, None, 0)
hs = []
for p in pos:
    if hypot(p[0], p[1]) > Rw(p[2]) - .30: o = ico(rp_, 3); o.location = p; hs.append(k.hi(o, mpearl))
tw = [(r - .012, z) for r, z in ((Rw(z), z) for z in (.05, .1, .2, .3, .4, .5, .6, .7, .8, .9, .97, 1.0, 1.1, 1.135))]
core = lathe([(0, .036)] + [(r - .15, z) for r, z in tw] + [(0, 1.1)], 48); hs.append(k.hi(core, mcore))
side = lathe(tw, 40, out_=False); k.add(cup, side, mtea, high=hs, hp=('base',), cage=.004, dist=.22, sharp=0, wn=False, dens=1.7)
def mtop(n):
    x, y, z = n.W(); r = n.m('SQRT', x * x + y * y); c = tea(n); b = n.ss(n.voro(26, 'DISTANCE_TO_EDGE'), .1, .0) * n.ss(r + n.noise(5, 4) * .1, .41, .47); return out(n.mix(b * .8, c, '#f0dcc0'), .16, 0, b * .004)
k.add(cup, lathe([(Rw(1.135) - .012, 1.135), (Rw(1.135) - .03, 1.128), (.2, 1.126), (0, 1.126)], 40), mtop, sharp=0)
k.add(cup, lathe([(0, .036), (.24, .036), (.285, .02), (Rw(.05) - .012, .05)], 40), mtea, dens=.15, sharp=0)
# sealed film: heat-sealed ring, wrinkles running to the straw, torn and pushed in around it
nr, ns = 11, 48; V = []; F = []; U = []; rad = [.0, .30, .46, .60, .72, .82, .895, .93, .955, .985, 1.0]; RF = .482
for i, q in enumerate(rad):
    for j in range(ns):
        a = tau * j / ns; edge_ = Vector((RF * cos(a), RF * sin(a))); c = Vector((SX, SY)); inner = c + Vector((cos(a), sin(a) * 1.03)) * .060; p = inner.lerp(edge_, q) if i < 9 else edge_ * q
        d = (p - c).length - .06; z = 1.292 - .05 * math.exp(-d / .035) - .012 * (1 - min(1, p.length / .43)) ; w = max(0, 1 - q / .9) * min(1, q * 6 + .4); z += w * (.0045 * sin(a * 7 + 1) + .003 * sin(a * 13 + 2.2 + q * 3)) + (.0015 * sin(a * 23) if i in (3, 4, 5) else 0)
        if i == 10: z -= .014
        if i == 9: z -= .002
        V.append((p.x, p.y, z)); U.append((p.x, p.y))
f = [(i * ns + j, i * ns + (j + 1) % ns, (i + 1) * ns + (j + 1) % ns, (i + 1) * ns + j) for i in range(nr - 1) for j in range(ns)]; film = mk('film', V, f, [U[q] for t in f for q in t]); 
if film.data.polygons[ns * 3].normal.z < 0: flip(film)
dots = [(.17, .27, .15), (-.25, .20, .16), (-.14, -.27, .165), (.29, -.13, .15), (-.44, -.08, .12), (.45, .16, .10), (.12, -.47, .12), (.0, .46, .09)]
def mfilm(n):
    x, y, z = n.W(); r = n.m('SQRT', x * x + y * y); m = None
    for dx, dy, dr in dots: q = n.m('SQRT', (x - dx) * (x - dx) + (y - dy) * (y - dy)); s = n.ss(q, dr + .003, dr - .003); m = s if m is None else n.max(m, s)
    seal = n.ss(r, .425, .432) * n.ss(r, .474, .467); tint = n.mix(n.ss(r, .44, .40) * .35, '#f3ece2', '#dcc09c'); ang = n.m('ARCTAN2', y, x); kn = n.sin(ang * 170.) * n.sin(r * 700.)
    c = n.mix(m * .96, tint, n.mix(n.noise(4, 3) * .5, '#c22318', '#a01a11')); c = n.mix(seal * .18, c, '#c9b59a'); rr = n.m('SQRT', (x - SX) * (x - SX) + (y - SY) * (y - SY)); c = n.mix(n.ss(rr, .1, .062) * .5, c, '#8a5a36')
    wr = n.noise((3, 3, 1), 4, .55, 1.2); return out(c, n.clamp(.17 + seal * .2 + n.gr('smudge', .5) * .14), 0, seal * kn * .0016 + wr * .011 + n.noise((9, 9, 1), 3, .5, .6) * .003, 0)
k.add(lid, film, mfilm, sharp=0, wn=False, dens=1.3)
def mstraw(n):
    x, y, z = n.L(); a = n.m('ARCTAN2', y, x); ln = n.ss(n.sin(a * 9.), .2, .95) * .0; ed = n.ss(z, .44, .47)
    c = n.mix(n.noise(3, 4) * .5, '#c3180f', '#a3110a'); c = n.mix(ed * .4, c, '#e0483a'); c = n.mix(n.gr('scratch', .8) * .4, c, '#e86a5c'); c = n.mix(n.ss(z, -.02, -.10) * .75, c, '#7a3a1c')
    return out(c, n.clamp(.24 + n.gr('smudge', .6) * .2 + n.gr('scratch', .8) * .2), 0, n.gr('scratch', .8) * -.001 + n.noise((8, 8, 1.4), 2) * .003, 0)
ro, ri = .058, .051; s = lathe([(ro, -.20), (ro, -.05), (ro, .15), (ro, .3), (ro, .468), (ro - .002, .472), (ri + .002, .472), (ri, .468), (ri, .25), (ri, .0)], 18, a0=.1)
deform(s, lambda v: Vector((v.x, v.y, v.z + (v.x * .06 if v.z > .4 else 0)))); at(s, (SX, SY, 1.29), (radians(-4), radians(9), 0)); k.add(straw, s, mstraw, sharp=50, dens=1.3)
k.finish(margin=.008, view=(-18, 9), close=(Vector((0, -.3, .45)), .3), close2=(Vector((0, 0, 1.3)), .34))
