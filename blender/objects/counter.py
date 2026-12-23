"""Mechanical counter: chrome case with a window, six number wheels (case, d0 … d5). A wheel turned by +36° about x shows the next digit (it comes from above)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('counter', 1024, 2, seed=22); c = k.part('case'); ZC, YC, RW, WW = .56, -.02, .405, .335; ART = os.path.dirname(os.path.abspath(__file__)) + '/../build/art'
chrome = metal('#c4c2bc', .10, 0, .7, .75, .35, '#5e5142', spot=.35, dents=.003, smudge=.24); blk = paint('#17181a', '#8c8780', .5, .4, .5, .7, .0015); br = metal('#b08a48', .3, 0, .5, .7, .4); ink = flat('#0c0b0a', .7)
# case: rounded profile swept in x, window cut through the front, hollow behind it
sec = rpoly([(-.50, .10, .12), (.50, .10, .12), (.50, 1.02, .34), (-.50, 1.02, .34)], n=6)       # (y, z)
o = at(prism([(-y, z) for y, z in sec][::-1], 2.60, .05, 3), (0, 0, 0)); o.data.transform(Matrix.Translation((-1.30, 0, 0)) @ Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); outward(o)
WX = 6 * WW + .05; cv_ = cyl(.437, WX, 0, 40); cv_.data.transform(Matrix.Rotation(pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, -WX / 2))); at(cv_, (0, YC, ZC)); bake_xf(cv_); boo(o, cv_); win = prism(rrect(WX - .02, .47, .05, 4), .6, 0); at(win, (0, -.20, ZC), (pi / 2, 0, 0)); boo(o, win)
if 'uv' in o: del o['uv']
k.add(c, o, chrome)
fr = prism(rrect(WX + .12, .60, .09, 5), .035, .012, 2, holes=[rrect(WX - .04, .45, .045, 4)]); k.add(c, at(fr, (0, -.488, ZC), (pi / 2, 0, 0)), chrome, dens=1.2)
for s in (-1, 1):
    k.add(c, at(lathe(rp([(0, 0), (.44, 0), (.44, .03, .012), (.36, .045, .01), (0, .045)]), 36), (s * 1.30, 0, ZC), (0, s * pi / 2, 0)), chrome, dens=.8)
    for y, z in ((-.30, .22), (.30, .22), (-.27, .86), (.27, .86)): k.add(c, at(stud(.045, .022, 10), (s * 1.299, y, z), (0, s * pi / 2, 0)), drive(chrome, .045, 'slot'), dens=1.5)
# reset knob on the right, thumb lever on the left
k.add(c, at(lathe(rp([(.07, 0), (.07, .05), (.17, .06, .01), (.185, .08, .01), (.185, .15, .012), (.12, .165, .01), (0, .165)]), 24), (1.335, 0, ZC), (0, pi / 2, 0)), br, dens=1.2)
for i in range(12): t = tau * i / 12; k.add(c, at(box(.075, .018, .03, .004, 1), (1.45, .185 * cos(t), ZC + .185 * sin(t)), (t - pi / 2, 0, 0)), br, dens=.5)
k.add(c, at(cyl(.09, .07, .01, 16), (-1.40, 0, ZC), (0, pi / 2, 0)), chrome); lv = sweep(smoothpath([(-1.385, 0, ZC), (-1.39, -.16, ZC + .22), (-1.39, -.40, ZC + .40), (-1.39, -.58, ZC + .43)], 5), rrect(.035, .13, .012, 2), scale=[1 + .3 * smst(i / 15, .7, 1) for i in range(16)], up=(1, 0, 0)); k.add(c, lv, chrome, dens=1.3)
# base plate with ears
k.add(c, prism(rrect(2.96, 1.06, .09, 4), .055, .015, 2, z=.03), blk); k.add(c, prism(rrect(2.90, 1.0, .07, 3), .032, 0), rubber('#1a1a1b', .8), dens=.2); k.add(c, box(2.5, .86, .06, 0, c=(0, 0, .105)), ink, dens=.1)
for x in (-1.39, 1.39):
    for y in (-.42, .42): k.add(c, at(stud(.04, .02, 10), (x * .985, y, .084)), drive(chrome, .04, 'cross'), dens=1.6)
# wheels: digits run up the front
def wheel(n):
    x, y, z = n.L(); an = n.m('ARCTAN2', z, -y) / tau; v = n.xyz(x / .30 + .5, n.m('FRACT', an + .05), 0); m = n.bw(n.img(f'{ART}/digits.png', 1., v, True, box=False, ext='EXTEND')) * n.ss(n.m('SQRT', y * y + z * z), RW - .012, RW - .006) * n.ss(n.abs(x), .150, .146)
    m = m * n.ss(n.noise(26, 5, .75), .22, .38); base = plastic('#141415', .42, .0015, .7, .5, .5, .3, .35)(n); w = n.mix(n.noise(9, 4, .6), '#d9d2bf', '#ece7d8'); base['color'] = n.mix(m, base['color'], w); base['rough'] = n.mf(m, base['rough'], .55); base['bump'] = base['bump'] + m * .0025; return base
W0 = None
for i in range(6):
    x = (i - 2.5) * WW; d = k.part(f'd{i}', (x, YC, ZC)); h = WW / 2 - .012
    o = lathe(rp([(.10, -h), (RW - .03, -h), (RW, -h + .012, .008), (RW, h - .012, .008), (RW - .03, h), (.10, h)], n=1), 40); o.data.transform(Matrix.Rotation(pi / 2, 4, 'Y')); k.add(d, at(o, (x, YC, ZC)), wheel, dens=1.6, same=W0); W0 = W0 or o
    g = lathe(rp([(.06, -h - .010), (.30, -h - .010), (.30, -h), ], n=1), 20) if False else None
ax = cyl(.095, WX, 0, 10); ax.data.transform(Matrix.Rotation(pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, -WX / 2))); k.add(c, at(ax, (0, YC, ZC)), chrome, dens=.2)
k.finish(view=(-20, 16), close=(Vector((-.5, -.45, .55)), .5), pose=lambda o: [o[f'd{i}'].matrix_world.__imatmul__(Matrix.Rotation(radians(36 * v), 4, 'X')) if False else setattr(o[f'd{i}'], 'matrix_world', o[f'd{i}'].matrix_world @ Matrix.Rotation(radians(36 * v), 4, 'X')) for i, v in enumerate((0, 1, 2, 3, 7, 9))])
