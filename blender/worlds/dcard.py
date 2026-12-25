"""The Midnight Card: a forest gorge under a full moon.  Everything in the page's metres."""
from kit import *
from green import *
from yahoo import patch, merge, at, beam, rocks, bolt, smooth
LIGHT = dict(key=(-.60, .58, -.55), k=1.8, col=(.62, .80, 1.), angle=1.6, hdri=None, sky=.25, sky_col=(.34, .62, 1.), fill=dict(dir=(-.55, .5, .67), k=.36, col=(.40, .68, 1.), angle=70), back=(1, 1.6), back_img='sky.png', patch=(.05, .075, .045), plate_ground=(.05, .08, .045), fog=dict(color=[.068, .128, .205], near=18, far=62))
R = random.Random; TAU = math.tau
def n3(*p): return noise.noise(Vector((*p, .5)[:3]))
def ring(x, y, f=1., r=80 / TAU): a = x / r; return (math.cos(a) * r * f, math.sin(a) * r * f, y * f)
def mats():
    S = surf; S('bark', 3, .92, px=(1024, 0, 0)); S('bark2', 2.5, .92); S('rock', 4, .8, .7); S('moss', 2, .95); S('soil', 2, .95, px=(512, 0, 0)); S('planks', 1.6, .85, px=(512, 0, 0)); S('timber', 1.6, .85, px=(512, 0, 0)); S('rope', .3, .95, px=(256, 0, 0)); S('bronze', 1.2, .35, px=(512, 0, 0), metal=.85); S('shroom', 1, .7, px=(256, 0, 0)); S('fall', 2.5, .25, px=(512, 0, 0))
    S('foam', 1, .8, col=(.74, .82, .88)); S('water', 1, .08, col=(.012, .022, .026)); S('brass', 1, .28, col=(.6, .40, .15), metal=1); S('iron', 1, .5, col=(.03, .03, .034)); S('glow_win', 1, 1, col=(1, .62, .24)); S('glow_lamp', 1, 1, col=(1, .72, .34)); S('glass', 1, .03, col=(.75, .88, .95)); S('dark', 1, .9, col=(.012, .013, .014)); S('cloth', 1, .95, col=(.30, .06, .05)); S('linen', 1, .95, col=(.62, .58, .48)); S('paper', 1, .9, col=(.72, .62, .44)); S('white', 1, .5, col=(.75, .73, .66)); S('gills', 1, .8, col=(.62, .50, .36))
# ---------------------------------------------------------------- trees
def trunk(G, x, z, r, y0, y1, seed, mat='bark', flare=.9, lean=(0, 0), nu=22, step=.8, taper=.75, foot=None):
    """a giant's trunk: fluted, wrung, roots spread at the foot. returns front(y) = z of its face"""
    foot = y0 if foot is None else foot; n = max(3, round((y1 - y0) / step)); t = MATS[mat]['tile']; k = max(1, round(TAU * r / t)); w = R(seed).uniform(-.05, .05); f3, f5 = R(seed + 1).uniform(0, 6), R(seed + 2).uniform(0, 6)
    def c(y): f = (y - y0) / 14; return x + lean[0] * f + .25 * n3(seed, y * .13), z + lean[1] * f
    def rad(a, y): e = math.exp(-max(0, y - foot) / 1.5) * flare; A = a + w * y; return r * (1 - (1 - taper) * (y - y0) / max(1, y1 - y0)) * (1 + .07 * math.cos(3 * A + f3) + .05 * math.cos(5 * A + f5) + .10 * n3(math.cos(a) * 1.3, math.sin(a) * 1.3, y * .35 + seed) + .05 * n3(math.cos(a) * 3, math.sin(a) * 3, y * .9 + seed) + e * (.55 + .45 * math.cos(5 * A + f3) + .2 * math.cos(9 * A)))
    P = [[Vector((c(y)[0] + math.cos(a) * rad(a, y), y, c(y)[1] + math.sin(a) * rad(a, y))) for a in [TAU * i / nu for i in range(nu)]] for y in [y0 + (y1 - y0) * j / n for j in range(n + 1)]]
    for j in range(n):
        for i in range(nu): e = (i + 1) % nu; v0, v1 = (y0 + (y1 - y0) * j / n) / t, (y0 + (y1 - y0) * (j + 1) / n) / t; G.poly([P[j][e], P[j][i], P[j + 1][i], P[j + 1][e]], mat, [((i + 1) / nu * k, v0), (i / nu * k, v0), (i / nu * k, v1), ((i + 1) / nu * k, v1)])
    return lambda y, a=90.: (lambda q: Vector((c(y)[0] + math.cos(q) * rad(q, y), y, c(y)[1] + math.sin(q) * rad(q, y))))(math.radians(a))
