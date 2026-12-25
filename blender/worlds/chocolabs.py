"""chocolabs: a narrow old Taipei lane in the rain, blue hour, neon.  House fronts at z -4.2, wet road from there to the camera.  Signs are blank (print_a1 … print_b6): the page writes on them."""
from bx import *
import office as OF
LIGHT = dict(hdri='kloofendal_overcast_puresky', res='4k', rot=60, sky=.24, sky_col=(.58, .80, 1.28), clamp=4., key=(-.38, .86, .50), k=.16, col=(.55, .74, 1.), angle=22., back=(.30, 1.), back_col=(.52, .74, 1.12), patch=(.06, .065, .075), mid_range=1.)
WARM, PINK, CYAN, AMBER, WHITE = (1, .60, .28), (1, .10, .40), (.08, .75, 1), (1, .45, .08), (.86, .95, 1)
F0 = -4.2; H0, H1 = 3.7, 3.4; OX = [0.]
_l, _a = lamp, arealight
def lamp(p, w, c=WARM, r=.06): return _l((p[0] + OX[0], p[1], p[2]), w, c, r)
def area(p, to, w, c, a, b, spread=160): return _a((p[0] + OX[0], p[1], p[2]), (to[0] + OX[0], to[1], to[2]), w, c, a, b, spread=spread)
def mats():
    roommats(1.15); surf('wetlane', 'wetlane', 10., mr=True, px=(1024, 512, 1024)); surf('walk', 'concrete_pavement', 2.5, tint=(.40, .42, .46), rough=.28, px=(512, 256, 0)); surf('tile_cream', 'tile_cream', 2.5, rough=.35, px=(1024, 512, 0)); surf('tile_green', 'tile_green', 2.5, rough=.32, px=(1024, 512, 0)); surf('tile_brown', 'tile_brown', 2.5, rough=.35, px=(1024, 512, 0)); surf('concrete', 'concrete_wall_006', 2.5, tint=(.62, .64, .68), px=(512, 0, 0)); surf('shutter', 'painted_metal_shutter', 1.6, tint=(.80, .84, .92), rough=.4, px=(512, 512, 0)); surf('corr', 'worn_corrugated_iron', 1.25, tint=(.36, .62, .60), rough=.38, px=(512, 512, 0)); surf('metal', 'scuffed', 1.4, tint=(.40, .43, .46), rough=.38, px=(512, 256, 0))
    surf('canvas_a', 'canvas_a', 1., rough=.6, nor=0, px=(512, 0, 0)); surf('canvas_b', 'canvas_b', 1., rough=.6, nor=0, px=(256, 0, 0)); surf('canvas_c', 'canvas_c', 1., rough=.6, nor=0, px=(256, 0, 0))
    for n, c, r, m in (('alu', (.42, .44, .46), .32, .6), ('steel', (.55, .57, .60), .25, .9), ('black', (.012, .012, .014), .5, 0), ('rubber', (.015, .015, .017), .6, 0), ('iron', (.09, .10, .10), .5, 0), ('white', (.62, .63, .62), .35, 0), ('red', (.46, .02, .018), .32, 0), ('dkred', (.20, .012, .012), .5, 0), ('blue', (.02, .10, .34), .35, 0), ('teal', (.02, .22, .22), .35, 0), ('yellow', (.75, .42, .02), .4, 0), ('orange', (.80, .20, .02), .4, 0), ('cream', (.55, .48, .34), .45, 0), ('soil', (.03, .02, .014), 1., 0), ('terracotta', (.34, .12, .06), .65, 0), ('cloth1', (.10, .16, .30), .8, 0), ('cloth2', (.55, .50, .46), .8, 0), ('cloth3', (.42, .10, .12), .8, 0), ('greymetal', (.24, .25, .26), .4, .2), ('brass', (.70, .46, .16), .3, .9), ('choc', (.10, .032, .012), .3, 0), ('paperw', (.70, .68, .62), .8, 0)): surf(n, col=c, rough=r, metal=m)
    for n, c in (('leaf_a', (.04, .13, .03)), ('leaf_b', (.065, .17, .045)), ('leaf_c', (.025, .085, .022))): surf(n, col=c, rough=.22)
    for n, c, e in (('glow_pink', PINK, 5), ('glow_cyan', CYAN, 4), ('glow_amber', AMBER, 4), ('glow_warm', (1, .74, .42), 5), ('glow_white', WHITE, 4), ('glow_red', (1, .05, .03), 4)): surf(n, col=c, emit=e)
    surf('glow_lantern', col=(1., .11, .03), emit=1.7)
GLOW = ('glow_pink', 'glow_cyan', 'glow_amber', 'glow_warm', 'glow_white', 'glow_red')
def printm(n): return surf(n, col=(.86, .84, .78), rough=.5)
SIGNS = {}
# ---------------------------------------------------------------- what hangs on a Taipei house
def quad(G, x0, x1, y0, y1, z, m, uv=None): G.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], m, uv)
def upwindow(G, x, y, z, w, h, r, lit=.45, cage=False, awn=False, plants_=False):
    """aluminium sliding window on the wall; cage = the iron window grille that sticks out"""
    quad(G, x - w / 2, x + w / 2, y, y + h, z + .015, 'win_dark') if r.random() > lit else room(G, x - w / 2, x + w / 2, y, y + h, z + .015, r.choice((0, 1, 3, 4, 5, 7, 8, 9, 10, 14, 15, 13)))
    for a in (x - w / 2, x + w / 2): G.box((a, y + h / 2, z + .06), (.07, h + .07, .14), 'alu', skip=((0, 0, -1),))
    for b in (y, y + h): G.box((x, b, z + .06), (w + .07, .07, .14), 'alu', skip=((0, 0, -1),))
    G.box((x, y + h / 2, z + .05), (.08, h, .06), 'alu', skip=((0, 0, -1),)); G.box((x, y + h * .72, z + .045), (w, .04, .05), 'alu', skip=((0, 0, -1),)); G.box((x, y - .09, z + .10), (w + .3, .08, .26), 'concrete', skip=((0, 0, -1),))
    if cage:
        d = .55; X0, X1, Y0, Y1 = x - w / 2 - .12, x + w / 2 + .12, y - .16, y + h + .10; n = max(6, round(w / .2)); zf = z + d
        for i in range(n + 1): a = X0 + (X1 - X0) * i / n; G.cyl((a, Y0, zf), (a, Y1, zf), .014, 'white', 3, cap=False)
        for k in (0, .3, .62, 1): b = Y0 + (Y1 - Y0) * k; G.tube([(X0, b, z), (X0, b, zf), (X1, b, zf), (X1, b, z)], .017, 'white', 3, cap=False)
        for i in range(5): c = z + d * (i + .5) / 5; G.box((x, Y0, c), (X1 - X0, .015, .03), 'white', skip=((1, 0, 0), (-1, 0, 0)))
        if plants_:
            for i in range(r.randint(1, 3)): a = X0 + .25 + r.random() * (X1 - X0 - .5); G.lathe((a, Y0 + .01, z + d * .55), [(.10, 0), (.14, .22), (0, .22)], r.choice(('terracotta', 'white', 'teal')), 10); OF.pothos(G, a, Y0 + .2, z + d * .6, 1 if r.random() < .6 else 2, r.randint(0, 99), .18, .5)
    if awn: e = .62; G.poly([(x - w / 2 - .25, y + h + .42, z), (x + w / 2 + .25, y + h + .42, z), (x + w / 2 + .25, y + h + .14, z + e), (x - w / 2 - .25, y + h + .14, z + e)][::-1], awn, n=(0, 1, .3)); G.poly([(x - w / 2 - .25, y + h + .41, z), (x + w / 2 + .25, y + h + .41, z), (x + w / 2 + .25, y + h + .13, z + e), (x - w / 2 - .25, y + h + .13, z + e)], awn, n=(0, -1, 0)); [G.cyl((x + s * w * .45, y + h + .05, z), (x + s * w * .45, y + h + .16, z + e - .05), .014, 'iron', 3) for s in (-1, 1)]
def laundry(G, x0, x1, y, z, r):
    G.cyl((x0, y, z), (x1, y, z), .018, 'steel', 5); a = x0 + .15
    while a < x1 - .4: w, h = r.uniform(.3, .55), r.uniform(.5, .85); m = r.choice(('cloth1', 'cloth2', 'cloth3', 'white', 'teal', 'cloth2')); n = 3; [G.poly([(a, y - h * (k + 1) / n, z + .03 * math.sin(k * 2 + 2)), (a + w, y - h * (k + 1) / n, z + .03 * math.sin(k * 2 + 3)), (a + w, y - h * k / n, z + .03 * math.sin(k * 2 + 1)), (a, y - h * k / n, z + .03 * math.sin(k * 2))], m) for k in range(n)]; a += w + r.uniform(.05, .2)
def ac(G, x, y, z, ry=0, s=1.35):
    import zoom as ZM; ZM.aircon(G, x, y, z, ry, s); [G.box((x + a * .3 * s, y - .03, z - .05), (.04, .05, .5 * s), 'iron') for a in (-1, 1)]
