"""Kit of the report mine: the cart made of a filing cabinet, the batch wagon, trestles, billboard, sorting gate …"""
from kit import *
import yahoo as Y
def Y_(n): return getattr(Y, n)
def wheel(name, r=.3, t=.1):
    """a cast flanged wheel, axis along z, centre at the origin, tread at z −t/2 … t/2, flange inside (−z side gets the hub too)"""
    G = Geo(); G.lathe((0, 0, -t / 2), [(0, -.02), (.05, -.02), (.06, 0), (r * .5, .015), (r * .72, .03), (r * .78, -.01), (r * 1.1, -.012), (r * 1.1, .018), (r, .03), (r * .985, t), (r * .8, t + .004), (r * .74, t - .035), (r * .4, t - .05), (r * .3, t - .01), (r * .28, t + .035), (.05, t + .04), (0, t + .04)], 'iron', 22, rot=(90, 0, 0))
    for k in range(6): a = k * math.pi / 3; G.box((math.cos(a) * r * .55, math.sin(a) * r * .55, t * .28), (r * .5, .045, .03), 'rust', rot=(0, 0, math.degrees(a)))
    o = G.done(name, smooth=40); return o
def spin(parent, name, x, y, z, r, side):
    o = wheel(name, r)
    if side < 0: turn(o, 'y', 180)
    xf(o, Matrix.Translation(V(x, y, z))); child(o, name, parent, (x, y, z))
def dent(seed, a): return lambda x, y: a * noise.noise(Vector((x * 1.6 + seed, y * 1.9, seed))) - a * 1.6 * math.exp(-((x - .35) ** 2 + (y - .95) ** 2) / .05)
def tub(G, L, y0, y1, D, mat, a=.045):
    """steel sides of an open box, dented, with thickness and a folded rim"""
    P = Y.patch
    for s in (-1, 1):
        q = dent(3.1 * s, a); f = lambda u, v, o=0.: (-L / 2 + L * u, y0 + (y1 - y0) * v, s * (D / 2 - o) + s * q(-L / 2 + L * u, y0 + (y1 - y0) * v) * min(1, 8 * u, 8 * (1 - u), 9 * v, 9 * (1 - v)))
        P(G, f, 14, 5, mat, flip=s < 0); P(G, lambda u, v: f(u, v, .03), 14, 5, mat, flip=s > 0)
    for s in (-1, 1):
        q = dent(7.7 * s, a * .7); f = lambda u, v, o=0.: (s * (L / 2 - o) + s * q(D * (u - .5), y0 + (y1 - y0) * v) * min(1, 6 * u, 6 * (1 - u), 6 * v, 6 * (1 - v)), y0 + (y1 - y0) * v, D / 2 - D * u)
        P(G, f, 8, 5, mat, flip=s < 0); P(G, lambda u, v: f(u, v, .03), 8, 5, mat, flip=s > 0)
    for s in (-1, 1): G.box((0, y1, s * (D / 2 - .01)), (L + .05, .045, .07), mat, bevel=.014, along=0); G.box((s * (L / 2 - .01), y1, 0), (.07, .045, D), mat, bevel=.014, along=2)
