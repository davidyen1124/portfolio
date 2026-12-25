"""What falls out of the sky: rooms, furniture, the mover's truck, the search box."""
from kit import *
from houzz_houses import houses, window, door
def merge(G, g, M): off = len(G.v); G.v += [M @ v for v in g.v]; G.f += [[i + off for i in f] for f in g.f]; G.uv += g.uv; G.m += g.m
def at(x, y, z, ry=0, rx=0, rz=0): return Matrix.Translation(V(x, y, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Z') @ Matrix.Rotation(math.radians(rx), 4, 'X') @ Matrix.Rotation(math.radians(-rz), 4, 'Y')
def scan(a, w=None, h=None, tris=2000, px=(512, 0, 0), pos=(0, 0, 0), ry=0, turned=0, node=None, name=None):
    """a Poly Haven model, scaled to width w or height h, its foot at pos"""
    o = ph(a, name or 's_' + a, tris=tris, px=px, node=node)['main']; turned and turn(o, 'y', turned); d = tight([o]); s = w / (d[1][0] - d[0][0]) if w else h / (d[1][1] - d[0][1]); scale(o, s); base(o); o.data.transform(at(*pos, ry=ry)); return o
def jag(n, amp, r): return [r.uniform(-amp, amp) * (1 if i % 2 else .5) for i in range(n)]
def sideplate(G, x, th, y0, y1, zb, zf, mat, r, amp=.16, n=11, side=1, edge=None, hole=None):
    """a sheet standing at x (thickness th towards side), broken along its front edge"""
    ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]; J = jag(n + 1, amp, r); F = [(zf + j, y) for j, y in zip(J, ys)]
    for a, b in zip(F, F[1:]):
        for X, nn in ((x, -side), (x + side * th, side)):
            zs = [(zb, None)]; q = [(X, a[1], zb), (X, a[1], a[0]), (X, b[1], b[0]), (X, b[1], zb)]; G.poly(q, mat, n=(nn, 0, 0))
        G.poly([(x, a[1], a[0]), (x + side * th, a[1], a[0]), (x + side * th, b[1], b[0]), (x, b[1], b[0])], edge or mat, n=(0, 0, 1))
    G.poly([(x, y1, zb), (x, y1, F[-1][0]), (x + side * th, y1, F[-1][0]), (x + side * th, y1, zb)], edge or mat, n=(0, 1, 0))
def flat(G, y, th, x0, x1, zb, zf, mat, r, amp=.14, n=16, up=1, edge=None, rot=False):
    """a level sheet, broken along the front"""
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]; J = jag(n + 1, amp, r); t = MATS[mat]['tile']; uv = (lambda p: (p[2] / t, p[0] / t)) if rot else (lambda p: (p[0] / t, -p[2] / t))
    for i in range(n):
        a, b = (xs[i], zf + J[i]), (xs[i + 1], zf + J[i + 1])
        for yy, nn in ((y, -1), (y + th, 1)): q = [(a[0], yy, zb), (b[0], yy, zb), (b[0], yy, b[1]), (a[0], yy, a[1])]; G.poly(q, mat, [uv(p) for p in q], n=(0, nn, 0))
        G.poly([(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + th, b[1]), (a[0], y + th, a[1])], edge or mat, n=(0, 0, 1))
    for x, s in ((x0, -1), (x1, 1)): G.poly([(x, y, zb), (x, y, zf + J[0 if s < 0 else -1]), (x, y + th, zf + J[0 if s < 0 else -1]), (x, y + th, zb)], edge or mat, n=(s, 0, 0))
def flame(G, x, y, z, h, w, r, vm=1.):
    """a tongue of fire: a flat bent tear that leans and curls to a point; its picture is pale yellow at the root, red at the tip"""
    a, b, ph_ = r.uniform(-.10, .10), r.uniform(.03, .06) * r.choice((-1, 1)), r.uniform(0, 2); n, m = 9, 8; P = []
    for i in range(n + 1): f = i / n; c = (x + a * f * f * h * 2 + b * math.sin(f * 4.2 + ph_) * f ** .8 * (h / .5), y + h * f, z + .02 * math.sin(f * 5)); k = w * (min(1, .55 + 2.2 * f) if f < .2 else 1.) * (1 - f) ** .72; P.append([(c[0] + k * math.cos(math.tau * j / m), c[1], c[2] + k * .42 * math.sin(math.tau * j / m)) for j in range(m)])
    for i in range(n):
        for j in range(m): e = (j + 1) % m; v0, v1 = .02 + .96 * vm * i / n, .02 + .96 * vm * (i + 1) / n; G.poly([P[i][e], P[i][j], P[i + 1][j], P[i + 1][e]][: 4 if i < n - 1 else 3], 'glow_fire', [((j + 1) / m, v0), (j / m, v0), (j / m, v1), ((j + 1) / m, v1)][: 4 if i < n - 1 else 3])