def limb(G, P, r0, r1, seed, mat='bark', seg=11, flat=0., cap=True):
    """a bent bough through the points P (Catmull), r0 -> r1; flat: how much its upper side is worn level"""
    Q = [Vector(p) for p in P]; Q = [2 * Q[0] - Q[1]] + Q + [2 * Q[-1] - Q[-2]]; C = []
    for i in range(1, len(Q) - 2):
        for k in range(5): t = k / 5; a, b, c, d = Q[i - 1:i + 3]; C.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    C.append(Q[-2]); n = len(C); T = MATS[mat]['tile']; up = Vector((0, 1, 0)); rings = []; L = 0.
    for i, p in enumerate(C):
        d = (C[min(i + 1, n - 1)] - C[max(i - 1, 0)]).normalized(); s = d.cross(up).normalized() if abs(d.y) < .95 else Vector((1, 0, 0)); u = s.cross(d); L += (p - C[i - 1]).length if i else 0; r = r0 + (r1 - r0) * (i / (n - 1)) ** .8; row = []
        for k in range(seg): a = TAU * k / seg; q = r * (1 + .16 * n3(math.cos(a) * 1.1, math.sin(a) * 1.1 + seed, L * .8) + .07 * n3(math.cos(a) * 3, math.sin(a) * 3 + seed, L * 2)); h = math.sin(a) * q; h = min(h, r * (1 - .34 * flat)) if flat else h; row.append(p + s * math.cos(a) * q + u * h)
        rings.append((row, L))
    k = max(1, round(TAU * r0 / T))
    for (A, la), (B, lb) in zip(rings, rings[1:]):
        for i in range(seg): e = (i + 1) % seg; G.poly([A[i], A[e], B[e], B[i]][::-1], mat, [(i / seg * k, la / T), ((i + 1) / seg * k, la / T), ((i + 1) / seg * k, lb / T), (i / seg * k, lb / T)][::-1])
    if cap:      # the cut ends look outwards; cut wood when `cap` names it
        for row, d in ((rings[-1][0][::-1], C[-1] - C[-2]), (rings[0][0], C[0] - C[1])): m = cap if isinstance(cap, str) else mat; q = sum(row, Vector()) / seg; s = d.cross(up).normalized() if abs(d.normalized().y) < .95 else Vector((1, 0, 0)); u = s.cross(d.normalized()); G.poly(row, m, [(.5 + (p - q).dot(s) / (2.6 * r0), .5 + (p - q).dot(u) / (2.6 * r0)) for p in row], n=tuple(d))
    return C
def shrooms(G, p, r, n=3, s=.3, out=(0, 0, 1)):
    """shelf mushrooms stacked on bark at p"""
    d = Vector(out).normalized(); ry = math.degrees(math.atan2(d.x, d.z))
    for i in range(n): k = s * r.uniform(.6, 1.15); g = Geo(); g.lathe((0, 0, 0), [(0, -.16 * k), (.5 * k, -.13 * k), (.96 * k, -.02 * k)], 'gills', 9, arc=180, rot=(0, 180, 0)); g.lathe((0, 0, 0), [(.96 * k, -.02 * k), (1. * k, .05 * k), (.8 * k, .16 * k), (.45 * k, .22 * k), (0, .24 * k)], 'shroom', 9, arc=180, rot=(0, 180, 0)); merge(G, g, at(p[0] + r.uniform(-.25, .25) * s * 2, p[1] + i * s * .85, p[2], ry, r.uniform(-6, 10)))
def lamp_(G, x, y, z, s=1.):
    """a small paper-and-wood lantern hanging from (x, y, z)"""
    g = Geo(); w, h = .13, .3; g.box((0, -.32, 0), (w * 1.7, h, w * 1.7), 'glow_lamp'); [g.box((a * w, -.32, b * w), (.025, h + .06, .025), 'timber', along=1) for a in (-1, 1) for b in (-1, 1)]; g.box((0, -.49, 0), (.34, .035, .34), 'timber', bevel=.006); g.box((0, -.15, 0), (.34, .03, .34), 'timber', bevel=.006); g.lathe((0, -.135, 0), [(.24, 0), (.2, .02), (.05, .1), (0, .11)], 'iron', 4, rot=(0, 45, 0)); [g.box((0, -.32, b * w * .9), (.27, .015, .012), 'timber', along=0) for b in (-1, 1)]; g.tube([(0, -.03, 0), (0, 0, 0)], .012, 'iron', 5); merge(G, g, at(x, y, z) @ Matrix.Scale(s, 4))
