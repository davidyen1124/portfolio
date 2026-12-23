"""A 2012 Android handset: thick, green-black plastic, three hard keys, one cracked corner."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('oldphone', 512, 4, seed=30); k.glue = True; p = k.part('oldphone'); W, H, D = .68, 1.30, .13; C = H / 2; Y = (pi / 2, 0, 0)
grn = plastic('#1d3a2c', .30, .0012, .9, .8, .45, .4, .4, '#8a8168', 80, .035); back = plastic('#16241d', .5, .003, .8, .8, .5, .3, .4, '#8a8168', 60); chrome = metal('#9b9a95', .2, 0, .9, .8, .3, spot=.4)
def slab(w, h, r, t, y, b, seg=2, n=5): return at(prism(rrect(w, h, r, n), t, b, seg, ang=60), (0, y, C), Y)
def front(n):      # glass front with a crack running out of the lower right corner
    x, y, z = n.W(); dx, dz = x - .25, z - .12; r = n.m('SQRT', dx * dx + dz * dz); a = n.m('ARCTAN2', dz, dx); wob = n.noise(7, 4, .6); rays = n.ss(n.abs(n.m('FRACT', a * 1.45 + wob * .35 + r * .5) - .5), n.clamp(.004 / (r + .02)) + .012, .003) * n.ss(r + (n.noise(3, 2) - .5) * .5, .50, .10); rings = n.ss(n.abs(n.m('FRACT', r * 8.5 + wob * .5 + n.abs(n.m('FRACT', a * 1.45) - .5) * .5) - .5), .035, .008) * n.ss(r + (n.noise(6, 2) - .5) * .25, .20, .08); cr = n.clamp(n.max(rays, rings)); ch = n.ss(r + (wob - .5) * .06, .040, .034)
    c = n.mix(cr * .8, '#050706', '#c3cec6'); c = n.mix(ch, c, n.mix(n.noise(40, 3), '#55605a', '#aeb8b0')); c = n.mix(n.gr('dust', .7) * .6, c, '#8f8a7a'); return out(c, n.clamp(.07 + n.gr('smudge', .55) * .3 + cr * .3 + ch * .5), 0, cr * -.004 - ch * .012, 0)
k.add(p, slab(W, H, .105, D * .55, D * .5, .032, 3), back, dens=1.); k.add(p, slab(W + .010, H + .008, .11, .030, -.004 + .005, .010, 2), chrome, dens=.8); k.add(p, slab(W, H, .105, D * .42, -.028 + .006, .020, 2), grn, dens=1.1); 
fy = -.028 + .006 - D * .42; k.add(p, slab(W - .055, H - .055, .080, .008, fy + .003, .003, 1), front, dens=1.2)
k.special(p, plane(W - .115, .93, '-Y', c=(0, fy - .0095, C + .055)), 'screen')
for i, w in ((-1, .135), (0, .15), (1, .135)): k.add(p, at(prism(rrect(w, .062, .029, 4), .016, .006, 2), (i * .185, fy - .003, .092), Y), grn, dens=2.)
k.add(p, at(prism(rrect(.15, .022, .0105, 4), .004, 0), (0, fy - .004, H - .062), Y), metal('#6d6c68', .45, 0, .3, 1.), dens=2); k.add(p, at(cyl(.013, .004, 0, 10), (.13, fy - .004, H - .062), Y), flat('#0a0a10', .1), dens=2)
k.add(p, box(.014, .045, .22, .006, 2, 'vol', (-W / 2 - .003, .0, .95)), chrome); k.add(p, box(.014, .045, .10, .006, 2, 'cam', (W / 2 + .003, .0, .30)), chrome); k.add(p, box(.12, .045, .014, .006, 2, 'pow', (.16, .0, H + .002)), chrome)
k.add(p, at(lathe(rp([(0, 0), (.062, 0), (.062, .006, .003), (.048, .009), (.044, .005), (0, .004)]), 20), (0, D * .5 - .001, H - .17), (-pi / 2, 0, 0)), chrome, dens=1.6); k.special(p, at(lathe([(.043, .0062), (0, .0085)], 16), (0, D * .5 - .001, H - .17), (-pi / 2, 0, 0)), 'glass')
k.add(p, at(prism(rrect(.16, .05, .012, 3), .004, 0), (-.18, D * .5 - .001, .16), (-pi / 2, 0, 0)), flat('#0c100e', .8), dens=1.2)
k.finish(view=(-26, 6), close=(Vector((.15, -.05, .22)), .28))
