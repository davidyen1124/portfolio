"""A fresh bunch of enoki on its root plug, tied with a red band, paper tag (print)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('enoki', 1024, 2, seed=30); p = k.part('enoki'); R = random.Random(8); ZT = .98
def stem(n):
    x, y, z = n.W(); st = n.noise((40, 40, 2.2), 4, .6, v=n.xyz(x, y, z)); c = n.mix(n.noise(3, 4), '#ece4d0', '#f5efe0'); c = n.mix(n.ss(st, .5, .8) * .3, c, '#d8cbb0'); c = n.mix(n.ss(z, .85, .25) * .55, c, '#d5bd91'); c = n.mix(n.ss(z, .32, .16) * .6, c, '#a5814f'); c = n.mix(n.cav(.14, .1, .9) * .62, c, n.mix(n.ss(z, .4, 1.4), '#8d6a3f', '#b89f77')); return out(c, .42, 0, st * .002, 0)
def cap(n):
    x, y, z = n.L(); c = n.mix(n.noise(6, 4), '#f1e9d6', '#faf5e8'); un = n.ss(n.up(), -.05, -.4); c = n.mix(un * .5, c, '#d2bf9b'); c = n.mix(n.ss(n.noise(30, 4, .7), .62, .8) * .3, c, '#cdb68c'); c = n.mix(n.cav(.09, .15, .9) * .45, c, '#b49a70'); return out(c, n.clamp(.30 + n.noise(9, 3) * .15), 0, n.noise(22, 3) * .0018, 0)
# stems leave a tight waist and fan out
N_ = 68; tips = []; made = 0
for i in range(N_):
    f = sqrt((i + .5) / N_); a = i * 2.39996 + R.uniform(-.15, .15); r0 = .30 * f; rt = (.66 * f ** 1.15 + R.uniform(-.04, .04)); H = 2.34 - .62 * f ** 2.2 + R.uniform(-.22, .06); z0 = .22
    w = Vector((cos(a), sin(a), 0)); bow = R.uniform(-.05, .05); s = Vector((-w.y, w.x, 0)); pts = [w * r0 * .92 + Vector((0, 0, z0)), w * r0 * .98 + Vector((0, 0, ZT)), w * (r0 + (rt - r0) * .33) + s * bow + Vector((0, 0, ZT + (H - ZT) * .45)), w * (r0 + (rt - r0) * .72) + s * bow + Vector((0, 0, ZT + (H - ZT) * .78)), w * rt + Vector((0, 0, H))]
    for t in tips:
        dv = pts[-1] - t[0]
        if dv.length < t[1] + .07: pts[-1] += Vector((0, 0, .10 if dv.z >= 0 else -.12)) + w * .03
    r = R.uniform(.026, .036); q = 3 if f < .72 else 5; path = smoothpath(pts, 2)[:: 1]; path = [path[j] for j in (0, 2, 4, 5, 6, 7, 8)]; path = path if f > .72 else [path[j] for j in (1, 3, 4, 6)]
    k.add(p, tube(path, [r * (1.12 - .22 * j / len(path)) for j in range(len(path))], q, cap=False), stem, dens=.55 if f < .7 else .8, sharp=0, wn=False)
    cr = R.choice((.062, .075, .09, .10, .115)) * (.9 + .25 * f); tips.append((pts[-1], cr)); d = (path[-1] - path[-2]).normalized(); pf = [(0, .82), (.42, .75), (.78, .48), (1.0, .10), (.88, -.10), (.28, -.02)] if f > .55 or H > 2.15 else [(0, .82), (.62, .64), (.98, .12), (.80, -.09)]
    c = lathe([(x * cr, z * cr * R.uniform(.92, 1.08)) for x, z in pf], (11 if cr > .085 else 9) if f > .55 or H > 2.15 else 7, a0=R.uniform(0, 3)); qn = Vector((0, 0, 1)).rotation_difference((d + Vector((R.uniform(-.2, .2), R.uniform(-.2, .2), .3))).normalized()); c.data.transform(qn.to_matrix().to_4x4()); k.add(p, at(c, pts[-1] - d * cr * .12), cap, dens=1.0, sharp=0, wn=False)
# root plug: fused stem feet and substrate
h = lathe([(0, 0), (.30, 0), (.36, .03), (.385, .10), (.375, .22), (.345, .34), (.325, .44), (.0, .46)], 150); sub(h, 1)
def rt_(P, N_): a = np.arctan2(P[:, 1], P[:, 0]); up = smst(P[:, 2], .05, .30); st = np.abs(np.sin(a * 23 + 2.5 * pn(np.c_[np.cos(a) * 2, np.sin(a) * 2, P[:, 2] * 2.5], 3))) ** .6; return (st - .5) * .045 * up * (np.abs(N_[:, 2]) < .8) + fbm(P, 9, 4, .6, 5) * .05 * (1 - up * .7) + fbm(P, 28, 3, .6, 8) * .014
sculpt(h, rt_); P = verts(h); P[:, 2] = np.maximum(P[:, 2], 0); setverts(h, P); convex(h, 10)
def root(n): x, y, z = n.W(); cv = n.attr('cvx', 'Fac'); u = n.ss(z + (n.noise(6, 4, .6) - .5) * .2, .08, .26); g = n.noise(18, 6, .75); c = n.mix(u, n.mix(g, '#6d4a28', '#b08a55'), n.mix(g, '#d9c49a', '#efe2c4')); c = n.mix(n.ss(-cv, .0, 1.) * .75, c, n.mix(u, '#2f1d0f', '#80602f')); c = n.mix(n.ss(n.voro(26), .22, .1) * (1 - u) * .5, c, '#e3cfa2'); return out(c, .75, 0, g * .010 * (1 - u * .6), 0)
lo = dup(h); dec(lo, 420); k.hi(h, root); k.add(p, lo, None, high=[h], cage=.04, dist=.12, sharp=0, wn=False)
# red band with a knot, tag on a string
RB = .335
def band(n): x, y, z = n.W(); w = n.sin(z * 420); c = n.mix(n.noise(5, 4), '#a5201c', '#c5322a'); c = n.mix(w * .15 + .1, c, '#e0685a'); return out(n.mix(n.cav(.05) * .6, c, '#3a0b0a'), .5, 0, w * .001, 0)
rb = lambda a, dz=0: Vector(((RB + .014 * sin(a * 9)) * cos(a), (RB + .014 * sin(a * 9 + 1)) * sin(a), ZT - .01 + .02 * sin(a * 2) + dz)); k.add(p, sweep([rb(tau * i / 30) for i in range(30)], [(-.010, -.034), (.012, -.034), (.012, .034), (-.010, .034)], closed=True), band, sharp=50, wn=False); k.add(p, sweep([rb(tau * i / 30, .055 + .012 * sin(i * 1.3)) for i in range(30)], [(-.008, -.018), (.014, -.018), (.014, .018), (-.008, .018)], closed=True), band, sharp=50, wn=False)
K0 = rb(radians(-62)) * 1.0; K0.z = ZT + .015; k.add(p, at(ico(.042, 2), K0 + Vector((.01, -.02, 0)), sc=None), band, sharp=0)
for e in ((.09, -.10, -.13), (-.06, -.11, -.10)): k.add(p, sweep(smoothpath([K0, K0 + Vector(e) * .5 + Vector((0, -.03, .02)), K0 + Vector(e)], 3), [(-.006, -.018), (.006, -.018), (.006, .018), (-.006, .018)]), band, sharp=50, wn=False)
def tagm(n): return paper('#e5d3a4', .85, .6, .01, .5, .5)(n)
TW, TH = .46, .66; tp = prism(rpoly([(-TW / 2, -TH), (TW / 2, -TH), (TW / 2, -.12), (TW / 2 - .11, 0), (-TW / 2 + .11, 0), (-TW / 2, -.12)], .015, 2), .012, 0, holes=[circ(.028, 10, 0, -.06)]); at(tp, (0, .006, 0), (pi / 2, 0, 0)); bake_xf(tp); 'uv' in tp and tp.__delitem__('uv')
TM = Matrix.Translation(K0 + Vector((.17, -.18, -.20))) @ Euler((radians(-12), radians(-9), radians(16))).to_matrix().to_4x4(); prt = plane(TW - .05, TH - .19, '-Y', sx=2, sy=3, c=(0, -.010, -.15 - (TH - .19) / 2)); curl = lambda o: deform(o, lambda v: Vector((v.x, v.y - .05 * (v.z / TH) ** 2 + .03 * (v.x / TW) ** 2, v.z)))
bm_do(tp, lambda q: [bmesh.ops.bisect_plane(q, geom=q.verts[:] + q.edges[:] + q.faces[:], plane_co=(0, 0, -TH * i / 4), plane_no=(0, 0, 1)) for i in (1, 2, 3)]); [curl(o) for o in (tp, prt)]; [o.data.transform(TM) for o in (tp, prt)]; k.add(p, tp, tagm, dens=.9, sharp=50, wn=False); k.special(p, prt, 'print')
hl = TM @ Vector((0, 0, -.06)); k.add(p, tube(smoothpath([K0 + Vector((0, -.02, -.01)), (K0 + hl) / 2 + Vector((.01, -.05, .05)), hl + Vector((0, -.02, .01)), hl + Vector((0, .02, -.01)), (K0 + hl) / 2 + Vector((-.02, .01, .02)), K0], 4), .008, 4), band, dens=.6, sharp=0)
k.finish(view=(-18, 8), close=(Vector((.1, -.3, 2.1)), .45), close2=(Vector((.1, -.3, .7)), .5))