def pipe(G, x, y0, y1, z, r=.055, m='white'): G.cyl((x, y0, z), (x, y1, z), r, m, 6, cap=False); [G.box((x, y, z - .02), (r * 3, .05, r * 2.4), 'iron') for y in np.arange(y0 + .8, y1, 1.9)]
def sign(G, name, x, y, z, w, h, d=.28, col='glow_white', side=False, bright=1.):
    """light box with a blank face. side = sticks out of the wall, but its face still looks at the camera"""
    printm(f'print_{name}'); G.box((x, y, z), (w, h, d), 'metal', bevel=.02); quad(G, x - w / 2 + .05, x + w / 2 - .05, y - h / 2 + .05, y + h / 2 - .05, z + d / 2 + .004, f'print_{name}', [(0, 0), (1, 0), (1, 1), (0, 1)]); e = z + d / 2 + .02
    for a, b, c, f in ((x, y - h / 2 + .025, w, .03), (x, y + h / 2 - .025, w, .03), (x - w / 2 + .025, y, .03, h), (x + w / 2 - .025, y, .03, h)): G.box((a, b, e), (c, f, .03), col, skip=((0, 0, -1),))
    [G.cyl((x + s * w * .3, y + h / 2, z), (x + s * w * .3, y + h / 2 + .25, z - .3), .02, 'iron', 4) for s in (-1, 1)] if w > h else [G.cyl((x, y + s * h * .35, z), (x, y + s * h * .35, F0), .025, 'iron', 4) for s in (-1, 1)]
    c = {'glow_white': WHITE, 'glow_pink': PINK, 'glow_cyan': CYAN, 'glow_amber': AMBER, 'glow_red': (1, .12, .06), 'glow_warm': WARM}[col]; area((x, y, e + .7), (x, y, e), 30 * w * h * bright, tuple(.55 + .45 * v for v in c), w, h, 120); area((x, y, e + .1), (x, y - 1.6, e + 2.6), 26 * w * h * bright, c, w, h); SIGNS[name] = [round(x, 3), round(y, 3), round(e, 3), round(w - .1, 3), round(h - .1, 3)]
def potrow(G, x0, x1, z, seed, y=.16):
    r = random.Random(seed); x = x0
    while x < x1:
        q = r.uniform(.17, .27); h = q * r.uniform(1.4, 1.9); m = r.choice(('terracotta', 'white', 'blue', 'terracotta', 'teal', 'yellow')); G.lathe((x, y, z), [(q * .72, 0), (q, h), (q * 1.08, h), (q * 1.08, h + .04), (q * .9, h + .04), (q * .88, h - .05), (0, h - .05)], m, 14); k = r.random(); OF.pothos(G, x, y + h - .05, z, r.randint(1, 2), r.randint(0, 999), q * 1.1, h * .8)
        if k < .4: [G.tube([(x, y + h - .05, z), (x + .10 * math.cos(a), y + h + .5, z + .1 * math.sin(a)), (x + .32 * math.cos(a), y + h + 1.0, z + .25 * math.sin(a))], .014, 'leaf_c', 3, cap=False) or [OF.leaf(G, (x + .32 * math.cos(a) * t, y + h + 1.0 * t, z + .25 * math.sin(a) * t), (math.cos(a + g), .4, math.sin(a + g) + .4), (0, 1, 0), .30, .14, r.choice(('leaf_a', 'leaf_b'))) for t in (.6, .8, 1.) for g in (-.9, .9)] for a in (.3, 2.2, 4.1)]
        x += q * 2 + r.uniform(.06, .3)
def stool(G, x, z, y=.0, m='red', s=1.35):
    G.slab(rrect(.34 * s, .34 * s, .05, 3), 0, .03 * s, m, bevel=.008, M=Matrix.Translation((x, y + .44 * s, z)) @ FLAT); [G.box((x + a * .15 * s, y + .22 * s, z + b * .15 * s), (.05 * s, .45 * s, .05 * s), m, rot=(b * 4, 0, -a * 4)) for a in (-1, 1) for b in (-1, 1)]; [G.box((x, y + .15 * s, z + b * .16 * s), (.32 * s, .03 * s, .03 * s), m) for b in (-1, 1)]
def ground_shutter(G, x0, x1, z, r, half=False):
    w = x1 - x0; h = 3.0; y0 = .16 + (1.5 if half else 0); G.poly([(x0, y0, z - .05), (x1, y0, z - .05), (x1, .16 + h, z - .05), (x0, .16 + h, z - .05)], 'shutter'); G.box(((x0 + x1) / 2, .16 + h + .14, z + .04), (w, .34, .34), 'metal', bevel=.02); G.box(((x0 + x1) / 2, y0 + .05, z - .02), (w, .1, .08), 'alu'); [G.box((a, .16 + h / 2, z), (.12, h, .16), 'alu') for a in (x0, x1)]
    if half: room(G, x0, x1, .16, y0, z - .3, 7); lamp(((x0 + x1) / 2, 1.2, z + .5), 24, WHITE, .3)
def shop(G, x0, x1, z, r, pic, awn=None, glow=WARM, power=1.):
    """a lit shop: sliding glass doors, stock behind them, a counter in front"""
    w = x1 - x0; h = 2.75; n = max(2, round(w / 1.4)); mod_ = w / n
    for i in range(n):
        a = x0 + mod_ * i; room(G, a + .04, a + mod_ - .04, .2, h, z - .06 - .02 * (i % 2), pic[i % len(pic)]); G.box((a, .2 + (h - .2) / 2, z), (.07, h - .1, .10), 'alu')
    G.box((x1, .2 + (h - .2) / 2, z), (.07, h - .1, .10), 'alu'); G.box(((x0 + x1) / 2, .22, z), (w, .10, .12), 'alu'); G.box(((x0 + x1) / 2, h + .02, z), (w + .1, .12, .14), 'alu'); quad(G, x0, x1, h + .08, H0 - .1, z - .02, 'metal'); area(((x0 + x1) / 2, 1.7, z + .15), ((x0 + x1) / 2, .4, z + 4), 95 * power, glow, w, 2.)
    if awn:
        e = 1.35; m = 8; P = lambda t, k: (x0 - .1 + (w + .2) * t, 3.35 - .62 * k ** 1.15, z + e * k); [G.poly([P(i / m, k / 3), P((i + 1) / m, k / 3), P((i + 1) / m, (k + 1) / 3), P(i / m, (k + 1) / 3)][::-1], awn, [(i / m * w / 2.6, 1 - k / 3), ((i + 1) / m * w / 2.6, 1 - k / 3), ((i + 1) / m * w / 2.6, 1 - (k + 1) / 3), (i / m * w / 2.6, 1 - (k + 1) / 3)][::-1], n=(0, 1, .2)) or G.poly([Vector(p) - Vector((0, .01, 0)) for p in (P(i / m, k / 3), P((i + 1) / m, k / 3), P((i + 1) / m, (k + 1) / 3), P(i / m, (k + 1) / 3))], awn, [(0, 0), (.1, 0), (.1, .1), (0, .1)], n=(0, -1, 0)) for i in range(m) for k in range(3)]
        for i in range(m): a, b = P(i / m, 1), P((i + 1) / m, 1); G.poly([(a[0], a[1] - .22 - .05 * (i % 2), a[2]), (b[0], b[1] - .22 - .05 * ((i + 1) % 2), b[2]), b, a], awn, [(i / m * w / 2.6, .02), ((i + 1) / m * w / 2.6, .02), ((i + 1) / m * w / 2.6, .15), (i / m * w / 2.6, .15)])
        [G.cyl((a, 2.2, z), (a, 2.75, z + e - .04), .018, 'iron', 4) for a in (x0 + .1, x1 - .1)]
def steeldoor(G, x, z, m='dkred'):
    G.box((x, 1.42, z), (1.42, 2.56, .16), 'alu'); G.box((x, 1.40, z + .06), (1.24, 2.42, .10), m, bevel=.012); [G.box((x + a, 1.4 + b, z + .115), (.48, .95, .02), m, bevel=.012) for a in (-.29, .29) for b in (-.58, .58)]; G.cyl((x + .5, 1.35, z + .11), (x + .5, 1.35, z + .19), .05, 'brass', 10); [G.box((x + s * .86, 1.6, z + .03), (.17, 1.7, .012), 'red') for s in (-1, 1)]; G.box((x, 2.86, z + .03), (1.0, .2, .012), 'red'); G.box((x + 1.05, 1.5, z + .05), (.22, .34, .10), 'teal', bevel=.01); G.cyl((x, 3.15, z), (x, 3.15, z + .25), .02, 'iron', 5); G.lathe((x, 3.0, z + .26), [(.0, -.06), (.07, 0), (.05, .10)], 'glow_warm', 10); lamp((x, 2.85, z + .4), 16, WARM, .08)
