"""The report mine: golden hour in a red canyon whose strata are made of filing cabinets.  Everything in the page's metres."""
from kit import *
from green import *
LIGHT = dict(key=(-.66, .44, .61), k=1.15, col=(1, .74, .46), angle=.7, hdri='evening_road_01_puresky', res='8k', rot=0, sky=.36, sky_col=(1.05, .98, 1.02), clamp=5, back=(.8, 1.6), back_col=(1.12, 1, .9), patch=(.42, .2, .11), plate_ground=(.45, .2, .1))
R = random.Random; TAU = 2 * math.pi
def mats():
    S = surf; S('cliff', 5, .9, .8); S('cliff_cream', 5, .92); S('cliff_dark', 4, .92); S('sand', 4, .95); S('ballast', 2, .95); S('timber', 2, .85); S('planks', 1.6, .85, px=(512, 0, 0)); S('cab_green', 1.4, .5); S('cab_grey', 1.4, .5, px=(512, 0, 0)); S('cab_tan', 1.4, .5, px=(512, 0, 0)); S('rust', 1.2, .8, px=(512, 0, 0))
    S('paper', .8, .95, px=(512, 0, 0)); S('cardboard', 1.4, .9, px=(256, 0, 0)); S('rope', .3, .95, px=(256, 0, 0)); S('form', 1, .9, px=(512, 0, 0)); S('rail', 1, .28, col=(.42, .36, .32), metal=1); S('iron', 1, .55, col=(.045, .036, .032)); S('black', 1, 1, col=(.004, .003, .003)); S('chrome', 1, .2, col=(.62, .6, .56), metal=1); S('label', 1, .8, col=(.72, .64, .48)); S('red', 1, .5, col=(.45, .05, .025)); S('brass', 1, .3, col=(.6, .40, .15), metal=1); S('glow_lamp', 1, .5, col=(1, .74, .36)); S('white', 1, .6, col=(.72, .66, .56))