def cart():
    G = Geo(); L, D, y0, y1 = 2.14, 1.18, .5, 1.33; m = 'cab_green'; tub(G, L, y0, y1, D, m); G.box((0, y0 + .02, 0), (L - .06, .05, D - .06), 'rust')
    for i in (1, 2, 3): x = -L / 2 + L * i / 4; G.box((x, y1 - .02, 0), (.05, .06, D - .05), m, bevel=.01, along=2)      # the rails between the drawers that are gone
    g = Geo(); Y.dfront(g, 0, .5, 0, m); Y.merge(G, g, Matrix.Translation(V(L / 2 + .055, .94, 0)) @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Diagonal((1.45, 1, 1.35, 1)))       # one drawer front riveted on as a nose
    for x in (-.95, -.32, .32, .95):
        for y in (y0 + .06,): [G.lathe((x, y, s * (D / 2 + .012)), [(.024, 0), (.018, .014), (0, .02)], 'chrome', 6, rot=(90 * s, 0, 0)) for s in (-1, 1)]
    for s in (-1, 1): G.box((0, .4, s * .47), (2.3, .14, .1), 'timber', bevel=.015, along=0); [G.box((x, .31, s * .47), (.24, .12, .14), 'iron', bevel=.02) for x in (-.68, .68)]
    for x in (-.68, .68): G.cyl((x, .3, -.62), (x, .3, .62), .035, 'iron', 8)
    for s in (-1, 1): G.box((s * 1.2, .42, 0), (.09, .17, .9), 'timber', bevel=.02, along=2); G.cyl((s * 1.24, .42, 0), (s * 1.36, .42, 0), .05, 'iron', 8); G.lathe((s * 1.36, .42, 0), [(0, 0), (.1, .0), (.1, .035), (0, .045)], 'iron', 12, rot=(0, 0, -90 * s))
    o = kit('cart', G.done('cart'), top=.55, points=dict(rim=(0, y1, .55), left=(-1., y1, 0), right=(1., y1, 0)), dens=1.3)
    for i, (x, s) in enumerate(((-.68, 1), (.68, 1), (-.68, -1), (.68, -1))): spin(o, f'cart_w{i}', x, .3, .62 * s, .3, s)
def wagon():
    r = random.Random(4); G = Geo(); L = 6.5
    for i in range(33): G.box((-L / 2 + .1 + i * .197, .8, 0), (.188, .07, 1.75 + r.uniform(-.05, .05)), 'planks', bevel=.008, rot=(0, r.uniform(-.5, .5), 0), along=2)
    for s in (-1, 1): G.box((0, .66, s * .5), (L, .2, .12), 'timber', bevel=.02, along=0); G.box((0, .66, s * .84), (L, .16, .05), 'rust', bevel=.012, along=0); [G.box((x, .74, s * .88), (.09, .34, .05), 'iron', bevel=.01) for x in (-2.9, -1.5, 0, 1.5, 2.9)]
    for x in (-2.45, -1.65, 1.65, 2.45): G.cyl((x, .3, -.62), (x, .3, .62), .035, 'iron', 8); [G.box((x, .42, s * .5), (.26, .3, .14), 'iron', bevel=.03) for s in (-1, 1)]
    for s in (-1, 1): G.box((s * 3.32, .62, 0), (.12, .22, 1.2), 'timber', bevel=.02, along=2); G.cyl((s * 3.38, .6, 0), (s * 3.55, .6, 0), .05, 'iron', 8); G.lathe((s * 3.55, .6, 0), [(0, 0), (.12, .0), (.12, .035), (0, .045)], 'iron', 12, rot=(0, 0, -90 * s))
    x = -3.1
    while x < 2.7:                 # one level layer of boxes and bundles to run on, the last ones stacked higher at the back
        w = r.choice((.78, .82, .9)); w = min(w, 3.15 - x)
        for z in (.45, -.27):
            if r.random() < .72: Y.abox(G, w - .03, .63, .68, Y.at(x + w / 2, .845, z, r.uniform(-1.5, 1.5)), r)
            else: Y.bundle(G, w - .08, .645, .62, r, Y.at(x + w / 2, .845, z, r.uniform(-4, 4)))
        x += w
    for s in (-1, 1): G.tube([(s * 1.7, .8, .9), (s * 1.7, 1.42, .84), (s * 1.7, 1.515, .78), (s * 1.7, 1.51, -.56), (s * 1.7, 1.4, -.66), (s * 1.7, .8, -.88)], .018, 'rope', 6)
    o = kit('wagon', G.done('wagon'), top=1.5, dens=1.)
    for i, (x, s) in enumerate([(x, s) for s in (1, -1) for x in (-2.45, -1.65, 1.65, 2.45)]): spin(o, f'wagon_w{i}', x, .3, .62 * s, .3, s)
def bent(G, x, h, r, w0=.75, w1=1.15, w=.22):
    b = Y.beam
    for s in (-1, 1): b(G, (x, 0, s * w1), (x, h - .22, s * w0), w)
    b(G, (x, h - .12, -w0 - .35), (x, h - .12, w0 + .35), w * 1.1); G.box((x, .08, 0), (.34, .16, 2 * w1 + .5), 'timber', bevel=.02, along=2)
    if h > 1.6: b(G, (x + w * .6, .3, w1 * .98), (x + w * .6, h - .4, -w0), .1, .17); b(G, (x - w * .6, .3, -w1 * .98), (x - w * .6, h - .4, w0), .1, .17)