def house(G, x, w, floors, tile, seed, ground, dz=0., cage=.6, roof=True, sign_=None):
    """one house front, w wide; ground(G, x0, x1, z, r) builds the shop"""
    r = random.Random(seed); z = F0 + dz; top = H0 + floors * H1; quad(G, x, x + w, H0 - .15, top + .9, z, tile); [G.poly([(a, 0, z), (a, 0, z - 6), (a, top + .9, z - 6), (a, top + .9, z)], tile, n=(s, 0, 0)) for a, s in ((x, -1), (x + w, 1))]; [G.box((a, H0 / 2, z - .06), (.34, H0, .34), tile, skip=((0, 1, 0), (0, -1, 0))) for a in (x + .17, x + w - .17)]
    G.box((x + w / 2, H0 - .02, z + .12), (w, .30, .55), 'concrete', skip=((0, 0, -1),)); G.box((x + w / 2, top + .95, z - .02), (w + .06, .14, .34), 'concrete'); quad(G, x, x + w, 0, H0, z - .55, 'black'); ground(G, x + .36, x + w - .36, z - .02, r)
    for f in range(floors):
        y = H0 + f * H1; 
        if f: G.box((x + w / 2, y, z + .05), (w, .16, .22), 'concrete', skip=((0, 0, -1),))
        k = r.random()
        if k < .34 and w > 4.4:      # a balcony closed with windows
            d = .75; G.box((x + w * .5, y + .62, z + d / 2), (w - .5, 1.05, d), tile, skip=((0, 0, -1),)); n = max(3, round(w / 1.1)); [upwindow(G, x + .25 + (w - .5) * (i + .5) / n, y + 1.18, z + d - .10, (w - .5) / n - .06, 1.45, r, .4) for i in range(n)]; G.box((x + w / 2, y + 2.80, z + d / 2 + .04), (w - .3, .12, d + .3), 'concrete')
        else:
            n = 2 if w > 4.2 else 1
            for i in range(n): c = x + w * (i + .5) / n + (.12 if i else -.12); u = r.random(); upwindow(G, c, y + .95, z, 1.55 if n > 1 else 2.1, 1.5, r, .45, u < cage, r.choice((None, 'corr', 'corr')) if u >= cage else ('corr' if r.random() < .5 else None), r.random() < .6)
            if r.random() < .75: ac(G, x + w / 2 + r.uniform(-.1, .1), y + .18, z + .34)
        if r.random() < .28: laundry(G, x + .5, x + w - .5, y + 2.75, z + .85, r); [G.cyl((a, y + 2.75, z), (a, y + 2.75, z + .85), .018, 'steel', 4) for a in (x + .6, x + w - .6)]
    pipe(G, x + .10, .2, top + .5, z + .10, .06, r.choice(('white', 'greymetal'))); pipe(G, x + w - .22, H0, top, z + .08, .035, 'greymetal')
    if roof:
        k = r.random(); X, y = x + w / 2, top + .9
        if k < .5: G.box((X, y + 1.1, z - 1.6), (w * .8, 2.2, 2.4), 'corr', skip=((0, -1, 0),)); G.poly([(X - w * .45, y + 2.2, z - .2), (X + w * .45, y + 2.2, z - .2), (X + w * .45, y + 2.7, z - 3), (X - w * .45, y + 2.7, z - 3)], 'corr', n=(0, 1, 0)); upwindow(G, X - w * .15, y + .7, z - .39, 1.4, 1., r, .6)
        if k > .3: a = x + w * .78; G.lathe((a, y + .5, z - 1.), [(.55, 0), (.62, .1), (.62, 1.3), (.5, 1.5), (.12, 1.62), (0, 1.64)], 'steel', 18); [G.cyl((a + .45 * math.cos(q), y - .3, z - 1 + .45 * math.sin(q)), (a + .45 * math.cos(q), y + .55, z - 1 + .45 * math.sin(q)), .035, 'iron', 4) for q in (.8, 2.4, 3.9, 5.5)]
    return top
def loft(G, S, m, n=16, p=.72, cap=True):
    """rings of a rounded box along x: S = [(x, y, half height, half width), …]"""
    R = [[Vector((x, y + h * abs(math.sin(q)) ** p * math.copysign(1, math.sin(q)), w * abs(math.cos(q)) ** p * math.copysign(1, math.cos(q)))) for q in [2 * math.pi * k / n for k in range(n)]] for x, y, h, w in S]; t = MATS[m]['tile']
    for i in range(len(S) - 1):
        for k in range(n): j = (k + 1) % n; c = [R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]]; G.poly(c, m, n=sum((v - Vector((v.x, S[i][1], 0)) for v in c), Vector()))
    if cap: G.poly(R[0], m, n=(-1, 0, 0)); G.poly(R[-1], m, n=(1, 0, 0))