# ---------------------------------------------------------------- rock
def n3(*p): return noise.noise(Vector((*p, .5)[:3]))
def ring(x, y, f=1., r=80 / TAU): a = x / r; return (math.cos(a) * r * f, math.sin(a) * r * f, y * f)      # noise that closes after 80 m
def patch(G, fn, nu, nv, mat, uv=None, flip=False, tile=None):
    """a bent sheet: fn(i/nu, j/nv) -> point"""
    P = [[Vector(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]; t = tile or MATS[mat]['tile'] if isinstance(mat, str) else 1.
    U = [0.]; V_ = [0.]; m = nv // 2; k = nu // 2
    for i in range(nu): U.append(U[-1] + (P[i + 1][m] - P[i][m]).length)
    for j in range(nv): V_.append(V_[-1] + (P[k][j + 1] - P[k][j]).length)
    for i in range(nu):
        for j in range(nv):
            q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]; w = [(U[i] / t, V_[j] / t), (U[i + 1] / t, V_[j] / t), (U[i + 1] / t, V_[j + 1] / t), (U[i] / t, V_[j + 1] / t)]
            if flip: q, w = q[::-1], w[::-1]
            G.poly(q, mat if isinstance(mat, str) else mat(i, j), w)
def layers(seed, top, papers=()):
    r = R(seed); y = -.6; L = []
    while y < top + 3:
        h = r.choice((.35, .5, .8, 1.1, 1.5, 1.9)) * r.uniform(.85, 1.15); m = r.choices(('cliff', 'cliff_cream', 'cliff_dark'), (6, 2.4, 1.6))[0]; h = min(h, .55) if m == 'cliff_dark' else h; L.append([y, h, r.uniform(-.5, .5) + (.35 if m == 'cliff_cream' else -.25 if m == 'cliff_dark' else 0), m]); y += h
    for p, h in papers: i = min(range(len(L)), key=lambda i: abs(L[i][0] - p)); L[i][3] = 'paper'; L[i][2] = -.18
    return L
class Wall:
    """a stratified rock face along x: z of the face at (x, height), its top, the mesh.  Closes after 80 m."""
    def __init__(s, seed, base, top, papers=(), amp=1., period=80.): s.L = layers(seed, 14, papers); s.base, s.top, s.amp, s.seed = base, top, amp, seed; s.f = TAU / period
    def wav(s, x): return .38 * n3(*ring(x, 0, .13), s.seed) if False else .42 * noise.noise(Vector(ring(x, s.seed * 3.1, .11)))
    def z(s, x, y):
        yy = y + s.wav(x); i = max(0, next((i for i, l in enumerate(s.L) if l[0] > yy), len(s.L)) - 1); return s.zl(x, y, i, (yy - s.L[i][0]) / s.L[i][1])
    def zl(s, x, y, i, f):
        a = s.L[i][2] * .62 * s.amp; big = 1.5 * noise.noise(Vector(ring(x, y * .35 + s.seed, .16))) + .55 * noise.noise(Vector(ring(x, y * .5, .5))) + .22 * noise.noise(Vector(ring(x, i * 3.3 + f, 1.25))); g = abs(noise.noise(Vector(ring(x, s.seed + y * .05, .42)))); crack = -.75 * max(0, .1 - g) / .1
        return s.base(x) + a + big * s.amp + crack * s.amp - .10 * max(0, y) - .16 * abs(2 * min(1, max(0, f)) - 1) ** 5
    def mesh(s, G, x0, x1, step=.42, back=-16.):
        n = round((x1 - x0) / step); X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; rows = []
        for i, l in enumerate(s.L): k = 1 if l[1] < .45 else 2 if l[1] < .9 else 3; rows += [(i, (j + e) / k) for j in range(k) for e in ((.06, .94) if k == 1 else (.04 if j == 0 else 0,) if j < k - 1 else (0, .96))]
        def pt(x, r): i, f = r; t = s.top(x); y = min(s.L[i][0] + f * s.L[i][1] - s.wav(x), t); return Vector((x, y, s.zl(x, y, i, f) - (.0 if y < t else .25 * (s.L[i][0] + f * s.L[i][1] - s.wav(x) - t)))), y >= t
        P = [[pt(x, r) for r in rows] for x in X]; O = 40. * (x0 >= 40)
        for i in range(n):
            v = 0.
            for j in range(len(rows) - 1):
                a, b, c, d = P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]
                if a[1] and b[1]: break
                m = s.L[rows[j][0]][3]; m = 'cliff_cream' if m == 'paper' else m; t = MATS[m]['tile']; q = [p[0] - Vector((O, 0, 0)) for p in (a, b, c, d)]; G.poly(q, m, [(p[0].x / t, (p[0].y - .5 * p[0].z) / t) for p in (a, b, c, d)])
            # the top runs back as sandy ground
            t0, t1 = s.top(X[i]), s.top(X[i + 1]); e0, e1 = next(p[0] for p in P[i] if p[1]), next(p[0] for p in P[i + 1] if p[1]); K = 5
            for k in range(K):
                f = lambda e, u, x: Vector((x - O, e.y + .25 * noise.noise(Vector(ring(x, 40 + u * 5, .4))) * (u > 0) + .5 * u, e.z + (back - 1.5 - e.z) * u)); u0, u1 = k / K, (k + 1) / K; q = [f(e0, u0, X[i]), f(e1, u0, X[i + 1]), f(e1, u1, X[i + 1]), f(e0, u1, X[i])]; G.poly(q, 'sand', [((p.x + O) / 4, -p.z / 4) for p in q], n=(0, 1, 0))
def stacks(G, wall, X0, r):
    """a paper layer is made of real piles: bundles side by side, some pushed in, some slipping out, a few tied"""
    for i, l in enumerate(wall.L):
        if l[3] != 'paper': continue
        x = .1
        while x < 39.6:
            w = r.uniform(.5, .95); xc = x + w / 2; X = xc + X0; y0, h = l[0] - wall.wav(X), l[1]; dy = wall.wav(X + .3) - wall.wav(X - .3); x += w + r.uniform(-.02, .03); deep = r.uniform(-.05, .16)
            if y0 + h > wall.top(X) - .1: continue
            y = y0 + .01; n = max(1, round(h / .42)); H = [r.uniform(.7, 1.3) for _ in range(n)]; H = [q * (h - .02) / sum(H) for q in H]
            for q in H:
                out = deep + r.uniform(-.05, .05) + (r.uniform(.12, .3) if r.random() < .1 else 0); z = min(wall.z(X - w * .4, y + q / 2), wall.z(X + w * .4, y + q / 2)) if r.random() < .5 else wall.z(X, y + q / 2); a = r.gauss(0, 3.5); m = 'paper' if r.random() < .93 else 'cardboard'
                G.box((xc + r.uniform(-.03, .03), y + q / 2, z + out - .2), (w * r.uniform(.93, 1.02), q - .008, .7), m, rot=(r.gauss(0, 1.2), a, math.degrees(math.atan2(-dy, .6)) + r.gauss(0, .8)), along=0, skip=((0, 0, -1),))
                if r.random() < .16: G.box((xc + r.uniform(-.1, .1), y + q / 2, z + out - .19), (.035, q + .004, .705), 'rope', rot=(0, a, 0), skip=((0, 0, -1),))
                y += q