def rail():
    r = random.Random(8); G = Geo(); Y.track(G, -2, 2, 1.2, .57, seed=3); [bent(G, x, .94, r, .72, .95) for x in (-1.45, 1.45)]; [Y.beam(G, (-2, .83, s * .62), (2, .83, s * .62), .2, .22) for s in (-1, 1)]; kit('rail', G.done('rail'), top=1.2)
def trestle():
    r = random.Random(9); G = Geo(); h = 3.5; [bent(G, x, h - .3, r, .72, 1.25, .24) for x in (-2.4, 0, 2.4)]; [Y.beam(G, (-3, h - .2, s * .62), (3, h - .2, s * .62), .22, .24) for s in (-1, 1)]
    for i in range(24): G.box((-2.88 + i * .25, h - .04, r.uniform(-.03, .03)), (.236, .08, 2.1 + r.uniform(-.1, .1)), 'planks', bevel=.01, rot=(0, r.uniform(-.8, .8), 0), along=2)
    for s in (-1, 1):
        z = 1.05 * s; Y.beam(G, (-2.4, .5, z + .12 * s), (0, h - .7, z * .8 + .1 * s), .1, .17); Y.beam(G, (2.4, .5, z + .12 * s), (0, h - .7, z * .8 + .1 * s), .1, .17); Y.beam(G, (-2.9, 1.7, z * .95 + .14 * s), (2.9, 1.7, z * .95 + .14 * s), .1, .18); [Y.bolt(G, x, 1.7, z * .95 + .2 * s, .04) for x in (-2.4, 0, 2.4) if s > 0]
    kit('trestle', G.done('trestle'), top=h)
def billboard():
    G = Geo(); y0, H, W = 1.15, 1.9, 4.; y1 = y0 + H; G.poly([(-W / 2 + .06, y0 + .06, .05), (W / 2 - .06, y0 + .06, .05), (W / 2 - .06, y1 - .06, .05), (-W / 2 + .06, y1 - .06, .05)], 'print_board', [(0, 0), (1, 0), (1, 1), (0, 1)])
    for c, d, a in (((0, y0 + .03, .05), (W, .1, .12), 0), ((0, y1 - .03, .05), (W, .1, .12), 0), ((-W / 2 + .04, (y0 + y1) / 2, .05), (.1, H, .12), 1), ((W / 2 - .04, (y0 + y1) / 2, .05), (.1, H, .12), 1)): G.box(c, d, 'planks', bevel=.012, along=a)
    for i in range(10): G.box((0, y0 + .1 + i * .19, -.02), (W - .05, .18, .03), 'planks', along=0)
    for s in (-1, 1): Y.beam(G, (s * 1.35, -.1, -.16), (s * 1.35, y1 + .1, -.16), .19); Y.beam(G, (s * 1.35, .05, -1.15), (s * 1.35, 2.5, -.2), .12); G.box((s * 1.35, .06, -.65), (.24, .12, 1.3), 'timber', bevel=.02, along=2)
    G.box((0, y1 + .16, .02), (3.6, .05, .06), 'iron')
    for x in (-1.3, 0, 1.3): G.tube([(x, y1 + .16, 0), (x, y1 + .42, .05), (x, y1 + .5, .3), (x, y1 + .42, .5)], .018, 'iron', 6); G.lathe((x, y1 + .28, .53), [(.17, 0), (.15, .05), (.05, .13), (.03, .17), (0, .17)], 'cab_green', 14, rot=(18, 0, 0)); G.lathe((x, y1 + .285, .53), [(0, -.02), (.06, 0), (.05, .04), (0, .05)], 'glow_lamp', 8)
    kit('billboard', G.done('billboard'), top=y1, lamps=[((x, y1 + .2, .55), 9, (1, .66, .3), .05) for x in (-1.3, 0, 1.3)])
