"""Two units of model railway track that repeats every 2.0 in x: ballast, six wooden sleepers, steel rails (rail tops z .28, centres y ±.31)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('track', 1024, 2, seed=53); p = k.part('track'); rng = np.random.default_rng(3); PER = 2.0; WT, WB, HB = .86, 1.12, .135; G = .31
bed = lambda y: HB * np.clip((WB - np.abs(y)) / (WB - WT), 0, 1)
def stones(n, protos, smin, smax, low=False, ysel=None):
    """n stones on the bed, wrapped round in x so that the piece repeats"""
    V, F, C_ = [], [], []; b = 0; x = rng.uniform(-1, 1, n); y = rng.uniform(-WB, WB, n) if ysel is None else ysel(n); s = rng.uniform(smin, smax, n)
    for i in range(n):
        P, f = protos[rng.integers(len(protos))]; q = Euler(rng.uniform(0, tau, 3)).to_matrix(); Q = P @ np.array(q).T * s[i]; z = bed(y[i]) + (s[i] * .45 if abs(y[i]) > WB - .10 else 0) - s[i] * (.15 if low else rng.uniform(.0, .55))
        for dx in ((0, PER) if x[i] < -1 + s[i] else ((0, -PER) if x[i] > 1 - s[i] else (0,))): V.append(Q + np.array([x[i] + dx, y[i], z])); F.append(f + b); b += len(P); C_.append(np.full(len(P), rng.random()))
    o = mk('st', np.concatenate(V), [tuple(a) for a in np.concatenate(F)]); attrf(o, 'rn', np.concatenate(C_)); return o
def proto(sub_, i):
    o = ico(1, sub_); P = verts(o); r = np.random.default_rng(i + 40); D = r.normal(size=(9, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); h = r.uniform(.55, .85, 9)
    for d, a in zip(D, h): e = P @ d - a; P = P - np.maximum(e, 0)[:, None] * d      # broken faces
    P = P * r.uniform(.75, 1.15, 3); f = np.array([tuple(q.vertices) for q in o.data.polygons]); bpy.data.objects.remove(o); return P, f
def stonem(n):
    r = n.attr('rn', 'Fac'); g = n.noise(16, 6, .75); c = n.ramp(r, [(0, '#6b6761'), (.25, '#8b857b'), (.5, '#57544f'), (.72, '#9c9385'), (.9, '#75604f')], 'CONSTANT'); c = n.mix(g * .6, n.hsv(c, .5, 1, .75), n.hsv(c, .5, 1, 1.25)); c = n.mix(n.ss(n.noise(60, 4, .7), .58, .72) * .4, c, '#c4bcae'); x, y, z = n.W(); oil = n.ss(n.abs(n.abs(y) - G), .16, .03); c = n.mix(oil * .45, c, '#4a2f1e'); c = n.mix(n.cav(.07, .1, .8) * .7, c, '#1c1815'); return out(c, .9, 0, g * .006, 0)
hp_ = [proto(3, i) for i in range(10)]; hi = stones(2300, hp_, .030, .052); bs = plane(PER, WB * 2, '+Z', sx=80, sy=90); deform(bs, lambda v: Vector((v.x, v.y, float(bed(v.y)) - .03))); attrf(bs, 'rn', np.full(len(bs.data.vertices), .5))
lo = plane(PER, WB * 2, '+Z', sx=22, sy=26); jj = rng.uniform(-1, 1, (23, 27)); jj[-1] = jj[0]; Vl = verts(lo); ii = np.round((Vl[:, 0] + 1) / PER * 22).astype(int); kk = np.round((Vl[:, 1] + WB) / (2 * WB) * 26).astype(int); Vl[:, 2] = bed(Vl[:, 1]) + .004 + jj[ii, kk] * .014 * (np.abs(Vl[:, 1]) < WB - .02); Vl[:, 1] += np.where(np.abs(Vl[:, 1]) > WB - .02, -np.sign(Vl[:, 1]) * (.03 + .03 * jj[ii, kk]), 0); setverts(lo, Vl)
k.hi(hi, stonem); k.hi(bs, stonem); k.add(p, lo, None, high=[hi, bs], cage=.07, dist=.16, sharp=0, wn=False, dens=1.)
lp = [proto(1, i + 20) for i in range(8)]; edge_ = lambda n: np.where(rng.random(n) < .55, rng.choice([-1, 1], n) * rng.uniform(WT - .04, WB - .02, n), rng.uniform(-WT, WT, n)); ls = stones(95, lp, .036, .052, True, edge_); k.add(p, ls, stonem, sharp=30, wn=False, dens=.9)
rim_ = lambda n: rng.choice([-1, 1], n) * rng.normal(WB - .02, .035, n); k.add(p, stones(84, lp, .034, .056, True, rim_), stonem, sharp=30, wn=False, dens=.8)      # loose stones hide the cut edge
slw = wood('dark_wood' if False else 'smoked_walnut_veneer', .6, rough=.85, varnish=False, val=.45, sat=.7, wear=.35, worn='#8d8071', dirty=.9, dust=.4); iron = metal('#6d5a4a', .55, 0, .6, 1., .7, '#4a2814', spot=.6)
for i in range(6):
    x = -1 + PER / 6 * (i + .5); o = box(.155, 1.36, .11, .012, 1, 'sleeper', (0, 0, 0)); rough_up(o, .008, 5, i); at(o, (x + R_ if False else x, rng.uniform(-.012, .012), .118), (0, 0, rng.uniform(-.012, .012))); k.add(p, grainx(o, 'y'), slw, dens=1.)
    for s in (-1, 1):
        k.add(p, box(.12, .22, .014, .003, 1, c=(x, s * G, .178)), iron, dens=.9)
        for a in (-1, 1): k.add(p, at(cyl(.016, .028, .004, 6, n=1), (x + a * .035, s * G + a * .078, .183)), iron, dens=1.1); k.add(p, box(.035, .045, .016, .003, 1, c=(x + a * .035 , s * G + a * .052, .192)), iron, dens=1.)
sec = [(-.055, 0), (.055, 0), (.055, .010), (.012, .022), (.010, .065), (.030, .073), (.032, .094), (.026, .100), (-.026, .100), (-.032, .094), (-.030, .073), (-.010, .065), (-.012, .022), (-.055, .010)]
def railm(n): x, y, z = n.L(); d = metal('#6a5242', .6, 0, .6, .8, .5, '#4a2814', spot=.5)(n); t = n.ss(z, .0965, .099) * n.ss(n.up(), .5, .8); sh = metal('#c2c0bb', .12, .5, .7, .1, 0, spot=.1, rot=(0, 0, 0))(n); return {q: (n.mix if q == 'color' else n.mf)(t, d[q], sh[q]) if q in ('color', 'rough', 'metal', 'bump') else d[q] for q in d}
for s in (-1, 1): o = prism([(a, b) for a, b in sec], PER, 0); o.data.transform(Matrix(((0, 0, 1, -1), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); outward(o); k.add(p, at(o, (0, s * G, .180)), railm, dens=1.1, sharp=30)
k.finish(view=(-24, 14), close=(Vector((.2, -.5, .2)), .45), back=(90, 12))
