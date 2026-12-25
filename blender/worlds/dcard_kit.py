"""Kit of the midnight forest: ledges, boughs, bridge planks, lanterns, bell, window pane, pocket watch, bunk nest …"""
from kit import *
import dcard as D
from yahoo import patch, merge, at, beam, bolt
from green import *
TAU = math.tau
def n3(*p): return noise.noise(Vector((*p, .5)[:3]))
def ledge(name, W, H, seed):
    """a piece of cliff with a mossy flat top (y = H), 4.6 m deep, that narrows downwards"""
    G = Geo(); r = random.Random(seed); D0, D1 = -2.6, 1.95; n = 46; m = round(H / .5); zc = (D0 + D1) / 2; dz = (D1 - D0) / 2; t = 4.
    def pt(a, y):
        k = 1 - y / H; c, s = math.cos(a), math.sin(a); e = 4.; q = (abs(c) ** e + abs(s) ** e) ** (-1 / e); x, z = c * q * W / 2, s * q * dz; sh = 1 - .5 * k ** 1.5 - .10 * math.exp(-((k - .06) / .05) ** 2) * 0; b = .30 * n3(x * .55 + seed, y * .8, z * .6) + .16 * n3(x * 1.5, y * 1.9 + seed, z * 1.5) + .16 * noise.cell(Vector((x * .8 + seed, y * 1.3 + .4 * n3(x, y, 1), z * .8))); f = min(1, k / .05); g = 1 + b * f * .5 / max(1, abs(x) * .3 + 1) * 1.6
        return Vector((x * sh * g + k * .5 * n3(seed, y * .4) * W * .1, y, zc + z * (1 - .45 * k ** 1.3) * (1 + b * f * .55)))
    A = [TAU * i / n for i in range(n + 1)]; Y = [H * (1 - (j / m) ** 1.15) for j in range(m + 1)]; P = [[pt(a if i < n else 0, y) for y in Y] for i, a in enumerate(A)]; U = [0.]
    for i in range(n): U.append(U[-1] + (P[i + 1][2] - P[i][2]).length)
    k = max(1, round(U[-1] / t)) * t / U[-1]
    for i in range(n):
        for j in range(m): G.poly([P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]][::1], 'rock' if j else 'moss', [(-u * k / t, y / t) if j else (-u * k / 2, y / 2) for u, y in ((U[i], Y[j]), (U[i + 1], Y[j]), (U[i + 1], Y[j + 1]), (U[i], Y[j + 1]))])
    # the top: rings towards the middle, hardly uneven
    O = [P[i][0] for i in range(n)]; c = Vector((0, H, zc)); K = 4; f = lambda p, u: Vector((c.x + (p.x - c.x) * u, H + (.05 * n3(p.x * u * .8 + seed, p.z * u * .8, 1) if u < 1 else 0), c.z + (p.z - c.z) * u))
    for j in range(K):
        a, b = 1 - j / K, 1 - (j + 1) / K
        for i in range(n):
            e = (i + 1) % n; q = [f(O[i], a), f(O[e], a), f(O[e], b), f(O[i], b)] if j < K - 1 else [f(O[i], a), f(O[e], a), c]; G.poly(q, 'moss', [(p.x / 2, -p.z / 2) for p in q], n=(0, 1, 0))
    # a thick lip of moss and earth, roots that hang down, a few stones
    F = [(p, i) for i, p in enumerate(O) if p.z > zc]
    for _ in range(round(W * 1.5)):
        p, i = r.choice(F); d = Vector((p.x * .06, 0, 1)).normalized(); L = r.uniform(.8, 2.8); w = r.uniform(-.8, .8); D.limb(G, [p + Vector((-w * .5, -.02, -.9)), p + Vector((0, .02, -.05)), p + Vector((w * .3, -.35, .10)), p + Vector((w * .7, -L * .6, .02)), p + Vector((w, -L, -.12 * L))], r.uniform(.07, .15), .02, _ + seed, 'bark', 6, cap=False)
    for _ in range(4): x = r.uniform(-W * .42, W * .42); s = r.uniform(.12, .26); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=s); z = D0 + .5 + r.random() * .5; [G.poly([Vector((x + v.co.x * 1.4, H + v.co.z * .8 + .04, z + v.co.y)) * 1 for v in reversed(q.verts)], 'rock') for q in b.faces]; b.free()
    mx = -W * .27 if W > 7 else W * .24; [D.bigshroom(G, mx + dx, H - .04, -2.1 + dz, h, r, r.uniform(-8, 8)) for dx, dz, h in ((-.55, -.1, 1.25), (.15, .1, .75), (.75, -.15, 1.), (1.25, .15, .5))]
    o = kit(name, G.done(name, smooth=50), top=H, dens=.62, lamps=[((mx + .2, H + .5, -1.35), 26, (1, .60, .26), .12)], points=dict(left=(-W / 2 + .3, H, 0), right=(W / 2 - .3, H, 0)))
    P_ = D.DP
    for i in range(int(W / 1.5)): x = -W / 2 + .8 + i * 1.5; P_.put('@' + name, 'fern_w' if abs(x - mx) < 2.2 else r.choice(('fern', 'fern2', 'nettle')), (x + r.uniform(-.3, .3), H - .05, -2.15 + r.uniform(-.1, .2)), r.uniform(.8, 1.15), r.random() < .5)
    for i in range(round(W / 3.6)): P_.put('@' + name, 'fringe', (-W / 2 + W / round(W / 3.6) * (i + .5), H - .03, 1.86), W / round(W / 3.6) / 4.05, i % 2 == 0, .8)
    for i in range(round(W / 2)): x = r.uniform(-W * .42, W * .42); s = r.uniform(.55, .85); P_.put('@' + name, r.choice(('hang', 'ivy2', 'fern2')), (x, H - 2.5 * s + .05, 2.02), s, r.random() < .5)
