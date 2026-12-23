"""One square of milk chocolate (choc) and the same square in crumpled gold foil (foil): sculpted dense, baked to 500 triangles."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
W, D, H = 1.0, .80, .32
def form(sx=1., sz=1., n=5):
    """moulded square: slab, chamfer, flat top with a pressed frame"""
    o = box(W * sx, D * sx, H * sz, 0, c=(0, 0, H * sz / 2)); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=70, use_grid_fill=True); b.to_mesh(o.data); b.free(); o.data.shade_smooth(); hz = H * sz
    P = verts(o); u, v = P[:, 0] / (W * sx / 2), P[:, 1] / (D * sx / 2); t = np.clip(P[:, 2] / hz, 0, 1); k_ = smst(t, .34, 1.) * 1.; ins = .115 * smst(t, .36, .98); hx, hy = W * sx / 2, D * sx / 2; P[:, 0] = u * (hx - ins); P[:, 1] = v * (hy - ins)
    d = np.minimum((1 - np.abs(u)) * hx, (1 - np.abs(v)) * hy); top = t > .999; P[:, 2] += np.where(top, -.018 * smst(.045 - np.abs(d - .13), 0, .03) + .010 * smst(d, .16, .35), 0); setverts(o, P); return mod(o, 'SMOOTH', factor=.5, iterations=n)
which = A.get('which', 'choc,foil').split(',')
if 'choc' in which:
    k = Kit('choc', 512, 4, seed=26); p = k.part('choc')
    o = form(n=7)
    def f(P, N_):
        side = smst(np.abs(N_[:, 2]), .35, .1) * smst(P[:, 2], .16, .08); fr = fbm(P, 7, 5, .6, 3) * .020 + (cells(P + fbm(P, 9, 2, seed=1)[:, None] * .04, 14, 4)[0] - .5) * .018; x_, y_ = P[:, 0], P[:, 1]; snap = side * np.where((x_ > .44) | (y_ < -.34), 1., .12); chip = smst(fbm(P * np.array([1, 1, .6]), 4.2, 3, .5, 9), .28, .42) * smst(np.abs(P[:, 2] - .30), .06, .0) * .02
        return snap * (fr - .012) - chip + fbm(P, 3, 2, seed=5) * .003
    sculpt(o, f); P = verts(o); P[:, 2] = np.maximum(P[:, 2], 0); setverts(o, P); N_ = normals(o); attrf(o, 'snap', smst(np.abs(N_[:, 2]), .45, .1) * smst(P[:, 2], .15, .09) * ((P[:, 0] > .42) | (P[:, 1] < -.32)))
    def m(n):
        s = n.attr('snap', 'Fac'); g = n.noise(3, 5, .6); c = n.mix(g, '#3b1c0e', '#4c2614'); bl = n.ss(n.noise(2.2, 6, .72, .6), .5, .74) * n.ss(n.up(), .1, .9); c = n.mix(bl * .42, c, '#a58672'); c = n.mix(n.ss(n.voro(30, 'SMOOTH_F1', smooth=.4), .25, .05) * bl * .5, c, '#c0a693'); c = n.mix(s * .55, c, n.mix(n.noise(30, 4, .7), '#5a2f1a', '#84523a'))
        c = n.mix(n.ss(n.gr('scratch', .7), .2, .9) * .4, c, '#8f6a55'); c = n.mix(n.gr('dust', 1.) * .8, c, '#8a5d43'); c = n.mix(n.edge(.03) * .35, c, '#7e4c33'); c = n.mix(n.cav(.06, .1, .8) * .5, c, '#2a1208')
        return out(c, n.clamp(.24 + bl * .30 + s * .35 + n.gr('smudge', .8) * .22), 0, n.noise(60, 3) * .0012 + n.noise(26, 4, .7) * s * .012 - n.gr('scratch', .7) * .0014, 0)
    hs = [o]; R = random.Random(4)
    for i in range(9):      # crumbs lying on it
        q = ico(1, 3, 'crumb'); q.data.transform(Matrix.Diagonal((R.uniform(.7, 1.2), R.uniform(.7, 1.1), R.uniform(.5, .9), 1)) * 1.); sculpt(q, lambda P, N_: fbm(P, 1.8, 3, seed=i) * .3); s = R.uniform(.008, .021); at(q, (R.uniform(-.3, .32), R.uniform(-.22, .2), .309), (0, 0, i), s); attrf(q, 'snap', np.ones(len(q.data.vertices))); hs.append(q)
    lo = dup(o); dec(lo, 480); [k.hi(q, m) for q in hs]; k.add(p, lo, None, high=hs, cage=.03, dist=.07, sharp=0, wn=False, smart=60); k.finish(view=(-24, 24), margin=.008, close=(Vector((.2, -.2, .25)), .32))
if 'foil' in which:
    k = Kit('foil', 512, 4, seed=27); p = k.part('foil'); o = form(1.03, 1.05, 10); r = np.random.default_rng(6)
    def f(P, N_):
        Q = P + np.stack([fbm(P, 3.2, 3, seed=20 + i) for i in range(3)], 1) * .07; h = 0
        for i in range(34): d = r.normal(size=3); d /= np.linalg.norm(d); fr = r.uniform(2.2, 6) if i < 9 else r.uniform(6, 17); m_ = smst(fbm(P, 2.6, 2, seed=60 + i), -.25, .2); h = h + np.abs((Q @ d * fr + r.uniform()) % 1 - .5) * (1.7 / fr) * r.uniform(.5, 1) * m_      # hard creases, each only in patches
        h = (h - h.mean()) * .055; side = smst(np.abs(N_[:, 2]), .6, .2); cx = np.abs(P[:, 0]) / .515; dg = np.abs(np.abs(P[:, 1]) * 1.1 - np.abs(P[:, 2] - .16) * 1.6); h = h + side * smst(cx, .9, .97) * (.012 * smst(dg, .02, .0) + .010 * (P[:, 2] > .17 + .3 * np.abs(P[:, 1])))
        return h * (1 + side * .5) + .010 * smst(.03 - np.abs(P[:, 1] - .06 - .02 * P[:, 0]), 0, .004) * (N_[:, 2] > .3)
    sculpt(o, f); P = verts(o); P[:, 2] = np.maximum(P[:, 2], 0); setverts(o, P)
    def fine(n):      # small hard creases of thin foil, in the normal map only
        x, y, z = n.L(); w1, w2 = n.noise(5, 3, .5, v=n.xyz(x + 4., y, z)) - .5, n.noise(6, 3, .5, v=n.xyz(x + 9., y, z)) - .5; h = 0.; q = np.random.default_rng(11)
        for i in range(16): d = q.normal(size=3); d /= np.linalg.norm(d); fr = float(q.uniform(7, 24)); t = x * float(d[0]) + y * float(d[1]) + z * float(d[2]) + (w1 if i % 2 else w2) * .10; m_ = n.ss(n.noise(3.2, 2, .5, v=n.xyz(x + 13. + i * 3.7, y, z)), .47, .58); h = n.abs(n.m('FRACT', t * fr + float(q.uniform())) - .5) * m_ * (12 / fr) + h
        return h
    def m(n):
        c = n.mix(n.noise(2, 5, .6), '#bd8a3a', '#dcb166'); c = n.mix(n.edge(.02, .1, .6) * .5, c, '#f0d592'); c = n.mix(n.cav(.05, .1, .8) * .55, c, '#5e3a10'); c = n.mix(n.ss(n.gr('scratch', .8), .2, .9) * .4, c, '#f3e2b4'); return out(c, n.clamp(.23 + n.gr('smudge', .7) * .12 + n.gr('scratch', .8) * .12), 1., n.noise(34, 3, .6) * .0010 + fine(n) * .0062, 0)
    lo = dup(o); dec(lo, 480); k.hi(o, m); k.add(p, lo, None, high=[o], cage=.03, dist=.07, sharp=0, wn=False, smart=60); k.finish(view=(-24, 24), margin=.008, close=(Vector((.2, -.2, .25)), .32))
