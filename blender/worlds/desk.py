"""The desk at night, seen by somebody 4 cm tall: 1 real cm = .34 m.  Behind it the office, out of focus (desk_pano.py + desk_blur.py).  Warm lamp, cool moon from the right."""
from bx import *
import office as OF
LIGHT = dict(hdri='office_pano', res='4k', rot=-14, sky=.17, sky_col=(1, .98, 1.02), clamp=60., key=(-.50, .78, .46), k=.86, col=(1., .75, .52), angle=7., back=(1.3, 1.5), back_col=(1, 1, 1), patch=(.10, .055, .03), env=(20, 2.4, 1.))
WARM = (1, .60, .28); COOL = (.45, .64, 1.); BACK = -15.
def mats():
    surf('top', 'walnut_veneer', 7.5, tint=(.62, .44, .33), rough=.34, px=(1024, 512, 0)); surf('keycap', 'keys', 1., nor=0, rough=.5, px=(1024, 0, 0)); surf('page', 'page', 1., nor=0, rough=.92, px=(1024, 0, 0)); surf('edge', 'edge', 1.4, nor=0, rough=.95, px=(256, 0, 0)); surf('cloth_r', 'rough_linen', 1.3, tint=(.62, .085, .06), rough=.85, px=(512, 256, 0)); surf('cloth_g', 'rough_linen', 1.3, tint=(.09, .24, .17), rough=.85, px=(512, 256, 0)); surf('cloth_b', 'rough_linen', 1.3, tint=(.10, .17, .36), rough=.85, px=(512, 256, 0)); surf('clay', 'concrete_wall_006', 6., tint=(1.25, .46, .24), rough=.85, px=(512, 256, 0)); surf('bare', 'fine_grained_wood', 2., tint=(2.6, 2.1, 1.6), rough=.7, px=(512, 256, 0)); surf('plank', 'oak_veneer_01', 2.4, tint=(1.05, .80, .55), rough=.45, px=(1024, 512, 0))
    for n, c, r, m in (('alu', (.46, .47, .49), .34, .55), ('steel', (.70, .71, .74), .20, .95), ('gold', (.80, .55, .20), .30, .9), ('black', (.014, .014, .016), .42, 0), ('rubberblk', (.02, .02, .021), .75, 0), ('ceramic', (.055, .16, .27), .10, 0), ('ceramic_in', (.78, .75, .69), .12, 0), ('coffee', (.030, .012, .005), .06, 0), ('sticky', (.88, .70, .16), .85, 0), ('sticky2', (.86, .34, .42), .85, 0), ('white', (.78, .77, .74), .4, 0), ('cream', (.74, .66, .50), .5, 0), ('red', (.62, .035, .022), .25, 0), ('blue', (.03, .13, .42), .3, 0), ('yel', (.86, .50, .03), .3, 0), ('green', (.03, .22, .11), .3, 0), ('pink', (.78, .32, .32), .8, 0), ('graph', (.05, .05, .055), .35, .4), ('soil', (.030, .019, .012), 1., 0), ('tape', (.035, .017, .011), .25, 0), ('smoke', (.05, .05, .058), .12, 0), ('string', (.55, .48, .36), .9, 0), ('gum', (.70, .72, .74), .7, 0)): surf(n, col=c, rough=r, metal=m)
    for n, c in (('leaf_a', (.055, .20, .035)), ('leaf_b', (.10, .27, .06)), ('leaf_c', (.035, .13, .028))): surf(n, col=c, rough=.32)
    surf('glass_lens', col=(.8, .85, .9), rough=.05); MATS['glass_lens'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .12
    surf('glow_bulb', col=(1, .72, .38), emit=8); surf('screen', col=(.62, .76, 1.), emit=1.1); surf('glow_led', col=(.4, 1, .55), emit=3)
FL = lambda x, y, z, ry=0, s=1.: Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Scale(s, 4)      # outlines lie on the desk: x right, y away
KEYS = list('QWERTYUIOPASDFGHJKLZXCVBNM1234567890-=[];\'\\,./`') + ['esc', 'tab', 'caps', 'shift', 'fn', 'ctrl', 'alt', 'return', 'delete', '']
def keyc(G, M, x, y, w, d, name, h=.13):
    """one key: x, y = middle on the keyboard's plane (x right, y away)"""
    i = KEYS.index(name); e = .035; P = lambda a, b, c: M @ Vector((x + a, y + b, c)); T = [(-w / 2 + e, -d / 2 + e), (w / 2 - e, -d / 2 + e), (w / 2 - e, d / 2 - e), (-w / 2 + e, d / 2 - e)]; B = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]; k = 1 / 8; u0, v0 = (i % 8) * k, 1 - (i // 8 + 1) * k; q = .46
    uv = lambda a, b: (u0 + k * (.5 + max(-q, min(q, a / d))), v0 + k * (.5 + max(-q, min(q, b / d)))); G.poly([P(a, b, h) for a, b in T], 'keycap', [uv(a, b) for a, b in T])
    for a in range(4): b = (a + 1) % 4; G.poly([P(*B[a], 0), P(*B[b], 0), P(*T[b], h), P(*T[a], h)], 'keycap', [(u0 + k * .04, v0 + k * .04)] * 4)
def laptop(G, x, z, ry):
    w, d, t = 11.4, 7.7, .42; B = FL(x, .10, z, ry); G.slab(rrect(w, d, .5, 6), 0, t, 'alu', bevel=.06, back=True, M=B); [G.lathe(B @ Vector((a, b, -.10)), [(.32, 0), (.32, .1)], 'rubberblk', 12) for a in (-4.9, 4.9) for b in (-3.2, 3.2)]
    G.slab(rrect(10.2, 3.36, .12, 3, (0, 1.05)), t - .01, t + .012, 'black', M=B); G.slab(rrect(3.9, 2.35, .14, 4, (0, -2.25)), t, t + .008, 'gum', M=B); [G.slab(rrect(.42, 3.2, .1, 3, (s * 5.42, 1.05)), t, t + .006, 'rubberblk', M=B) for s in (-1, 1)]
    K = B @ Matrix.Translation((0, 0, t + .012)); p = .66; g = .08; R = [['esc'] + list('1234567890-=') + ['delete:1.5'], ['tab:1.5'] + list('QWERTYUIOP[]') + ['\\'], ['caps:1.8'] + list("ASDFGHJKL;'") + ['return:1.7'], ['shift:2.25'] + list('ZXCVBNM,./') + ['shift:2.25'], ['fn', 'ctrl', 'alt', ':1.25', ':6', ':1.25', 'alt', 'ctrl', 'fn']]
    for j, L in enumerate(R):
        W = [float(k.split(':')[1]) if ':' in k and len(k) > 1 else 1. for k in L]; f = (10.0 / p) / sum(W); a = -5.
        for k, u in zip(L, W): u *= f * p; keyc(K, K, 0, 0, 0, 0, '') if 0 else keyc(G, K, a + u / 2, 2.38 - j * p, u - g, p - g, k.split(':')[0] if ':' in k and len(k) > 1 else k); a += u
    Q = B @ Matrix.Translation((0, d / 2 - .12, t)) @ Matrix.Rotation(math.radians(90 - 17), 4, 'X'); G.cyl(B @ Vector((-4.4, d / 2 - .1, t)), B @ Vector((4.4, d / 2 - .1, t)), .17, 'black', 12); H = 7.4; G.slab(rrect(w, H, .5, 6, (0, H / 2)), -.24, 0, 'alu', bevel=.05, back=True, M=Q); G.slab(rrect(w - .1, H - .1, .45, 6, (0, H / 2)), 0, .03, 'black', M=Q); a, b, c, e = -5.35, 5.35, .62, H - .42; G.poly([Q @ Vector(v) for v in ((a, c, .034), (b, c, .034), (b, e, .034), (a, e, .034))], 'screen', [(0, 0), (1, 0), (1, 1), (0, 1)]); G.lathe(Q @ Vector((0, H - .2, .03)), [(.05, 0), (0, .01)], 'smoke', 10, rot=(73, 0, 0)); return Q @ Vector((0, H / 2, .5)), Q @ Vector((0, H / 2, 6.))
def mug(G, x, z, ry=20, s=1.):
    P = [(1.02, 0), (1.12, .05), (1.24, .22), (1.30, .5), (1.32, 2.85), (1.36, 2.98), (1.33, 3.06), (1.25, 3.04), (1.20, 2.9)]; G.lathe((x, 0, z), [(a * s, b * s) for a, b in P], 'ceramic', 40); G.lathe((x, 0, z), [(1.2 * s, 2.9 * s), (1.17 * s, 2.2 * s)], 'ceramic_in', 40); G.lathe((x, 2.42 * s, z), [(1.18 * s, 0), (0, .001)], 'coffee', 32); a = math.radians(ry); G.tube([(x + s * math.cos(a) * (1.26 + .92 * math.sin(math.pi * t / 12) ** .7), s * (2.45 - 1.85 * t / 12), z - s * math.sin(a) * (1.26 + .92 * math.sin(math.pi * t / 12) ** .7)) for t in range(13)], .17 * s, 'ceramic', 10)
def clip(G, x, z, ry, s=1., mat='steel', y=.04):
    L = [(-.50, .02), (-.50, .0)]; P = []; a = lambda cx, cy, r, d0, d1, n=7: [(cx + r * math.cos(math.radians(d0 + (d1 - d0) * i / n)), cy + r * math.sin(math.radians(d0 + (d1 - d0) * i / n))) for i in range(n + 1)]; P = [(-.18, .13)] + a(.40, .0, .13, 90, -90) + a(-.42, .02, .15 + .0, -90, -270) + a(.50, -.0, .19, 90, -90) + [(-.30, -.19)]; c, q = math.cos(math.radians(ry)), math.sin(math.radians(ry)); G.tube([(x + s * (a_ * c + b_ * q), y + i * .0012, z + s * (-a_ * q + b_ * c)) for i, (a_, b_) in enumerate(P)], .034 * s, mat, 6)
def pencil(G, a, d, L=6., r=.135, mat='yel', sharp=True, seg=6):
    """from the rubber at a towards d; a six sided pencil"""
    a, d = Vector(a), Vector(d).normalized(); G.cyl(a, a + d * .28, r * .92, 'pink', 12); G.cyl(a + d * .28, a + d * .66, r * 1.02, 'gold', 14, cap=False); [G.cyl(a + d * k, a + d * (k + .03), r * 1.09, 'gold', 14, cap=False) for k in (.34, .42, .50, .58)]; G.cyl(a + d * .66, a + d * (L - .85), r * 1.06, mat, seg, cap=False); G.cyl(a + d * (L - .85), a + d * (L - .22), r * 1.03, 'bare', 12, r2=r * .32, cap=False); G.cyl(a + d * (L - .22), a + d * L, r * .32, 'graph' if mat in ('yel', 'black') else mat, 10, r2=.012, cap=False)
def book(G, x, y, z, w, d, t, ry, mat, round_=True):
    """a closed book lying down, its spine towards us; returns its top"""
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Y'); P = lambda a, b, c: M @ Vector((a, b, c)); c = .075; n = 10; rot = (0, ry, 0)
    for b in (c / 2, t - c / 2): G.box(P(0, b, 0), (w, c, d), mat, rot=rot, bevel=.022, along=0)
    G.box(P(0, t / 2, -.12), (w - .26, t - 2 * c, d - .36), 'edge', rot=rot, skip=((0, 1, 0), (0, -1, 0)))
    f = [(d / 2 - .10 + .26 * math.sin(math.pi * i / n) ** .6, t * i / n) for i in range(n + 1)]                    # the round back
    for (a0, b0), (a1, b1) in zip(f, f[1:]): G.poly([P(-w / 2, b0, a0), P(w / 2, b0, a0), P(w / 2, b1, a1), P(-w / 2, b1, a1)], mat)
    for s in (-1, 1):
        G.poly([P(s * w / 2, b, a) for a, b in f], mat, n=M.to_3x3() @ Vector((s, 0, 0)))
        for k in (.30, .36, .44): [G.poly([P(s * w * k - .035, b0, a0 + .008), P(s * w * k + .035, b0, a0 + .008), P(s * w * k + .035, b1, a1 + .008), P(s * w * k - .035, b1, a1 + .008)], 'gold') for (a0, b0), (a1, b1) in zip(f[1:-1], f[2:-1])]
    G.poly([P(-w * .17, t * .30, d / 2 + .165), P(w * .17, t * .30, d / 2 + .165), P(w * .17, t * .70, d / 2 + .165), P(-w * .17, t * .70, d / 2 + .165)], 'gold'); return y + t
def cassette(G, M, mat='smoke'):
    """3.4 x 2.17 x .4; its face looks along +z of M"""
    w, h, t = 3.4, 2.17, .40; hub = [[(sx * .72 + .20 * math.cos(a), .06 + .20 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]] for sx in (-1, 1)]; G.slab(rrect(w, h, .10, 3), -t / 2, t / 2, mat, bevel=.03, back=True, M=M, holes=hub); G.slab([(-1.05, -h / 2 + .02), (1.05, -h / 2 + .02), (.92, -.62), (-.92, -.62)], t / 2, t / 2 + .05, mat, bevel=.015, M=M); G.slab(rrect(3.06, 1.44, .08, 3, (0, .22)), t / 2, t / 2 + .006, 'cream', holes=[rrect(2.15, .62, .30, 5, (0, .06))], M=M); G.slab(rrect(3.06, .16, .01, 1, (0, -.33)), t / 2 + .006, t / 2 + .010, 'red', M=M)
    G.slab(rrect(2.15, .62, .30, 5, (0, .06)), t / 2, t / 2 + .003, 'tape', M=M, holes=hub)
    for sx in (-1, 1): c = M @ Vector((sx * .72, .06, 0)); G.slab([(sx * .72 + .17 * math.cos(a) * (1 if i % 4 < 2 else .72), .06 + .17 * math.sin(a) * (1 if i % 4 < 2 else .72)) for i, a in enumerate(np.linspace(0, 2 * math.pi, 25)[:-1])], -.1, t / 2 - .04, 'white', M=M)
    for a, b in ((-1.58, .97), (1.58, .97), (-1.58, -.97), (1.58, -.97), (0, -.80)): G.lathe(M @ Vector((a, b, t / 2 + (.05 if not a else 0))), [(.055, 0), (.045, .015), (0, .012)], 'steel', 10, rot=tuple(math.degrees(v) for v in (M.to_3x3() @ Matrix.Rotation(math.radians(90), 3, 'X')).to_euler()))
def phones(G, x, z, ry, s=1.):
    """headphones lying on the desk, the band standing up behind the cups"""
    M = Matrix.Translation((x, -.14 * s, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Scale(s, 4); P = lambda *p: M @ Vector(p); A = [(2.45 * math.cos(a), 2.6 + 2.75 * math.sin(a), -.25) for a in np.linspace(-.12, math.pi + .12, 25)]
    for o, r, m in ((0, .13, 'steel'),): G.tube([P(*p) for p in A], r * s, m, 8)
    G.tube([P(a * .985, b * .99 - .05, c) for a, b, c in A[6:19]], .30 * s, 'rubberblk', 10)
    for q in (-1, 1):
        R = Euler((0, math.radians(ry), math.radians(-90 * q))).to_matrix(); e = [math.degrees(v) for v in R.to_euler()]; c = P(q * 2.05, 1.55, -.05)
        G.lathe(c, [(0, .62 * s), (.60 * s, .60 * s), (1.10 * s, .50 * s), (1.32 * s, .30 * s), (1.36 * s, .10 * s), (1.30 * s, 0)], 'black', 32, rot=e); G.lathe(c, [(0, .635 * s), (.52 * s, .625 * s), (.56 * s, .60 * s)], 'steel', 28, rot=e); G.lathe(c, [(1.25 * s, 0), (1.42 * s, -.12 * s), (1.45 * s, -.30 * s), (1.32 * s, -.46 * s), (1.0 * s, -.48 * s), (.82 * s, -.34 * s), (.80 * s, -.1 * s), (0, -.1 * s)][::-1], 'rubberblk', 32, rot=e)
        G.tube([P(q * 2.45, 2.35, -.25), P(q * 2.62, 2.2, -.2), P(q * 2.62, 1.6, -.08)], .11 * s, 'steel', 8)
def steppad(G, x, z, ry, w=2.55, h=.42, mat='sticky'):
    M = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Y'); G.box((x, h / 2, z), (w, h, w), mat, rot=(0, ry, 0), bevel=.008); n = 10
    f = lambda v: h + .012 + .55 * max(0, (v - .35) / .65) ** 2.3                # the top sheet curls up at our edge
    for i in range(n): a, b = i / n, (i + 1) / n; q = [M @ Vector((s * w / 2, f(v), -w / 2 + w * v * (1 - .05 * v * v))) for s, v in ((-1, b), (1, b), (1, a), (-1, a))]; G.poly(q, mat); G.poly([p - Vector((0, .006, 0)) for p in q[::-1]], mat)
def notebook(G, x, z, ry, w=7.2, d=9.2):
    """open, seen from its lower edge: two hills of paper"""
    M = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Y'); G.box((x, .05, z), (w * 2 + .3, .10, d + .3), 'cloth_b', rot=(0, ry, 0), bevel=.03); n = 14
    for s in (-1, 1):
        f = lambda u, s=s: .12 + (.62 if s < 0 else .46) * (math.sin(math.pi * min(1, .08 + u * .92)) ** .55) * (1 - .55 * u)
        for i in range(n):
            a, b = i / n, (i + 1) / n; X = lambda u: s * w * u; q = [(a, d / 2), (b, d / 2), (b, -d / 2), (a, -d / 2)]; uv = [((u if s > 0 else 1 - u), .5 - v / d) for u, v in q]; P = [M @ Vector((X(u), f(u), v)) for u, v in q]; o = (0, 1, 2, 3) if s > 0 else (1, 0, 3, 2); G.poly([P[k] for k in o], 'page', [uv[k] for k in o]); E = [M @ Vector((X(u), y, d / 2)) for u, y in ((a, .1), (b, .1), (b, f(b)), (a, f(a)))]; G.poly([E[k] for k in o], 'edge', n=M.to_3x3() @ Vector((0, 0, 1)))
        G.poly([M @ Vector((s * w, y, v)) for y, v in ((.1, d / 2), (.1, -d / 2), (f(1), -d / 2), (f(1), d / 2))], 'edge', n=M.to_3x3() @ Vector((s, 0, 0)))
def pen(G, a, ry, L=4.7, mat='blue'):
    d = Vector((math.cos(math.radians(ry)), 0, -math.sin(math.radians(ry)))); a = Vector(a); C = lambda k0, k1, r, m, r2=None, cap=True: G.cyl(a + d * k0, a + d * k1, r, m, 16, r2=r2, cap=cap); C(0, .16, .13, 'gold'); C(.16, 1.75, .185, mat); C(1.75, 1.85, .20, 'gold'); C(1.85, L - .75, .165, mat); C(L - .75, L - .2, .155, 'black', .06, False); C(L - .2, L, .06, 'gold', .012, False); u = Vector((0, 1, 0)); G.box(a + d * .85 + u * .24, (1.5, .05, .11), 'gold', rot=(0, ry, 0), bevel=.015)
def cup(G, x, z):
    r = random.Random(5); G.lathe((x, 0, z), [(1.22, 0), (1.30, .06), (1.36, 3.25), (1.40, 3.36), (1.30, 3.36), (1.24, 3.2), (1.18, .25), (0, .2)], 'cloth_g', 36); G.lathe((x, 2.95, z), [(1.375, 0), (1.40, .03), (1.40, .16), (1.375, .19)], 'gold', 36)
    for i, (m, L) in enumerate((('yel', 6.), ('red', 5.6), ('blue', 5.9), ('yel', 5.2), ('green', 6.1), ('black', 5.7), ('white', 5.4), ('red', 6.2))):
        a = 2 * math.pi * i / 8 + r.uniform(-.2, .2); b = Vector((x - .75 * math.cos(a), .3, z - .75 * math.sin(a))); t = Vector((x + 1.10 * math.cos(a), 3.3, z + 1.10 * math.sin(a))); d = (t - b).normalized(); pencil(G, b, d, L, mat=m)
    G.tube([Vector((x + .2, .4, z)), Vector((x + .55, 3.6, z + .3)), Vector((x + .75, 5.9, z + .45))], .10, 'steel', 8)
def flowerpot(G, x, z):
    G.lathe((x, 0, z), [(2.55, 0), (2.75, .08), (2.85, .55), (2.75, .62), (2.6, .30), (0, .28)], 'clay', 40); G.lathe((x, .28, z), [(1.65, 0), (2.35, 3.05), (2.62, 3.05), (2.70, 3.15), (2.72, 3.95), (2.62, 4.05), (2.42, 4.02), (2.36, 3.5)], 'clay', 40); G.lathe((x, 3.70, z), [(2.4, 0), (1.2, .16), (0, .22)], 'soil', 24); r = random.Random(8)
    for i in range(17):
        a = i * 2.39996; e = .35 + 1.9 * (i / 16) ** .8; h = (4.6 - 2.6 * (i / 16)) * r.uniform(.85, 1.1); b = Vector((x + .5 * math.cos(a), 3.85, z + .5 * math.sin(a))); q = Vector((x + e * math.cos(a), 4. + h, z + e * math.sin(a) * .85)); G.tube([b, b.lerp(q, .5) + Vector((-.25 * math.cos(a), .5, -.2 * math.sin(a))), q], .065, 'leaf_b', 5, cap=False, r2=.045); L = r.uniform(2.1, 2.9); d = Vector((math.cos(a), r.uniform(-.25, .25), math.sin(a) + .3)).normalized(); s = d.cross(Vector((0, 1, 0))).normalized(); u = s.cross(d); n = 9; W = L * .42; m = ('leaf_a', 'leaf_a', 'leaf_b', 'leaf_c')[i % 4]
        pr = [min(1, 1.35 * math.sin(math.pi * (.06 + .94 * t / n)) ** .75 * (1.15 - .5 * t / n)) if t < n else 0 for t in range(n + 1)]; mid = [q + d * L * t / n - Vector((0, 1, 0)) * L * .42 * (t / n) ** 2 for t in range(n + 1)]
        for k in range(n):
            for g in (-1, 1): A = [mid[k], mid[k] + s * g * W * pr[k] + u * W * .22 * pr[k], mid[k + 1] + s * g * W * pr[k + 1] + u * W * .22 * pr[k + 1], mid[k + 1]]; A = A if k < n - 1 else A[:3]; A = A if g > 0 else A[::-1]; G.poly(A, m); G.poly([p - u * .012 for p in A[::-1]], m)
def crumbs(G, x0, x1, z0, z1, n, seed):
    r = random.Random(seed)
    for _ in range(n): s = r.uniform(.03, .085); G.box((r.uniform(x0, x1), s * .35, r.uniform(z0, z1)), (s, s * .7, s * r.uniform(.6, 1.6)), r.choice(('pink', 'cream', 'pink', 'graph')), rot=(r.uniform(-20, 20), r.uniform(0, 180), 0), skip=((0, -1, 0),))
def desktop(G):
    n = 40; G.ground(0, 40, BACK, 7., 'top', 0, 40, 22); f = [(BACK, 0), (BACK - .10, -.03), (BACK - .16, -.12), (BACK - .18, -1.6)]
    for (z0, y0), (z1, y1) in zip(f, f[1:]): [G.poly([(x, y0, z0), (x + 4, y0, z0), (x + 4, y1, z1), (x, y1, z1)], 'top', n=(0, .5, -.5)) for x in range(0, 40, 4)]
def piece_a():
    G = Geo(); desktop(G); s, e = laptop(G, 10.6, -7.6, 5); arealight(s, e, 1500, (.62, .76, 1.), 10.4, 6.2, spread=160)
    G.tube([(16.0, .22, -9.3), (17.2, .20, -9.6), (18.6, .14, -11.2), (20.8, .14, -12.0), (23.5, .14, -11.8), (26., .14, -13.2), (28.5, .14, -15.0), (28.8, -.5, -15.3)], .13, 'black', 8); G.box((16.1, .30, -9.28), (.9, .26, .42), 'black', rot=(0, 9, 0), bevel=.06)
    mug(G, 21.6, -5.6, -28); steppad(G, 25.6, -4.0, 9); steppad(G, 27.3, -6.6, -21, mat='sticky2', h=.24); notebook(G, 34., -9.4, -9, 5.6, 7.4); pen(G, (31.2, .83, -7.6), 24)
    y = 0
    for i, (w, d, t, ry, m) in enumerate(((8.2, 5.9, 1.25, 4, 'cloth_b'), (7.4, 5.4, .95, -5, 'cloth_r'))): y = book(G, 2.0 + 2.6, y, -12.0, w, d, t, ry, m) if 0 else y
    for x, z, ry, k, m in ((19.0, -3.1, 30, 1., 'steel'), (23.3, -2.5, -15, 1., 'steel'), (29.6, -3.2, 70, 1.05, 'red'), (2.2, -3.3, 110, 1., 'steel'), (31.2, 3.0, 24, 1., 'steel'), (32.7, 3.5, -50, 1., 'blue')): clip(G, x, z, ry, k, m)
    pencil(G, (5.4, .15, 3.7), (1, 0, -.12), 5.4); G.rbox((17.6, .30, 3.4), (1.9, .60, .95), 'pink', .10, 3, rot=(0, 18, 0)); G.box((17.95, .30, 3.29), (1.2, .64, .99), 'blue', rot=(0, 18, 0)); crumbs(G, 13.5, 21, 2.4, 4.6, 34, 3); crumbs(G, 24, 38, -3.6, -1.8, 16, 9); return G
def piece_b():
    G = Geo(); desktop(G)
    # the arm lamp: turned so that its head hangs over the desk, towards us
    k = 8.9; sw = {'ph_desk_lamp_arm_01_light': 'glow_bulb'}; T = Geo(); scan(T, 'desk_lamp_arm_01', None, 5200, (0, 0, 0), 0, k, px=(1024, 512, 0), swap=sw); L = [Vector(three(T.v[i])) for f_, m in zip(T.f, T.m) if m == 'glow_bulb' for i in f_]; c = sum(L, Vector()) / max(1, len(L)); a0 = math.degrees(math.atan2(-c.z, c.x)); ry = -a0 - 22; P0 = Vector((5.6, 0, -9.6)); scan(G, 'desk_lamp_arm_01', None, 5200, P0, ry, k, px=(1024, 512, 0), swap=sw); b = P0 + Matrix.Rotation(math.radians(ry), 3, 'Y') @ c; hi = max(three(v)[1] for v in T.v); print('DESKLAMP', [round(v, 2) for v in b], 'height', round(hi, 2)); META['points']['lamp'] = [round(b.x + 40, 2), round(b.y, 2), round(b.z, 2)]
    lamp(b + Vector((40, -.45, 0)), 2600, WARM, .35); G.lathe((5.6, 0, -9.6), [(1.62, 0), (1.62, .22), (1.52, .34), (.5, .42), (0, .43)], 'black', 40)
    y = 0
    for w, d, t, r, m in ((9.2, 6.4, 1.30, 3, 'cloth_g'), (8.3, 5.9, 1.05, -4, 'cloth_r'), (8.6, 5.6, .80, 6, 'cloth_b'), (6.9, 4.9, .92, -9, 'cloth_r')): y = book(G, 19.4, y, -8.2, w, d, t, r, m)
    M = Matrix.Translation((21.2, 1.02, -4.05)) @ Matrix.Rotation(math.radians(-8), 4, 'Y') @ Matrix.Rotation(math.radians(-19), 4, 'X') @ Matrix.Rotation(math.radians(0), 4, 'Z'); cassette(G, M); cassette(G, Matrix.Translation((17.3, .21, -3.5)) @ Matrix.Rotation(math.radians(24), 4, 'Y') @ Matrix.Rotation(math.radians(-90), 4, 'X'), 'white')
    cup(G, 27.3, -6.6); flowerpot(G, 34.9, -9.6); scan(G, 'round_spectacles', None, 5200, (13.2, 0, -4.4), 196, w=4.7, px=(512, 256, 0), swap={'ph_round_spectacles_glass': 'glass_lens'}); phones(G, 30.9, -5.0, -16, .72) if 0 else phones(G, 1.6 + 38.4 - 8.9, -4.6, 12, .62)
    for x, z, r, k, m in ((25.0, -2.6, 40, 1., 'steel'), (35.2, -3.4, -30, 1., 'steel'), (36.4, -2.9, 65, 1., 'steel'), (9.2, 3.2, 12, 1., 'red')): clip(G, x, z, r, k, m)
    G.rbox((23.4, .26, 3.5), (1.7, .52, .85), 'white', .09, 3, rot=(0, -28, 0)); G.box((23.1, .26, 3.34), (1.05, .56, .89), 'blue', rot=(0, -28, 0)); crumbs(G, 19, 27, 2.6, 4.4, 26, 5); pencil(G, (28.2, .15, 3.4), (1, 0, .09), 5.9, mat='red'); crumbs(G, 8, 24, -3., -1.8, 12, 2); return G
def strips():
    mats(); strip(piece_a().done('strip_a', smooth=42), 'a'); strip(piece_b().done('strip_b', smooth=42), 'b')
    for x in (-20, 20, 60, 100): arealight((x + 14, 11, -17), (x, 0, -3), 6000, COOL, 9, 6)
    merge('strip')
# ---------------------------------------------------------------- kit
def bulb(G, p, s=1.): G.cyl(Vector(p), Vector(p) - Vector((0, .13 * s, 0)), .055 * s, 'black', 10); G.lathe(Vector(p) - Vector((0, .42 * s, 0)), [(0, 0), (.07 * s, .02 * s), (.125 * s, .09 * s), (.13 * s, .15 * s), (.09 * s, .24 * s), (.05 * s, .30 * s)], 'glow_bulb', 12)
def kits():
    mats(); G = Geo(); w, d = 5., 2.4; n = 5
    for i in range(n): z = -d / 2 + d * (i + .5) / n; G.box((0, .72, z), (w, .16, d / n - .02), 'plank', bevel=.025, along=0)
    for x in (-w / 2 + .05, w / 2 - .05): G.box((x, .72, 0), (.10, .22, d + .06), 'red', bevel=.03)
    for z in (-.8, .8): G.box((0, .57, z), (w - .5, .16, .14), 'plank', bevel=.02, along=0)
    for x in (-1.65, 1.65): G.box((x, .50, 0), (.24, .22, d - .1), 'plank', bevel=.02); G.cyl((x, .42, -d / 2 - .05), (x, .42, d / 2 + .05), .05, 'steel', 10)
    [G.cyl((x, .80, z), (x, .812, z), .035, 'steel', 8) for x in (-1.65, 1.65) for z in np.linspace(-.96, .96, 5)]; zb = -d / 2 + .10
    for x in (-w / 2 + .14, w / 2 - .14): G.cyl((x, .78, zb), (x, 3.55, zb), .045, 'white', 10); G.lathe((x, 3.52, zb), [(.03, 0), (.085, .06), (.085, .12), (0, .19)], 'red', 14)
    S = lambda t: Vector((-w / 2 + .14 + (w - .28) * t, 3.45 - .62 * 4 * t * (1 - t), zb)); G.tube([S(t / 20) for t in range(21)], .014, 'string', 5); C = ('red', 'cream', 'blue', 'yel', 'green')
    for i in range(9):
        t0, t1 = (i + .12) / 9, (i + .88) / 9; a, b = S(t0), S(t1); c = (a + b) / 2 - Vector((0, .52, -.05)); G.poly([a, c, b], C[i % 5], n=(0, 0, 1)); G.poly([a - Vector((0, 0, .008)), c - Vector((0, 0, .008)), b - Vector((0, 0, .008))], C[i % 5], n=(0, 0, -1))
    o = kit('wagon', G.done('wagon', smooth=40), top=.80)
    for i, (x, z) in enumerate(((-1.65, d / 2 + .13), (1.65, d / 2 + .13), (-1.65, -d / 2 - .13), (1.65, -d / 2 - .13))):
        W = Geo(); q = 1 if z > 0 else -1; W.lathe((x, .42, z), [(.36, -.11), (.41, -.09), (.42, -.05), (.42, .05), (.41, .09), (.36, .11), (.33, .07), (.12, .06), (.11, .12), (0, .13)], 'red', 32, rot=(90 * q, 0, 0)); W.lathe((x, .42, z), [(0, -.10), (.35, -.11)], 'red', 24, rot=(90 * q, 0, 0)); W.lathe((x, .42, z), [(.424, -.055), (.43, -.03), (.43, .03), (.424, .055)], 'rubberblk', 32, rot=(90 * q, 0, 0)); [W.lathe((x + .22 * math.cos(a), .42 + .22 * math.sin(a), z + q * .072), [(.055, 0), (0, .004)], 'cream', 10, rot=(90 * q, 0, 0)) for a in np.linspace(0, 2 * math.pi, 6)[:-1]]; W.lathe((x, .42, z + q * .13), [(.05, 0), (.04, .03), (0, .04)], 'steel', 10, rot=(90 * q, 0, 0)); child(W.done(f'w{i}', smooth=40), f'w{i}', o, (x, .42, z))
    G = Geo(); w, h = 3.4, 2.2; M = Matrix.Translation((0, .03, .30)) @ Matrix.Rotation(math.radians(-11), 4, 'X'); O = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]; I = [(-w / 2 + .2, .2), (w / 2 - .2, .2), (w / 2 - .2, h - .2), (-w / 2 + .2, h - .2)]; [G.slab([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], -.05, .11, 'plank', bevel=.035, M=M) for x0, y0, x1, y1 in ((-w / 2, 0, w / 2, .24), (-w / 2, h - .24, w / 2, h), (-w / 2, .24, -w / 2 + .24, h - .24), (w / 2 - .24, .24, w / 2, h - .24))]; G.poly([M @ Vector((a, b, 0)) for a, b in I], 'white'); a, b, c, e = -(w - .62) / 2, (w - .62) / 2, .31, h - .31; G.poly([M @ Vector(p) for p in ((a, c, .004), (b, c, .004), (b, e, .004), (a, e, .004))], 'print_photo', [(0, 0), (1, 0), (1, 1), (0, 1)]) if surf('print_photo', col=(.62, .58, .52), rough=.35) or 1 else 0; G.slab(O, -.07, -.05, 'black', back=True, M=M); G.slab([(-.35, 0), (.35, 0), (.18, 1.5), (-.18, 1.5)], -.03, .03, 'black', back=True, M=Matrix.Translation((0, .02, -.72)) @ Matrix.Rotation(math.radians(24), 4, 'X')); kit('frame', G.done('frame', smooth=40), top=round(.02 + h * math.cos(math.radians(11)), 2))
    G = Geo(); S = lambda t: Vector((-2.5 + 5 * t, -.75 * 4 * t * (1 - t), 0)); G.tube([S(t / 28) for t in range(29)], .028, 'black', 6); [bulb(G, S((i + .5) / 8) - Vector((0, .01, 0)), 1.15) for i in range(8)]; [G.lathe(S(t), [(.05, -.05), (.05, .05)], 'steel', 10) for t in (0, 1)]; kit('bulbs', G.done('bulbs', smooth=50), hang=3.2, points=dict(left=[-2.5, 0, 0], right=[2.5, 0, 0]), lamps=[((0, -1.1, .3), 26, WARM, .6)])
    G = Geo(); pencil(G, (-3., .29, 0), (1, 0, 0), 6., .27); kit('pencil', G.done('pencil', smooth=30), top=.56)
    G = Geo(); G.rbox((0, .34, 0), (2.1, .68, 1.05), 'white', .12, 3); G.box((-.32, .34, 0), (1.35, .72, 1.09), 'blue', bevel=.01); [G.box((x, .34, 0), (.12, .724, 1.094), 'cream') for x in (-.86, .22)]; kit('eraser', G.done('eraser', smooth=45), top=.72)
    G = Geo(); clip(G, 0, 0, 0, 1.5, 'steel', y=.055); kit('clip', G.done('clip', smooth=60)); merge('kit')
def dress(): return [('wagon', (4.2, 0, 0), 0), ('frame', (11., 0, -.3), 0), ('eraser', (44., 0, 0), 0), ('pencil', (52., 0, 0), 0), ('bulbs', (30., 4.6, -.6), 0), ('clip', (33, 0, 0), 0)]
def mids(): return []