def branch(name, L, seed, d=1):
    """a mossy bough that grows out of a broken piece of trunk behind it; walked on at top"""
    G = Geo(); r = random.Random(seed); H = 18.; top = 5.; R0 = .62 if L > 4.5 else .56; f = D.trunk(G, -d * L * .32, -2.7, 1.15, 0, H, seed, 'bark2', .15, (0, 0), 26, .8, .8, foot=-3)
    P = [(-d * L * .32, top - 1.3, -2.6), (-d * L * .44, top - .75, -1.5), (-d * L * .36, top - R0 * .72, -.35), (-d * L * .1, top - R0 * .67, 0), (d * L * .18, top - R0 * .66, .02), (d * L * .5, top - R0 * .6, 0), (d * L * .56, top - .1, -.3)]; D.limb(G, P, R0 * 1.12, R0 * .72, seed, 'bark', 15, 1., cap='shroom')
    for i in range(3): x = d * L * (.0 + .2 * i); s = (-1, 1, -1)[i]; D.limb(G, [(x, top - .5, .1 * s), (x + d * .4, top - .75, .8 * s if s < 0 else .5), (x + d * .9, top - .7 - .3 * i, 1.4 * s if s < 0 else .7), (x + d * 1.5, top - .4, 2. * s if s < 0 else .8)], .15, .03, seed + i, 'bark', 7, cap=False)
    # moss lies on it like a cushion
    n, m = 18, 6; w = R0 * 1.0
    def cu(u, v): x = -d * L * .4 + d * L * .92 * u; a = (v - .5) * 2.5; e = min(1, 7 * u, 7 * (1 - u)); hw = w * (.75 + .25 * e) * (1 + .12 * n3(x * 2, v * 3, seed)); return (x, top - .02 + .03 * n3(x * 1.7, v * 4, seed) - (abs(v - .5) * 2) ** 3 * .42 * (1 + .35 * n3(x * 2.3, seed, v)) - .12 * (1 - e), hw * math.sin(a) * 1.02)
    patch(G, cu, n, m, 'moss', flip=d > 0); o = [q for q in (f(6.6, 60), f(3., 120), f(1.6, 70))]; [D.shrooms(G, p, r, 3, .28, (math.cos(math.radians(a)), 0, math.sin(math.radians(a)))) for p, a in zip(o, (60, 120, 70))]
    kit(name, G.done(name, smooth=50), top=top, dens=.8, points=dict(left=(-L / 2, top, 0), right=(L / 2, top, 0))); q = D.DP
    for i in range(3): x = d * L * (-.2 + .28 * i); s = r.uniform(.5, .75); q.put('@' + name, ('hang', 'hang2', 'hang')[i], (x, top - .42 - (2.6 if i != 1 else 3.6) * s, .5), s, i == 1)
    q.put('@' + name, 'fern2', (-d * L * .3, top - .1, -1.15), .9); q.put('@' + name, 'fern2', (d * L * .38, top - .15, -.55), .6, True); q.put('@' + name, 'ivy', (-d * L * .32, 1.4, -1.5), .95)
