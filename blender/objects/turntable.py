"""Record player: walnut plinth, aluminium platter with a chocolate-coloured record (label = print), S-shaped arm on its post."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('turntable', 1024, 2, seed=20); PC = (-.55, -.05, .60); AC = (1.62, 1.08, .60); b = k.part('plinth'); p = k.part('platter', PC); a = k.part('arm', AC)
wal = wood('walnut_veneer', .30, rough=.27, wear=.3, ramp=(.128, .200, '#1d0e06', '#8f5c34'), dust=.10, bump=.002); alu = metal('#b9b8b3', .3, .5, .5, .5, .1, spot=.25); chrome = metal('#c9c7c1', .12, 0, .5, .6, .15, spot=.2); blk = plastic('#17171a', .5, .002, .4, .5, .4, .25, .5); rub = rubber('#17171a', .75, .6)
# plinth
k.add(b, grainx(prism(rrect(4.4, 3.5, .10, 4), .275, .02, 2, z=.17)), wal, dens=.8); k.add(b, prism(rrect(4.34, 3.44, .08, 3), .03, 0, z=.44), flat('#0d0b0a', .8), dens=.2); k.add(b, grainx(prism(rrect(4.4, 3.5, .10, 4), .115, .028, 3, z=.465)), wal, dens=1.)
for x in (-1.8, 1.8):
    for y in (-1.38, 1.38): k.add(b, at(lathe(rp([(0, .03), (.25, .03), (.27, .05, .01), (.27, .10), (.235, .115, .01), (.235, .175)], n=1), 20), (x, y, 0)), alu, dens=.6); k.add(b, at(cyl(.24, .032, .006, 20, n=1), (x, y, 0)), rub, dens=.3)
k.add(b, at(lathe(rp([(0, 0), (.215, 0), (.215, .012, .004), (.175, .014), (.172, .085, .010), (.160, .095, .006), (0, .092)]), 24), (-1.86, -1.42, .58)), alu); k.add(b, at(box(.012, .09, .006, 0, c=(0, .10, .096)), (-1.86, -1.42, .58), (0, 0, .5)), flat('#b0362c', .5))
for x in (-1.46, -1.22): k.add(b, at(cyl(.075, .045, .01, 16), (x, -1.52, .58)), alu)
k.add(b, at(prism(rrect(.20, 1.15, .03, 3), .012, .004, 1), (1.93, -.95, .58)), blk); k.add(b, at(box(.012, 1.0, .004, 0), (1.93, -.95, .594)), flat('#050505', .9)); k.add(b, at(box(.15, .085, .06, .015, 2), (1.93, -.80, .622)), alu, dens=1.3)
for i in range(9): k.add(b, at(box(.035 if i % 4 else .06, .006, .002, 0), (1.93 - .075, -.95 + (i - 4) * .11, .5935)), flat('#a9a8a2', .6), dens=.6)
k.add(b, at(lathe(rp([(0, 0), (.40, 0), (.40, .035, .012), (.33, .05, .01), (.0, .05)]), 28), (AC[0], AC[1], .578)), blk); k.add(b, at(lathe([(.045, 0), (.045, .20), (.03, .21)], 12), (AC[0] + .005, .18, .58)), chrome)      # arm rest
k.add(b, at(sweep([(.075 * cos(t), 0, .275 + .075 * sin(t)) for t in np.linspace(pi * .85, pi * 2.15, 8)], [(-.012, -.05), (.012, -.05), (.012, .05), (-.012, .05)], up=(0, 1, 0)), (AC[0] + .005, .18, .58)), blk)
# platter + record
def rim(n):
    d = alu(n); x, y, z = n.L(); an = n.m('ARCTAN2', y, x) / tau
    for z0, c in ((.040, 150), (.068, 160), (.096, 170)): m = n.ss(n.abs(n.m('FRACT', an * c) - .5), .30, .22) * n.ss(n.abs(z - z0), .0095, .0075) * n.ss(n.m('SQRT', x * x + y * y), 1.50, 1.515); d['color'] = n.mix(m * .9, d['color'], '#1b1a18'); d['metal'] = d['metal'] * (1 - m)
    return d
X, Y, Z = PC
def pp(o, z=0, x=0, y=0): return at(o, (X + x, Y + y, Z + z))
k.add(p, pp(lathe(rp([(0, 0), (1.44, 0), (1.53, .022, .012), (1.53, .112, .008), (1.49, .124, .006), (0, .124)]), 72)), rim, dens=.55); k.add(p, pp(lathe(rp([(1.40, .120), (1.475, .124), (1.475, .137, .004), (1.40, .139)], n=1), 64)), rub, dens=.4)
def vinyl(n):
    x, y, z = n.L(); r = n.m('SQRT', x * x + y * y); v = n.xyz(r, 0, 0); band = n.noise(9, 3, .6, v=v); gap = 0
    for g in (.60, .81, .99, 1.17, 1.30, 1.44): gap = n.max(gap, n.ss(n.abs(r - g), .010, .005))
    dead = n.clamp(n.ss(r, .60, .585) + n.ss(r, 1.445, 1.455)); sm = n.max(gap, dead); gro = n.sin(r * tau * 15) * (1 - sm)
    c = n.mix(band, '#25110a', '#361a0c'); c = n.mix(sm * .5, c, '#241008'); du = n.gr('dust', .45); c = n.mix(n.ss(du, .1, .7) * .16, c, '#a08d7a'); hair = n.gr('scratch', .33); c = n.mix(hair * .3, c, '#8a6a52')
    return out(c, n.clamp(.15 + (band - .4) * .2 + du * .16 + n.gr('smudge', .4) * .10 + hair * .1 - sm * .05), 0, gro * .0011 + n.noise(1.1, 2) * .012, 0)
k.add(p, pp(lathe(rp([(0, .1405), (1.49, .1405), (1.50, .147, .004), (1.49, .155), (1.46, .153), (.56, .153), (.51, .160), (0, .160)], n=1), 72)), vinyl, dens=1.5); k.special(p, pp(plane(1., 1., '+Z', poly=circ(.5, 40), c=(0, 0, .164))), 'print'); k.add(p, pp(lathe(rp([(0, .15), (.036, .15), (.036, .235, .02), (0, .25)]), 14)), chrome, dens=1.5)
# arm, parked along -y; the needle sits at record height
def q(o, loc=(0, 0, 0), rot=(0, 0, 0)): return at(o, (AC[0] + loc[0], AC[1] + loc[1], AC[2] + loc[2]), rot)
k.add(a, q(lathe(rp([(0, .03), (.23, .03), (.23, .07, .015), (.15, .09, .02), (.13, .20, .01), (0, .20)]), 28)), alu); k.add(a, q(box(.30, .15, .17, .025, 3, c=(0, 0, .285))), blk, dens=1.2)
for s in (-1, 1): k.add(a, q(stud(.04, .018, 12), (s * .149, 0, .29), (0, s * pi / 2, 0)), drive(chrome, .04, 'slot'), dens=2)
H = .29; path = smoothpath([(0, .40, H), (0, 0, H), (0, -.75, H - .005), (.10, -1.30, H - .01), (.13, -1.72, H - .015), (.03, -2.12, H - .02)], 6); k.add(a, q(tube(path, .036, 10)), chrome, dens=1.6)
k.add(a, q(lathe(rp([(.0, 0), (.13, 0), (.15, .015, .008), (.15, .17), (.145, .175), (.155, .18), (.155, .23, .012), (0, .23)]), 24), (0, .24, H), (-pi / 2, 0, 0)), metal('#2b2b2d', .35, .3, .5, .5, spot=.3), dens=1.2)
an = atan2(-(.10), -(.40)); hd = Vector((-.10, -.40, 0)).normalized(); rz = atan2(hd.x, -hd.y); h0 = Vector((.03, -2.12, H - .02)); R_ = lambda o, along, side=0, z=0: q(o, tuple(h0 + hd * along + Vector((-hd.y, hd.x, 0)) * side + Vector((0, 0, z))), (0, 0, rz))
k.add(a, R_(at(cyl(.05, .09, .008, 14), (0, 0, 0), (pi / 2, 0, 0)), .0), chrome); k.add(a, R_(box(.17, .40, .028, .010, 2, c=(0, -.27, 0)), .0), blk, dens=1.3); k.add(a, R_(box(.135, .25, .085, .012, 2, c=(0, -.32, -.055)), .0), plastic('#c26a78', .35), dens=1.5)
k.add(a, R_(box(.05, .10, .022, .004, 1, c=(0, -.40, -.104)), .0), flat('#e6dccb', .5), dens=1.5); k.add(a, R_(lathe([(.012, 0), (.002, -.030)], 8), .425, 0, -.108), chrome, dens=1.5)
k.add(a, R_(sweep(smoothpath([(.08, -.33, .0), (.16, -.35, .012), (.24, -.37, .05)], 3), [(-.02, -.005), (.02, -.005), (.02, .005), (-.02, .005)]), 0), chrome, dens=1.3)
for s in (-1, 1): k.add(a, R_(stud(.02, .012, 8), .27, s * .05, .013), chrome, dens=2)
k.finish(view=(-24, 24), close=(Vector((1.35, -1.1, .75)), .62), close2=(Vector((-.55, -1.2, .7)), .7))
