"""Cast-iron industrial socket block; the plug's face goes against its left side? no: the plug points +x, so the block's mouth looks to -x. lamp = glow on the front."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('socket', 512, 4, seed=16); k.glue = True; lod(1, 2); p = k.part('socket'); W, D, H = 1.3, .9, 1.6; cz = .42 + .30
iron = paint('#3d5147', '#66615b', .65, .5, .6, .95, .006, rust=.8, er=.028, prime='#6a3a22'); thin = paint('#3d5147', '#66615b', .5, .5, .6, .95, .004, rust=.8, er=.012, prime='#6a3a22'); steel = metal('#8d8982', .36, .15, .9, .9, .4, '#4a3020', spot=.6); bak = plastic('#17130f', .32, .001, .6, .7, .2)
b = box(W - .16, D + .09, H - .1, .09, 4, 'body', (.08, 0, H / 2 + .05)); X = (0, -pi / 2, 0); cav = at(cyl(.437, .9, 0, 28), (-.18, 0, cz), X)      # mouth towards -x
sh = at(lathe(rp([(0, .0), (.56, .0), (.53, .12, .03), (.53, .16, .02), (0, .16)]), 28), (-.40, 0, cz), X); [bake_xf(o) for o in (sh, cav)]; 
for o in (sh, cav, b): 'uv' in o and o.__delitem__('uv')
boo(b, sh, 'UNION'); boo(b, cav); k.add(p, b, iron, smart=50, dens=1.)
k.add(p, box(W, D + .28, .07, .025, 2, 'base', (.0, 0, .035)), thin, dens=.8)
for x in (-1, 1):
    for y in (-1, 1): k.add(p, at(stud(.062, .035, 6), (x * (W / 2 - .10), y * .505, .068), (0, 0, x + y * .4)), steel, dens=1.2)
# insulator with three sleeves deep in the mouth
k.add(p, at(lathe(rp([(.0, .0), (.10, .0), (.44, .0)]), 28), (.02, 0, cz), X), bak, dens=.8)
for a in (pi / 2, pi / 2 + tau / 3, pi / 2 - tau / 3): k.add(p, at(lathe(rp([(0, -.02), (.052, -.02), (.052, .03), (.082, .035), (.075, 0)]), 12), Vector((.02, 0, cz)) + Vector((0, cos(a), sin(a))) * .19, X), metal('#b08a45', .35), dens=1)
# cover plate, screws, lamp with a guard, conduit gland on top
k.add(p, at(prism(rrect(.86, .52, .06, 3), .035, .012, 2), (.12, -D / 2 - .040, H - .36), (pi / 2, 0, 0)), thin)
for x in (-1, 1):
    for z in (-1, 1): k.add(p, at(stud(.036, .02, 10), (.12 + x * .36, -D / 2 - .075, H - .36 + z * .19), (pi / 2, 0, x * .5 + z)), drive(steel, .036, 'slot'), dens=1.5)
k.add(p, at(lathe(rp([(.11, .0), (.165, .0), (.165, .05, .015), (.125, .065, .01), (.115, .03)]), 22), (.12, -D / 2 - .075, H - .36), (pi / 2, 0, 0)), steel, dens=1.2)
k.special(p, at(lathe([(.118, .02), (.112, .06), (.085, .095), (.045, .115), (0, .12)], 18), (.12, -D / 2 - .075, H - .36), (pi / 2, 0, 0)), 'glow')
k.add(p, lathe(rp([(0, H - .02), (.20, H - .02), (.20, H + .02, .01), (.0, H + .02)]), 6), steel) if 0 else None
k.finish(view=(-38, 10), close=(Vector((-.45, -.3, .75)), .45), glow='#8dffb0')