FY, CY, TOP = .42, 3.36, 3.7
def room(G, wall, floor, ext, seed, tiled=0, win=None):
    r = random.Random(seed); X, B, F = 2.62, -1.24, 1.2
    for i in range(12): x = -2.5 + i * .455; l = r.uniform(-.05, .16); G.box((x, .17, (B + F + l) / 2), (.075, .3, F - B + l), 'pine', along=2, rot=(0, r.uniform(-.6, .6), 0)); (i % 3 == 1) and G.box((x + .22, .17, -.2), (.4, .27, .05), 'pine', along=0)
    G.box((0, .17, B + .04), (5.3, .3, .07), 'pine', along=0); flat(G, .32, .045, -2.66, 2.66, B, F + .03, 'ply', r, .1, 18); 
    n = 11 if floor != 'floortile' else 0
    for i in range(n): z = B + (i + .5) * .222; l, m = r.uniform(-.09, .06), r.uniform(-.09, .06); G.box(((m - l) / 2, .394, z), (5.3 + l + m, .05, .216), floor, bevel=.004, along=0)
    if not n: flat(G, .365, .055, -2.64, 2.64, B, F - .03, floor, r, .07, 18, edge='pine')
    if tiled: G.poly([(-X, FY, B), (X, FY, B), (X, FY + tiled, B), (-X, FY + tiled, B)], 'tile', n=(0, 0, 1)); G.poly([(-X, FY + tiled, B), (X, FY + tiled, B), (X, CY, B), (-X, CY, B)], wall, n=(0, 0, 1)); G.box((0, FY + tiled + .02, B + .02), (2 * X, .06, .05), 'white', bevel=.012, along=0)
    else: G.poly([(-X, FY, B), (X, FY, B), (X, CY, B), (-X, CY, B)], wall, n=(0, 0, 1)); G.box((0, FY + .1, B + .015), (2 * X, .2, .03), 'white', along=0); G.box((0, FY + .21, B + .012), (2 * X, .03, .02), 'white', along=0)
    G.box((0, CY - .06, B + .04), (2 * X, .12, .08), 'white', bevel=.03, along=0)
    for s in (-1, 1):
        sideplate(G, s * X, .035, FY, CY, B, F - .1, 'tile' if tiled > 1.5 else wall, r, .15, side=s, edge='gyp'); sideplate(G, s * (X + .13), .025, .3, TOP - .1, B, F - .02, 'ply', r, .13, side=s); sideplate(G, s * (X + .155), .035, .02, TOP - .02, B, F + .02, ext, r, .2, 17, side=s, edge='pine')
        for k in range(5): z = B + .06 + k * .56; l = r.uniform(-.1, .12) if k == 4 else 0; G.box((s * (X + .083), (.35 + TOP - .1 + l) / 2, z), (.09, TOP - .45 + l, .06), 'pine', along=1)
        for k in range(4): G.rbox((s * (X + .085), .75 + .72 * k + r.uniform(-.05, .05), F - .24 + r.uniform(-.06, .08)), (.1, .6, .42), 'insul', .04, 2, rot=(r.uniform(-5, 5), 0, 0))
        G.box((s * (X - .012), FY + .1, -.1), (.024, .2, 2.1), 'white', along=2)
    flat(G, CY, .03, -2.62, 2.62, B, F - .12, 'plaster', r, .16, 20, edge='gyp')
    for i in range(12): x = -2.5 + i * .455; l = r.uniform(-.02, .13); G.box((x, CY + .155, (B + F + l) / 2), (.07, .24, F - B + l), 'pine', along=2); (r.random() < .7) and G.rbox((x + .228, CY + .13, F - .42 + r.uniform(-.1, .14)), (.38, .19, .7), 'insul', .06, 2, rot=(r.uniform(-8, 4), 0, 0))
    z = B
    while z < F + .02: w = min(.2, F + .06 - z); l, m = r.uniform(-.06, .1), r.uniform(-.06, .1); G.box(((m - l) / 2, TOP - .035, z + w / 2), (5.7 + l + m, .07, w - .006), 'pine', bevel=.006, along=0); z += .2
    # a scrap of roof still hangs on at one side, a pipe and wires at the bottom
    s = r.choice((-1, 1)); g = Geo()
    g.box((0, 0, 0), (1.05, .05, 2.3), 'ply', along=2); t = MATS['roof_brown']['tile']; q = [(-.56, .04, 1.18), (.56, .04, 1.25), (.52, .04, -1.15), (-.56, .04, -1.15)]; g.poly(q, 'roof_brown', [(p[2] / t, -p[0] * s / t) for p in q], n=(0, 1, 0)); g.poly([(-.56, .04, 1.18), (.56, .04, 1.25), (.56, .0, 1.25), (-.56, 0, 1.18)], 'dark', n=(0, 0, 1))
    for z in (-.8, 0, .85): g.box((-s * .1, -.09, z), (1.2, .12, .06), 'pine', along=0)
    merge(G, g, at(s * 3.17, TOP - .26, 0, rz=-s * 30)); x = -s * 1.7; G.tube([(x, .4, -.3), (x, .05, -.3), (x, -.22, -.28), (x + .08, -.3, -.2)], .05, 'copper', 8)
    for k in range(3): x = r.uniform(-2, 2); a = r.uniform(-.2, .2); G.tube([(x, .3, .9), (x + a * .3, .1, 1.1), (x + a, -.12 - .1 * k, 1.12), (x + a * 1.4, -.2 - .15 * k, 1.05)], .011, ('dark', 'red', 'yellow_w')[k], 5)
def curtain(G, x, y0, y1, w, z, mat, folds=6, seed=1):
    r = random.Random(seed); n = folds * 4; P = [(x - w / 2 + w * i / n, z + .045 * math.sin(i / n * folds * 2 * math.pi) + r.uniform(-.008, .008)) for i in range(n + 1)]; t = MATS[mat]['tile']; L = 0
    for i, (a, b) in enumerate(zip(P, P[1:])): l = math.dist(a, b); q = [(a[0], y0, a[1]), (b[0], y0, b[1]), (x + (b[0] - x) * .9, y1, b[1]), (x + (a[0] - x) * .9, y1, a[1])]; G.poly(q, mat, [(L / t, y0 / t), ((L + l) / t, y0 / t), ((L + l) / t, y1 / t), (L / t, y1 / t)], n=(0, 0, 1)); L += l
def picture(G, x, y, w, h, z, u, frame='brass'):
    G.poly([(x - w / 2, y - h / 2, z + .03), (x + w / 2, y - h / 2, z + .03), (x + w / 2, y + h / 2, z + .03), (x - w / 2, y + h / 2, z + .03)], 'pics', [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])])
    for a, b, c, d in ((x, y - h / 2 - .03, w + .14, .08), (x, y + h / 2 + .03, w + .14, .08), (x - w / 2 - .03, y, .08, h + .1), (x + w / 2 + .03, y, .08, h + .1)): G.box((a, b, z + .035), (c, d, .06), frame, bevel=.015, skip=((0, 0, -1),))
def tablelamp(G, x, y, z, s=1., mat='brass'): G.lathe((x, y, z), [(.13 * s, 0), (.13 * s, .025 * s), (.05 * s, .06 * s), (.09 * s, .2 * s), (.1 * s, .3 * s), (.03 * s, .42 * s), (.02 * s, .55 * s)], mat, 12); G.lathe((x, y, z), [(.24 * s, .5 * s), (.15 * s, .86 * s)], 'glow_shade', 18); G.lathe((x, y, z), [(.243 * s, .5 * s), (.243 * s, .515 * s)], 'white', 18); G.lathe((x, y, z), [(.153 * s, .85 * s), (.153 * s, .865 * s)], 'white', 18)
def books(G, x0, x1, y, z, h, r, d=.24):
    x = x0
    while x < x1 - .03:
        w = r.uniform(.035, .085); hh = h * r.uniform(.68, .97); a = 0
        if r.random() < .08: x += r.uniform(.05, .2); a = -9
        if x + w > x1: break
        G.box((x + w / 2, y + hh / 2, z), (w - .004, hh, d * r.uniform(.8, 1)), r.choice(('bk_red', 'shut_blue', 'bk_green', 'wood', 'linen', 'dark', 'bk_ochre')), rot=(0, 0, a), skip=((0, -1, 0), (0, 0, -1))); x += w + .002
