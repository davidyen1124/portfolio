"""Doll's house: rendered walls, slate roof, green door, lit windows (glow), a brass-hinged base with flock grass and model-railway hedge."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('house', 1024, seed=25); lod(1, 1); p = k.part('house'); W, D, B, EH, RH = 1.55, 1.05, .10, 1.02, 1.88; hx, hy = W / 2, D / 2; CY = .08
def render(n):
    x, y, z = n.W(); c = n.mix(n.noise(1.5, 5, .6), '#d9d2c4', '#ebe6db'); g = n.pht('white_stucco', 'disp', .8); dr = n.ss(n.noise((9, 9, .8), 4, .6), .5, .75) * n.ss(z, B + .02, B + .5); c = n.mix(dr * .16, c, '#8f8470'); c = n.mix(n.ss(z, B + .16, B) * n.ss(n.noise(7, 5, .7), .3, .65) * .55, c, '#6d6a45'); ck = n.ss(n.abs(n.noise(1.3, 4, .5, 1.5) - .5), .006, .0) * n.ss(n.noise(1.1, 2), .5, .6); c = n.mix(ck * .6, c, '#6a5f4e')
    c = n.mix(n.edge(.03) * n.ss(n.noise(9, 5, .7), .4, .65) * .6, c, '#b98f5e'); c, d = dirt(n, c, .7, '#4a3f2e', .1); return out(c, .82, 0, g * .010 + n.noise(20, 4, .6) * .004 - ck * .004, .006)
def slate(n):
    x, y, z = n.L(); row = .098; col_w = .125; v = y / row; r = n.m('FLOOR', v); fv = n.m('FRACT', v); u = x / col_w + n.m('MODULO', r, 2.) * .5 + n.sin(r * 12.9) * .12; i = n.m('FLOOR', u); fu = n.m('FRACT', u); rid = n.noise(1, 0, 0, v=n.xyz(i * 3.71, r * 5.13, 0)); g = n.noise(14, 5, .65)
    c = n.mix(n.ss(rid, .3, .7), '#2f353b', '#59626a'); c = n.mix(n.ss(rid, .62, .7) * .5, c, '#4d4552'); c = n.mix(g * .45, c, '#7b8488'); gap = n.max(n.ss(n.abs(fu - .5), .455, .485), n.ss(fv, .06, .0)); c = n.mix(gap * .85, c, '#0f1113'); li = n.ss(n.noise(4.4, 6, .75), .60, .70); c = n.mix(li * .7, c, n.mix(g, '#8d9470', '#b9b487')); c = n.mix(n.ss(fv, .0, .3) * 0, c, c)
    return out(c, n.clamp(.55 + li * .3 + (g - .5) * .2), 0, (1 - fv) * .016 + (rid - .5) * .012 - gap * .014 + g * .003 + li * .004, 0)
green = paint('#2f6b35', '#c9a77a', .5, .28, .5, .8, .002, um=0, rust=0, er=.02, prime='#cfd0b0'); white = paint('#e8e3d6', '#b99a6e', .5, .45, .3, .9, .002, um=0, rust=0, er=.02, prime='#c9bfa8'); brass = metal('#b8924a', .28, 0, .5, .8, .4); stone = lambda n: out(n.mix(n.noise(8, 5, .7), '#8b867c', '#b5b0a4'), .85, 0, n.noise(20, 5, .7) * .006); plyw = wood('white_maple_veneer', .5, (0, 0, 0), '#7a5030', .5, .4, .003, .7, .8)
def grass(n): g = n.noise(60, 3, .7); c = n.mix(g, '#2e4a1c', '#7f9a45'); c = n.mix(n.ss(n.noise(3, 4), .5, .75) * .5, c, '#9a9553'); return out(c, .95, 0, n.noise(120, 2) * .010 + n.noise(9, 3) * .02, 0)
def flock(n): g = n.noise(42, 4, .75); v = n.voro(34); c = n.ramp(n.clamp(g * .9 + n.up() * .22 - .1), [(.15, '#13240c'), (.42, '#2f4f1d'), (.62, '#54782f'), (.85, '#8ba552')]); c = n.mix(n.ss(v, .35, .6) * .6, c, '#0d1a08'); return out(c, .95, 0, v * -.03 + g * .02, 0)
# base board with lawn
k.add(p, box(2.15, 1.62, .06, .012, 1, 'board', (0, 0, .03)), plyw, dens=.6); lawn = box(2.09, 1.56, .045, .02, 2, 'lawn', (0, 0, .078)); k.add(p, lawn, grass, dens=.6)
# walls: one gabled block, windows and door cut into the front
T0 = B - .01; V2 = [(-hx, T0), (hx, T0), (hx, EH), (0, RH), (-hx, EH)]; wl = prism(V2, D, 0); 'uv' in wl and wl.__delitem__('uv'); at(wl, (0, CY + hy, 0), (pi / 2, 0, 0)); bake_xf(wl); FY = CY - hy
wins = [(-.43, .72, .22, .84), (.46, .50, .30, .30), (.0, 1.34, .20, .26)]; door = (.02, .385, .30, .56)
for x, z, w, h in wins + [door]: boo(wl, box(w, .12, h, 0, c=(x, FY, z)))
sw = [(CY - .16, .60, .28, .34), (CY + .22, .60, .28, .34)]
for s in (-1, 1):
    for y, z, w, h in sw: boo(wl, box(.12, w, h, 0, c=(s * hx, y, z)))
k.add(p, wl, render, smart=50, dens=1.2)
def window(x, z, w, h, mu=1, mv=1, sill=True):
    g = [plane(w - .02, h - .02, '-Y', c=(x, FY + .045, z))]; f = .022; o = []
    for s in (-1, 1): o.append(box(f, .035, h, .003, 1, 'jamb', (x + s * (w / 2 - f / 2), FY + .018, z))); o.append(box(w, .035, f, .003, 1, 'rail', (x, FY + .018, z + s * (h / 2 - f / 2))))
    for i in range(1, mu + 1): o.append(box(.012, .02, h - .03, 0, 1, 'mun', (x - w / 2 + w * i / (mu + 1), FY + .022, z)))
    for i in range(1, mv + 1): o.append(box(w - .03, .02, .012, 0, 1, 'mun', (x, FY + .022, z - h / 2 + h * i / (mv + 1))))
    if sill: o.append(box(w + .07, .07, .024, .004, 1, 'sill', (x, FY - .022, z - h / 2 - .008)))
    return g, o
G = []
for (x, z, w, h), (mu, mv) in zip(wins, ((0, 3), (1, 1), (1, 1))): g, o = window(x, z, w, h, mu, mv); G += g; [k.add(p, q, white, dens=1.) for q in o]
for s in (-1, 1):
    for y, z, w, h in sw:
        M = Matrix.Translation((s * hx, y, 0)) @ Matrix.Rotation(s * pi / 2, 4, 'Z') @ Matrix.Translation((0, -FY, 0)); g, o = window(0, z, w, h)
        for q in g: q.data.transform(M); G.append(q)
        for q in o: q.data.transform(M); k.add(p, q, white)
k.special(p, join(G), 'glow')
# door, frame, canopy, step, knob
x, z, w, h = door; k.add(p, box(w - .03, .03, h - .02, .004, 1, 'door', (x, FY + .035, z - .005)), green, dens=1.6)
for zz, hh in ((z + .13, .17), (z - .12, .20)): k.add(p, box(w - .12, .012, hh, .006, 1, 'panel', (x, FY + .018, zz)), green, dens=1.4)
for s in (-1, 1): k.add(p, box(.03, .06, h, .004, 1, 'fr', (x + s * (w / 2 + .003), FY + .005, z)), white)
k.add(p, box(w + .16, .20, .035, .006, 1, 'canopy', (x, FY - .085, z + h / 2 + .035)), slate if 0 else green); k.add(p, ball(.014, 8, 6, c=(x + .09, FY + .008, z)), brass, dens=2); k.add(p, box(w + .10, .20, .045, .010, 1, 'step', (x, FY - .09, .118)), stone); k.add(p, box(w + .02, .16, .03, .010, 1, 'step2', (x, FY - .25, .108)), stone)
# roof: two slate slopes on a board, ridge tiles, fascia, chimney
sl = hypot(hx + .09, (RH - EH) * (hx + .09) / hx); an = atan2(RH - EH, hx)
for s in (-1, 1):
    o = box(D + .18, sl + .012, .034, .004, 1, 'slope', (0, 0, 0)); c = Vector((s * (hx + .09) / 2, CY, RH + .022 - (RH - EH) / hx * (hx + .09) / 2)); o.rotation_euler = (Matrix.Rotation(s * an, 4, 'Y') @ Matrix.Rotation(s * pi / 2, 4, 'Z') ).to_euler(); o.location = c + Vector((s * sin(an) * .017, 0, cos(an) * .017)); k.add(p, o, slate, dens=1.5)
    for yy in (-1, 1): f = box(sl, .022, .07, .004, 1, 'fascia'); f.rotation_euler = (0, s * an, 0); f.location = c + Vector((-s * sin(an) * .025, yy * (hy + .075), -cos(an) * .025)); k.add(p, f, white, dens=.8)
for i in range(7): k.add(p, at(sweep([(0, -.088, 0), (0, .088, 0)], [(-.055, -.030), (0, .022), (.055, -.030), (.045, -.042), (0, .004), (-.045, -.042)], up=(0, 0, 1)), (0, CY - hy - .02 + i * (D + .04) / 6 , RH + .058)), stone, dens=.9)
k.add(p, box(.20, .20, .52, .008, 1, 'chimney', (.42, CY + .18, 1.76)), render); k.add(p, box(.25, .25, .05, .010, 1, 'cap', (.42, CY + .18, 2.03)), stone); [k.add(p, at(lathe(rp([(0, 0), (.045, 0), (.04, .10, .0), (.05, .115), (.03, .118), (.03, .06), (0, .06)]), 12), (.42 + s * .05, CY + .18, 2.05)), metal('#8a4b33', .8, 0, .2, .7, 0)) for s in (-1, 1)]
# flagstones, hedge, two box balls in pots
R = random.Random(5)
for i in range(4): k.add(p, at(prism(rpoly([(-.13, -.055), (.12, -.06), (.13, .05), (-.12, .06)], .02, 1), .02, .005, 1), (x + R.uniform(-.03, .03), FY - .36 - i * .135 + .02, .096), (0, 0, R.uniform(-.2, .2))), stone, dens=.9) if FY - .36 - i * .135 > -.75 else None
def bush(rx, ry, rz, c, s, sd=4): o = ico(1, sd, 'bush'); P = verts(o); e = 3.2; P *= ((np.abs(P) ** e).sum(1) ** (-1 / e))[:, None]; setverts(o, P * np.array([rx, ry, rz])); sculpt(o, lambda q, n_: fbm(q, 9, 3, .6, s) * .05 + (np.random.default_rng(s).random(len(q)) - .5) * .030); sd > 3 and dec(o, 760); return at(o, c)
for q in (bush(.36, .10, .17, (-.62, FY - .16, .23), 1), bush(.24, .10, .16, (.62, FY - .15, .22), 2), bush(.10, .46, .17, (-.98, CY + .05, .24), 3), bush(.10, .46, .16, (.98, CY + .05, .23), 4)): k.add(p, q, flock, sharp=0, wn=False, dens=.8)
for s in (-.27, .31): k.add(p, at(lathe(rp([(0, 0), (.05, 0), (.065, .085), (.05, .09), (0, .08)]), 12), (x + s, FY - .13, .10)), metal('#8a4b33', .8, 0, .2, .7, 0)); k.add(p, bush(.085, .085, .085, (x + s, FY - .13, .255), int(s * 50) + 20, 3), flock, sharp=0, wn=False)
for zz in (.35, .85): k.add(p, box(.012, .05, .09, .002, 1, 'hinge', (-hx - .004, FY + .06, zz)), brass)
k.finish(view=(-24, 12), close=(Vector((.1, FY, .5)), .55), close2=(Vector((.2, 0, 1.7)), .5), glow='#ffcf7a')