def pillars():
    """squared by hand out of the same layered rock as the canyon: every layer weathers a little differently"""
    W, D, t = 1.7, 1.4, 2.6; per = 2 * (W + D); n = 34; U = sorted({0., 1.} | {i / n for i in range(n)} | {W / per, .5, (2 * W + D) / per})
    for k, h in enumerate((1., 1.7, 2.4, 3.1, 3.8)):
        r = random.Random(40 + k); G = Geo(); s0 = k * 7.3; y = 0; L = []
        while y < h - .02:
            q = r.uniform(.2, .62); q = h - y if h - y - q < .22 else q; L.append((y, q, r.uniform(-.055, .055), 'cliff_cream' if h - y - q < .02 else r.choices(('cliff', 'cliff_cream', 'cliff_dark'), (6, 2, 2))[0] if not L or L[-1][3] == 'cliff' else 'cliff')); y += q
        def pt(u, l, f):
            d = u * per; x, z = (-W / 2 + d, D / 2) if d < W else (W / 2, D / 2 - (d - W)) if d < W + D else (W / 2 - (d - W - D), -D / 2) if d < 2 * W + D else (-W / 2, -D / 2 + (d - 2 * W - D)); y = l[0] + f * l[1]; last = l is L[-1]
            q = Vector((x * 1.3 + s0, y * 1.1, z * 1.3)); ex = min(abs(abs(x) - W / 2) + abs(abs(z) - D / 2), .4); out = (l[2] * (0 if last else 1) - .05 * abs(2 * f - 1) ** 4 + .07 * noise.noise(q * .9) + .035 * noise.noise(q * 2.7 + Vector((0, l[0] * 9, 0)))
                - .10 * max(0, .09 - abs(noise.noise(Vector((x * 1.6 + s0, l[0] * 3.7, z * 1.6))))) / .09 - .10 * max(0, 1 - ex / .16) * (.6 + .8 * noise.noise(q * 1.9)) - .30 * max(0, noise.noise(q * .8 + Vector((5, 3, 1))) - .22) * max(0, 1 - ex / .4) + .10 * max(0, 1 - y / .5))
            if last and f > .9: out = min(out, .02) - .03
            m = 1 + out / .8; return Vector((x * m, y, z * m))
        rows = [(l, f) for l in L for f in ((.05, .5, .95) if l[1] > .3 else (.07, .93))]; rows[0] = (L[0], 0.); rows[-1] = (L[-1], 1.); P = [[pt(u if u < 1 else 0, *q) for q in rows] for u in U]
        for i in range(len(U) - 1):
            for j in range(len(rows) - 1): q = (P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]); G.poly(q, rows[j][0][3], [(a * per / t + s0, p.y / t + s0 * .37) for a, p in zip((U[i], U[i + 1], U[i + 1], U[i]), q)])
        c = Vector((0, h, 0)); T = [p[-1] for p in P]; M_ = [(p + c) / 2 for p in T]
        for i in range(len(U) - 1): [G.poly(q, 'cliff_cream', [(p.x / t + .3, -p.z / t) for p in q], n=(0, 1, 0)) for q in ((T[i], T[i + 1], M_[i + 1], M_[i]), (M_[i], M_[i + 1], c))]
        kit(f'pillar_{k + 1}', G.done(f'pillar_{k + 1}', smooth=38), top=h, dens=.8)
def switch():
    G = Geo(); G.box((0, .07, 0), (1.5, .14, .34), 'timber', bevel=.02, along=0); G.box((0, .2, 0), (.5, .14, .26), 'iron', bevel=.03); [G.prism([(-.16, .24), (.16, .24), (.05, .62), (-.05, .62)], z - .015, z + .015, 'iron', back=True) for z in (-.09, .09)]; G.cyl((0, .55, -.13), (0, .55, .13), .035, 'chrome', 10); [Y.bolt(G, x, .15, .12) for x in (-.6, .6)]
    o = kit('switch', G.done('switch'), points=dict(hinge=(0, .55, 0)), dens=1.4); G = Geo(); G.box((0, 1.15, 0), (.07, 1.3, .035), 'rust', bevel=.01, along=1); G.cyl((0, 1.72, 0), (0, 1.98, 0), .035, 'red', 10); G.lathe((0, 1.98, 0), [(.035, 0), (.055, .04), (.04, .08), (0, .09)], 'red', 10); G.lathe((0, .92, -.09), [(0, 0), (.2, 0), (.21, .02), (.21, .16), (.2, .18), (0, .18)], 'iron', 18, rot=(90, 0, 0)); a = xf(G.done('arm'), Matrix.Identity(4)); child(a, 'switch_arm', o, (0, .55, 0))
