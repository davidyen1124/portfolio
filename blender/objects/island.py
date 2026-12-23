"""Doll's-house kitchen island: marble top, painted doors (panels baked from bump), sink and tap, two stools joined to it. A dozen fall at once: 1.8k tris."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('island', 1024, seed=24); lod(1, 1); p = k.part('island'); BY = .06
def marble(n):
    c = n.mix(n.ss(n.noise(2.6, 6, .65, 1.2), .3, .75), '#d5d1ca', '#ebe8e2'); v = n.ss(n.abs(n.noise(2.0, 6, .6, 1.8) - .5), .03, .0); v2 = n.ss(n.abs(n.noise(4.4, 5, .6, 1.2) - .5), .014, .0); c = n.mix(v * .55 + v2 * .3, c, '#6f7378'); c = n.mix(n.edge(.02) * .4, c, '#f6f3ec'); c, d = dirt(n, c, .5, '#5a5040', .06); return out(c, n.clamp(grubby(n, .14, .2) + d * .4), 0, None, .006)
def panel(col_, nd):
    f = paint(col_, '#c9a77a', .5, .36, .4, .8, .003, um=0, rust=0, er=.02, tone='#2a2218', prime='#cfc6b4')
    def g(n):
        d = f(n); x, y, z = n.L(); w, h = nd; ax, az = n.abs(x), n.abs(z); fr = .055; ins = n.ss(w / 2 - fr - ax, -.004, .004) * n.ss(h / 2 - fr - az, -.004, .004); rim = n.ss(w / 2 - fr - ax, -.012, .0) * n.ss(h / 2 - fr - az, -.012, .0) - n.ss(w / 2 - fr - ax, .004, .014) * n.ss(h / 2 - fr - az, .004, .014)
        d['color'] = n.mix(n.clamp(rim) * .6, d['color'], n.hsv(col_, .5, .9, .35)); d['bump'] = d['bump'] - ins * .016; return d
    return g
green = '#4d6a5c'; body = paint(green, '#c9a77a', .5, .4, .4, .85, .003, um=0, rust=0, er=.03, tone='#2a2218', prime='#cfc6b4'); brass = metal('#bd9548', .26, 0, .5, .7, .3, spot=.2); st_ = metal('#a3a19c', .26, .2, .7, .8, .1); oak = wood('oak_veneer_01', .8, (0, 0, 0), None, 0, .5, .004, .5, .7); dark = plastic('#1a1a1a', .6)
bw, bd = 1.34, .56
k.add(p, box(1.70, .82, .055, .010, 1, 'top', (0, BY - .03, .9225)), marble, dens=1.1)
k.add(p, box(bw, bd, .80, 0, 1, 'body', (0, BY + .06, .495)), body, dens=.7); k.add(p, box(bw - .08, bd - .08, .10, 0, 1, 'kick', (0, BY + .06, .05)), dark, dens=.3)
dw = bw / 3 - .018
for sy, yy in ((-1, BY + .06 - bd / 2 - .012), (1, BY + .06 + bd / 2 + .012)):
    for i in range(3):
        x = (i - 1) * bw / 3; k.add(p, at(box(dw, .026, .55, .0, 1, 'door'), (x, yy, .40)), globals().setdefault('PD', panel(green, (dw, .55)))); k.add(p, at(box(dw, .026, .165, .0, 1, 'drawer'), (x, yy, .782)), globals().setdefault('PW', panel(green, (dw, .165 + .03))), dens=1.)
        hx = x + (dw / 2 - .035) * (1 if i != 2 else -1); k.add(p, box(.012, .022, .11, 0, 1, 'pull', (hx, yy + sy * .024, .52)), brass, dens=1.); k.add(p, box(.12, .022, .012, 0, 1, 'pull', (x, yy + sy * .024, .782)), brass, dens=1.)
for s in (-1, 1): k.add(p, at(box(.40, .02, .72, 0, 1, 'side'), (s * (bw / 2 + .008), BY + .06, .49), (0, 0, pi / 2)), globals().setdefault('PS', panel(green, (.40, .72))))
# sink: a sunk bowl, rim on the marble, swan-neck tap
sx, sy = .42, BY + .06; k.add(p, at(lathe([(.001, .9505), (.115, .951), (.128, .957), (.142, .957), (.146, .950)], 18, out_=False), (sx, sy, 0), (0, 0, 0), (1.25, .9, 1)), lambda n: (lambda d, r: (d.update(color=n.mix(n.ss(r, .125, .10), d['color'], n.mix(n.ss(r, .02, .10), '#1a1a1b', '#6b6a68')), bump=n.ss(r, .13, .105) * -.05), d)[1])(st_(n), n.m('SQRT', n.L()[0] * n.L()[0] / 1.5625 + n.L()[1] * n.L()[1] / .81)), dens=1.4)
k.add(p, tube([(sx, sy + .155, .95), (sx, sy + .155, 1.09), (sx, sy + .125, 1.135), (sx, sy + .06, 1.13), (sx, sy + .035, 1.09)], .012, 6), st_, dens=.9); k.add(p, at(cyl(.022, .02, 0, 8), (sx, sy + .155, .95)), st_); k.add(p, box(.07, .012, .012, 0, 1, 'lever', (sx + .03, sy + .155, 1.0)), st_)
# stools
for i, x in enumerate((-.36, .10)):
    y = -.38; k.add(p, at(lathe(rp([(0, .575), (.115, .575, .0), (.13, .60, .0), (.12, .625, .0), (0, .615)]), 14), (x, y, 0)), oak, dens=1.1)
    for j in range(4): a = pi / 4 + j * pi / 2; k.add(p, tube([(x + .150 * cos(a), y + .150 * sin(a), 0), (x + .075 * cos(a), y + .075 * sin(a), .58)], .014, 4), oak, dens=.7)
    k.add(p, tube([(x + .125 * cos(a), y + .125 * sin(a), .20) for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)], .008, 3, closed=True), brass, dens=.6)
k.finish(view=(-26, 15), close=(Vector((.1, -.3, .7)), .45), close2=(Vector((.42, .0, .98)), .25))
