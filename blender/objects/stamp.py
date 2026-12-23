"""Wooden-handled office stamp; rubber face underneath = print (1.7 x .8, reads from below)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('stamp', 1024, seed=17); lod(1, 3); p = k.part('stamp'); W, D = 1.78, .88
hw = wood('lacquered_cherry_wood', .55, (0, pi / 2, 0), '#8a3a22', .35, .26, .004, .9, .8); bw = wood('walnut_veneer', .5, (0, 0, pi / 2), None, 0, .42, .005, .9, .9); br = metal('#b5924c', .28, .15, .8, .9, .5, '#4a3517', spot=.4); red = lambda n: out(n.mix(n.noise(4, 5), '#7d1512', '#a3241d'), n.clamp(.55 + n.noise(9, 4) * .3), 0, n.noise(30, 3) * .003)
k.add(p, box(1.72, .82, .055, .006, 1, 'rubber', (0, 0, .0325)), red, dens=.8); k.special(p, plane(1.7, .8, '-Z', c=(0, 0, .0)), 'print'); [o for o in ()]
k.add(p, box(W, D, .30, .035, 3, 'block', (0, 0, .205)), bw)
k.add(p, lathe(rp([(0, .35), (.27, .35, .01), (.27, .385, .012), (.17, .40, .02), (.155, .47, .01), (0, .47)]), 32), br, dens=1.4)
prof = [(0, .455), (.13, .455), (.135, .475), (.128, .50)] + [(q.x, q.z) for q in smoothpath([(r, 0, z) for r, z in ((.108, .53), (.094, .62), (.104, .74), (.135, .88), (.160, 1.02), (.160, 1.16), (.138, 1.28), (.130, 1.34), (.158, 1.41), (.222, 1.50), (.268, 1.60), (.278, 1.70), (.246, 1.80), (.165, 1.87), (.07, 1.897))], 2)] + [(0, 1.90)]
k.add(p, lathe(prof, 26), hw, dens=1.5)
k.add(p, box(.34, .012, .10, .003, 1, 'plate', (0, -D / 2 - .003, .21)), br, dens=1.6)
for s in (-1, 1): k.add(p, at(stud(.016, .008, 8), (s * .145, -D / 2 - .009, .21), (pi / 2, 0, .4 * s)), drive(br, .016, 'slot'), dens=2)
k.finish(view=(-24, 9), close=(Vector((0, -.3, .4)), .5), close2=(Vector((0, 0, 1.5)), .45))
