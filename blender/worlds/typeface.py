"""typeface: a letterpress hall, late afternoon sun.  Back wall z = -9, windows to a hazy yard; the sun comes through the roof lights in front (a frame that only gives shade)."""
from bx import *
LIGHT = dict(hdri='industrial_sunset_puresky', res='4k', rot=-133, sky=.40, sky_col=(1.02, 1., 1.02), clamp=5., key=(-.55, .62, .56), k=1.05, col=(1., .76, .50), angle=1.3, back=(.95, 1.6), back_col=(1.12, 1., .86), patch=(.20, .19, .17), mid_range=1.4)
WARM = (1, .66, .34); FONT = f'{ROOT}/.cache/fonts/alfa-slab-one.ttf'
def mats():
    surf('brick', 'factory_brick', 2.5, tint=(1.05, 1., .98), px=(1024, 512, 0)); surf('whitebrick', 'whitewashed_brick', 2.5, tint=(.86, .84, .80), px=(1024, 512, 0)); surf('floor', 'concrete_floor_worn_02', 5., tint=(1.05, 1.02, .98), mr=True, px=(1024, 512, 512)); surf('concrete', 'concrete_floor_02', 4., tint=(1., .98, .95), px=(512, 256, 0))
    surf('wood', 'wood_table_worn', 1.6, tint=(1.45, 1.30, 1.15), px=(1024, 512, 0)); surf('board', 'plywood', 2., tint=(.95, .9, .82), px=(512, 256, 0)); surf('greenpaint', 'green_metal_rust', 2.2, tint=(.95, .98, .92), rough=.40, metal=0., px=(768, 256, 0)); surf('castiron', 'rusty_metal_04', 1.8, tint=(.42, .42, .45), rough=.42, metal=.3, px=(512, 256, 0)); surf('steel', 'scuffed', 1.4, tint=(.60, .59, .56), rough=.34, metal=.6, px=(512, 256, 0)); surf('sash', 'rusty_metal_04', 1.5, tint=(.30, .33, .32), rough=.55, px=(256, 0, 0))
    surf('posters', 'prints', 1., rough=.85, nor=0, px=(1536, 0, 0)); surf('paper', col=(.84, .79, .68), rough=.9); surf('paperedge', 'paperedge', .6, rough=.9, nor=0, px=(512, 0, 0)); surf('brass', col=(.78, .50, .17), rough=.28, metal=.9); surf('rubber', col=(.018, .018, .02), rough=.6); surf('leather', col=(.10, .055, .03), rough=.6); surf('enamel', col=(.05, .13, .10), rough=.25); surf('white', col=(.8, .78, .72), rough=.35); surf('red', col=(.50, .025, .016), rough=.35); surf('yellow', col=(.80, .45, .03), rough=.4); surf('inkblk', col=(.012, .012, .014), rough=.12); surf('inkcyan', col=(.01, .22, .42), rough=.15); surf('inkmag', col=(.45, .012, .14), rough=.15); surf('inkyel', col=(.75, .48, .02), rough=.15)
    surf('glow_warm', col=(1, .74, .42), emit=5)
    m = surf('glass_dust', 'glassdust', 1., rough=.2, nor=0, alpha=True, px=(512, 0, 0))