def boulders(G, L, seed):
    """wet rocks: (x, y, z, size)"""
    r = R(seed); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1); C = [v.co.copy() for v in b.verts]; F = [[v.index for v in f.verts] for f in b.faces]; b.free()
    for n, (x, y, z, s) in enumerate(L):
        k = [r.uniform(.75, 1.2) for _ in range(3)]; q = Euler((r.random() * 6, r.random() * 6, r.random() * 6)).to_matrix(); P = []
        for c in C: d = q @ Vector(c); m = 1 + .30 * n3(d.x * 1.1 + n * 7, d.y * 1.1, d.z * 1.1) + .10 * noise.cell(Vector((d.x * 1.7 + n, d.y * 1.7, d.z * 1.7))); P.append(Vector((x + d.x * s * k[0] * m, y + d.y * s * .75 * k[1] * m, z + d.z * s * k[2] * m)))
        for f in F: p = [P[i] for i in f]; c = sum(p, Vector()) / 3; up = c.y > y + s * .28; G.poly(p, 'moss' if up and n % 3 else 'rock', [((v.x - v.z * .6) / 2.2 + n * .37, (v.y - v.z * .4) / 2.2) for v in p])
def waterfall(g, G, c, X0):
    """a rock wall between the hills with a lip, the water that goes over it, foam and wet boulders at its foot"""
    side = lambda x: abs(x - c) / 6.6; top = lambda x: 4.3 + .8 * n3((x - c) * .5, 3.3) - 2.1 * math.exp(-((x - c) / 2.5) ** 2) - 17. * max(0, side(x) - .60) ** 1.7; cliff(g, X0, c - 8.4, c + 8.4, -9, top, lambda x: -14.6 + .8 * min(1, side(x)) ** 2 - .9 * math.exp(-((x - c) / 2.6) ** 2), 5, step=.62, back=3., top='rock')
    for k, (dx, wd, dz, y0, y1) in enumerate(((0, 4.7, 0, -1.9, 2.9), (-1.5, 1.7, .22, -1.9, 2.86), (1.2, 2.1, .3, -1.9, 2.84))):
        def f(u, v): e = (u - .5) * wd * (1.12 - .16 * v) + .20 * n3(v * 4 + k * 3, (u > .5) * 5.); out = .15 + .75 * (1 - v ** 3) ** .5; return (c + dx + e, y0 + (y1 - y0) * v, -14.75 + dz + out + .07 * math.sin(u * 13 + k * 2 + v * 2))
        patch(g, f, 10, 9, 'fall')
    patch(g, lambda u, v: (c + (u - .5) * 4.9, 2.86 + .03 * v, -14.6 - 2. * v), 6, 2, 'fall')
    patch(g, lambda u, v: (c + (u - .5) * (6.4 - 1.6 * v), -1.9 + .05 * math.sin(u * 20 + v * 9), -12.2 - 2.2 * v), 10, 3, 'foam')      # the pool, white with foam
    for k, (dx, wd) in enumerate(((-1.2, 2.6), (1.1, 2.7))): patch(g, lambda u, v: (c + dx + (u - .5) * wd * (1.2 - .2 * v), -8. + 6.1 * v, -12.3 + .7 * (1 - v ** 3) + .06 * math.sin(u * 11 + k)), 7, 7, 'fall')
    r = R(4); q = Geo()
    for i in range(16): x = c + r.gauss(0, 1.4); s = r.uniform(.08, .2); q.lathe((x, -1.95 + r.uniform(-.05, .12), -13.5 + r.uniform(-.25, .75)), [(0, -.2 * s), (.8 * s, 0), (s, .3 * s), (.75 * s, .8 * s), (.3 * s, 1.1 * s), (0, 1.15 * s)], 'foam', 7, rot=(r.uniform(-15, 15), r.uniform(0, 90), r.uniform(-15, 15)))
    merge(g, q, Matrix.Identity(4))
    boulders(g, [(c - 3.4, -1.7, -12.9, 1.25), (c - 2.4, -2., -12., .75), (c - 4.7, -1.3, -12.4, 1.5), (c + 3.5, -1.6, -12.9, 1.35), (c + 2.5, -2., -11.9, .7), (c + 4.9, -1.2, -12.5, 1.6), (c + .1, -2.2, -11.7, .55), (c - 1.2, -2.3, -11.8, .4), (c - 3.0, .6, -14.2, .9), (c + 3.2, .9, -14.2, 1.), (c - 3.3, 2.7, -14.6, .7), (c + 3.2, 2.8, -14.7, .8), (c - .55, 2.75, -14.35, .34), (c + .95, 2.72, -14.4, .42), (c - 1.9, 2.8, -14.5, .5), (c + 2.1, 2.8, -14.5, .45)], 9)
def bigshroom(G, x, y, z, h, r, lean=0.):
    """a standing mushroom, as high as the monkey"""
    g = Geo(); w = h * r.uniform(.42, .56); g.lathe((0, 0, 0), [(.17 * h, -.1), (.12 * h, .1 * h), (.085 * h, .4 * h), (.08 * h, .74 * h)], 'linen', 10); g.lathe((0, .72 * h, 0), [(.07 * h, .0), (w * .55, -.015 * h), (w * .97, -.03 * h)], 'gills', 16); g.lathe((0, .72 * h, 0), [(w * .97, -.03 * h), (w * 1.02, .01 * h), (w * .93, .10 * h), (w * .66, .20 * h), (w * .3, .265 * h), (0, .28 * h)], 'shroom', 16)
    for k in range(9): a, u = r.uniform(0, TAU), r.uniform(.2, .8); g.lathe((w * u * math.cos(a), .72 * h + .28 * h * (1 - u ** 2.2) + .004, w * u * math.sin(a)), [(r.uniform(.03, .06) * h, 0), (.02 * h, .012 * h), (0, .014 * h)], 'white', 6)
    merge(G, g, at(x, y, z, r.uniform(0, 360), 0, lean))