def scooter(G, x, z, ry=0, s=1.5, m='teal', cover=False, y=0.):
    """a Taiwanese scooter, front to the right, 1.8 m long (times s)"""
    T = Geo(); w = lambda X: (T.lathe((X, .24, 0), [(.12, -.05), (.17, -.055), (.225, -.045), (.24, 0), (.225, .045), (.17, .055), (.12, .05)], 'rubber', 22, rot=(90, 0, 0)), T.cyl((X, .24, -.035), (X, .24, .035), .15, 'greymetal', 14), T.cyl((X, .24, -.09), (X, .24, .09), .035, 'steel', 8)); w(-.62); w(.64)
    if cover:
        P = [(-.95, .45, .22, .12), (-.88, .55, .38, .24), (-.55, .62, .46, .30), (-.2, .56, .46, .28), (.1, .50, .44, .25), (.35, .62, .52, .30), (.52, .72, .56, .36), (.68, .62, .52, .22), (.86, .44, .32, .12), (.95, .36, .20, .06)]; loft(T, P, 'canvas_c' if m == 'yellow' else 'cloth1' if m == 'blue' else 'greymetal', 14, .85); T.tube([(-.8, .16, .26), (0, .14, .29), (.8, .16, .16)], .012, 'black', 4)
    else:
        loft(T, [(-.93, .66, .05, .06), (-.85, .66, .10, .12), (-.6, .62, .16, .17), (-.3, .56, .19, .18), (-.08, .50, .18, .17), (.02, .42, .10, .15)], m, 14); loft(T, [(-.80, .80, .03, .10), (-.72, .82, .06, .14), (-.35, .81, .07, .16), (-.05, .78, .06, .13), (.0, .77, .03, .09)], 'black', 14); T.box((.18, .27, 0), (.46, .07, .34), m, bevel=.03); T.box((.18, .31, 0), (.42, .012, .30), 'rubber')
        T.slab([(-.17, 0), (.17, 0), (.21, .3), (.19, .62), (.1, .74), (-.1, .74), (-.19, .62), (-.21, .3)], -.03, .03, m, bevel=.025, back=True, M=Matrix.Translation((.42, .27, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Y') @ Matrix.Rotation(math.radians(-14), 4, 'X')); loft(T, [(.40, .52, .04, .06), (.52, .47, .06, .09), (.70, .47, .05, .09), (.88, .38, .02, .06)], m, 10); T.cyl((.50, .88, 0), (.64, .24, 0), .035, 'greymetal', 8); [T.cyl((.60, .44, s_ * .08), (.65, .24, s_ * .08), .022, 'steel', 6) for s_ in (-1, 1)]
        loft(T, [(.36, .98, .05, .10), (.44, 1.0, .08, .15), (.54, .97, .06, .12), (.58, .95, .03, .07)], m, 12); T.lathe((.565, .97, 0), [(.065, 0), (.05, .02), (0, .03)], 'glow_white' if m == 'red' else 'white', 14, rot=(0, 0, -90)); T.tube([(.40, 1.03, -.34), (.44, 1.02, -.1), (.44, 1.02, .1), (.40, 1.03, .34)], .018, 'greymetal', 6); [T.cyl((.40, 1.03, s_ * .24), (.385, 1.035, s_ * .37), .026, 'rubber', 8) for s_ in (-1, 1)]; [T.tube([(.42, 1.04, s_ * .2), (.44, 1.16, s_ * .24), (.43, 1.22, s_ * .28)], .009, 'black', 4) for s_ in (-1, 1)]; [T.lathe((.425, 1.25, s_ * .29), [(.0, -.012), (.06, -.008), (.062, .004), (0, .012)], 'black', 12, rot=(0, 0, 90)) for s_ in (-1, 1)]
        T.box((-.45, .33, .0), (.42, .2, .20), 'greymetal', bevel=.04); T.lathe((-.32, .28, .13), [(.10, -.03), (.13, 0), (.10, .03), (0, .035)], 'greymetal', 14, rot=(90, 0, 0)); T.tube([(-.35, .22, .15), (-.55, .24, .18), (-.62, .27, .19)], .025, 'greymetal', 6); T.cyl((-.55, .27, .19), (-.95, .33, .19), .055, 'steel', 10); T.box((-.92, .58, 0), (.03, .07, .20), 'glow_red' if m == 'red' else 'red', bevel=.01); T.box((-.96, .42, 0), (.012, .14, .26), 'white'); T.tube([(-.1, .2, .08), (-.16, .02, .16), (-.1, .02, .18)], .014, 'black', 4)
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Scale(s, 4); 
    for f, uv, mt in zip(T.f, T.uv, T.m): G.poly([M @ Vector(three(T.v[i])) for i in f], mt, uv)
def pole(G, x, z, seed=0, top=9.6):
    """concrete power pole with arms, a transformer and boxes"""
    G.cyl((x, 0, z), (x, top, z), .17, 'concrete', 14, r2=.12); [G.poly([(x + .176 * math.cos(a), .5 + i * .22, z + .176 * math.sin(a)) for a in np.linspace(2.6, .5, 5)] + [(x + .175 * math.cos(a), .62 + i * .22, z + .175 * math.sin(a)) for a in np.linspace(.5, 2.6, 5)], ('yellow', 'black')[i % 2], n=(0, 0, 1)) for i in range(6)]
    for y in (top - .4, top - 1.5): G.box((x, y, z), (2.1, .10, .09), 'greymetal'); [G.lathe((x + a, y + .05, z), [(.05, 0), (.07, .05), (.04, .09), (.06, .13), (.03, .18), (0, .19)], 'white', 8) for a in (-.95, -.5, .5, .95)]
    G.cyl((x + .42, top - 3.1, z), (x + .42, top - 2.1, z), .30, 'greymetal', 16); [G.cyl((x + .42 + a, top - 2.1, z), (x + .42 + a, top - 1.8, z), .04, 'terracotta', 6) for a in (-.12, .12)]; G.box((x, 2.4, z + .2), (.42, .62, .22), 'greymetal', bevel=.02); G.box((x + .02, 4.6, z + .18), (.3, .4, .18), 'black', bevel=.02); G.tube([(x + .15, 5.4, z), (x + .5, 5.7, z + .35), (x + .9, 5.75, z + .6)], .03, 'greymetal', 6); G.lathe((x + .95, 5.62, z + .62), [(.0, -.03), (.16, .0), (.12, .09), (0, .12)], 'glow_amber', 12); lamp((x + .95, 5.3, z + .7), 60, (1, .55, .2), .12)
    r = random.Random(seed)
    for i in range(3): R = r.uniform(.2, .3); G.tube([(x + R * math.cos(a), 5.2 + i * .13 + R * math.sin(a) * .8, z + .2) for a in np.linspace(0, 6.28, 13)], .014, 'black', 3, cap=False)
def cables(G, a, b, n, sag, seed, r=.016):
    q = random.Random(seed); a, b = Vector(a), Vector(b)
    for i in range(n): d = Vector((0, q.uniform(-.35, .35), q.uniform(-.12, .12))); s = sag * q.uniform(.6, 1.3); G.tube([a.lerp(b, k / 8) + d - Vector((0, s * 4 * k / 8 * (1 - k / 8), 0)) for k in range(9)], r * q.uniform(.7, 1.5), 'black', 3, cap=False)
def lantern(G, x, y, z, s=1.):
    G.cyl((x, y + .52 * s, z), (x, y + .75 * s, z), .012, 'black', 4); G.lathe((x, y, z), [(.13 * s, 0), (.27 * s, .08 * s), (.34 * s, .22 * s), (.34 * s, .30 * s), (.27 * s, .44 * s), (.13 * s, .52 * s)], 'glow_lantern', 16); [G.lathe((x, y + b * s, z), [(.14 * s, 0), (.15 * s, .04 * s), (0, .05 * s)], 'brass', 12) for b in (-.03, .51)]; G.cyl((x, y - .30 * s, z), (x, y - .02 * s, z), .035 * s, 'yellow', 6, r2=.015)
def road(G, side):
    G.ground(0, 40, F0 + .95, 7., 'wetlane', 0, 40, 12); G.box((20, .06, F0 + .50), (40, .16, .95), 'walk', skip=((0, 0, -1), (0, -1, 0), (1, 0, 0), (-1, 0, 0))); G.ground(0, 40, -16, F0 + .1, 'black', .0, 1, 1); G.box((20, .012, F0 + 1.12), (40, .02, .28), 'concrete', skip=((0, -1, 0), (1, 0, 0), (-1, 0, 0))); [G.box((i * 2.5 + 1.2, .026, F0 + 1.12), (.8, .012, .2), 'iron') for i in range(16)]
    for z in (-2.05, 2.1): [G.poly([(i * 4 + .02, .005, z), (i * 4 + 3.98, .005, z), (i * 4 + 3.98, .005, z - .13), (i * 4 + .02, .005, z - .13)], 'paint', n=(0, 1, 0)) for i in range(10)]
def strips():
    mats(); surf('paint', 'scuffed', 2., tint=(1.6, .95, .10), rough=.35, px=(256, 0, 0)); A, B = Geo(), Geo(); road(A, 0); road(B, 1)
    G = A; T = 'tile_cream', 'tile_green', 'tile_brown'
    house(G, .0, 4.8, 3, T[2], 1, lambda g, a, b, z, r: ground_shutter(g, a, b, z, r)); house(G, 4.8, 5.2, 2, T[0], 2, lambda g, a, b, z, r: shop(g, a, b, z, r, (7, 9, 3), 'canvas_a'), .15); house(G, 10., 4.6, 1, T[1], 3, lambda g, a, b, z, r: steeldoor(g, (a + b) / 2 - .7, z) or upwindow(g, b - .75, 1.0, z, 1.3, 1.5, r, 1., True))
    # a gap: a side lane with the lantern row of a small temple
    x0, x1 = 14.6, 18.4; quad(G, x0, x1, 0, 3.6, -11., 'tile_brown'); G.box((16.5, 1.35, -10.9), (2.0, 2.7, .3), 'dkred', bevel=.02); G.box((16.5, 2.95, -10.8), (3.4, .4, .5), 'red', bevel=.03); G.prism([(14.5, 3.5), (14.2, 3.95), (15.0, 3.9), (16.5, 4.7), (18., 3.9), (18.8, 3.95), (18.5, 3.5)], -11.4, -10.2, 'corr'); [G.tube([(16.5 + s * (.1 + .4 * i), 4.72 - .20 * i + .034 * i * i, -10.3) for i in range(6)], .06, 'yellow', 6) for s in (-1, 1)]; [lantern(G, 15.1 + (i % 2) * 2.8, 2.7, -9.6 + (i // 2) * 1.5, .9) for i in range(8)]; [G.cyl((x, 3.4, -10.), (x, 3.4, -4.9), .01, 'black', 3) for x in (15.1, 17.9)]; lamp((16.5, 2.4, -9.2), 90, (1, .26, .10), .4); lamp((16.5, 2.4, -6.4), 60, (1, .26, .10), .4); G.ground(x0, x1, -11., F0 + .1, 'wetlane', .004, 4, 6); G.lathe((16.5, 0, -9.2), [(.3, 0), (.24, .1), (.3, .5), (.42, .7), (.42, .8), (.3, .8)], 'brass', 16)
    house(G, 18.4, 5.4, 2, T[2], 5, lambda g, a, b, z, r: shop(g, a, b, z, r, (8, 9, 7), 'canvas_b', CYAN, .7)); house(G, 23.8, 4.4, 3, T[0], 6, lambda g, a, b, z, r: ground_shutter(g, a, b, z, r, True)); house(G, 28.2, 5.6, 1, T[1], 7, lambda g, a, b, z, r: shop(g, a, b, z, r, (3, 7, 13, 3), None, WARM, 1.1)); house(G, 33.8, 6.2, 3, T[0], 9, lambda g, a, b, z, r: (ground_shutter(g, a, a + 3.1, z, r), steeldoor(g, b - 1.15, z, 'teal')))
    sign(G, 'a1', 7.4, 4.35, F0 + .72, 4.0, .95, col='glow_warm'); sign(G, 'a2', 10.35, 6.1, F0 + 1.15, .95, 3.3, col='glow_pink'); sign(G, 'a3', 21.1, 4.35, F0 + .72, 4.2, .95, col='glow_cyan'); sign(G, 'a4', 24.0, 6.6, F0 + 1.2, .9, 2.8, col='glow_amber'); sign(G, 'a5', 31., 4.4, F0 + .75, 4.4, 1.1, col='glow_red'); sign(G, 'a6', 34.1, 5.9, F0 + 1.15, .85, 2.6, col='glow_cyan')
    for i, (x, c, m) in enumerate(((1.0, False, 'red'), (2.0, True, 'blue'), (3.1, False, 'teal'), (24.7, False, 'cream'), (25.8, True, 'yellow'), (35., False, 'white'), (36.1, False, 'red'))): scooter(G, x, F0 + 1.55, 72 + (i * 7) % 15, 1.4, m, c)
    potrow(G, 11.0, 12.2, F0 + .55, 3); potrow(G, 13.3, 14.4, F0 + .5, 4); potrow(G, 37.2, 38.3, F0 + .5, 6) if 0 else None; [stool(G, x, z, .14, m) for x, z, m in ((5.6, F0 + .75, 'red'), (6.3, F0 + .6, 'red'), (9.2, F0 + .7, 'blue'), (29.2, F0 + .7, 'red'), (29.9, F0 + .55, 'red'))]; G.box((8.1, .72, F0 + .55), (1.4, 1.15, .7), 'steel', bevel=.02); [G.lathe((7.7 + i * .42, 1.30, F0 + .55), [(.15, 0), (.17, .3), (.15, .32), (0, .33)], 'steel', 14) for i in range(3)]; scan(G, 'plastic_crate_01', None, 300, (32.6, .14, F0 + .6), 10, 1.4); scan(G, 'plastic_crate_01', None, 300, (32.6, .50, F0 + .6), -6, 1.4); scan(G, 'trashbag', None, 400, (22.8, .1, F0 + .7), 0, 1.3); scan(G, 'trashbag', None, 400, (23.4, .1, F0 + .8), 100, 1.1); scan(G, 'wooden_bucket_01', None, 300, (19.3, .14, F0 + .6), 0, 1.2)
    pole(G, 14.2, -2.75, 1); pole(G, 33.6, -2.75, 2)
    for y in (9.2, 8.1, 7.4): cables(G, (-.01, y, -2.75), (14.2, y, -2.75), 2, .5, int(y * 10)); cables(G, (14.2, y, -2.75), (33.6, y, -2.75), 3, .7, int(y * 11)); cables(G, (33.6, y, -2.75), (40., y, -2.75), 2, .2, int(y * 12))
    cables(G, (14.2, 7., -2.75), (18.6, 5.2, F0), 4, .3, 5); cables(G, (33.6, 7.1, -2.75), (28.4, 5.6, F0), 4, .4, 6); area((10.4, 7.5, -1.), (12, 2, -4), 130, PINK, 1., 3.); area((22, 7, -1.), (24, 2, -4), 120, CYAN, 1., 3.); area((35., 7.5, -1.), (37, 2, -4), 90, AMBER, 1., 3.)
    # ---- B
    OX[0] = 40.; G = B; house(G, .0, 5.4, 2, T[1], 21, lambda g, a, b, z, r: shop(g, a, b, z, r, (13, 9, 2), 'canvas_b', WHITE, .9)); house(G, 5.4, 4.6, 3, T[2], 22, lambda g, a, b, z, r: ground_shutter(g, a, b, z, r)); house(G, 10., 5.6, 1, T[0], 23, lambda g, a, b, z, r: shop(g, a, b, z, r, (7, 3, 10, 9), 'canvas_a', WARM, 1.2)); house(G, 15.6, 4.4, 3, T[1], 24, lambda g, a, b, z, r: steeldoor(g, a + 1.0, z) or upwindow(g, b - .95, 1., z, 1.5, 1.5, r, 1., True, 'corr', True))
    # an empty plot behind corrugated sheets, the sky opens
    G.box((23.1, 1.35, F0 - .1), (6.2, 2.5, .08), 'corr'); [G.box((20.1 + i * 1.5, 1.4, F0 - .02), (.09, 2.8, .09), 'iron') for i in range(5)]; G.box((23.1, 2.62, F0 - .02), (6.2, .07, .07), 'iron'); [OF.pothos(G, 20.6 + i * 1.02, 2.62, F0 - .1, 2, 40 + i, .4, .9) for i in range(6)]; G.poly([(20, 0, F0 - .2), (26.3, 0, F0 - .2), (26.3, 0, -16), (20, 0, -16)], 'concrete', n=(0, 1, 0)); scan(G, 'planter_box_02', None, 500, (21.4, .14, F0 + .55), 0, 1.3); OF.pothos(G, 21.4, .55, F0 + .55, 5, 77, .55, .3, 1.5); scan(G, 'plastic_monobloc_chair_01', None, 600, (24.6, .14, F0 + .6), 30, 1.35)
    house(G, 26.3, 4.6, 2, T[2], 26, lambda g, a, b, z, r: ground_shutter(g, a, b, z, r, True)); house(G, 30.9, 4.8, 1, T[0], 27, lambda g, a, b, z, r: shop(g, a, b, z, r, (8, 11, 8), None, PINK, .8)); house(G, 35.7, 4.3, 2, T[1], 28, lambda g, a, b, z, r: ground_shutter(g, a, b, z, r))
    sign(G, 'b1', 2.7, 4.35, F0 + .72, 4.2, .95, col='glow_white'); sign(G, 'b2', 5.75, 6.3, F0 + 1.15, .95, 3.1, col='glow_red'); sign(G, 'b3', 12.8, 4.4, F0 + .75, 4.4, 1.1, col='glow_amber'); sign(G, 'b4', 15.9, 6.4, F0 + 1.2, .9, 2.9, col='glow_cyan'); sign(G, 'b5', 26.7, 6.1, F0 + 1.15, .95, 3., col='glow_pink'); sign(G, 'b6', 33.3, 4.35, F0 + .72, 3.8, .95, col='glow_pink')
    for i, (x, c, m) in enumerate(((6.4, True, 'blue'), (7.5, False, 'white'), (8.6, False, 'red'), (27.3, False, 'blue'), (28.4, False, 'teal'), (36.8, True, 'yellow'), (37.9, False, 'cream'))): scooter(G, x, F0 + 1.55, 74 + (i * 9) % 14, 1.4, m, c)
    potrow(G, 17.6, 19.6, F0 + .5, 8); potrow(G, 3.9, 5.1, F0 + .5, 9); [stool(G, x, z, .14, m) for x, z, m in ((10.8, F0 + .7, 'red'), (11.5, F0 + .6, 'red'), (14.6, F0 + .7, 'red'))]; G.box((13.2, .72, F0 + .55), (1.7, 1.15, .7), 'steel', bevel=.02); [G.lathe((12.7 + i * .5, 1.30, F0 + .55), [(.19, 0), (.21, .24), (.17, .30), (.03, .36), (.03, .42), (0, .42)], 'steel', 14) for i in range(3)]; scan(G, 'trashbag', None, 400, (30.3, .1, F0 + .8), 40, 1.3); scan(G, 'plastic_crate_01', None, 300, (9.6, .14, F0 + .55), 14, 1.4)
    pole(G, 19.9, -2.75, 4); pole(G, 38.8, -2.75, 5)
    for y in (9.2, 8.1, 7.4): cables(G, (-.01, y, -2.75), (19.9, y, -2.75), 3, .7, int(y * 13)); cables(G, (19.9, y, -2.75), (38.8, y, -2.75), 3, .7, int(y * 14)); cables(G, (38.8, y, -2.75), (40., y, -2.75), 2, .03, int(y * 15))
    cables(G, (19.9, 7., -2.75), (15.8, 5.4, F0), 4, .3, 7); cables(G, (38.8, 7.1, -2.75), (35.9, 5.6, F0), 4, .3, 8); area((6, 7.5, -1.), (8, 2, -4), 120, (1, .12, .10), 1., 3.); area((16.5, 7, -1.), (18, 2, -4), 120, CYAN, 1., 3.); area((27.5, 7.5, -1.), (29, 2, -4), 130, PINK, 1., 3.)
    for x in (22., 24.6): lantern(G, x, 3.3, F0 + .3, .9); G.cyl((x, 4., F0 + .3), (x, 2.6, F0), .02, 'iron', 4)
    lamp((23.3, 3.2, F0 + 1.2), 50, (1, .28, .1), .3); OX[0] = 0.
    for G, w in ((A, 'a'), (B, 'b')): strip(G.done('strip_' + w), w)
    merge('strip', GLOW); META['points']['signs'] = SIGNS
# ---------------------------------------------------------------- plates
def mids(): return [behind, hills]
def behind():
    """the next lane: taller blocks, signs without words"""
    mats(); surf('paint', col=(.7, .5, .1)) if 'paint' not in MATS else None; G = Geo(); r = random.Random(3); global F0; keep = F0; F0 = 0.
    def none(g, a, b, z, q): quad(g, a, b, 0, 3.4, z, 'shutter')
    x = 0
    for i, (w, f) in enumerate(((5.2, 3), (4.8, 2), (6., 4), (4.6, 2), (5.4, 3), (4.4, 1), (5.6, 3), (4., 2))): house(G, x, w, f, ('tile_brown', 'tile_cream', 'tile_green')[(i * 2) % 3], 60 + i, none, -(i % 3) * .8, .3); x += w
    for i, (x, y, w, h, m) in enumerate(((5.3, 8.2, .8, 3.4, 'glow_pink'), (15.9, 9., .9, 4., 'glow_cyan'), (21., 6.4, 3., .9, 'glow_amber'), (29.9, 6.2, .8, 2.6, 'glow_red'), (36.2, 7.6, .8, 3., 'glow_white'))): G.box((x, y, .9), (w, h, .3), 'metal'); [G.box((x, y + h * (k + .5) / 5 - h / 2, 1.07), (w * .62, h / 9, .03), m) for k in range(5)] if h > w else G.box((x, y, 1.07), (w * .8, h * .5, .03), m); lamp((x, y, 2.4), 120, {'glow_pink': PINK, 'glow_cyan': CYAN, 'glow_amber': AMBER, 'glow_red': (1, .1, .05), 'glow_white': WHITE}[m], .5)
    _a((20, 3, 9.), (20, 6, 0), 900, (1, .55, .3), 40, 2.); G.done('m0'); F0 = keep; return dict(z=-22, w=40, y0=0., h=21., ppm=72, haze=((.20, .27, .38), .42), tilt=0)
def hills():
    """Taipei's green hills in the cloud, a carpet of roofs in front"""
    mats(); G = Geo(); r = random.Random(9); W = 80.; nx, nz = 160, 14
    surf('forest', 'leafy_grass', 6., tint=(.30, .42, .34), rough=1., nor=0) if find('leafy_grass', 'diff') else surf('forest', col=(.03, .06, .04), rough=1.)
    for l, (z, base_, amp, s) in enumerate(((-20, 13.5, 5., 3), (-8, 9., 3., 7))):
        hh = lambda x, l=l, base_=base_, amp=amp, s=s: base_ + amp * (.6 * math.sin(2 * math.pi * x / W * 1 + s) + .3 * math.sin(2 * math.pi * x / W * 3 + s * 2) + .12 * math.sin(2 * math.pi * x / W * 7 + s)); q = random.Random(l); N = [[q.uniform(-1, 1) for _ in range(nz + 1)] for _ in range(nx)]; N.append(N[0]); g = [[(W * i / nx, hh(W * i / nx) * (1 - (j / nz) ** 1.4) + .35 * N[i][j] * (j < nz), z + 9 * j / nz + .4 * N[i][(j + 3) % nz]) for j in range(nz + 1)] for i in range(nx + 1)]
        for i in range(nx):
            for j in range(nz): G.poly([g[i][j + 1], g[i + 1][j + 1], g[i + 1][j], g[i][j]], 'forest', n=(0, 1, 1))
    x = 0
    while x < W - 2: w = min(r.uniform(3, 6), W - x); h = r.uniform(4.5, 9.5); m = r.choice(('tile_brown', 'tile_cream', 'tile_green', 'concrete')); G.box((x + w / 2, h / 2 - 2, -2 - r.random() * 3), (w, h + 4, 5), m, skip=((0, -1, 0),)); [(room(G, x + .5 + a * 1.2, x + 1.2 + a * 1.2, 1. + b * 1.6, 1.9 + b * 1.6, .56 - 0, r.choice((0, 3, 7, 10, 2))) if 0 else quad(G, x + .5 + a * 1.2, x + 1.15 + a * 1.2, .8 + b * 1.5, 1.7 + b * 1.5, .52, r.choice(('glow_warm', 'glow_white', 'win_dark', 'win_dark', 'win_dark')))) for a in range(int((w - .8) / 1.2)) for b in range(int((h - 1.2) / 1.5))]; G.box((x + w / 2, h + .6, -2.4), (w * .6, 1.3, 2.), r.choice(('corr', 'steel', 'corr'))); x += w
    G.done('m1'); return dict(z=-50, w=80, y0=-1., h=22., ppm=38, haze=((.24, .33, .45), .78), mist=(4, -22), tilt=0)
# ---------------------------------------------------------------- kit
def kits():
    mats(); surf('trainwhite', 'smudge', 2.2, tint=(.72, .73, .72), rough=.24, px=(512, 0, 0)); surf('trainorange', 'smudge', 2.2, tint=(.78, .17, .02), rough=.24, px=(256, 0, 0)); surf('traindark', 'smudge', 2.2, tint=(.03, .034, .04), rough=.3, px=(256, 0, 0)); surf('glow_train', 'trainroom', 1., emit=1., px=(1024, 0, 0)); surf('redgloss', 'smudge', 1.7, tint=(.60, .018, .03), mr=True, px=(512, 0, 512)); surf('glow_bulb', col=(1, .78, .46), emit=5); surf('glow_l', col=(1, .05, .03), emit=3); surf('glow_r', col=(1, .05, .03), emit=3); m = surf('glass_puddle', col=(.02, .025, .03), rough=.03); m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .62
    awnings(); train(); props()
    for n, o in list(KIT.items()):          # the lane's shop light and neon on the pieces, which are baked alone
        w, h = max(v.co.x for v in o.data.vertices) - min(v.co.x for v in o.data.vertices), max(v.co.z for v in o.data.vertices); k = 1 if w < 5 else 3
        for i in range(k):
            for p, watt, c in (((-1.9, 2.2, 3.4), 95, (1, .66, .36)), ((2.3, 3.2, 2.8), 60, (1, .42, .72))): x = (i - (k - 1) / 2) * w / k; l = K.lamp((0, 0, 0), watt, c, .7, f'L_{n}_{i}'); l.parent = o; l.location = V((x + p[0], h * .5 + p[1] * .8, p[2]))
    merge('kit', GLOW)
def awnings():
    W, D = 2.8, 1.6; Yb, Yf = 2.98, 2.46
    for name, mt in (('awning_a', 'canvas_a'), ('awning_b', 'canvas_b'), ('awning_torn', 'canvas_a')):
        G = Geo(); zb, zf = -D / 2, D / 2; G.box((0, 1.55, zb - .10), (W + .1, 3.1, .12), 'tile_cream', bevel=.01); G.box((0, 3.14, zb - .10), (W + .24, .10, .26), 'concrete', bevel=.01); quad(G, -.9, .3, .02, 2.15, zb - .03, 'shutter'); G.box((.85, 1.55, zb - .02), (.6, .8, .06), 'alu'); quad(G, .59, 1.11, 1.19, 1.91, zb + .012, 'win_dark')
        for s in (-1, 1): G.cyl((s * (W / 2 - .06), 0, zf - .05), (s * (W / 2 - .06), Yf - .02, zf - .05), .035, 'steel', 8); G.box((s * (W / 2 - .06), .02, zf - .05), (.2, .04, .2), 'iron'); G.cyl((s * (W / 2 - .06), Yf - .03, zf - .05), (s * (W / 2 - .06), Yb - .06, zb), .026, 'steel', 6); G.cyl((s * (W / 2 - .06), 1.9, zf - .05), (s * (W / 2 - .06), 2.68, zb + .7), .018, 'steel', 5)
        for z, y in ((zf - .05, Yf - .03), (zb + .04, Yb - .07), (0, (Yb + Yf) / 2 - .06)): G.cyl((-W / 2 + .06, y, z), (W / 2 - .06, y, z), .026, 'steel', 6)
        o = kit(name, G.done(name), top=2.7, hang=None); C = Geo(); r = random.Random(4); torn = name == 'awning_torn'; nx, nz = 12, 6; sg = .05; P = lambda i, j: Vector((-W / 2 + W * i / nx, Yb + (Yf - Yb) * j / nz - sg * math.sin(math.pi * j / nz) * (.6 + .4 * abs(math.cos(math.pi * i / nx * 2))), zb + D * j / nz)); U = lambda i, j: (i / nx * 1.0, 1 - j / nz * .8)
        for i in range(nx):
            for j in range(nz):
                if torn and 3 <= i <= 8 and 1 <= j <= 4 and not (i in (3, 8) and j in (1, 4)): continue
                q, uv = [P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j)], [U(i, j), U(i, j + 1), U(i + 1, j + 1), U(i + 1, j)]; C.poly(q, mt, uv, n=(0, 1, 0)); C.poly([v - Vector((0, .008, 0)) for v in q[::-1]], mt, uv[::-1], n=(0, -1, 0))
            a, b = P(i, nz), P(i + 1, nz); e = lambda i: Vector((0, -.24 - .05 * (i % 2), .015)); uv = [U(i, nz), U(i + 1, nz), (U(i + 1, 0)[0], .05), (U(i, 0)[0], .05)]; q = [a + e(i), b + e(i + 1), b, a]; C.poly(q, mt, [uv[3], uv[2], uv[1], uv[0]], n=(0, 0, 1)); C.poly([v - Vector((0, 0, .008)) for v in q[::-1]], mt, [uv[3], uv[2], uv[1], uv[0]][::-1], n=(0, 0, -1))
        if torn:
            for k, (i, L) in enumerate(((4, .9), (5, .55), (7, 1.05), (8, .7))):
                p = P(i, 1.2); w = .20; pts = [p + Vector((.03 * math.sin(t * 5 + k), -L * t, .10 * math.sin(t * 3 + k))) for t in (0, .35, .7, 1.)]
                for t in range(3): f = 1 - t * .24; g = 1 - (t + 1) * .24; q = [pts[t] - Vector((w / 2 * f, 0, 0)), pts[t + 1] - Vector((w / 2 * g, 0, 0)), pts[t + 1] + Vector((w / 2 * g, 0, 0)), pts[t] + Vector((w / 2 * f, 0, 0))]; uv = [(i / nx, .8 - t * .1), (i / nx, .7 - t * .1), ((i + .8) / nx, .7 - t * .1), ((i + .8) / nx, .8 - t * .1)]; C.poly(q, mt, uv, n=(0, 0, 1)); C.poly([v - Vector((0, 0, .006)) for v in q[::-1]], mt, uv[::-1], n=(0, 0, -1))
        child(C.done('cloth', smooth=60), 'cloth', o, (0, 0, 0))
PROF = [(1.36, .42), (1.40, .75), (1.41, 1.45), (1.41, 2.45), (1.39, 2.78), (1.28, 3.06), (1.08, 3.22), (.80, 3.29), (0, 3.30)]        # half width, height
def train():
    L = 14.; G = Geo(); bands = lambda y: 'traindark' if y < .74 else 'trainwhite'; q = PROF; X0, X1 = -L / 2, L / 2
    def side(G, x0, x1, f=lambda x, z, y: (x, y, z), n=1):
        for s in (1, -1):
            for (w0, y0), (w1, y1) in zip(q, q[1:]):
                m = 'traindark' if y0 < .7 else 'trainorange' if y0 == .75 else 'trainwhite'; seg = [(y0, y1, w0, w1, m)] if y0 != .75 else [(.75, .95, 1.40, 1.403, 'trainwhite'), (.95, 1.22, 1.403, 1.407, 'trainorange'), (1.22, 1.45, 1.407, 1.41, 'trainwhite')]
                for a, b, wa, wb, mm in seg:
                    for i in range(n): xa, xb = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; G.poly([f(xa, s * wa, a), f(xb, s * wa, a), f(xb, s * wb, b), f(xa, s * wb, b)], mm, [(xa / 2.2, a / 2.2), (xb / 2.2, a / 2.2), (xb / 2.2, b / 2.2), (xa / 2.2, b / 2.2)], n=(0, .3 if b > 2.5 else 0, s) if wb else (0, 1, 0))
    side(G, X0, X1); [G.poly([(e * L / 2, y, w) for w, y in q] + [(e * L / 2, y, -w) for w, y in q[-2::-1]], 'traindark', n=(e, 0, 0)) for e in (-1, 1)]; [G.box((e * (L / 2 + .14), 1.8, 0), (.3, 2.5, 2.2), 'rubber', bevel=.05) for e in (-1, 1)]
    z = 1.41; ww, wy0, wy1 = 1.62, 1.52, 2.42; xs = [-4.55, -2.75, -.95, .85, 2.65, 4.45]
    for i, x in enumerate(xs): u = (i % 4) / 4; G.box((x, (wy0 + wy1) / 2, z + .005), (ww + .10, wy1 - wy0 + .10, .03), 'traindark', bevel=.012); G.poly([(x - ww / 2, wy0, z + .024), (x + ww / 2, wy0, z + .024), (x + ww / 2, wy1, z + .024), (x - ww / 2, wy1, z + .024)], 'glow_train', [(u + .01, .15), (u + .24, .15), (u + .24, .92), (u + .01, .92)])
    for x in (-6.15, 6.15): G.box((x, 1.62, z + .006), (1.04, 2.02, .03), 'trainorange', bevel=.012); [G.box((x + s * .02, 1.62, z + .024), (.012, 1.94, .01), 'black') for s in (0,)]; [G.box((x + s * .25, 1.95, z + .024), (.30, .72, .012), 'glow_train', bevel=.0) for s in (-1, 1)]; G.box((x, .62, z - .02), (1.1, .06, .12), 'yellow')
    for f, uv in ((G, 0),): 
        for k, m in enumerate(G.m):
            if m == 'glow_train' and len(set(G.uv[k])) and max(u for u, v in G.uv[k]) > 1.01 or m == 'glow_train' and min(u for u, v in G.uv[k]) < 0: G.uv[k] = [(.80, .3), (.86, .3), (.86, .9), (.80, .9)][:len(G.uv[k])]
    for x in np.arange(-6.4, 6.5, 1.6): G.box((x, 3.305, 0), (.05, .02, 1.7), 'trainwhite'); 
    for x in (-3.6, 3.6): G.box((x, 3.32, -.0), (1.9, .05, 1.5), 'traindark', bevel=.02); [G.box((x - .8 + i * .2, 3.35, 0), (.06, .02, 1.3), 'greymetal') for i in range(9)]
    [G.box((x, .56, z - .03), (2.2, .22, .05), 'black') for x in (-4.6, 4.6)]; [G.cyl((x + d, .30, 1.05), (x + d, .30, 1.2), .36, 'greymetal', 20) for x in (-4.6, 4.6) for d in (-.75, .75)]; [G.cyl((x + d, .36, 1.2), (x + d, .36, 1.24), .12, 'black', 10) for x in (-4.6, 4.6) for d in (-.75, .75)]
    kit('train', G.done('train', smooth=40), top=3.3, hang=0., dens=.7, points=dict(roof=[0, 3.3, 0]))
    # the front: the same body, its nose sinks and narrows to the right
    G = Geo(); LN = 8.; a0 = -LN / 2; sh = lambda x: max(0., (x - .4) / 3.6)
    def nose(x, z, y): t = sh(x); k = math.sqrt(max(0, 1 - t ** 2.6)); return (x, .42 + (y - .42) * (.30 + .70 * k) if y > .42 else y, z * (.42 + .58 * k ** .8))
    side(G, a0, .4); side(G, .4, 4., nose, 14); e = [nose(4., w, y) for w, y in q]; G.poly(e + [(p[0], p[1], -p[2]) for p in e[-2::-1]], 'traindark', n=(1, 0, 0)); G.poly([(a0, y, w) for w, y in q] + [(a0, y, -w) for w, y in q[-2::-1]], 'traindark', n=(-1, 0, 0))
    for i, x in enumerate((-2.75, -.95)): u = i / 4; G.box((x, 1.97, z + .005), (ww + .1, 1., .03), 'traindark', bevel=.012); G.poly([(x - ww / 2, wy0, z + .024), (x + ww / 2, wy0, z + .024), (x + ww / 2, wy1, z + .024), (x - ww / 2, wy1, z + .024)], 'glow_train', [(u + .01, .15), (u + .24, .15), (u + .24, .92), (u + .01, .92)])
    # windscreen: a dark band that lies on the nose
    n = 8; [[G.poly([Vector(nose(xa, s * wa, ya)) + d, Vector(nose(xb, s * wa, ya)) + d, Vector(nose(xb, s * wb, yb)) + d, Vector(nose(xa, s * wb, yb)) + d], 'black', n=(.3, .5, s)) for (wa, ya), (wb, yb) in zip(q[3:], q[4:])] for s in (1, -1) for i in range(n) for xa, xb in ((1.3 + 1.5 * i / n, 1.3 + 1.5 * (i + 1) / n),) for d in (Vector((.012, .014, .012 * s)),)]
    for s in (-1, 1): p = nose(3.45, s * 1.40, 1.2); G.lathe((p[0] + .10, p[1], p[2] * .93), [(.17, 0), (.15, .03), (0, .05)], 'glow_white', 16, rot=(0, 0, -90))
    G.box((3.9, .5, 0), (.5, .34, 1.0), 'traindark', bevel=.06); kit('train_nose', G.done('train_nose', smooth=40), top=3.3, hang=0., dens=.7)
def heart(w, n=40, off=0.):
    P = [(16 * math.sin(t) ** 3, 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) for t in [2 * math.pi * i / n for i in range(n)]]; k = (w / 2 + off) / 16; return [(x * k, (y + 2.5) * k) for x, y in P][::-1]
def props():
    # heart box, lying open: tray, paper cups, the lid leans back
    G = Geo(); w, h = 2.4, .42; O, I = heart(w), heart(w, off=-.07); M = FLAT; G.slab(O, 0, .05, 'redgloss', M=M); G.slab(O, .05, h, 'redgloss', holes=[I], bevel=.012, M=M); G.slab(I, .05, .06, 'paperw', M=M)
    ins = lambda x, y: abs(x) < 1. and all((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]) > .115 * math.dist(a, b) for a, b in zip(I, I[1:] + I[:1])) if 0 else None
    from mathutils.geometry import intersect_point_line
    def inside(x, y):
        c = False
        for (x0, y0), (x1, y1) in zip(I, I[1:] + I[:1]):
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: c = not c
        return c and min((Vector((x, y)) - (Vector(a) + (Vector(b) - Vector(a)) * max(0, min(1, (Vector((x, y)) - Vector(a)).dot(Vector(b) - Vector(a)) / max(1e-6, (Vector(b) - Vector(a)).length_squared))))).length for a, b in zip(I, I[1:] + I[:1])) > .145
    r = random.Random(2)
    for j in range(-6, 7):
        for i in range(-6, 7):
            x, y = i * .31 + (j % 2) * .155, j * .27
            if inside(x, y): n = 20; R = [(.10, .065), (.15, .23)]; A = [[(x + (q + (.010 if k % 2 else -.010)) * math.cos(2 * math.pi * k / n), hh, -y - (q + (.010 if k % 2 else -.010)) * math.sin(2 * math.pi * k / n)) for k in range(n)] for q, hh in R]; [G.poly([A[0][k], A[0][(k + 1) % n], A[1][(k + 1) % n], A[1][k]], 'choc', n=(math.cos(2 * math.pi * k / n), 0, -math.sin(2 * math.pi * k / n))) or G.poly([A[1][k], A[1][(k + 1) % n], A[0][(k + 1) % n], A[0][k]], 'choc', n=(-math.cos(2 * math.pi * k / n), .2, math.sin(2 * math.pi * k / n))) for k in range(n)]; G.poly(A[0], 'choc', n=(0, 1, 0))
    o = kit('chocobox', G.done('chocobox', smooth=40), top=h, hang=None, points=dict(inside=[0, .1, 0])); C = Geo(); yb = max(y for x, y in O); O2, I2 = heart(w, off=.03), heart(w, off=-.02); Q = Matrix.Translation((0, h, -yb * .86)) @ Matrix.Rotation(math.radians(-72), 4, 'X') @ Matrix.Translation((0, 0, yb * .86)) @ FLAT; C.slab(O2, .22, .26, 'redgloss', bevel=.012, back=True, M=Q); C.slab(O2, 0, .23, 'redgloss', holes=[I2], back=True, M=Q); C.slab(I2, .215, .218, 'paperw', back=True, M=Q); B = [(0, .1), (.5, .36), (.62, .16), (.5, -.04), (0, .06), (-.5, -.04), (-.62, .16), (-.5, .36)]; C.slab([(x * .8, y * .8 + .2) for x, y in B][::-1], .26, .31, 'brass', bevel=.02, M=Q); child(C.done('lid', smooth=40), 'lid', o, (0, h, -yb * .86))
    G = Geo(); G.slab(rrect(.62, .62, .06, 3), 0, .05, 'orange', bevel=.012, M=FLAT); G.lathe((0, .05, 0), [(.24, 0), (.225, .04), (.185, .30), (.055, 1.0), (.04, 1.03), (0, 1.03)], 'orange', 24); [G.lathe((0, y, 0), [(r0, 0), (r1, d)], 'white', 24) for y, r0, r1, d in ((.40, .184, .141, .24), (.74, .121, .094, .15))]; kit('cone', G.done('cone', smooth=45), top=1.08, hang=None)
    G = Geo(); scooter(G, 0, 0, 0, 1.5, 'red'); kit('scooter', G.done('scooter', smooth=45), top=1.32, hang=None, points=dict(seat=[-.6, 1.32, 0]))
    # umbrella: eight ribs, the cloth hangs between them
    G = Geo(); R = .9; n = 8; H = 1.55; rib = lambda k, t: Vector((R * math.sin(t * 1.25) / math.sin(1.25) * math.cos(2 * math.pi * k / n), H - .42 * (1 - math.cos(t * 1.25)) / (1 - math.cos(1.25)), R * math.sin(t * 1.25) / math.sin(1.25) * math.sin(2 * math.pi * k / n))); m = 6
    def cloth_(k, u, t): p = rib(k, t).lerp(rib(k + 1, t), u); return p + Vector((-p.x * .10 * t * 4 * u * (1 - u), -.045 * t * 4 * u * (1 - u), -p.z * .10 * t * 4 * u * (1 - u)))
    for k in range(n):
        for i in range(m):
            for j in range(3): a, b, u, v = i / m, (i + 1) / m, j / 3, (j + 1) / 3; q = [cloth_(k, u, b), cloth_(k, v, b), cloth_(k, v, a), cloth_(k, u, a)]; q = q if i else q[:3]; G.poly(q, 'red', n=(q[0].x, 1.5, q[0].z)); G.poly([p - Vector((0, .03, 0)) for p in q], 'dkred', n=(-q[0].x, -1.5, -q[0].z))
        G.tube([rib(k, t / 5) - Vector((0, .014, 0)) for t in range(6)], .007, 'steel', 4); a = rib(k, .55); G.cyl(a - Vector((0, .02, 0)), (0, H - .52, 0), .006, 'steel', 4)
    G.cyl((0, .22, 0), (0, H + .10, 0), .014, 'steel', 8); G.cyl((0, H, 0), (0, H + .16, 0), .02, 'steel', 8, r2=.006); G.tube([(0, .36, 0), (0, .12, 0), (.02, .04, 0), (.075, .012, 0), (.13, .05, 0), (.14, .11, 0)], .026, 'choc', 8); kit('umbrella', G.done('umbrella', smooth=60), top=1.55, hang=0., points=dict(handle=[0, .25, 0]))
    G = Geo(); q = .52; G.lathe((0, 0, 0), [(q * .66, 0), (q * .72, .04), (q * .95, .62), (q * 1.08, .64), (q * 1.08, .78), (q * .96, .78), (q * .92, .66), (0, .66)], 'terracotta', 28); G.lathe((0, .67, 0), [(q * .92, 0), (0, .03)], 'soil', 20); OF.pothos(G, 0, .66, 0, 5, 12, .46, .55); r = random.Random(1)
    for i in range(9): a = i * 2.4; e = .25 + .5 * (i / 9); hh = 1.9 - .9 * i / 9; b, t = Vector((.1 * math.cos(a), .66, .1 * math.sin(a))), Vector((e * math.cos(a), .7 + hh, e * math.sin(a))); G.tube([b, b.lerp(t, .5) + Vector((0, .15, 0)), t], .018, 'leaf_c', 4, cap=False); [OF.leaf(G, t, (math.cos(a + g), .25, math.sin(a + g)), (0, 1, 0), .52, .20, ('leaf_a', 'leaf_b')[i % 2]) for g in (-1.0, 0, 1.0)]
    kit('pot', G.done('pot', smooth=45), top=.7, hang=None)
    # headphones standing on their cups
    G = Geo(); R = .62; cy = .92
    for s in (-1, 1):
        Mx = (0, 0, -90 * s); x = s * .56; G.lathe((x, .42, 0), [(.36, 0), (.40, .05), (.40, .14), (.34, .20), (.0, .22)], 'white', 32, rot=Mx); G.lathe((x + s * .222, .42, 0), [(.24, 0), (.22, .012), (0, .014)], 'orange', 28, rot=Mx); T = [(x - s * .06, .42 + .30 * math.sin(a), .30 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 25)]; G.tube(T, .115, 'black', 10, cap=False); G.lathe((x - s * .03, .42, 0), [(.28, 0), (0, .001)], 'cloth1', 20, rot=(0, 0, 90 * s)); G.box((x + s * .06, .92, 0), (.05, .44, .15), 'steel', bevel=.015); G.box((x + s * .06, .74, 0), (.10, .12, .42), 'white', bevel=.03)
    P = [(.62 * math.cos(a), 1.02 + .56 * math.sin(a), 0) for a in np.linspace(0, math.pi, 19)]
    for (a, b) in zip(P, P[1:]):
        for m_, rad, wz in (('white', .045, .30), ('black', -.05, .26)):
            ca, cb = [Vector((p[0], p[1], 0)) + (Vector((p[0], p[1] - 1.02, 0)).normalized() * rad) for p in (a, b)]; ia, ib = [Vector((p[0], p[1], 0)) + (Vector((p[0], p[1] - 1.02, 0)).normalized() * (0. if rad > 0 else -.13)) for p in (a, b)]; o_, i_ = (ca, cb), (ia, ib); nn = (ca + cb) / 2 - Vector((0, 1.02, 0)); g = nn if rad > 0 else -nn; Q = i_ if rad < 0 else o_; G.poly([Q[0] + Vector((0, 0, wz / 2)), Q[1] + Vector((0, 0, wz / 2)), Q[1] - Vector((0, 0, wz / 2)), Q[0] - Vector((0, 0, wz / 2))], m_, n=g); base_ = [Vector((p[0], p[1], 0)) for p in (a, b)]; [G.poly([Q[0] + Vector((0, 0, sz * wz / 2)), Q[1] + Vector((0, 0, sz * wz / 2)), base_[1] + Vector((0, 0, sz * wz / 2)), base_[0] + Vector((0, 0, sz * wz / 2))], m_, n=(0, 0, sz)) for sz in (-1, 1)]
    kit('headphones', G.done('headphones', smooth=45), top=1.62, hang=None)
    # V and S with bulbs
    import typeface as TF
    for n_, ch in (('vs_v', 'V'), ('vs_s', 'S')):
        TF.FONT = f'{ROOT}/.cache/fonts/alfa-slab-one.ttf'; me = TF.glyph(ch, 2.2, .5, .03); G = Geo(); E = {}
        for p in me.polygons:
            P = [three(me.vertices[v].co) for v in p.vertices]; f = abs(p.normal.y) > .8; G.poly(P, 'redgloss' if f else 'cream')
            if p.normal.y < -.8:
                v = list(p.vertices); [E.__setitem__(tuple(sorted(e)), E.get(tuple(sorted(e)), 0) + 1) for e in zip(v, v[1:] + v[:1])]
        ed = [e for e, k in E.items() if k == 1]; nb = {}; [nb.setdefault(a, []).append(b) or nb.setdefault(b, []).append(a) for a, b in ed]; seen = set(); front_z = max(three(v.co)[2] for v in me.vertices)
        for s0 in nb:
            if s0 in seen: continue
            loop = [s0]; seen.add(s0)
            while True:
                nx_ = [k for k in nb[loop[-1]] if k not in seen]
                if not nx_: break
                loop.append(nx_[0]); seen.add(nx_[0])
            L = [Vector(three(me.vertices[i].co)[:2]) for i in loop]; A = sum(a.x * b.y - a.y * b.x for a, b in zip(L, L[1:] + L[:1])); per = sum((a - b).length for a, b in zip(L, L[1:] + L[:1])); cnt = max(6, round(per / .17)); st = per / cnt; d = 0; k = 0
            for a, b in zip(L, L[1:] + L[:1]):
                l = (b - a).length; t_ = (b - a).normalized() if l > 1e-6 else Vector((1, 0)); nrm = Vector((-t_.y, t_.x)) * (1 if A > 0 else -1)
                while k * st < d + l - 1e-6: p = a + t_ * (k * st - d) + nrm * .085; G.lathe((p.x, p.y, front_z), [(.042, 0), (.046, .02), (.036, .055), (0, .072)], 'glow_bulb', 8, rot=(90, 0, 0)); G.lathe((p.x, p.y, front_z), [(.055, 0), (.045, .014)], 'brass', 8, rot=(90, 0, 0)); k += 1
                d += l
        kit(n_, G.done(n_, smooth=40), top=2.2, hang=None)
    G = Geo(); r = random.Random(5); n = 36; q = [(1.5 * (1 + .16 * math.sin(3 * a + 1) + .09 * math.sin(5 * a) + .05 * math.sin(9 * a)) * math.cos(a) * .93, .72 * (1 + .2 * math.sin(2 * a + 2) + .1 * math.sin(7 * a)) * math.sin(a)) for a in [2 * math.pi * i / n for i in range(n)]]; G.poly([(x, .006, -y) for x, y in q], 'glass_puddle', n=(0, 1, 0)); kit('puddle', G.done('puddle'), top=0., hang=None)
    # level crossing
    G = Geo(); G.box((0, .10, 0), (.9, .2, .8), 'concrete', bevel=.02); G.cyl((0, .2, 0), (0, 3.7, 0), .085, 'yellow', 14); [G.cyl((0, .5 + i * .5, 0), (0, .75 + i * .5, 0), .088, 'black', 14, cap=False) for i in range(6)]; [G.box((0, 3.3, .11), (1.5, .24, .04), 'white', rot=(0, 0, a), bevel=.01) for a in (38, -38)]; [G.box((0, 3.3, .135), (1.42, .05, .005), 'red', rot=(0, 0, a)) for a in (38, -38)]
    G.box((0, 2.42, .10), (1.25, .10, .08), 'black')
    for s, m in ((-1, 'glow_l'), (1, 'glow_r')): G.lathe((s * .44, 2.42, .12), [(.30, 0), (.30, .02), (.18, .04)], 'black', 24, rot=(90, 0, 0)); G.lathe((s * .44, 2.42, .15), [(.165, 0), (.15, .05), (.09, .085), (0, .10)], m, 20, rot=(90, 0, 0)); G.lathe((s * .44, 2.42, .14), [(.19, 0), (.20, .22)], 'black', 16, rot=(90, 0, 0), arc=360)
    G.box((0, 1.05, -.02), (.52, .8, .5), 'yellow', bevel=.03); G.cyl((0, 1.15, .22), (0, 1.15, .36), .12, 'greymetal', 14); G.lathe((0, 2.95, .0), [(.16, 0), (.15, .08), (.08, .15), (0, .16)], 'greymetal', 14) if 0 else None; o = kit('crossing', G.done('crossing', smooth=40), hang=None, points=dict(hinge=[0, 1.15, .4])); C = Geo(); x = -.7; k = 0
    C.box((-.55, 1.15, .40), (.5, .32, .14), 'black', bevel=.02); C.cyl((0, 1.15, .33), (0, 1.15, .47), .15, 'greymetal', 14)
    for i in range(10): a, b = .1 + i * .49, .1 + (i + 1) * .49; ra, rb = .062 - .0025 * i, .062 - .0025 * (i + 1); C.cyl((a, 1.15, .40), (b, 1.15, .40), ra, ('yellow', 'black')[i % 2], 10, r2=rb, cap=i in (0, 9))
    [C.box((1.2 + i * 1.25, 1.05, .40), (.10, .12, .06), 'red', bevel=.01) for i in range(3)]; child(C.done('arm', smooth=40), 'arm', o, (0, 1.15, .4))
def dress(): return [('awning_a', (6., 0, 0), 0), ('awning_b', (9.4, 0, 0), 0), ('train', (30, 0, 0), 0), ('chocobox', (46.4, 0, 0), 0), ('cone', (12.4, 0, .4), 0), ('scooter', (15.6, 0, .3), 0), ('umbrella', (49.6, 0, .2), 0), ('pot', (52., 0, 0), 0), ('headphones', (54.4, 0, 0), 0), ('vs_v', (64., 0, 0), 0), ('vs_s', (66.6, 0, 0), 0), ('crossing', (69.6, 0, 0), 0), ('puddle', (72, 0, 1.), 0)]
