"""Modern black smartphone standing up: steel-rimmed slab, glass front = screen, camera island behind."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('phone', 512, 4, seed=9); p = k.part('phone'); W, H, D = .76, 1.60, .085; C = H / 2
rim = metal('#3b3c40', .24, .0, .5, .5, spot=.05, smudge=.25); blkg = lambda n: out(n.mix(n.gr('dust', .8) * .5, '#050506', '#5b5650'), n.clamp(.05 + n.gr('smudge', .55) * .22), 0, None, 0)
def backg(n): c = n.mix(n.gr('scratch', .5) * .35, n.mix(n.noise(2, 3), '#131416', '#1b1c20'), '#50525a'); c = n.mix(n.gr('dust', .7) * .6, c, '#8a8478'); return out(c, n.clamp(.30 + n.gr('smudge', .5) * .32), 0, n.noise(160, 1) * .0004, 0)
Y = (pi / 2, 0, 0); X = (0, 0, C)
def slab(w, h, r, t, y, b, seg=2, n=6): o = prism(rrect(w, h, r, n), t, b, seg, ang=60); return at(o, (0, y, C), Y)      # grows from y towards -y
k.add(p, slab(W, H, .125, D - .012, D / 2 - .006, .018, 3, 7), rim, dens=1.2)
k.add(p, slab(W - .018, H - .018, .118, .010, -D / 2 + .008, .003, 1, 7), blkg, dens=.4)
k.special(p, plane(W - .06, H - .06, '-Y', c=(0, -D / 2 - .0055, C), poly=rrect(W - .06, H - .06, .098, 8)), 'screen')
k.add(p, slab(W - .018, H - .018, .118, .010, D / 2 + .001, .004, 1, 7), backg, dens=1.)
# camera island
bx, bz = -.17, C + .52; bl = prism(rrect(.34, .34, .085, 5), .022, .008, 2); k.add(p, at(bl, (-bx, D / 2 - .004, bz), (-pi / 2, 0, 0)), backg, dens=1.6)
for dx, dz in ((-.075, .075), (-.075, -.075), (.080, 0)):
    k.add(p, at(lathe(rp([(0, 0), (.060, 0), (.060, .014, .004, 1), (.050, .016), (.048, .010), (.030, .009), (.024, .006), (0, .008)]), 24), (-bx + dx, D / 2 + .017, bz + dz), (-pi / 2, 0, 0)), rim, dens=2.); k.special(p, at(lathe([(.048, .0135), (0, .0145)], 24), (-bx + dx, D / 2 + .017, bz + dz), (-pi / 2, 0, 0)), 'glass')
k.add(p, at(lathe([(.020, 0), (.018, .003), (0, .003)], 12), (-bx + .075, D / 2 + .018, bz + .11), (-pi / 2, 0, 0)), plastic('#e8dfb8', .3), dens=2)
# keys, antenna breaks, port
for s, z, l in ((1, 1.12, .20), (-1, 1.22, .115), (-1, 1.06, .115), (-1, 1.36, .06)): k.add(p, box(.012, .030, l, .005, 2, 'key', (s * (W / 2 + .002), 0, z)), rim, dens=1.4)
for s in (-1, 1):
    for z in (.16, 1.44): k.add(p, box(.004, D - .034, .010, 0, 1, 'ant', (s * (W / 2 - .0012), 0, z)), plastic('#1a1b1d', .5))
port = prism(rrect(.090, .030, .0149, 4), .003, 0); k.add(p, at(port, (0, 0, .0005), (0, 0, 0)), plastic('#050505', .7)); 
k.finish(view=(-24, 5), close=(Vector((.0, -.05, 1.35)), .28), close2=(Vector((0, -.04, .2)), .28))