def shroomring(G, x, y, z, r, X0, n=4, s=1.):
    """a family of them with a lantern in the middle"""
    for k in range(n): bigshroom(G, x + (k - (n - 1) / 2) * .85 * s + r.uniform(-.2, .2), y - .05, z + r.uniform(-.5, .5), s * (1.5, .8, 1.15, .6, 1.3)[k % 5] * r.uniform(.9, 1.1), r, r.uniform(-9, 9))
    lamp((x + X0, y + .55 * s, z + .9), 70 * s, (1, .60, .26), .15)
def owlroom(G, f, y, w, h, seed, a=90, light=True, X0=0, balcony=True):
    """a lit window with a round top, set into a trunk whose face is f(y, angle)"""
    p = f(y + h * .4, a); d_ = Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); p = p + d_ * max(0, max((f(y + h * u, a + da) - p).dot(d_) for u in (-.05, .1, .25, .4, .55, .7, .85, 1.05) for da in (-24, -16, -8, 0, 8, 16, 24))) + d_ * .10; ry = 90 - a; r = R(seed); g = Geo(); W = w / 2; hs = h - W; arc = [(W * math.cos(math.pi * k / 10), hs + W * math.sin(math.pi * k / 10)) for k in range(11)]; out = [(W, 0)] + arc + [(-W, 0)]
    g.prism([(q[0] * .97, q[1] * .985 + .01) for q in out], -.06, -.05, 'glow_win'); g.tube([(q[0] * 1.06, q[1] * 1.02, .0) for q in out], .07, 'timber', 6); g.box((0, h * .45, -.01), (.045, h * .9, .05), 'timber', along=1); g.box((0, hs * .62, -.01), (w, .045, .05), 'timber', along=0); g.box((0, hs, -.01), (w, .04, .045), 'timber', along=0); g.box((0, -.05, .09), (w + .4, .09, .34), 'planks', bevel=.015, along=0)
    for s in (-1, 1): g.poly([(s * W * .98, .04, -.035), (s * W * .98, hs, -.035), (s * W * .45, hs, -.035), (s * W * .72, hs * .45, -.035), (s * W * .62, .04, -.035)], 'cloth', n=(0, 0, 1))
    if balcony:
        b = w + 1.1; [g.box((-b / 2 + (i + .5) * b / 6, -.3, .42), (b / 6 - .015, .06, 1.05 + r.uniform(-.05, .08)), 'planks', rot=(0, r.uniform(-2, 2), 0), bevel=.01, along=2) for i in range(6)]
        for s in (-1, 1): beam(g, (s * b * .4, -1.15, .0), (s * b * .4, -.36, .82), .09); [beam(g, (s * b * .47 * k, -.32, .88), (s * b * .47 * k, .36, .9), .06) for k in (1, .33)]
        g.tube([(-b * .47, .33, .9), (-b * .16, .26, .92), (b * .16, .27, .92), (b * .47, .33, .9)], .025, 'rope', 5)
    lamp_(g, W + .42, h * .9, .36, 1.1); g.tube([(W + .42, h * .9 + .02, .36), (W + .4, h * .94, .1), (W + .3, h * .92, -.1)], .02, 'iron', 5); merge(G, g, at(p.x, y, p.z - .02, ry))
    if light: q = at(p.x, y, p.z, ry) @ V(0, h * .45, .55); lamp((q.x + X0, q.z, -q.y), 130, (1, .55, .2), .25); q = at(p.x, y, p.z, ry) @ V(W + .42, h * .9 - .32, .75); lamp((q.x + X0, q.z, -q.y), 90, (1, .58, .24), .12)
def swag(a, b, sag, n=9): a, b = Vector(a), Vector(b); return [a.lerp(b, i / n) - Vector((0, sag * 4 * (i / n) * (1 - i / n), 0)) for i in range(n + 1)]
# ---------------------------------------------------------------- plants as pictures
def hanging(name, w, h, strands, mat, seed, l=.05, dens=60, wl=.55, d=.5):
    r = np.random.default_rng(seed); P, D, val = [], [], []
    for i in range(strands):
        x, y = r.uniform(-w / 2, w / 2), r.uniform(-d / 2, d / 2); L = h * r.uniform(.25, 1) ** 1.2 * (1 - .5 * abs(x / w)); k = int(L * dens); t = np.sort(r.random(k)); ph_ = r.uniform(0, 6); P.append(np.stack([x + .05 * np.sin(t * L * 3 + ph_) + r.normal(0, .02, k), y + .04 * np.cos(t * L * 2.4 + ph_) + r.normal(0, .02, k), h - t * L], 1)); D.append(np.stack([r.normal(0, .8, k), r.normal(-.3, .7, k), np.full(k, -1.3)], 1)); val.append(np.clip(r.normal(.45, .2, k) + .1 * np.sin(ph_), 0, 1))
    return link(leaves(name, np.concatenate(P), np.concatenate(D), mat, l, l * wl, seed=seed, up=-.5, val=np.concatenate(val)), 'src')