def small():
    r = random.Random(3); G = Geo(); G.box((0, .035, 0), (.34, .07, 2.2), 'planks', bevel=.012, along=2); [G.lathe((0, .06, z), [(.0, 0), (.05, .012), (.05, .03), (0, .045)], 'rope', 8) for z in (-.98, .98)]
    for z in (-.98, .98):
        for k in (-1, 1): G.tube([(k * .19, .035, z), (k * .1, .085, z), (0, .1, z + .02), (-k * .02, .085, z)], .022, 'rope', 6)
        G.tube([(-.2, .03, z), (-.18, .01, z + .06), (.18, .01, z + .06), (.2, .03, z)], .02, 'rope', 6)
    G.poly([(-.05, .0705, -.4), (-.02, .0705, -.4), (-.035, .0705, .35)], 'dark', n=(0, 1, 0)); kit('plank', G.done('plank'), top=.07, dens=1.6, hang=3.)
    G = Geo(); D.limb(G, [(0, 0, 0), (.02, .5, 0), (-.01, 1.05, .01), (.0, 1.56, 0)], .12, .1, 5, 'bark2', 10); G.lathe((0, 1.54, 0), [(.105, 0), (.1, .04), (.05, .065), (0, .06)], 'planks', 10)
    for y0, n in ((.95, 5), (1.3, 3), (.25, 4)): [G.tube([(.128 * math.cos(a), y0 + i * .042 + .01 * math.sin(a * 2), .128 * math.sin(a)) for a in [TAU * k / 12 for k in range(13)]], .024, 'rope', 5, cap=False) for i in range(n)]
    G.tube([(.12, 1.0, .06), (.2, .9, .1), (.19, .72, .12), (.21, .6, .1)], .022, 'rope', 5); kit('post', G.done('post', smooth=50), top=1.6, dens=1.5)
    # the lantern he swings on: rope 2.4, lantern, iron ring
    G = Geo(); r = 7; G.tube([(0, 0, 0), (.01, -.8, 0), (0, -1.7, 0), (0, -2.4, 0)], .03, 'rope', 7); y = -2.4; G.tube([(0.07 * math.cos(a), y + .05 + .07 * math.sin(a), 0) for a in [TAU * k / 12 for k in range(13)]], .018, 'iron', 6, cap=False); G.lathe((0, y - .3, 0), [(.42, 0), (.44, .03), (.3, .1), (.12, .2), (.08, .27), (0, .28)], 'planks', 6, tile=1.); w = .3; hh = .78; y1 = y - .3 - hh
    for k in range(6):
        a0, a1 = TAU * k / 6, TAU * (k + 1) / 6; p, q = (w * math.cos(a0), w * math.sin(a0)), (w * math.cos(a1), w * math.sin(a1)); G.poly([(p[0] * .96, y1, p[1] * .96), (p[0] * .96, y1 + hh, p[1] * .96), (q[0] * .96, y1 + hh, q[1] * .96), (q[0] * .96, y1, q[1] * .96)], 'glow_lamp', n=(p[0] + q[0], 0, p[1] + q[1])); beam(G, (p[0], y1 - .02, p[1]), (p[0], y1 + hh + .02, p[1]), .045, None, 'timber', .008)
        for h in (.02, .27, .52, hh - .02): beam(G, (p[0], y1 + h, p[1]), (q[0], y1 + h, q[1]), .032 if h in (.27, .52) else .05, None, 'timber', .006)
    G.lathe((0, y1 - .09, 0), [(0, 0), (.36, 0), (.38, .03), (.36, .08), (0, .09)], 'planks', 6, tile=1.); G.tube([(0, y1 - .08, 0), (0, y1 - .24, 0)], .022, 'iron', 6); R0 = .2; yc = y1 - .24 - R0; G.tube([(R0 * math.sin(a), yc + R0 * math.cos(a), 0) for a in [TAU * k / 22 for k in range(23)]], .035, 'iron', 8, cap=False); kit('lantern', G.done('lantern'), hang=4.6, points=dict(ring=(0, round(yc - R0, 3), 0), ring_mid=(0, round(yc, 3), 0), light=(0, round(y1 + hh / 2, 3), 0)), dens=1.3, lamps=[((0, y1 - .12, .0), 14, (1, .62, .28), .1), ((0, y1 + .4, .75), 14, (1, .62, .28), .1)])
    # stump, mushroom step
    G = Geo(); f = D.trunk(G, 0, 0, .78, -.0, 1.15, 31, 'bark', .5, (0, 0), 24, .16, .95, foot=0); P = [f(1.15, 360 * k / 24) for k in range(24)]; c = Vector((0, 1.17, 0))
    for k in range(24): a, b = P[k], P[(k + 1) % 24]; G.poly([a, b, c], 'shroom', [(p.x * .3, p.z * .3) for p in (a, b, c)], n=(0, 1, 0))
    D.shrooms(G, f(.5, 70), random.Random(2), 3, .22, (math.cos(1.2), 0, math.sin(1.2))); kit('stump', G.done('stump', smooth=50), top=1.15, dens=1.2)
    G = Geo(); G.lathe((0, 0, 0), [(.0, 0), (.24, 0), (.2, .12), (.17, .4), (.19, .62), (.26, .72)], 'gills', 14); G.lathe((0, .66, 0), [(.2, .05), (.5, .02), (.78, -.02), (.82, .04), (.8, .13), (.66, .27), (.42, .37), (.18, .41), (0, .42)], 'shroom', 26, sz=.92); [G.box((math.cos(a) * .5, .66, math.sin(a) * .46), (.5, .05, .012), 'gills', rot=(0, -math.degrees(a), 2)) for a in [TAU * k / 26 for k in range(26)]]
    q = random.Random(5); [G.lathe((math.cos(a) * d, .66 + h, math.sin(a) * d * .92), [(.05 * s, 0), (.03 * s, .012), (0, .016)], 'white', 7) for a, d, h, s in ((q.random() * TAU, d, h, q.uniform(.7, 1.6)) for d, h in ((.12, .41), (.35, .385), (.4, .37), (.55, .325), (.6, .3), (.68, .255), (.7, .24), (.3, .39)))]; kit('mushroom', G.done('mushroom', smooth=60), top=1.08, dens=1.2)