def living():
    G = Geo(); r = random.Random(4); room(G, 'sage', 'floor', 'clap', 11); B = -1.24
    G.box((-.1, .42 + .75, B + .2), (2., 1.5, .4), 'brick', skip=((0, 0, -1), (0, -1, 0))) if False else None
    for x in (-.93, .73): G.box((x, 1.1, B + .2), (.4, 1.36, .4), 'brick', skip=((0, 0, -1),))
    G.box((-.1, 1.66, B + .2), (1.26, .26, .4), 'brick', skip=((0, 0, -1),)); G.box((-.1, .45, B + .42), (2.3, .07, .85), 'marble', bevel=.015)
    G.poly([(-.73, .45, B + .02), (.53, .45, B + .02), (.53, 1.54, B + .02), (-.73, 1.54, B + .02)], 'dark')
    for i in range(4): G.cyl((-.5 + .02 * i, .55 + .06 * (i % 3), B + .16 + .05 * i), (.3 - .03 * i, .56 + .07 * ((i + 1) % 3), B + .14 + .05 * i), .055, 'timber', 7)
    q = random.Random(3)
    for x, h, w, z, vm in ((-.33, .36, .085, .16, 1), (-.17, .60, .11, .13, 1), (.03, .74, .125, .14, 1), (.2, .52, .1, .12, 1), (.34, .33, .08, .17, 1), (-.25, .30, .07, .22, .55), (-.07, .42, .085, .23, .5), (.11, .36, .08, .22, .5), (.26, .22, .06, .23, .55), (.03, .24, .06, .28, .35)): flame(G, x, .60, B + z + .04, h, w, q, vm)
    for x in (-1.22, 1.02): G.box((x, 1.12, B + .23), (.2, 1.42, .46), 'white', bevel=.02, skip=((0, 0, -1),), along=1)
    G.box((-.1, 1.87, B + .24), (2.66, .16, .5), 'white', bevel=.02, along=0); G.box((-.1, 1.99, B + .27), (2.85, .08, .6), 'white', bevel=.02, along=0); picture(G, -.1, 2.68, 1.25, .85, B, (0, .5, .5, 1))
    for x, u in ((-1.02, 1), (.82, 1)): G.lathe((x, 2.03, B + .28), [(.07, 0), (.02, .04), (.03, .2), (.05, .24), (.02, .25), (.02, .42), (0, .43)], 'brass' if u else 'white', 8)
    # shelf right, window left
    x0, x1 = 1.3, 2.55; G.box(((x0 + x1) / 2, 1.75, B + .02), (x1 - x0, 2.66, .03), 'white')
    for x in (x0, x1): G.box((x, 1.75, B + .19), (.05, 2.66, .38), 'white', along=1)
    for k in range(6): y = .45 + k * .52; G.box(((x0 + x1) / 2, y, B + .19), (x1 - x0, .045, .37), 'white', along=0); (k < 5) and books(G, x0 + .04, x1 - (.04 if k % 2 else .35), y + .022, B + .18, .4, r)
    G.lathe((2.35, 1.515, B + .2), [(.05, 0), (.11, .08), (.08, .2), (.05, .25), (.07, .3)], 'shut_blue', 10); G.lathe((2.35, 2.555, B + .2), [(.09, 0), (.1, .15), (.04, .2)], 'terra', 10)
    window(G, -1.98, 1.35, .95, 1.6, B + .1, (2, 2), .1); curtain(G, -2.4, .5, 3.15, .42, B + .24, 'linen', 5, 1); curtain(G, -1.52, .5, 3.15, .3, B + .24, 'linen', 4, 2); G.cyl((-2.6, 3.16, B + .24), (-1.33, 3.16, B + .24), .025, 'brass', 8)
    G.box((-.1, .428, .45), (2.7, .014, 1.2), 'rug'); 
    for s in (-1, 1):
        for i in range(24): G.box((-.1 + s * 1.38, .427, -.13 + i * .05), (.07, .006, .018), 'linen', rot=(0, r.uniform(-9, 9), 0), skip=((0, -1, 0),))
    G.lathe((1.75, .42, .2), [(.2, 0), (.2, .03), (.03, .06), (.022, 1.72)], 'brass', 12); G.lathe((1.75, .42, .2), [(.34, 1.6), (.2, 2.1)], 'glow_shade', 20); G.lathe((1.75, .42, .2), [(.344, 1.6), (.344, 1.625)], 'white', 20)
    c = scan('mid_century_lounge_chair', h=1.52, tris=4200, px=(512, 256, 0), pos=(-1.75, .425, .25), ry=52); t = scan('side_table_01', h=.8, tris=900, px=(256, 0, 0), pos=(.95, .42, -.12)); m = scan('mantel_clock_01', h=.42, tris=1300, px=(256, 0, 0), pos=(-.1, 2.03, B + .28)); p = scan('potted_plant_01', h=1.35, tris=2600, px=(512, 0, 0), pos=(2.2, .42, .55))
    tea = scan('tea_set_01', w=.42, tris=1200, px=(256, 0, 0), pos=(.95, 1.22, -.12), ry=20)
    kit('room_living', join([G.done('rl'), c, t, m, p, tea]), top=FY, hang=3, dens=.85, points=dict(roof=(0, TOP, 0)), lamps=[((-.1, .95, B + .5), 44, (1, .42, .12), .12), ((1.75, 2.2, .2), 52, (1, .72, .42), .12)])
def bed(name=None):
    G = Geo(); r = random.Random(2); o = scan('GothicBed_01', w=1.75, tris=5200, px=(1024, 0, 0)); return o
def bedroom():
    G = Geo(); r = random.Random(6); room(G, 'bluewall', 'floor', 'clap', 23); B = -1.24; o = scan('GothicBed_01', w=1.95, tris=5200, px=(512, 0, 0), turned=90 if False else 0); d = tight([o]); L = d[1][2] - d[0][2]; scale(o, (1, 2.35 / L, .74)); base(o); o.data.transform(at(-.55, FY, -.03)); 
    ns = scan('ClassicNightstand_01', h=.78, tris=900, px=(256, 0, 0), pos=(-1.98, FY, -.85)); n2 = scan('ClassicNightstand_01', h=.78, tris=900, px=(256, 0, 0), pos=(.86, FY, -.85), name='ns2'); tablelamp(G, -1.98, FY + .78, -.85, .95); tablelamp(G, .86, FY + .78, -.85, .95)
    dr = scan('GothicCommode_01', w=1.15, tris=1800, px=(512, 0, 0), pos=(1.9, FY, -.85)); mi = scan('ornate_mirror_01', h=1.15, tris=1500, px=(256, 0, 128), pos=(1.9, 1.45, B + .1)); picture(G, -.55, 2.72, 1.3, .8, B, (.5, .5, 1, 1)); rq = scan('Ottoman_01', w=.8, tris=800, px=(256, 0, 0), pos=(1.75, FY, .55)) if os.path.exists(f'{PH}/Ottoman_01') else None
    G.box((.2, FY + .008, .75), (3.4, .014, .8), 'rug'); w = scan('wicker_basket_01', w=.62, tris=1300, px=(256, 0, 0), pos=(1.35, FY, .55)); a = scan('ArmChair_01', h=1.35, tris=2200, px=(512, 0, 0), pos=(2.05, FY, .5), ry=-35) if not rq else rq
    window(G, -2.12, 1.45, .62, 1.5, B + .1, (2, 2), .09); G.cyl((-2.58, 3.12, B + .24), (-1.66, 3.12, B + .24), .022, 'brass', 8); curtain(G, -2.45, .55, 3.1, .28, B + .24, 'linen', 4, 3); curtain(G, -1.76, .55, 3.1, .24, B + .24, 'linen', 4, 4)
    kit('room_bed', join([G.done('rb'), o, ns, n2, dr, mi, w, a]), top=FY, hang=3, dens=.85, points=dict(roof=(0, TOP, 0)), lamps=[((-1.98, 1.98, -.8), 30, (1, .7, .4), .1), ((.86, 1.98, -.8), 30, (1, .7, .4), .1)])
def tubgeo(G, x, y, z, L=2.7, W=1.12, H=.9, feet=True, mat='enamel'):
    """claw-foot tub: rolled rim, one end higher (left)"""
    n = 36; prof = [(.62, .0), (.72, .05), (.8, .16), (.88, .36), (.94, .62), (.985, .82), (1.03, .9), (1.045, .93), (1.03, .965), (.985, .965), (.95, .93), (.93, .84), (.87, .55), (.78, .26), (.6, .14), (0, .12)]; R_ = []
    for k, h in prof:
        q = []
        for i in range(n): a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); e = .72; px, pz = math.copysign(abs(c) ** e, c) * L / 2 * (k if k > .7 else k * 1.02), math.copysign(abs(s) ** e, s) * W / 2 * k; lift = .16 * max(0, -c) ** 2 * h; q.append(Vector((x + px, y + .17 + h * (H - .17) + lift, z + pz)))
        R_.append(q)
    for i, (A, C) in enumerate(zip(R_, R_[1:])):
        for k in range(n):
            j = (k + 1) % n; q = [A[j], A[k], C[k], C[j]]; q = q[:3] if prof[i + 1][0] == 0 else q; G.poly(q, mat)
    G.poly(R_[0], mat, n=(0, -1, 0))
    if feet:
        for sx in (-1, 1):
            for sz in (-1, 1): fx, fz = x + sx * L * .3, z + sz * W * .3; G.lathe((fx + sx * .05, y, fz + sz * .05), [(0, 0), (.075, .02), (.085, .07), (.05, .12), (.045, .16)], 'brass', 9); G.tube([(fx + sx * .05, y + .14, fz + sz * .05), (fx + sx * .1, y + .24, fz + sz * .09), (fx + sx * .06, y + .36, fz + sz * .07), (fx, y + .42, fz)], .055, 'brass', 7, r2=.03)
