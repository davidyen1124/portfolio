"""The arrow pointer as a cast sign: black enamel face, white enamel rim, standing on its corner in a small steel foot."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('cursor', 1024, seed=14); k.glue = True; p = k.part('cursor')
# classic pointer, tip up-left, in its own units, then turned so it leans the usual way
raw = [(0, 0), (0, -1.72), (.40, -1.34), (.655, -1.94), (.93, -1.82), (.675, -1.235), (1.22, -1.235)]
def off(P, d):      # inset polygon by d
    n = len(P); o = []; A_ = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); s = 1 if A_ > 0 else -1
    for i in range(n):
        a, b, c = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % n]); u = (b - a).normalized(); v = (c - b).normalized(); n1 = Vector((-u.y, u.x)) * s; n2 = Vector((-v.y, v.x)) * s; m = (n1 + n2); m /= max(m.dot(n1), .2); o.append(tuple(b + m * d))
    return o
S = 1.19; raw = [(x * S, y * S) for x, y in raw]; out_ = off(raw, -.085); Z0 = .30; mn_ = min(y for _, y in out_); sh = lambda P: [(x - .62, y - mn_ + Z0 - .06) for x, y in P]
white = paint('#dcd8cd', '#7d7a75', .47, .14, .35, .6, .0004, rust=.25, er=.054, tone='#4a3a28', prime='#4b4a48'); black = paint('#0c0c0f', '#7d7a75', .36, .09, .16, .35, .0002, rust=0., er=.046, tone='#5a4a38', prime='#3c3b3b')
Y = (pi / 2, 0, 0)
bodyo = prism(rpoly(sh(out_), .075, 4), .27, .045, 3); boo(bodyo, prism(rpoly(sh(off(raw, .03)), .05, 4), .2, 0, z=.225)); k.add(p, at(bodyo, (0, .135, 0), Y), white)
face = prism(rpoly(sh(off(raw, .045)), .045, 4), .115, .035, 3); deform(face, lambda v: v); k.add(p, at(face, (0, -.06, 0), Y), black, dens=1.3)
steel = metal('#8b8883', .36, .2, .9, .9, .4, '#4a3020', spot=.6)
lx = sum(q[0] for q in sh(raw)[3:5]) / 2; k.add(p, box(.94, .62, .055, .016, 2, 'foot', (.0, 0, .0275)), steel, dens=.9)
for y in (-1, 1): k.add(p, box(.30, .035, .34, .010, 1, 'jaw', (lx, y * .157, .20)), steel); k.add(p, at(screwhead(.045, .022, 'hex'), (lx, y * .176, .27), (pi / 2 * (1 if y < 0 else -1), 0, .4)), steel, dens=1.5)
k.add(p, box(.30, .30, .09, .012, 1, 'seat', (lx, 0, .09)), steel, dens=.5)
for s in (-1, 1): k.add(p, at(screwhead(.05, .02), (s * .38, -.21 * s, .054), (0, 0, s)), steel, dens=1.4)
k.finish(view=(-22, 8), close=(Vector((.0, -.15, 1.6)), .6), close2=(Vector((lx, -.2, .2)), .4))
