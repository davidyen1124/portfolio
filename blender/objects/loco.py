"""Scale model of a passenger diesel: brushed steel, red band, nose to +x."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from trainkit import *
k = Kit('loco', 1024, 2, seed=51); lod(1, 2); p = k.part('loco')
hw = .555; body = hull(rpoly([(-2.55, .40), (2.28, .40), (2.50, .47), (2.575, .62), (2.565, .95), (2.47, 1.055), (2.24, 1.115), (1.995, 1.45), (1.86, 1.505), (-2.50, 1.505), (-2.55, 1.46)], .05, 3), rpoly([(-hw, .38), (hw, .38), (hw, 1.24), (.47, 1.42), (.32, 1.505), (-.32, 1.505), (-.47, 1.42), (-hw, 1.24)], .09, 3), rpoly([(-2.7, -.7), (2.15, -.7), (2.18, -.56), (2.52, -.36), (2.70, -.12), (2.70, .12), (2.52, .36), (2.18, .56), (2.15, .7), (-2.7, .7)], .16, 4)); bev(body, .012, 2, 38); tag(body, shift=False)
sk = skin('loco_side', 'loco_nose', .36, 1.54, 1.4); far = split(body, lambda n, c: n.y > .6); under = split(body, lambda n, c: n.z < -.8); k.add(p, body, sk, dens=1.35, sharp=30); k.add(p, far, sk, dens=.4, sharp=30); k.add(p, under, blk, dens=.06)
# windows: two in the slope, one each side, door panes
tl = atan2(2.24 - 1.995, 1.45 - 1.115)
for s in (-1, 1):
    o, f = window(.41, .30, .045, .016, .022, False); at(o, (2.105, s * .225, 1.295), Euler((pi / 2 - tl, 0, pi / 2))); k.add(p, o, f, dens=1.5); M = o.matrix_world.copy() if False else (Matrix.Translation((2.105, s * .225, 1.295)) @ Euler((pi / 2 - tl, 0, pi / 2)).to_matrix().to_4x4())
    w = tube([(-.02 * s, -.165, .022), (.05 * s, .06, .032)], .006, 4); w.data.transform(M); k.add(p, w, blk, dens=.8, sharp=0); w = box(.012, .20, .008, 0, c=(.055 * s, .02, .026)); w.data.transform(M @ Matrix.Rotation(-.3 * s, 4, 'Z')); k.add(p, w, rub, dens=.8)
    put = FRONT if s < 0 else BACK; dn = 1.4 if s < 0 else .5
    o, f = window(.27, .26, .035, .014, .02, False); k.add(p, put(o, 1.76, 1.235, s * (hw - .002)), f, dens=dn); o, f = window(.17, .22, .03, .012, .018, False); k.add(p, put(o, 1.41, 1.23, s * (hw - .002)), f, dens=dn)
    rail(k, p, smoothpath([(1.235, s * hw, .50), (1.235, s * (hw + .035), .52), (1.235, s * (hw + .035), 1.05), (1.235, s * hw, 1.07)], 2)); rail(k, p, smoothpath([(1.585, s * hw, .50), (1.585, s * (hw + .035), .52), (1.585, s * (hw + .035), 1.05), (1.585, s * hw, 1.07)], 2))
    for i in range(3): k.add(p, box(.24, .09, .018, .003, 1, c=(1.41, s * (hw - .06 + .012 * (2 - i)), .355 - .085 * i)), blk, dens=.8)
    k.add(p, box(.012, .02, .24, 0, c=(1.30, s * (hw - .04), .28)), blk, dens=.4); k.add(p, box(.012, .02, .24, 0, c=(1.52, s * (hw - .04), .28)), blk, dens=.4)
    # lamps: two in the nose, twin pod on the brow, red markers
    X_ = 2.505; o = lathe(rp([(.075, -.05), (.112, -.03), (.118, .0, .008), (.108, .018, .006), (.090, .010), (.086, -.012)], n=2), 26); k.add(p, NOSE(o, s * .335, .80, X_ - .015), chrome, dens=1.3); o = lathe([(.088, -.008), (.062, .006), (.03, .013), (0, .015)], 20); k.special(p, NOSE(o, s * .335, .80, X_ - .015), 'glow')
    o = lathe(rp([(.045, -.06), (.066, -.04), (.069, 0, .005), (.060, .010, .004), (.050, .002)], n=1), 20); k.add(p, NOSE(o, s * .085, 1.545, 2.02), chrome, dens=1.3); o = lathe([(.051, .0), (.03, .008), (0, .011)], 16); k.special(p, NOSE(o, s * .085, 1.545, 2.02), 'glow')
    k.add(p, NOSE(stud(.026, .022, 10), s * .335, .635, 2.50), plastic('#a3161a', .15), dens=1.4); k.add(p, box(.07, .16, .035, .008, 1, c=(1.70, s * .30, 1.525)), blk, dens=.8) if False else None
k.add(p, box(.34, .34, .13, .035, 2, 'pod', (1.855, 0, 1.545)), sk if False else blk, dens=.9)
rail(k, p, smoothpath([(2.47, -.30, 1.075), (2.50, -.28, 1.125), (2.52, 0, 1.13), (2.50, .28, 1.125), (2.47, .30, 1.075)], 3))
# roof: three fans, silencer, brake blister, horns
for x in (-2.05, -1.50, -.95):
    k.add(p, at(lathe(rp([(.21, 0), (.215, .045, .008), (.195, .055, .006), (.185, .035)], n=1), 26), (x, 0, 1.50)), blk, dens=.8)
    def fan(n): x_, y_, z_ = n.L(); r = n.m('SQRT', x_ * x_ + y_ * y_); a = n.m('ARCTAN2', y_, x_) / tau; w = n.max(n.ss(n.abs(n.m('FRACT', r * 34) - .5), .30, .24), n.ss(n.abs(n.m('FRACT', a * 8) - .5), .06 , .04)); c = n.mix(w, '#090807', '#77736c'); return out(c, .5, w * .8, w * .008, 0)
    k.add(p, at(lathe([(.19, .036), (0, .040)], 24), (x, 0, 1.50)), fan, dens=1.)
k.add(p, prism(rrect(.80, .46, .06, 3), .075, .02, 2, z=1.50), blk, dens=.8) if False else k.add(p, at(prism(rrect(.90, .50, .06, 3), .07, .02, 2), (-.18, 0, 1.495)), metal('#9a9893', .4, .4, .7, 1., .5, '#4a4038', spot=.5), dens=.8); k.add(p, at(prism(rrect(.34, .16, .05, 3), .05, .012, 1), (-.22, 0, 1.56)), gear, dens=.9); k.add(p, at(prism(rrect(.5, .36, .05, 2), .05, .015, 1), (.68, 0, 1.495)), metal('#9a9893', .4, .4, .7, 1., .5, '#4a4038', spot=.5), dens=.8)
for i, y in enumerate((-.10, 0, .10)): o = lathe(rp([(0, 0), (.014, 0), (.016, .10), (.040, .17, .02), (.036, .172), (.012, .11), (0, .11)], n=1), 12); k.add(p, NOSE(o, y, 1.555 + .02 * (i % 2), 1.36), metal('#b08a45', .25, 0, .5, .9, .4), dens=1.3)
k.add(p, box(.05, .28, .03, .005, 1, c=(1.38, 0, 1.52)), blk)
# underneath: frame, tank, pilot, couplers, hoses, bogies
k.add(p, box(4.7, .86, .09, .01, 1, 'frame', (-.1, 0, .375)), blk, dens=.35); tk = prism(rpoly([(-.40, .13), (.40, .13), (.47, .20), (.47, .37), (-.47, .37), (-.47, .20)], .04, 2), 1.30, .015, 1); tk.data.transform(Matrix(((0, 0, 1, -.70), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); outward(tk); k.add(p, tk, blk, dens=.7); [k.add(p, box(.012, .97, .26, 0, c=(x, 0, .25)), blk, dens=.4) for x in (-.40, .0, .40)] ; k.add(p, at(stud(.04, .02, 12), (.42, -.472, .27), (pi / 2, 0, 0)), chrome)
pl = hull(rpoly([(2.16, .085), (2.46, .085), (2.60, .20), (2.585, .415), (2.16, .415)], .02, 2), rpoly([(-.50, .085), (.50, .085), (.52, .43), (-.52, .43)], .03, 2), rpoly([(2.0, -.52), (2.30, -.52), (2.62, -.22), (2.62, .22), (2.30, .52), (2.0, .52)], .05, 2)); k.add(p, bev(pl, .010, 1, 38), blk, dens=.9); coupler(k, p, 2.54, 1); coupler(k, p, -2.50, -1); bogie(k, p, 1.55); bogie(k, p, -1.62)
for x, y in ((-.86, -.46), (.78, -.44)): k.add(p, box(.16, .10, .17, .012, 1, c=(x, y, .26)), gear, dens=.8)
k.finish(view=(28, 10), duckat=(3.5, .1), glow='#ffe9b8', close=(Vector((2.2, -.35, 1.0)), .7), close2=(Vector((-1.4, -.4, .6)), .8), back=(205, 20))
