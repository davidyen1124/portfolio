"""Industrial push button: painted cast enclosure, turned steel collar, tintable cap. base, cap (pivot at the collar, travels -.14)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('button', 1024); base = k.part('base'); cap = k.part('cap', (0, 0, .55))
grey = paint('#8d9290', '#8f8d88', .62, .42, .6, .85, .0035, prime='#3a3f3d', rust=.25)
steel = metal('#b3b0a9', .28, .0, .8, .8, .25, spot=.3); scr = drive(steel, .052); blk = rubber('#1b1b1c', .7, .5)
k.add(base, prism(rrect(1.43, 1.23, .10, 2), .035, .0, z=0), blk, dens=.4)
k.add(base, prism(rrect(1.48, 1.28, .12, 3), .365, .022, 1, z=.03), grey)
k.add(base, prism(rrect(1.44, 1.24, .10, 2), .02, 0, z=.39), blk, dens=.4)
k.add(base, prism(rrect(1.50, 1.30, .13, 4), .065, .022, 2, z=.405), grey)
for x in (-1, 1):
    for y in (-1, 1): k.add(base, at(stud(.052, .022), (x * .645, y * .545, .462), (0, 0, x * .9 + y * .35)), scr, dens=1.5)
# collar: stepped nut, open inside so the cap can sink
k.add(base, lathe(rp([(.61, .46, .0), (.61, .505, .014), (.585, .515, .008), (.585, .558, .016, 2), (.545, .566, .010), (.532, .55), (.528, .47)], n=1), 36), steel, dens=1.2)
k.add(base, lathe(rp([(.529, .52), (.529, .559, .0), (.546, .5665), (.546, .52)]), 44), blk, dens=.5) if 0 else None
white = plastic('#e9e6e0', .30, .0008, 1., .7, .25, .28, .5, '#4a4038', 60, .05)
k.add(cap, lathe(rp([(0, .43), (.525, .43), (.525, .655, .05, 3), (.44, .712, .2, 1), (.25, .742, .2, 1), (0, .75)]), 36), white, final='tint', dens=1.3)
k.special(base, plane(1.2, .32, '-Y', c=(0, -.644, .2125)), 'print')
k.finish(close=(Vector((.35, -.45, .5)), .28))
