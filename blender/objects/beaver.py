"""A flocked museum miniature of a beaver, on its back in a pink vinyl pool ring, sunglasses on. ring, beaver."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('beaver', 1024, 2, seed=29); rg = k.part('ring'); bv = k.part('beaver'); rng = np.random.default_rng(5); R = random.Random(9)
# ───────── ring: inflated vinyl torus, two welded seams, puckers at the welds, valve
RM, RT = 1.0, .40; NU, NV = 420, 90; u = np.linspace(0, tau, NU, endpoint=False); v = np.linspace(0, tau, NV, endpoint=False); U_, V_ = np.meshgrid(u, v, indexing='ij'); U_, V_ = U_.ravel(), V_.ravel()
def ringP(U_, V_, detail=True):
    pk = np.abs(np.sin(U_ * 27 + 1.4 * np.sin(U_ * 5))) ** .7; ds = np.minimum(np.abs(np.angle(np.exp(1j * (V_ - pi)))), np.abs(np.angle(np.exp(1j * V_)))); w = np.exp(-(ds / .42) ** 1.3); r = RT * (1 - .10 * w) ; inner = smst(np.cos(V_), .2, -.9)
    if detail: r = r + (pk - .55) * .035 * np.exp(-(ds / .30) ** 1.4) * (.35 + .9 * inner) + .006 * np.sin(U_ * 9) * inner - .012 * np.exp(-(ds / .025) ** 2)
    c, s = np.cos(V_), np.sin(V_); x = RM + r * np.sign(c) * np.abs(c) ** .93; z = r * np.sign(s) * np.abs(s) ** .95 * .92; z = np.maximum(z, -RT * .84); return np.c_[x * np.cos(U_), x * np.sin(U_), z + RT * .84]
def grid(nu, nv, det):
    a, b = np.meshgrid(np.linspace(0, tau, nu, endpoint=False), np.linspace(0, tau, nv, endpoint=False), indexing='ij'); X = ringP(a.ravel(), b.ravel(), det); F = [(i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + (j + 1) % nv, i * nv + (j + 1) % nv) for i in range(nu) for j in range(nv)]; return a.ravel(), b.ravel(), X, F
ga, gb, X, F = grid(NU, NV, True); X += np.stack([fbm(X, 1.4, 2, seed=i) for i in range(3)], 1) * .02; hi = outward(mk('ring', X, F)); attrf(hi, 'v', gb); attrf(hi, 'u', ga)
ga, gb, X, F = grid(72, 18, False); X += np.stack([fbm(X, 1.4, 2, seed=i) for i in range(3)], 1) * .02; lo = mk('ringlo', X, F, [(q_[0], q_[1]) for f in F for q_ in [((lambda i, j: ((i if not (f[0] // 18 == 71 and i == 0) else 72) / 72 * tau * 1.0, (j if not (f[0] % 18 == 17 and j == 0) else 18) / 18 * tau * RT)))(idx // 18, idx % 18) for idx in f]])
def vinyl(n):
    v_, u_ = n.attr('v', 'Fac'), n.attr('u', 'Fac'); g = n.noise(1.2, 4, .6); c = n.mix(g, '#d61f78', '#ec3f95'); c = n.mix(n.cav(.10, .1, .8) * .45, c, '#7d0c43'); sd = n.max(n.ss(n.abs(v_ - pi), .034, .026), n.max(n.ss(v_, .034, .026), n.ss(tau - v_, .034, .026))); c = n.mix(sd * .5, c, '#f6a3c8'); st = n.ss(n.abs(n.m('FRACT', u_ / tau * 6) - .5), .462, .470); up = n.ss(n.up(), -.3, .1); c = n.mix(st * .85 * up, c, n.mix(g, '#f0dfe4', '#fbf2f3')); du = n.gr('dust', .4) + n.ss(n.up(), .5, 1) * n.ss(n.noise(5, 6, .7), .5, .8) * .4; c = n.mix(du * .25, c, '#e9cdd6'); s_ = n.gr('scratch', .35)
    return out(c, n.clamp(.11 + n.gr('smudge', .4) * .26 + du * .2 + s_ * .1), 0, sd * -.004 + n.sin(u_ * 900) * sd * .001 + n.noise(7, 3) * .002, 0)
k.hi(hi, vinyl); k.add(rg, lo, None, high=[hi], cage=.05, dist=.12, sharp=0, wn=False, dens=.8)
va = radians(-118); vp = Vector((1.31 * cos(va), 1.31 * sin(va), .52)); vn = Vector((cos(va) * .8, sin(va) * .8, .6)).normalized(); q = Vector((0, 0, 1)).rotation_difference(vn).to_matrix().to_4x4()
for pr in (rp([(0, -.02), (.085, -.01), (.085, .008, .004), (.045, .014, .004), (.034, .02), (.032, .075, .004), (0, .075)], n=1), rp([(0, .07), (.040, .07), (.042, .095, .006), (0, .10)], n=1)): o = lathe(pr, 16); o.data.transform(q); k.add(rg, at(o, vp), plastic('#f3c3d6', .25, .0005, dust=.2), dens=1.3)
# ───────── beaver, modelled upright (head up, belly to -Y), then laid back
def ell(c, r, rot=(0, 0, 0)): o = ico(1, 4); o.data.transform(Matrix.Translation(c) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*r, 1))); return o
def cap(a, b, r0, r1, n=7): a, b = Vector(a), Vector(b); return [ell(a.lerp(b, t), (r0 + (r1 - r0) * t,) * 3) for t in np.linspace(0, 1, n)]
parts = [ell((0, -.03, .40), (.41, .35, .43)), ell((0, .0, .78), (.31, .27, .36)), ell((0, -.10, .52), (.33, .32, .36)), ell((0, .0, 1.06), (.24, .23, .22)), ell((0, -.03, 1.25), (.255, .27, .225)), ell((0, -.23, 1.17), (.155, .17, .118)), ell((0, -.33, 1.20), (.095, .10, .075))]
for s in (-1, 1):
    parts += [ell((s * .115, -.20, 1.12), (.115, .13, .10)), ell((s * .072, -.335, 1.145), (.072, .075, .062)), ell((s * .205, .05, 1.42), (.070, .038, .072), (0, s * .3, 0))] + cap((s * .24, .02, .92), (s * .60, .10, 1.13), .125, .090) + cap((s * .60, .10, 1.13), (s * .26, .22, 1.30), .088, .075) + [ell((s * .29, -.17, .22), (.19, .25, .19), (.3, 0, s * -.3))] + cap((s * .31, -.28, .16), (s * .30, -.42, .10), .115, .080, 4)
body = join(parts); 'uv' in body and body.__delitem__('uv'); remesh(body, .021); mod(body, 'SMOOTH', factor=.6, iterations=12)
def flow(P):      # which way the fur lies: down the body, out over the arms, back over the face
    f = np.tile(np.array([0, .12, -1.]), (len(P), 1)); arm = smst(np.abs(P[:, 0]), .30, .42) * (P[:, 2] > .8); f = f * (1 - arm)[:, None] + np.c_[np.sign(P[:, 0]) * .9, 0 * arm, .3 + 0 * arm] * arm[:, None]; hd_ = smst(P[:, 2], 1.02, 1.14) * (np.abs(P[:, 0]) < .3); f = f * (1 - hd_)[:, None] + np.c_[P[:, 0] * 2.5, .9 + 0 * hd_, (P[:, 2] - 1.2) * 1.5 - .1] * hd_[:, None]; return f
def fur(P, N_):
    f = flow(P); f -= (f * N_).sum(1, keepdims=True) * N_; f /= np.linalg.norm(f, axis=1, keepdims=True) + 1e-6; b = np.cross(N_, f); w = np.stack([fbm(P, 5, 2, seed=i) for i in range(3)], 1) * .05; Q = P + w; al, ac = (Q * f).sum(1), (Q * b).sum(1); an_ = (Q * N_).sum(1)
    tuft = pn(np.c_[ac * 17, al * 3.6, an_ * 6], 3) * .5 + pn(np.c_[ac * 34, al * 6, an_ * 9], 4) * .3; muz = smst(-P[:, 1], .20, .32) * (P[:, 2] > 1.02); return tuft * .020 * (1 - .75 * muz) + fbm(P, 3, 2, seed=8) * .012
sculpt(body, fur); Pb = verts(body); f_ = flow(Pb); Nb = normals(body); f_ -= (f_ * Nb).sum(1, keepdims=True) * Nb; f_ /= np.linalg.norm(f_, axis=1, keepdims=True) + 1e-6; bb = np.cross(Nb, f_)
for nm, a in (('fx', (Pb * bb).sum(1)), ('fy', (Pb * f_).sum(1))): attrf(body, nm, a)
convex(body, 8)
def furm(n):
    x, y, z = n.L(); cv = n.attr('cvx', 'Fac'); a, l = n.attr('fx', 'Fac'), n.attr('fy', 'Fac'); wob = n.noise(9, 3) * .05; st = n.noise(1, 3, .7, v=n.xyz((a + wob) * 150, l * 16, 0)); st2 = n.noise(1, 3, .6, v=n.xyz((a + wob) * 60, l * 8, 3)); belly = n.ss(y, .02, -.26) * n.ss(z, 1.0, .75) * n.ss(n.abs(x), .34, .16); muz = n.ss(y, -.24, -.34) * n.ss(z, 1.0, 1.06) * n.ss(z, 1.26, 1.2)
    c = n.mix(st2, '#4a2b17', '#7d5130'); c = n.mix(belly * .75, c, n.mix(st2, '#81603f', '#b18e64')); c = n.mix(muz * .7, c, n.mix(st2, '#7f6044', '#a98a68')); c = n.mix(n.ss(st, .48, .78) * .7, c, n.mix(belly, '#a87a4d', '#cdb088')); c = n.mix(n.ss(st, .48, .25) * .65, c, '#2a170b'); c = n.mix(n.ss(-cv, .1, 1.1) * .55, c, '#241208'); c = n.mix(n.cav(.12, .15, .9) * .6, c, '#1d0f07'); ear = n.ss(z, 1.40, 1.43) * n.ss(y, .03, .015); c = n.mix(ear * .5, c, '#5a3a2c'); return out(c, n.clamp(.80 - st * .12), 0, st * .010 + st2 * .008, 0)
LAY = Matrix.Translation((-.18, .26, .56)) @ Matrix.Rotation(radians(38), 4, 'Z') @ Matrix.Rotation(radians(-56), 4, 'X') @ Matrix.Translation((0, .10, -.42))
def put(o): tag(o); o.matrix_world = LAY @ o.matrix_world; return o
lo = dup(body); dec(lo, 2500); 
# loose hair tips for the outline: three-sided spikes lying along the fur
sel = rng.choice(len(Pb), 6000, replace=False); sel = [i for i in sel if not (Pb[i, 1] < -.24 and Pb[i, 2] > 1.02) and Pb[i, 2] > .12 and not (Pb[i, 1] < .0 and abs(Pb[i, 0]) < .32 and Pb[i, 2] < 1.04)][:460]; Vs, Fs, Us = [], [], []; vr = rng.random(len(sel))
for j, i in enumerate(sel):
    o_, d, w = Pb[i], f_[i] * .62 + Nb[i] * rng.uniform(.35, .7) + rng.normal(size=3) * .12, bb[i]; d /= np.linalg.norm(d); L_ = rng.uniform(.045, .085); b = len(Vs); Vs += [o_ - Nb[i] * .012 + w * .011, o_ - Nb[i] * .012 - w * .011, o_ + Nb[i] * .010 + f_[i] * -.004, o_ + d * L_]; Fs += [(b, b + 2, b + 3), (b + 2, b + 1, b + 3), (b + 1, b, b + 3)]; k_ = 200 + (j % 24) * .05; Us += [(k_, 0), (k_ + .012, 0), (k_ + .006, .07), (k_ + .012, 0), (k_ + .024, 0), (k_ + .018, .07), (k_ + .024, 0), (k_ + .036, 0), (k_ + .03, .07)]
sp = mk('tips', Vs, Fs, Us); attrf(sp, 'tip', np.tile([0, 0, 0, 1.], len(sel))); attrf(sp, 'rv', np.repeat(vr, 4))
def tipm(n): t = n.attr('tip', 'Fac'); c = n.mix(n.attr('rv', 'Fac'), '#5f3c22', '#8d6239'); c = n.mix(t, c, n.hsv(c, .5, .9, 1.35)); return out(c, .8, 0, None, 0)      # same brown as the coat they grow from
k.hi(put(body), furm); k.add(bv, put(lo), None, high=[body], cage=.035, dist=.10, sharp=0, wn=False, dens=1.5); k.add(bv, put(sp), tipm, sharp=0, wn=False)
# nose, teeth, whiskers
def add(o, f, **kw): k.add(bv, put(o), f, **kw)
o = ico(1, 4, 'nose'); q_ = verts(o); q_ *= np.array([.068, .042, .046]) * (1 - .25 * smst(-q_[:, 2:3], 0, 1)); q_[:, 1] += .020 * np.exp(-((np.abs(q_[:, 0]) - .032) / .012) ** 2 - ((q_[:, 2] + .006) / .012) ** 2); setverts(o, q_ + np.array([0, -.425, 1.232])); dec(o, 160); add(o, lambda n: out(n.mix(n.noise(20, 4), '#15100e', '#2c221e'), .22, 0, n.voro(60) * .003, 0), sharp=0, dens=2.2)
for s in (-1, 1): add(box(.040, .020, .085, .008, 2, c=(s * .0215, -.392, 1.055)), lambda n: out(n.mix(n.noise(18, 4), '#d9a65a', '#ecd6a4'), .25, 0, None), dens=2)
add(ell((0, -.355, 1.095), (.055, .03, .022)) if False else ico(.001, 1, c=(0, -.3, 1.1)), flat('#1a0c08'), dens=.1)
for i in range(10): s = -1 if i % 2 else 1; a = R.uniform(-.5, .4); b_ = Vector((s * .085, -.375, 1.155 + R.uniform(-.02, .03))); e = b_ + Vector((s * R.uniform(.20, .28), R.uniform(-.06, .05), a * .18)); add(tube([b_, b_.lerp(e, .5) + Vector((0, -.01, .012)), e], [.0032, .0026, .001], 3), flat('#d8cbb8', .4), sharp=0, wn=False, dens=.5)
# sunglasses
fr = plastic('#e0318a', .16, .0003, .5, .5, .2, .3, .2, '#5a1035'); GZ_, GY = 1.315, -.268
for s in (-1, 1):
    ot = rpoly([(-.112, .058), (.112, .072), (.105, -.030), (.045, -.078), (-.055, -.070), (-.108, -.018)] if s > 0 else [(.112, .058), (.108, -.018), (.055, -.070), (-.045, -.078), (-.105, -.030), (-.112, .072)], .032, 3); cx = s * .125; In = [(x * .78, y * .74) for x, y in ot]; rm = prism(ot, .030, .007, 2, holes=[In]); ln = prism(In, .012, 0, z=.008); M = Matrix.Translation((cx, GY - .010, GZ_)) @ Euler((pi / 2 - .12, 0, s * .16)).to_matrix().to_4x4()
    for o, f in ((rm, fr), (ln, lambda n: out(n.mix(n.ss(n.L()[1], -.06, .06), '#22161c', '#08070a'), n.clamp(.05 + n.gr('smudge', 1.) * .16 + n.gr('dust', .8) * .2), 0, None, 0))): o.data.transform(M); bake_xf(o); o.data['x'] = 1; add(o, f, dens=1.8)
    add(sweep(smoothpath([(s * .228, GY + .03, GZ_ + .035), (s * .262, -.14, GZ_ + .045), (s * .262, .0, GZ_ + .040), (s * .235, .10, GZ_ + .0)], 3), [(-.008, -.018), (.008, -.018), (.008, .018), (-.008, .018)]), fr, dens=1.2)
add(sweep(smoothpath([(-.030, GY - .028, GZ_ + .012), (0, GY - .036, GZ_ + .030), (.030, GY - .028, GZ_ + .012)], 3), circ(.013, 6)), fr, dens=1.8, sharp=0)
# hind feet: soles to the viewer, five webbed toes with nails; hands stay behind the head
def sole(n): x, y, z = n.L(); cr = n.ss(n.voro(26, 'DISTANCE_TO_EDGE'), .06, .0); c = n.mix(n.noise(9, 5, .6), '#2f211b', '#544035'); c = n.mix(cr * .5, c, '#17100c'); c = n.mix(n.cav(.06) * .5, c, '#120b08'); return out(c, .55, 0, n.noise(30, 4, .7) * .003 - cr * .003, 0)
for s in (-1, 1):
    b_ = Vector((s * .30, -.47, .10)); pr = [ell((0, 0, .02), (.080, .045, .11))]; 
    for i in range(5): a = (i - 2) * .30; e = Vector((sin(a) * .235, -.005, .05 + cos(a) * .235)); pr += [ell(Vector((0, 0, .05)).lerp(e, t), (.032 - .006 * t, .030 - .006 * t, .032)) for t in (.45, .7, .92, 1.05)]
    web = [ell((0, .008, .15), (.155, .016, .115))]; ft = join(pr + web); 'uv' in ft and ft.__delitem__('uv'); remesh(ft, .012); mod(ft, 'SMOOTH', factor=.5, iterations=5); sculpt(ft, lambda P, N_: fbm(P, 20, 3, .6, 3) * .005); fl = dup(ft); dec(fl, 330); M = Matrix.Translation(b_) @ Euler((radians(-12), radians(s * 16), radians(s * -14))).to_matrix().to_4x4()
    for o in (ft, fl): o.data.transform(M)
    k.hi(put(ft), sole); k.add(bv, put(fl), None, high=[ft], cage=.02, dist=.06, sharp=0, wn=False, dens=1.4)
    for i in range(5): a = (i - 2) * .30; o = lathe([(.012, 0), (.009, .022), (0, .045)], 6); o.data.transform(M @ Matrix.Translation((sin(a) * .262, -.004, .05 + cos(a) * .262)) @ Euler((-.25, a, 0)).to_matrix().to_4x4()); add(o, flat('#1a1210', .3), sharp=0, dens=1.4)
# tail: flat scaly paddle over the front of the ring (world space)
TP = [Vector(q) for q in ((.26, -.18, .52), (.42, -.42, .66), (.62, -.76, .775), (.80, -1.06, .70), (.92, -1.27, .47), (.985, -1.38, .26))]; pth = smoothpath(TP, 12); n_ = len(pth); wd = [.085 + .175 * sin(pi * min(1, .10 + .86 * i / (n_ - 1))) ** .75 for i in range(n_)]; wd[-1] = .10
def tail(m_, step): sec = [(cos(t) * 1., sin(t) * (.15 + .05 * abs(cos(t)))) for t in np.linspace(0, tau, m_, endpoint=False)]; return sweep(pth[::step], sec, 'tail', scale=[(w, max(w, .14) * (1.15 - .5 * i * step / n_)) for i, w in enumerate(wd[::step])], up=(0, 0, 1))
th = tail(48, 1); sub(th, 2)
arr = np.array([tuple(q) for q in pth]); 
def scal(P, N_): i = np.argmin(((P[:, None] - arr[None]) ** 2).sum(2), 1); L_ = i / n_ * 1.55; T_ = np.gradient(arr, axis=0)[i]; T_ /= np.linalg.norm(T_, axis=1, keepdims=True); d = P - arr[i]; L_ = L_ + (d * T_).sum(1); sd = np.cross(T_, [0, 0, 1.]); sd /= np.linalg.norm(sd, axis=1, keepdims=True); W_ = (d * sd).sum(1); a_, b__ = L_ * 11 + W_ * 9, L_ * 11 - W_ * 9; g = np.minimum(np.abs(a_ % 1 - .5), np.abs(b__ % 1 - .5)); attrf(th, 'sc', smst(np.abs(np.minimum(np.abs((a_ % 1) - .5) * -1 + .5, np.abs((b__ % 1) - .5) * -1 + .5)), .02, .16)); h_ = smst(np.minimum(.5 - np.abs(a_ % 1 - .5), .5 - np.abs(b__ % 1 - .5)), .0, .22); return (h_ - .7) * .016 + fbm(P, 3, 3, seed=3) * .012
sculpt(th, scal)
def tailm(n): s_ = n.attr('sc', 'Fac'); c = n.mix(n.noise(7, 5, .65), '#33261f', '#5a463a'); c = n.mix(n.ss(s_, .7, .1) * .7, c, '#150e0b'); c = n.mix(n.gr('dust', .5) * .4, c, '#9a8877'); return out(c, n.clamp(.42 + n.gr('smudge', .5) * .2), 0, n.noise(45, 4, .7) * .003, 0)
tl = tail(14, 5); k.hi(th, tailm); k.add(bv, tl, None, high=[th], cage=.035, dist=.10, sharp=0, wn=False, dens=1.3)
k.finish(view=(-12, 17), close=(Vector((-.55, .35, 1.05)), .48), close2=(Vector((.6, -.9, .6)), .55), margin=.003)
