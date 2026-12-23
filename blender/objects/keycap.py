"""Novelty Esc key: a big red cap with a dished top, print on it, hollow underneath like a real one."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('keycap', 1024, 2, seed=36); p = k.part('keycap'); H = 1.2; m = 9; n_ = 8 * m
def ring(w, d, r, cy=0): return rrect(w, d, r, m - 1, 0, cy)
rows = [(1.40, 1.40, .10, 0, .10), (1.62, 1.62, .13, 0, .0), (1.70, 1.70, .15, 0, .0), (1.70, 1.70, .15, 0, .03)]; prof = [(t, 1.70 - (1.70 - 1.22) * (t ** 1.12), .15 + .10 * t, .06 * t) for t in np.linspace(.08, .90, 7)]
V, F = [], []; R_ = [(1.02, .11, .03, .84), (1.44, .11, 0, .012), (1.47, .115, 0, 0), (1.68, .145, 0, 0), (1.70, .15, 0, .02)] + [(w, r, cy, H * t) for t, w, r, cy in prof] + [(1.20, .25, .055, H * .955), (1.13, .25, .056, H * .990), (1.04, .22, .057, H * .998)]
for w, r, cy, z in R_: V += [(x, y, z) for x, y in ring(w, w, r, cy)]
q = len(ring(1, 1, .1)); 
for i in range(len(R_) - 1): F += [(i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j) for j in range(q)]
for s in (.86, .72, .58, .44, .30, .15): V += [(x * s, .057 + (y - .057) * s, H * .998) for x, y in ring(1.04, 1.04, .22, .057)]
b = len(R_) - 1
for i in range(b, b + 6): F += [(i * q + j, i * q + (j + 1) % q, (i + 1) * q + (j + 1) % q, (i + 1) * q + j) for j in range(q)]
F += [tuple((b + 6) * q + j for j in range(q)), tuple(range(q))[::-1]]; o = outward(mk('cap', V, F))
dish = lambda x, y: -.085 * max(0, 1 - (x / .60) ** 2 * .55 - ((y - .057) / .60) ** 2 * .75) if True else 0
deform(o, lambda v: Vector((v.x, v.y, v.z + (dish(v.x, v.y) * smst(v.z, H * .9, H * .985) if v.z > H * .85 else 0))))
hi = dup(o); sub(hi, 2); sculpt(hi, lambda P, N_: fbm(P, 1.6, 3, .5, 4) * .008); convex(hi, 30)
def red(n):
    cv = n.attr('cvx', 'Fac'); w = n.noise(7, 6, .7); c = n.mix(n.noise(1.4, 4, .6), '#b4231a', '#cf3422'); s = n.gr('scratch', .45); shine = n.ss(n.up(), .8, .98) * n.ss(n.noise(1.5, 3), .3, .6); e = n.ss(cv + (w - .5) * 1.2, .8, 1.4); c = n.mix(e * .22, c, '#e8705a'); c = n.mix(s * .35, c, '#e58d78'); dd = n.cav(.14) * n.ss(n.noise(4, 5, .65), .3, .65); c = n.mix(dd * .35, c, '#4a120c'); du = n.gr('dust', .5) + n.ss(n.up(), .4, .95) * n.ss(n.noise(5, 6, .7), .5, .8) * .4; c = n.mix(du * .22, c, '#b3a193')
    return out(c, n.clamp(.42 - shine * .16 - e * .1 + n.gr('smudge', .5) * .28 + s * .1 + dd * .3 + du * .25), 0, n.noise(75, 2, .6) * .0022 * (1 - shine * .7) - s * .0012, 0)
lo = o; k.hi(hi, red); k.add(p, lo, None, high=[hi], cage=.03, dist=.08, sharp=50, wn=False)
stem = lathe(rp([(0, .06), (.27, .06), (.27, 1.0), (0, 1.0)], n=1), 20)
def cross(n): d = red(n) if False else plastic('#b4231a', .45, .002)(n); x, y, z = n.L(); c = n.max(n.ss(n.abs(x), .045, .04) * n.ss(n.abs(y), .19, .18), n.ss(n.abs(y), .045, .04) * n.ss(n.abs(x), .19, .18)); d['color'] = n.mix(c, d['color'], '#180605'); return d
k.add(p, stem, cross, dens=.2)
pr = plane(.68, .50, '+Z', sx=8, sy=6, c=(0, .057, 0)); deform(pr, lambda v: Vector((v.x, v.y, H * .998 + dish(v.x, v.y) + .009))); k.special(p, pr, 'print')
k.finish(view=(-26, 24), close=(Vector((.35, -.4, 1.05)), .42), back=(150, 10))
