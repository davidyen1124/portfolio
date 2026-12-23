"""Gilt two-handled cup on a green marble base with an engraved plate (print)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('trophy', 1024, seed=18); lod(1, 2); p = k.part('trophy')
def gold(n):
    """gilt that was polished for years: bright on what sticks out, brown lacquer and polish residue left in the corners"""
    d = metal('#d2a352', .16, 0, .7, .5, 0, dents=.004, spot=.25, tone='#2a1a0a', smudge=.26)(n); cv = n.cav(.10, .20, .80); b = n.noise(7, 6, .7); t = n.clamp(n.ss(cv + (b - .5) * .45, .16, .85)); f = n.ss(n.noise(1.3, 4, .6), .50, .78) * .28; c = n.mix(f, d['color'], '#a8742a'); c = n.mix(t * .80, c, n.mix(b, '#2c1a0a', '#5f3f18')); sp = n.ss(n.gr('pits', .7), .35, .9); c = n.mix(sp * .5, c, '#4a2f12')
    d['color'] = c; d['rough'] = n.clamp(d['rough'] + t * .36 + f * .25 + sp * .3); d['metal'] = 1 - t * .30; return d
brass = metal('#b8904a', .26, .25, .6, .8, .4, '#4a2f14', spot=.3)
def marble(n):
    w = n.noise(2.4, 8, .66, .9); q = n.noise(1.3, 3, .5, color=True); v_ = n.vm('ADD', n.P(), n.scaled(q, .9)); br = n.voro(3.1, 'DISTANCE_TO_EDGE', v=v_); br2 = n.voro(7.5, 'DISTANCE_TO_EDGE', v=v_); c = n.mix(n.ss(w, .34, .66), '#081c14', '#17442f'); c = n.mix(n.ss(n.noise(6, 6, .7), .52, .72) * .5, c, '#2c6549')
    m1 = n.ss(br, .030, .004) * n.ss(n.noise(3, 4, .6), .42, .58); m2 = n.ss(br2, .030, .006) * n.ss(n.noise(4, 4, .6, v=v_), .48, .66); c = n.mix(m1 * .75, c, '#b9cdbb'); c = n.mix(m2 * .4, c, '#8fb39d')
    c = n.mix(n.ss(n.noise(22, 4, .7), .55, .8) * .3, c, '#0a1f17'); c = n.mix(n.edge(.03) * .35, c, '#7fa893'); c, d = dirt(n, c, .7, '#1d1a14'); return out(c, n.clamp(grubby(n, .13, .2) + d * .4 + n.gr('scratch', .5) * .15), 0, n.gr('scratch', .5) * -.0008, .008)
k.add(p, box(1.30, 1.10, .20, .022, 2, 'plinth', (0, 0, .10)), marble); k.add(p, box(1.06, .88, .42, .02, 2, 'block', (0, 0, .41)), marble); 
k.add(p, box(1.10, .92, .035, .012, 2, 'fillet', (0, 0, .2175)), brass, dens=.6)
cup_ = rp([(0, .62), (.36, .62, .008), (.37, .66, .015), (.33, .70, .02), (.22, .74, .05), (.10, .84, .08), (.075, .93, .03), (.12, .97, .025), (.12, 1.0, .02), (.075, 1.03, .02), (.085, 1.09, .05), (.19, 1.16, .06), (.40, 1.32, .16), (.535, 1.62, .25), (.555, 2.02, .1), (.60, 2.28, .08), (.625, 2.30, .010), (.628, 2.335, .012), (.60, 2.345, .008), (.565, 2.27, .06), (.52, 2.0, .1), (.50, 1.65, .2), (.37, 1.38, .15), (.18, 1.25, .05), (0, 1.23)], n=1)
k.add(p, lathe(cup_, 40), gold, dens=1.15)
k.add(p, lathe(rp([(.548, 1.735), (.566, 1.745, .008), (.568, 1.775, .008), (.550, 1.785)]), 44), gold); k.add(p, lathe(rp([(.40, 1.352), (.425, 1.345, .006), (.442, 1.372, .006), (.43, 1.385)]), 44), gold)
# reeded lower bowl: soft lobes
for i in range(20):
    a = tau * i / 20; q = [Vector((r * cos(a), r * sin(a), z)) for r, z in ((.10, 1.10), (.205, 1.158), (.315, 1.235), (.405, 1.335))]; k.add(p, tube(q, [.008, .026, .034, .010], 6, up=(0, 0, 1)), gold, dens=.7)
for s in (-1, 1):
    h = smoothpath([(s * x, 0, z) for x, z in ((.53, 2.03), (.61, 2.14), (.74, 2.235), (.88, 2.20), (.955, 2.05), (.94, 1.86), (.85, 1.70), (.72, 1.575), (.585, 1.485), (.44, 1.44))], 5); m = len(h); r = [.028 + .024 * sin(pi * (i / (m - 1)) ** .8) + (.012 * smst(i / (m - 1), .85, 1)) for i in range(m)]; k.add(p, tube(h, r, 10, up=(0, 1, 0)), gold, dens=1.1)
    for i_, rr in ((14, .062), (30, .058)): c_ = h[i_]; q = (h[i_ + 1] - h[i_ - 1]).normalized(); o = lathe(rp([(.03, -.030), (rr, -.018, .008), (rr + .006, 0, .008), (rr, .018, .008), (.03, .030)], n=1), 14); o.data.transform(Vector((0, 0, 1)).rotation_difference(q).to_matrix().to_4x4()); k.add(p, at(o, c_), gold, dens=1.2)
    for z_, x_ in ((2.045, .538), (1.44, .465)): o = lathe(rp([(0, -.02), (.085, -.02), (.080, .006, .01), (.045, .022, .01), (0, .022)], n=2), 16); o.data.transform(Matrix.Rotation(s * pi / 2, 4, 'Y')); k.add(p, at(o, (s * x_, 0, z_)), gold, dens=1.1)
k.add(p, box(.78, .022, .26, .006, 1, 'plate', (0, -.449, .41)), brass, dens=1.2); k.special(p, plane(.72, .20, '-Y', c=(0, -.465, .41)), 'print')
for s in (-1, 1): k.add(p, at(stud(.014, .008, 8), (s * .373, -.46, .41), (pi / 2, 0, s)), drive(brass, .014, 'slot'), dens=2)
k.finish(view=(-18, 8), close=(Vector((.2, -.3, 1.75)), .55), close2=(Vector((0, -.4, .6)), .55))
