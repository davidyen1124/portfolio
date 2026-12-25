"""Moving Day: a sunny suburb, about 11 in the morning.  Everything in the page's metres."""
from kit import *
from green import *
LIGHT = dict(tex=.72, tex_keep=['asphalt', 'ph_sofa_02'], key=(-.5, .76, .46), k=1.0, col=(1, .945, .85), angle=.55, hdri='kloofendal_48d_partly_cloudy_puresky', res='8k', rot=150, sky=.42, sky_col=(1.12, 1, .84), clamp=5, back=(.95, 1.6), patch=(.2, .205, .17), plate_ground=(.16, .22, .06))
R = random.Random
SIDE = .16                    # the sidewalk's height
def mats():
    surf('asphalt', 4, .85); surf('asphalt_old', 4, .85); surf('concrete', 2, .85); surf('curb', 2, .85, px=(512, 0, 0)); surf('lawn', 4, .9); surf('mulch', 1, .95, px=(512, 0, 0)); surf('white', 1, .55, tex='paint_white', px=(512, 0, 0)); surf('cedar', 2, .7); surf('yellow', 1, .7, col=(.72, .42, .03)); surf('dark', 1, .5, col=(.025, .025, .027)); surf('steel', 1, .35, col=(.55, .55, .56), metal=1)
# ---------------------------------------------------------------- plants
def plates():
    mats(); sc = bpy.context.scene
    T = Plates('leaf_trees', 2048, 2048); j = plants('jacaranda_tree', r'^jacaranda_tree_LOD1$')['jacaranda_tree_LOD1']; i = plants('island_tree_01', r'^island_tree_01_LOD1$')['island_tree_01_LOD1']
    T.add('oak', [heavy(i, ry=40, s=(2.15, 2., 2.15), grp='src', mats=lm_(i))], ppm=92, slices=2, tilt=0, y0=0); T.add('ash', [heavy(j, ry=200, s=.47, grp='src', mats=lm_(j))], ppm=88, slices=2, tilt=0, y0=0)
    B = Plates('leaf_beds', 2048, 1024); box = leafmat('box', [(78, 112, 38), (116, 152, 54), (168, 196, 88)]); hyd = leafmat('hyd', [(62, 100, 36), (96, 142, 52), (150, 186, 88)]); pink = leafmat('pinkf', [(196, 74, 128), (226, 128, 172), (244, 196, 214)], .3, .7); blu = leafmat('bluef', [(98, 108, 196), (150, 160, 226), (206, 204, 240)], .3, .7); wht = leafmat('whitef', [(214, 220, 190), (240, 240, 226), (250, 248, 240)], .3, .7); red = leafmat('redf', [(160, 26, 30), (206, 44, 40), (230, 90, 70)], .3, .7)
    B.add('hedge', link(hedge('hedge', 4.04, 1.1, .8, box, 90000, .05, 3), 'src'), ppm=150, box=(-2, 2, 0, 1.24))
    def hy(name, col, s, r=.62):
        b = bush(name + '_b', r, hyd, 13000, s, .1, .065, .85); q = np.random.default_rng(s); D = q.normal(0, 1, (46, 3)); D[:, 2] = np.abs(D[:, 2]) * .9; D[:, 1] = -np.abs(D[:, 1]) * .8 - .1 + .5 * (q.random(46) < .3); D /= np.linalg.norm(D, axis=1, keepdims=True); P = D * r * np.array([1.02, 1.02, .87]); P[:, 2] += r * .36; return link([b, blossoms(name + '_f', P, D, col, .19, 210, s, .033)], 'src')
    B.add('hyd_pink', hy('hp', pink, 5), ppm=230); B.add('hyd_blue', hy('hb', blu, 6), ppm=230); B.add('hyd_white', hy('hw', wht, 8, .55), ppm=230)
    d = plants('didelta_spinosa', 'LOD1'); B.add('shrub_a', [heavy(d['didelta_spinosa_large_LOD1'], ry=30, s=.95, grp='src', mats=[brighter(m, 1.05, .8, (.8, 1, .8)) for m in d['didelta_spinosa_large_LOD1'].data.materials])], ppm=170); s = plants('searsia_burchellii', 'medium_LOD2|small_LOD2'); B.add('shrub_b', [heavy(s['searsia_burchellii_medium_LOD2'], ry=0, s=.8, grp='src', mats=lm_(s['searsia_burchellii_medium_LOD2']))], ppm=150); B.add('round', link(bush('round', .7, box, 26000, 9, .06, .036, .92, .12), 'src'), ppm=190)
    g = plants('grass_bermuda_01', r'(medium|small)_[a-f]$'); m = plants('grass_medium_01', r'(small|medium|tall)_._LOD1$')
    B.add('turf_a', [grass(list(g.values()), 4.1, .5, 5200, 1.1, 1, gain=7., sat=1.1, tint=(.72, 1.05, .6))], ppm=250, box=(-2, 2, 0, .11)); B.add('turf_b', [grass(list(g.values()), 4.1, .5, 4600, 1.25, 2, gain=7., sat=1.1, tint=(.72, 1.05, .6))], ppm=250, box=(-2, 2, 0, .13)); B.add('tuft', [grass(list(m.values()), 1.2, .35, 200, 1.35, 3, gain=5., tint=(.85, 1.05, .6))], ppm=250)
    fl = plants('celandine_01', r'celandine_01_[a-e]_LOD1$'); pe = plants('periwinkle_plant', r'_0[1-6]_LOD1$')
    def bed(kinds, extra, s, n=260, w=2.6, gain=3.2):
        r = R(s); L = [grass(list(kinds.values()), w, .7, n, 1.7, s, name='flbed', gain=gain)]; q = np.random.default_rng(s); k = 220; P = np.stack([q.uniform(-w / 2, w / 2, k), q.uniform(-.35, .35, k), q.uniform(.2, .42, k)], 1); L += link(blossoms('bf%d' % s, P, np.tile([0, -.3, 1.], (k, 1)), extra, .085, 44, s, .034), 'src'); return L
    B.add('bed_red', bed(fl, red, 21), ppm=230); B.add('bed_mix', bed(pe, wht, 22, 330, gain=2.1), ppm=230)
    globals().update(TR=T, BD=B, HV=dict(oak=(i, 40, (2.15, 2., 2.15)), ash=(j, 200, .47)))
