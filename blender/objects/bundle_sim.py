"""Cardboard box pushed from 2.3 to 35 % of its width between two plates: an XPBD shell with stiff stretch, weak plastic folds and an air cushion.
Same mesh before and after -> blender/build/tmp/bundle.npz (runs without Blender: uv run --no-project --with numpy python -I blender/objects/bundle_sim.py)"""
import numpy as np, os, sys, time
VAR = int(sys.argv[1]) if len(sys.argv) > 1 else 0; FA, FP, BP, SD = [(.20, -.9, 2., 21), (.14, .6, 1., 8), (.12, 1.6, 2., 33), (.17, -.2, -.6, 5)][VAR]
HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time(); S = 2.3; H = S / 2; n = 18; R = np.random.default_rng(3); g = np.linspace(-H, H, n + 1); V = {}; P = []; F = []; FID = []
def vid(p):
    k = tuple(np.round(p, 4)); 
    if k not in V: V[k] = len(P); P.append(p)
    return V[k]
def face(o, a, b, na, nb, fid, la=S, lb=S, uniq=None):
    ids = [[vid(np.array(o) + np.array(a) * la * i / na + np.array(b) * lb * j / nb + (0 if uniq is None else 0)) for i in range(na + 1)] for j in range(nb + 1)]
    for j in range(nb):
        for i in range(na): F.append((ids[j][i], ids[j][i + 1], ids[j + 1][i + 1], ids[j + 1][i])); FID.append(fid)
    return np.array(ids)
fr = face((-H, -H, 0), (1, 0, 0), (0, 0, 1), n, n, 0); bk_ = face((H, H, 0), (-1, 0, 0), (0, 0, 1), n, n, 1); lf = face((-H, H, 0), (0, -1, 0), (0, 0, 1), n, n, 2); rt = face((H, -H, 0), (0, 1, 0), (0, 0, 1), n, n, 3); bt = face((-H, H, 0), (1, 0, 0), (0, -1, 0), n, n, 4)
# flaps hinge on the left and right top edges and meet at x = 0: two sheets, not welded there nor to front and back
m = n // 2
def flap(s, fid):
    ids = np.zeros((m + 1, n + 1), int)
    for j in range(m + 1):
        for i in range(n + 1):
            y = -H + S * i / n
            if j == 0: ids[j, i] = vid(np.array((s * H, y, S)))
            else: ids[j, i] = len(P); P.append(np.array((s * (H - (H - .004) * j / m), np.clip(y, -H + .006, H - .006), S + .012 * min(1, j) + .006 * np.sin(np.pi * i / n) * j / m)))
    for j in range(m):
        for i in range(n):
            q = (ids[j, i], ids[j, i + 1], ids[j + 1, i + 1], ids[j + 1, i]); F.append(q if s > 0 else q[::-1]); FID.append(fid)
    return ids
f1 = flap(1, 5); f2 = flap(-1, 6); P = np.array(P, float); F = np.array(F); FID = np.array(FID)
nV = len(P); nb_walls = fr.max() + 1
# a used box: walls bulge a little already
rest = P.copy(); C = np.array((0, 0, S / 2)); 
def bulge(p):
    q = p.copy(); u = p[:, 0] / H; v = p[:, 1] / H; w = (p[:, 2] - H) / H; b = .055
    q[:, 1] += np.where(np.abs(np.abs(v) - 1) < 1e-3, np.sign(v) * b * (1 - u ** 2) * (1 - w ** 2) , 0) * (np.abs(w) < .999); q[:, 0] += np.where(np.abs(np.abs(u) - 1) < 1e-3, np.sign(u) * b * .6 * (1 - v ** 2) * (1 - w ** 2), 0) * (np.abs(w) < .999); return q
base = bulge(P)
# constraints: edges, both diagonals (shear), bend = distance across a shared edge
E = {}; 
def add(a, b, k):
    e = (min(a, b), max(a, b)); 
    if e not in E: E[e] = k
for q in F:
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)): add(q[a], q[b], 0)
    add(q[0], q[2], 1); add(q[1], q[3], 1)
nbr = {}
for grid in (fr, bk_, lf, rt, bt, f1, f2):
    A = grid; 
    for a, b in zip(A[:, :-2].ravel(), A[:, 2:].ravel()): add(a, b, 2)
    for a, b in zip(A[:-2].ravel(), A[2:].ravel()): add(a, b, 2)
