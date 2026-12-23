"""Hammered bronze gong in a red lacquer stand with brass caps. stand, disc (pivot = its cords at the beam), mallet (pivot = cord loop, hangs from a hook on the right post)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('gong', 1024, 2, seed=32); s = k.part('stand'); ZB = 3.22; d = k.part('disc', (0, 0, ZB)); HX, HY, HZ = 1.60, -.30, 2.60; m = k.part('mallet', (HX, HY, HZ)); GZ, GR = 1.80, 1.20
def lacq(n):
    b = n.noise(7, 6, .7); e = n.edge(.055) + n.gr('pits', .4) * .1; ch = n.ss(e * (.4 + b), .55, .60); un = n.ss(e * (.4 + b), .36, .50) * (1 - ch); c = n.mix(n.noise(1.2, 4, .6), '#8f1410', '#b02018'); c = n.mix(un * .75, c, '#2a0b08'); c = n.mix(ch, c, n.mix(b, '#5a3820', '#8a6240')); s_ = n.gr('scratch', .45); c = n.mix(s_ * .35, c, '#d4695a'); g = n.cav(.13) * n.ss(n.noise(5, 5, .65), .25, .65); c = n.mix(g * .75, c, '#1d0a07'); du = n.gr('dust', .5) + n.ss(n.up(), .45, 1) * n.ss(n.noise(4, 6, .7), .4, .75) * .6; c = n.mix(du * .4, c, '#a5917f')
    return out(c, n.clamp(n.mf(ch, .16 + n.gr('smudge', .45) * .26, .75) + g * .3 + du * .3), 0, n.noise(5, 2) * .004 - ch * .006 - s_ * .001)
brass = metal('#b98f3f', .24, 0, .6, .85, .55, '#4a3416', spot=.45)
PX = 1.52
for q in (-1, 1):
    x = q * PX; k.add(s, at(lathe(rp([(0, .42), (.165, .42), (.165, 3.50), (0, 3.50)]), 28), (x, 0, 0)), lacq, dens=.9)
    for z, h in ((.50, .13), (3.02, .13)): k.add(s, at(lathe(rp([(.160, 0), (.200, .0, .01), (.205, .03, .01), (.190, h / 2, .01), (.205, h - .03, .01), (.200, h, .01), (.160, h)], n=1), 28), (x, 0, z)), brass, dens=1.1)
    k.add(s, at(lathe(rp([(0, 0), (.17, 0), (.185, .03, .01), (.13, .07, .02), (.09, .11, .02)], n=2) + [(.155 * sin(t), .24 - .145 * cos(t)) for t in np.linspace(.65, pi - .22, 8)] + [(.03, .40), (0, .41)], 26), (x, 0, 3.585)), brass, dens=1.1)      # finial
    ft = rpoly([(-.62, 0), (.62, 0), (.66, .06), (.60, .20), (.42, .30), (.25, .33), (.22, .46), (-.22, .46), (-.25, .33), (-.42, .30), (-.60, .20), (-.66, .06)], .05, 3); o = prism(ft, .36, .035, 2); o.data.transform(Matrix(((0, 0, 1, x - .18), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); outward(o); k.add(s, o, lacq, dens=.9)      # foot, long way front to back
    k.add(s, at(stud(.05, .025, 12), (x, -.168, 3.45), (pi / 2, 0, 0)), brass, dens=1.5)
# curved beam: two layers
def beam(z0, w, h, L, up_, d_): 
    P = [(x, 0, z0 + up_ * (abs(x) / L) ** 2.6 - .05 * cos(x / L * pi)) for x in np.linspace(-L, L, 23)]; return bev(sweep(P, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], up=(0, 0, 1), scale=[(1, 1 + .35 * smst(abs(x), 1.5, L)) for x in np.linspace(-L, L, 23)]), .025, 2, 50)
k.add(s, beam(3.46, .30, .24, 1.98, .13, 0), lacq); k.add(s, box(2 * PX, .16, .16, .02, 2, c=(0, 0, 3.10 - .0)), lacq, dens=.8) if False else None
k.add(s, box(2 * PX - .3, .20, .24, .025, 2, c=(0, 0, .30)), lacq, dens=.9)
bw = [(x, 0, .30) for x in (0,)]
# disc: thin hammered sheet, turned-back rim
N1, N2 = 180, 72; pr = [(GR * i / N2, 0) for i in range(N2 + 1)]; rz = lambda r: .055 * smst(r, .34, .26) + .030 * (1 - (r / GR) ** 2)
prof = [(r, rz(r)) for r, _ in pr[:-5]] + [(GR - .055, .004), (GR - .02, -.012), (GR, -.05), (GR - .012, -.12), (GR - .035, -.20)]; back = [(GR - .055, -.20), (GR - .035, -.12), (GR - .035, -.06), (GR - .08, -.035)] + [(r, rz(r) - .035) for r in np.linspace(GR - .15, 0, 24)]
h = lathe(prof + back, N1); h2 = dup(h)
def ham(P, N_): r = np.hypot(P[:, 0], P[:, 1]); f1, f2, cid = cells(np.c_[P[:, :2], P[:, 2] * 0], 8.5, 4); g1 = f1; fr = smst(r, .30, .36) * smst(r, 1.16, 1.10); f3, _, _ = cells(np.c_[P[:, :2], P[:, 2] * 0], 15, 9); return (smst(g1, .0, .7) * .013 - .007) * fr + (smst(f3, 0, .8) - .5) * .004 * fr + fbm(P, 1.6, 3, seed=2) * .010
sculpt(h, ham)
def bronze(n):
    x, y, z = n.L(); r = n.m('SQRT', x * x + y * y); big = n.noise(1.5, 6, .68, .5); med = n.noise(6, 6, .72); cl = n.ss(big + (med - .5) * .5, .42, .64); c = n.mix(n.noise(3, 5, .6), '#a3722f', '#c08c42'); hol = n.cav(.06, .02, .35); ring = n.ss(r, 1.08, 1.17); t = n.clamp(cl * .85 + ring * .8 + hol * .5); c = n.mix(t * .85, c, n.mix(med, '#3a2412', '#5d3c1c')); vg = n.ss(med, .60, .70) * n.ss(big, .5, .6); c = n.mix(vg * .35, c, '#4e6a55')
    cen = n.ss(r, .29, .20); c = n.mix(cen * .55, c, '#d6a655'); s_ = n.gr('scratch', .4); c = n.mix(s_ * .35, c, '#e2bd7a'); drip = n.ss(n.noise((3.2, .7, 3), 4, .7), .60, .74); c = n.mix(drip * .3, c, '#2c1b0d'); return out(c, n.clamp(.24 + t * .30 + med * .12 - cen * .06 + n.gr('smudge', .5) * .15), 1 - vg * .5, n.noise(28, 4, .6) * .0016 + n.sin(r * 160) * .0005 - s_ * .001, 0)
lo = lathe([(0, prof[0][1]), (.15, rz(.15)), (.27, rz(.27)), (.35, rz(.35)), (.6, rz(.6)), (.9, rz(.9)), (GR - .06, .006), (GR - .02, -.012), (GR, -.05), (GR - .012, -.12), (GR - .035, -.20), (GR - .055, -.20), (GR - .035, -.10), (GR - .08, -.035), (0, -.012)], 56); bpy.data.objects.remove(h2)
[at(o, (0, 0, GZ), (pi / 2, 0, 0)) for o in (h, lo)]; k.hi(h, bronze); k.add(d, lo, None, high=[h], cage=.03, dist=.07, sharp=50, wn=False, dens=1.35)
def cord(n): x, y, z = n.L(); w = n.sin((z * 1.1 + x * .8 + y * .8) * 120); c = n.mix(w * .5 + .5, '#7a1512', '#b5322a'); return out(n.mix(n.cav(.06) * .6, c, '#2a0a08'), .88, 0, w * .004, 0)
for q in (-1, 1):
    a = radians(90 - q * 27); hx, hz = (GR - .13) * cos(a), GZ + (GR - .13) * sin(a); X = q * .54; lp = smoothpath([(X, 0, ZB + .11), (X, -.17, ZB + .16), (X + q * .02, -.18, ZB + .36), (X, 0, ZB + .42), (X, .17, ZB + .34), (X, .16, ZB + .14), (X, .02, ZB + .07)], 4); k.add(d, tube([(hx, .06, hz + .10), (hx, .03, hz), (hx, -.045, hz - .02), (hx, -.055, hz + .05), (hx + (X - hx) * .4, -.015, hz + .30), (X, 0, ZB + .09)], .032, 7), cord, dens=.8, sharp=0); k.add(d, tube(lp, .032, 7), cord, dens=.7, sharp=0); k.add(d, at(lathe(rp([(.03, 0), (.062, .012, .01), (.062, .07, .01), (.03, .085)], n=1), 12), (X, 0, ZB + .035)), cord, dens=.8)
    k.add(d, at(lathe(rp([(.036, 0), (.075, .0, .006), (.072, .012), (.036, .014)], n=1), 14), (hx, -.012, hz), (pi / 2, 0, 0)), brass, dens=1.2)
# mallet
k.add(s, tube(smoothpath([(PX + .0, -.15, 2.68), (HX, -.24, 2.70), (HX, -.33, 2.66), (HX, -.33, 2.60), (HX, -.295, 2.575), (HX, -.27, 2.60)], 4), .018, 7), brass, dens=1.3, sharp=0); k.add(s, at(lathe(rp([(0, 0), (.06, 0), (.055, .02, .008), (0, .025)], n=1), 14), (PX + .03, -.160, 2.68), (pi / 2, 0, 0)), brass)
k.add(m, tube(smoothpath([(HX, HY, HZ + .01), (HX - .045, HY, HZ - .09), (HX - .02, HY, HZ - .20), (HX + .02, HY, HZ - .20), (HX + .045, HY, HZ - .09)], 4, True), .013, 5, True), cord, dens=.8, sharp=0)
MX = lambda o: at(o, (HX, HY, 0)); k.add(m, MX(lathe(rp([(0, HZ - .14), (.045, HZ - .15, .02), (.055, HZ - .30, .05), (.040, HZ - .7, .1), (.046, HZ - 1.30), (0, HZ - 1.30)][::-1]), 16)), wood('teak_veneer', .8, rough=.4, wear=.5, val=.8), dens=1.1)
hd = lathe([(0, 0)] + [(.215 * sin(t) ** .8, .30 - .27 * cos(t)) for t in np.linspace(.35, pi - .35, 26)] + [(0, .57)], 90); sculpt(hd, lambda P, N_: fbm(P, 5, 4, .6, 3) * .018 + np.abs(pn(P * np.array([1, 1, 2.]) * 3.2, 7)) * -.02); convex(hd, 10)
def felt(n): cv = n.attr('cvx', 'Fac'); f = n.noise(60, 5, .8); c = n.mix(n.noise(3, 5, .6), '#8d1f1c', '#b03028'); c = n.mix(n.ss(f, .5, .75) * .4, c, '#cf6a5c'); c = n.mix(n.ss(-cv, .1, 1) * .7, c, '#3d0c0b'); c = n.mix(n.ss(n.noise(2.4, 5, .7), .55, .75) * .3, c, '#6f5046'); return out(c, .95, 0, f * .008 + n.noise(25, 4, .7) * .010, 0)
lo = dup(hd); dec(lo, 460); [at(o, (HX, HY, HZ - 1.82)) for o in (hd, lo)]; k.hi(hd, felt); k.add(m, lo, None, high=[hd], cage=.03, dist=.08, sharp=0, wn=False); k.add(m, MX(lathe(rp([(.05, HZ - 1.32), (.115, HZ - 1.30, .01), (.115, HZ - 1.22, .01), (.05, HZ - 1.20)], n=1), 18)), brass)
k.finish(view=(-22, 8), close=(Vector((.2, -.1, 1.9)), .8), close2=(Vector((1.5, -.1, 3.3)), .6))