def lawn_y(x, z): t = min(1, max(0, (-5.4 - z) / 3)); return SIDE + t * (.05 + .05 * math.sin(x * 2 * math.pi / 40) * math.sin(z * .5))
def lm_(o): return [brighter(m, (2.6 if 'jaca' in m.name else 2.3) if 'leaves' in m.name else 1.7, 1.05, (1.05, 1, .85)) for m in o.data.materials]
def shade(k, pos, s=1., ry=0):
    src, r, sc_ = HV[k]; S = sc_ if isinstance(sc_, tuple) else (sc_,) * 3; return heavy(src, pos, r + ry, tuple(v * s for v in S), mats=lm_(src))
def tree(w, k, x, z, s=1., flip=False):
    X = x + 40 * (w == 'b'); TR.put(w, k, (x, lawn_y(x, z) - .05, z), s, flip); o = shade(k, (X, lawn_y(x, z) - .05, z), s)
    if flip: o.matrix_basis = o.matrix_basis @ Matrix.Diagonal((1, 1, 1, 1))
def bedp(w, k, x, z, s=1., y=None, flip=False, cast=True):
    y = lawn_y(x, z) if y is None else y; BD.put(w, k, (x, y, z), s, flip)
    if cast:
        for n in BD.items[k]['objs']: o = bpy.data.objects[n]; q = heavy(o, (x + 40 * (w == 'b'), y, z), 0, s)