def bell():
    G = Geo(); b = beam; H = 2.6
    for x in (-1, 1): b(G, (x * .98, 0, 0), (x * .86, H - .2, 0), .2); G.box((x * .98, .09, 0), (.3, .18, 1.5), 'timber', bevel=.03, along=2); [b(G, (x * .97, .1, s * .62), (x * .92, .95, s * .06), .11) for s in (-1, 1)]
    b(G, (-1.42, H - .16, 0), (1.42, H - .16, 0), .24); b(G, (-1.12, H - .52, 0), (1.12, H - .52, 0), .12, .16); G.prism([(-1.75, H - .08), (0, H + .3), (1.75, H - .08), (1.7, H - .0), (0, H + .4), (-1.7, H - .0)], -.55, .55, 'planks', back=True)
    for z in (-.45, -.15, .15, .45): [b(G, (0, H + .4, z), (s * 1.74, H + .0, z), .035) for s in (-1, 1)]
    o = kit('bell', G.done('bell'), top=H + .4, points=dict(bell=(0, 1.35, 0)), dens=1.1); G = Geo(); y = H - .62; G.tube([(0, y + .12, -.06), (0, y + .0, -.09), (0, y - .1, -.06), (0, y - .12, 0), (0, y - .1, .06), (0, y, .09), (0, y + .12, .06)], .03, 'bronze', 7); pf = [(.40, 0), (.415, .03), (.41, .09), (.375, .16), (.355, .3), (.34, .6), (.315, .8), (.25, .93), (.12, 1.0), (0, 1.02)]; G.lathe((0, y - 1.12, 0), pf, 'bronze', 28, tile=2.4); G.lathe((0, y - 1.12, 0), [(.36, .7), (.33, .3), (.35, .12), (.40, 0)][::-1][::-1], 'dark', 28)
    for h, w in ((.2, .372), (.47, .356), (.72, .335)): G.lathe((0, y - 1.12 + h, 0), [(w - .01, 0), (w + .014, .008), (w + .014, .03), (w - .012, .038)], 'bronze', 28, tile=2.4)
    for k in range(4):
        for j in range(3):
            for i in range(3): a = TAU * k / 4 + .78 + (i - 1) * .2; G.lathe((math.cos(a) * .335, y - 1.12 + .56 + j * .06, math.sin(a) * .335), [(.018, 0), (.012, .022), (0, .026)], 'bronze', 5, rot=(90, math.degrees(math.pi / 2 - a), 0))
    q = G.done('body', smooth=50); child(q, 'bell_body', o, (0, y + .1, 0))