def faucet(G, x, y, z, s=1., mat='chrome'):
    G.lathe((x, y, z), [(.06 * s, 0), (.06 * s, .03 * s), (.03 * s, .05 * s), (.028 * s, .3 * s)], mat, 10); G.tube([(x, y + .28 * s, z)] + [(x, y + .3 * s + .13 * s * math.sin(a), z + .13 * s - .13 * s * math.cos(a)) for a in (.3, .8, 1.3, 1.8, 2.3, 2.8, 3.14)] + [(x, y + .22 * s, z + .26 * s)], .024 * s, mat, 9)
    for k in (-1, 1): G.lathe((x + k * .16 * s, y, z), [(.04 * s, 0), (.02 * s, .04 * s), (.02 * s, .1 * s), (.035 * s, .11 * s), (0, .13 * s)], mat, 8); G.box((x + k * .16 * s, y + .12 * s, z), (.13 * s, .02 * s, .025 * s), mat, bevel=.006)
def toilet(G, x, y, z):
    G.lathe((x, y, z + .18), [(.2, 0), (.2, .04), (.13, .12), (.13, .28), (.26, .5), (.29, .58), (.29, .6), (.22, .6), (.18, .5), (0, .42)], 'enamel', 18, sz=1.25); G.lathe((x, y + .605, z + .18), [(.2, .0), (.295, .0), (.295, .03), (.2, .03)], 'white', 18, sz=1.25); G.rbox((x, y + .92, z - .22), (.66, .6, .26), 'enamel', .05, 3); G.rbox((x, y + 1.24, z - .22), (.72, .06, .3), 'enamel', .02, 2); G.rbox((x, y + .92, z - .02), (.52, .62, .04), 'white', .02, 2, rot=(-8, 0, 0)); G.box((x - .24, y + 1.1, z - .08), (.1, .03, .03), 'chrome')
def bathroom():
    G = Geo(); r = random.Random(8); room(G, 'plaster', 'floortile', 'clap', 37, tiled=1.75); B = -1.24; tubgeo(G, -1.35, FY, -.45, 2.2, .98, .88); faucet(G, -.38, FY + .86, -.45, .9, 'brass'); toilet(G, .5, FY, B + .42)
    G.lathe((1.75, FY, B + .42), [(.2, 0), (.17, .06), (.1, .12), (.1, .85), (.16, .95)], 'enamel', 16); G.rbox((1.75, FY + 1.06, B + .42), (1.05, .2, .72), 'enamel', .08, 3); G.poly([(1.4, FY + 1.163, B + .66), (2.1, FY + 1.163, B + .66), (2.02, FY + 1.163, B + .3), (1.48, FY + 1.163, B + .3)], 'chrome', n=(0, 1, 0)); faucet(G, 1.75, FY + 1.16, B + .22, .8, 'brass')
    mi = scan('ornate_mirror_01', h=1.25, tris=1500, px=(256, 0, 128), pos=(1.75, 1.9, B + .08), name='mir2'); G.lathe((1.05, 2.75, B + .16), [(.09, -.12), (.12, .12)], 'glow_shade', 12); G.lathe((2.45, 2.75, B + .16), [(.09, -.12), (.12, .12)], 'glow_shade', 12)
    for x in (1.05, 2.45): G.box((x, 2.6, B + .07), (.05, .06, .15), 'brass')
    window(G, -1.35, 2.3, 1.2, .82, B + .08, (3, 1), .09, sash=False); G.box((-.0, 1.72, B + .1), (.72, .025, .03), 'chrome'); G.box((0, 1.42, B + .115), (.55, .62, .035), 'quilt', bevel=.01); G.box((.45, .43, .6), (1.3, .022, .62), 'quilt'); pl = scan('potted_plant_04', h=.62, tris=1500, px=(256, 0, 0), pos=(2.3, FY, .35)); 
    G.box((-2.35, 2.05, B + .14), (.5, .035, .25), 'wood'); [G.lathe((-2.5 + i * .13, 2.07, B + .14), [(.04, 0), (.045, .13), (.02, .16), (.02, .2)], m, 8) for i, m in enumerate(('bk_green', 'white', 'terra'))]
    kit('room_bath', join([G.done('rba'), mi, pl]), top=FY, hang=3, dens=.85, points=dict(roof=(0, TOP, 0)), lamps=[((1.05, 2.75, B + .45), 24, (1, .8, .56), .08), ((2.45, 2.75, B + .45), 24, (1, .8, .56), .08)])
def cabinet(G, x0, x1, y0, y1, zf, d, mat, n, drawers=(), knob='brass'):
    G.box(((x0 + x1) / 2, (y0 + y1) / 2, zf - d / 2), (x1 - x0, y1 - y0, d), mat, along=1); w = (x1 - x0) / n
    for i in range(n):
        cx = x0 + (i + .5) * w; P = [(y0 + .02 + (y1 - y0 - .04) * k / 3, (y1 - y0 - .04) / 3) for k in range(3)] if i in drawers else [(y0 + .02, y1 - y0 - .04)]
        for y, h in P:
            t = min(.07, h * .24)
            for q in ((cx, y + t / 2, w - .03, t), (cx, y + h - t / 2 - .015, w - .03, t), (cx - w / 2 + .015 + t / 2, y + h / 2, t, h - .02), (cx + w / 2 - .015 - t / 2, y + h / 2, t, h - .02)): G.box((q[0], q[1], zf + .014), (q[2], q[3], .028), mat, bevel=.005, skip=((0, 0, -1),), along=0 if q[2] > q[3] else 1)
            if i in drawers: G.box((cx, y + h / 2, zf + .05), (.2, .022, .02), knob, bevel=.006); [G.box((cx + s * .085, y + h / 2, zf + .03), (.018, .018, .05), knob) for s in (-1, 1)]
            else: G.lathe((cx + (w * .36 if i % 2 == 0 else -w * .36), y + h * (.8 if y0 < 1.5 else .15), zf + .02), [(.012, 0), (.012, .02), (.03, .03), (.028, .05), (0, .058)], knob, 8, rot=(90, 0, 0))
def fridgegeo(G, x, y, z, w=1.35, h=2.8, d=1.15, mat='enamel_mint'):
    G.rbox((x, y + h * .36 + .06, z), (w, h * .72, d), mat, .13, 4); G.rbox((x, y + h * .87, z), (w, h * .255, d), mat, .13, 4); G.box((x, y + .06, z - .03), (w * .9, .12, d * .9), 'dark'); G.box((x, y + h * .73 + .04, z - .02), (w * .97, .05, d * .96), 'dark')
    for yy, l in ((y + h * .6, .42), (y + h * .84, .28)): xx = x - w * .38; G.tube([(xx, yy - l / 2, z + d / 2), (xx, yy - l / 2 + .03, z + d / 2 + .07), (xx, yy + l / 2 - .03, z + d / 2 + .07), (xx, yy + l / 2, z + d / 2)], .022, 'chrome', 8)
    G.box((x + w * .22, y + h * .9, z + d / 2 + .006), (.36, .035, .015), 'chrome', bevel=.006)
    for i, (a, b, c, m) in enumerate(((.1, .5, 6, 'linen'), (.25, .36, -8, 'bk_ochre'), (-.02, .33, 4, 'shut_blue'))): G.box((x + a, y + h * b + .1, z + d / 2 + .008), (.17, .22, .006), m, rot=(0, 0, c)); G.box((x + a, y + h * b + .2, z + d / 2 + .014), (.03, .03, .012), 'red')