def rocks(G, n, seed, x0, x1, z0, z1, fy, s0=.05, s1=.3, mat='cliff', ex=()):
    r = R(seed); V8 = bmesh.new(); bmesh.ops.create_icosphere(V8, subdivisions=1, radius=1); B = [v.co.copy() for v in V8.verts]; F = [[v.index for v in f.verts] for f in V8.faces]; V8.free(); t = MATS[mat]['tile']
    for _ in range(n):
        x, z = r.uniform(x0, x1), z0 + (z1 - z0) * r.random(); s = s0 * (s1 / s0) ** (r.random() ** 2.2)
        if -1.5 < z < 1.5 and s > .1 or any(a < x < b for a, b in ex): continue
        q = Euler((r.random() * 6, r.random() * 6, r.random() * 6)).to_matrix(); k = [r.uniform(.6, 1.2) for _ in range(3)]; P = [q @ Vector((v.x * k[0], v.y * k[1] * .8, v.z * k[2])) * s * (1 + .35 * n3(v.x * 1.3 + _, v.y * 1.3, v.z * 1.3)) + Vector((x, fy(x, z) + s * .35, z)) for v in B]; u = r.random()
        for f in F: p = [P[i] for i in f]; G.poly(p, mat, [(u + (a.x - a.z * .6) / t, u + a.y / t) for a in p])