def pane():
    G = Geo(); W, H = 4.4, 3.2; t = .16
    for x, y, w, h, a in ((0, t / 2, W, t, 0), (0, H - t / 2, W, t, 0), (-W / 2 + t / 2, H / 2, t, H - 2 * t + .02, 1), (W / 2 - t / 2, H / 2, t, H - 2 * t + .02, 1)): G.box((x, y, 0), (w, h, .2), 'brass', bevel=.03, along=a); G.box((x * .985, y + (.05 if y < 1 else -.05 if y > 3 else 0), .07), (w * .97, h * (.4 if a == 0 else .96), .1) if a == 0 else (w * .4, h * .98, .1), 'brass', bevel=.02, along=a)
    G.poly([(-W / 2 + t, t, 0), (W / 2 - t, t, 0), (W / 2 - t, H - t, 0), (-W / 2 + t, H - t, 0)], 'glass', [(0, 0), (1, 0), (1, 1), (0, 1)]); G.poly([(-W / 2 + t, t, -.03), (W / 2 - t, t, -.03), (W / 2 - t, H - t, -.03), (-W / 2 + t, H - t, -.03)], 'glass', n=(0, 0, -1))
    for sx in (-1, 1):
        for sy in (0, 1): G.lathe((sx * (W / 2 - t / 2), sy * (H - t) + t / 2, .1), [(.13, 0), (.13, .02), (.07, .05), (0, .06)], 'brass', 16, rot=(90, 0, 0))
    x, y = W / 2 - .52, H - .5; G.lathe((x, y, .02), [(.26, 0), (.27, .05), (.25, .10), (.2, .12), (.19, .09), (0, .085)], 'brass', 26, rot=(90, 0, 0)); [G.box((x, y, .125), (.24, .045, .03), 'dark', rot=(0, 0, a), bevel=.008) for a in (45, -45)]
    kit('pane', G.done('pane', smooth=50), hang=2.5, points=dict(button=(x, y, .13)), dens=1.)
