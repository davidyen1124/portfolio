"""What the loco and the car share: steel skin with litho/embossed drawings, bogies, windows, rails under them."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
ART = os.path.dirname(os.path.abspath(__file__)) + '/../build/art'
blk = paint('#1b1c1e', '#8a857e', .45, .5, .5, 1.1, .0015, rust=.6, er=.03); gear = metal('#4b4845', .5, 0, .6, 1., .5, '#3a2415', spot=.6); tyre = metal('#8f8c87', .22, 0, .6, .9, .2, '#3a2415', spot=.3); chrome = metal('#c6c4be', .14, 0, .5, .7, .15); rub = rubber('#151517', .7, .6)
def skin(side, end, z0, z1, roofline):
    """stainless steel: art/<side>.png over the long sides, art/<end>.png over the ends, plain ribs on the roof"""
    st = metal('#bcbab5', .27, .55, .7, .75, .22, '#5b4c3c', spot=.4, dents=.004, rot=(0, 0, pi / 2), smudge=.2); red = paint('#a51f1b', '#bcbab5', .55, .26, .8, .6, .0008, rust=.15, er=.02, prime='#6d1512')
    def f(n):
        d, r = st(n), red(n); x, y, z = n.L(); nx, ny, nz = n.sep(n.geo('Normal')); v = (z - z0) / (z1 - z0); fr = n.ss(n.abs(nx), .55, .6) * n.ss(n.abs(ny), .6, .55); top = n.ss(nz, .72, .78)
        def im(a, u): c = n.new('ShaderNodeSeparateColor'); n.put(c.inputs[0], n.img(f'{ART}/{a}.png', 1., n.xyz(u, v, 0), True, box=False, ext='CLIP')); return [S(n, c.outputs[i]) for i in range(3)]
        A_, B_ = im(side, (x + 2.6) / 5.2), im(end, y / 1.24 + .5); R_, G_, H_ = [n.mf(fr, a, b) * (1 - top) for a, b in zip(A_, B_)]; R_ = n.ss(R_, .35, .65); rib = n.ss(n.abs(n.m('FRACT', x * 2.6) - .5), .47, .485) * top; G_ = n.max(G_, rib)
        for q in ('rough', 'metal', 'bump'): d[q] = n.mf(R_, d[q], r[q])
        c = n.mix(R_, d['color'], r['color']); c = n.mix(n.ss(G_, .25, .75) * .85, c, '#17130f'); gl = n.ss(n.noise((9, 9, 1.4), 4, .7), .52, .74) * n.ss(z, z1, z0) * .5; c = n.mix(gl, c, '#4b3a2a'); low = n.ss(z + (n.noise(5, 5, .7) - .5) * .25, z0 + .25, z0); c = n.mix(low * .5, c, '#3f3226'); c = n.mix(top * n.ss(n.noise(3, 5, .7), .35, .7) * .55, c, '#4a4038'); s_ = n.ss(H_, .1, .5) * n.edge(.01) * 0
        d['color'] = c; d['rough'] = n.clamp(d['rough'] + G_ * .4 + gl * .4 + low * .25 + top * .15); d['metal'] = d['metal'] * (1 - G_ * .8) * (1 - gl * .6); d['bump'] = d['bump'] + H_ * .010 - G_ * .010; d['bev'] = .012; return d
    return f
def hull(side, front, top):
    """three outlines intersected: side (x, z), front (y, z), top (x, y)"""
    a = prism(side, 3, 0, z=-1.5); a.data.transform(Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); b = prism(front, 7, 0, z=-3.5); b.data.transform(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); outward(a); outward(b); boo(a, b, 'INTERSECT')
    if top: c = prism(top, 4, 0, z=-1); boo(a, c, 'INTERSECT')
    'uv' in a and a.__delitem__('uv'); bm_do(a, lambda q: bmesh.ops.dissolve_limit(q, angle_limit=radians(1), verts=q.verts, edges=q.edges)); return outward(a)
def split(o, f):
    n = dup(o); n.data = o.data.copy()
    for q, kp in ((o, False), (n, True)): bm_do(q, lambda b: bmesh.ops.delete(b, geom=[c for c in b.faces if bool(f(c.normal, c.calc_center_median())) != kp], context='FACES'))
    return n
def window(w, h, r=.03, d=.016, g=.018, seats=True, back=False):
    """gasket and dark glass in one piece; local x, y, looking along +z"""
    o = prism(rrect(w, h, r, 2), d, .005, 1); bm_do(o, lambda b: bmesh.ops.delete(b, geom=[f for f in b.faces if f.normal.z < -.9], context='FACES')) 
    def f(n):
        x, y, z = n.L(); m = n.ss(n.abs(x), w / 2 - g + .003, w / 2 - g - .003) * n.ss(n.abs(y), h / 2 - g + .003, h / 2 - g - .003); d_ = rub(n); s_ = n.ss(n.noise(1, 0, v=n.xyz(x * 14 + n.rnd() * 50, 0, 0)), .5, .56) * n.ss(y, -.10 * h, -.14 * h); c = n.mix(n.ss(y, h / 2, -h / 2), '#0b0f12', '#1d2427'); c = n.mix(s_ * .7 if seats else 0., c, '#3a3530'); c = n.mix(n.gr('dust', .8) * .4, c, '#7d776c'); d_['color'] = n.mix(m, d_['color'], c); d_['rough'] = n.mf(m, d_['rough'], n.clamp(.05 + n.gr('smudge', .9) * .16)); d_['bump'] = d_['bump'] * (1 - m) - m * .006; return d_
    return o, f
FRONT = lambda o, x, z, y: at(o, (x, y, z), (pi / 2, 0, 0)); BACK = lambda o, x, z, y: at(o, (x, y, z), (pi / 2, 0, pi)); NOSE = lambda o, y, z, x, tilt=0.: at(o, (x, y, z), Euler((pi / 2 - tilt, 0, pi / 2)))
def bogie(k, p, x0, wr=.185, wb=.40, G=.31):
    """two axles, sideframes with springs and axle boxes; G = half gauge (rail centre)"""
    for dx in (-wb, wb):
        x = x0 + dx; k.add(p, at(cyl(.035, .92, 0, 8, z=-.46), (x, 0, wr), (pi / 2, 0, 0)), gear, dens=.3)
        for s in (-1, 1): w = lathe([(0, .035), (.05, .034), (.058, .020), (.125, .018), (.142, .044), (wr - .003, .044), (wr, -.022), (wr + .030, -.033), (wr + .030, -.045), (0, -.045)], 20); k.add(p, at(w, (x, s * (G + .012), wr), (-s * pi / 2, 0, 0)), tyre, dens=.8 if s < 0 else .3)
    for s in (-1, 1):
        y = s * .455; dn = 1. if s < 0 else .35; pf = rpoly([(-wb - .17, .20), (-wb - .12, .11), (-wb + .10, .11), (-wb + .16, .19), (-.13, .14), (.13, .14), (wb - .16, .19), (wb - .10, .11), (wb + .12, .11), (wb + .17, .20), (wb + .14, .31), (.20, .345), (-.20, .345), (-wb - .14, .31)], .03, 1); f = prism(pf, .055, .010, 1); k.add(p, at(f, (x0, y + (.0275 if s < 0 else -.0275 + .055), 0), (pi / 2, 0, 0)), blk, dens=dn)
        for dx in (-wb, wb): k.add(p, at(box(.13, .05, .13, .015, 1), (x0 + dx, y + s * .045, wr)), blk, dens=dn); k.add(p, at(stud(.036, .018, 10), (x0 + dx, y + s * .07, wr), (-s * pi / 2, 0, 0)), gear, dens=dn)
        for dx in (-.085, .0, .085): h = [Vector((x0 + dx + .032 * cos(t), y + s * .045 + .032 * sin(t), .165 + .135 * t / (tau * 3))) for t in np.linspace(0, tau * 3, 17)]; k.add(p, tube(h, .010, 3), gear, dens=.5 * dn, sharp=0)
        k.add(p, box(.32, .055, .035, .006, 1, c=(x0, y + s * .042, .325)), blk, dens=dn); k.add(p, box(.32, .055, .03, .006, 1, c=(x0, y + s * .042, .155)), blk, dens=dn); k.add(p, at(cyl(.022, .20, .003, 8, z=-.10), (x0 + .24, y + s * .05, .27), (0, .5, 0)), gear, dens=dn)
def coupler(k, p, x, s, z=.30): k.add(p, box(.18, .085, .075, .012, 1, c=(x + s * .07, 0, z)), gear, dens=.8); k.add(p, box(.075, .15, .12, .025, 2, c=(x + s * .17, 0, z)), gear, dens=.9); k.add(p, tube(smoothpath([(x, -.16, z + .04), (x + s * .07, -.17, z - .09), (x + s * .15, -.12, z - .12)], 4), .014, 5), rub, dens=.6, sharp=0)
def rail(k, p, pts, r=.0085): k.add(p, tube(pts, r, 5), chrome, dens=.7, sharp=0)