def kitchen():
    G = Geo(); r = random.Random(12); room(G, 'cream', 'floor', 'clap', 51, tiled=0); B = -1.24; G.poly([(-2.6, 1.55, B + .006), (2.6, 1.55, B + .006), (2.6, 2.15, B + .006), (-2.6, 2.15, B + .006)], 'tile', n=(0, 0, 1))
    cabinet(G, -2.55, -.72, FY + .1, 1.42, B + .82, .8, 'cab', 3, (0,)); G.box((-1.64, FY + .05, B + .36), (1.8, .1, .7), 'dark'); cabinet(G, .55, 1.25, FY + .1, 1.42, B + .82, .8, 'cab', 1, (0,)); G.box((.9, FY + .05, B + .36), (.7, .1, .7), 'dark'); G.box((-1.62, 1.46, B + .43), (1.92, .08, .88), 'marble', bevel=.014, along=0); G.box((.9, 1.46, B + .43), (.72, .08, .88), 'marble', bevel=.014, along=0)
    cabinet(G, -2.55, -.72, 2.2, 3.2, B + .45, .44, 'cab', 3); cabinet(G, .55, 1.25, 2.2, 3.2, B + .45, .44, 'cab', 2); st = scan('electric_stove', h=1.12, tris=2600, px=(512, 0, 128), pos=(-.08, FY, B + .47)); d = tight([st]); G.rbox((-.08, 2.55, B + .33), (1.05, .28, .62), 'chrome', .03, 2); G.box((-.08, 2.98, B + .2), (.5, .6, .36), 'chrome'); fridgegeo(G, 1.92, FY, B + .56, 1.1, 2.35, 1.0)
    faucet(G, -1.65, 1.5, B + .16, .95); G.box((-1.65, 1.502, B + .48), (.7, .006, .44), 'chrome'); G.lathe((-2.25, 1.5, B + .4), [(.1, 0), (.14, .1), (.12, .22), (.06, .26)], 'terra', 12); G.lathe((-1.1, 1.5, B + .3), [(.02, 0), (.2, .1), (.22, .12)], 'shut_blue', 14)
    ap = [scan('food_apple_01', w=.13, tris=260, px=(128, 0, 0), pos=(-1.1 + dx, 1.56 + dy, B + .3 + dz), ry=40 * i, name=f'ap{i}') for i, (dx, dy, dz) in enumerate(((-.08, 0, .03), (.07, 0, .06), (0, .0, -.08), (.0, .08, .02)))]
    for i in range(4): G.lathe((.7 + i * .13, 2.2 - .34, B + .1), [(.055, 0), (.06, .16), (.055, .18)], ('bk_red', 'linen', 'bk_ochre', 'terra')[i], 10)
    G.box((.95, 1.84, B + .1), (.8, .03, .18), 'wood'); pt = scan('brass_pot_02', w=.42, tris=900, px=(256, 0, 0), pos=(.1, FY + 1.13, B + .5)) if os.path.exists(f'{PH}/brass_pot_02') else None; G.lathe((-.1, 3.33, .3), [(.02, -.75), (.02, 0)], 'dark', 6); G.lathe((-.1, 2.35, .3), [(.3, 0), (.26, .12), (.1, .24), (.03, .3)], 'enamel_mint', 16); G.lathe((-.1, 2.36, .3), [(0, 0), (.27, 0)], 'glow_shade', 16)
    kit('room_kitchen', join([G.done('rk'), st, *ap, pt]), top=FY, hang=3, dens=.85, points=dict(roof=(0, TOP, 0)), lamps=[((-.1, 2.2, .3), 70, (1, .78, .5), .14)])
def island():
    G = Geo(); y = 1.0; 
    for s, zz in ((1, .56), ): cabinet(G, -1.2, 1.2, .1, y, zz, 1.12, 'cab_wood', 4, (1, 2))
    G.box((0, .05, 0), (2.3, .1, 1.0), 'dark'); 
    for x in (-1.24, 1.24): 
        for z in (-.52, .52): G.box((x, .52, z), (.13, 1.04, .13), 'cab_wood', bevel=.015, along=1)
    for x, s in ((-1.205, -1), (1.205, 1)): G.box((x, .55, 0), (.03, .74, .72), 'cab_wood', bevel=.012, along=1)
    # stone top with a sink let into it, at the right end behind
    a, b, c, d = .35, 1.0, -.42, .08; t0, t1 = y, 1.1
    for q in ((-1.3, a, -.675, .675), (b, 1.3, -.675, .675), (a, b, d, .675), (a, b, -.675, c)): x0, x1, z0, z1 = q; G.box(((x0 + x1) / 2, (t0 + t1) / 2, (z0 + z1) / 2), (x1 - x0, t1 - t0, z1 - z0), 'marble', along=0)
    G.poly([(a, .85, c), (b, .85, c), (b, .85, d), (a, .85, d)], 'chrome', n=(0, 1, 0)); [G.poly(p, 'chrome', n=n) for p, n in (([(a, .85, c), (a, 1.1, c), (a, 1.1, d), (a, .85, d)], (1, 0, 0)), ([(b, .85, c), (b, 1.1, c), (b, 1.1, d), (b, .85, d)], (-1, 0, 0)), ([(a, .85, c), (b, .85, c), (b, 1.1, c), (a, 1.1, c)], (0, 0, 1)))]; faucet(G, .68, 1.1, -.55, 1.15)
    kit('island', G.done('island'), top=1.1, hang=2, points=dict(tap=(.68, 1.35, -.25)))
def chandelier():
    o = ph('Chandelier_03', 'chandelier', tris=9000, px=(512, 0, 128))['main']; d = tight([o]); scale(o, 1.55 / (d[1][0] - d[0][0])); d = tight([o]); H = d[1][1] - d[0][1]; o.data.transform(at(-(d[0][0] + d[1][0]) / 2, -d[1][1], -(d[0][2] + d[1][2]) / 2)); G = Geo(); r = random.Random(3); W = .77
    def drop(x, y, z, l=.07, w=.018): G.lathe((x, y - l, z), [(0, 0), (w, l * .35), (0, l)], 'crystal', 4)
    yb = -H * .80
    for ring, (rad, y, n) in enumerate(((.70, -H + .36, 26), (.42, -H + .22, 16), (.2, -H + .1, 9))):
        for i in range(n): a = i / n * 2 * math.pi; drop(rad * math.cos(a), y, rad * math.sin(a), r.uniform(.08, .13), .021)
    for i in range(8):       # swags
        a, b = i / 8 * 2 * math.pi, (i + 1) / 8 * 2 * math.pi
        for k in range(9): t = k / 8; q = a + (b - a) * t; s = 1 - .13 * math.sin(math.pi * t); G.lathe((.7 * s * math.cos(q), -H + .47 - .13 * math.sin(math.pi * t), .7 * s * math.sin(q)), [(0, -.016), (.014, 0), (0, .016)], 'crystal', 5)
        for k in range(12): t = k / 11; R_ = .66 * t ** 1.5 + .06; G.lathe((R_ * math.cos(a), -H * .5 - (H * .5 - .5) * t ** .6, R_ * math.sin(a)), [(0, -.015), (.013, 0), (0, .015)], 'crystal', 5)
    # flames, and a ring for a tail to grab
    for i in range(24): a = 2 * math.pi * i / 24; b = 2 * math.pi * (i + 1) / 24; G.cyl((.16 * math.cos(a), -H - .16 + .16 * math.sin(a), 0), (.16 * math.cos(b), -H - .16 + .16 * math.sin(b), 0), .022, 'brass', 7, cap=False)
    j = join([o, G.done('cr')]); kit('chandelier', j, hang=2.5, points=dict(hook=(0, round(-H - .32, 3), 0)), lamps=[((0, -H + .75, 0), 26, (1, .76, .46), .3)])
