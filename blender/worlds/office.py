"""office, 2 a.m.: one room, x -7 … 7, back wall z -3.4, cut open in front.  Moon through the window on the right, one warm lamp on the desk."""
from bx import *
LIGHT = dict(gain=1.7, hdri='kloppenheim_07_puresky', res='4k', rot=40, sky=.30, sky_col=(.62, .82, 1.35), clamp=6., key=(.40, .62, -.70), k=2.7, col=(.42, .62, 1.), angle=.9, back=(.30, 1.), back_col=(.42, .66, 1.25), patch=(.12, .09, .07), mid_range=.8, env=(.5, 1.7, 1.6))
WARM = (1, .58, .26); Zw = -3.4; H = 4.6
def mats():
    surf('wall', 'grey_plaster_02', 3., tint=(.62, .60, .58), px=(1024, 512, 0)); surf('floorwood', 'wood_floor_worn', 3., tint=(.80, .66, .56), mr=True, px=(1024, 512, 512)); surf('oak', 'dark_wood', 1.6, tint=(1.35, 1.2, 1.05), rough=.42, px=(1024, 512, 0)); surf('deskwood', 'walnut_veneer', 1.8, tint=(1.35, .95, .70), rough=.36, px=(1024, 256, 0)); surf('rug', 'rug', 1., rough=.95, px=(1024, 512, 0)); surf('brickout', 'red_brick_03', 2.2, tint=(1.15, .95, .95), px=(512, 256, 0)); surf('cardboard', 'cardboard', 1.2, rough=.85, nor=0, px=(512, 0, 0)) if find('cardboard', 'diff') else surf('cardboard', col=(.36, .22, .12), rough=.9)
    for n, c, r, m in (('steelblk', (.022, .023, .026), .38, .2), ('greymetal', (.36, .35, .32), .42, 0), ('chrome', (.72, .72, .70), .22, .95), ('brass', (.70, .46, .17), .30, .9), ('white', (.72, .70, .66), .45, 0), ('paper', (.80, .77, .70), .9, 0), ('ceramic', (.10, .17, .26), .16, 0), ('black', (.010, .010, .012), .6, 0), ('dark', (.004, .0045, .007), .9, 0), ('fringe', (.55, .47, .34), .9, 0), ('b1', (.30, .035, .03), .6, 0), ('b2', (.035, .07, .16), .6, 0), ('b3', (.05, .13, .085), .6, 0), ('b4', (.52, .33, .10), .6, 0), ('b5', (.60, .54, .42), .7, 0), ('b6', (.09, .05, .035), .55, 0), ('pred', (.50, .03, .02), .4, 0), ('pyel', (.72, .42, .03), .4, 0), ('pblu', (.03, .12, .35), .4, 0), ('soil', (.03, .02, .014), 1., 0), ('terracotta', (.36, .13, .065), .7, 0)): surf(n, col=c, rough=r, metal=m)
    for n, c in (('leaf_a', (.045, .15, .028)), ('leaf_b', (.075, .20, .045)), ('leaf_c', (.028, .095, .022))): m = surf(n, col=c, rough=.32)
    surf('glow_bulb', col=(1, .74, .42), emit=9); surf('glow_hall', col=(1, .60, .28), emit=2.4); surf('screen', col=(.60, .74, 1.), emit=1.); surf('glow_led', col=(.2, 1, .4), emit=2)