def gate():
    r = random.Random(12); G = Geo(); b = Y.beam
    for z in (-1.75, 1.75):
        b(G, (-.0, -.1, z), (0, 5., z), .3); b(G, (-1.1, .0, z), (0, 2.2, z), .16); b(G, (1.1, .0, z), (0, 2.2, z), .16); G.box((0, .1, z), (2.6, .2, .34), 'timber', bevel=.02, along=0)
    b(G, (0, 4.9, -3.5), (0, 4.9, 2.2), .3, .34); b(G, (0, 4.2, -1.75), (0, 4.85, -.95), .14); b(G, (0, 4.2, 1.75), (0, 4.85, .95), .14); b(G, (0, -.1, -3.3), (0, 4.8, -3.3), .24)
    for i, (y, m) in enumerate(((1.25, 'cab_tan'), (2.55, 'cab_green'), (3.85, 'cab_grey'))):          # three chutes that lead away to the right, behind the track
        def f(x, dy=0., y=y): return y - (x + .3) * .2 + dy
        x0, x1 = -.6, 2.6; z0, z1 = -3.05, -1.95
        G.poly([(x0, f(x0), z1), (x1, f(x1), z1), (x1, f(x1), z0), (x0, f(x0), z0)], m, n=(0, 1, 0)); G.poly([(x0, f(x0, -.03), z1), (x1, f(x1, -.03), z1), (x1, f(x1, -.03), z0), (x0, f(x0, -.03), z0)], 'rust', n=(0, -1, 0))
        for z, s in ((z0, 1), (z1, -1)):
            for e, nn in ((0, s), (.03, -s)): zz = z - s * e; G.poly([(x0, f(x0, -.05), zz), (x1, f(x1, -.05), zz), (x1, f(x1, .42), zz), (x0, f(x0, .42), zz)], m if e else 'rust', n=(0, 0, nn))
            b(G, (x0, f(x0, .43), z - s * .015), (x1, f(x1, .43), z - s * .015), .05, None, 'iron', .008)
        for x in (.1, 2.3): b(G, (x, f(x) - .1, z0 - .2), (x, f(x) - .1, z1 + .15), .12)
        Y.bundle(G, .6, .32, .5, r, Y.at(1.1 + i * .25, f(1.1 + i * .25) + .01, -2.5, 12, 0, -11.3)); G.lathe((0, y + .75, -1.52), [(0, 0), (.2, 0), (.2, .02), (0, .025)], ('white', 'red', 'brass')[i], 18, rot=(90, 0, 0))
    b(G, (2.3, -.1, -3.2), (2.3, 3.6, -3.2), .18); b(G, (2.3, -.1, -1.85), (2.3, 3.2, -1.85), .18); [G.box((.0, 4.66, s * .5), (.12, .16, .08), 'iron', bevel=.01) for s in (-1, 1)]; G.cyl((0, 4.62, -.75), (0, 4.62, .75), .04, 'chrome', 10)
    o = kit('gate', G.done('gate'), points=dict(flap=(0, 4.62, 0), chute_0=(.0, 1.25, -2.5), chute_1=(.0, 2.55, -2.5), chute_2=(.0, 3.85, -2.5)), dens=.8); G = Geo(); G.box((0, 3.75, 0), (.05, 1.7, 1.2), 'cab_tan', bevel=.014, along=1); [G.box((.04, y, 0), (.05, .08, 1.24), 'rust', bevel=.01, along=2) for y in (3.0, 3.75, 4.5)]; [G.box((0, 4.6, s * .38), (.1, .14, .16), 'iron', bevel=.02) for s in (-1, 1)]; child(G.done('flap'), 'gate_flap', o, (0, 4.62, 0))
def stones():
    for n, a, w, t, ry in (('boulder_a', 'boulder_01', 2.1, 2600, 30), ('boulder_b', 'namaqualand_boulder_03', 2.4, 2200, 0), ('boulder_c', 'namaqualand_boulder_04', 1.75, 2200, 120)):
        o = ph(a, n, tris=t, px=(1024, 256, 0))['main']; q = tight([o]); scale(o, w / max(q[1][i] - q[0][i] for i in range(3))); turn(o, 'y', ry); base(o); kit(n, o, top=round(tight([o])[1][1], 3), dens=.8)
