"""Heavy rubber mains plug lying ready, pointing +x, with a stub of cable."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('plug', 512, 4, seed=15); lod(1, 2); p = k.part('plug'); R = .42; X = (0, pi / 2, 0); C = (0, 0, R)
def rub(n):
    f = rubber('#1b1b1d', .66, .35, .002)(n); x, y, z = n.L(); f['color'] = n.mix(n.ss(n.noise(3, 5, .65), .5, .75) * .35, f['color'], '#57504a'); return f
steel = metal('#a39f98', .30, .3, .8, .7, .2, spot=.5); yel = plastic('#c99a1c', .5, .0015, .6, .8, .4)
L = lambda pts, seg=30, n=None: at(lathe(rp(pts), seg), C, X)
body = L([(0, -.52), (.17, -.52, .02), (.19, -.40, .02), (.30, -.33, .06), (.36, -.22, .05), (.36, .30, .03), (.42, .34, .02), (.42, .53, .03), (.36, .56, .01), (0, .56)])
g = join([body] + [at(box(.44, .035, .028, .010, 1, 'rib'), Vector(C) + Vector((.06, 0, 0)) + Vector((0, cos(a), sin(a))) * .362, (a - pi / 2, 0, 0)) for a in np.linspace(0, tau, 19)[:-1]]); k.add(p, g, rub, dens=1.) if 0 else None
k.add(p, L([(0, -.52), (.17, -.52, .02), (.19, -.40, .02), (.30, -.33, .06), (.36, -.22, .05), (.36, .30, .03), (.42, .34, .02), (.42, .53, .03), (.36, .56, .01), (0, .56)]) if 0 else body, rub)
k.add(p, L([(.355, .20), (.372, .205, .005), (.372, .265, .005), (.355, .27)]), yel)
# strain relief: rings, then cable with a slight droop
for i in range(5): k.add(p, L([(.095, -.57 - i * .062), (.155 - i * .010, -.565 - i * .062, .01), (.150 - i * .010, -.535 - i * .062, .01), (.095, -.53 - i * .062)], 20), rub, dens=.7)
k.add(p, tube(smoothpath([(-.50, 0, R), (-.70, 0, R), (-.86, .01, R - .03), (-1.0, .02, R - .09)], 4), .082, 12), rub, dens=.9); 
k.add(p, at(lathe(rp([(0, 0), (.05, 0), (.05, .006), (0, .006)]), 12), (-1.0, .02, R - .09), (0, -pi / 2 - .38, 0)), metal('#b0703a', .35), dens=.8)
# three pins in a moulded face
for a, w in ((pi / 2, 1.2), (pi / 2 + tau / 3, 1), (pi / 2 - tau / 3, 1)):
    o = Vector(C) + Vector((0, cos(a), sin(a))) * .19; k.add(p, at(lathe(rp([(0, .54), (.058 * w, .54), (.058 * w, .90, .03), (.03, .935, .01), (0, .94)]), 14), o, X), steel, dens=1.1); k.add(p, at(lathe(rp([(.05, .555), (.085 * w, .555), (.085 * w, .575, .01), (.055, .58)]), 14), o, X), rub, dens=.8)
k.finish(view=(35, 12), close=(Vector((.45, -.2, .5)), .4), back=(-60, 16))
