"""DavidBot: a 1960s wind-up tin toy. Lithographed tinplate (robot_art.py) with folded seams, scratches to bare tin and rust.
body (legs, chest lamp glow), head (pivot at the neck; screen), arm_l = x+ (his own left), arm_r = x-, key (turns about y)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('robot', 1024, seed=6); lod(.85, 1); body = k.part('body'); head = k.part('head', (0, 0, 1.43)); AR = BUILD + '/art/robot_'
CR, BL, NA, RD = '#eadfc4', '#9cbccb', '#31495c', '#b8382b'
def litho(cf, chip=.5, rough=.22, rust=.75):
    """printed tin: clear varnish gone yellow, scratches and rubbed edges down to bare tin, rust creeping from the seams"""
    def f(n):
        c = cf(n) if callable(cf) else col(cf); b = n.noise(12, 6, .72); s = n.max(n.gr('scratch', .5), n.gr('scratch', .83, rot=(.3, .2, 1.1)) * .8); e = n.edge(.03, .05, .5)
        c = n.mix(n.ss(n.noise(1.6, 5, .6), .35, .75) * .5, c, n.mix(1., c, '#dcbf85', 'MULTIPLY')); c = n.mix(n.ss(s, .1, .9) * .6, c, '#f2ead8')
        w = e * .95 + s * .62 + n.gr('pits', .4) * .4; m = n.ss(w * (.35 + b * 1.3), .55 - chip * .3, .64 - chip * .3); cv = n.cav(.06, .1, .6)
        r_ = n.clamp(n.ss(n.noise(15, 6, .75) + cv * .22 + m * .12, .60, .74) * rust * (cv * .9 + m * .8 + .06)); tin = n.mix(n.noise(5, 5, .6), '#85817a', '#bdb8ad'); c = n.mix(m, c, tin)
        c = n.mix(n.clamp(r_ * 1.5), c, n.mix(b, '#5b2a12', '#9a5423')); c = n.mix(n.cav(.10, .15, .8) * n.ss(n.noise(6, 5), .25, .7) * .6, c, '#2e2318')
        r = n.mf(m, grubby(n, rough, .22), .36) + s * .12; r = n.mf(n.clamp(r_ * 1.5), r, .85); return out(c, n.clamp(r), m * (1 - n.clamp(r_ * 1.5)), n.noise(2.4, 3, .5) * .010 - m * .0022 + r_ * .004 - s * .0008, .006)
    return f
def art(front, side=None, x0=.55, w=1.1, z0=.35, back=None):
    def c(n):
        x, y, z = n.W(); nx, ny, nz = n.sep(n.geo('Normal')); u = n.img(AR + front + '.png', 1, n.xyz((x + x0) / w, (z - z0) / w, 0), box=False)
        if side: v = n.img(AR + side + '.png', 1, n.xyz((y + x0) / w, (z - z0) / w, 0), box=False); u = n.mix(n.m('GREATER_THAN', n.abs(nx), .72), u, v)
        b = n.m('GREATER_THAN', y, .03) * (1 - n.m('GREATER_THAN', n.abs(nx), .72)); u = n.mix(b, u, back or n.mix(n.ss(n.abs(n.m('FRACT', x * 9.) - .5), .42, .44), BL, NA)); return u
    return c
mbody = litho(art('front', 'side'), .5); mhead = litho(art('head', None, .62, 1.24, 1.10, CR), .5); mblue = litho(BL, .6); mcream = litho(CR, .6); mred = litho(RD, .55); mnavy = litho(NA, .65, .3); tin = metal('#a9a59b', .34, .0, 1., .9, .7, '#5b4128', spot=.7)
def bands(n):
    x, y, z = n.W(); a = n.ss(n.abs(z - .37), .052, .048); return n.mix(a, n.mix(n.ss(n.abs(z - .37), .066, .062), BL, NA), CR)
mleg = litho(bands, .6)
def lip(w, h, r, t, at_):      # folded seam between the front and the back pressing
    o = prism(rrect(w + .034, h + .034, r + .017, 3), t, 0); boo(o, prism(rrect(w - .02, h - .02, r - .01, 3), .2, 0, z=-.1)); del_uv(o); return at(o, at_, (pi / 2, 0, 0))
def del_uv(o):
    if 'uv' in o: del o['uv']
# body, shoulders pulled in a little
b = box(1.0, .60, .74, .085, 3, 'chest', (0, 0, .99)); b.data.transform(Matrix.Identity(4)); deform(b, lambda v: Vector((v.x * (1 - .045 * (v.z - .62)), v.y * (1 - .10 * max(0, v.z - 1.0)), v.z))); k.add(body, b, mbody, dens=1.5)
k.add(body, lip(.985, .74, .085, .022, (0, .011, .99)), tin, dens=.7)
k.add(body, lathe(rp([(.24, 1.35), (.24, 1.375, .008), (.20, 1.385, .01), (.20, 1.43, .006), (.12, 1.43)]), 28), tin)
for s in (-1, 1):
    k.add(body, box(.33, .40, .46, .055, 2, 'leg', (s * .245, .01, .385)), mleg, dens=1.0); k.add(body, box(.41, .66, .15, .05, 2, 'foot', (s * .245, -.055, .10)), mred if 0 else mnavy, dens=1.0); k.add(body, box(.36, .60, .05, .01, 1, 'sole', (s * .245, -.055, .025)), rubber('#1c1a19', .75), dens=.3)
    k.add(body, box(.055, .012, .035, .004, 1, 'tab', (s * .245, -.301, .63)), tin); k.add(body, at(lathe(rp([(0, 0), (.115, 0), (.115, .022, .01), (.05, .034, .01), (0, .034)]), 24), (s * .492, 0, 1.20), (0, s * pi / 2, 0)), tin)
# chest lamp
k.add(body, at(lathe(rp([(.128, 0), (.128, .02, .01), (.105, .045, .014), (.088, .040, .004), (.088, .0)]), 28), (0, -.298, 1.17), (pi / 2, 0, 0)), tin, dens=1.6)
k.special(body, at(lathe([(.09, .012), (.085, .034), (.065, .058), (.036, .073), (0, .078)], 20), (0, -.298, 1.17), (pi / 2, 0, 0)), 'glow')
# head
HZ = 1.745; h = box(1.12, .68, .60, .15, 4, 'head', (0, 0, HZ)); deform(h, lambda v: Vector((v.x * (1 + .05 * (1 - ((v.z - HZ) / .30) ** 2)), v.y * (1 + .06 * (1 - ((v.z - HZ) / .30) ** 2)) , v.z))); k.add(head, h, mhead, dens=1.3)
k.add(head, lip(1.165, .60, .15, .022, (0, .031, HZ)), tin, dens=.7)
F = -.372; bz = prism(rrect(.96, .475, .14, 4), .05, .014, 2); boo(bz, prism(rrect(.862, .392, .10, 4), .2, 0, z=.018)); del_uv(bz); k.add(head, at(bz, (0, F + .018, HZ), (pi / 2, 0, 0)), mnavy, dens=1.2)
k.special(head, plane(.858, .388, '-Y', c=(0, F - .006, HZ), poly=rrect(.858, .388, .098, 4)), 'screen')
for s in (-1, 1): k.add(head, at(lathe(rp([(0, 0), (.185, 0), (.185, .045, .018, 3), (.13, .06, .012), (.12, .045, .0), (.065, .05, .0), (.05, .085, .02), (0, .09)], n=2), 24), (s * .575, 0, HZ), (0, s * pi / 2, 0)), mred if 0 else mblue, dens=1.1)
k.add(head, lathe(rp([(.10, 2.035), (.10, 2.052, .008), (.045, 2.066, .01), (.03, 2.09), (0, 2.09)]), 20), tin)
co = [(.021 * cos(a), .021 * sin(a), 2.085 + a / tau * .0165) for a in np.linspace(0, tau * 5, 36)]; k.add(head, tube(co, 0.0065, 3, cap=False), tin, dens=.6)
k.add(head, tube([(0, 0, 2.07), (0, 0, 2.2), (.012, 0, 2.27)], .009, 6), tin); k.add(head, ball(.056, 14, 8, c=(.012, 0, 2.285)), mred, dens=1.6)
# arms
for nm, s in (('arm_l', 1), ('arm_r', -1)):
    p = Vector((s * .60, 0, 1.20)); a = k.part(nm, p); g = []
    g.append((at(lathe(rp([(0, -.06), (.095, -.06, .01), (.125, -.03, .03, 2), (.125, .03, .03, 2), (0, .068)], n=1), 18), p, (0, s * pi / 2, 0)), mblue))
    M = Matrix.Translation(p) @ Matrix.Rotation(radians(-9), 4, 'X') @ Matrix.Rotation(s * radians(-5), 4, 'Y')
    for o, m in ((lathe(rp([(0, -.05), (.082, -.05), (.076, -.30, .0), (.088, -.31, .0), (.088, -.335, .0), (.074, -.345, .0), (.078, -.46, .0), (0, -.46)]), 16), mcream), (lathe(rp([(0, -.44), (.095, -.44, .0), (.108, -.55, .02, 2), (.06, -.56, .0), (0, -.56)]), 16), mblue)): o.data.transform(M); g.append((o, m))
    # claw: a bent strip, open below
    st = [(.112 * cos(t), .0, -.655 + .112 * sin(t)) for t in np.linspace(radians(-52), radians(232), 13)]; c = sweep(st, rrect(.085, .016, .0), up=(0, 1, 0)); c.data.transform(M); g.append((c, tin))
    for o, m in g: k.add(nm, o, m, dens=1.0)
# key
ky = k.part('key', (0, .30, .98)); k.add(ky, at(lathe(rp([(0, 0), (.06, 0), (.06, .012, .005), (.028, .016), (.024, .20), (0, .20)]), 14), (0, .30, .98), (-pi / 2, 0, 0)), tin)
bow = rpoly([(-.05, .0), (-.12, -.005, .06), (-.20, .05, .06), (-.20, .16, .06), (-.10, .21, .06), (0, .14, .05), (.10, .21, .06), (.20, .16, .06), (.20, .05, .06), (.12, -.005, .06), (.05, .0)], .02, 2); o = prism(bow, .026, .007, 2, holes=[circ(.047, 10, -.12, .105), circ(.047, 10, .12, .105)]); del_uv(o); o.data.transform(Matrix.Translation((0, 0, -.013))); k.add(ky, at(o, (0, .45, .98), (0, 0, 0)), tin, dens=1.4)
k.finish(view=(-20, 8), close=(Vector((0, -.3, 1.45)), .5), close2=(Vector((.3, -.3, .95)), .38), glow='#ffd9a0')
