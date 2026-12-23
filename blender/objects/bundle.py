"""Taped cardboard box and its crushed self (morph target 'crush', simulated by bundle_sim.py); print = label on the front, morphs too."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('bundle', 1024, seed=22); p = k.part('bundle'); D = np.load(BUILD + '/tmp/bundle0.npz'); B, C, F, fid, RS, fr = D['base'], D['crush'], D['F'], D['fid'], D['rest'], D['fr']; H = 1.15
def crisp(X, F, it=14, sg=.38, vit=26):
    """board folds in lines, it doesn't bulge like cloth: bilateral filter on the face normals, then move the vertices to match"""
    F = np.asarray(F); X = X.astype('d').copy(); X0 = X.copy(); E = {}
    for i, q in enumerate(F):
        for a, b in zip(q, np.roll(q, -1)): E.setdefault((min(a, b), max(a, b)), []).append(i)
    pr = np.array([v[:2] for v in E.values() if len(v) > 1]); a, b = pr.T; n = np.cross(X[F[:, 2]] - X[F[:, 0]], X[F[:, 3]] - X[F[:, 1]]); ar = np.linalg.norm(n, axis=1, keepdims=True); n /= np.maximum(ar, 1e-9)
    for _ in range(it): w = np.exp(-((n[a] - n[b]) ** 2).sum(1) / (2 * sg * sg))[:, None]; m = n * 1.; np.add.at(m, a, n[b] * w); np.add.at(m, b, n[a] * w); n = m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9)
    cnt = np.bincount(F.ravel(), minlength=len(X))[:, None]
    for _ in range(vit):
        c = X[F].mean(1); d = np.zeros_like(X)
        for j in range(4): v = F[:, j]; np.add.at(d, v, n * ((c - X[v]) * n).sum(1, keepdims=True))
        X += d / cnt * .8
    log('crisp: moved', round(float(np.abs(X - X0).max()), 3)); X[:, 2] = np.maximum(X[:, 2], np.minimum(X0[:, 2], .0)); return X.astype('f')
C = crisp(C, F)
def card(n):
    """corrugated board: fluting shadow, printed tape, dents, scuffed corners, greasy marks. flat coordinates of the unfolded box in P1"""
    x, y, z = n.L(); f = n.attr('fid', 'Fac'); g = n.noise(1.7, 5, .6); fb = n.noise((9, 9, 95), 4, .7); c = n.mix(g, '#a67c4e', '#bd9364'); c = n.mix(n.ss(fb, .5, .75) * .3, c, '#8b6238'); fl = n.sin(x * 98.); c = n.mix(n.ss(fl, -.2, .9) * .07, c, '#7d5730')
    c = n.mix(n.ss(n.gr('dust', .6), .25, .8) * .5, c, '#6f4c29'); e = n.max(n.attr('edge', 'Fac'), 0); c = n.mix(n.ss(e + n.noise(8, 6, .7) * .5, 1.02, 1.3) * .75, c, '#dcc29b'); c = n.mix(n.ss(e, .5, 1) * .18, c, '#6b4826')
    fo = n.attr('fold', 'Fac'); c = n.mix(n.ss(fo + (n.noise(12, 5, .7) - .5) * .9, .45, .95) * .13, c, '#d9bd92'); s = n.gr('scratch', .5); c = n.mix(s * .5, c, '#d6b88e'); st = n.ss(n.noise(1.1, 5, .6, .8), .60, .72); c = n.mix(st * .35, c, '#6d4a2a')
    # brown packing tape over the joint, 5 cm wide, running down front and back
    t = n.attr('tape', 'Fac'); m = n.ss(t + (n.noise((40, 40, 40), 2) - .5) * .03, .48, .52); wr = n.noise((3, 26, 26), 4, .6, .4); tc = n.mix(wr, '#8a5a26', '#b07d3c'); bub = n.ss(n.noise(16, 3, .5), .60, .70); tc = n.mix(bub * .4, tc, '#d2ab72'); c = n.mix(m * .9, c, tc)
    c = n.mix(n.cav(.07, .2, .9) * .5, c, '#3f2a17'); return out(c, n.mf(m, n.clamp(.84 + (fb - .5) * .1 - st * .1), n.clamp(.24 + bub * .2 + n.gr('smudge', .5) * .15)), 0, fl * .0016 * (1 - m) + fb * .0016 + m * (.006 + wr * .004) + n.noise(2.6, 3, .5) * .03 - s * .001, 0)
# double sided: inner skin offset along the smooth normals of each state
def skin(X):
    o = mk('t', X, [tuple(q) for q in F]); n_ = normals(o); bpy.data.objects.remove(o); return n_
NB, NC = skin(B), skin(C); T = .035; nV = len(B); FF = [tuple(q) for q in F] + [tuple(int(a) + nV for a in q[::-1]) for q in F]
ed = {}; 
for i, q in enumerate(F):
    for a, b in zip(q, np.roll(q, -1)): ed.setdefault((min(a, b), max(a, b)), []).append((a, b))
for v in ed.values():
    if len(v) == 1: a, b = v[0]; FF.append((int(b), int(a), int(a) + nV, int(b) + nV))