def falls(w=4.9, h=5.1, n=15000, seed=12):
    """falling water: thousands of white threads in ropes, that widen and break up on the way down"""
    q = np.random.default_rng(seed); k = 34; cx = np.sort(q.uniform(-w / 2, w / 2, k)); wd = q.uniform(.03, .16, k); wt = q.uniform(.3, 1.2, k); c = q.choice(k, n, p=wt / wt.sum()); t = q.random(n) ** .92; x = (cx[c] + q.normal(0, 1, n) * wd[c] * (1 + 1.3 * t)) * (.94 + .16 * t) + .05 * np.sin(t * 7 + c); P = np.stack([x, q.normal(0, .08, n) + .15 * t, h * (1 - t)], 1); D = np.stack([q.normal(0, .035, n) + cx[c] * .03, q.normal(0, .05, n), -np.ones(n)], 1); m = leafmat('fallm', [(222, 234, 243), (244, 249, 252), (255, 255, 255)], .4, .75); a = leaves('falls', P, D, m, .55, .020, seed=seed, up=0, bend=.05, val=q.random(n), wild=.04)
    u = 5200; y = q.exponential(.42, u); b = leaves('fallmist', np.stack([q.normal(0, w * .30, u), q.normal(.2, .2, u), y], 1), q.normal(0, 1, (u, 3)), m, .045, .04, seed=seed + 1, val=q.random(u)); return link([a, b], 'src')
def plates():
    mats(); D = Plates('leaf_wood', 2048, 2048); fe = list(plants('fern_02', r'LOD0|LOD1|fern_02_[a-d]$|fern_02$').values()); ne = list(plants('nettle_plant', r'LOD1|LOD2').values()) or list(plants('nettle_plant', '.').values()); gm = list(plants('grass_medium_01', r'(small|medium|tall)_._LOD1$').values()); mossm = leafmat('hangm', [(92, 112, 78), (134, 154, 104), (180, 196, 144)], .5); ivy = leafmat('ivym', [(54, 92, 54), (88, 130, 72), (138, 176, 100)], .4, .35); leafm = leafmat('leafm', [(60, 94, 52), (98, 134, 70), (152, 180, 102)], .5, .4)
    print('FERN', [(o.name, tuple(round(v, 2) for v in o.dimensions)) for o in fe], [o.name for o in ne][:6])
    def clump(seed, n, w, s, L=fe, g=4.2, tint=(.95, 1, .85)):
        r = R(seed); return [heavy(o, (r.uniform(-w / 2, w / 2), r.uniform(-.03, .05), r.uniform(-.3, .3)), r.uniform(0, 360), s * r.uniform(.7, 1.15) / max(o.dimensions), 'src', rx=r.uniform(-8, 14), mats=[brighter(m, g, 1., tint) for m in o.data.materials]) for o in [r.choice(L) for _ in range(n)]]
    D.add('fern', clump(1, 7, 1.1, 1.5), ppm=210); D.add('fern2', clump(2, 5, .5, 1.25), ppm=210); D.add('fern_w', clump(4, 7, 1.0, 1.45), ppm=200, lamps=[((.5, 1.05, 1.1), 40, (1, .6, .26), .15)]); D.add('nettle', clump(3, 8, 1.2, 1.1, ne, 4.6), ppm=190); D.add('hang', hanging('hang', 2.6, 2.6, 60, mossm, 4, .045, 110, .35), ppm=150); D.add('hang2', hanging('hang2', 1.3, 3.6, 26, mossm, 9, .045, 110, .35), ppm=130); D.add('ivy', hanging('ivy', 1.3, 4.2, 15, ivy, 5, .13, 34, .85), ppm=135); D.add('ivy2', hanging('ivy2', 2.8, 2.2, 26, ivy, 6, .13, 36, .85), ppm=140)
    q = np.random.default_rng(8); n = 5200; t = q.random(n); c = np.stack([q.normal(0, 1.35, n), q.normal(0, .5, n), 1.25 + .38 * np.sin(q.normal(0, 1.2, n)) + q.normal(0, .34, n)], 1); m_ = 5200; w_ = q.random(m_); D.add('spray', link(leaves('spray', np.stack([q.normal(0, 1.15, m_), q.normal(0, .3, m_), .02 + 1.7 * w_ ** 2.6 * np.exp(-q.random(m_) * .8)], 1), q.normal(0, 1, (m_, 3)), leafmat('spraym', [(214, 226, 236), (236, 243, 248), (250, 252, 254)], .4, .6), .035, .03, seed=4), 'src'), ppm=130); D.add('falls', falls(), ppm=135, box=(-3.15, 3.15, .02, 5.3)); D.add('crown', link(leaves('crown', c, q.normal(0, 1, (n, 3)) + np.array([0, -.4, -.2]), leafm, .17, .1, seed=8), 'src'), ppm=140); D.add('fringe', [grass(gm, 4.1, .45, 700, 1.05, 3, gain=2.2, sat=1., tint=(.75, 1, .6))], ppm=170, box=(-2, 2, -.06, .42)); globals().update(DP=D)
