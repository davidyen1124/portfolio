"""3.5 inch disk: tint body, steel shutter, paper label (print). Stands upright."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('floppy', 512, 4, seed=33); p = k.part('floppy'); W, H, D = .90, .94, .035
def body(n):
    d = plastic('#e9e8e6', .42, .0007, .5, .6, .2, .25, .3)(n); x, y, z = n.L(); zz = z - H / 2
    def slot(cx, cz, w, h, s=.004): return n.ss(n.abs(x - cx), w / 2 + s, w / 2 - s) * n.ss(n.abs(zz - cz), h / 2 + s, h / 2 - s)
    fr = n.ss(y, 0, -.001); rec = n.max(slot(0, -.155, .74, .56) * 1., slot(0, .345, .62, .24) * .8); lip = n.ss(n.abs(n.max(n.abs(x) / .37, n.abs(zz + .155) / .28) - 1), .02, .0); ho = n.max(slot(.385, -.40, .05, .055), slot(-.385, -.40, .05, .055)); r = n.m('SQRT', x * x + (zz + .02) * (zz + .02)); hub = n.ss(y, 0, .001) * n.ss(r, .155, .150); ar = n.ss(n.abs(n.abs(x + .385) + (zz - .37) - .02), .008, .003) * slot(-.385, .37, .05, .06)
    d['color'] = n.mix(n.max(ho, ar * .5), d['color'], '#1a1816'); d['bump'] = d['bump'] - rec * .004 - ho * .02 - hub * .01; return d
o = prism(rpoly([(-W / 2, 0, .02), (W / 2, 0, .02), (W / 2, H, .02), (W / 2 - .0, H, 0), (-W / 2 + .06, H, 0), (-W / 2, H - .06, 0)][:3] + [(-W / 2 + .06, H, 0), (-W / 2, H - .06, 0)], .02, 1), D, 0); at(o, (0, D / 2, 0), (pi / 2, 0, 0)); bake_xf(o); 'uv' in o and o.__delitem__('uv'); k.add(p, o, body, final='tint', dens=1.)
def shut(n):
    d = metal('#a9a8a3', .28, .7, .7, .6, .1, spot=.3, rot=(0, 0, 0))(n); x, y, z = n.L(); w = n.ss(n.abs(x + .075), .055, .050) * n.ss(n.abs(z + .012), .125, .12); d['color'] = n.mix(w, d['color'], '#0c0b0b'); d['metal'] = d['metal'] * (1 - w); d['bump'] = d['bump'] - w * .01; return d
k.add(p, at(box(.46, D + .010, .31, .003, 1), (.035, 0, H - .153)), shut, dens=1.3)
def hubm(n): d = metal('#a7a49d', .3, 0, .8, .8, .2, spot=.4)(n); x, y, z = n.L(); h = n.max(n.ss(n.abs(x), .024, .021) * n.ss(n.abs(y), .024, .021), n.ss(n.abs(x - .075), .028, .025) * n.ss(n.abs(y - .02), .016, .013)); r = n.m('SQRT', x * x + y * y); d['color'] = n.mix(h, d['color'], '#0b0a0a'); d['metal'] = d['metal'] * (1 - h); d['bump'] = d['bump'] - h * .008 - n.ss(n.abs(r - .105), .006, .002) * .003; return d
k.add(p, at(cyl(.148, .004, 0, 20), (0, D / 2 - .001, H / 2 - .02), (-pi / 2, 0, 0)), hubm, dens=1.3)
k.special(p, plane(.72, .52, '-Y', c=(0, -D / 2 - .004, .30)), 'print'); k.finish(view=(-24, 10), margin=.008)