def watch():
    G = Geo(); R0 = 1.; c = (0, R0 + .02, 0); G.lathe((c[0], c[1], -.16), [(0, 0), (.6, .0), (.86, .04), (.98, .11), (1., .17), (.97, .23), (.9, .26), (.88, .24)], 'brass', 48, rot=(90, 0, 0)); G.lathe((c[0], c[1], .07), [(.9, 0), (0, .001)], 'dialw', 48, rot=(90, 0, 0)); planar_ = None
    for k in range(60): a = TAU * k / 60; b = k % 5 == 0; G.box((math.sin(a) * .8, c[1] + math.cos(a) * .8, .078), (.035 if b else .012, .13 if b else .06, .006), 'dark', rot=(0, 0, -math.degrees(a)))
    G.tube([(.84 * math.cos(a), c[1] + .84 * math.sin(a) * 1, .078) for a in [TAU * k / 48 for k in range(49)]], .006, 'dark', 4, cap=False); G.lathe((0, c[1] + 1., 0), [(.1, -.03), (.1, .05), (.07, .07), (.07, .12), (.12, .14), (.12, .24), (.06, .28), (0, .28)], 'brass', 14); G.tube([(math.sin(a) * .2, c[1] + 1.32 - .19 * math.cos(a), 0) for a in [-2.6 + 5.2 * k / 14 for k in range(15)]], .03, 'brass', 7)
    g = Geo(); g.lathe((0, 0, 0), [(0, 0), (.6, .0), (.88, .05), (1., .12), (.98, .13), (.86, .07), (.6, .02), (0, .02)], 'brass', 48, rot=(90, 0, 0)); g.tube([(.7 * math.cos(a), .7 * math.sin(a), .03) for a in [TAU * k / 40 for k in range(41)]], .014, 'brass', 5, cap=False); M = Matrix.Translation(V(-1.02, c[1], .06)) @ Matrix.Rotation(math.radians(-118), 4, 'Z') @ Matrix.Translation(V(1.02, 0, 0)); merge(G, g, M); G.cyl((-1.02, c[1] - .16, .05), (-1.02, c[1] + .16, .05), .04, 'brass', 10)
    o = kit('watch', G.done('watch', smooth=50), points=dict(face=(0, c[1], .08)), dens=1.1)
    for n, L, w, z, m in (('hour', .46, .05, .095, 'dark'), ('minute', .7, .034, .108, 'dark'), ('second', .76, .012, .12, 'red')):
        g = Geo(); g.poly([(-w / 2, c[1] - .12, z), (w / 2, c[1] - .12, z), (w * .9, c[1] + L * .55, z), (0, c[1] + L, z), (-w * .9, c[1] + L * .55, z)], m, n=(0, 0, 1)); g.poly([(-w * .9, c[1] + L * .55, z - .008), (0, c[1] + L, z - .008), (w * .9, c[1] + L * .55, z - .008), (w / 2, c[1] - .12, z - .008), (-w / 2, c[1] - .12, z - .008)], m, n=(0, 0, -1)); g.lathe((0, c[1], z - .004), [(.05, 0), (.04, .012), (0, .014)], 'brass' if n != 'second' else 'red', 12, rot=(90, 0, 0)); child(g.done(n), 'watch_' + n, o, (0, c[1], z))
def nest():
    G = Geo(); r = random.Random(4); b = beam; W, H, Dp = 1.6, 2.5, .95
    for x in (-1, 1):
        for z in (-1, 1): b(G, (x * W / 2, 0, z * Dp / 2), (x * W / 2 + .02, H, z * Dp / 2), .1, None, 'timber')
    for i, y in enumerate((.35, 1.45)):
        [G.box((-W / 2 + .1 + k * .2, y, 0), (.19, .05, Dp), 'planks', bevel=.008, along=2) for k in range(8)]; [G.box((0, y + .1, z * Dp / 2), (W, .16, .05), 'planks', bevel=.012, along=0) for z in (-1, 1)]; G.rbox((0, y + .15, 0), (W - .16, .2, Dp - .14), 'linen', .07, 3, puff=.03); G.rbox((-W / 2 + .3, y + .31, 0), (.36, .15, .6), 'white', .06, 3, puff=.05); G.rbox((.22, y + .24, .02), (.98, .13, Dp - .02), ('cloth', 'teal')[i], .055, 3, puff=.03)
    [G.box((0, y, -Dp / 2 - .02), (W + .06, .2, .03), 'planks', along=0, rot=(0, 0, r.uniform(-1, 1))) for y in (.72, .93, 1.14, 1.82, 2.03, 2.24)]; [b(G, (x, .1, Dp / 2 + .1), (x, 1.75, Dp / 2 + .04), .05, None, 'timber') for x in (.42, .74)]; [b(G, (.42, y, Dp / 2 + .08), (.74, y, Dp / 2 + .08), .04, None, 'timber') for y in (.4, .75, 1.1, 1.45)]
    for s in (-1, 1): q = [(s * (W / 2 + .28), H - .12), (0, H + .5), (0, H + .57), (s * (W / 2 + .3), H - .05)]; G.prism(q if s > 0 else q[::-1], -Dp / 2 - .15, Dp / 2 + .18, 'planks', back=True)
    G.prism([(-W / 2, H - .02), (W / 2, H - .02), (0, H + .5)], -Dp / 2 - .02, -Dp / 2, 'planks'); D.lamp_(G, .0, H + .44, Dp / 2 - .1, .8); kit('nest', G.done('nest', smooth=45), top=round(H + .57, 2), dens=1.2, lamps=[((0, H + .05, Dp / 2 + .15), 25, (1, .62, .28), .1), ((.1, 1.2, .3), 8, (1, .62, .28), .1)])