def turf(w, x0, x1, z, y, r, k=1., step=3.9):
    x = x0 + 2 * k
    while x < x1 + 1.9 * k: BD.put(w, r.choice(('turf_a', 'turf_b')), (min(x, x1 - 2 * k), y, z), k, r.random() < .5); x += step * k
# ---------------------------------------------------------------- street pieces
def pickets(G, x0, x1, z, y=SIDE, h=1.12, seed=1):
    r = R(seed); n = round((x1 - x0) / .19); s = (x1 - x0) / n
    for i in range(n):
        x = x0 + (i + .5) * s; hh = h + r.uniform(-.012, .012); w = .062; a = r.gauss(0, .5); t = .022; c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); P = [(-w, .05), (w, .05), (w, hh - .09), (0, hh), (-w, hh - .09)]; P = [(x + p * c - e * q * .2, y + e) for p, e in P]
        G.poly([(p, e, z + t) for p, e in P], 'white', n=(0, 0, 1)); 
        for a_, b_ in ((1, 2), (2, 3), (3, 4), (4, 0)): p, e = P[a_], P[b_]; G.poly([(*p, z + t), (*p, z - t), (*e, z - t), (*e, z + t)], 'white')
    for yy in (.34, .86): G.box(((x0 + x1) / 2, y + yy, z - .045), (x1 - x0, .09, .04), 'white', along=0)
    k = max(1, round((x1 - x0) / 2.6))
    for i in range(k + 1): x = x0 + (x1 - x0) * i / k; G.box((x, y + .62, z - .1), (.12, 1.24, .12), 'white', bevel=.012, along=1); G.lathe((x, y + 1.24, z - .1), [(.075, 0), (.075, .03), (.03, .04), (.062, .09), (.05, .14), (0, .165)], 'white', 8)
def curb(G, cuts):
    """profile along x with drive-in dips"""
    def low(x): return max([0.] + [min(1, max(0, 1 - (max(abs(x - c) - w / 2, 0)) / .8)) for c, w in cuts])
    X = sorted({0., 40.} | {c + s * (w / 2 + d) for c, w in cuts for s in (-1, 1) for d in (0, .4, .8)} | {i * 2. for i in range(21)})
    for a, b in zip(X, X[1:]):
        def pr(x): h = SIDE * (1 - .82 * low(x)); return [(-2.05, .004), (-2.42, -.02), (-2.44, .0), (-2.465, h - .03), (-2.5, h), (-2.68, h), (-2.72, SIDE - .02 if low(x) < .5 else h)]
        A, B = pr(a), pr(b); L = 0
        for i in range(6):
            l = math.dist(A[i], A[i + 1]); G.poly([(a, A[i][1], A[i][0]), (b, B[i][1], B[i][0]), (b, B[i + 1][1], B[i + 1][0]), (a, A[i + 1][1], A[i + 1][0])], 'curb', [(a / 2, L / 2), (b / 2, L / 2), (b / 2, (L + l) / 2), (a / 2, (L + l) / 2)]); L += l
def ragged(cx, cz, w, d, y, seed, n=26):
    r = R(seed); P = []
    for i in range(n):
        t = i / n * 4; s, f = int(t), t % 1; q = [(-w / 2 + w * f, d / 2), (w / 2, d / 2 - d * f), (w / 2 - w * f, -d / 2), (-w / 2, -d / 2 + d * f)][s]; P.append((cx + q[0] + r.uniform(-.03, .03), y, cz + q[1] + r.uniform(-.03, .03)))
    return P
