"""Headphones standing on their pads: quilted chocolate-brown leather band, walnut-dark cups, steel yokes, pink leather pads."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('headphones', 1024, 2, seed=21); p = k.part('headphones'); lod(1, 2); ZC, RY, RZ = .505, .43, .505
brown = leather('brown_leather', .55, '#5a2f1b', .85, .42, .012, .4, .55, .95); pink = leather('brown_leather', .8, '#f4a3b6', 1., .44, .007, .2, .5, 2.5); steel = metal('#b3b1ab', .24, .4, .5, .6, .15, spot=.25); cupm = plastic('#3a1d10', .28, .001, .5, .5, .5, .35, .35); gold = metal('#c08d6b', .25, .3, .4, .6, .2)
# head band: padded leather in blocks (like a chocolate bar), stitched seams between
NS = 11; per = 6; path, sc = [], []; A0 = radians(9)
def arc(t):
    an = pi - A0 - t * (pi - 2 * A0); x, z = cos(an), sin(an); return Vector((x * .80 * (1 + .05 * z), 0, .95 + z * .98 - .12))
for i in range(NS * per + 1):
    t = i / (NS * per); f = (i % per) / per; path.append(arc(t)); s = abs(sin(pi * f)) ** .42 if i % per else 0.; e = smst(min(t, 1 - t), 0, .10); sc.append(((.70 + .30 * s) * (.75 + .25 * e), (.90 + .10 * s) * (.62 + .38 * e)))
hb = sweep(path, rrect(.105, .42, .045, 3), 'band', scale=sc, up=(0, 1, 0))
def bandm(n):
    d = brown(n); u = n.attr('seam', 'Fac'); v = n.attr('wid', 'Fac'); st = n.ss(n.abs(u - .13), .026, .015) * n.ss(n.abs(n.m('FRACT', v * 11) - .5), .36, .28); g = n.ss(u, .05, .0); d['color'] = n.mix(st * .75, n.mix(g * .7, d['color'], '#1a0c06'), '#a3755f'); d['bump'] = d['bump'] + st * .004 - g * .006 if d['bump'] is not None else st * .004; return d
sub(hb, 1); 
P = verts(hb); T_ = np.linspace(0, 1, 800); C_ = np.array([arc(t)[:] for t in T_]); ii = np.array([np.argmin(((C_ - q_) ** 2).sum(1)) for q_ in P]); tt = T_[ii] * NS; attrf(hb, 'seam', np.abs(tt - np.round(tt)) * 1.); attrf(hb, 'wid', P[:, 1] / .42 + .5)
lo = dup(hb); dec(lo, 1900); k.hi(hb, bandm); k.add(p, lo, None, high=[hb], cage=.02, dist=.05, sharp=0, wn=False)
rib = [(-.05, -.017), (.05, -.017), (.05, .017), (-.05, .017)]
for s in (-1, 1):
    e = arc(0 if s < 0 else 1); d = (arc(.002) - arc(0)) if s < 0 else (arc(.998) - arc(1)); d.normalize()
    k.add(p, at(box(.125, .30, .16, .02, 2), e + d * .02, (0, atan2(d.x, d.z), 0)), cupm, dens=1.2)      # slider housing
    x1 = s * .745; k.add(p, sweep([e + d * .0, e - d * .06, Vector((x1, 0, ZC + RZ + .05)), Vector((x1, 0, ZC + RZ + .02))], [(b_, a_) for a_, b_ in rib][::-1], up=(0, 1, 0)), steel, dens=1.4)      # slider
    yk = [Vector((x1, (RY + .045) * cos(t), ZC + (RZ + .035) * sin(t))) for t in np.linspace(radians(-6), radians(186), 25)]; k.add(p, bev(sweep(yk, [(-.013, -.045), (.013, -.045), (.013, .045), (-.013, .045)], up=(1, 0, 0)), .005, 1), steel, dens=1.2)      # yoke
    for sy in (-1, 1): k.add(p, at(stud(.04, .02, 12), (x1, sy * (RY + .058), ZC - .01), (-sy * pi / 2, 0, 0)), drive(gold, .04, 'hex'), dens=1.8); k.add(p, at(cyl(.028, .07, 0, 8), (x1, sy * (RY + .058), ZC - .01), (sy * pi / 2, 0, 0)), steel, dens=.5)
    def ov(o, x, ry=RY, rz=RZ): q = at(o, (s * x, 0, ZC), (0, s * pi / 2, 0)); o.data.transform(Matrix.Diagonal((rz, ry, 1, 1))); bpy.context.view_layer.update(); return q
    k.add(p, ov(lathe(rp([(.62, -.04), (.90, -.035), (.965, .0, .05), (.965, .10, .06), (.86, .175, .05), (.66, .205, .02), (.62, .19), (0, .19)]), 40), .565), cupm)      # housing, axis out along x
    k.add(p, ov(lathe(rp([(.60, .185), (.62, .212, .008), (.56, .222, .006), (.52, .205, .005), (0, .200)]), 36), .565), gold, dens=1.1)
    k.add(p, ov(lathe(rp([(.965, .030, .0), (.985, .036, .006), (.985, .062, .006), (.965, .068, .0)], n=1), 40), .565), gold, dens=.8)
    def grille(n):
        x, y, z = n.L(); r = n.m('SQRT', x * x + y * y); c = n.mix(n.noise(6, 4), '#2a150c', '#3b2013'); return out(c, .6, 0, n.sin(r * 130) * .0015, 0)
    # pad: soft torus with seam and creases
    h = lathe([(.68 + .285 * (cos(t) if cos(t) > 0 else cos(t) * 1.15), .118 * sin(t) * (1.12 if sin(t) > 0 else .9)) for t in [tau * i / 34 for i in range(34)]], 220, close=True); h.data.transform(Matrix.Diagonal((RZ, RY, 1, 1)))
    def cr(P, N_):
        an = np.arctan2(P[:, 1] / RY, P[:, 0] / RZ); r = np.hypot(P[:, 1] / RY, P[:, 0] / RZ); Q = np.c_[np.cos(an) * 3, np.sin(an) * 3, r * 1.2]; w = np.abs(pn(Q * 2.6, 5 + s)); inn = smst(r, .72, .45); ou = smst(r, .86, .96); wr = (smst(w, .16, 0) * -.016) * (inn + .55 * ou) * smst(P[:, 2], -.06, .02); seam = -.012 * np.exp(-((r - .925) / .012) ** 2) * (P[:, 2] > 0); fl = fbm(P, 3.2, 3, seed=7 + s) * .012; ex = -.02 * smst(-P[:, 0], RZ * .80, RZ * .97) * 0; return wr + seam + fl
    sculpt(h, cr); ro = lambda o: at(o, (s * .435, 0, ZC), (0, -s * pi / 2, 0)); lo = dup(h); dec(lo, 900); ro(h); ro(lo)
    def padm(n):
        d = pink(n); x, y, z = n.L(); return d
    k.hi(h, padm); k.add(p, lo, None, high=[h], cage=.02, dist=.05, sharp=0, wn=False)
    k.add(p, ov(lathe([(.62, .0), (0, .0)], 24), .545) if False else at(lathe([(RY * .66, 0), (0, .012)], 24), (s * .50, 0, ZC), (0, -s * pi / 2, 0)), grille, dens=.8)
k.finish(view=(-30, 10), close=(Vector((.55, -.3, .75)), .45), close2=(Vector((-.1, -.1, 1.75)), .5))