# ---------------------------------------------------------------- machine parts
def at(x=0, y=0, z=0, ry=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Y')
def wheel(G, c, R, w, mat, spokes=6, rim=.12, hub=.16, curved=.0, ry=0, seg=36):
    """spoked wheel facing the camera (axis z; ry turns it)"""
    M = at(*c, ry); G.slab(disc(R, seg), -w / 2, w / 2, mat, holes=[disc(R - rim, seg)], bevel=.015, back=bool(ry), M=M); P = lambda x, y, z: M @ Vector((x, y, z)); G.cyl(P(0, 0, -w * .8), P(0, 0, w * .8), hub, mat, 14); G.cyl(P(0, 0, w * .8), P(0, 0, w * 1.3), hub * .45, 'steel', 10)
    for i in range(spokes):
        a = 2 * math.pi * i / spokes; n = 5; L = []
        for k in range(n + 1): t = k / n; r = hub * .8 + (R - rim * .7 - hub * .8) * t; b = a + curved * math.sin(math.pi * t); L.append((r, b))
        for (r0, b0), (r1, b1) in (zip(L, L[1:]) if curved else [(L[0], L[-1])]): G.cyl(P(r0 * math.cos(b0), r0 * math.sin(b0), 0), P(r1 * math.cos(b1), r1 * math.sin(b1), 0), .055 * R ** .5, mat, 6, cap=False)
def gear(G, c, R, w, mat, n=28, ry=0, hub=.12, holes=5):
    h = .05 + R * .03; O = []
    for i in range(n):
        a = 2 * math.pi * i / n; d = 2 * math.pi / n
        for k, r in ((-.28, R), (-.16, R + h), (.16, R + h), (.28, R)): O.append((r * math.cos(a + k * d), r * math.sin(a + k * d)))
    q = R * .23; H = [disc(q, 14, (R * .58 * math.cos(2 * math.pi * i / holes), R * .58 * math.sin(2 * math.pi * i / holes))) for i in range(holes)] if R > .3 else []; M = at(*c, ry); G.slab(O, -w / 2, w / 2, mat, holes=H, bevel=0, back=bool(ry), M=M); G.cyl(M @ Vector((0, 0, -w)), M @ Vector((0, 0, w * 1.1)), hub, mat, 14)
def ibeam(G, a, b, h=.3, w=.18, mat='sash', t=.03):
    """along x"""
    y, z = a[1], a[2]; L = b[0] - a[0]; c = (a[0] + b[0]) / 2
    for s in (-1, 1): G.box((c, y + s * (h / 2 - t / 2), z), (L, t, w), mat, along=0)
    G.box((c, y, z), (L, h - 2 * t, t), mat, along=0, skip=((0, 1, 0), (0, -1, 0)))
def bolts(G, P, r=.03, mat='steel', d=(0, 0, 1)):
    for p in P: p = Vector(p); G.cyl(p, p + Vector(d) * r * .8, r, mat, 6)
def chain(G, x, y1, y0, z, s=.055, mat='sash'):
    n = int((y1 - y0) / (s * 1.5))
    for i in range(n): y = y1 - i * s * 1.5; G.box((x, y, z), (s * .9, s * 2, s * .3) if i % 2 else (s * .3, s * 2, s * .9), mat)
def paperstack(G, c, w, d, h, mat='paperedge', top='paper', n=1, seed=0):
    """sheets on top of each other: a few blocks, a little askew"""
    r = random.Random(seed); y = c[1]; k = max(1, n)
    for i in range(k): q = h / k; G.box((c[0] + r.uniform(-.02, .02), y + q / 2, c[2] + r.uniform(-.02, .02)), (w, q, d), mat, rot=(0, r.uniform(-1.5, 1.5), 0), skip=((0, -1, 0),)); y += q
    G.box((c[0], y + .006, c[2]), (w * .995, .012, d * .995), top, rot=(0, r.uniform(-2, 2), 0), skip=((0, -1, 0),))
def printuv(i): u, v = (i % 4) / 4, 1 - (i // 4 + 1) / 2; return u + .002, v + .003, u + .248, v + .497
def hung(G, x, y, z, i, w=.95, ry=0., bend=.06, peg=True, h=None):
    """a printed sheet on the line: hangs from y, a little curled"""
    h = h or w * 1.5; u0, v0, u1, v1 = printuv(i); n = 5; R = Matrix.Rotation(math.radians(ry), 3, 'Y'); P = lambda a, b: Vector((x, y, z)) + R @ Vector((a * w, -b * h, bend * math.sin(b * 2.2) * (1 + .5 * a)))
    for k in range(n): a, b = k / n, (k + 1) / n; q = [P(-.5, b), P(.5, b), P(.5, a), P(-.5, a)]; G.poly(q, 'posters', [(u0, v1 + (v0 - v1) * b), (u1, v1 + (v0 - v1) * b), (u1, v1 + (v0 - v1) * a), (u0, v1 + (v0 - v1) * a)]); G.poly([p - R @ Vector((0, 0, .004)) for p in q[::-1]], 'paper')
    if peg: [G.box(Vector((x, y, z)) + R @ Vector((s * w * .4, 0, .01)), (.03, .13, .05), 'wood', rot=(0, ry, 0)) for s in (-1, 1)]
def poster(G, x, y, z, i, w=1.1): u0, v0, u1, v1 = printuv(i); h = w * 1.5; G.poly([(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y + h, z), (x - w / 2, y + h, z)], 'posters', [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
def pendant(G, x, y, z, top, on=True, r=.42):
    G.cyl((x, y + .3, z), (x, top, z), .014, 'rubber', 4, cap=False); G.lathe((x, y, z), [(r, 0), (r * .98, .04), (r * .55, .22), (r * .18, .30), (r * .16, .42), (0, .44)], 'enamel', 22); G.lathe((x, y, z), [(0, .27), (r * .2, .27), (r * .55, .20), (r * .97, .0)], 'white', 22); G.lathe((x, y + .06, z), [(0, 0), (.07, .04), (.085, .1), (.05, .2)], 'glow_warm' if on else 'white', 10)
    if on: lamp((x + OX[0], y - .05, z), 26, WARM, .10)
OX = [0.]
# ---------------------------------------------------------------- furniture of the trade
def typecabinet(G, x, z, w=2.3, rows=10, cols=1, seed=0, case=True):
    """composing frame: shallow drawers with brass pulls, a sloping case with type on top"""
    r = random.Random(seed); H = 1.55; D = 1.2; f = z + D / 2; G.box((x, H / 2 + .08, z - .03), (w, H, D - .06), 'wood', skip=((0, -1, 0),)); G.box((x, .05, z), (w - .1, .1, D - .1), 'rubber', skip=((0, -1, 0),)); cw = (w - .12) / cols; h = (H - .12) / rows
    for c in range(cols):
        for i in range(rows):
            X = x - w / 2 + .06 + cw * (c + .5); Y = .15 + h * (i + .5); o = r.choice((0, 0, 0, 0, .02, .05, .32 if i > 4 else 0)); G.box((X, Y, f - .02 + o / 2), (cw - .035, h - .022, .06 + o), 'wood', bevel=.006, along=0, skip=((0, 0, -1),)); y = Y - .005; q = f + .01 + o
            G.box((X, y, q + .012), (.26, h * .62, .012), 'brass', skip=((0, 0, -1),)); G.box((X, y - h * .16, q + .035), (.2, .02, .05), 'brass'); G.box((X, y + h * .1, q + .02), (.17, h * .22, .004), 'paper', skip=((0, 0, -1),))
    if not case: return
    a = 16; M = Matrix.Translation((x, H + .32, z + .02)) @ Matrix.Rotation(math.radians(a), 4, 'X'); 
    for s in (-1, 1): G.box((x + s * (w / 2 - .06), H + .18, z - .05), (.07, .36, D * .8), 'wood')
    tr = lambda c, d, m: G.poly([M @ Vector((c[0] + sx * d[0] / 2, c[1] + d[1] / 2, c[2] + sz * d[2] / 2)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))], m, n=(0, 1, .2))
    def bx(c, d, m): 
        p = M @ Vector(c); G.box(p, d, m, rot=(a, 0, 0), along=0 if d[0] > d[2] else 2)
    bx((0, 0, 0), (w, .04, D), 'wood'); [bx((0, .05, s * (D / 2 - .02)), (w, .10, .04), 'wood') for s in (-1, 1)]; [bx((s * (w / 2 - .02), .05, 0), (.04, .10, D), 'wood') for s in (-1, 0, 1)]; n = 7
    for i in range(1, n): bx((-w / 4, .04, -D / 2 + D * i / n), (w / 2, .07, .018), 'wood'); bx((w / 4, .04, -D / 2 + D * i / n), (w / 2, .07, .018), 'wood')
    for i in range(1, 2 * n): bx((-w / 2 + w * i / 2 / n, .04, 0), (.018, .07, D), 'wood')
    for i in range(46): p = (r.uniform(-w / 2 + .08, w / 2 - .08), .05 + r.uniform(0, .03), r.uniform(-D / 2 + .08, D / 2 - .08)); s = r.uniform(.03, .07); bx(p, (s, .05, s * .8), r.choice(('steel', 'steel', 'castiron')))
def roll(G, c, r, w, axis='y', core=True, seg=28):
    """a roll of paper"""
    c = Vector(c); d = Vector({'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[axis]); a, b = c - d * w / 2, c + d * w / 2; G.cyl(a, b, r, 'paper', seg, cap=False); u = d.cross(Vector((0, 1, 0)) if axis != 'y' else Vector((1, 0, 0))).normalized(); v = d.cross(u)
    for e, s in ((b, 1), (a, -1)):
        R0 = [e + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * r for k in range(seg)]; R1 = [e + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * .1 * r / .6 for k in range(seg)]
        for k in range(seg): j = (k + 1) % seg; G.poly([R0[k], R0[j], R1[j], R1[k]], 'paperedge', [(k / seg * 8, 0), ((k + 1) / seg * 8, 0), ((k + 1) / seg * 8, .3), (k / seg * 8, .3)], n=d * s)
        G.cyl(e - d * .05 * s, e - d * .06 * s, .1 * r / .6, 'rubber', 10)
def pallet(G, x, z, w=1.9, d=1.5, ry=0):
    M = at(x, 0, z, ry)
    for i in range(6): G.box(M @ Vector((-w / 2 + w * (i + .5) / 6, .19, 0)), (w / 6 - .05, .04, d), 'board', rot=(0, ry, 0), along=2)
    for k in (-1, 0, 1): G.box(M @ Vector((0, .1, k * (d / 2 - .08))), (w, .14, .12), 'board', rot=(0, ry, 0), along=0)
def jobber(G, x, z, s=1., mir=1):
    """platen jobber: frame, big flywheel, ink disc on top, rollers, the platen half open"""
    p = lambda a, b, c: (x + a * s * mir, b * s, z + c * s); o = lambda L: [(x + a * s * mir, b * s) for a, b in L][::mir]
    side = [(-1.0, 0), (-.62, 0), (-.45, .35), (.35, .35), (.55, 0), (.95, 0), (.72, .7), (.62, 1.25), (.80, 1.9), (.62, 2.25), (.38, 2.2), (.30, 1.7), (.05, 1.32), (-.35, 1.35), (-.62, 1.5), (-.85, 1.35), (-.72, .8)]; hole = [(-.35, .62), (.30, .62), (.34, 1.02), (-.30, 1.08)]
    for zz in (-.55, .42): G.slab(o(side), z + zz * s, z + (zz + .13) * s, 'greenpaint', holes=[o(hole)], bevel=.02)
    for a, b, r in ((-.55, .55, .06), (.55, .75, .06), (.1, .5, .09), (.55, 1.95, .05)): G.cyl(p(a, b, -.6), p(a, b, .62), r * s, 'steel', 10)
    G.box(p(.28, 1.62, 0), (.12 * s, 1.0 * s, .86 * s), 'castiron', rot=(0, 0, 14 * mir), bevel=.02); G.box(p(-.52, 1.45, 0), (.10 * s, .95 * s, .86 * s), 'steel', rot=(0, 0, 38 * mir), bevel=.02); G.box(p(-.60, 1.50, 0), (.02 * s, .8 * s, .7 * s), 'paper', rot=(0, 0, 38 * mir))
    G.lathe(p(.50, 2.42, 0), [(.0, -.05), (.52 * s, -.05), (.54 * s, 0), (.52 * s, .03), (0, .03)], 'castiron', 32, rot=(0, 0, -26 * mir)); G.lathe(p(.505, 2.43, 0), [(.49 * s, .035), (0, .036)], 'inkblk', 32, rot=(0, 0, -26 * mir))
    for a, b in ((.06, 2.0), (.0, 1.84), (-.02, 1.68)): G.cyl(p(a, b, -.42), p(a, b, .42), .055 * s, 'rubber', 12); G.cyl(p(a, b, -.5), p(a, b, .5), .02 * s, 'steel', 6)
    wheel(G, p(.1, 1.0, .82), .92 * s, .10 * s, 'greenpaint', 6, .13 * s, .13 * s, .35 * mir); G.cyl(p(.1, 1.0, .5), p(.1, 1.0, 1.0), .05 * s, 'steel', 8); gear(G, p(-.42, .62, .62), .34 * s, .08 * s, 'castiron', 26); gear(G, p(.1, 1., .68), .16 * s, .08 * s, 'steel', 12, hub=.05)
    G.box(p(-1.05, .95, 0), (.62 * s, .05 * s, 1. * s), 'wood', bevel=.01, along=2); G.cyl(p(-1.2, 0, .3), p(-1.2, .95, .3), .03 * s, 'castiron', 6); paperstack(G, p(-1.05, .975, .05), .42 * s, .6 * s, .22 * s, seed=3); G.box(p(-.2, .12, .3), (1.5 * s, .04 * s, .3 * s), 'castiron', rot=(0, 0, 4))
def cylpress(G, x, z, s=1.):
    """stop-cylinder press, 6 m: a long bed, the great cylinder, feed board and gears"""
    p = lambda a, b, c: (x + a * s, b * s, z + c * s); o = lambda L: [(x + a * s, b * s) for a, b in L]
    fr = [(-2.9, 0), (-2.5, 0), (-2.35, .3), (-1.2, .42), (.4, .42), (1.9, .3), (2.1, 0), (2.6, 0), (2.5, .9), (1.8, 1.02), (1.35, 1.12), (1.15, 1.8), (.75, 2.15), (.1, 2.2), (-.32, 1.9), (-.5, 1.2), (-.8, 1.02), (-2.8, .95)]
    for zz in (-.95, .82): G.slab(o(fr), z + zz * s, z + (zz + .14) * s, 'greenpaint', holes=[o([(-2.4, .52), (-1., .58), (-1., .86), (-2.4, .8)])], bevel=.025)
    G.cyl(p(.42, 1.42, -.8), p(.42, 1.42, .8), .72 * s, 'steel', 40); G.cyl(p(.42, 1.42, -1.1), p(.42, 1.42, 1.15), .09 * s, 'steel', 12); G.box(p(-.2, .86, 0), (4.6 * s, .16 * s, 1.55 * s), 'castiron', bevel=.02); G.box(p(-1.6, .97, 0), (1.5 * s, .08 * s, 1.2 * s), 'steel', bevel=.01)
    r = random.Random(4)
    for i in range(9):
        for j in range(5): G.box(p(-2.15 + i * .15, 1.03, -.42 + j * .2), (.12 * s, .05 * s, .16 * s), r.choice(('castiron', 'steel', 'wood')), skip=((0, -1, 0),))
    gear(G, p(.42, 1.42, 1.08), .78 * s, .10 * s, 'castiron', 44, hub=.13 * s); gear(G, p(1.36, .92, 1.08), .30 * s, .10 * s, 'steel', 18, hub=.08 * s); wheel(G, p(1.95, .98, 1.22), .82 * s, .10 * s, 'greenpaint', 6, .12 * s, .12 * s); G.cyl(p(1.95, .98, -.9), p(1.95, .98, 1.3), .05 * s, 'steel', 8)
    G.box(p(1.55, 2.35, 0), (2.2 * s, .06 * s, 1.5 * s), 'wood', rot=(0, 0, 13), bevel=.01, along=0); paperstack(G, p(1.95, 2.46, 0), .95 * s, 1.2 * s, .24 * s, n=2, seed=9); [G.cyl(p(2.35, .9, c), p(2.45, 2.5, c), .03 * s, 'castiron', 6) for c in (-.7, .7)]
    for i in range(9): G.cyl(p(-.55 - i * .19, 1.62 - i * .02, .0), p(-.55 - i * .19, 1.62 - i * .02, .01), .01, 'steel', 3); G.box(p(-1.35, 1.6, -.66 + i * .165), (1.7 * s, .025 * s, .03 * s), 'wood', along=0)
    G.box(p(-2.55, 1.35, 0), (.9 * s, .05 * s, 1.4 * s), 'wood', bevel=.01); paperstack(G, p(-2.55, 1.375, 0), .8 * s, 1.1 * s, .16 * s, n=2, seed=5); [G.cyl(p(-2.9, .9, c), p(-2.9, 1.35, c), .03 * s, 'castiron', 6) for c in (-.6, .6)]
    for a, b in ((-.55, 1.32), (-.72, 1.18), (-.9, 1.24)): G.cyl(p(a, b, -.78), p(a, b, .8), .075 * s, 'rubber', 14)
def handpress(G, x, z, s=1.):
    """iron hand press with a crown, a bar to pull and a bed on rails"""
    p = lambda a, b, c: (x + a * s, b * s, z + c * s); o = lambda L: [(x + a * s, b * s) for a, b in L]
    for sx in (-1, 1): G.lathe(p(sx * .72, 0, -.15), [(.26, 0), (.26, .08), (.17, .16), (.12, .4), (.105, 1.5), (.13, 2.0), (.19, 2.12), (.19, 2.24)], 'greenpaint', 16); G.lathe(p(sx * .72, 2.98, -.15), [(.10, 0), (.13, .06), (.05, .12), (.10, .24), (.06, .36), (0, .4)], 'brass', 12)
    G.slab(o([(-1.0, 2.2), (1.0, 2.2), (1.0, 2.55), (.62, 2.75), (.3, 3.0), (0, 3.08), (-.3, 3.0), (-.62, 2.75), (-1.0, 2.55)]), z - .42 * s, z + .12 * s, 'greenpaint', bevel=.03); G.lathe(p(0, 2.68, .13), [(.24, 0), (.24, .03), (.18, .05), (0, .06)], 'brass', 24, rot=(90, 0, 0)); G.cyl(p(0, 1.32, -.15), p(0, 2.25, -.15), .12 * s, 'steel', 16); G.box(p(0, 1.28, -.05), (1.15 * s, .13 * s, .95 * s), 'castiron', bevel=.02); G.lathe(p(0, 1.34, -.05), [(.32, 0), (.28, .06), (.14, .2)], 'castiron', 18); G.tube([p(0, 1.9, -.05), p(.5, 1.88, .25), p(.95, 1.8, .4), p(1.25, 1.72, .42)], .035 * s, 'steel', 8); G.cyl(p(1.2, 1.735, .42), p(1.55, 1.63, .42), .055 * s, 'wood', 10)
    for c in (-.42, .32): G.box(p(.1, .92, c), (3.0 * s, .09 * s, .09 * s), 'steel', along=0)
    G.box(p(.95, 1.02, -.05), (1.25 * s, .11 * s, .95 * s), 'castiron', bevel=.015); G.box(p(.95, 1.09, -.05), (.95 * s, .04 * s, .7 * s), 'steel'); G.box(p(1.78, 1.55, -.05), (.05 * s, 1.0 * s, .85 * s), 'wood', rot=(0, 0, -22)); G.box(p(1.75, 1.56, -.05), (.02 * s, .85 * s, .7 * s), 'paper', rot=(0, 0, -22))
    for a in (-1.2, 1.5): [G.cyl(p(a, 0, c), p(a, .9, c), .05 * s, 'castiron', 8) for c in (-.42, .32)]
    G.box(p(0, .82, -.12), (1.3 * s, .12 * s, .5 * s), 'greenpaint', bevel=.02); wheel(G, p(.35, .8, .5), .2 * s, .05 * s, 'castiron', 4, .035, .05, seg=18)
def dryrack(G, x, z, w=2., seed=0):
    """tower of wire shelves with wet prints"""
    r = random.Random(seed); H = 2.9; D = 1.1
    for a in (-1, 1): [G.box((x + a * w / 2, H / 2, z + c * D / 2), (.06, H, .06), 'castiron') for c in (-1, 1)]
    for i in range(15):
        y = .3 + i * .175; [G.cyl((x - w / 2, y, z + c * D / 2), (x + w / 2, y, z + c * D / 2), .012, 'steel', 3, cap=False) for c in (-1, 1)]
        if r.random() < .8: u0, v0, u1, v1 = printuv(r.randint(0, 7)); X = x + r.uniform(-.1, .1); e = w * .42; Z = z + r.uniform(0, .1); G.poly([(X - e, y + .02, Z + D / 2), (X + e, y + .02, Z + D / 2), (X + e, y + .02, Z - D / 2), (X - e, y + .02, Z - D / 2)], 'posters', [(u0, v0), (u0, v1), (u1, v1), (u1, v0)]); G.poly([(X - e, y + .02, Z + D / 2), (X + e, y + .02, Z + D / 2), (X + e, y + .008, Z + D / 2), (X - e, y + .008, Z + D / 2)], 'paper', n=(0, 0, 1)); G.poly([(X - e, y + .012, Z + D / 2), (X + e, y + .012, Z + D / 2), (X + e, y + .012, Z - D / 2), (X - e, y + .012, Z - D / 2)], 'paper', n=(0, -1, 0))
def bench(G, x, z, w=3.4, d=1.2, h=1.35):
    G.box((x, h, z), (w, .12, d), 'wood', bevel=.012, along=0); [G.box((x + a * (w / 2 - .12), h / 2 - .03, z + c * (d / 2 - .1)), (.14, h - .06, .14), 'wood', along=1) for a in (-1, 1) for c in (-1, 1)]; G.box((x, .35, z), (w - .3, .06, d - .2), 'wood', along=0); G.box((x, h - .15, z + d / 2 - .08), (w - .3, .16, .04), 'wood', along=0)
def tins(G, x, y, z, n, seed=0, w=1.4):
    r = random.Random(seed)
    for i in range(n):
        q = r.uniform(.11, .15); h = q * r.uniform(1.3, 1.9); X = x - w / 2 + w * (i + .5) / n; Z = z + r.uniform(-.08, .08); m = r.choice(('inkcyan', 'inkmag', 'inkyel', 'inkblk')); G.cyl((X, y, Z), (X, y + h, Z), q, 'steel', 14); G.cyl((X, y + h * .18, Z), (X, y + h * .78, Z), q * 1.015, r.choice(('paper', m)), 14, cap=False); G.cyl((X, y + h, Z), (X, y + h + .012, Z), q * 1.06, m if r.random() < .5 else 'steel', 14)
# ---------------------------------------------------------------- the hall
BAY = 5.; TOP = 10.6
def hall(G, seed):
    """40 m of wall, floor, roof, columns, pipes: the same at both ends, so that A and B fit"""
    n = 8; r = random.Random(seed); Zw = -9.; ww, y0, y1, rise = 3.3, 2.5, 7.7, .75; k = 9
    for b in range(n):
        x = b * BAY + 2.5; archt = lambda u: y1 + rise * math.sqrt(max(0, 1 - (2 * u) ** 2) * .8 + .2 * (1 - abs(2 * u)))
        O = [(x - ww / 2, y0)] + [(x + ww * (i / k - .5), archt(i / k - .5) if 0 < i < k else y1) for i in range(k + 1)] + [(x + ww / 2, y0)]; hole = O; E = [(x - 2.5, 0), (x + 2.5, 0), (x + 2.5, TOP), (x - 2.5, TOP)]
        G.slab(E, Zw - .01, Zw, 'brick', holes=[hole]); m = len(hole)
        for i in range(m): (a, c), (d, e) = hole[i], hole[(i + 1) % m]; G.poly([(a, c, Zw), (d, e, Zw), (d, e, Zw - .42), (a, c, Zw - .42)], 'brick', n=(x - (a + d) / 2, 5.2 - (c + e) / 2, 0))
        for i in range(1, k + 1): (a, c), (d, e) = O[i], O[i + 1]; q = lambda px, py, t: (px + (px - x) * t / 3, py + t); G.poly([(a, c, Zw + .05), (d, e, Zw + .05), (*q(d, e, .34), Zw + .05), (*q(a, c, .34), Zw + .05)], 'whitebrick', n=(0, 0, 1)); G.poly([(*q(a, c, .34), Zw + .05), (*q(d, e, .34), Zw + .05), (*q(d, e, .34), Zw), (*q(a, c, .34), Zw)], 'whitebrick')
        G.box((x, y0 - .08, Zw + .1), (ww + .4, .16, .46), 'concrete', bevel=.015, skip=((0, 0, -1),)); g = Zw - .22; nx, ny = 6, 10
        for i in range(nx + 1): u = i / nx - .5; h = archt(u) if 0 < i < nx else y1; t = .06 if i in (0, nx) else .045 if i % 2 == 0 else .028; G.box((x + ww * u, (y0 + h) / 2, g + .02), (t, h - y0, .06), 'sash', skip=((0, 0, -1), (0, 1, 0), (0, -1, 0)))
        for j in range(ny + 1): y = y0 + (archt(0) - y0) * j / ny; e = ww if y < y1 else ww * .72; G.box((x, y, g + .02), (e, .06 if j in (0, 4, 7) else .028, .06), 'sash', skip=((0, 0, -1), (1, 0, 0), (-1, 0, 0)))
        yt = archt(0); P = [(px, py, g) for px, py in O]; du = r.choice((0, 1)); ou, ov = r.randint(0, 5) / 6, r.randint(0, 9) / 10; G.poly(P, 'glass_dust', [(ou + ((1 - (p[0] - x + ww / 2) / ww) if du else (p[0] - x + ww / 2) / ww), ov + (p[1] - y0) / (yt - y0)) for p in P], n=(0, 0, 1))
        if r.random() < .5: j = 4; y = y0 + (yt - y0) * .4; h = (yt - y0) * .3; G.box((x, y + h / 2 - .1, g + .32), (ww * .66, h, .03), 'sash', rot=(24, 0, 0), skip=((0, 0, 1), (0, 0, -1)))      # a sash tilted open
        p = b * BAY; G.box((p, TOP / 2, Zw + .16), (.95, TOP, .34), 'brick', skip=((0, 0, -1), (0, -1, 0))) if 0 < p < 40 else None
        # radiator under the window
        if b % 2 == seed % 2:
            for i in range(14): G.box((x - 1.05 + i * .15, .95, Zw + .3), (.09, 1.15, .24), 'white', bevel=.02)
            G.cyl((x - 1.2, .5, Zw + .3), (x + 1.2, .5, Zw + .3), .04, 'white', 6); G.cyl((x + 1.15, 0, Zw + .3), (x + 1.15, .5, Zw + .3), .04, 'white', 6)
    for a, m in ((0, 1), (40, -1)): G.box((a + m * .2375, TOP / 2, Zw + .16), (.475, TOP, .34), 'brick', skip=((0, 0, -1), (0, -1, 0), (-m, 0, 0)))
    G.box((20, .16, Zw + .06), (40, .32, .1), 'whitebrick', skip=((0, 0, -1), (0, -1, 0), (1, 0, 0), (-1, 0, 0))); G.box((20, TOP - .25, Zw + .25), (40, .5, .5), 'concrete', skip=((0, 0, -1), (1, 0, 0), (-1, 0, 0)))
    G.ground(0, 40, -9, 7., 'floor', 0, 40, 16); 
    # roof: boards on purlins, rising to the ridge
    zr, yr = -5.4, 12.6; G.poly([(0, TOP, Zw), (40, TOP, Zw), (40, yr, zr), (0, yr, zr)], 'board', [(0, 0), (20, 0), (20, 2), (0, 2)], n=(0, -1, 0))
    for t in (.2, .5, .8): G.box((20, TOP + (yr - TOP) * t - .12, Zw + (zr - Zw) * t), (40, .2, .14), 'wood', along=0, skip=((1, 0, 0), (-1, 0, 0)))
    for x in (5, 15, 25, 35):       # cast columns with a bracket, rafters, crane rail
        G.lathe((x, 0, -4.7), [(.34, 0), (.34, .12), (.24, .2), (.24, .55), (.17, .7), (.145, 6.9), (.20, 7.05), (.24, 7.3)], 'greenpaint', 18); G.box((x, 7.36, -4.7), (.62, .12, .62), 'greenpaint', bevel=.02); G.cyl((x, 7.4, -4.7), (x, 12., -4.7), .13, 'greenpaint', 10, cap=False)
        for sx in (-1, 1): G.slab([(x + sx * .14, 6.3), (x + sx * .22, 6.35), (x + sx * .95, 7.2), (x + sx * .95, 7.42), (x + sx * .14, 7.42)][::sx], -4.77, -4.63, 'greenpaint', holes=[disc(.16, 12, (x + sx * .34, 7.05))], back=True)
        G.box((x, (TOP + yr) / 2 - .32, (Zw + zr) / 2), (.16, .34, 4.15), 'wood', rot=(-math.degrees(math.atan2(yr - TOP, zr - Zw)), 0, 0), along=2); G.box((x, 9.2, -6.85), (.14, .2, 4.3), 'wood', along=2)
    ibeam(G, (0, 7.62, -4.7), (40, 7.62, -4.7), .4, .3, 'greenpaint')
    # line shaft with hangers
    y, z = 6.35, -6.9; G.cyl((0, y, z), (40, y, z), .055, 'steel', 8, cap=False)
    for x in (2.5, 7.5, 12.5, 17.5, 22.5, 27.5, 32.5, 37.5): G.box((x, 7.7, z), (.1, 2.7, .1), 'castiron'); G.box((x, y, z), (.2, .3, .22), 'castiron', bevel=.03)
    G.box((20, 9.08, z), (40, .16, .2), 'wood', along=0, skip=((1, 0, 0), (-1, 0, 0)))
    for yy, rr, m in ((9.75, .11, 'castiron'), (1.95, .05, 'white')): G.cyl((0, yy, -8.45), (40, yy, -8.45), rr, m, 8, cap=False)
    for x in (1.9, 7., 18.1, 26.9, 33.1): G.box((x, 9.75, -8.45), (.10, .32, .32), 'castiron')
    # yellow safety line and wear in front of the machines
    for i in range(20): G.poly([(i * 2 + .06, .004, -1.92), (i * 2 + 1.94, .004, -1.92), (i * 2 + 1.94, .004, -2.04), (i * 2 + .06, .004, -2.04)], 'yellow', n=(0, 1, 0))
def belt(G, x, y0, r0, R=.42, z=-6.9, w=.2, lean=0.):
    """pulley on the line shaft and a flat belt down to a machine at (x+lean, y0)"""
    G.cyl((x - w * .6, 6.35, z), (x + w * .6, 6.35, z), R, 'castiron', 20); G.cyl((x - w * .6, 6.35, z), (x + w * .6, 6.35, z), .12, 'steel', 8)
    for s in (-1, 1): a, b = Vector((x, 6.35, z + s * R)), Vector((x + lean, y0, z + s * r0)); q = Vector((w / 2, 0, 0)); G.poly([a - q, a + q, b + q, b - q], 'leather', n=(0, 0, 1)); G.poly([a + q, a - q, b - q, b + q], 'leather', n=(0, 0, -1))
def scraps(G, seed, n=16):
    r = random.Random(seed)
    for _ in range(n):
        x, z = r.uniform(1, 39), r.choice((r.uniform(-4.4, -2.3), r.uniform(1.8, 4.6))); s = r.uniform(.22, .5); a = r.uniform(0, 6.3); c, d = math.cos(a), math.sin(a); u0, v0, u1, v1 = printuv(r.randint(0, 7)); P = [(x + (c * i - d * j) * s, .006 + (.05 if (i, j) == (1, 1) and r.random() < .7 else 0), z + (d * i + c * j) * s) for i, j in ((-.67, 1), (.67, 1), (.67, -1), (-.67, -1))]
        G.poly(P, 'posters', [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], n=(0, 1, 0)) if r.random() < .7 else G.poly(P, 'paper', n=(0, 1, 0))
def lines(G, x0, x1, y, z, first, w=.95, seed=0):
    r = random.Random(seed); G.tube([(x0 + (x1 - x0) * i / 8, y - .10 * math.sin(math.pi * i / 8), z) for i in range(9)], .012, 'rubber', 3, cap=False); n = int((x1 - x0 - .4) / (w + .14))
    for i in range(n): x = x0 + .3 + w / 2 + i * (w + .14); hung(G, x, y - .02 - .10 * math.sin(math.pi * (x - x0) / (x1 - x0)), z + .012, (first + i * 3) % 8, w, r.uniform(-9, 9), r.uniform(-.05, .09))
def strips():
    mats(); A, B = Geo(), Geo(); hall(A, 0); hall(B, 1)
    # ---- A: composing room, drying lines, paper store, ink
    G = A; typecabinet(G, 1.9, -7.2, 2.4, 10, 1, 1); typecabinet(G, 4.45, -7.2, 2.4, 10, 1, 2); typecabinet(G, 7., -7.2, 2.4, 10, 1, 3); scan(G, 'wooden_stool_02', None, 700, (3.3, 0, -5.4), 20, 1.6); scan(G, 'wooden_stool_01', None, 600, (6.6, 0, -5.5), 70, 1.6); pendant(G, 3.2, 3.7, -6.6, 9.); pendant(G, 6.2, 3.7, -6.6, 9.)
    lines(G, 9.4, 14.9, 4.9, -6.2, 0, 1.0, 1); lines(G, 9.9, 15., 3.3, -5.4, 5, .9, 2); dryrack(G, 11.2, -7.7, 2.2, 3); dryrack(G, 13.8, -7.8, 2.0, 4); [G.cyl((x, 0, z), (x, 5.05, z), .05, 'castiron', 8) for x, z in ((9.4, -6.2), (9.9, -5.4))]; [G.lathe((x, 0, z), [(.3, 0), (.28, .05), (.06, .09)], 'castiron', 14) for x, z in ((9.4, -6.2), (9.9, -5.4))]
    pallet(G, 17.4, -6.7); paperstack(G, (17.4, .21, -6.7), 1.7, 1.3, 1.5, n=5, seed=1); pallet(G, 19.7, -7.1, ry=8); paperstack(G, (19.7, .21, -7.1), 1.7, 1.3, .8, n=3, seed=2); roll(G, (17.9, .72, -4.6 - .5), .5, 1.44); scan(G, 'hand_truck', None, 900, (19.6, 0, -5.4), 200, 1.5)
    for i, (x, y) in enumerate(((21.7, .72), (23.16, .72), (24.62 - 2.2, 1.97))): roll(G, (x, y, -6.9), .72, 1.7, 'z')
    G.box((20.9, .1, -6.3), (.24, .2, .3), 'wood'); G.box((23.98, .1, -6.3), (.24, .2, .3), 'wood'); roll(G, (24.6 + .2, .8, -5.6), .62, 1.6); G.cyl((22.4, 3.0, -6.9), (22.4, 7.4, -4.7 - 2.2), .01, 'rubber', 3) if 0 else None
    bench(G, 27.6, -7.3, 3.6); tins(G, 26.9, 1.41, -7.4, 6, 3, 1.7); scan(G, 'bench_vice_01', None, 900, (28.9, 1.41, -6.95), 0, 1.7); scan(G, 'metal_toolbox', None, 700, (28.1, 1.41, -7.4), 15, 1.4); scan(G, 'metal_stool_01', None, 600, (27.4, 0, -5.9), 30, 1.5); poster(G, 25.0 + 4.98, 2.3, -8.47, 1, 1.0) if 0 else None; pendant(G, 27.6, 3.8, -6.8, 9.)
    for x, z, ry in ((31., -7.3, 0), (32.1, -7.0, 50), (31.6, -6.1, 100)): scan(G, 'barrel_03', None, 700, (x, 0, z), ry, h=1.35)
    scan(G, 'barrel_03', None, 700, (31.5, 1.35, -7.15), 10, h=1.35); scan(G, 'metal_jerrycan', None, 600, (33.1, 0, -6.4), 30, 1.5); scan(G, 'wooden_bucket_01', None, 500, (30.4, 0, -5.7), 0, 1.5); G.lathe((32.4, .003, -5.4), [(0, .004), (.62, .003), (.7, 0)][::-1], 'inkblk', 24, sx=1.3, sz=.6)
    scan(G, 'steel_frame_shelves_01', None, 1100, (35.4, 0, -7.7), 0, w=2.6); scan(G, 'wooden_crate_02', None, 500, (38., 0, -7.2), 12, 1.5); scan(G, 'wooden_crate_01', None, 500, (37.9, 0, -5.9), -20, 1.3); scan(G, 'cardboard_box_01', None, 500, (38.1, 1.0, -7.3), 30, 1.3); scan(G, 'wooden_ladder', None, 500, (39.2, 0, -8.35), 0, h=4.6); scan(G, 'korean_fire_extinguisher_01', None, 600, (24.95, 0, -8.35), 0, 1.6)
    # chain hoist under the crane rail, carrying a roll
    def hoist(G, x, load=True): G.box((x, 7.2, -4.7), (.7, .3, .4), 'yellow', bevel=.03); G.cyl((x - .2, 7.0, -4.7), (x + .2, 7.0, -4.7), .2, 'castiron', 14); [G.cyl((x + s * .25, 7.4, -4.55), (x + s * .25, 7.4, -4.45), .09, 'steel', 10) for s in (-1, 1)]; chain(G, x, 6.9, 5.7, -4.7); chain(G, x + .3, 7.0, 3.2, -4.6, .035); G.tube([(x, 5.75, -4.7), (x - .12, 5.6, -4.7), (x - .10, 5.42, -4.7), (x + .04, 5.38, -4.7), (x + .13, 5.5, -4.7)], .035, 'steel', 7); G.box((x, 5.72, -4.7), (.16, .2, .12), 'yellow', bevel=.02)
    hoist(G, 21.2); belt(G, 34.2, 7.4, .3) if 0 else None
    # ---- B: the machine floor
    G = B; jobber(G, 2.9, -6.4, 1.25); jobber(G, 6.9, -6.4, 1.25); belt(G, 3.0, 1.4, .3, z=-6.9); belt(G, 7.0, 1.4, .3, z=-6.9); cylpress(G, 14.2, -6.3, 1.25); belt(G, 16.6, 1.5, .4, R=.55); handpress(G, 21.7, -6.7, 1.15); pendant_ = [(4.9, 3.9), (14., 5.0), (21.7, 5.), (35., 3.9)]
    for x, y in pendant_: OX[0] = 40.; pendant(G, x, y, -5.9, 9.)
    dryrack(G, 25.1, -7.7, 2.1, 7); jobber(G, 29.2, -6.4, 1.35, -1); belt(G, 29.1, 1.5, .3); pallet(G, 32.6, -7.); paperstack(G, (32.6, .21, -7.), 1.7, 1.3, 1.1, n=4, seed=8); typecabinet(G, 35.9, -7.2, 2.4, 10, 2, 6); scan(G, 'wooden_stool_02', None, 700, (35.2, 0, -5.6), 120, 1.6); lines(G, 35.2, 39.9, 5.1, -5.9, 2, 1.0, 5); scan(G, 'tool_cart', None, 900, (10., 0, -5.6), 15, 1.4); scan(G, 'oil_tin', None, 400, (18.6, 0, -5.4), 0, 1.6); scan(G, 'small_oil_can_01', None, 400, (19., 0, -5.5), 0, 1.6); scan(G, 'metal_stool_01', None, 600, (24., 0, -5.6), 30, 1.5); scan(G, 'drill_press_01', None, 1200, (38.6, 0, -7.6), -20, h=2.9); hoist(G, 11.2)
    for x in (4.9, 9.95, 24.9, 30.05): poster(G, x, 2.6, -8.47, (1, 7, 4, 2)[int(x) % 4], .8)
    scraps(A, 3); scraps(B, 4)
    # low things at the very front
    for G, L in ((A, ((4., 3.6, 25), (23., 4.1, -40))), (B, ((12., 3.9, 10), (31., 3.7, 65)))):
        for x, z, ry in L: scan(G, 'wooden_crate_01' if 0 else 'oil_tin', None, 300, (x, 0, z), ry, 1.2); scan(G, 'wooden_broom', None, 300, (x + 2.2, .05, z), ry, 1.2, rx=88) if ry > 20 else None
    for G, w in ((A, 'a'), (B, 'b')): strip(G.done('strip_' + w), w)
    merge('strip'); bpy.data.materials['scans_strip']['px'] = [1536, 768, 0]; gobo()
    for x in np.arange(2.5, 80, 5): arealight((x, 6.4, -9.05), (x, 1.5, -3.), 120, (1., .90, .74), 3.2, 5., spread=150)
def gobo():
    """the roof lights in front: only their shade is seen"""
    G = Geo(); surf('shade', col=(.3, .3, .3)) if 'shade' not in MATS else None; y = 12.6; X0, X1 = -45., 125.
    q = lambda a, b, c, d: G.poly([(a, y, c), (b, y, c), (b, y, d), (a, y, d)], 'shade', n=(0, -1, 0))
    for z0, z1 in ((-5.4, -4.6), (-.3, .8), (5.6, 6.7), (11.4, 12.5), (17., 19.)): q(X0, X1, z0, z1)
    for i in range(int((X1 - X0) / 5)): x = X0 + 5 * i; q(x - .5, x + .5, -5.4, 19.); [q(x + 2.5 + s - .06, x + 2.5 + s + .06, -5.4, 19.) for s in (-.7, .7)]
    for z in (-2.6, 3.2, 9.05, 14.9): q(X0, X1, z - .06, z + .06)
    o = G.done('gobo'); o['grp'] = 'cast'; o.visible_camera = False; o.visible_glossy = False
def mids(): return [yard]
def yard():
    """factory roofs, a chimney and a water tower in the evening haze"""
    mats(); roommats(.9); G = Geo(); r = random.Random(5); surf('roofing', 'worn_corrugated_iron', 1.6, tint=(.62, .55, .52), rough=.6); surf('steelw', 'rusty_metal_04', 1.6, tint=(.5, .45, .42), rough=.6)
    def saw(x, w, h, z, n, seed): 
        G.box((x + w / 2, h / 2 - 3, z - 4), (w, h + 6, 8), 'brick', skip=((0, -1, 0),)); s = w / n
        for i in range(n): a = x + i * s; G.poly([(a, h, z), (a + s, h, z), (a, h + s * .55, z)], 'brick', n=(0, 0, 1)); G.poly([(a, h + s * .55, z), (a + s, h, z), (a + s, h, z - 8), (a, h + s * .55, z - 8)], 'roofing', n=(.5, 1, 0))
        k = int(w / 2.6)
        for i in range(k): a = x + w * (i + .5) / k; G.poly([(a - .75, h - 3.4, z + .02), (a + .75, h - 3.4, z + .02), (a + .75, h - 1., z + .02), (a - .75, h - 1., z + .02)], 'glow_rooms' if r.random() < .12 else 'sash', [(.5, .25), (.75, .25), (.75, .5), (.5, .5)] if 1 else None); [G.box((a + d, h - 2.2, z + .04), (.06, 2.4, .04), 'steelw') for d in (-.25, .25)]; [G.box((a, h - 2.2 + d, z + .04), (1.5, .06, .04), 'steelw') for d in (-.6, 0, .6)]
    saw(.6, 13.4, 6.2, 0, 4, 1); saw(17.4, 9.6, 8.4, -2, 3, 2); saw(29., 10.4, 5.2, .5, 3, 3); G.box((20, 1.2, -5), (40, 4., .4), 'brick')
    G.cyl((15.7, -3, -1), (15.7, 15.5, -1), 1.0, 'brick', 24, r2=.66); G.lathe((15.7, 15.2, -1), [(.68, 0), (.84, .15), (.84, .5), (.7, .6)], 'brick', 24); [G.lathe((15.7, 3.5 + 3 * i, -1), [(1.0 - .062 * i, 0), (1.0 - .062 * i, .1)], 'steelw', 24) for i in range(4)]
    for a in range(4): q = math.radians(45 + 90 * a); G.cyl((33.4 + 1.5 * math.cos(q), 5, -3 + 1.5 * math.sin(q)), (33.4 + 1.1 * math.cos(q), 11., -3 + 1.1 * math.sin(q)), .09, 'steelw', 6)
    G.lathe((33.4, 10.6, -3), [(0, 0), (1.2, .3), (1.6, .9), (1.6, 3.), (1.7, 3.05), (0, 4.)], 'steelw', 24); G.tube([(22., 9.4, -4), (22., 11.5, -4)], .22, 'steelw', 10); G.tube([(24., 9.4, -4), (24., 11., -4), (24.6, 11.6, -4)], .3, 'steelw', 10); G.done('yard')
    return dict(z=-22, w=40, y0=-2., h=19., ppm=60, haze=((.95, .74, .52), .52), tilt=0)
# ---------------------------------------------------------------- kit
def glyph(ch, h, d, bev=.03):
    """a letter as a mesh object: middle of its base at the origin, h tall, d thick, faces with straight UVs"""
    f = bpy.data.fonts.load(FONT, check_existing=True); c = bpy.data.curves.new(ch, 'FONT'); c.font = f; c.body = ch; c.size = 1; c.resolution_u = 5; o = bpy.data.objects.new(ch, c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); a, b = [min(v[i] for v in o.bound_box) for i in (0, 1)], [max(v[i] for v in o.bound_box) for i in (0, 1)]; s = h / (b[1] - a[1]); c.size = s; c.extrude = d / 2 - bev; c.bevel_depth = bev; c.bevel_resolution = 1; c.offset = -bev
    dg = bpy.context.evaluated_depsgraph_get(); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); P = np.array([v.co for v in me.vertices]); m0, m1 = P.min(0), P.max(0); me.transform(Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Translation((-(m0[0] + m1[0]) / 2, -m0[1], 0))); me.materials.clear(); return me
def letters():
    for i, ch in enumerate('TYPEFAC'):
        me = glyph(ch, 2.6, .9); mt = 'inkw_red' if i in (0, 3, 6) else 'inkw_blk'; G = Geo(); rr = random.Random(i); ox, oy = rr.random(), rr.random()
        for p in me.polygons:
            P = [three(me.vertices[v].co) for v in p.vertices]; n = p.normal; front_ = n.y < -.8 or n.y > .8; t = 1.9 if front_ else 1.4; m = mt if front_ else 'endgrain'; ax = 0 if abs(n.x) > abs(n.z) else 1; G.poly(P, m, [((q[0]) / t + ox, q[1] / t + oy) if front_ else ((q[2] / t, q[1] / t) if ax == 0 else (q[0] / t, q[2] / t)) for q in P])
        kit(f'L_{ch}', G.done('L_' + ch, smooth=40), top=2.6, hang=None)
def press():
    """the giant: a C-shaped cast frame behind the lane, its head hanging over it; ram = the plate that comes down"""
    G = Geo(); g = 'greenpaint'; bodyO = [(-2.3, 0), (2.3, 0), (2.3, .5), (2.05, .8), (1.85, 1.6), (1.85, 2.9), (2.1, 3.5), (2.3, 3.75), (2.3, 4.6), (1.7, 4.85), (.9, 5.2), (-.9, 5.2), (-1.7, 4.85), (-2.3, 4.6), (-2.3, 3.75), (-2.1, 3.5), (-1.85, 2.9), (-1.85, 1.6), (-2.05, .8), (-2.3, .5)]
    win = [[(-1.45, .75), (-.12, .75), (-.12, 1.9), (-1.3, 1.9)], [(.12, .75), (1.45, .75), (1.3, 1.9), (.12, 1.9)], [(-1.3, 2.12), (-.12, 2.12), (-.12, 3.2), (-1.3, 3.2)], [(.12, 2.12), (1.3, 2.12), (1.3, 3.2), (.12, 3.2)]]
    G.slab(bodyO, -2.5, -2.05, g, holes=win, bevel=.05); G.slab([(-2.0, 0), (2.0, 0), (1.7, 3.4), (-1.7, 3.4)], -3.3, -3.1, 'castiron', bevel=.0); G.box((0, .2, -2.7), (4.5, .4, 1.3), g, bevel=.05)
    head = [(-2.15, 3.95), (2.15, 3.95), (2.15, 4.55), (1.6, 4.8), (.85, 5.1), (-.85, 5.1), (-1.6, 4.8), (-2.15, 4.55)]; G.slab(head, -2.1, 1.35, g, bevel=.06); G.slab([(a * .86, 4.52 + (b - 4.52) * .80) for a, b in head], 1.35, 1.43, 'red', bevel=.02); G.slab([(a * .82, 4.52 + (b - 4.52) * .72) for a, b in head], 1.43, 1.44, g)
    G.slab(rrect(1.7, .42, .08, 4, (0, 4.5)), 1.44, 1.48, 'brass', bevel=.015); bolts(G, [(sx * 1.85, y, 1.36) for sx in (-1, 1) for y in (4.1, 4.42)] + [(x, 4.02, 1.36) for x in (-1.2, -.6, 0, .6, 1.2)], .055); bolts(G, [(sx * .76, 4.5 + sy * .14, 1.48) for sx in (-1, 1) for sy in (-1, 1)], .03)
    for sx in (-1, 1):
        G.lathe((sx * 1.62, 0, -1.68), [(.30, 0), (.30, .14), (.2, .22), (.15, .3), (.15, 3.7), (.22, 3.8), (.22, 3.96)], 'steel', 20); bolts(G, [(sx * 2.02, y, -2.05) for y in (.5, 3.95, 4.3)] + [(sx * 1.98, y, -2.05) for y in (1.2,)], .05)
    # flywheel, gears, belt wheel on the right behind; oil cups and lever
    G.cyl((-2.5, 4.35, -2.75), (2.75, 4.35, -2.75), .11, 'steel', 14)
    for sx in (-1, 1): G.box((sx * 1.5, 4.9, -2.7), (.5, .5, .7), g, bevel=.05)
    wheel(G, (2.0, 2.1, -1.95), .72, .13, 'red', 6, .13, .14, .4); gear(G, (1.05, 1.36, -1.96), .5, .14, 'castiron', 26, hub=.12); gear(G, (.28, 1.25, -1.96), .24, .14, 'steel', 13, hub=.08); gear(G, (-.72, 2.62, -1.96), .56, .14, 'castiron', 30, hub=.12); gear(G, (.06, 2.86, -1.96), .22, .14, 'brass', 12, hub=.08)
    for x in (-1.75, -.6, .6, 1.75): G.lathe((x, 4.86 if abs(x) > 1 else 5.16, .9), [(.07, 0), (.07, .1), (.1, .12), (.1, .22), (.03, .27), (.03, .33), (0, .34)], 'brass', 12)
    G.cyl((-2.0, 1.4, -1.9), (-2.45, 2.5, -1.75), .04, 'steel', 8); G.lathe((-2.46, 2.53, -1.75), [(0, -.09), (.08, -.05), (.09, .02), (.05, .08), (0, .09)], 'red', 12); G.cyl((-2.0, 1.4, -2.1), (-2.0, 1.4, -1.82), .1, 'castiron', 12)
    G.box((0, .012, .0), (3.3, .024, 2.7), 'steel', bevel=.008); [G.box((0, .02, s * 1.42), (3.5, .04, .1), 'castiron', bevel=.01) for s in (-1, 1)]
    for sx in (-1, 1): G.cyl((sx * 1.1, 4.0, -.2), (sx * 1.1, 3.72, -.2), .19, 'castiron', 18); G.cyl((sx * 1.1, 4., -.2), (sx * 1.1, 3.5, -.2), .1, 'steel', 14)
    G.tube([(-1.95, 4.1, 1.0), (-2.4, 4.0, .8), (-2.42, 3.2, -.6), (-2.15, 2.9, -2.)], .04, 'rubber', 7); lampy = 3.86; G.lathe((1.5, lampy, .9), [(0, .0), (.07, .02), (.09, .06)], 'glow_warm', 10)
    o = kit('press', G.done('press', smooth=40), top=5.2, points=dict(ram=[0, 3.4, 0]), hang=None, dens=.9, lamps=[((1.5, 3.74, .9), 16, WARM, .06)])
    C = Geo(); y = 3.4; C.box((0, y + .10, 0), (3.0, .16, 2.55), 'steel', bevel=.025); C.box((0, y + .27, 0), (2.8, .20, 2.4), 'castiron', bevel=.04); C.box((0, y + .012, 0), (2.72, .03, 2.3), 'rubber', bevel=.006)
    for x in (-1.0, -.5, 0, .5, 1.0): C.slab([(x - .05, y + .36), (x + .05, y + .36), (x + .05, y + .52), (x - .05, y + .52)], -1.1, 1.1, 'castiron', bevel=.0, back=True)
    for x in (-1.1, 1.1): C.cyl((x, y + .3, -.2), (x, y + 1.5, -.2), .085, 'steel', 14)
    C.cyl((0, y + .3, -.2), (0, y + 1.5, -.2), .22, 'steel', 20); bolts(C, [(x, y + .10, 1.276) for x in (-1.3, -.65, 0, .65, 1.3)], .035); [C.box((sx * 1.55, y + .2, -1.1), (.22, .3, .35), 'castiron', bevel=.03) for sx in (-1, 1)]; child(C.done('ram', smooth=40), 'ram', o, (0, y, 0))
def boxface(G, c, w, h, z, mat='print'): G.poly([(c[0] - w / 2, c[1] - h / 2, z), (c[0] + w / 2, c[1] - h / 2, z), (c[0] + w / 2, c[1] + h / 2, z), (c[0] - w / 2, c[1] + h / 2, z)], mat, [(0, 0), (1, 0), (1, 1), (0, 1)])
def dressings():
    r = random.Random(3)
    # bale: layers of pressed paper, four straps, a stencil board
    G = Geo(); s = 2.2; n = 20; y = 0.
    for i in range(n): h = s / n; G.rbox((r.uniform(-.018, .018), y + h / 2, r.uniform(-.018, .018)), (s - r.uniform(0, .05), h + .012, s - r.uniform(0, .05)), 'paperedge', .03, 1); y += h
    for x in (-.72, -.24, .24, .72): [G.box((x, y_, z_), d, 'leather') for y_, z_, d in ((s / 2, s / 2 + .008, (.06, s + .02, .014)), (s / 2, -s / 2 - .008, (.06, s + .02, .014)), (s + .01, 0, (.06, .014, s + .03)))]; G.box((x, 1.72, s / 2 + .02), (.12, .1, .03), 'steel', bevel=.008)
    G.slab(rrect(1.36, 1.0, .03, 2, (0, 1.12)), s / 2 + .012, s / 2 + .035, 'board', bevel=.006); boxface(G, (0, 1.12), 1.3, .94, s / 2 + .037); kit('bale', G.done('bale', smooth=40), top=s, hang=None, points=dict(print=[0, 1.12, 1.137]))
    # slot: a brick wall with a letterbox at the floor
    G = Geo(); w, h, d = 3., 6., 2.6; o = .62; G.box((0, o + .16 + (h - o - .16) / 2, 0), (w, h - o - .16, d), 'brick', skip=((0, -1, 0),)); G.box((0, o + .1, 0), (w + .06, .2, d + .08), 'castiron', bevel=.012, along=0); G.box((0, o + .02, d / 2 + .05), (w + .06, .04, .16), 'castiron'); G.box((0, h + .06, 0), (w + .16, .14, d + .16), 'concrete', bevel=.015)
    G.box((0, .012, 0), (w, .024, d), 'steel', bevel=.005); bolts(G, [(x, o + .1, d / 2 + .04) for x in np.arange(-1.3, 1.4, .43)], .035); G.box((0, o + .28 + .1, d / 2 + .01), (w, .06, .05), 'whitebrick'); 
    for x in (-1.0, 1.0): hung(G, x * .62, 4.6, d / 2 + .012, 2 if x < 0 else 7, 1.0, 0, .0, False)
    [G.box((sx * .62 + a, 4.6 - b, d / 2 + .02), (.04, .04, .012), 'steel') for sx in (-1, 1) for a in (-.46, .46) for b in (.04, 1.46)]
    for sx in (-1, 1): G.box((sx * (w / 2 - .02), .33, d / 2 - .1), (.10, .66, .2), 'castiron', bevel=.01); G.box((sx * (w / 2 - .02), .33, -d / 2 + .1), (.10, .66, .2), 'castiron', bevel=.01)
    kit('slot', G.done('slot'), top=6.13, hang=None, points=dict(opening=[0, .31, 0]))
    # conveyor
    G = Geo(); L, H, D = 5., 1., 1.7; 
    for sz in (-1, 1): G.box((0, H - .14, sz * (D / 2 + .05)), (L - .1, .26, .08), 'greenpaint', bevel=.012, along=0); G.box((0, H - .03, sz * (D / 2 + .05)), (L - .1, .03, .14), 'steel', along=0)
    for x in (-2.1, 0, 2.1): [G.box((x, (H - .26) / 2, sz * (D / 2 + .03)), (.12, H - .26, .10), 'greenpaint') for sz in (-1, 1)]; G.box((x, .3, 0), (.08, .08, D), 'greenpaint'); [G.box((x, .02, sz * (D / 2 + .03)), (.3, .04, .24), 'greenpaint', bevel=.008) for sz in (-1, 1)]
    for x in np.arange(-2.0, 2.1, .5): G.cyl((x, H - .13, -D / 2), (x, H - .13, D / 2), .06, 'steel', 10); G.cyl((x, H - .13, D / 2 + .09), (x, H - .13, D / 2 + .12), .04, 'steel', 8)
    for sx in (-1, 1): G.cyl((sx * (L / 2 - .13), H - .13, -D / 2 - .1), (sx * (L / 2 - .13), H - .13, D / 2 + .13), .115, 'steel', 16)
    G.box((1.3, .45, D / 2 - .1), (.7, .45, .4), 'castiron', bevel=.03); G.cyl((1.0, .45, D / 2 + .1), (1.0, .45, D / 2 + .18), .16, 'red', 16); o = kit('belt', G.done('belt'), top=H, hang=None)
    C = Geo(); R = .125; N = 40; yc = H - .125; xe = L / 2 - .13; P = [(-xe + 2 * xe * i / N, H) for i in range(N + 1)] + [(xe + R * math.sin(math.radians(a)), yc + R * math.cos(math.radians(a))) for a in range(30, 181, 30)] + [(xe - 2 * xe * i / 4, H - .25) for i in range(1, 5)] + [(-xe - R * math.sin(math.radians(a)), yc - R * math.cos(math.radians(a))) for a in range(30, 181, 30)]; l = 0
    for a, b in zip(P, P[1:]): e = math.dist(a, b); C.poly([(a[0], a[1], D / 2), (b[0], b[1], D / 2), (b[0], b[1], -D / 2), (a[0], a[1], -D / 2)], 'beltmat', [(l, 0), (l + e, 0), (l + e, 1), (l, 1)], n=((b[1] - a[1]) * -1, (b[0] - a[0]), 0)); l += e
    child(C.done('belt_surface', smooth=60), 'belt', o)
    # push button on a post
    G = Geo(); G.lathe((0, 0, 0), [(.42, 0), (.42, .05), (.3, .1), (.11, .16), (.10, .85)], 'yellow', 20); G.rbox((0, 1.05, 0), (.95, .5, .95), 'yellow', .07, 3); G.box((0, 1.05, .478), (.7, .3, .012), 'rubber'); [G.poly([(x, .92, .486), (x + .09, .92, .486), (x + .19, 1.18, .486), (x + .10, 1.18, .486)], 'yellow') for x in (-.32, -.12, .08)]
    G.lathe((0, 1.3, 0), [(.42, 0), (.42, .05), (.36, .07), (.33, .07), (.33, .02)], 'steel', 28); bolts(G, [(sx * .4, 1.3, sz * .4) for sx in (-1, 1) for sz in (-1, 1)], .03, 'steel', (0, 1, 0)); G.tube([(.2, .9, -.45), (.3, .5, -.6), (.3, .06, -.6), (.9, .04, -.9)], .04, 'rubber', 6); o = kit('button', G.done('button', smooth=45), top=1.55, hang=None)
    C = Geo(); C.lathe((0, 1.3, 0), [(.13, 0), (.13, .08), (.40, .10), (.43, .15), (.41, .22), (.25, .27), (0, .285)], 'red', 32); child(C.done('cap', smooth=50), 'cap', o, (0, 1.32, 0))
    # station clock
    G = Geo(); R = 1.13; cy = 1.47; G.lathe((0, 0, 0), [(.52, 0), (.52, .06), (.36, .12), (.16, .2), (.13, .34), (.2, .4)], 'enamel', 24); M = (90, 0, 0); G.lathe((0, cy, 0), [(R - .06, -.24), (R, -.18), (R, .18), (R - .03, .24), (R - .10, .25), (R - .11, .2)], 'enamel', 48, rot=M); G.lathe((0, cy, 0), [(R - .11, .25), (R - .135, .265), (R - .16, .25), (R - .16, .19)], 'brass', 48, rot=M); G.lathe((0, cy, 0), [(0, -.24), (R - .06, -.24)][::-1], 'enamel', 48, rot=M)
    q = R - .12; G.poly([(q * math.cos(2 * math.pi * i / 48), cy + q * math.sin(2 * math.pi * i / 48), .2) for i in range(48)], 'dial', [(.5 + .5 * math.cos(2 * math.pi * i / 48), .5 + .5 * math.sin(2 * math.pi * i / 48)) for i in range(48)]); G.lathe((0, cy, .2), [(.07, 0), (.07, .045), (.04, .06), (0, .06)], 'brass', 16, rot=M); o = kit('clock', G.done('clock', smooth=40), top=2.6, hang=None, points=dict(face=[0, cy, .2]))
    for n_, L_, w_, z_ in (('hour', .52, .10, .215), ('minute', .82, .07, .232)): C = Geo(); C.slab([(-w_ / 2, cy - .16), (w_ / 2, cy - .16), (w_ * .62, cy + L_ * .6), (0, cy + L_), (-w_ * .62, cy + L_ * .6)], z_, z_ + .012, 'rubber', bevel=.0); child(C.done(n_), n_, o, (0, cy, 0))
def tools():
    # rubber stamp: origin at the rubber's underside
    G = Geo(); w, d = 2.2, 1.5; G.rbox((0, .10, 0), (w, .2, d), 'rubber', .03, 2); G.rbox((0, .33, 0), (w + .06, .28, d + .06), 'enamelred', .05, 3); G.slab(rrect(1.5, .14, .02, 2, (0, .33)), d / 2 + .03, d / 2 + .045, 'brass', bevel=.004); G.lathe((0, .46, 0), [(.42, 0), (.42, .06), (.30, .12), (.20, .3), (.17, .62), (.22, 1.0), (.33, 1.35), (.43, 1.65), (.48, 1.9), (.49, 2.05), (.47, 2.2), (.41, 2.34), (.31, 2.45), (.17, 2.525), (0, 2.55)], 'handle', 32, tile=1.6); G.lathe((0, .60, 0), [(.29, 0), (.31, .03), (.29, .06)], 'brass', 32)
    kit('stamp', G.done('stamp', smooth=45), top=3.0, hang=0.)
    # power plug: pins to the right
    G = Geo(); y = .7; P = [(0, .33), (.05, .55), (.22, .64), (.62, .66), (.95, .62), (1.05, .5), (1.05, .47)]; n = 20
    S = [(-.95, .16, .16), (-.75, .22, .22), (-.6, .34, .36), (-.45, .52, .55), (-.2, .63, .65), (-.12, .69, .70), (-.06, .69, .70), (-.03, .64, .65), (.03, .64, .65), (.06, .69, .70), (.12, .69, .70), (.15, .64, .65), (.21, .64, .65), (.24, .69, .70), (.52, .67, .70), (.58, .60, .64)]; ring_ = [[Vector((x, y + b * (abs(math.sin(q)) ** .72) * math.copysign(1, math.sin(q)), a * (abs(math.cos(q)) ** .72) * math.copysign(1, math.cos(q)))) for q in [2 * math.pi * k / n for k in range(n)]] for x, a, b in S]
    for i in range(len(S) - 1):
        for k in range(n): j = (k + 1) % n; c = [ring_[i][k], ring_[i][j], ring_[i + 1][j], ring_[i + 1][k]]; G.poly(c, 'plugblack', n=sum((v - Vector((v.x, y, 0)) for v in c), Vector()))
    G.poly(ring_[-1], 'plugblack', n=(1, 0, 0))
    for z in (-.3, .3): G.rbox((.88, y, z), (.66, .16, .2), 'brass', .03, 2); G.box((.62, y, z), (.08, .24, .28), 'steel', bevel=.01)
    for i in range(6): G.lathe((-.98 - i * .09, y, 0), [(.15 - i * .008, 0), (.15 - i * .008, .06), (.11, .07)], 'plugblack', 14, rot=(0, 0, 90)) if 0 else G.cyl((-1.02 - i * .09, y, 0), (-.955 - i * .09, y, 0), .165 - i * .01, 'plugblack', 14)
    G.tube([(-.9, y, 0), (-1.25, y - .02, 0), (-1.4, y - .12, .0), (-1.48, y - .34, .03), (-1.42, .22, .1), (-1.25, .1, .2), (-1.0, .095, .42)], .09, 'plugblack', 10); kit('plug', G.done('plug', smooth=50), top=1.4, hang=None, points=dict(pins=[1.21, y, 0]))
    # the socket in its pier: looks to the left
    G = Geo(); w, h = 3.4, 4.4; z0, z1 = -2.3, 1.0; hy, hz = .95, .85; G.box((.06, h / 2, (z0 + z1) / 2), (w - .12, h, z1 - z0), 'brick', skip=((0, -1, 0),)); G.box((.03, h + .07, (z0 + z1) / 2), (w + .02, .16, z1 - z0 + .16), 'concrete', bevel=.015); G.box((.06, .14, (z0 + z1) / 2), (w - .06, .28, z1 - z0 + .06), 'concrete', bevel=.01)
    x = -w / 2 + .06; G.rbox((x - .10, .95, 0), (.34, 1.74, 1.9), 'white', .10, 3); G.cyl((x - .275, .7 + .0, 0), (x - .29, .7, 0), .60, 'steel', 32); G.cyl((x - .291, .7, 0), (x - .292, .7, 0), .54, 'rubber', 32); [G.box((x - .294, .7, z), (.01, .19, .23), 'brass') for z in (-.3, .3)]; bolts(G, [(x - .27, 1.62, z) for z in (-.7, .7)], .05, 'brass', (-1, 0, 0))
    f = z1; G.rbox((-.55, 1.9, f + .1), (.8, 1.1, .3), 'greenpaint', .04, 2); G.box((-.55, 1.9, f + .26), (.62, .9, .02), 'greenpaint', bevel=.008); G.tube([(-.55, 1.35, f + .1), (-.55, .95, f + .1), (-.7, .8, f + .1), (-1.55, .8, f + .1)], .055, 'steel', 8); G.tube([(-.55, 2.45, f + .1), (-.55, 3.3, f + .1)], .055, 'steel', 8); G.cyl((-.28, 1.9, f + .27), (-.28, 1.9, f + .33), .05, 'castiron', 10); G.box((-.28, 2.03, f + .34), (.05, .34, .05), 'red', bevel=.012)
    G.slab([(-.72, 1.86), (-.60, 1.86), (-.64, 1.62), (-.46, 1.96), (-.58, 1.96), (-.52, 2.2)][::1], f + .27, f + .28, 'yellow') if 0 else None; bolts(G, [(-.55 + a * .33, 1.9 + b * .47, f + .25) for a in (-1, 1) for b in (-1, 1)], .025)
    G.lathe((-.55, 3.42, f + .1), [(.2, -.12), (.2, 0), (.17, .02)], 'castiron', 18); G.lathe((-.55, 3.44, f + .1), [(.15, 0), (.16, .16), (.11, .27), (0, .31)], 'glow_ok', 18); [G.tube([(-.55 + .18 * math.cos(a), 3.42, f + .1 + .18 * math.sin(a)), (-.55 + .18 * math.cos(a), 3.66, f + .1 + .18 * math.sin(a)), (-.55, 3.82, f + .1)], .012, 'castiron', 4) for a in np.arange(0, 6.28, 1.05)]
    poster(G, .85, 1.7, f + .012, 0, 1.1); kit('socket', G.done('socket', smooth=45), top=4.55, hang=None, points=dict(socket=[round(x - .29, 3), .7, 0], lamp=[-.55, 3.6, 1.1]))
    # roller shutter
    G = Geo(); w, h = 4.2, 4.6; [G.box((sx * (w / 2 - .12), h / 2 - .25, 0), (.24, h - .5, .42), 'greenpaint', bevel=.02) for sx in (-1, 1)]; G.rbox((0, h - .32, 0), (w, .64, .8), 'greenpaint', .05, 2); bolts(G, [(sx * (w / 2 - .12), y, .21) for sx in (-1, 1) for y in (.3, 1.4, 2.5, 3.6)], .04); G.box((w / 2 - .12, 1.6, .28), (.2, .5, .14), 'yellow', bevel=.02); [G.lathe((w / 2 - .12, 1.72 - .22 * i, .35), [(.055, 0), (.05, .03), (0, .035)], ('enamel', 'red')[i], 12, rot=(90, 0, 0)) for i in range(2)]; chain(G, -w / 2 + .1, h - .5, 1.0, .3, .04)
    for i in range(9): x = -w / 2 + .35 + i * .42; G.poly([(x, h - .60, .402), (x + .2, h - .60, .402), (x + .34, h - .46, .402), (x + .14, h - .46, .402)], 'yellow') if x < w / 2 - .5 else None
    o = kit('shutter', G.done('shutter', smooth=40), top=h, hang=None); C = Geo(); W = w - .3; n = 26; H = h - .55
    for i in range(n): y0, y1 = H * i / n, H * (i + 1) / n; ym = (y0 + y1) / 2; [C.poly([(-W / 2, a, za), (W / 2, a, za), (W / 2, b, zb), (-W / 2, b, zb)], 'shuttermat') for a, b, za, zb in ((y0, y0 + .02, .0, .0), (y0 + .02, ym, .0, .055), (ym, y1, .055, .0))]; [C.poly([(-W / 2, b, zb), (W / 2, b, zb), (W / 2, a, za), (-W / 2, a, za)], 'shuttermat') for a, b, za, zb in ((y0, ym, -.02, -.06), (ym, y1, -.06, -.02))]
    C.box((0, .06, 0), (W, .12, .10), 'castiron', bevel=.012); C.box((0, .55, .07), (.5, .06, .06), 'steel', bevel=.01); child(C.done('curtain', smooth=25), 'curtain', o)
    # spikes
    G = Geo(); G.box((0, .04, 0), (2.4, .08, 2.6), 'steel', bevel=.012); [G.cyl((x, .08, z), (x, .088, z), .115, 'rubber', 12) for x in np.arange(-1., 1.01, .4) for z in (-.9, -.3, .3, .9)]; bolts(G, [(sx * 1.1, .08, sz * 1.2) for sx in (-1, 1) for sz in (-1, 1)], .05, 'castiron', (0, 1, 0)); o = kit('spikes', G.done('spikes'), top=.08, hang=None); C = Geo()
    for x in np.arange(-1., 1.01, .4):
        for z in (-.9, -.3, .3, .9): C.cyl((x, .0, z), (x, .30, z), .085, 'steel', 12, cap=False); C.cyl((x, .30, z), (x, .83, z), .10, 'red', 12, r2=.004, cap=False)
    child(C.done('teeth', smooth=50), 'teeth', o, (0, 0, 0))
    # hanging sheet for the page's own print; drum; block; arrow
    G = Geo(); w, h = 1.5, 2.1; n = 8; P = lambda a, b: (a * w, h * (1 - b) + 0, .05 * math.sin(b * 2.4 + .3) * (1 + .4 * a))
    for i in range(n): a, b = i / n, (i + 1) / n; G.poly([P(-.5, b), P(.5, b), P(.5, a), P(-.5, a)], 'print', [(0, 1 - b), (1, 1 - b), (1, 1 - a), (0, 1 - a)]); G.poly([Vector(P(-.5, a)) - Vector((0, 0, .006)), Vector(P(.5, a)) - Vector((0, 0, .006)), Vector(P(.5, b)) - Vector((0, 0, .006)), Vector(P(-.5, b)) - Vector((0, 0, .006))], 'paper')
    [G.box((sx * .6, h, .0), (.05, .2, .08), 'wood') for sx in (-1, 1)]; kit('sheet', G.done('sheet', smooth=60), hang=.9)
    G = Geo(); R, L = .6, 1.75; prof = [(R - .05, -L / 2), (R, -L / 2 + .02), (R, -L / 2 + .06), (R - .02, -L / 2 + .08), (R - .02, -.32), (R + .015, -.29), (R - .02, -.26), (R - .02, .26), (R + .015, .29), (R - .02, .32), (R - .02, L / 2 - .08), (R, L / 2 - .06), (R, L / 2 - .02), (R - .05, L / 2)]; G.lathe((0, R, 0), prof, 'drumblue', 36, rot=(90, 0, 0)); [G.lathe((0, R, s * (L / 2 - .05)), [(R - .04, 0), (0, .001)], 'drumblue', 36, rot=(90 * s, 0, 0)) for s in (-1, 1)]; G.cyl((.28, R + .22, L / 2 - .05), (.28, R + .22, L / 2 - .01), .09, 'steel', 14); G.cyl((-.3, R - .2, L / 2 - .05), (-.3, R - .2, L / 2 - .02), .05, 'steel', 10); G.lathe((0, R, L / 2 - .045), [(.40, 0), (0, .002)], 'paper', 28, rot=(90, 0, 0)); G.lathe((0, R, L / 2 - .042), [(.30, 0), (0, .002)], 'inkmag', 28, rot=(90, 0, 0)); kit('drum', G.done('drum', smooth=40), top=1.2, hang=None)
    G = Geo(); G.box((0, .4, 0), (2., .8, 1.4), 'endgrain', bevel=.03, along=0); G.box((0, .4, 0), (2.012, .22, 1.412), 'red', bevel=.0); kit('block', G.done('block'), top=.8, hang=None)
    G = Geo(); k = 1.5 / 19; O = [(0, 19), (0, 2.6), (4.0, 6.4), (6.8, 0), (9.6, 1.2), (6.9, 7.4), (12.4, 7.4)]; O = [((a - 5.2) * k, b * k) for a, b in O]; G.slab(O, -.16, .16, 'arrow', bevel=.045, back=True); kit('cursor', G.done('cursor', smooth=50), top=1.5, hang=0.)
def kits():
    mats(); surf('inkw_blk', 'ink_black', 1., mr=True, px=(768, 512, 256)); surf('inkw_red', 'ink_red', 1., mr=True, px=(768, 512, 256)); surf('endgrain', 'oak_veneer_01', 1.4, tint=(.95, .85, .70), rough=.6, px=(512, 256, 0)); surf('dial', 'dial', 1., rough=.25, nor=0, px=(1024, 0, 0)); surf('print', col=(.84, .79, .68), rough=.85); surf('beltmat', 'scuffed', 1., tint=(.09, .09, .10), rough=.7, px=(512, 256, 0)); surf('enamelred', 'smudge', 1.7, tint=(.62, .03, .02), mr=True, px=(512, 0, 512)); surf('handle', 'walnut_veneer', 1.6, tint=(1.5, 1.1, .8), rough=.28, px=(512, 256, 0)); surf('plugblack', col=(.05, .05, .055), rough=.38); surf('glow_ok', col=(.15, 1., .35), emit=3); surf('shuttermat', 'scuffed', 1.7, tint=(.42, .45, .46), rough=.4, nor=0, px=(512, 0, 0)); surf('drumblue', 'blue_metal_plate', 2., tint=(.9, .95, 1.), rough=.4, px=(512, 256, 0)); surf('arrow', col=(.85, .85, .85), rough=.12)
    press(); dressings(); letters(); tools(); merge('kit')
def dress(): return [('press', (11, 0, 0), 0), ('bale', (15.6, 0, 0), 0), ('L_T', (27.5, 0, 0), 0), ('L_Y', (30., 0, 0), 0), ('L_P', (32.4, 0, 0), 0), ('clock', (4.6, 0, -2.6), 0), ('button', (6.6, 0, 0), 0), ('belt', (47, 0, 0), 0), ('stamp', (52., .9, 0), 0), ('plug', (66.5, 0, 0), 0), ('socket', (71.2, 0, 0), 0), ('drum', (56, 0, 0), 0), ('spikes', (59, 0, 0), 0), ('cursor', (20., 1.4, 0), 0), ('slot', (75.6, 0, 0), 0)]