def small():
    G = Geo(); G.tube([(0, 0, 0), (0, -.9, 0)], .014, 'rope', 6); Y.lampbody(G, 0, -.88, 0, 1.7); kit('lantern', G.done('lantern'), hang=2.2, points=dict(light=(0, -1.4, 0)), dens=1.4)
    G = Geo(); [G.box((x, .42, z), d, 'planks', bevel=.012, along=a) for x, z, d, a in ((0, .36, (.86, .78, .05), 0), (0, -.36, (.86, .78, .05), 0), (-.41, 0, (.05, .78, .7), 2), (.41, 0, (.05, .78, .7), 2))]; G.box((0, .82, 0), (.92, .05, .82), 'planks', bevel=.014, along=0); G.box((0, .02, 0), (.92, .06, .82), 'timber', bevel=.014, along=0); [G.box((sx * .42, .42, sz * .37), (.07, .8, .07), 'iron', bevel=.01, along=1) for sx in (-1, 1) for sz in (-1, 1)]; G.lathe((0, .845, 0), [(.12, 0), (.12, .03), (.06, .05), (.05, .1), (0, .1)], 'brass', 14); [G.lathe((x, .845, .28), [(.045, 0), (.045, .05), (.02, .06), (.02, .1), (0, .1)], 'brass', 8) for x in (-.3, .3)]; G.tube([(-.3, .93, .28), (-.42, .98, .4), (-.6, .5, .6), (-.8, .04, .7), (-1.3, .03, .8)], .02, 'red', 6); G.tube([(.3, .93, .28), (.2, .99, .42), (-.4, .4, .62), (-.75, .03, .82), (-1.3, .03, .92)], .02, 'iron', 6)
    o = kit('plunger', G.done('plunger'), top=1.6, points=dict(handle=(0, 1.62, 0)), dens=1.3); G = Geo(); G.cyl((0, .6, 0), (0, 1.6, 0), .035, 'chrome', 10); G.cyl((-.36, 1.62, 0), (.36, 1.62, 0), .055, 'timber', 12); [G.lathe((s * .3, 1.62, 0), [(.062, 0), (.062, .05), (0, .05)], 'brass', 10, rot=(0, 0, -90 * s)) for s in (-1, 1)]; child(G.done('handle'), 'plunger_handle', o, (0, 1.62, 0))
    G = Geo(); Y.cabinet(G, 'cab_green', (None,) * 4); o = kit('cabinet', G.done('cabinet'), top=2., dens=1.2); h = (Y.CH - .14) / 4
    for i in range(4): g = Geo(); y = .08 + h * (3 - i) + h / 2; Y.drawer(g, y, h - .035, .07, 'cab_green', seed=40 + i); g.v = [v + V(0, 0, -.07) for v in g.v]; child(g.done('d'), f'cabinet_d{i}', o, (0, y, Y.CD / 2))
def kits():
    Y.mats(); surf('print_board', 1, .7, col=(.62, .52, .38)); cart(); wagon(); rail(); trestle(); billboard(); pillars(); switch(); gate(); stones(); small()
