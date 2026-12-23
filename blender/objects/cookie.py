"""Three thick chocolate-chip cookies: sculpted at 60k verts, baked onto 700-triangle ones. nodes a, b, c standing apart? no: each at the origin."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('cookie', 1024, seed=2); R0 = .41
def dough(n):
    x, y, z = n.W(); h = n.attr('hgt', 'Fac'); ed = n.attr('rim', 'Fac'); cr = n.attr('crk', 'Fac'); g = n.noise(34, 4, .65); big = n.noise(3.2, 4, .55)
    c = n.ramp(n.clamp(h * .85 + (big - .5) * .55 + (g - .5) * .35 + ed * .45), [(.0, '#dcb27a'), (.28, '#c8965a'), (.52, '#a9713d'), (.76, '#875026'), (1, '#603416')])
    c = n.mix(cr * .75, c, n.mix(g, '#e6c997', '#d3a86c')); c = n.mix(n.ss(n.noise(95, 2, .5), .62, .74) * .35, c, '#f0d3a0'); c = n.mix(n.ss(n.voro(42), .16, .05) * .45, c, '#7d451a'); b = n.ss(n.geo('Normal') and n.up(), -.2, -.7); c = n.mix(b * .75, c, n.mix(g, '#8d5122', '#6a3611')); c = n.mix(n.cav(.05) * .5, c, '#7a4015')
    return out(c, n.clamp(.74 + (g - .5) * .3 - h * .1), 0, g * .006 + n.noise(110, 3, .6) * .0022, 0)
def choc(n):
    g = n.noise(16, 5, .6); c = n.mix(g, '#2a130a', '#3f2010'); c = n.mix(n.ss(n.noise(26, 5, .7), .56, .8) * .25, c, '#6d4c3a'); c = n.mix(n.ss(n.noise(70, 2), .68, .76) * .8, c, '#c58c49'); return out(c, n.clamp(.3 + g * .3), 0, n.noise(12, 3) * .008 + n.noise(60, 3) * .0015, 0)
def make(nm, seed, cx):
    r = random.Random(seed); o = ico(1, 7, nm); P = verts(o)            # 41k verts
    a = np.arctan2(P[:, 1], P[:, 0]); rr = np.hypot(P[:, 0], P[:, 1]); out_ = 1 + .05 * np.sin(a * 2 + seed) + .035 * np.sin(a * 3 + seed * 2.1) + .02 * np.sin(a * 5 + seed * .7)
    top = .20; e = 3.0; q = (np.abs(rr) ** e + np.abs(P[:, 2]) ** e) ** (-1 / e); X = P[:, 0] * q * R0 * out_; Y = P[:, 1] * q * R0 * out_; Z = np.where(P[:, 2] > 0, P[:, 2] * q * (top * .62), P[:, 2] * q * (top * .38)) + top * .38; rn = np.hypot(X, Y) / R0
    Z = Z * (1 - .16 * np.clip(rn, 0, 1) ** 2 * (Z > top * .4)); setverts(o, np.c_[X, Y, Z]); up = smst(normals(o)[:, 2], -.2, .5)
    # chocolate: chunks sit in the dough
    ch = []; tries = 0
    while len(ch) < 12 and tries < 600:
        tries += 1; q_, t = sqrt(r.random()) * .37, r.uniform(0, tau); s = r.choice((.15, .125, .10, .08, .055)); x, y = q_ * cos(t), q_ * sin(t)
        if q_ + s * .5 > .40 or any(hypot(x - c[0], y - c[1]) < (s + c[2]) * .62 for c in ch): continue
        ch.append((x, y, s))
    P = verts(o); W = P + np.stack([fbm(P, 5, 3, seed=seed + i) for i in range(3)], 1) * .06
    lump = fbm(P, 5.2, 3, .5, seed); f1, f2, cid = cells(W * np.array([1, 1, .6]), 7.5, seed); gap = f2 - f1; zone = smst(fbm(P, 3.1, 2, seed=seed + 9), -.18, .22); crk = (1 - smst(gap, .02, .17)) * zone * up
    f1b, f2b, cb = cells(W, 21, seed + 5); fine = (f2b - f1b)
    h = lump * .028 + (cid - .5) * .016 * zone * up - crk * .022 + (smst(fine, 0, .35) - .6) * .006 + fbm(P, 30, 3, .6, seed + 3) * .0075
    for x, y, s in ch: d = np.hypot(P[:, 0] - x, P[:, 1] - y); h += up * (np.exp(-((d - s * .62) / (s * .22)) ** 2) * .011 - smst(s * .55 - d, 0, s * .25) * .02)
    nz = normals(o)[:, 2]; h = np.where(h > .02, .02 + (h - .02) * .4, h) * (.12 + .88 * smst(nz, -.45, .25)) * (.45 + .55 * smst(P[:, 2], .02, .09)); sculpt(o, lambda p, n: h); P = verts(o); P[:, 2] -= P[:, 2].min(); setverts(o, P); H = smst(h, -.018, .03); attrf(o, 'hgt', H); attrf(o, 'crk', crk); attrf(o, 'rim', smst(np.hypot(P[:, 0], P[:, 1]) / R0, .72, 1.0)); dg = P
    parts = [o]
    for x, y, s in ch:
        d = np.hypot(dg[:, 0] - x, dg[:, 1] - y); zz = dg[(d < s * .8) & (dg[:, 2] > .07)][:, 2]; z = float(np.median(zz)) if len(zz) else .15; c = ico(1, 4, 'chunk'); Q = verts(c); ex = 3.4; Q *= ((np.abs(Q) ** ex).sum(1) ** (-1 / ex))[:, None]; Q *= np.array([r.uniform(.8, 1.05), r.uniform(.65, .95), .6]) * s * .62; Q += normals(c) * (fbm(Q, 16, 3, seed=int(r.random() * 99)) * s * .16)[:, None]; setverts(c, Q)
        at(c, (x, y, z + s * .02), (r.uniform(-.35, .35) - y * .5, r.uniform(-.35, .35) + x * .5, r.uniform(0, 3))); parts.append(k.hi(c, choc))
    k.hi(o, dough); lo = join([dup(p) for p in parts]); lo.data.materials.clear(); remesh(lo, .012); dec(lo, 700); uvtop(lo, .4)
    for a_ in list(lo.data.attributes):
        if a_.name in ('P0', 'P1', 'rnd', 'hgt', 'crk', 'rim'): lo.data.attributes.remove(a_)
    k.part(nm); lo['uv'] = 1; T = Matrix.Translation((cx, 0, 0)); [p.data.transform(T) for p in parts + [lo]]; k.parts[nm]['p'] = Vector((cx, 0, 0)); k.add(nm, lo, None, high=parts, cage=.035, dist=.10, sharp=0, wn=False)
for i, nm in enumerate('abc'): make(nm, 11 + i * 7, (i - 1) * 1.0)
def spread(o): o['a'].location = (-.93, 0, 0); o['b'].location = (0, -.05, 0); o['c'].location = (.72, .30, .22); o['c'].rotation_mode = 'XYZ'; o['c'].rotation_euler = (0, radians(28), 0)
k.finish(zero='abc', pose=spread, view=(-10, 26), zoom=1.05, close=(Vector((0, 0, .1)), .34), back=(8, 78))