o = mk('box', np.r_[B, B - NB * T], FF); me = o.data
# unfolded coordinates per vertex and masks
flat = np.zeros((nV, 3)); R0 = RS.copy(); 
ax = np.abs(np.abs(R0) - np.array((H, H, H))); edge = np.zeros(nV)
q = np.sort(np.stack([H - np.abs(R0[:, 0]), H - np.abs(R0[:, 1]), np.minimum(R0[:, 2], np.abs(2.3 - R0[:, 2]))], 1), 1); edge = np.exp(-q[:, 1] / .05)
tape = np.where(np.abs(R0[:, 1]) > H - .02, smst(R0[:, 2], 1.72, 1.80) * (np.abs(R0[:, 0]) < .30), np.where(R0[:, 2] > 2.29, np.abs(R0[:, 0]) < .30, 0)).astype(float)
P1 = np.c_[R0[:, 0], R0[:, 1], R0[:, 2]]; tag(o, 3)
dih = np.zeros(nV); Eg = {}
for i, q_ in enumerate(F):
    for a_, b_ in zip(q_, np.roll(q_, -1)): Eg.setdefault((min(a_, b_), max(a_, b_)), []).append(i)
fn_ = np.cross(C[F[:, 2]] - C[F[:, 0]], C[F[:, 3]] - C[F[:, 1]]); fn_ /= np.maximum(np.linalg.norm(fn_, axis=1, keepdims=True), 1e-9)
for (a_, b_), v in Eg.items():
    if len(v) > 1: t_ = 1 - float(fn_[v[0]] @ fn_[v[1]]); dih[a_] = max(dih[a_], t_); dih[b_] = max(dih[b_], t_)
for nm, a in (('edge', edge), ('fold', smst(dih, .06, .45)), ('fid', np.zeros(nV))): attrf(o, nm, np.r_[a, a])
# tape mask must be sharp: distance to the tape border instead of 0/1
dx = .245 - np.abs(R0[:, 0]); dz = np.where(R0[:, 2] > 2.28, 1, R0[:, 2] - 1.74); tp = np.where((np.abs(R0[:, 1]) > H - .02) | (R0[:, 2] > 2.28), .5 + np.minimum(dx, dz) * 1.0, 0); attrf(o, 'tape', np.clip(np.r_[tp, tp * 0], 0, 1))
a = o.data.attributes['P1']; a.data.foreach_set('vector', np.r_[P1, P1].astype('f').ravel()); o['keepP'] = 1
# uv: each outer face its own square, inside faces small
u = me.uv_layers.new(name='UV'); nF = len(F); off = {i: (i * 3., 0) for i in range(7)}
for i, pl in enumerate(me.polygons):
    f = int(fid[i % nF]) if i < 2 * nF else 8; s = 1. if i < nF else .35
    for l, v in zip(pl.loop_indices, pl.vertices):
        r = R0[v % nV]; f_ = f; uv = {0: (r[0], r[2]), 1: (-r[0], r[2]), 2: (-r[1], r[2]), 3: (r[1], r[2]), 4: (r[0], -r[1]), 5: (r[0], r[1]), 6: (r[0], r[1])}.get(f, (r[0] + r[1], r[2] + (v >= nV) * .03)); u.data[l].uv = (uv[0] * s + f * 5 + (i >= nF) * 50 + (100 if i >= 2 * nF else 0), uv[1] * s)
o['uv'] = 1; k.add(p, o, card, sharp=0, wn=False, dens=1.); low = k.low[-1]['o']
# label: the front face's own quads, lifted .004
X0, X1 = -.72, .40; Z0, Z1 = .52, 1.52; gi = [i for i in range(fr.shape[1]) if X0 - .07 <= RS[fr[0, i], 0] <= X1 + .07]; gj = [j for j in range(fr.shape[0]) if Z0 - .07 <= RS[fr[j, 0], 2] <= Z1 + .07]
ids = fr[np.ix_(gj, gi)]; nj, ni = ids.shape; V = ids.ravel(); lx, lz = RS[V, 0], RS[V, 2]; UVv = np.c_[(lx - lx.min()) / np.ptp(lx), (lz - lz.min()) / np.ptp(lz)]; LF = [(j * ni + i, j * ni + i + 1, (j + 1) * ni + i + 1, (j + 1) * ni + i) for j in range(nj - 1) for i in range(ni - 1)]; log('label', np.ptp(lx), np.ptp(lz))
lb = mk('label', B[V] + NB[V] * .006, LF, [tuple(UVv[i]) for f in LF for i in f]); k.special(p, lb, 'print', sharp=0)
def keys(kk):
    for ob, base, crush in ((bpy.data.objects['bundle_mesh'], np.r_[B, B - NB * T], np.r_[C, C - NC * T]), (bpy.data.objects['bundle_print'], B[V] + NB[V] * .006, C[V] + NC[V] * .010)):
        c = verts(ob); assert len(c) == len(base) and np.abs(c - base).max() < 1e-3, (len(c), len(base)); ob.shape_key_add(name='Basis'); s = ob.shape_key_add(name='crush'); s.data.foreach_set('co', crush.astype('f').ravel()); s.value = 0.
k.keys = keys
def pose(o):
    for m in ('bundle_mesh', 'bundle_print'): o[m].data.shape_keys.key_blocks['crush'].value = float(A.get('crush', 0))
if A.get('crush'): show('bundle', pose=pose, view=(-24, 10))
else: k.finish(view=(-28, 14), close=(Vector((.2, -1.1, 2.1)), .6))
if not A.get('crush'):
    os.replace(PREV + '/bundle.jpg', PREV + '/bundle_0.jpg'); os.replace(PREV + '/bundle_b.jpg', PREV + '/bundle_0b.jpg'); A['crush'] = '1'; show('bundle', pose=pose, view=(-28, 14), close=(Vector((0, -1.2, 1.4)), .75))
