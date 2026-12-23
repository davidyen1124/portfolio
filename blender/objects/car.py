"""Bi-level coach that follows the loco: brushed steel, two rows of windows, centre doors."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from trainkit import *
k = Kit('car', 1024, 2, seed=52); lod(1, 2); p = k.part('car'); hw = .565
body = hull(rpoly([(-2.52, .30), (2.52, .30), (2.52, 1.585), (-2.52, 1.585)], .03, 2), rpoly([(-hw + .03, .28), (hw - .03, .28), (hw, .46), (hw, 1.36), (.49, 1.50), (.28, 1.58), (-.28, 1.58), (-.49, 1.50), (-hw, 1.36), (-hw, .46)], .10, 3), None); bev(body, .014, 2, 38); tag(body, shift=False)
sk = skin('car_side', 'car_end', .28, 1.62, 1.45); far = split(body, lambda n, c: n.y > .6); under = split(body, lambda n, c: n.z < -.8); k.add(p, body, sk, dens=1.35, sharp=30); k.add(p, far, sk, dens=.4, sharp=30); k.add(p, under, blk, dens=.06)
for s in (-1, 1):
    put = FRONT if s < 0 else BACK; dn = 1.35 if s < 0 else .4; Y = s * (hw - .002)
    for h in (-1, 1):
        for i in range(5): o, f = window(.30, .245, .035, .012, .018); k.add(p, put(o, h * (.74 + i * .395), .655, Y), f, dens=dn)
        for i in range(5): o, f = window(.30, .225, .035, .012, .018); k.add(p, put(o, h * (.74 + i * .395), 1.185, Y), f, dens=dn)
        o, f = window(.29, .30, .03, .012, .018, False); k.add(p, put(o, h * .222, 1.09, Y), f, dens=dn); rail(k, p, smoothpath([(h * .50, s * hw, .50), (h * .50, s * (hw + .032), .52), (h * .50, s * (hw + .032), 1.0), (h * .50, s * hw, 1.02)], 2))
    for i in range(2): k.add(p, box(.86, .085, .018, .003, 1, c=(0, s * (hw - .06), .265 - .075 * i)), blk, dens=.8)
for s in (-1, 1):      # ends: rubber diaphragm, door, ladder
    fr_ = prism(rrect(.52, 1.02, .06, 3), .10, .012, 1, holes=[rrect(.38, .88, .04, 3)]); at(fr_, (s * 2.52, 0, .80), Euler((pi / 2, 0, s * pi / 2))); k.add(p, fr_, rub, dens=.8); o, f = window(.17, .26, .03, .012, .018, False); at(o, (s * 2.519, 0, .98), Euler((pi / 2, 0, s * pi / 2))); k.add(p, o, f, dens=1.)
    for y in (-.38, .38): o, f = window(.17, .22, .03, .012, .018, False); at(o, (s * 2.519, y, 1.15), Euler((pi / 2, 0, s * pi / 2))); k.add(p, o, f, dens=1.); k.add(p, at(stud(.03, .022, 10), (s * 2.52, y, 1.42), (0, s * pi / 2, 0)), plastic('#a3161a', .15), dens=1.3)
    for i in range(5): z = .45 + i * .11; rail(k, p, [(s * 2.52, -.53, z), (s * 2.55, -.52, z), (s * 2.55, -.42, z), (s * 2.52, -.41, z)], .0075)
    coupler(k, p, s * 2.50, s, .26)
ac = metal('#9a9893', .4, .4, .7, 1., .5, '#4a4038', spot=.5)
for x in (-1.55, 1.55): k.add(p, at(prism(rrect(1.0, .50, .06, 3), .055, .018, 2), (x, 0, 1.572)), ac, dens=.8); [k.add(p, at(lathe(rp([(.11, .03), (.115, .066, .006), (0, .068)], n=1), 18), (x + dx, 0, 1.565)), blk, dens=.9) for dx in (-.25, .25)]
for x in (-.5, 0, .5): k.add(p, at(cyl(.05, .035, .008, 10), (x, 0, 1.575)), blk, dens=.8)
k.add(p, box(4.6, .80, .07, .01, 1, 'frame', (0, 0, .275)), blk, dens=.3)
for x, w, s in ((-.52, .40, -1), (.02, .46, -1), (.56, .34, -1), (-.4, .6, 1), (.4, .5, 1)): k.add(p, box(w, .20, .17, .014, 1, c=(x, s * .34, .165)), blk if x < .3 else gear, dens=.8 if s < 0 else .3)
k.add(p, at(cyl(.07, .5, .02, 14, z=-.25), (0, 0, .17), (0, pi / 2, 0)), gear, dens=.5); bogie(k, p, 1.62, .165, .36); bogie(k, p, -1.62, .165, .36)
k.finish(view=(24, 10), duckat=(3.4, .1), close=(Vector((.5, -.5, .9)), .7), close2=(Vector((1.7, -.4, .4)), .6), back=(205, 20))