# ---------------------------------------------------------------- office things
def merge(G, g, M): off = len(G.v); G.v += [M @ v for v in g.v]; G.f += [[i + off for i in f] for f in g.f]; G.uv += g.uv; G.m += g.m
def at(x, y, z, ry=0, rx=0, rz=0): return Matrix.Translation(V(x, y, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(-rz), 4, 'Y')
CW, CH, CD = .72, 2., .95
def dfront(G, y, h, z, mat):
    """a drawer's face: folded steel front, label holder, handle"""
    G.box((0, y, z), (CW - .05, h, .05), mat, bevel=.012); G.box((-.0, y + h * .24, z + .028), (.2, .085, .012), 'chrome', bevel=.003); G.box((0, y + h * .24, z + .035), (.165, .056, .006), 'label'); G.box((0, y - .02, z + .075), (.24, .03, .03), 'chrome', bevel=.008); [G.box((s * .105, y - .02, z + .045), (.024, .03, .06), 'chrome') for s in (-1, 1)]; G.lathe((.28, y + h * .26, z + .02), [(.022, 0), (.022, .014), (0, .016)], 'chrome', 8, rot=(90, 0, 0))
def drawer(G, y, h, pull, mat, full=True, seed=1):
    r = R(seed); z = CD / 2 + pull; dfront(G, y, h, z, mat)
    if pull < .06: return
    a, b, c, d = -CW / 2 + .06, CW / 2 - .06, y - h / 2 + .04, y + h * .26
    for x, nn in ((a, 1), (a, -1), (b, 1), (b, -1)): G.poly([(x, c, z), (x, c, z - .85), (x, d, z - .85), (x, d, z)], mat, n=(nn, 0, 0))
    G.poly([(a, c + .01, z), (b, c + .01, z), (b, c + .01, z - .85), (a, c + .01, z - .85)], mat, n=(0, 1, 0)); G.poly([(a, c, z), (b, c, z), (b, c, z - .85), (a, c, z - .85)], mat, n=(0, -1, 0))
    if full:
        q = z - .05
        while q > max(z - .84, CD / 2 - .35): w = r.uniform(.02, .07); hh = r.uniform(.8, 1.) * (d - c) + r.uniform(0, .07); m = r.choice(('paper', 'cardboard', 'cardboard', 'label')); G.box(((a + b) / 2, c + .02 + hh / 2, q), (b - a - .04, hh, w * .7), m, rot=(r.uniform(-9, 3), 0, 0)); q -= w
def cabinet(G, mat, pulls=(0, 0, 0, 0), seed=1, shell=True):
    """a filing cabinet, 2 m, its foot at y 0, drawers 0 (top) … 3"""
    h = (CH - .14) / 4
    if shell:
        for c, d in (((-CW / 2 + .012, CH / 2, 0), (.024, CH, CD)), ((CW / 2 - .012, CH / 2, 0), (.024, CH, CD)), ((0, CH - .015, 0), (CW, .03, CD)), ((0, .04, 0), (CW, .08, CD - .04)), ((0, CH / 2, -CD / 2 + .012), (CW, CH, .024))): G.box(c, d, mat, bevel=.008)
        G.poly([(-CW / 2 + .02, .08, CD / 2 - .06), (CW / 2 - .02, .08, CD / 2 - .06), (CW / 2 - .02, CH - .03, CD / 2 - .06), (-CW / 2 + .02, CH - .03, CD / 2 - .06)], 'black')
        for i in range(5): G.box((0, .08 + h * i, CD / 2 - .03), (CW - .04, .022, .05), mat)
    for i, p in enumerate(pulls):
        if p is not None: drawer(G, .08 + h * (3 - i) + h / 2, h - .035, p, mat, seed=seed * 7 + i)
def bundle(G, w, h, d, r, M, tie=True):
    g = Geo(); g.box((0, h / 2, 0), (w, h, d), 'paper'); g.poly([(-w / 2, h + .004, d / 2), (w / 2, h + .004, d / 2), (w / 2, h + .004, -d / 2), (-w / 2, h + .004, -d / 2)], 'form', [(0, 0), (1, 0), (1, 1), (0, 1)])
    if tie:
        for a in (0, 1):
            q = (w / 2 + .012, d / 2 + .012); t = .014; P = [(-q[0], -.01, 0), (q[0], -.01, 0), (q[0], h + .015, 0), (-q[0], h + .015, 0), (-q[0], -.01, 0)] if a == 0 else [(0, -.01, -q[1]), (0, -.01, q[1]), (0, h + .015, q[1]), (0, h + .015, -q[1]), (0, -.01, -q[1])]; g.tube(P, t, 'rope', 5, cap=False)
    merge(G, g, M)
def abox(G, w, h, d, M, r, lid=True):
    """archive box with a lid and a hand hole"""
    g = Geo(); g.box((0, h / 2, 0), (w, h, d), 'cardboard', bevel=.006); lid and g.box((0, h - .06, 0), (w + .03, .15, d + .03), 'cardboard', bevel=.008); g.box((0, h * .5, d / 2 + .002), (.17, .055, .008), 'black', bevel=.003); g.box((-w * .22, h * .62, d / 2 + .003), (w * .3, h * .2, .005), 'label'); merge(G, g, M)
def beam(G, a, b, w, d=None, mat='timber', bevel=.018):
    """a squared timber between two points (page metres)"""
    a, b = Vector(a), Vector(b); L = (b - a).length; g = Geo(); g.box((0, L / 2, 0), (w, L, d or w), mat, bevel=bevel, along=1); q = (V(b) - V(a)).to_track_quat('Z', 'X'); merge(G, g, Matrix.Translation(V(a)) @ q.to_matrix().to_4x4() @ Matrix.Rotation(math.radians(90), 4, 'Z'))
def bolt(G, x, y, z, s=.035): G.cyl((x, y, z), (x, y, z + .025), s, 'iron', 6)
def track(G, x0, x1, y=0., sl=.62, z0=0., seed=1, ends=False):
    r = R(seed); n = round((x1 - x0) / sl)
    for i in range(n): x = x0 + (i + .5) * (x1 - x0) / n; G.box((x + r.uniform(-.03, .03), y - .205, z0 + r.uniform(-.04, .04)), (.24, .13, 1.95 + r.uniform(-.06, .06)), 'timber', rot=(0, r.uniform(-2, 2), r.uniform(-.6, .6)), bevel=.014, along=2)
    for s in (-1, 1):
        z = z0 + s * .62; G.box(((x0 + x1) / 2, y - .018, z), (x1 - x0, .036, .07), 'rail', bevel=.008, along=0, skip=((1, 0, 0), (-1, 0, 0))); G.box(((x0 + x1) / 2, y - .075, z), (x1 - x0, .09, .022), 'rust', along=0, skip=((1, 0, 0), (-1, 0, 0), (0, 1, 0))); G.box(((x0 + x1) / 2, y - .128, z), (x1 - x0, .024, .13), 'rust', along=0, skip=((1, 0, 0), (-1, 0, 0)))
        for i in range(n):
            x = x0 + (i + .5) * (x1 - x0) / n
            for t in (-1, 1): G.box((x, y - .118, z + t * .075), (.045, .03, .04), 'rust')
def lampbody(G, x, y, z, s=1.):
    """a miner's hurricane lamp hanging from (x, y, z)"""
    g = Geo(); g.lathe((0, -.52, 0), [(0, 0), (.13, 0), (.135, .03), (.135, .09), (.075, .12), (.07, .15)], 'iron', 12); g.lathe((0, -.37, 0), [(.06, 0), (.095, .06), (.088, .14), (.055, .19)], 'glow_lamp', 12); g.lathe((0, -.18, 0), [(.075, 0), (.1, .03), (.05, .06), (.055, .1), (0, .12)], 'iron', 12)
    for k in (-1, 1): g.tube([(k * .1, -.42, 0), (k * .15, -.36, 0), (k * .15, -.2, 0), (k * .07, -.13, 0)], .013, 'iron', 5)
    g.tube([(-.14, -.3, 0), (-.1, -.08, 0), (0, 0, 0), (.1, -.08, 0), (.14, -.3, 0)], .008, 'iron', 5); merge(G, g, at(x, y, z) @ Matrix.Scale(s, 4))
def lamppost(G, x, z, y, h=4.1, d=1):
    beam(G, (x, y - .2, z), (x + .04, y + h, z), .17); beam(G, (x - .1 * d, y + h - .25, z), (x + .95 * d, y + h - .16, z), .11); beam(G, (x + .03, y + h - .95, z), (x + .62 * d, y + h - .24, z), .08); lampbody(G, x + .8 * d, y + h - .26, z, 1.25)
def fy(x, z):
    """the ground: ballast bed under the track, sand rising to the wall"""
    e = max(0, abs(z) - 1.35); return -.2 - .03 * min(1, e) + .16 * min(1, max(0, e - .8) / 2.6) * (1 + .8 * noise.noise(Vector(ring(x, z * .5, .45)))) + .05 * noise.noise(Vector(ring(x, z * .9 + 7, .9))) * min(1, e)
def plates():
    mats(); D = Plates('leaf_desert', 2048, 1024); q1 = plants('quiver_tree_01', 'LOD1|LOD0|quiver_tree_01$'); q2 = plants('quiver_tree_02', 'LOD1|LOD0|quiver_tree_02$'); b = plants('wild_rooibos_bush', '.'); m = plants('grass_medium_01', r'(small|medium|tall)_._LOD1$'); print('PLANTS', list(q1), list(q2), list(b))
    pick = lambda d: d[sorted(d, key=lambda n: ('LOD1' not in n, n))[0]]; br = lambda o, g=1.7: [brighter(m_, g, .95, (1.08, 1, .9)) for m_ in o.data.materials]
    a, c = pick(q1), pick(q2); D.add('quiver', [heavy(a, ry=20, s=2.1, grp='src', mats=br(a))], ppm=150); D.add('quiver2', [heavy(a, ry=150, s=1.7, grp='src', mats=br(a))], ppm=150); D.add('agave', [heavy(c, ry=0, s=1.75, grp='src', mats=br(c))], ppm=170)
    L = sorted(b.values(), key=lambda o: -max(o.dimensions)); [D.add(f'bush{i}', [heavy(o, ry=i * 70, s=(1.5, 1.7, 1.6)[i] / max(o.dimensions), grp='src', mats=br(o, 2.))], ppm=170) for i, o in enumerate(L[:3])]
    D.add('straw', [grass(list(m.values()), 1.3, .4, 150, 1.5, 3, gain=3.4, sat=.75, tint=(1.5, 1., .5))], ppm=200); D.add('straw2', [grass(list(m.values()), .7, .4, 60, 1.8, 5, gain=3.4, sat=.75, tint=(1.6, 1., .45))], ppm=200); globals().update(DP=D)
def pl(w, k, x, z, s=1., y=None, flip=False):
    y = fy(x + 40 * (w == 'b'), z) - .03 if y is None else y; DP.put(w, k, (x, y, z), s, flip)
    for n in DP.items[k]['objs']: o = bpy.data.objects[n]; q = o.copy(); bpy.context.scene.collection.objects.link(q); q['grp'] = 'cast'; q.matrix_basis = Matrix.Translation(V(x + 40 * (w == 'b'), y, z)) @ Matrix.Scale(s, 4) @ o.matrix_basis
# A: the wall stands close (z −5.4) and high.  B: it falls back and down, the canyon opens
def smooth(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def openb(x): return smooth(43, 51, x) * (1 - smooth(70, 78, x))
BASE = lambda x: -6.2 - 5.2 * openb(x % 80); TOP = lambda x: (10.6 + 1.5 * noise.noise(Vector(ring(x, 3, .22))) + 1.1 * noise.noise(Vector(ring(x, 9, .7)))) * (1 - openb(x % 80)) + openb(x % 80) * (3.1 + 1.6 * noise.noise(Vector(ring(x, 5, .4))))
WALL = Wall(4, BASE, TOP, papers=((3.3, .6), (6.9, .5)))
def strips():
    for w in 'ab':
        X0 = 40 * (w == 'b'); g, G, C, r = Geo(), Geo(), Geo(), R(3 + (w == 'b')); WALL.mesh(C, X0, X0 + 40); f = lambda x, z: fy(x + X0, z)
        for a, b, n in ((8, 1.7, 9), (-1.7, -14, 16)): g.ground(0, 40, b, a, 'sand', f, 80, n)
        g.ground(0, 40, -1.7, 1.7, 'ballast', f, 80, 4); track(G, 0, 40, 0, .625, seed=2 + X0); rocks(g, 420, 5 + X0, 0, 40, -4.9, 4.5, f, .035, .2, 'ballast'); rocks(g, 90, 9 + X0, 0, 40, -5.2 if w == 'a' else -9, -3.2, f, .15, .55, 'cliff'); rocks(g, 60, 19 + X0, 0, 40, 2.2, 5, f, .1, .4, 'cliff_dark')
        # cabinets and papers that the rock has swallowed
        stacks(G, WALL, X0, R(77 + X0)); zw = lambda x, y: WALL.z(x + X0, y); CB = [('cab_green', 4.2, 1.1, -14, 12, (0, .35, 0, .0)), ('cab_grey', 7.6, 4.4, 9, -20, (.0, 0, .5, 0)), ('cab_tan', 12.4, 2.2, 78, 8, (0, .2, 0, 0)), ('cab_green', 16.6, 5.8, -24, 25, (.4, 0, 0, None)), ('cab_grey', 20.3, .4, 11, -14, (0, 0, .4, 0)), ('cab_tan', 32.2, 3.6, -8, 18, (0, .55, 0, 0)), ('cab_green', 35.6, 1.2, 93, -10, (0, 0, .25, 0)), ('cab_grey', 37.8, 6.3, 20, 12, (0, .4, 0, 0)), ('cab_tan', 1.8, 7.3, -12, 0, (0, 0, .3, 0))] if w == 'a' else [('cab_grey', 2.8, 2.4, 14, 14, (.45, 0, 0, 0)), ('cab_green', 6.8, 5.2, -80, 5, (0, 0, .3, 0)), ('cab_tan', 14.2, .3, -18, 10, (0, .3, 0, 0)), ('cab_green', 22.5, .5, 12, -12, (0, 0, .5, 0)), ('cab_grey', 27., 1.2, 84, 6, (0, .3, 0, 0)), ('cab_tan', 34.6, 2.1, -12, -16, (0, .4, 0, 0)), ('cab_green', 37.6, 5.2, 22, 10, (0, 0, .35, 0))]
        for i, (m, x, y, rz, ry, p) in enumerate(CB): c = Geo(); cabinet(c, m, p, 3 + i + X0); z = zw(x, y + 1.) ; merge(G, c, at(x, y, z - .02 + r.uniform(-.12, .1), ry, r.uniform(-6, 8), rz))
        for i in range(17): x = r.uniform(.8, 39.2); y = r.uniform(.6, 8.) if w == 'a' else r.uniform(.3, 2.4) if 9 < x < 31 else r.uniform(.6, 7); bundle(G, r.uniform(.5, .8), r.uniform(.25, .6), .6, r, at(x, y, zw(x, y + .2) - .06, r.uniform(-30, 30), r.uniform(-8, 12), r.uniform(-14, 14)), tie=r.random() < .6)
        for i in range(26): x = r.uniform(.5, 39.5); z = r.choice((r.uniform(-4.6, -1.7), r.uniform(1.8, 4))); a = r.uniform(0, 6); s = .2; y = f(x, z) + .012; e = r.uniform(.01, .05); c, d = math.cos(a) * s, math.sin(a) * s; G.poly([(x - c - d * .7, y, z - d + c * .7), (x + c - d * .7, y + e, z + d + c * .7), (x + c + d * .7, y + e * .4, z + d - c * .7), (x - c + d * .7, y + e, z - d - c * .7)], 'form', [(0, 0), (1, 0), (1, 1), (0, 1)], n=(0, 1, 0))
        # timber
        if w == 'a':
            x, y = 26.2, f(26.2, -4.6); z = zw(26.2, 1.5) + .55; G.poly([(x - 1.75, y, z - .1), (x + 1.75, y, z - .1), (x + 1.75, y + 3.5, z - .1), (x - 1.75, y + 3.5, z - .1)], 'black', n=(0, 0, 1))
            for dz in (0, .8): beam(G, (x - 1.62, y - .1, z + dz), (x - 1.42, y + 3.4, z + dz), .27); beam(G, (x + 1.62, y - .1, z + dz), (x + 1.42, y + 3.4, z + dz), .27); beam(G, (x - 1.95, y + 3.52, z + dz), (x + 1.95, y + 3.54, z + dz), .3)
            for i in range(9): G.box((x - 1.75 + i * .44, y + 3.72, z + .4), (.42, .05, 1.35 + r.uniform(-.1, .2)), 'planks', rot=(0, r.uniform(-2, 2), 0), along=2)
            for i in range(6): beam(G, (x - 1.72 - r.uniform(0, .05), y + .3 + i * .52, z - .1), (x - 1.7, y + .3 + i * .52, z + .85), .05, .4, 'planks', 0)
            lampbody(G, x, y + 3.36, z + .8, 1.2); lamp((X0 + x, y + 2.85, z + 1.), 26, (1, .55, .2), .1); lamp((X0 + x, y + 2.2, z + .2), 30, (1, .55, .2), .1)
            for q in (-.42, .42): G.box((x + q, y + .06, z + .9), (.05, .07, 2.1), 'rust', along=2)
            P = [(3.4, 9.2), (17.8, 7.4)]
        else: P = [(3.2, 8.8), (36.6, 8.4)]
        for x, h in P:          # props that hold the wall back
            y = f(x, -4.6); zt = zw(x + 1.4, h * .72) + .3; zf = max(zw(x, .4), zw(x + 2.8, .4)) + 1.5; zf = min(zf, -2.9)
            for d in (0, 2.8): beam(G, (x + d, y - .1, zf), (x + d, h * .72, zt), .24); G.box((x + d, y + .04, zf), (.6, .16, .6), 'timber', bevel=.02, along=0)
            for t in (.3, .62, .94): beam(G, (x - .35, y + (h * .72 - y) * t, zf + (zt - zf) * t + .18), (x + 3.15, y + (h * .72 - y) * t + .05, zf + (zt - zf) * t + .18), .19); [bolt(G, x + d, y + (h * .72 - y) * t + .02, zf + (zt - zf) * t + .27) for d in (0, 2.8)]
            beam(G, (x + .1, y + (h * .72 - y) * .32, zf + (zt - zf) * .32 + .1), (x + 2.7, y + (h * .72 - y) * .6, zf + (zt - zf) * .6 + .1), .14)
        for x, z, d in (((10.4, -3.35, 1), (22., -3.4, -1), (38.4, -3.3, -1)) if w == 'a' else ((11.6, -3.5, 1), (25., -3.6, -1), (39, -3.3, -1))): lamppost(G, x, z, f(x, z), 4.1, d); lamp((X0 + x + .8 * d, f(x, z) + 3.4, z + .25), 16, (1, .55, .2), .1)
        # things left lying about
        for a, x, z, h, ry, t in (('Barrel_01', 13.7, -3.6, 1.35, 0, 900), ('Barrel_01', 14.7, -4.1, 1.35, 90, 900), ('wooden_crate_01', 30.2, -3.5, 1.05, 20, 700), ('wooden_crate_02', 31.6, -3.9, .8, -15, 700), ('namaqualand_boulder_03', 8.6, -4.2, 1.5, 40, 1500)) if w == 'a' else (('wooden_crate_02', 8.6, -3.7, .85, 25, 700), ('Barrel_01', 9.9, -4.1, 1.35, 30, 900), ('namaqualand_boulder_04', 18.5, -5.4, 1.9, 10, 1700), ('boulder_01', 29.2, -4.7, 1.6, 60, 1700), ('namaqualand_boulder_03', 20.9, -8, 2.6, 160, 1500), ('namaqualand_boulder_04', 31.9, 4.3, .9, 200, 900)):
            o = ph(a, 's_' + a, tris=t, px=(512, 0, 0))['main']; q = tight([o]); scale(o, h / (q[1][1] - q[0][1])); base(o); put(o, f'{a}_{w}', (x, f(x, z) - .05 * h, z), ry); strip(o, w, .75)
        if w == 'a':
            for i, (x, z) in enumerate(((30.9, -4.7), (32.6, -4.9), (31.7, -4.8))): abox(G, .8, .52, .62, at(x, f(x, z) + (.52 if i == 2 else 0) + .0, z, r.uniform(-14, 14)), r)
            beam(G, (12.2, f(12, -3.5), -3.2), (12.9, 1.75, -3.95), .055, None, 'planks', .01)
        else:
            c = Geo(); cabinet(c, 'cab_green', (None, .5, 0, .2), 60); merge(G, c, at(24., f(24, -6.4) - .1, -6.6, 25, 0, 8)); c = Geo(); cabinet(c, 'cab_tan', (0, 0, .3, 0), 61); merge(G, c, at(33.4, f(33, -4.4) + .3, -4.3, 0, -84, 0)); [bundle(G, .7, .4, .55, r, at(x, f(x, z), z, r.uniform(-30, 30))) for x, z in ((25.2, -5.9), (26., -6.2), (12.6, -4.2), (32.2, -4.2))]
        for k, x, z, s in ((('quiver', 20.4, -4.5, .95), ('bush0', 6.1, -3.7, 1.), ('bush1', 16.1, -3.9, .9), ('straw', 2.2, -3.2, 1.), ('straw', 11.7, -2.9, .8), ('straw2', 23.6, -3., 1.), ('agave', 34.4, -4., .7), ('bush2', 36.6, -3.6, 1.), ('straw', 28.9, -2.9, .9), ('straw2', 8., 3.4, 1.), ('bush1', 17.5, 4.1, .8), ('straw', 29.7, 3.2, .9), ('straw2', 39, 3.6, 1.)) if w == 'a' else (('quiver', 16.2, -7.4, 1.05), ('quiver2', 13., -8.6, 1.), ('agave', 21.6, -5.2, .85), ('quiver2', 30.4, -8.2, 1.15), ('bush0', 10.9, -4.9, 1.1), ('bush1', 17.2, -4.4, 1.), ('bush2', 23, -8.4, 1.2), ('straw', 6., -3.3, 1.), ('straw', 15.2, -3.2, .9), ('straw2', 19.8, -3.6, 1.), ('straw', 27.4, -3.7, 1.), ('bush0', 33.2, -5.8, 1.), ('bush2', 28., -7, .9), ('straw2', 6.2, 3.3, 1.), ('straw', 14.6, 3.8, .9), ('bush1', 25.4, 4.2, .8), ('straw2', 35.7, 3.3, 1.))): pl(w, k, x, z, s, flip=r.random() < .5)
        strip(C.done(f'wall_{w}', smooth=48), w, .62); o = strip(g.done(f'ground_{w}', smooth=60), w, .8); o['ground'] = 1; strip(G.done(f'things_{w}'), w, .8)
from yahoo_kit import kits, mids
def dress(): return [('cart', (9, 0, 0), 0), ('billboard', (16, -.2, -2.6), 0), ('pillar_2', (24, -.2, 0), 0), ('pillar_4', (28, -.2, 0), 0), ('wagon', (49, 0, 0), 0), ('gate', (60, -.2, 0), 0), ('boulder_a', (69, -.2, 0), 0)]