def pl(w, k, x, y, z, s=1., flip=False, cast=True):
    DP.put(w, k, (x, y, z), s, flip)
    if cast:
        for n in DP.items[k]['objs']: o = bpy.data.objects[n]; q = o.copy(); bpy.context.scene.collection.objects.link(q); q['grp'] = 'cast'; q.matrix_basis = Matrix.Translation(V(x + 40 * (w == 'b'), y, z)) @ Matrix.Scale(s, 4) @ o.matrix_basis
# ---------------------------------------------------------------- the gorge
def cliff(G, X0, x0, x1, y0, y1, base, seed, mat='rock', step=.6, back=3.5, top='moss'):
    """broken rock along x, closes after 80 m; a mossy shelf on top"""
    def z(x, y): b = 1.4 * n3(*ring(x, y * .4 + seed * 9, .17)) + .7 * n3(*ring(x, y * .7 + seed * 5, .5)) + .3 * n3(*ring(x, y * 1.6, 1.3)); q = noise.cell(Vector(ring(x, y * .8 + .5 * n3(*ring(x, y, .6)) + seed, .45))) * .55; return base(x) + b + q - .07 * (y - y0)
    def ty(x): return y1(x) + .4 * n3(*ring(x, 3 + seed, .5))
    n = round((x1 - x0) / step); m = round((y1((x0 + x1) / 2) - y0) / step); X = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; P = [[Vector((x - X0, y0 + (ty(x) - y0) * j / m, z(x, y0 + (ty(x) - y0) * j / m))) for j in range(m + 1)] for x in X]; t = MATS[mat]['tile']
    for i in range(n):
        for j in range(m): q = [P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]]; G.poly(q, mat, [((p.x + X0) / t, (p.y - .5 * p.z) / t) for p in q])
        for k in range(3): f = lambda a, u: a + Vector((0, .35 * u + .25 * n3(a.x * .5, u * 2, 3), -back * u)); q = [f(P[i][m], k / 3), f(P[i + 1][m], k / 3), f(P[i + 1][m], (k + 1) / 3), f(P[i][m], (k + 1) / 3)]; G.poly(q, top, [((p.x + X0) / 2, -p.z / 2) for p in q], n=(0, 1, 0))
    return z, ty
