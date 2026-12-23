"""A bare picture tube in a riveted steel bracket, bolted to a slab of concrete; yoke with copper windings, coiled cable. Face = screen."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('tube', 1024, 2, seed=34); p = k.part('tube'); CZ = 1.92; W, H = 2.36, 1.98; YF = -.62
steel = metal('#8e8b86', .38, .35, .9, .95, .45, '#4a3424', spot=.7, dents=.006, tone='#231a14'); dark = paint('#1c1d1f', '#8b8781', .6, .45, .7, .9, .003, rust=.5); cable = rubber('#121214', .5, .55); zinc = metal('#a19e97', .3, .1, .8, .9, .4, '#4a3424', spot=.5)
def conc(n):
    """cast slab: pale grey, sand in the paste, air holes, old water stain, dark handled edges"""
    c = n.mix(.55, n.hsv(n.pht('concrete_floor_02', 'diff', .22), .5, .5, 1.5), n.mix(n.noise(1.6, 5, .65), '#8d887e', '#b3ada1')); sand = n.noise(46, 3, .7); c = n.mix(n.ss(sand, .55, .75) * .35, c, '#6b655b'); c = n.mix(n.ss(sand, .42, .28) * .3, c, '#cfc9bc')
    v = n.voro(6.5); pores = n.ss(v, .085, .055) * n.ss(n.noise(2.3, 3), .44, .56); c = n.mix(pores * .8, c, '#38332c'); st = n.ss(n.noise(1.2, 5, .7), .54, .70); c = n.mix(st * .30, c, '#6d6355'); rst = n.ss(n.noise((3, 3, .8), 4, .7, .4), .62, .74); c = n.mix(rst * .3, c, '#7d5030'); c, d = dirt(n, c, .5, '#2f2920', .12)
    return out(c, n.clamp(.84 + d * .1), 0, n.pht('concrete_floor_02', 'disp', .22) * .006 + sand * .0022 - pores * .022, .02)
sl = box(3.0, 1.90, .34, 0, c=(0, .35, .17)); mod(sl, 'SUBSURF', levels=5, render_levels=5, subdivision_type='SIMPLE'); hi = sl
def chip(P, N_):
    q = np.stack([1.5 - np.abs(P[:, 0]), .95 - np.abs(P[:, 1] - .35), np.minimum(P[:, 2], .34 - P[:, 2])], 1); q.sort(1); ed = np.exp(-(q[:, 0] + q[:, 1]) / .035); f = fbm(P, 2.6, 4, .6, 4); o = -N_ * (ed * (.012 + .05 * smst(f, .12, .55)))[:, None]; o += N_ * (fbm(P, 2.5, 3, .5, 9) * .006)[:, None]; o[P[:, 2] < .002] *= 0; return o
sculpt(hi, chip); lo = dup(hi); dec(lo, 420); k.hi(hi, conc); k.add(p, lo, None, high=[hi], cage=.04, dist=.10, sharp=50, wn=False, dens=.75)
# glass bulb: rounded-rectangle loft from the face back to the neck
def rr(w, h, r, y, n=5): return [(x, y, z + CZ) for x, z in rrect(w, h, min(r, h / 2 - .001, w / 2 - .001), n)]
ST = [(W - .10, H - .10, .30, YF + .02), (W, H, .34, YF + .08), (W + .015, H + .015, .35, YF + .26), (W - .03, H - .03, .36, YF + .40), (W - .34, H - .30, .42, YF + .66), (W - .95, H - .80, .50, YF + 1.00), (W - 1.52, H - 1.22, .38, YF + 1.28), (.52, .52, .258, YF + 1.50), (.40, .40, .199, YF + 1.66), (.38, .38, .189, YF + 2.12)]
V, F = [], []; rings = [rr(*s_) for s_ in ST]; m = len(rings[0]); 
for r in rings: V += r
for i in range(len(rings) - 1): F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
F += [tuple(range(m)), tuple((len(rings) - 1) * m + j for j in range(m))]; bulb = outward(mk('bulb', V, F))
def bulbm(n):      # grey glass at the front, black graphite coat behind, bare glass at the neck
    x, y, z = n.W(); w = n.noise(3, 5, .7); a = n.ss(y + (w - .5) * .06, YF + .38, YF + .42); b = n.ss(y + (w - .5) * .05, YF + 1.42, YF + 1.46); g = n.mix(n.noise(2, 4), '#2b3230', '#3b4441'); gr = n.mix(n.noise(6, 6, .7), '#141313', '#2c2a28'); c = n.mix(a, g, gr); c = n.mix(b, c, n.mix(w, '#4a5450', '#5f6a64')); du = n.gr('dust', .4) + n.ss(n.up(), .3, 1) * n.ss(n.noise(4, 6, .7), .35, .7); c = n.mix(du * .5, c, '#8c8272'); s_ = n.gr('scratch', .4); c = n.mix(s_ * .5 * a, c, '#5e5a54'); lab = n.ss(n.abs(x - .5), .24, .23) * n.ss(n.abs(z - CZ - .52), .13, .12) * a * n.ss(n.up(), 0, .1); c = n.mix(lab * .9, c, '#cfc4a6')
    return out(c, n.clamp(n.mf(a, .10, .52) - b * .35 + du * .3 + n.gr('smudge', .4) * .15 + lab * .3), 0, n.noise(12, 4) * .003 * a, 0)
k.add(p, bulb, bulbm, dens=.8, sharp=0, wn=False)
sc = rrect(W - .12, H - .12, .28, 8); 
def scr(nx=15, ny=13):
    """bulged face: the flat outline filled with a grid"""
    o = plane(W - .12, H - .12, '-Y', sx=nx, sy=ny, c=(0, 0, CZ)); w2, h2 = (W - .12) / 2, (H - .12) / 2
    def f(v):
        x, z = v.x / w2, (v.z - CZ) / h2; a = max(abs(x), abs(z)); 
        if a > 1e-6: ex = 7.; q = a / (abs(x) ** ex + abs(z) ** ex) ** (1 / ex); x *= q; z *= q
        return Vector((x * w2, YF - .115 * (1 - .5 * x * x) * (1 - .5 * z * z) + .055, CZ + z * h2))
    deform(o, f); u_ = o.data.uv_layers.active.data      # picture lies flat over the bulge
    for l in o.data.loops: c = o.data.vertices[l.vertex_index].co; u_[l.index].uv = (c.x / (2 * w2) + .5, (c.z - CZ) / (2 * h2) + .5)
    return o
s_ = scr(); k.special(p, s_, 'screen', sharp=0)
# glass skirt between screen and bulb rim
sk = [[(x, y, z + CZ) for x, z in rrect(w, h, r, 5)] for w, h, r, y in ((W - .14, H - .14, .27, YF + .012), (W - .05, H - .05, .31, YF + .0), (W + .0, H + .0, .34, YF + .06))]
# black rubber mask around the face
def frame(w, h, r, w2, h2, r2, y0, y1, b=.02):
    a = prism(rrect(w, h, r, 5), y1 - y0, 0); q = prism(rrect(w2, h2, r2, 5), 1, 0, z=-.3); boo(a, q); 'uv' in a and a.__delitem__('uv'); bev(a, b, 2, 50); return at(a, (0, y1, CZ), (pi / 2, 0, 0))
k.add(p, frame(W + .10, H + .10, .37, W - .15, H - .15, .27, YF - .035, YF + .15, .025), cable, dens=.9)
# steel bracket: pressed frame with ears, rivets, struts to the slab
o = frame(W + .34, H + .34, .16, W + .06, H + .06, .34, YF + .14, YF + .20, .008); k.add(p, o, steel, dens=1.1); o = frame(W + .36, H + .36, .17, W + .30, H + .30, .14, YF + .02, YF + .19, .008); k.add(p, o, steel, dens=.8)
for sx in (-1, 1):
    for sz in (-1, 1):
        x, z = sx * (W / 2 + .20), sz * (H / 2 + .20); e = prism(rpoly([(-.26, -.13), (.05, -.16), (.16, -.05), (.16, .05), (.05, .16), (-.26, .20)], .05, 3), .05, .010, 1, holes=[circ(.055, 12, .06, 0)]); at(e, (x, YF + .19, CZ + z), (pi / 2, 0, 0 if False else 0)); e.rotation_euler = Euler((pi / 2, -sz * radians(45) if sx > 0 else pi + sz * radians(45), 0)); k.add(p, e, steel)
        for a, b_ in ((.10, .52), (.52, .10), (.30, .10), (.10, .30)): k.add(p, at(stud(.034, .022, 10), (sx * (W / 2 + .165 - (b_ if a == .10 else .02) * (1 if a == .10 else 0)), YF + .140, CZ + sz * (H / 2 + .165 - (a if a != .10 else 0))), (pi / 2, 0, 0)), zinc, dens=1.4)
for sx in (-1, 1):
    x = sx * (W / 2 + .155); up = prism(rpoly([(-.10, .34), (.10, .34), (.10, CZ + .2), (-.10, CZ + .2)], .01, 1), .05, .008, 1); up.data.transform(Matrix(((0, 0, 1, x - .025), (1, 0, 0, YF + .30), (0, 1, 0, 0), (0, 0, 0, 1)))); outward(up); k.add(p, up, steel)
    ft = box(.44, .50, .05, .010, 1, c=(x + sx * .10, YF + .36, .365)); k.add(p, ft, steel); k.add(p, bev(sweep([(x, YF + .32, .62), (x, YF + 1.35, .40)], [(-.022, -.08), (.022, -.08), (.022, .08), (-.022, .08)]), .006, 1), steel); k.add(p, box(.10, .34, .05, .008, 1, c=(x, YF + 1.42, .365)), steel)
    for y in (YF + .24, YF + .48): k.add(p, at(cyl(.075, .05, .008, 6, n=1), (x + sx * .20, y, .39), (0, 0, .3 * sx)), zinc); k.add(p, at(cyl(.035, .10, .006, 10, n=1), (x + sx * .20, y, .40)), zinc)
    for z in (.62, 1.0, 1.5, 2.0): k.add(p, at(stud(.036, .024, 10), (x + sx * .025, YF + .30, z), (0, sx * pi / 2, 0)), zinc, dens=1.2)
# yoke: ferrite, copper coils, plastic rings, clamp, neck board, socket
Yx = lambda o, y: at(o, (0, y, CZ), (-pi / 2, 0, 0)); cop = lambda n: (lambda w, d: (d.__setitem__('color', n.mix(n.ss(w, .3, -.8) * .75, d['color'], '#3a1508')), d.__setitem__('bump', w * .004), d)[2])(n.sin(n.m('ARCTAN2', n.L()[1], n.L()[0]) * 70), metal('#a85a2c', .3, 0, .3, .8, .35, '#3b1a0c')(n))
k.add(p, Yx(lathe(rp([(.40, 0), (.62, -.10, .03), (.66, -.06, .03), (.50, .16, .03), (.44, .34, .02), (.36, .36, .02), (.30, .30)], n=2), 32), YF + 1.20), cop, dens=1.1); k.add(p, Yx(lathe(rp([(.44, .02), (.555, -.02, .02), (.575, .02, .02), (.50, .24, .02), (.42, .26)], n=1), 28), YF + 1.27), plastic('#3b3836', .7, .004), dens=.9)
for y, r, t in ((1.545, .36, .05), (1.63, .30, .06)): k.add(p, Yx(lathe(rp([(.19, 0), (r, 0, .01), (r, t, .01), (.19, t)], n=1), 28), YF + y), plastic('#c9b58c', .5, .002, dirty=.9, dust=.5))
for i in range(4): a = tau * i / 4 + .4; k.add(p, at(box(.10, .07, .05, .008, 1), (.31 * cos(a), YF + 1.60, CZ + .31 * sin(a)), (0, -a, 0)), dark, dens=.9)
k.add(p, Yx(lathe(rp([(.18, 0), (.25, 0, .02), (.25, .16, .02), (.19, .18)], n=1), 24), YF + 1.74), zinc); k.add(p, box(.86, .035, .70, .006, 1, c=(.06, YF + 2.02, CZ - .02)), plastic('#8a6a34', .55, .001, dirty=.9, dust=.5), dens=.8); k.add(p, Yx(lathe(rp([(0, 0), (.235, 0, .02), (.21, .20, .03), (0, .21)], n=1), 22), YF + 2.04), plastic('#4a3324', .4, .001))
R = random.Random(3)
for i, (x, z, w, h, c) in enumerate(((.34, .20, .12, .16, '#3a3a40'), (.36, -.16, .10, .10, '#8c4a2a'), (-.24, .24, .07, .20, '#b08a3a'), (-.26, -.22, .14, .09, '#2f4a66'))): k.add(p, box(w, .13, h, .012, 1, c=(x + .02, YF + 2.09, CZ + z)), plastic(c, .4), dens=.9)
# high-voltage cup and lead, coiled supply cable to a plug lying on the slab
hv = (.62, YF + .80, CZ + .66); nv = Vector((.62, .30, .66)).normalized(); o = lathe(rp([(0, .05), (.05, .055, .01), (.07, .03, .02), (.15, .0, .01), (.155, -.02)], n=2), 20); o.data.transform(Vector((0, 0, 1)).rotation_difference(nv).to_matrix().to_4x4()); k.add(p, at(o, hv), cable, dens=1.1)
k.add(p, tube(smoothpath([Vector(hv) + nv * .03, Vector(hv) + nv * .16 + Vector((0, .1, .02)), (.92, YF + 1.35, CZ + .42), (1.02, YF + 1.75, CZ - .35), (.86, YF + 1.72, 1.0), (.95, YF + 1.55, .45), (1.0, YF + 1.62, .37)], 5), .030, 7), cable, dens=.6, sharp=0)
co = [(-.12, YF + 2.16, CZ - .20), (-.30, YF + 2.24, CZ - .50)]; ax0, ax1 = Vector((-.55, YF + 2.05, 1.10)), Vector((-.98, YF + 1.40, .47)); d_ = (ax1 - ax0); T_ = d_.normalized(); u1 = T_.cross(Vector((0, 0, 1))).normalized(); u2 = T_.cross(u1); tn = 7; coil = [ax0 + d_ * (i / (tn * 10)) + u1 * (.095 * cos(tau * i / 10)) + u2 * (.095 * sin(tau * i / 10)) for i in range(tn * 10 + 1)]
k.add(p, tube(smoothpath([*map(Vector, co), coil[0]], 4)[:-1] + coil + smoothpath([coil[-1], ax1 + T_ * .12 + Vector((0, 0, -.03)), Vector((-1.15, YF + .95, .375)), Vector((-1.02, YF + .62, .375))], 4)[1:], .030, 6), cable, dens=.6, sharp=0)
k.finish(view=(-28, 9), close=(Vector((.9, -.6, 2.6)), .6), close2=(Vector((0, .9, 1.9)), .9), back=(150, 14))