# ---------------------------------------------------------------- mesas in the evening haze
def mesa(G, cx, cz, rx, rz, h, seed, talus=.42, nu=120, tile=9.):
    L = Y.layers(seed, h); r = random.Random(seed); rows = [(i, f) for i in range(len(L)) for f in (.04, .5, .96)]
    def pt(a, i, f):
        y = L[i][0] + f * L[i][1]; k = y / h; p = Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, seed)); sp = 1 + .34 * noise.noise(p) + .16 * noise.noise(p * 2.7) + .05 * noise.noise(p * 7 + Vector((0, 0, i * .7))) + .10 * noise.noise(p * 1.9 + Vector((0, 0, y * .16))) - .16 * max(0, (k - .72) / .28) ** 2 * (1 + 1.2 * noise.noise(p * 2.1 + Vector((9, 0, 0)))); out = L[i][2] * .5 + (talus * h * max(0, .45 - k) * 1.6) - .35 * abs(2 * f - 1) ** 4 - .6 * max(0, .09 - abs(noise.noise(p * 3.3))) / .09; return Vector((cx + math.cos(a) * (rx * sp + out), y - .4 + (.07 * h * noise.noise(p * 1.6 + Vector((0, 4, 0))) + .03 * h * noise.cell(p * 3.1)) * max(0, (k - .55) / .45), cz + math.sin(a) * (rz * sp + out)))
    rows = [q for q in rows if L[q[0]][0] + q[1] * L[q[0]][1] <= h]; P = [[pt(math.tau * u / nu, *q) for q in rows] for u in range(nu + 1)]
    for u in range(nu):
        for j in range(len(rows) - 1):
            q = [P[u + 1][j], P[u][j], P[u][j + 1], P[u + 1][j + 1]]; m = L[rows[j][0]][3]; c = math.tau * (rx + rz) / 2 / tile; G.poly(q, m, [((nu - u - 1) / nu * c, q[0].y / tile), ((nu - u) / nu * c, q[1].y / tile), ((nu - u) / nu * c, q[2].y / tile), ((nu - u - 1) / nu * c, q[3].y / tile)])
        G.poly([P[u + 1][-1], P[u][-1], Vector((cx, sum(q[-1].y for q in P) / len(P) - .1, cz))], 'sand')
def mids():
    def ground(w, z0, z1, h=.5):
        g = Geo(); g.ground(0, w, z0, z1, 'sand', lambda x, z: h * noise.noise(Vector((math.cos(x * math.tau / w) * w / 9, math.sin(x * math.tau / w) * w / 9, z * .12))) - .4, 90, 30); return g.done('mg')
    def near():
        Y.mats(); w = 60.; ground(w, -80, -22.5, .9); G = Geo()
        for i, a in enumerate(((7, -33, 5., 4.2, 7.5), (18, -44, 2.6, 2.4, 11.5), (31, -36, 7., 5, 5.5), (45, -42, 3.2, 3., 12.5), (54, -33, 3.6, 3.2, 6.))): mesa(G, *a, 31 + i, nu=150)
        G.done('mesas', smooth=40); g = Geo(); Y.rocks(g, 260, 3, 0, w, -40, -23, lambda x, z: 0., .2, 1.1); g.done('mr'); b = list(plants('wild_rooibos_bush', '.').values()); q = plants('quiver_tree_01', 'LOD1|LOD0|quiver_tree_01$'); q = q[sorted(q, key=lambda n: ('LOD1' not in n, n))[0]]; r = random.Random(5)
        for i in range(90): o = r.choice(b); heavy(o, (r.uniform(0, w), -.1, r.uniform(-42, -23)), r.uniform(0, 360), r.uniform(1.2, 2.2) / max(o.dimensions), 'mid', mats=[brighter(m, 2., .95, (1.08, 1, .9)) for m in o.data.materials])
        for x, z, s in ((3, -25, 1.9), (24, -26, 2.2), (26.6, -28, 1.7), (38, -25.5, 2.), (57, -26, 1.8)): heavy(q, (x, -.2, z), r.uniform(0, 360), s, 'mid', mats=[brighter(m, 1.7, .95, (1.08, 1, .9)) for m in q.data.materials])
        return dict(z=-22., w=w, y0=-1., h=15., ppm=72, haze=((.92, .62, .46), .28), mist=(-22, -62), tilt=2.)
    def far():
        Y.mats(); w = 130.; ground(w, -260, -51, 2.); G = Geo(); r = random.Random(17)
        for i, a in enumerate(((14, -90, 13, 8, 9.5), (38, -130, 7, 6, 15), (50, -95, 6, 5, 7), (68, -150, 17, 9, 11), (88, -100, 4, 3.8, 14), (98, -120, 7, 6, 9), (118, -140, 11, 8, 13), (77, -80, 9, 5, 4.5), (26, -200, 20, 9, 14), (108, -210, 20, 9, 15))): mesa(G, *a, 71 + i, nu=130, tile=14.)
        G.done('fm', smooth=40); return dict(z=-50., w=w, y0=-1., h=20., ppm=30, haze=((.80, .70, .68), .75), mist=(-50, -260), tilt=1.)
    return [near, far]