def road(G, w):
    G.ground(0, 40, -2.05, 8, 'asphalt', 0, 40, 6, rot=False)
    r = R(5 + (w == 'b')); P = [(6.5, 3.4, 5.2, 1.9), (24, -1.1, 3.2, 1.3), (33, 4.2, 2.6, 3.2)] if w == 'a' else [(12, 1.3, 2.4, 1.5), (27.5, 3.6, 7.5, 1.4), (36, -1.2, 3, 1.2)]
    for i, (x, z, a, b) in enumerate(P): q = ragged(x, z, a, b, .0045, i + 3); G.poly(q, 'asphalt_old', [((p[2] if i % 2 else p[0]) / 4 + i * .37, (p[0] if i % 2 else -p[2]) / 4) for p in q])
    for z in (3.05, 3.27):                # double yellow, worn: broken into pieces
        x = 0.
        while x < 40:
            l = r.uniform(2, 5); l = min(l, 40 - x); G.ground(x, x + l, z - .055, z + .055, 'yellow', .003, max(1, int(l)), 1); x += l + (r.uniform(.01, .03) if x + l < 39.9 else 0)
def mailbox(G, x, z, y, col='steel', ry=0):
    G.box((x, y + .72, z), (.11, 1.44, .11), 'cedar', bevel=.01, along=1); G.box((x, y + 1.3, z + .16), (.09, .09, .62), 'cedar', bevel=.01, along=2); w, h, d = .17, .17, .34; q = [(x - w, y + 1.36)] + [(x + w * math.cos(math.pi * t / 10), y + 1.36 + .17 + .17 * math.sin(math.pi * t / 10)) for t in range(11)][::1] + [(x - w, y + 1.36)]; q = [(x - w, y + 1.36), (x + w, y + 1.36)] + [(x + w * math.cos(math.pi * t / 10), y + 1.53 + .17 * math.sin(math.pi * t / 10)) for t in range(11)]; G.prism(q, z - .1, z + .52, col); G.prism([(a + (a - x) * .06, b + (b - y - 1.5) * .06) for a, b in q], z + .5, z + .53, col); G.box((x + w + .012, y + 1.62, z + .1), (.012, .2, .05), 'red', bevel=.003); G.box((x + w + .012, y + 1.7, z + .16), (.012, .06, .09), 'red', bevel=.003)
def drive(G, c, w): G.ground(c - w / 2, c + w / 2, -4.9, -13.4, 'concrete', lambda x, z: lawn_y(x, z) + .012, 1, 8); G.ground(c - w / 2 - .5, c + w / 2 + .5, -3.5, -2.7, 'concrete', lambda x, z: SIDE * .18 + (SIDE * .82 + .006) * (-2.7 - z) / .8, 2, 2)
def cedarfence(G, x0, x1, z, seed=1):
    r = R(seed); x = x0
    while x < x1 - .01: w = min(.2, x1 - x); h = 2.35 + r.uniform(-.015, .015); G.box((x + w / 2, h / 2 + .2, z), (w - .012, h, .03), 'cedar', along=1, skip=((0, -1, 0), (0, 0, -1))); x += .2
    G.box(((x0 + x1) / 2, 2.58, z), (x1 - x0, .05, .16), 'cedar', along=0)
