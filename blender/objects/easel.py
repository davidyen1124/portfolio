"""Studio easel with a stretched canvas (screen, 1.7 × 1.3), oak-brown pine with paint on it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('easel', 1024, 2, seed=42); p = k.part('easel'); TL = radians(9); CW, CH = 1.7, 1.3
def ew(sc=.45, sd=0):
    base = wood('teak_veneer', sc, rough=.55, wear=.35, dirty=.8, val=.92, varnish=False, worn='#d8b88c', dust=.25)
    def f(n):
        d = base(n); st = n.ss(n.noise(2.6, 5, .7, .8), .66, .70); dr = n.ss(n.noise((7, 7, 2.2), 4, .65), .66, .69); col_ = n.ramp(n.noise(1.7, 2, .5), [(.34, '#2d5c94'), (.45, '#d9cfb8'), (.54, '#a63428'), (.64, '#2f6b45')]); m = n.max(st, dr); d['color'] = n.mix(m * .85, d['color'], col_); d['rough'] = n.mf(m, d['rough'], .45); d['bump'] = d['bump'] + m * .004; return d
    return f
wd = ew(); T = Matrix.Rotation(-TL, 4, 'X')      # the front frame leans back
def fr(o): m = T @ o.matrix_basis; o.matrix_world = m; bpy.context.view_layer.update(); return o
brass = metal('#a98444', .3, 0, .6, .9, .5); steel = metal('#9a9791', .3, .1, .7, .8, .3)
def bar(a, b, w, t, z=None, up=(0, 1, 0)):      # straight batten from a to b
    return rough_up(bev(sweep([a, b], [(-t / 2, -w / 2), (t / 2, -w / 2), (t / 2, w / 2), (-t / 2, w / 2)], up=up), .010, 2, 50), .004, 1.5)
# rails: two front legs meet near the top, mast in the middle, cross bars, back leg
for s in (-1, 1): k.add(p, fr(bar(Vector((s * .82, -.0, .02)), Vector((s * .16, .0, 2.74)), .13, .075, up=(0, 1, 0))), wd)
k.add(p, fr(box(.15, .075, 2.55, .010, 2, 'mast', (0, .078, 1.72))), wd, dens=1.); k.add(p, fr(box(.56, .075, .13, .010, 2, 'top', (0, .152, 2.62))), wd, dens=.9); k.add(p, fr(box(1.30, .07, .12, .010, 2, 'low', (0, .152, .55))), wd, dens=.8)
k.add(p, bar(Vector((0, .50, 2.40)), Vector((0, 1.22, .02)), .12, .075, up=(1, 0, 0)), wd, dens=.7); k.add(p, fr(box(.30, .10, .07, .01, 1, 'hinge', (0, .16, 2.44))), steel, dens=.6)
ZT = .92      # tray with lip
k.add(p, fr(box(1.55, .26, .05, .010, 2, 'tray', (0, -.165, ZT))), wd); k.add(p, fr(box(1.55, .035, .10, .008, 2, 'lip', (0, -.300, ZT + .025))), wd); k.add(p, fr(box(1.50, .04, .13, .008, 1, 'ledge', (0, -.055, ZT - .02))), wd, dens=.8)
k.add(p, fr(box(.20, .20, .10, .012, 2, 'clamp', (0, -.045, ZT + CH + .115))), wd); k.add(p, fr(at(cyl(.022, .20, .004, 10), (0, .10, ZT + CH + .12), (-pi / 2, 0, 0))), steel); 
def wing(x, z, y=.125):
    o = lathe(rp([(0, 0), (.05, 0), (.05, .03, .006), (.028, .05, .006), (.028, .07), (0, .07)], n=1), 14); k.add(p, fr(at(o, (x, y, z), (-pi / 2, 0, 0))), brass, dens=1.2)
    for s in (-1, 1): k.add(p, fr(at(box(.055, .014, .045, .006, 1), (x + s * .05, y + .055, z + .012), (0, 0, s * .3))), brass, dens=1.2)
wing(0, ZT + CH + .12, .20); wing(0, 1.05, .125)
for s in (-1, 1):
    k.add(p, fr(at(stud(.030, .018, 10), (s * .70, -.040, .55), (pi / 2, 0, 0))), drive(steel, .030, 'slot'), dens=1.5); k.add(p, fr(at(stud(.030, .018, 10), (s * .20, -.040, 2.62), (pi / 2, 0, 0))), drive(steel, .030, 'slot'), dens=1.5)
# canvas on stretcher
def linen(n):
    x, y, z = n.W(); w = n.sin(x * 330) * n.sin(z * 330); c = n.mix(n.noise(2, 4), '#ded5c1', '#efe8d8'); c = n.mix(w * .10 + .1, c, '#b5a88d'); e = n.ss(n.noise(3.5, 5, .7), .60, .64); c = n.mix(e * .7, c, n.ramp(n.noise(1.5, 2), [(.36, '#4f7ea8'), (.5, '#5c8a5a'), (.62, '#8a5a3a')])); c, _ = dirt(n, c, .5); return out(c, .85, 0, w * .001 + e * .002, 0)
cb = box(CW + .03, .10, CH + .03, .016, 2, 'canvas', (0, -.130, ZT + .03 + (CH + .03) / 2)); k.add(p, fr(cb), linen, dens=.75); 
sc = plane(CW, CH, '-Y', c=(0, -.130 - .05 - .004, ZT + .045 + CH / 2)); k.special(p, fr(sc), 'screen')
# things on the tray: two paint tubes and a rag
def tubem(c):
    def f(n): x, y, z = n.L(); d = metal('#b9b7b1', .28, 0, .6, .7, .1, dents=.02)(n); l = n.ss(n.abs(x + .02), .085, .08); d['color'] = n.mix(l, d['color'], n.mix(n.ss(n.abs(x - .035), .012, .008), '#e9e3d4', c)); d['metal'] = d['metal'] * (1 - l); d['rough'] = n.mf(l, d['rough'], .45); return d
    return f
for i, (x, c, a) in enumerate(((-.52, '#2b5fa8', .25), (.50, '#b3261f', -.35))):
    t = [Vector((-.16 + .30 * q, 0, 0)) for q in (0, .15, .5, .8, 1, 1.02, 1.12)]; o = sweep(t, circ(1, 12), 't', scale=[(.004, .062), (.012, .060), (.030, .048), (.038, .040), (.038, .038), (.016, .016), (.016, .016)], up=(0, 0, 1)); k.add(p, fr(at(o, (x, -.215, ZT + .062), (0, 0, a))), tubem(c), dens=1.3); cc = cyl(.024, .055, .004, 10); cc.data.transform(Matrix.Translation((.165, 0, 0)) @ Matrix.Rotation(pi / 2, 4, 'Y')); k.add(p, fr(at(cc, (x, -.215, ZT + .062), (0, 0, a))), plastic('#e2ddd0', .4), dens=1.2)
k.finish(view=(-24, 7), close=(Vector((.3, -.2, 1.0)), .6), close2=(Vector((0, .3, 2.5)), .55))
