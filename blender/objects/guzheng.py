"""Guzheng: paulownia face, rosewood body, green lacquer caps with gold clouds, 21 strings over white bridges in a slanting line."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('guzheng', 1024, 2, seed=25); g = k.part('guzheng'); st = k.part('strings'); ART = os.path.dirname(os.path.abspath(__file__)) + '/../build/art'
ZB, ZS, HA, WD = .22, .52, .10, .79
top_w = wood('ash_veneer', .30, tint='#cf9553', tfac=.75, rough=.46, wear=.15, dust=.3, dirty=.5, varnish=False, val=.92); rose = wood('rosewood_veneer1', .4, rough=.26, val=.55, sat=1.05, wear=.3, dust=.25); gold = lambda n: metal('#c79a3e', .28, 0, .5, .8, .3)(n)
def prof(x):      # the ends curve down
    dz = 0. if abs(x) < 3.5 else -.16 * smst(abs(x), 3.5, 4.75) * 1.3; w = WD * (1 - .05 * smst(abs(x), 3.0, 4.6)); return dz, w
def loft(xs, grow=0., lo=ZB, na=9, cap=True, inset=0):
    V, F = [], []; ys = np.linspace(-1, 1, na); m = na + 2
    for x in xs:
        dz, w = prof(x); w += grow; V += [(x, -w, lo)] + [(x, w * y * .999, ZS + dz + HA * (1 - y * y) + grow) for y in ys] + [(x, w, lo)]
    for i in range(len(xs) - 1): F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    F += [tuple(range(m)), tuple((len(xs) - 1) * m + j for j in range(m))[::-1]]; return outward(mk('b', V, F))
def split(o, f):
    """faces where f(normal, centre) into their own object"""
    n = dup(o); n.data = o.data.copy()
    for q, kp in ((o, False), (n, True)): bm_do(q, lambda b: bmesh.ops.delete(b, geom=[c for c in b.faces if bool(f(c.normal, c.calc_center_median())) != kp], context='FACES'))
    return n
def lacquer(img, uv):
    """rosewood with green lacquer fields and raised gold lines"""
    def f(n):
        x, y, z = n.L(); d = rose(n); u, v = uv(n, x, y, z); c = n.new('ShaderNodeSeparateColor'); n.put(c.inputs[0], n.img(f'{ART}/{img}.png', 1., n.xyz(u, v, 0), True, box=False, ext='CLIP')); fl, go = S(n, c.outputs[0]), S(n, c.outputs[1]); fl = n.ss(fl, .3, .7); w = n.noise(16, 6, .7); go = n.ss(go, .3, .65) * n.ss(w, .24, .36)
        gr = n.mix(n.noise(2.2, 5, .6), '#0f3a2a', '#1b5a40'); gr = n.mix(n.gr('scratch', .5) * .4, gr, '#4f8a6c'); gr = n.mix(n.ss(n.edge(.05) * (w + .4), .5, .62), gr, '#31190f'); gr = n.mix(n.cav(.1) * .5, gr, '#0a1712'); du = n.gr('dust', .5) + n.ss(n.up(), .5, 1) * n.ss(n.noise(4, 5, .7), .45, .8) * .5; gr = n.mix(du * .3, gr, '#93998a')
        gm = n.mix(n.noise(6, 5, .7), '#a87b2a', '#dcb25a'); d['color'] = n.mix(go, n.mix(fl, d['color'], gr), gm); d['rough'] = n.clamp(n.mf(go, n.mf(fl, d['rough'], .16 + n.gr('smudge', .5) * .25 + du * .25), .34)); d['metal'] = go * .85; d['bump'] = d['bump'] + go * .010 - fl * .006; d['bev'] = .014; return d
    return f
# body: face (two halves so the map stays sharp), long sides, underside
xs = lambda a, b, n: [a + (b - a) * i / n for i in range(n + 1)]
for a, b in ((-3.52, 0), (0, 3.62)):
    o = loft(xs(a, b, 3)); tag(o, shift=False); grainx(o); bm_do(o, lambda q: bmesh.ops.delete(q, geom=[c for c in q.faces if abs(c.normal.x) > .9], context='FACES')); s_ = split(o, lambda n, c: n.z < .3 and n.z > -.5); under = split(o, lambda n, c: n.z < -.5)
    far = split(s_, lambda n, c: n.y > 0); sm = lacquer('gz_side', lambda n, x, y, z: ((x + 4.5) / 9., (z - .20) / .34)); k.add(g, o, top_w, dens=1.25); k.add(g, s_, sm, dens=1.4); k.add(g, far, sm, dens=.5); k.add(g, under, rose, dens=.08)
sm2 = {}
for s in (-1, 1):
    x0 = 3.60 if s > 0 else 3.48; o = loft(sorted(s * x for x in xs(x0, 4.5, 5)), .022, ZB - .01); tag(o, shift=False); bev(o, .03, 2, 50); grainx(o); L = 4.5 - x0; tp = split(o, lambda n, c: n.z > .4)
    k.add(g, tp, lacquer('gz_top', lambda n, x, y, z, s=s, x0=x0, L=L: ((x * s - x0) / L, y / 1.62 + .5)), dens=1.5); k.add(g, o, lacquer('gz_side', lambda n, x, y, z, s=s, x0=x0: ((x + 4.5) / 9., (z - .20) / .34)), dens=1.2)
    # nut: a dark strip over the whole width, following the arch
    xn = s * (x0 - .10); ys = np.linspace(-.97, .97, 9); k.add(g, bev(sweep([(xn, WD * y * .98, ZS + HA * (1 - y * y) + .025) for y in ys], [(-.035, -.05), (.035, -.05), (.028, .05), (-.028, .05)]), .008, 1), rose, dens=1.3)
# feet
for x in (-3.0, 3.0):
    a = at(prism(rpoly([(-.78, 0), (-.56, 0), (-.50, .10), (.50, .10), (.56, 0), (.78, 0), (.72, .235), (-.72, .235)], .02, 2), 1.2, 0), (0, 0, 0)); a.data.transform(Matrix(((0, 0, 1, x - .6), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); b = prism(rpoly([(-.40, .24), (-.40, .205), (-.24, .17), (-.17, .10), (-.20, .03), (-.15, 0), (.15, 0), (.20, .03), (.17, .10), (.24, .17), (.40, .205), (.40, .24)], .025, 2), 2.4, 0); b.data.transform(Matrix(((1, 0, 0, x), (0, 0, 1, -1.2), (0, 1, 0, 0), (0, 0, 0, 1))))
    outward(a); outward(b); boo(a, b, 'INTERSECT'); 'uv' in a and a.__delitem__('uv'); k.add(g, bev(a, .012, 1, 40), rose, dens=.9)
# strings and their bridges: low strings at the back, bridges further left
ivory = plastic('#ece4d2', .34, .001, .4, .8, .1, .3, .3, '#5d4a33'); R = random.Random(5); NB = 21
colr = [flat('#dcd8cc', .3), metal('#b58b52', .32, 0, .2, .3), flat('#2f8a5b', .32)]
for i in range(NB):
    t = i / (NB - 1); y = -.66 + 1.32 * t; yb = y; f = y / WD; zt = ZS + HA * (1 - f * f); xb = 2.35 - 4.35 * t ** .92 + R.uniform(-.05, .05); h = .27 + .035 * t; w = .085
    pr = prism([(-w, 0), (-w * .55, 0), (-.012, h * .50), (.012, h * .50), (w * .55, 0), (w, 0), (.022, h * .86), (.022, h), (-.022, h), (-.022, h * .86)][::-1], .044, 0); pr.data.transform(Matrix(((0, 0, 1, -.022), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); outward(pr)
    k.add(g, at(pr, (xb, yb, zt - .004), (-atan2(-2 * HA * f, WD) * .8, 0, R.uniform(-.06, .06))), ivory, dens=1.3)
    r = .0065 + .0065 * t; zn = lambda s: ZS + HA * (1 - f * f) + .078; x1, x2 = 3.50, -3.38; pts = [(x1 + .20, y * .97, zn(1) - .035), (x1, y, zn(1) + r), (xb, yb, zt + h + r - .006), (x2, y, zn(-1) + r), (x2 - .26, y * .97, zn(-1) - .055)]
    o = sweep(pts, circ(r, 5), 's'); u = o.data.uv_layers[0]; a = np.empty(len(u.data) * 2, 'f'); u.data.foreach_get('uv', a); a = a.reshape(-1, 2); a[:, 1] *= .02; a[:, 0] = a[:, 0] % 10; u.data.foreach_set('uv', a.ravel()); k.add(st, o, colr[2] if i % 5 == 2 else (colr[1] if t > .62 else colr[0]), sharp=0, wn=False)
    k.add(g, at(lathe([(.020, 0), (.020, .008), (.008, .010)], 8), (x1 + .19, y * .97, zn(1) - .055), (0, .2, 0)), gold, dens=1.)
k.finish(view=(-24, 17), close=(Vector((3.4, -.4, .6)), .85), close2=(Vector((.6, -.2, .7)), .8), back=(160, 20))