# ---------------------------------------------------------------- small things
def books(G, x0, x1, y, z, seed, lean=True):
    r = random.Random(seed); x = x0
    while x < x1 - .05:
        t, h, d = r.uniform(.045, .12), r.uniform(.40, .62), r.uniform(.30, .38); m = r.choice(('b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'b6', 'b2')); a = 0
        if lean and x > x1 - .3: a = r.uniform(5, 12)
        c = (x + t / 2 + math.sin(math.radians(a)) * h / 2, y + h / 2, z - (.38 - d) / 2); G.box(c, (t, h, d), m, rot=(0, 0, a), bevel=.008); 
        if r.random() < .6: [G.box((c[0], y + h * k, c[2] + d / 2 + .001), (t * .86, .018, .004), 'brass' if m != 'b5' else 'b1', rot=(0, 0, a), skip=((0, 0, -1),)) for k in ((.78, .84) if r.random() < .5 else (.2, .74))]
        x += t + .006 + (h * math.sin(math.radians(a)) if a else 0)
def bookpile(G, x, y, z, n, seed, w=.6):
    r = random.Random(seed)
    for i in range(n): t = r.uniform(.05, .11); a = r.uniform(-14, 14); b, d = w * r.uniform(.8, 1.), w * .72 * r.uniform(.85, 1); m = r.choice(('b1', 'b2', 'b3', 'b4', 'b5', 'b6')); G.box((x, y + t / 2, z), (b, t, d), m, rot=(0, a, 0), bevel=.008); G.box((x + .004, y + t / 2, z + .006), (b - .01, t * .72, d + .001), 'paper', rot=(0, a, 0)); y += t
    return y
def carton(G, x, y, z, w, h, d, ry=0, label=True):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Y'); P = lambda a, b, c: M @ Vector((a, b, c)); G.box(P(0, h / 2, 0), (w, h, d), 'cardboard', rot=(0, ry, 0), bevel=.01); G.box(P(0, h - .05, 0), (w + .03, .13, d + .03), 'cardboard', rot=(0, ry, 0), bevel=.01)
    if label: G.box(P(0, h * .48, d / 2 + .003), (w * .36, h * .2, .008), 'greymetal', rot=(0, ry, 0)); G.box(P(0, h * .48, d / 2 + .008), (w * .31, h * .14, .004), 'paper', rot=(0, ry, 0))
def leaf(G, p, d, up, L, W, mat):
    """one leaf: a folded, drooping blade"""
    p, d, up = Vector(p), Vector(d).normalized(), Vector(up); s = d.cross(up).normalized(); up = s.cross(d).normalized(); q = [(0, 0), (.22, .42), (.5, .5), (.78, .30), (1., 0)]; mid = [p + d * L * t - up * L * .32 * t * t for t, _ in q]; A = [m + s * W * w + up * W * w * .35 for m, (t, w) in zip(mid, q)]; B = [m - s * W * w + up * W * w * .35 for m, (t, w) in zip(mid, q)]
    for i in range(4):
        for S, f in ((A, 0), (B, 1)):
            f4 = [mid[i], S[i], S[i + 1], mid[i + 1]] if 0 < i < 3 else [mid[i], S[i + 1], mid[i + 1]] if i == 0 else [mid[i], S[i], mid[i + 1]]; G.poly(f4[::-1] if f else f4, mat)
def pothos(G, x, y, z, n, seed, r0=.35, fall=1.3, wide=1.):
    """a bush of heart leaves with trailing vines"""
    r = random.Random(seed)
    for _ in range(n * 7): a = r.uniform(0, 2 * math.pi); q = r.uniform(.05, r0); p = (x + q * math.cos(a) * wide, y + r.uniform(.05, .42), z + q * math.sin(a) * .8); leaf(G, p, (math.cos(a), r.uniform(-.2, .7), math.sin(a) + .35), (0, 1, 0), r.uniform(.17, .30), r.uniform(.13, .2), r.choice(('leaf_a', 'leaf_a', 'leaf_b', 'leaf_c')))
    for i in range(n):
        a = r.uniform(-1, 1); X, Z = x + a * r0 * 1.2 * wide, z + r.uniform(.12, .3); L = fall * r.uniform(.35, 1.); m = max(2, int(L / .11)); P = [(x + a * r0 * .5, y + .12, z)]; 
        for k in range(m + 1): t = k / m; P.append((X + .10 * math.sin(k * .8 + i) + a * .18 * t, y + .10 - L * t, Z + .05 * math.sin(k * .55 + i * 2)))
        G.tube(P, .008, 'leaf_c', 3, cap=False)
        for k in range(1, len(P)): s = 1 if k % 2 else -1; leaf(G, P[k], (s * r.uniform(.6, 1), r.uniform(-.5, .1), r.uniform(.3, .9)), (0, 1, 0), r.uniform(.15, .26), r.uniform(.12, .18), r.choice(('leaf_a', 'leaf_a', 'leaf_b', 'leaf_c')))
def bigplant(G, x, z, seed=3):
    """broad leaves on long stalks in a basket"""
    r = random.Random(seed); scan(G, 'wicker_basket_01', None, 1500, (x, 0, z), 20, h=1.05); G.lathe((x, .82, z), [(.46, 0), (0, .04)], 'soil', 14)
    for i in range(15):
        a = 2 * math.pi * i / 15 * 2.6; e = r.uniform(.35, .95); h = r.uniform(.8, 1.9) * (1.15 - e * .4); q = Vector((x + math.cos(a) * e, .85 + h, z + math.sin(a) * e * .8)); b = Vector((x + math.cos(a) * .12, .82, z + math.sin(a) * .12)); m = b.lerp(q, .55) + Vector((-math.cos(a) * .10, .22, 0)); G.tube([b, m, q], .017, 'leaf_b', 4, cap=False); L = r.uniform(.55, .85); d = Vector((math.cos(a), r.uniform(.1, .5), math.sin(a) + .25)).normalized(); s = d.cross(Vector((0, 1, 0))).normalized(); u = s.cross(d); mt = ('leaf_a', 'leaf_b', 'leaf_a', 'leaf_c')[i % 4]; n = 7; W = L * .30; prof = [math.sin(math.pi * (t / n) ** .8) ** .8 for t in range(n + 1)]; mid = [q + d * L * t / n - Vector((0, 1, 0)) * L * .5 * (t / n) ** 2 for t in range(n + 1)]
        for k in range(n):
            for sg in (-1, 1): f4 = [mid[k], mid[k] + s * sg * W * prof[k] + u * W * .3 * prof[k], mid[k + 1] + s * sg * W * prof[k + 1] + u * W * .3 * prof[k + 1], mid[k + 1]]; G.poly(f4 if sg > 0 else f4[::-1], mt)
def mug(G, x, y, z, s=1., mat='ceramic'):
    G.lathe((x, y, z), [(.105 * s, 0), (.125 * s, .02 * s), (.13 * s, .28 * s), (.137 * s, .30 * s), (.118 * s, .295 * s), (.112 * s, .10 * s)], mat, 24); G.lathe((x, y + .22 * s, z), [(.116 * s, 0), (0, .002)], 'b6', 20); G.tube([(x + s * (.125 + .10 * math.sin(math.pi * t / 8)), y + s * (.24 - .19 * t / 8), z) for t in range(9)], .02 * s, mat, 7)
def pencilcup(G, x, y, z, s=1., seed=1):
    r = random.Random(seed); G.lathe((x, y, z), [(.10 * s, 0), (.12 * s, .01), (.125 * s, .30 * s), (.115 * s, .30 * s), (.11 * s, .03 * s), (0, .03 * s)], 'steelblk', 20)
    for i in range(8): a = r.uniform(0, 6.3); b = Vector((x + .05 * math.cos(a) * s, y + .04 * s, z + .05 * math.sin(a) * s)); d = Vector((.16 * math.cos(a), 1, .12 * math.sin(a))).normalized(); L = r.uniform(.40, .56) * s; m = r.choice(('pyel', 'pred', 'pblu', 'pyel', 'b3')); t = b + d * L; G.cyl(b, t, .016 * s, m, 6, cap=False); G.cyl(t, t + d * .05 * s, .016 * s, 'fringe', 6, r2=.004, cap=False)
def laptop(G, x, y, z, s=1., ry=-14, tilt=22):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Scale(s, 4); w, d = .56, .40; G.slab(rrect(w, d, .02, 3), 0, .022, 'greymetal', bevel=.005, back=True, M=M @ FLAT)
    for i in range(5):
        for j in range(12): c = M @ Vector((-.225 + j * .041, .025, -.13 + i * .038)); G.box(c, (.034 * s, .006 * s, .031 * s), 'black', rot=(0, ry, 0), skip=((0, -1, 0),))
    G.box(M @ Vector((0, .0235, .12)), (.17 * s, .003 * s, .10 * s), 'steelblk', rot=(0, ry, 0)); Q = M @ Matrix.Translation((0, .022, -d / 2 + .005)) @ Matrix.Rotation(math.radians(-tilt), 4, 'X'); G.slab(rrect(w, .37, .02, 3, (0, .185)), -.014, 0, 'greymetal', bevel=.004, back=True, M=Q); G.slab(rrect(w - .01, .36, .018, 3, (0, .185)), 0, .001, 'black', M=Q); a, b, c, e = -.262, .262, .02, .352; G.poly([Q @ Vector(p) for p in ((a, c, .003), (b, c, .003), (b, e, .003), (a, e, .003))], 'screen', [(0, 0), (1, 0), (1, 1), (0, 1)]); return Q @ Vector((0, .19, .12)), Q @ Vector((0, .19, 1.))
def drawers(G, x, z, w=.95, h=1.02, d=.95):
    y = .14; G.box((x, y + h / 2, z), (w, h, d), 'greymetal', bevel=.018); f = z + d / 2; [G.lathe((x + sx * (w / 2 - .12), .07, z + sz * (d / 2 - .12)), [(.07, -.03), (.07, .03)], 'black', 12, rot=(90, 0, 0)) or G.cyl((x + sx * (w / 2 - .12), .07, z + sz * (d / 2 - .12) - .03), (x + sx * (w / 2 - .12), .07, z + sz * (d / 2 - .12) + .03), .07, 'black', 12) for sx in (-1, 1) for sz in (-1, 1)]
    for a, b in ((.02, .36), (.38, .70), (.72, .98)): G.box((x, y + h * (a + b) / 2, f + .012), (w - .05, h * (b - a) - .02, .03), 'greymetal', bevel=.012); q = y + h * b - .11; G.box((x, q, f + .055), (.34, .022, .025), 'chrome', bevel=.006); [G.box((x + s * .15, q, f + .035), (.02, .02, .045), 'chrome') for s in (-1, 1)]
def frame(G, x0, x1, y0, y1, z, t, w, mat, sill=False):
    """casing round an opening, on a wall front at z"""
    for a in (x0 - w / 2, x1 + w / 2): G.box((a, (y0 + y1 + w) / 2, z), (w, y1 - y0 + w, t), mat, bevel=.015, along=1)
    G.box(((x0 + x1) / 2, y1 + w / 2, z + .005), (x1 - x0 + 2 * w + .05, w, t), mat, bevel=.015, along=0)
    if sill: G.box(((x0 + x1) / 2, y0 - .04, z + .10), (x1 - x0 + 2 * w + .14, .09, t + .26), mat, bevel=.02, along=0)
DOOR, WIN = (-5.55, -3.65, 0., 3.4), (3.4, 5.4, 1.2, 3.6)
def room():
    G = Geo(); r = random.Random(2); f = [(-7, 0), (7, 0), (7, H), (-7, H)]; dh = [(DOOR[0], 0.001), (DOOR[0], DOOR[3]), (DOOR[1], DOOR[3]), (DOOR[1], 0.001)]; wh = [(WIN[0], WIN[2]), (WIN[0], WIN[3]), (WIN[1], WIN[3]), (WIN[1], WIN[2])]
    G.slab(f, Zw - .01, Zw, 'wall', holes=[dh, wh]); T = .42
    for (a, b), (c, d) in zip(wh, wh[1:] + wh[:1]): G.poly([(a, b, Zw), (c, d, Zw), (c, d, Zw - T), (a, b, Zw - T)], 'wall', n=(4.4 - (a + c) / 2, 2.4 - (b + d) / 2, 0))
    for (a, b), (c, d) in zip(dh, dh[1:]): G.poly([(a, b, Zw), (c, d, Zw), (c, d, Zw - .3), (a, b, Zw - .3)], 'oak', n=(-4.6 - (a + c) / 2, 1.5 - (b + d) / 2, 0))
    G.ground(-7, 7, Zw - .02, 4., 'floorwood', 0, 20, 10); [G.poly([(s * 7, 0, Zw), (s * 7, 0, 4), (s * 7, H, 4), (s * 7, H, Zw)], 'wall', n=(-s, 0, 0)) for s in (-1, 1)]; G.poly([(-7, H, Zw), (7, H, Zw), (7, H, 4), (-7, H, 4)], 'wall', n=(0, -1, 0))
    for a, b in ((-7, DOOR[0] - .2), (DOOR[1] + .2, 7)): G.box(((a + b) / 2, .13, Zw + .025), (b - a, .26, .05), 'oak', bevel=.012, along=0); G.box(((a + b) / 2, H - .07, Zw + .05), (b - a if a > -7 else 14, .14, .1), 'white', along=0) if a > -7 else None
    G.box((-5., H - .07, Zw + .05), (4.2, .14, .1), 'white', along=0); frame(G, DOOR[0], DOOR[1], 0, DOOR[3], Zw + .04, .10, .2, 'oak'); frame(G, WIN[0], WIN[1], WIN[2], WIN[3], Zw + .04, .08, .13, 'steelblk', True)
    # the wooden window frame itself, a fixed bar in the middle is not there: both wings are open
    for a, b, w, h in ((WIN[0] + .04, 2.4, .08, 2.4), (WIN[1] - .04, 2.4, .08, 2.4), (4.4, WIN[2] + .04, 2., .08), (4.4, WIN[3] - .04, 2., .08)): G.box((a, b, Zw - .12), (w, h, .12), 'steelblk')
    # the dark hall behind the door
    x0, x1, z0, z1 = -6.1, -3.1, -7.6, Zw - .3; G.ground(x0, x1, z0, z1 + .32, 'floorwood', .0, 4, 4); G.poly([(x0, 0, z1), (x0, 0, z0), (x0, 3.7, z0), (x0, 3.7, z1)], 'wall', n=(1, 0, 0)); G.poly([(x1, 0, z1), (x1, 0, z0), (x1, 3.7, z0), (x1, 3.7, z1)], 'wall', n=(-1, 0, 0)); G.poly([(x0, 0, z0), (x1, 0, z0), (x1, 3.7, z0), (x0, 3.7, z0)], 'wall', n=(0, 0, 1)); G.poly([(x0, 3.7, z0), (x1, 3.7, z0), (x1, 3.7, z1), (x0, 3.7, z1)], 'wall', n=(0, -1, 0)); G.poly([(x0, 0, z1), (x1, 0, z1), (x1, 3.7, z1), (x0, 3.7, z1)], 'wall', n=(0, 0, -1)) if 0 else None
    G.cyl((-4.75, 3.7, -5.6), (-4.75, 3.25, -5.6), .012, 'black', 4); G.lathe((-4.75, 2.98, -5.6), [(.30, 0), (.29, .03), (.10, .20), (.05, .28), (0, .29)], 'steelblk', 18); G.lathe((-4.75, 2.99, -5.6), [(0, -.02), (.1, .02), (.27, .015)][::1], 'glow_hall', 16); lamp((-4.75, 2.9, -5.6), 26, WARM, .08); G.box((-3.6, .9, -7.4), (.9, 1.8, .4), 'oak', bevel=.02); G.box((-5.6, .35, -7.2), (.7, .7, .5), 'cardboard', bevel=.01)
    # skirting radiator under the window, a socket, a switch
    for i in range(13): G.box((3.65 + i * .125, .62, Zw + .16), (.085, .80, .16), 'white', bevel=.02)
    G.cyl((3.5, .30, Zw + .16), (5.3, .30, Zw + .16), .03, 'white', 6); G.cyl((3.45, 0, Zw + .16), (3.45, .45, Zw + .16), .03, 'white', 6); G.box((-3.1, 1.75, Zw + .01), (.16, .24, .02), 'white', bevel=.006); G.box((-3.1, 1.75, Zw + .022), (.05, .09, .02), 'paper', rot=(8, 0, 0))
    G.cyl((2.75, 0, Zw + .05), (2.75, H, Zw + .05), .035, 'white', 8, cap=False); [G.box((2.75, y, Zw + .03), (.12, .04, .06), 'white') for y in (.9, 2.6, 4.1)]
    # ---- desk
    dx0, dx1, dz, top = -2.15, .95, -2.72, 1.14; cx = (dx0 + dx1) / 2; G.box((cx, top - .045, dz), (dx1 - dx0, .09, 1.18), 'deskwood', bevel=.014, along=0)
    for x in (dx0 + .1, dx1 - .1): [G.box((x, (top - .09) / 2, dz + s * .5), (.08, top - .09, .08), 'steelblk') for s in (-1, 1)]; G.box((x, .04, dz), (.08, .08, 1.), 'steelblk'); G.box((x, top - .13, dz), (.08, .08, 1.), 'steelblk')
    G.box((cx, top - .13, dz - .5), (dx1 - dx0 - .2, .08, .05), 'steelblk'); drawers(G, -1.35, -2.72, .92, .86, .92); bookpile(G, -1.4, 1.0, -2.62, 1, 4, .7) if 0 else None
    T = Geo(); scan(T, 'desk_lamp_arm_01', None, 4200, (0, 0, 0), 0, 1.55, px=(512, 256, 0), swap={'ph_desk_lamp_arm_01_light': 'glow_bulb'}); L = [Vector(three(T.v[i])) for f_, m in zip(T.f, T.m) if m == 'glow_bulb' for i in f_]; c = sum(L, Vector()) / max(1, len(L)); ry = 90 if abs(c.z) > abs(c.x) else 0; ry = ry if (c.z > 0 or not ry) else -90; ry = 180 if not ry and c.x < 0 else ry
    ry -= 18; R = Matrix.Rotation(math.radians(ry), 3, 'Y'); P0 = Vector((-1.52, top, -2.95)); scan(G, 'desk_lamp_arm_01', None, 4200, P0, ry, 1.55, px=(512, 256, 0), swap={'ph_desk_lamp_arm_01_light': 'glow_bulb'}); b = P0 + R @ c; print('LAMP', c, b, ry); lamp(b + Vector((.03, -.07, .03)), 70, WARM, .05); lamp((-.3, 2.15, -1.9), 15, WARM, .5)
    a, q = laptop(G, .16, top, -2.75, 1.5, -10, 20); arealight(a, q, 5, (.62, .76, 1.), .75, .5, spread=150); mug(G, -.52, top, -2.42, 1.05); pencilcup(G, -.88, top, -2.75, 1.1); [G.box((-1.05 + i * .02, top + .006 + i * .008, -2.36 + i * .01), (.46, .008, .34), 'paper', rot=(0, 12 - 9 * i, 0)) for i in range(4)]; G.box((-1.0, top + .042, -2.36), (.012, .012, .3), 'pblu', rot=(0, 50, 0)); bookpile(G, .72, top, -2.95, 3, 8, .42); scan(G, 'vintage_stapler', None, 400, (-.42, top, -2.98), 25, 1.5)
    # ---- shelves
    for y, x0, x1 in ((2.62, -1.75, 1.35), (3.52, -2.1, 1.8)):
        G.box(((x0 + x1) / 2, y, Zw + .27), (x1 - x0, .07, .52), 'deskwood', bevel=.012, along=0); [G.box((x, y - .055, Zw + .25), (.05, .04, .46), 'steelblk') or G.box((x, y - .17, Zw + .03), (.05, .26, .04), 'steelblk') for x in (x0 + .35, x1 - .35)]
    y = 2.655; books(G, -1.62, -.62, y, Zw + .26, 5); carton(G, -.18, y, Zw + .28, .66, .40, .42); carton(G, -.18, y + .43, Zw + .28, .5, .22, .36, 3) if 0 else None; books(G, .26, .74, y, Zw + .26, 12); bookpile(G, 1.02, y, Zw + .27, 3, 3, .5)
    y = 3.555; carton(G, -.35, y, Zw + .28, .72, .52, .44, 0); books(G, .12, .62, y, Zw + .26, 21); scan(G, 'cassette_player', None, 500, (-1.05, y + .0, Zw + .3), 90, 1.6) if 0 else None
    G.lathe((-1.3, y, Zw + .27), [(.20, 0), (.26, .38), (.28, .38), (.28, .44), (.24, .44), (.23, .36), (0, .36)], 'terracotta', 20); pothos(G, -1.3, y + .36, Zw + .28, 9, 4, .42, 1.35, 1.25); G.lathe((1.25, y, Zw + .27), [(.17, 0), (.21, .34), (.18, .34), (.17, .28), (0, .28)], 'white', 20); pothos(G, 1.25, y + .26, Zw + .28, 5, 9, .30, .85)
    # ---- right hand side, wall things, rug
    bigplant(G, 6.05, -2.25); carton(G, 3.05, 0, -2.75, .85, .72, .7, 6); carton(G, 3.95, 0, -2.45, .72, .46, .6, -9); y = bookpile(G, 3.95, .46, -2.45, 3, 6, .6); scan(G, 'wall_clock', lambda n: n == 'wall_clock', 700, (-2.75, 3.15, Zw + .05), 0, 2.2, px=(512, 0, 0)) ; [G.box((-2.75 + math.sin(math.radians(a)) * l / 2, 3.15 + .352 + math.cos(math.radians(a)) * l / 2, Zw + .125), (w, l, .006), 'black', rot=(0, 0, -a)) for a, l, w in ((60, .16, .022), (4, .24, .014))]
    G.box((-6.35, 1.9, Zw + .06), (.08, 1.0, .06), 'oak') if 0 else None
    rx, rz, rw, rd = -1.7, 2.35, 5.6, 2.9; n = 12; hgt = lambda i, j: .022 + (.018 * math.sin(i * 1.9) * (1 if i in (0, n) else .25))
    for i in range(n): xa, xb = rx - rw / 2 + rw * i / n, rx - rw / 2 + rw * (i + 1) / n; G.poly([(xa, hgt(i, 0), rz + rd / 2), (xb, hgt(i + 1, 0), rz + rd / 2), (xb, hgt(i + 1, 1), rz - rd / 2), (xa, hgt(i, 1), rz - rd / 2)], 'rug', [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)])
    for s in (-1, 1): G.poly([(rx - rw / 2, .0, rz + s * rd / 2), (rx + rw / 2, .0, rz + s * rd / 2), (rx + rw / 2, .02, rz + s * rd / 2), (rx - rw / 2, .02, rz + s * rd / 2)], 'fringe', n=(0, 0, s))
    for s in (-1, 1):
        for i in range(46): z = rz - rd / 2 + rd * (i + .5) / 46; e = r.uniform(.12, .2); x = rx + s * rw / 2; dz = r.uniform(-.04, .04); G.poly([(x, .02, z - .018), (x, .02, z + .018), (x + s * e, .006, z + .012 + dz), (x + s * e, .006, z - .012 + dz)], 'fringe', n=(0, 1, 0))
    # ---- the cut: floor boards and joists, the house around it
    G.box((0, -.05, 4.02), (14.6, .1, .08), 'oak', along=0); G.box((0, -.32, 3.98), (14.6, .44, .06), 'brickout'); [G.box((x, -.3, 4.02), (.14, .36, .06), 'oak', along=1) for x in np.arange(-6.6, 6.7, .8)]; G.box((0, -3.6, 3.95), (40, 6.2, .1), 'brickout', skip=((0, 0, -1),)); G.box((0, H + 3.6, 4.05), (40, 6.8, .2), 'brickout', skip=((0, 0, -1),)); G.box((0, H + .1, 4.1), (14.9, .22, .34), 'greymetal', bevel=.02)
    for s in (-1, 1): G.box((s * 13.55, 2.2, 4.05), (13., 5.2, .2), 'brickout', skip=((0, 0, -1),)); G.box((s * 7.12, H / 2, 4.08), (.26, H + .2, .3), 'greymetal', bevel=.02)
    return G
OX = [0.]
def strips():
    mats(); o = room().done('strip_a', smooth=40); strip(o, 'a'); merge('strip'); META['points'].update(door=[DOOR[0], 0, Zw + .06], sash_l=[WIN[0] + .06, WIN[2] + .06, Zw - .04], sash_r=[WIN[1] - .06, WIN[2] + .06, Zw - .04], open=dict(door=-105, sash_l=-112, sash_r=112), chair=[2., 0, 0], lamp=[-1.2, 2.1, -2.8])
    arealight((0, 3.2, 9.), (0, 1.5, 0), 190, (.45, .62, 1.), 10, 3.); arealight((-1.6, 4.1, 1.7), (1.3, .5, .5), 175, WARM, 1.6, 1.2); lamp((-.8, 2.9, 2.9), 48, WARM, .6)      # a little night from the open side
# ---------------------------------------------------------------- kit
def kits():
    mats(); surf('leather', 'brown_leather', 1.3, tint=(1.05, .74, .60), rough=.40, px=(1024, 512, 0)); surf('glass_pane', col=(.55, .70, .85), rough=.05); b = MATS['glass_pane'].node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .12
    # the chair: five chrome feet on wheels, everything above turns
    G = Geo(); G.lathe((0, .30, 0), [(.16, 0), (.19, .05), (.17, .16), (.10, .20)], 'chrome', 24); G.cyl((0, .45, 0), (0, .72, 0), .075, 'steelblk', 16); G.cyl((0, .62, 0), (0, .80, 0), .05, 'chrome', 14)
    for i in range(5):
        a = 2 * math.pi * i / 5 + math.pi / 2 + .2; d = Vector((math.cos(a), 0, math.sin(a))); s = Vector((-d.z, 0, d.x)); A = d * .10 + Vector((0, .42, 0)); B = d * .98 + Vector((0, .27, 0)); up = Vector((0, 1, 0))
        q = [A + s * .085 + up * .06, A - s * .085 + up * .06, B - s * .05 + up * .035, B + s * .05 + up * .035]; w = [p - up * (.13 if k < 2 else .07) for k, p in enumerate(q)]; G.poly(q, 'chrome', n=(0, 1, 0)); G.poly(w, 'chrome', n=(0, -1, 0)); [G.poly([q[k], q[(k + 1) % 4], w[(k + 1) % 4], w[k]], 'chrome', n=(q[k] + q[(k + 1) % 4]) / 2 - (A + B) / 2) for k in range(4)]; G.cyl(B - up * .04, B - up * .12, .028, 'chrome', 8); t = Vector((math.cos(a + .7), 0, math.sin(a + .7))); c = B - up * .165 + Vector((-t.z, 0, t.x)) * .04
        for e in (-1, 1): G.cyl(c + t * .025 * e, c + t * .085 * e, .105, 'black', 16); G.cyl(c + t * .085 * e, c + t * .09 * e, .05, 'greymetal', 10)
        G.box(B - up * .10, (.10, .06, .12), 'black', rot=(0, -math.degrees(a), 0), bevel=.02)
    o = kit('chair', G.done('chair', smooth=45), top=1.05, hang=None, points=dict(seat=[0, 1.05, .05], back=[0, 1.9, -.62]), lamps=[((-3.2, 2.1, -1.6), 30, WARM, .1), ((-2.4, 2.7, 2.6), 175, WARM, .5), ((2.2, 2.4, 3.2), 40, (.5, .68, 1.), .6)])
    C = Geo(); C.box((0, .78, -.02), (.7, .07, .62), 'steelblk', bevel=.02); C.rbox((0, .92, .02), (1.62, .24, 1.46), 'leather', .11, 4, puff=.0); C.rbox((0, .985, .06), (1.46, .13, 1.32), 'leather', .06, 3, puff=.035)
    pipe = lambda L: C.tube(L, .018, 'leather', 6); sq = rrect(1.6, 1.44, .12, 6); pipe([(x, .975, -y + .02) for x, y in sq + sq[:1]])
    # back: an outline that is wide at the shoulders, 3 rolls, leaning
    M = Matrix.Translation((0, 1.0, -.66)) @ Matrix.Rotation(math.radians(-9), 4, 'X'); O = [(-.66, 0), (.66, 0), (.74, .25), (.80, .7), (.80, 1.15), (.72, 1.42), (.52, 1.55), (.2, 1.6), (-.2, 1.6), (-.52, 1.55), (-.72, 1.42), (-.80, 1.15), (-.80, .7), (-.74, .25)]; C.slab(O, -.12, .10, 'leather', bevel=.07, back=True, M=M)
    for y0, y1, w0, w1 in ((.06, .50, 1.24, 1.36), (.52, 1.02, 1.38, 1.44), (1.04, 1.50, 1.40, 1.08)):
        m, k = 14, 7; g = [[M @ Vector(((w0 + (w1 - w0) * j / k) * (i / m - .5), y0 + (y1 - y0) * j / k - (.05 * (2 * i / m - 1) ** 2 if y1 > 1.4 and j == k else 0), .095 + .115 * (math.sin(math.pi * min(1, max(0, i / m))) ** .32) * (math.sin(math.pi * j / k) ** .5 if 0 < j < k else 0))) for i in range(m + 1)] for j in range(k + 1)]
        for j in range(k):
            for i in range(m): C.poly([g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]], 'leather', [((p - M.translation).x / 1.3, (p - M.translation).y / 1.3) for p in (g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i])])
    for x in (-.35, .35):
        for y in (.51, 1.03): C.lathe(M @ Vector((x, y, .125)), [(.035, 0), (.03, .015), (0, .022)], 'leather', 10, rot=(81, 0, 0))
    C.box((0, 1.0, -.72), (.5, .62, .05), 'steelblk', rot=(-9, 0, 0), bevel=.02)
    for s in (-1, 1): C.tube([(s * .60, .80, .15), (s * .92, .82, .15), (s * .97, .95, .12), (s * .97, 1.32, .02)], .04, 'chrome', 8); C.tube([(s * .60, .80, -.25), (s * .92, .82, -.25), (s * .97, .95, -.22), (s * .97, 1.32, -.12)], .04, 'chrome', 8); C.rbox((s * .97, 1.40, -.02), (.24, .15, .98), 'leather', .07, 4)
    C.cyl((.5, .80, .4), (.98, .78, .46), .018, 'chrome', 6); C.lathe((.98, .78, .46), [(.04, -.04), (.045, .0), (.04, .04)], 'black', 8, rot=(0, 0, 90)); child(C.done('seat', smooth=50), 'seat', o, (0, .72, 0))
    # door leaf: hinge at the origin, the leaf goes to +x
    G = Geo(); w, h, t = 1.86, 3.36, .10; G.box((w / 2, h / 2 + .01, 0), (w, h, t), 'oak', bevel=.012, along=1)
    for s in (-1, 1):
        for y0, y1 in ((.32, 1.35), (1.62, 3.06)): z = s * (t / 2 + .004); [G.box((w / 2 + a, (y0 + y1) / 2, z), (.05, y1 - y0, .03), 'oak', bevel=.012, along=1) for a in (-.62, .62)]; [G.box((w / 2, y, z), (1.29, .05, .03), 'oak', bevel=.012, along=0) for y in (y0, y1)]; G.box((w / 2, (y0 + y1) / 2, z), (1.02, y1 - y0 - .22, .035), 'oak', bevel=.016, along=1)
        G.lathe((w - .13, 1.5, s * t / 2), [(.09, 0), (.09, .012), (.03, .02), (.03, .07), (.06, .09), (.085, .13), (.075, .17), (.03, .19), (0, .19)], 'brass', 20, rot=(90 * s, 0, 0))
    G.box((w + .001, 1.5, 0), (.006, .42, .07), 'brass'); G.box((w + .012, 1.5, 0), (.03, .09, .03), 'brass'); [G.cyl((0, y - .13, t / 2), (0, y + .13, t / 2), .028, 'brass', 8) for y in (.4, 1.7, 3.)]; kit('door', G.done('door', smooth=40), hang=0, points=dict(hinge=[0, 0, 0]), lamps=[((2.6, 2., 2.2), 14, WARM, .1)])
    for n, s in (('sash_l', 1), ('sash_r', -1)):
        G = Geo(); w, h = .93, 2.28; f = .085
        for a, b, c, d in ((f / 2, h / 2, f, h), (w - f / 2, h / 2, f, h), (w / 2, f / 2, w, f), (w / 2, h - f / 2, w, f)): G.box((s * a, b, 0), (c, d, .06), 'steelblk', bevel=.008)
        for y in (h / 3, 2 * h / 3): G.box((s * w / 2, y, 0), (w - f, .035, .045), 'steelblk')
        G.box((s * w / 2, h / 2, 0), (.035, h - f, .045), 'steelblk'); G.poly([(s * f, f, 0), (s * (w - f), f, 0), (s * (w - f), h - f, 0), (s * f, h - f, 0)], 'glass_pane', n=(0, 0, 1)); G.poly([(s * f, f, -.002), (s * (w - f), f, -.002), (s * (w - f), h - f, -.002), (s * f, h - f, -.002)], 'glass_pane', n=(0, 0, -1)); G.box((s * (w - .04), 1.1, .05), (.03, .22, .04), 'brass', bevel=.008); kit(n, G.done(n), hang=0, points=dict(hinge=[0, 0, 0]))
    merge('kit')