def strips():
    cl = ph('namaqualand_cliff_02', 'cliffscan', tris=6500, px=(1024, 512, 0))['main']; retint(cl, 'cliffscan'); q = tight([cl]); print('CLIFF', q); scale(cl, 17 / (q[1][0] - q[0][0])); base(cl)
    for w in 'ab':
        X0 = 40 * (w == 'b'); g, G, r = Geo(), Geo(), R(5 + (w == 'b')); gap = (12.5, 16.5) if w == 'a' else (99, 99)      # A: the waterfall comes through here
        z1, t1 = cliff(g, X0, X0, X0 + 40, -12, lambda x: -1.3 + 1.2 * n3(*ring(x, 9, .3)) - 2.2 * math.exp(-((x % 80 - 14.5) / 2.2) ** 2), lambda x: -12.6, 2, step=.72); z2, t2 = cliff(g, X0, X0, X0 + 40, -12.5, lambda x: -7.4 + 1. * n3(*ring(x, 4, .35)), lambda x: -8.8, 7, step=.8, back=5)
        g.ground(0, 40, -9.5, -6, 'water', -11.6, 8, 2)
        # falling water, in steps
        if w == 'a':
            waterfall(g, G, 14.5, X0); [pl(w, 'spray', 14.5 + dx, -2.15, z, s, f, False) for dx, z, s, f in ((-.5, -13.2, 1., False), (.7, -12.4, .8, True))]; [pl(w, 'falls', 14.5 + dx, y, z, s, f, False) for dx, y, z, s, f in ((0, -2.05, -13.45, 1., False), (.25, -2.0, -13.2, .97, True), (.1, -7.2, -11.45, 1.04, True), (-.2, -8.4, -11.3, 1.1, False))]
            for x, y, k, s in ((8.6, 2.7, 'fern', 1.5), (10.3, 4., 'nettle', 1.5), (11.7, 3.7, 'fern2', 1.6), (17.3, 3.7, 'fern', 1.4), (18.8, 4., 'nettle', 1.6), (20.4, 2.7, 'fern', 1.5), (9.5, 3.3, 'fern2', 1.3), (12.4, 2.9, 'fern', 1.), (16.7, 2.9, 'fern2', 1.1), (18., 3.7, 'fern', 1.5), (19.6, 3.3, 'fern2', 1.4)): pl(w, k, x, y + .1, -14.75, s, x > 14, False)
        # scanned rock on the ledges
        for i, (x, y, z, ry, s, sy) in enumerate(((5.5, -7.6, -13.4, 6, .8, .9), (26.5, -8.2, -13.6, -8, 1., 1.05), (35, -13., -9.6, 5, .85, .8)) if w == 'a' else ((3.5, -12.6, -9.8, 10, .8, .9), (15, -7.6, -13.2, 175, .95, 1.), (31.5, -8., -13.5, -4, .9, 1.))): o = cl.copy(); o.data = cl.data.copy(); bpy.context.scene.collection.objects.link(o); o.data.transform(Matrix.Diagonal((s, s, sy, 1))); put(o, f'cl_{w}{i}', (x, y, z), ry); strip(o, w, .34)
        # giants
        T = ((3.6, -8.6, 1.55, 4), (10.2, -12.2, 1.1, 9), (20.6, -7.6, 1.8, 5), (25.8, -12.6, 1.25, 12), (31.4, -9.2, 1.35, 7), (37.2, -12, 1.2, 14)) if w == 'a' else ((4.4, -12.4, 1.2, 21), (9.4, -8., 1.7, 22), (16.6, -11.8, 1.3, 23), (22.6, -8.8, 1.45, 24), (28.8, -12.2, 1.15, 25), (33.8, -7.8, 1.65, 26)); F = []
        for i, (x, z, d, sd) in enumerate(T):
            y0 = -13 if z > -10.5 else -4.; F.append(trunk(G, x, z, d, y0, 17, sd, ('bark', 'bark2')[i % 2], .55, (r.uniform(-1, 1), r.uniform(-.6, .3)), 24 if z > -10.5 else 18, .8 if z > -10.5 else 1.1))
            for k in range(3 if z > -10.5 else 2):
                y = (6.6 + k * 2.6 + r.uniform(-.6, .8)); s = r.choice((-1, 1)); L = r.uniform(2.4, 4.6); limb(G, [(x, y, z), (x + s * L * .4, y + .7, z + .5), (x + s * L * .8, y + 1., z + r.uniform(-.2, 1.2)), (x + s * L * 1.25, y + 1.9, z + r.uniform(-.4, 1.4))], d * .26, .07, sd + k, ('bark', 'bark2')[i % 2], 8, cap=False)
                pl(w, 'crown', x + s * L * 1.05, y - .2 + r.uniform(-.3, .3), z + .9, r.uniform(.9, 1.25), r.random() < .5); pl(w, r.choice(('hang', 'hang2')), x + s * L * .7, y - 1.75, z + .75, r.uniform(.8, 1.05), r.random() < .5, False)
            # roots over the edge, moss curtains, ferns and mushrooms on the bark
            for k in range(4 if z > -10.5 else 0): a = r.uniform(20, 160); p = F[-1](-9.6, a); limb(G, [F[-1](-7., a), p + Vector((0, .3, .2)), p + Vector((math.cos(math.radians(a)) * 1.2, -1.3, .9)), p + Vector((math.cos(math.radians(a)) * 2.1, -3., 1.1))], .26, .06, k, 'bark', 7, cap=False)
            for k in range(4 if z > -10.5 else 2): y = r.uniform(-5, 6.3); a = r.uniform(50, 130); p = F[-1](y, a); kk = r.choice(('fern2', 'ivy', 'ivy', 'fern2', 'hang2')); s = r.uniform(.6, .95); pl(w, kk, p.x, y - (3.4 * s if kk == 'ivy' else 2.6 * s if kk == 'hang2' else 0), p.z + .12, s, r.random() < .5, False)
            if z > -10.5 or i % 2: y = r.uniform(.2, 3.6); a = r.choice((40, 140)); p = F[-1](y, a); shrooms(G, p, r, 5, .5, (math.cos(math.radians(a)), 0, math.sin(math.radians(a))))
        rooms = ((0, 1.7, 1.15, 1.75, 95), (2, 3.5, 1.3, 1.9, 82), (2, -2.6, 1., 1.5, 104), (4, .9, 1.05, 1.6, 98), (3, 4.4, .95, 1.4, 90)) if w == 'a' else ((1, 2.4, 1.25, 1.85, 96), (3, -.6, 1.05, 1.6, 84), (3, 4.9, .95, 1.45, 100), (5, 2.9, 1.2, 1.8, 88), (2, 3.2, .9, 1.35, 90))
        for i, (t, y, ww, h, a) in enumerate(rooms): owlroom(G, F[t], y, ww, h, 7 + i + X0, a, X0=X0, balcony=i != 2)
        # rope bridges between the giants and strings of small lanterns, far behind the lane
        a, b = (F[0](5.4), F[2](5.2)) if w == 'a' else (F[1](5.6), F[3](6.2)); P = swag(a, b, .9, 14)
        for p, q in zip(P, P[1:]): m = (p + q) / 2; G.box(m, ((q - p).length * .8, .05, .95), 'planks', rot=(0, 0, math.degrees(math.atan2(q.y - p.y, q.x - p.x))), bevel=.01, along=2)
        for s in (-1, 1): G.tube([p + Vector((0, .75, s * .48)) for p in P], .03, 'rope', 5); [G.tube([p + Vector((0, .75, s * .48)), p + Vector((0, 0, s * .48))], .014, 'rope', 4) for p in P[1:-1]]
        for a, b, sg, n in ((F[2](7.2), F[4](6.9), 1.2, 5),) if w == 'a' else ((F[3](7.6), F[5](7.2), 1.2, 5),):
            P = swag(a + Vector((0, 0, .1)), b + Vector((0, 0, .1)), sg, 12); G.tube(P, .018, 'rope', 5)
            for k in range(1, n + 1): p = P[k * 2]; lamp_(G, p.x, p.y, p.z, .95); lamp((p.x + X0, p.y - .32, p.z + .45), 60, (1, .58, .24), .12)
        # families of mushrooms, each with a lantern and ferns in its light
        for x, k, n, m in (((7.4, 1, 4, 1.), (23.2, 1, 3, 1.15), (34.4, 1, 5, .95), (29., 2, 4, 1.2)) if w == 'a' else ((6.6, 1, 4, 1.1), (19.6, 1, 5, 1.), (30.8, 1, 3, 1.2), (13.2, 2, 4, 1.2), (37.6, 1, 4, .9))):
            z_, t_ = (z1, t1) if k == 1 else (z2, t2); y = t_(x + X0) - .02 if k == 1 else t_(x + X0); z = z_(x + X0, y) - .9; shroomring(G, x, y + .1, z, r, X0, n, m); pl(w, 'fern_w', x - 1.7 * m, y - .02, z + .5, 1., False, False); pl(w, 'fern_w', x + 1.9 * m, y - .02, z + .45, .9, True, False)
        # ledges full of plants
        for i in range(17): x = r.uniform(0, 40); z = z1(x + X0, -1.6); (abs(x - 14.5) > 2.2 or w == 'b') and pl(w, r.choice(('fern', 'fern', 'nettle', 'fern2')), x, t1(x + X0) - .1, z - r.uniform(.1, .5), r.uniform(.9, 1.4), r.random() < .5, i % 2 == 0)
        for i in range(12): x = r.uniform(0, 40); pl(w, r.choice(('fern', 'nettle')), x, t2(x + X0) - .1, z2(x + X0, -7.6) - .3, r.uniform(1., 1.5), r.random() < .5, False)
        for i in range(8): x = 2.5 + i * 5 + r.uniform(-1, 1); k = r.choice(('ivy2', 'hang')); s = r.uniform(.8, 1.2); q_ = {'ivy2': 2.2, 'hang': 2.6}[k] * s; (abs(x - 14.5) > 2.6 or w == 'b') and pl(w, k, x, t1(x + X0) - q_ + .05, z1(x + X0, -2.6) + .35, s, r.random() < .5, False)
        for i in range(10): pl(w, 'fringe', 2 + i * 4, t1(2 + i * 4 + X0) - .02, z1(2 + i * 4 + X0, -1.5) + .02, 1.05, i % 2 == 0, False)
        rocks(g, 70, 3 + X0, 0, 40, -11.5, -8.6, lambda x, z: -7.5, .2, .7, 'rock'); strip(g.done(f'gorge_{w}', smooth=50), w, .42); strip(G.done(f'wood_{w}', smooth=50), w, .62)
    bpy.data.objects.remove(cl)
def retint(o, tex):
    for m in o.data.materials: im = next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name != 'Non-Color'); im.image = img(f'{TEX}/{tex}_diff.jpg')
from dcard_kit import kits, mids
def dress(): return [('ledge_a', (8, -7.2, 0), 0), ('plank', (13.6, -.1, 0), 0), ('plank', (14, -.12, 0), 0), ('plank', (14.4, -.13, 0), 0), ('ledge_b', (18.6, -7.2, 0), 0), ('lantern', (23.4, 6.2, 0), 0), ('branch_a', (29.5, -4.9, 0), 0), ('ledge_b', (48, -7.2, 0), 0), ('bell', (48.6, .02, 0), 0), ('ledge_a', (60, -7.2, 0), 0), ('nest', (62.5, .02, -.6), 0), ('mushroom', (69, -1.4, 0), 0)]