def strips():
    surf('red', 1, .5, col=(.42, .03, .02))
    for w in 'ab':
        g, G, r = Geo(), Geo(), R(31 + (w == 'b')); dv = 18.7 if w == 'a' else 21.; road(g, w); curb(G, [(dv, 3.2)])
        for a, b in ((0, dv - 2.1), (dv + 2.1, 40)): g.ground(a, b, -3.5, -2.7, 'lawn', SIDE, int(b - a), 2)
        g.ground(0, 40, -4.9, -3.5, 'concrete', SIDE + .004, 40, 1); g.ground(0, 40, -16, -4.9, 'lawn', lawn_y, 40, 11); drive(g, dv, 3.2)
        for c in (10, 30): g.ground(c - .75, c + .75, -8.2, -4.9, 'concrete', lambda x, z: lawn_y(x, z) + .014, 1, 4)
        F = [(0, 8.9), (11.1, 16.9), (21, 28.9)] if w == 'a' else [(23.1, 28.9), (31.1, 40)]; H = [(31.1, 40)] if w == 'a' else [(0, 8.9), (11.1, 18.9)]
        F = [(0, 8.9), (11.1, 16.9)] if w == 'a' else F; H = [(20.8, 28.9), (31.1, 40)] if w == 'a' else H
        for i, (a, b) in enumerate(F):
            pickets(G, a, b, -5.45, seed=i + 1); g.ground(a, b, -6.25, -5.3, 'mulch', lambda x, z: lawn_y(x, z) + .02, int(b - a), 2); x = a + .9; turf(w, a, b, -5.38, SIDE, r, .8)
            while x < b - .6: k = r.choice(('hyd_pink', 'hyd_blue', 'hyd_white', 'bed_red', 'bed_mix', 'round', 'bed_mix', 'hyd_pink')); bedp(w, k, x, -5.95 + r.uniform(-.08, .08), r.uniform(.85, 1.12), flip=r.random() < .5); x += r.uniform(1.2, 1.9)
        for a, b in H:
            n = round((b - a) / 3.95); s = (b - a) / n / 4
            for i in range(n): bedp(w, 'hedge', a + (i + .5) * 3.95 * s, -5.6, 1. if s > .97 else s, flip=i % 2 == 1)
            turf(w, a, b, -5.1, SIDE, r, .8)
        cedarfence(G, 0, dv - 1.7, -14.2, 3); cedarfence(G, dv + 1.7, 40, -14.2, 4); [G.box((dv - 1.6 + (i + .5) * .2, 1.33, -14.14), (.188, 2.2, .03), 'cedar', along=1, skip=((0, 0, -1),)) for i in range(16)]
        for q in (-.8, .8): [G.box((dv + q, y, -14.1), (1.52, .15, .04), 'cedar', bevel=.008, along=0) for y in (.5, 1.35, 2.2)]; G.box((dv + q, .93, -14.095), (1.62, .13, .035), 'cedar', rot=(0, 0, 28 if q < 0 else -28), along=0); G.box((dv + q * .16, 1.4, -14.07), (.03, .22, .03), 'dark')
        for q in (-1.72, 1.72): G.box((dv + q, 1.4, -14.08), (.17, 2.8, .17), 'cedar', bevel=.02, along=1)
        for z, y in ((-2.76, SIDE), (-3.46, SIDE)):
            for a, b in ((0, dv - 2.1), (dv + 2.1, 40)): turf(w, a, b, z, y, r, .72)
        for z in (-4.95, -6.6, -7.3, -8.1, -9., -10., -11.2, -12.6):
            y = lawn_y(20, z) - .015; F_ = [(0, 40)]
            for c, h in ((dv, 1.6),) + (((10, .75), (30, .75)) if z > -8.3 else ()): F_ = [q for a, b in F_ for q in ((a, min(b, c - h)), (max(a, c + h), b)) if q[1] - q[0] > 3.2]
            for a, b in F_: turf(w, a, b, z, y, r, .95)
        for k, x, z, s, f in ([('oak', 15.4, -7.2, 1., 0), ('ash', 36.6, -7., .95, 0), ('ash', 3., -15, .8, 1), ('oak', 21.8, -15.4, .82, 1), ('ash', 29, -15.6, .72, 0)] if w == 'a' else [('ash', 16.4, -7.1, 1., 0), ('oak', 35.8, -7.3, .96, 0), ('oak', 1.5, -15.3, .86, 0), ('ash', 24.6, -15.5, .8, 0), ('oak', 30.5, -15.8, .75, 1)]): tree(w, k, x, z, s, bool(f)); 
        for i in range(13): x = 1.2 + i * 3. + r.uniform(-.8, .8); (abs(x - dv) > 2.6) and bedp(w, r.choice(('shrub_a', 'shrub_b', 'round', 'shrub_a')), x, -13.4 + r.uniform(-.3, .2), r.uniform(1., 1.5), flip=r.random() < .5, cast=i % 2 == 0)
        for x in ((5.6, 26.4, 33.7) if w == 'a' else (6.2, 14.1, 34.4)): bedp(w, r.choice(('hyd_pink', 'hyd_white', 'shrub_a')), x, -7.6, r.uniform(1., 1.25))
        for k, x, z in ([('mailbox', 12.2, -3.05), ('mailbox', 27.6, -3.05)] if w == 'a' else [('mailbox', 8.1, -3.05), ('mailbox', 32.3, -3.05)]): mailbox(G, x, z, SIDE); bedp(w, r.choice(('bed_red', 'bed_mix')), x + .1, z - .1, .62, SIDE)
        X0 = 40 * (w == 'b'); o = strip(g.done(f'ground_{w}'), w, 1.); o['ground'] = 1; at = o.data.attributes.new('dens', 'FLOAT', 'FACE'); at.data.foreach_set('value', [1. if p.center.y < 6.5 else .55 for p in o.data.polygons]); strip(G.done(f'street_{w}'), w, .62)
        # shade from the trees across the street (nobody sees them)
        for k, x, z, s in ([('ash', 1.5, 7.5, 1.), ('oak', 21, 6.6, 1.05), ('ash', 32.5, 9.6, .9)] if w == 'a' else [('oak', 8.5, 7.2, 1.), ('ash', 24., 8., 1.05)]): t = (12.5 - z) / LIGHT['key'][2]; shade(k, (X0 + x + t * LIGHT['key'][0], t * LIGHT['key'][1], z + t * LIGHT['key'][2]), s, 60)      # slid towards the sun: the same shadow, no trunk in the road
    car = ph('covered_car', 'car', tris=5000, px=(1024, 256, 0))['main']; retint(car, 'cover'); scale(car, 1.32); base(car); turn(car, 'y', 90); a, b = bb(car); put(car, 'car', (18.7, lawn_y(18, -9) + .01, -9.4), 0); strip(car, 'a', .8)
    cans = ph('metal_trash_can', 'cans', tris=3000, px=(512, 0, 256))['main']; scale(cans, 1.35); base(cans); put(cans, 'cans', (24.2, lawn_y(24, -6.9), -6.9), 10); strip(cans, 'b', .8)
    gn = ph('garden_gnome', 'gnome', tris=2600, px=(256, 0, 0))['main']; scale(gn, 1.6 * .6 / gn.dimensions.z if gn.dimensions.z > .9 else 1.6); base(gn); put(gn, 'gnome', (7.9, lawn_y(8, -7), -7.), -15); strip(gn, 'a', 1.)
    ho = ph('outdoor_table_chair_set_01', 'garden_set', tris=4500, px=(512, 0, 0))['main']; scale(ho, 1.45); base(ho); put(ho, 'garden_set', (15.4, lawn_y(15, -11), -11.), 25); strip(ho, 'b', .8)
    wc = ph('watering_can_metal_01', 'can', tris=1500, px=(256, 0, 128))['main']; scale(wc, 1.5); base(wc); put(wc, 'can', (12.6, lawn_y(13, -7), -6.75), 40); strip(wc, 'a', .8)