def dress(): return [('chair', (2., 0, 0), -12), ('door', (DOOR[0], 0, Zw + .06), -105), ('sash_l', (WIN[0] + .06, WIN[2] + .06, Zw - .04), -112), ('sash_r', (WIN[1] - .06, WIN[2] + .06, Zw - .04), 112)]
def back():
    """the moon in the window"""
    m = surf('moonmat', 'moon', 1., nor=0, alpha=True, emit=9.); eye = Vector((0, 3.2, 13.5)); d = Vector((4.52, 3.0, -3.4)) - Vector((2., 3.2, 13.5)); c = eye + d * 8; r = .24 * 8; G = Geo(); G.poly([c + Vector((a * r, b * r, 0)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'moonmat', [(0, 0), (1, 0), (1, 1), (0, 1)]); return G.done('moon')
def mids(): return [trees]
def trees():
    """tree tops in the moonlight under the window"""
    j = plants('jacaranda_tree', r'^jacaranda_tree_LOD1$')['jacaranda_tree_LOD1']; ms = [brighter(m, 1.6 if 'leaves' in m.name else 1.) for m in j.data.materials]
    _, hi = tight([heavy(j, (0, 0, -300), grp='x')])
    for x, y, k, ry in ((6.9, 2.0, .62, 20), (12.6, .6, .7, 140), (17.6, 1.6, .6, 260), (2.2, .2, .66, 80)): heavy(j, (x, y - hi[1] * k, -1.5 - x % 3), ry, k, mats=ms)
    arealight((4., 9., 8.), (9, 0, 0), 900, (.5, .7, 1.), 10., 6.)
    return dict(z=-12, w=20, y0=-6., h=9.5, ppm=80, haze=((.03, .05, .10), .25), tilt=0)
