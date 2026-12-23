"""The landscape painter: a blue-grey river pebble with a huge afro and beard of curly wool, wire arms with pebble hands, brush and palette.
painter, arm (his right hand with the brush, at -x; pivot at the shoulder)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *; from curls import wool, woolm
k = Kit('painter', 1024, 2, seed=41); p = k.part('painter'); SH = Vector((-.545, -.16, .80)); ar = k.part('arm', SH); rng = np.random.default_rng(12); R = random.Random(4)
C, RD = np.array((0, 0, .84)), np.array((.61, .47, .84))
def peb(n):
    g = n.noise(2.2, 6, .65); sp = n.noise(60, 5, .75); c = n.mix(g, '#525f68', '#84929a'); c = n.mix(n.ss(sp, .55, .72) * .5, c, '#b4c0c6'); c = n.mix(n.ss(n.noise(85, 3, .7), .58, .7) * .5, c, '#34424d'); v = n.noise(1.2, 5, .6, .9); vein = n.ss(n.abs(v - .47), .013, .002); c = n.mix(vein * .55, c, '#d5dbd9'); v2 = n.ss(n.abs(n.noise(1.9, 4, .6, .5) - .55), .012, .002); c = n.mix(v2 * .20, c, '#c3ccd0'); c = n.mix(n.cav(.12) * .55, c, '#232c33'); c = n.mix(n.ss(n.gr('dust', .5), .2, .9) * .3, c, '#a5a39b')
    return out(c, n.clamp(.42 + (sp - .5) * .25 - vein * .08 + n.gr('smudge', .5) * .1), 0, sp * .0022 + n.noise(9, 4) * .004 - n.ss(n.voro(22), .12, .04) * .003, 0)
o = ico(1, 6, 'pebble'); P = verts(o); ex = 2.25; P *= ((np.abs(P) ** ex).sum(1) ** (-1 / ex))[:, None]; P = P * RD * (1 - .10 * P[:, 2:3]) + C; P += np.stack([fbm(P, 1.1, 2, seed=i + 3) for i in range(3)], 1) * .075; P[:, 2] = np.maximum(P[:, 2], .0 + .10 * smst(np.hypot(P[:, 0], P[:, 1]), .20, .62) ** 2 * (P[:, 2] < .2)); P[:, 2] -= P[:, 2].min(); setverts(o, P); lo = dup(o); dec(lo, 700); k.hi(o, peb); k.add(p, lo, None, high=[o], cage=.02, dist=.05, sharp=0, wn=False, dens=.9)
def surf(x, z):      # y of the pebble front there
    m = np.argmin((P[:, 0] - x) ** 2 + (P[:, 2] - z) ** 2 + (P[:, 1] > 0) * 9); return float(P[m, 1])
bead = flat('#07070a', .06)
for s in (-1, 1): k.add(p, at(ico(.050, 2), (s * .145, surf(s * .145, 1.235) - .018, 1.235)), bead, dens=2., sharp=0)
# hair: curls on two egg shapes, none in front of the face
def egg(n_, c, r):
    i = np.arange(n_) + .5; ph = np.arccos(1 - 2 * i / n_); th = pi * (1 + 5 ** .5) * i; q = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1); n = q / r; n /= np.linalg.norm(n, axis=1, keepdims=True); return q * r + c, n
def inside(X, g=1.0): return (((X - C) / (RD * g)) ** 2).sum(1) < 1
hc, hr = np.array((0, .06, 1.60)), np.array((.80, .68, .56)); H, HN = egg(2300, hc, hr); face = (H[:, 1] < -.05) & (np.abs(H[:, 0]) < .40 + .1 * (H[:, 2] - 1.2)) & (H[:, 2] < 1.52); keep = ~face & ~inside(H, 1.02) & (H[:, 2] > 1.02 + .12 * (H[:, 1] < 0)); H, HN = H[keep], HN[keep]; H += fbm(H, 2.4, 2, seed=2)[:, None] * HN * .07
H2, HN2 = egg(1500, hc, hr * .90); f2 = (H2[:, 1] < -.05) & (np.abs(H2[:, 0]) < .42) & (H2[:, 2] < 1.56); k2 = ~f2 & ~inside(H2, 1.0) & (H2[:, 2] > 1.08); H2, HN2 = H2[k2], HN2[k2]
bc, br = np.array((0, -.27, .80)), np.array((.50, .33, .40)); Bd, BN = egg(1100, bc, br); kb = (Bd[:, 1] < -.10) & ~inside(Bd, .99) & (Bd[:, 2] < 1.13 - .25 * np.abs(Bd[:, 0]) ** 2); Bd, BN = Bd[kb], BN[kb]; lip = np.stack([np.linspace(-.27, .27, 70), np.full(70, -.52), 1.115 - .9 * np.linspace(-.27, .27, 70) ** 2 + rng.normal(size=70) * .025], 1); BL = np.tile([0, -.8, -.3], (70, 1)); side = np.stack([np.repeat([-.50, .50], 45), rng.uniform(-.30, .02, 90), rng.uniform(.86, 1.25, 90)], 1); SN = np.stack([np.sign(side[:, 0]), -.3 + 0 * side[:, 0], 0 * side[:, 0]], 1)
A_, An = np.concatenate([H, H2, Bd, lip, side]), np.concatenate([HN, HN2, BN, BL, SN]); hi = wool(A_, An, rng, R0=(.030, .050), length=(.07, .14), th=(.011, .016), segs=30, sides=5, lean=.7)
Q = verts(hi); dh = 1 - np.minimum(np.linalg.norm((Q - hc) / hr, axis=1), 9); db = 1 - np.linalg.norm((Q - bc) / br, axis=1); attrf(hi, 'deep', smst(np.where(Q[:, 2] > 1.2, dh, np.maximum(db, -.2)), -.03, .13))
sh = []; 
for pt, cc, rr, zmin in ((H, hc, hr, 1.0),): pass
bal = wool(A_[::2], An[::2], rng, R0=(.02, .03), length=(.05, .08), th=(.040, .052), segs=5, sides=6, lean=.3, name='shell'); core = [at(ico(1, 4), tuple(hc), sc=tuple(hr * .93)), at(ico(1, 4), tuple(bc), sc=tuple(br * .92))]
for q in core: apply(q); bake_xf(q)
boo(core[0], box(.80, 1.2, .62, .10, 3, c=(0, -.62, 1.22)));  sh = join([bal] + core); remesh(sh, .030); mod(sh, 'SMOOTH', factor=.5, iterations=2); S_ = verts(sh)
# cut the shell's inside: whatever lies well inside the pebble is hidden
bm_do(sh, lambda b: bmesh.ops.delete(b, geom=[v for v in b.verts if (((np.array(v.co) - C) / (RD * .90)) ** 2).sum() < 1], context='VERTS')); dec(sh, 3300)
for a_ in list(sh.data.attributes):
    if a_.name in ('tt', 'rn', 'P0', 'P1', 'rnd'): sh.data.attributes.remove(a_)
wm = woolm('#3a2010', '#63391d', '#8a5a33'); k.hi(hi, wm); k.add(p, sh, None, high=[hi], cage=.055, dist=.16, sharp=0, wn=False, dens=1.25)
sel = rng.choice(len(H), 46, replace=False); fly = wool(H[sel] * 1. + HN[sel] * .03, HN[sel], rng, R0=(.030, .045), turns=(1.1, 1.6), length=(.08, .12), th=(.012, .015), segs=11, sides=3, lean=.5, name='fly'); attrf(fly, 'deep', np.zeros(len(fly.data.vertices))); k.add(p, fly, wm, sharp=0, wn=False, dens=.8)
bs = rng.choice(len(Bd), 12, replace=False); fly2 = wool(Bd[bs] + BN[bs] * .02, BN[bs], rng, R0=(.025, .035), turns=(1.1, 1.5), length=(.07, .10), th=(.011, .014), segs=11, sides=3, lean=.5, name='fly2'); attrf(fly2, 'deep', np.zeros(len(fly2.data.vertices))); k.add(p, fly2, wm, sharp=0, wn=False, dens=.8)
# wire arms, pebble hands
wire = metal('#57534e', .34, 0, .8, .7, .3, spot=.4)
def hand(pt, loc, rot):
    o = ico(1, 4, 'hand'); q = verts(o); q = q * np.array([.115, .085, .10]); q += normals(o) * (fbm(q, 6, 2, seed=int(loc[0] * 7)) * .02)[:, None]; setverts(o, q); at(o, loc, rot); l_ = dup(o); dec(l_, 130); at(l_, loc, rot); k.hi(o, peb); k.add(pt, l_, None, high=[o], cage=.02, dist=.05, sharp=0, wn=False, dens=1.2)
HL = Vector((-.90, -.42, .92)); HR = Vector((.86, -.40, .78))
def twist(pts, r=.017):      # two wires twisted together
    q = smoothpath(pts, 6); L_ = len(q); o = []
    for f in (0, pi): o.append([a + Vector((0, cos(f + i * .9), sin(f + i * .9))) * r * .9 for i, a in enumerate(q)])
    return [tube(a, r, 5) for a in o]
for o in twist([SH + Vector((.10, .02, .02)), SH + Vector((-.06, -.02, .0)), SH + Vector((-.20, -.08, -.10)), HL + Vector((.03, .02, -.03))]): k.add(ar, o, wire, sharp=0, dens=.8)
for o in twist([(.46, -.12, .80), (.60, -.16, .80), (.74, -.24, .70), HR + Vector((-.03, .02, -.02))]): k.add(p, o, wire, sharp=0, dens=.8)
hand(ar, tuple(HL), (.3, .2, 0)); hand(p, tuple(HR), (.2, -.4, 0))
# brush, upright and leaning out
bx = Euler((radians(14), radians(-14), 0)); BP = HL + Vector((-.005, -.085, 0)); bq = lambda o: at(o, BP, bx)
k.add(ar, bq(lathe(rp([(0, -.40), (.016, -.39, .01), (.032, -.20, .1), (.024, .05, .1), (.030, .26, .05), (.030, .28), (0, .28)], n=2), 12)), wood('teak_veneer', 1.2, rough=.3, tint='#8a3a20', tfac=.7, wear=.6), dens=1.1)
fl = lathe(rp([(0, .26), (.034, .26), (.036, .29, .005), (.034, .33, .005), (.040, .43), (0, .43)], n=1), 14); deform(fl, lambda v: Vector((v.x * (1 + .5 * smst(v.z, .30, .43)), v.y * (1 - .35 * smst(v.z, .30, .43)), v.z))); k.add(ar, bq(fl), metal('#b9b6ae', .22, .3, .6, .7, .2), dens=1.3)
bris = lathe([(.0, .42), (.040, .42), (.052, .50), (.054, .58), (.040, .66), (.018, .70), (0, .71)], 48); sub(bris, 2); deform(bris, lambda v: Vector((v.x * 1.55, v.y * .72, v.z))); sculpt(bris, lambda q, n_: (np.abs(np.sin(np.arctan2(q[:, 1] * 2, q[:, 0]) * 19 + 3 * pn(q * 8, 4))) - .5) * .008 + smst(q[:, 2], .52, .58) * (.012 + .014 * fbm(q, 14, 3, seed=6)))
def brist(n): x, y, z = n.L(); s_ = n.noise((90, 90, 7), 4, .7); c = n.mix(s_, '#6b4a28', '#c9a066'); pa = n.ss(z + (n.noise(16, 4, .7) - .5) * .10, .545, .56); bl = n.mix(n.noise(9, 4), '#1c4f94', '#3f7fc4'); return out(n.mix(pa, c, bl), n.mf(pa, .75, .22), 0, s_ * .004 * (1 - pa * .6), 0)
lb = dup(bris); dec(lb, 170); bq(bris); bq(lb); k.hi(bris, brist); k.add(ar, lb, None, high=[bris], cage=.03, dist=.07, sharp=0, wn=False, dens=1.4)
# palette
out_ = rpoly([(-.33, -.10, .18), (-.20, -.27, .16), (.12, -.29, .2), (.36, -.12, .2), (.36, .14, .2), (.10, .28, .2), (-.14, .26, .12), (-.17, .10, .07), (-.33, .10, .1)], .1, 5); pal = prism(out_, .028, .007, 1, holes=[]); PL = Matrix.Translation(HR + Vector((.10, -.115, .10))) @ Euler((radians(62), radians(8), radians(14))).to_matrix().to_4x4() @ Matrix.Translation((.16, .02, 0))
def palm(n): d = wood('ash_veneer', .9, tint='#c08a50', tfac=.6, rough=.4, wear=.2)(n); x, y, z = n.L(); sm = 0; c = d['color']; st = n.ss(n.noise(5, 5, .7, 1.), .60, .72); c = n.mix(st * .55, c, n.ramp(n.noise(2.2, 2), [(.35, '#3c6a9c'), (.5, '#c9b87a'), (.62, '#9c4638')])); hol = n.ss(n.m('SQRT', (x + .20) * (x + .20) + (y + .03) * (y + .03)), .052, .046); c = n.mix(hol, c, '#120a06'); d['color'] = c; return d
pal.data.transform(PL) if False else None; tag(pal); pal.matrix_world = PL; k.add(p, pal, palm, dens=1.2)
cols = ('#d9a413', '#b81f22', '#1d4fa3', '#1f7a3c', '#5b3318', '#e9e3d2')
for i, c in enumerate(cols):
    a = radians(150 - i * 52); x, y = .235 * cos(a) + .06, .175 * sin(a) + .0; s_ = R.uniform(.052, .066); b_ = ico(1, 5, 'dab'); q = verts(b_); an = np.arctan2(q[:, 1], q[:, 0]); r_ = np.hypot(q[:, 0], q[:, 1]); q[:, 2] = np.maximum(q[:, 2], -.08); sw = np.sin(an * 2 + r_ * 9 + i * 2); h_ = .55 * np.maximum(q[:, 2], 0) * (1 + .35 * sw * smst(r_, .1, .5)) + .35 * np.exp(-(r_ / .22) ** 2) * (q[:, 2] > 0); q[:, 2] = np.where(q[:, 2] > 0, h_, 0); q[:, :2] *= (1 + .16 * pn(np.c_[np.cos(an) * 1.5, np.sin(an) * 1.5, an * 0], i + 3))[:, None]; q += np.stack([fbm(q, 3, 3, seed=i * 3 + j) for j in range(3)], 1) * .06; q *= s_; q[:, 0] += .25 * q[:, 2]; setverts(b_, q)
    l_ = dup(b_); dec(l_, 100); [setattr(o, 'matrix_world', PL @ Matrix.Translation((x, y, .027))) for o in (b_, l_)]; k.hi(b_, (lambda c: lambda n: out(n.mix(n.noise(14, 4, .6), n.hsv(c, .5, 1, .85), n.hsv(c, .5, .92, 1.12)), .20, 0, n.noise(40, 3) * .0015, 0))(c)); k.add(p, l_, None, high=[b_], cage=.02, dist=.05, sharp=0, wn=False, dens=1.4)
k.finish(view=(-14, 6), close=(Vector((0, -.4, 1.25)), .5), close2=(Vector((.85, -.5, .85)), .42), margin=.003)