e = np.array(list(E)); kind = np.array(list(E.values())); L0 = np.linalg.norm(rest[e[:, 0]] - rest[e[:, 1]], axis=1); L = L0.copy(); stiff = np.array([1., .55, .055])[kind]
deg = np.zeros(nV); np.add.at(deg, e.ravel(), np.repeat(stiff > .3, 2) * 1. + np.repeat(stiff <= .3, 2) * .25)
wall = np.concatenate([lf.ravel(), rt.ravel()]); X = base + R.normal(0, .004, base.shape); u_ = P[:, 0] / H; w_ = P[:, 2] / H - 1; X[:, 1] += np.where(np.abs(np.abs(P[:, 1]) - H) < 1e-3, np.sign(P[:, 1]) * np.cos(u_ * np.pi / 2) * np.where(P[:, 1] < 0, FA * np.sin(2.6 * w_ + 1.5 * u_ + FP), .15 * np.sin(-2.9 * w_ + 1.1 * u_ + BP)), 0); Xp = X.copy()
isf = np.zeros(nV, bool); isf[f1[1:].ravel()] = True; isf[f2[1:].ravel()] = True; X[isf, 2] += .10 * (1 - np.abs(X[isf, 0]) / H); Xp = X.copy()
tri = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); boxtri = np.concatenate([(FID < 5), (FID < 5)]); STEPS = 520; YL = 1.40; W1 = .35 * S / 2; low = fr.min()
wr = (R.random(3), R.random(3))
for st in range(STEPS):
    t = min(1, st / (STEPS * .82)); t = t * t * (3 - 2 * t); hw = H + .03 + (W1 - H - .03) * t; v = (X - Xp) * .93; v[:, 2] -= .00035; Xp = X.copy(); X = X + v
    # air / contents push outwards on the walls
    a, b, c = X[tri[:, 0]], X[tri[:, 1]], X[tri[:, 2]]; N = np.cross(b - a, c - a) / 2; vol = (np.einsum('ij,ij->i', a - C, N)[boxtri]).sum() / 3 * 1.0; pr = np.clip((5.0 - vol) * .0022, 0, .006) + .0004; f = np.zeros_like(X); w = np.where(boxtri, 1., .55 * (t < .9))[:, None]
    for q in range(3): np.add.at(f, tri[:, q], N * w / 3)
    X = X + f / .0163 * pr; X[isf, 2] += .0011 * (t < .85)
    for it in range(14):
        d = X[e[:, 1]] - X[e[:, 0]]; l = np.linalg.norm(d, axis=1) + 1e-9; s = stiff * np.where(kind == 2, (l < L) * 1., 1.); c_ = (d / l[:, None]) * ((l - L) * s * .5)[:, None]; D = np.zeros_like(X); np.add.at(D, e[:, 0], c_); np.add.at(D, e[:, 1], -c_); X = X + D / np.maximum(deg, 1)[:, None] * 3.1
        hz = hw + (.17 * t) * np.clip(1 - X[:, 2] / 1.05, 0, 1) ** 1.3 + .10 * t * np.clip((X[:, 2] - 2.35) / .5, 0, 1); X[:, 0] = np.clip(X[:, 0], -hz, hz); X[:, 2] = np.maximum(X[:, 2], .0); X[:, 1] = np.where(np.abs(X[:, 1]) > YL, X[:, 1] - (X[:, 1] - np.sign(X[:, 1]) * YL) * .12, X[:, 1])
    # plastic folds: springs across a sharp fold forget
    l = np.linalg.norm(X[e[:, 1]] - X[e[:, 0]], axis=1); pl = (kind == 2) & (l < L * .90); L = np.where(pl, L + (l - L) * .16, L)
    # crude self collision between front/back walls and the flaps on a hash of points
    if st % 2 == 0 and t > .2:
        k = np.floor(X / .10).astype(int); key = k[:, 0] * 73856093 ^ k[:, 1] * 19349663 ^ k[:, 2] * 83492791; o = np.argsort(key); ks = key[o]
        for sh in range(1, 7):
            a, b = o[:-sh], o[sh:]; same = ks[:-sh] == ks[sh:]; a, b = a[same], b[same]; far = np.linalg.norm(rest[a] - rest[b], axis=1) > .3; a, b = a[far], b[far]; d = X[b] - X[a]; l = np.linalg.norm(d, axis=1) + 1e-9; h = np.clip(.09 - l, 0, None) * .5; c_ = d / l[:, None] * h[:, None]; np.add.at(X, a, -c_ * .35); np.add.at(X, b, c_ * .35)
    if st % 100 == 0: print(st, f'{time.time() - T0:.1f}s hw {hw:.2f} vol {vol:.2f}', X.min(0).round(2), X.max(0).round(2), flush=True)
ad = [set() for _ in range(nV)]
for (a, b), k_ in zip(e, kind):
    if k_ == 0: ad[a].add(b); ad[b].add(a)
crease = np.zeros(nV)
for _ in range(2):
    M = np.array([X[list(q)].mean(0) for q in ad]); d = np.linalg.norm(M - X, axis=1); w = np.clip((d - .020) / .03, 0, 1)[:, None] * .7 + .04; X = X + (M - X) * w; X[:, 2] -= X[:, 2].min()
print('end', X.min(0).round(2), X.max(0).round(2), 'stretch', np.percentile(np.linalg.norm(X[e[:, 1]] - X[e[:, 0]], axis=1)[kind == 0] / L0[kind == 0], [1, 50, 99]).round(3), f'{time.time() - T0:.1f}s')
np.savez(HERE + f'/../build/tmp/bundle{VAR}.npz', base=base, crush=X, F=F, fid=FID, rest=rest, fr=fr)