def kits():
    D.mats(); surf('dialw', 1, .5, col=(.70, .66, .54)); surf('red', 1, .4, col=(.45, .03, .02)); surf('teal', 1, .95, col=(.05, .17, .19)); ledge('ledge_a', 9., 7.2, 3); ledge('ledge_b', 6., 7.2, 8); branch('branch_a', 5., 4, 1); branch('branch_b', 4., 12, -1); branch('branch_c', 7., 17, 1); small(); bell(); pane(); watch(); nest()
def mids():
    def tr(G, x, z, r, y0, y1, s): D.trunk(G, x, z, r, y0, y1, s, 'bark', .3, (0, 0), 14, 1.4)
    def forest(w, n, z0, z1, y0, y1, r0, r1, seed, firs):
        D.mats(); G = Geo(); r = random.Random(seed); f = plants('fir_tree_01', r'01_[abc]_LOD2$'); f = sorted(f.values(), key=lambda o: o.name); print('FIR', [(o.name, len(o.data.polygons), [round(v, 1) for v in o.dimensions]) for o in f][:8]); f = [o for o in f if 'LOD2' in o.name] or f
        for i in range(n): x = (i + r.uniform(.15, .85)) * w / n; tr(G, x, r.uniform(z1, z0), r.uniform(r0, r1), y0, y1, seed + i)
        for i in range(max(3, n // 2)):          # the owls live here too
            x = (i * 2 + 1.) * w / (2 * max(3, n // 2)) + r.uniform(-1.5, 1.5); z = z0 - 1. ; rr = (r0 + r1) / 2 * 1.15; f_ = D.trunk(G, x, z, rr, y0, y1, seed + 50 + i, 'bark', .3, (0, 0), 14, 1.4)
            for y in (r.uniform(-1, 3), r.uniform(5, 9)): D.owlroom(G, f_, y, 1.1, 1.7, i, 90 + r.uniform(-14, 14))
        G.done('mt', smooth=50)
        for q in [q for q in bpy.context.scene.objects if q.type == 'LIGHT' and q.get('grp') == 'lamp']: q['grp'] = 'mid'
        for i in range(firs): o = r.choice(f); z = r.uniform(z1, z0); h = r.uniform(.7, 1.15) * 17; heavy(o, (r.uniform(0, w), r.uniform(y0, y0 + 7), z), r.uniform(0, 360), h / o.dimensions.z, 'mid', mats=[brighter(m, 1.6, .9, (.8, 1, .8)) for m in o.data.materials])
    def near(): forest(50., 9, -23, -40, -13., 30., .6, 1.1, 40, 26); return dict(z=-22., w=50., y0=-11., h=38., ppm=54, haze=((.068, .128, .205), .74), mist=(-19, -42), tilt=0.)
    def far(): forest(100., 14, -51, -90, -16., 42., .7, 1.2, 90, 90); return dict(z=-50., w=100., y0=-15., h=54., ppm=25, haze=((.082, .150, .235), .90), mist=(-44, -92), tilt=0.)
    return [near, far]