from houzz_kit import kits, retint
def dress(): return [(('house_1', 'house_2', 'house_3', 'house_1b')[i], (10 + 20 * i, 0, -10.), 0) for i in range(4)]
# ---------------------------------------------------------------- what slides behind
def mids():
    from houzz_kit import mats as kitmats
    import houzz_houses as H
    def back_ground(z0, z1, w, col='lawn'):
        g = Geo(); g.ground(0, w, z0, z1, col, 0, 25, 6); return g.done('mground')
    def near():
        mats(); kitmats(); r = R(77); z0 = -22.; w = 50.; back_ground(-60, z0 + 1, w); g = {n: f().done('m_' + n) for n, f in (('h2', H.h2), ('h3b', H.h3b), ('h1', H.h1), ('h3', H.h3), ('h2b', H.h2b))}
        for n, x, z, ry, s in (('h2', 5.5, -27, 4, 1.), ('h3b', 18.2, -29.5, -8, 1.), ('h1', 30.5, -27.5, 3, .98), ('h2b', 43.2, -29, -5, 1.)): o = g[n]; o['grp'] = 'mid'; scale(o, s); put(o, 'm_' + n, (x, .2, z), ry); o['grp'] = 'mid'
        [bpy.data.objects.remove(o) for n, o in list(g.items()) if n == 'h3']
        j = plants('jacaranda_tree', r'^jacaranda_tree_LOD1$')['jacaranda_tree_LOD1']; i = plants('island_tree_01', r'^island_tree_01_LOD1$')['island_tree_01_LOD1']; q = plants('island_tree_02', r'^island_tree_02_LOD1$'); q = list(q.values())[0] if q else i
        for k, x, z, s, ry in ((i, 12., -26, 1.75, 10), (j, 24.6, -25.6, .38, 130), (q, 37., -26., 1.6, 60), (j, 49.2, -26.5, .42, 300), (i, 1., -35, 1.9, 200), (j, 25, -37, .44, 80), (i, 35, -36, 2., 310), (q, 45, -38, 1.8, 140), (j, 13, -41, .4, 200)): heavy(k, (x, 0, z), ry, s, 'mid', mats=lm_(k))
        box = leafmat('box', [(78, 112, 38), (116, 152, 54), (168, 196, 88)])
        for m in range(3): H_ = link(hedge('mh%d' % m, 6., 2.1, .9, box, 70000, .09, 5 + m, .07), 'mid'); [o.__setattr__('location', V((4 + m * 16.6, 0, -23.4))) for o in H_]
        g = Geo(); cedarfence(g, 0, 50, -23.9, 9); g.done('mfence'); return dict(z=z0, w=w, y0=0., h=14., ppm=80, haze=((.62, .74, .86), .06), tilt=2.)
    def far():
        mats(); r = R(5); w = 100.; z0 = -50.; t = plants('tree_small_02', 'LOD1|LOD2'); t = list(t.values())[0]; j = plants('jacaranda_tree', r'^jacaranda_tree_LOD1$')['jacaranda_tree_LOD1']; i = plants('island_tree_01', r'^island_tree_01_LOD1$')['island_tree_01_LOD1']; kitmats()
        hy = lambda x, z: (max(0, -z - 75) * .052) * (1 + .5 * math.sin(2 * math.pi * x / w + 1) + .22 * math.sin(4 * math.pi * x / w + 2.2) + .1 * math.sin(10 * math.pi * x / w)); g = Geo(); g.ground(0, w, -230, z0 + 1, 'lawn', hy, 50, 30); g.done('hill')
        for k in range(300):
            z = z0 - 3 - 170 * (k / 330) ** 1.15; x = r.uniform(0, w); o = r.choice((i, i, j, j, t)); hh = {'i': 4.4, 'j': 19., 't': 5.}['i' if o is i else 'j' if o is j else 't']; s = r.uniform(6, 9.5) / o.dimensions.z if o.dimensions.z else 1; heavy(o, (x, hy(x, z) - .3, z), r.uniform(0, 360), s, 'mid', mats=lm_(o))
        for n, f in (('h2', H.h2), ('h1', H.h1), ('h3', H.h3)):
            o = f().done('f_' + n)
            for k in range(5): q = o.copy(); bpy.context.scene.collection.objects.link(q); x, z = r.uniform(0, w), r.uniform(-58, -120); put(q, 'f%s%d' % (n, k), (x, hy(x, z) + .5, z), r.uniform(-25, 25)); q['grp'] = 'mid'
            bpy.data.objects.remove(o)
        return dict(z=z0, w=w, y0=0., h=31., ppm=32, haze=((.55, .70, .90), .5), mist=(z0, -230), tilt=2.)
    return [near, far]