def lampshade():
    G = Geo(); n = 44; R0, R1, H = .5, .3, .62
    def ring(y, R): return [(R * (1 + (.012 if i % 2 else -.012)) * math.cos(2 * math.pi * i / n), y, R * (1 + (.012 if i % 2 else -.012)) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    P = [ring(0, R0), ring(.2, R0 - .075), ring(.42, R0 - .148), ring(H, R1)]
    for a, (A, B_) in enumerate(zip(P, P[1:])):
        for i in range(n): j = (i + 1) % n; q = [A[j], A[i], B_[i], B_[j]]; uv = [((i + 1) / n * 6, a * .5), (i / n * 6, a * .5), (i / n * 6, a * .5 + .5), ((i + 1) / n * 6, a * .5 + .5)]; G.poly(q, 'shade', uv); G.poly([(p[0] * .985, p[1], p[2] * .985) for p in q][::-1], 'shade', uv[::-1])
    for y, R in ((.01, R0 + .008), (H - .012, R1 + .008)): G.lathe((0, y, 0), [(R, -.022), (R + .008, 0), (R, .022)], 'brass_cloth', n)
    r = random.Random(1)
    for i in range(120): a = 2 * math.pi * i / 120; x, z = R0 * math.cos(a), R0 * math.sin(a); l = r.uniform(.085, .1); e = r.uniform(-.006, .006); t = (-math.sin(a) * .010, math.cos(a) * .010); G.poly([(x - t[0], -.01, z - t[1]), (x + t[0], -.01, z + t[1]), (x + t[0] + e, -l, z + t[1]), (x - t[0] + e, -l, z - t[1])], 'brass_cloth', n=(x, 0, z))
    o = G.done('lampshade', smooth=20); o.data.transform(at(0, .1, 0)); kit('lampshade', o, hang=2)
def piano():
    G = Geo(); m = 'lacquer'; G.box((0, 1.05, -.28), (2.35, 2.0, .5), m, bevel=.02, along=1); G.box((0, 2.09, -.24), (2.5, .07, .66), m, bevel=.02, along=0); G.box((0, 1.02, .22), (2.35, .1, .62), m, bevel=.02, along=0)
    for x in (-1.12, 1.12): G.box((x, .53, .3), (.14, .98, .44), m, bevel=.025, along=1); G.box((x, 1.18, .2), (.12, .28, .62), m, bevel=.03, along=2); G.box((x, .07, .24), (.16, .14, .78), m, bevel=.03, along=2)
    G.box((0, 1.12, .2), (2.12, .1, .5), 'dark'); n = 36; w = 2.08 / n
    for i in range(n): G.box((-1.04 + (i + .5) * w, 1.18, .26), (w - .005, .05, .4), 'ivory', skip=((0, -1, 0), (0, 0, -1)))
    for i in range(n - 1):
        if i % 7 not in (2, 6): G.box((-1.04 + (i + 1) * w, 1.215, .17), (w * .55, .05, .24), 'dark', skip=((0, -1, 0),))
    G.box((0, 1.36, -.02), (2.1, .3, .03), m, rot=(-14, 0, 0), along=0); G.box((0, 1.6, .05), (1.1, .42, .02), 'linen', rot=(-12, 0, 0)); G.box((0, 1.4, .08), (1.5, .03, .09), m)
    for a, b in ((-.78, .62), (0, .72), (.78, .62)): G.box((a, 1.62 if a else 1.62, -.02), (b, .5, .02), m, bevel=.008, along=1); G.box((a, .52, -.015), (b, .72, .02), m, bevel=.008, along=1)
    for x in (-.14, 0, .14): G.box((x, .13, .08), (.07, .025, .22), 'brass', bevel=.008)
    for x in (-.8, .8): G.lathe((x, 2.12, -.24), [(.08, 0), (.02, .04), (.03, .16), (.055, .19), (.02, .2), (.02, .36), (0, .37)], 'brass', 9)
    kit('piano', G.done('piano'), top=2.12, hang=0 if False else None)
def boxgeo(w, h, d, r, tape=True):
    G = Geo(); a = .012; V8 = lambda s: None; G.rbox((0, h / 2, 0), (w, h, d), 'cardboard', .018, 2, puff=.022); G.poly([(-.07, h + .024, d / 2 + .0), (.07, h + .024, d / 2 + .0), (.07, h + .024, -d / 2), (-.07, h + .024, -d / 2)], 'tape', n=(0, 1, 0)); G.poly([(-.07, h - .24, d / 2 + .024), (.07, h - .24, d / 2 + .024), (.07, h + .024, d / 2 + .006), (-.07, h + .024, d / 2 + .006)], 'tape', n=(0, 0, 1)); G.box((w * .27, h * .62, d / 2 + .02), (w * .22, .1, .012), 'dark', bevel=.0); return G
def truck():
    G = Geo(); W = 2.3; Z = W / 2; x0, x1 = -3.5, 1.55; b, t = .95, 3.4        # drives to the right: cargo box behind (left), cab at the right
    G.rbox(((x0 + x1) / 2, (b + t) / 2, 0), (x1 - x0, t - b, W), 'paintw', .05, 2)
    for i in range(12): x = x0 + .2 + i * .422; G.box((x, (b + t) / 2, Z + .006), (.045, t - b - .3, .02), 'paintw', skip=((0, 0, -1),))
    for y in (b + .06, t - .06): G.box(((x0 + x1) / 2, y, Z + .012), (x1 - x0, .12, .04), 'steel', along=0); 
    for x in (x0 + .04, x1 - .04): G.box((x, (b + t) / 2, Z + .012), (.09, t - b, .04), 'steel', along=1)
    G.box(((x0 + x1) / 2, t + .0, 0), (x1 - x0, .03, W), 'paintw'); G.box((-.9, .78, 0), (5.2, .2, 1.1), 'dark', along=0); G.box((-2.9, .62, Z - .12), (1., .3, .06), 'dark'); G.box((-3.5, .55, 0), (.12, .16, W), 'steel')
    # cab: side outline pushed through
    P = [(1.62, .62), (3.38, .62), (3.5, .75), (3.5, 1.45), (3.38, 1.62), (2.98, 1.74), (2.62, 2.72), (2.45, 2.82), (1.62, 2.82)]; G.prism([(x, y) for x, y in P], -Z + .08, Z - .08, 'paintw', side='paintw')
    w = [(1.98, 1.72), (2.86, 1.72), (2.52, 2.62), (1.98, 2.62)]; G.prism(w, Z - .09, Z - .068, 'window2'); G.prism([(1.9, 1.66), (1.98, 1.72), (1.98, 2.62), (1.9, 2.68)], Z - .1, Z - .055, 'dark'); G.prism([(1.9, 1.62), (2.96, 1.62), (2.86, 1.72), (1.98, 1.72)], Z - .1, Z - .055, 'dark'); G.prism([(2.86, 1.72), (2.96, 1.68), (2.6, 2.7), (2.52, 2.62)], Z - .1, Z - .055, 'dark'); G.prism([(1.98, 2.62), (2.52, 2.62), (2.6, 2.7), (1.9, 2.7)], Z - .1, Z - .055, 'dark')
    G.poly([(2.99, 1.78, -.95), (2.99, 1.78, .95), (2.655, 2.68, .95), (2.655, 2.68, -.95)], 'window2', n=(1, .4, 0)); G.box((1.88, 1.7, Z - .078), (.016, 2.0, .012), 'dark'); G.box((2.95, 1.2, Z - .078), (.016, .95, .012), 'dark'); G.box((2.12, 1.5, Z - .06), (.2, .045, .04), 'chrome', bevel=.01); G.box((3.05, 1.98, Z + .16), (.07, .42, .2), 'dark', bevel=.02); G.tube([(2.9, 1.75, Z - .1), (3.02, 1.85, Z + .12)], .02, 'dark', 6)
    G.box((3.5, .62, 0), (.16, .26, W - .1), 'steel', bevel=.03); G.box((3.515, 1.12, 0), (.03, .34, 1.1), 'dark'); [G.lathe((3.49, 1.12, s * .82), [(.16, 0), (.15, .03), (0, .05)], 'glow_lamp', 14, rot=(0, 0, -90)) for s in (-1, 1)]; G.box((3.3, 1.12, Z - .07), (.22, .12, .02), 'amber', bevel=.01); G.box((-3.4, 1.1, Z + .015), (.12, .12, .02), 'red')
    for x in (2.55, -2.05):
        g = Geo(); g.lathe((x, .52, Z - .3), [(.3, 0), (.48, .0), (.52, .05), (.52, .22), (.48, .27), (.3, .27)], 'tyre', 26, rot=(90, 0, 0)); g.lathe((x, .52, Z - .3), [(.3, .25), (.28, .2), (.2, .17), (.16, .22), (.1, .26), (0, .27)], 'paintw', 20, rot=(90, 0, 0)); [g.lathe((x + .19 * math.cos(a), .52 + .19 * math.sin(a), Z - .13), [(.022, 0), (.022, .035), (0, .035)], 'steel', 6, rot=(90, 0, 0)) for a in [k * math.pi / 3 for k in range(6)]]; G.v, G.f, G.uv, G.m = (lambda o: (G.v + g.v, G.f + [[i + o for i in f] for f in g.f], G.uv + g.uv, G.m + g.m))(len(G.v))
        G.prism([(x + .66 * math.cos(math.pi * k / 12), .56 + .62 * math.sin(math.pi * k / 12)) for k in range(13)], Z - .34, Z - .055 if x > 0 else Z - .16, 'dark')
    tr = G.done('truck'); kit('truck', tr, top=3.415, dens=.8, points=dict(back=(-3.5, .95, 0)))
    g = Geo(); L = 3.0; g.box((-L / 2, 0, 0), (L, .06, 1.5), 'steel', along=0, bevel=.01); [g.box((-L / 2, .02, s * .73), (L, .1, .05), 'steel', along=0) for s in (-1, 1)]; [g.box((-.15 - i * .2, .036, 0), (.03, .014, 1.35), 'steel') for i in range(14)]
    child(place(g.done('ramp'), (-3.55, .9, 0), 17), 'ramp', tr, (-3.55, .9, 0))
def place(o, p, rz): o.data.transform(at(*p, rz=rz)); return o
def search():
    G = Geo(); W, H = 6.4, 1.3; n = 14
    def cap(w, h, z0, z1, mat, side=None, cx=0, cy=H / 2): r = h / 2; G.prism([(cx + w / 2 - r + r * math.cos(a), cy + r * math.sin(a)) for a in [-math.pi / 2 + math.pi * i / n for i in range(n + 1)]] + [(cx - w / 2 + r - r * math.cos(a), cy - r * math.sin(a)) for a in [-math.pi / 2 + math.pi * i / n for i in range(n + 1)]], z0, z1, mat, side=side)
    cap(W, H, -.175, .1, 'steel'); cap(W - .06, H - .06, .1, .13, 'frame_blue'); cap(W - .16, H - .16, .12, .165, 'paintw'); a, b, c, d = -2.55, 1.75, .27, 1.03; G.poly([(a, c, .168), (b, c, .168), (b, d, .168), (a, d, .168)], 'print_search', [(0, 0), (1, 0), (1, 1), (0, 1)])
    x = 2.5; G.lathe((x, H / 2, .15), [(.5, 0), (.5, .1), (.46, .14), (0, .15)], 'frame_blue', 30, rot=(90, 0, 0)); R_ = .17; [G.cyl((x - .05 + R_ * math.cos(p), H / 2 + .05 + R_ * math.sin(p), .33), (x - .05 + R_ * math.cos(q), H / 2 + .05 + R_ * math.sin(q), .33), .034, 'paintw', 7, cap=False) for p, q in [(2 * math.pi * i / 20, 2 * math.pi * (i + 1) / 20) for i in range(20)]]; G.cyl((x + .08, H / 2 - .08, .33), (x + .25, H / 2 - .25, .33), .045, 'paintw', 9)
    for s in (-1, 1): G.tube([(s * 2.1, H - .02, -.05), (s * 2.1, H + .12, -.05), (s * 2.1, H + .2, -.05)], .03, 'steel', 8); [G.cyl((s * 2.1 + .09 * math.cos(p), H + .27 + .09 * math.sin(p), -.05), (s * 2.1 + .09 * math.cos(q), H + .27 + .09 * math.sin(q), -.05), .022, 'steel', 6, cap=False) for p, q in [(2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12) for i in range(12)]]
    kit('search', G.done('search'), top=1.3, hang=2.5)
def lever():
    G = Geo(); G.box((0, .06, 0), (1.5, .12, .8), 'steel', bevel=.03); G.poly([(-.66, .123, .34), (.66, .123, .34), (.66, .123, -.34), (-.66, .123, -.34)], 'plate', [(0, 0), (1, 0), (1, 1), (0, 1)]); 
    for s in (-1, 1):
        for q in (-1, 1): G.lathe((s * .67, .12, q * .33), [(.04, 0), (.04, .02), (.02, .035), (0, .036)], 'chrome', 8)
        G.prism([(-.24, .12), (.24, .12), (.2, .34), (.09, .48), (-.09, .48), (-.2, .34)], s * .12 - .025, s * .12 + .025, 'steel', back=True)
    G.cyl((0, .38, -.19), (0, .38, .19), .06, 'chrome', 14); o = G.done('lever'); kit('lever', o, points=dict(a=(-.45, .13, .2), b=(.45, .13, .2))); g = Geo(); g.lathe((0, .38, 0), [(.075, -.02), (.075, .1), (.05, .16), (.038, .2), (.032, 1.08), (.05, 1.1), (.05, 1.13)], 'chrome', 14); g.lathe((0, 1.5, 0), [(.145 * math.sin(math.pi * k / 10), .14 - .145 * math.cos(math.pi * k / 10)) for k in range(1, 10)] + [(0, .285)], 'red', 22); child(g.done('arm'), 'arm', o, (0, .38, 0))
def photo():
    G = Geo(); W, H, y = 4.6, 3.2, .75; G.poly([(-W / 2 + .1, y + .1, .0), (W / 2 - .1, y + .1, .0), (W / 2 - .1, y + H - .1, .0), (-W / 2 + .1, y + H - .1, .0)], 'print_photo', [(0, 0), (1, 0), (1, 1), (0, 1)]); 
    for a, b, c, d in ((0, y + .08, W + .16, .22), (0, y + H - .08, W + .16, .22)): G.box((a, b, .03), (c, d, .14), 'wood', bevel=.035, along=0)
    for x in (-W / 2 + .03, W / 2 - .03): G.box((x, y + H / 2, .03), (.22, H - .1, .13), 'wood', bevel=.035, along=1)
    G.box((0, y + H / 2, -.06), (W - .1, H - .1, .05), 'ply'); 
    for x in (-1.5, 1.5): G.box((x, 1.9, -.14), (.16, 3.9, .12), 'pine', bevel=.012, along=1); G.tube([(x, 2.6, -.2), (x, .02, -.95)], .06, 'pine', 6); G.box((x, .06, -.5), (.18, .12, 1.3), 'pine', bevel=.012, along=2)
    kit('photo', G.done('photo'), top=3.98)
def mats():
    S_ = surf
    S_('clap', 2.2, .6, tex='clap_cream'); MATS.setdefault('clapw', MATS['clap']); S_('clap_pink', 2.2, .6); S_('shake', 2.6, .85); S_('brick', 1.5, .85); S_('roof_grey', 3., .85); S_('roof_brown', 3., .85); S_('stucco', 2, .9, px=(512, 0, 0)); S_('timber', 1, .8, px=(512, 0, 0)); S_('window', 1, .08, px=(512, 0, 0)); S_('window2', 1, .08, col=(.03, .036, .042)); S_('shut_blue', 1, .5, col=(.05, .10, .2)); S_('shut_red', 1, .45, col=(.30, .03, .025)); S_('terra', 1, .85, col=(.42, .16, .08)); S_('brass', 1, .3, col=(.6, .40, .15), metal=1); S_('chrome', 1, .12, col=(.75, .76, .78), metal=1); S_('glass', 1, .03, col=(.8, .9, .9)); S_('glow_lamp', 1, .5, col=(1, .86, .62)); S_('glow_shade', 1, .8, col=(1, .74, .42)); S_('glow_fire', 1, 1, tex='fire', px=(128, 0, 0))
    S_('plaster', 2, .9, px=(256, 0, 0)); S_('sage', 1, .9, col=(.30, .36, .27)); S_('bluewall', 1, .9, col=(.27, .36, .46)); S_('cream', 1, .9, col=(.62, .52, .36)); S_('gyp', 1, .95, col=(.72, .70, .66)); S_('floor', 2, .45); S_('floortile', 1, .3, px=(512, 0, 0)); S_('tile', .9, .15, px=(512, 0, 0)); S_('pine', 1.6, .8, px=(512, 0, 0)); S_('ply', 1.5, .85, px=(256, 0, 0)); S_('wood', 1.2, .4, px=(512, 0, 0)); S_('marble', 1.6, .14, px=(512, 0, 0)); S_('linen', .5, .95, px=(256, 0, 0)); S_('quilt', .5, .95, px=(256, 0, 0)); S_('rug', 1.35, .95, tex='rug', px=(512, 0, 0)); S_('insul', .5, 1, px=(256, 0, 0)); S_('cardboard', 1.4, .9, px=(256, 0, 0)); S_('tape', 1, .3, col=(.42, .27, .12)); S_('copper', 1, .35, col=(.6, .26, .13), metal=1); S_('yellow_w', 1, .5, col=(.75, .55, .08)); S_('pics', 1, .5, px=(512, 0, 0))
    S_('bk_red', 1, .7, col=(.28, .045, .035)); S_('bk_green', 1, .7, col=(.05, .13, .07)); S_('bk_ochre', 1, .7, col=(.5, .30, .08)); S_('enamel', 1, .08, col=(.80, .79, .76)); S_('enamel_mint', 1, .12, col=(.33, .56, .50)); S_('cab', 1, .5, col=(.20, .30, .28)); S_('cab_wood', 1.2, .4, tex='wood', px=(512, 0, 0)); S_('crystal', 1, .02, col=(.86, .9, .95)); S_('shade', .5, .9, tex='linen', px=(256, 0, 0)); S_('brass_cloth', 1, .7, col=(.62, .42, .16)); S_('lacquer', 1, .12, col=(.035, .014, .009)); S_('ivory', 1, .25, col=(.78, .74, .62)); S_('paintw', 1, .25, col=(.80, .80, .78)); S_('tyre', 1, .9, col=(.02, .02, .02)); S_('amber', 1, .2, col=(.8, .28, .02)); S_('frame_blue', 1, .3, col=(.03, .16, .42)); S_('plate', 1, .4, px=(512, 0, 0)); S_('print_search', 1, .5, col=(.8, .8, .8)); S_('print_photo', 1, .4, col=(.6, .6, .6))
def kits():
    mats(); houses(); living(); bedroom(); bathroom(); kitchen(); island(); chandelier(); lampshade(); piano(); truck(); search(); lever(); photo()
    s = scan('sofa_02', w=3.2, tris=2600, px=(1024, 256, 0)); retint(s, 'velvet_sofa'); kit('sofa', s, top=.78, points=dict(seat=(0, .78, .2), back=(0, 1.25, -.35)))
    G = Geo(); tubgeo(G, 0, 0, 0, 2.7, 1.2, 1.12); faucet(G, 1.05, 1.06, 0, 1.15, 'brass'); [G.box((-.35, y, z), (.55, h, .022), 'quilt', bevel=.005) for y, z, h in ((.86, .635, .5),)]; G.box((-.35, 1.13, .56), (.55, .022, .17), 'quilt', bevel=.005); kit('tub', G.done('tub'), top=.3, points=dict(rim=(0, 1.1, 0)))
    G = Geo(); fridgegeo(G, 0, 0, 0); kit('fridge', G.done('fridge'), top=2.8); s = scan('electric_stove', h=1.4, tris=3200, px=(512, 0, 128), name='stove'); kit('stove', s, top=1.4); s = scan('vintage_wooden_drawer_01', w=1.9, tris=2200, px=(512, 0, 128), name='dresser'); kit('dresser', s, top=round(tight([s])[1][1], 3)); s = scan('GothicBed_01', w=2.3, tris=5200, px=(512, 0, 0), name='bed'); kit('bed', s, top=1.0)
    s = scan('cardboard_box_01', w=1.05, tris=1200, px=(512, 0, 0), name='box_a'); kit('box_a', s, top=round(tight([s])[1][1], 3)); kit('box_b', boxgeo(1.25, .78, .9, random.Random(1)).done('box_b'), top=.8)
    from houzz import mailbox; G = Geo(); mailbox(G, 0, -.2, 0); kit('mailbox', G.done('mailbox')); s = scan('fire_hydrant', h=1.35, tris=2400, px=(512, 0, 0), node=lambda n: 'aged' not in n, name='hydrant'); kit('hydrant', s, top=1.3)
def retint(o, tex):
    for m in o.data.materials: im = next(n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name != 'Non-Color'); im.image = img(f'{TEX}/{tex}_diff.jpg')
