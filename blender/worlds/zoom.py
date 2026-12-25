"""zoom: rooftops at night. No ground in the lane; the strip is what stands across the street canyon.  (lib/build.py runs it)"""
from bx import *
LIGHT = dict(hdri='shanghai_bund', res='4k', rot=-130, sky=.13, sky_col=(.74, .64, 1.2), clamp=5., key=(-.55, .72, .42), k=.55, col=(.42, .62, 1.), angle=9., back=(.45, 1.), back_col=(.9, .95, 1.15), patch=(.05, .055, .07), mid_range=1.)
PINK, CYAN, AMBER, WARM, FLUO = (1, .08, .42), (.05, .75, 1), (1, .42, .06), (1, .62, .32), (.75, .95, 1)
def mats():
    roommats(1.); surf('wetfelt', 'wetfelt', 5., tint=(1.5, 1.6, 1.8), mr=True, px=(768, 512, 256)); surf('wetroad', 'wetroad', 8., mr=True, px=(512, 0, 256)); surf('brick_dark', 'brick_wall_10', 2., tint=(1.5, 1.35, 1.35), px=(1024, 512, 0)); surf('brick_red', 'red_brick_03', 2., tint=(1.25, 1.1, 1.05), px=(768, 512, 0)); surf('concrete', 'concrete_wall_006', 2.5, tint=(1.1, 1.1, 1.15), px=(1024, 0, 0))
    surf('metal', 'scuffed', 1.4, tint=(.34, .37, .42), rough=.42, metal=.0, px=(512, 256, 0)); surf('steel', 'rusty_metal_04', 1.6, tint=(.55, .55, .6), rough=.5, px=(512, 0, 0)); surf('galv', 'worn_corrugated_iron', 1.2, tint=(.8, .85, .95), rough=.4, px=(512, 512, 0)); surf('iron', col=(.045, .04, .042), rough=.55); surf('black', col=(.012, .013, .016), rough=.35); surf('wood', 'weathered_planks', 1.6, tint=(.85, .72, .62), px=(512, 512, 0))
    surf('glow_pink', col=PINK, emit=5); surf('glow_cyan', col=CYAN, emit=4); surf('glow_amber', col=AMBER, emit=4); surf('glow_warm', col=(1, .72, .42), emit=4); surf('glow_red', col=(1, .06, .03), emit=4)
SW = {'ph_modular_urban_apartments_facade_plaster': 'plaster_b'}
def lit(y): return .16 if -3.4 < y < 2.4 else .46 if y >= 2.4 else .5
# ---------------------------------------------------------------- things that stand on roofs (used by strip and kit)
def tank(G, x, y, z, s=1.):
    """cedar water tank on steel legs, 4.9 m"""
    p = lambda a, b, c: (x + a * s, y + b * s, z + c * s); r = 1.18
    for a in range(4):
        q = math.radians(45 + 90 * a); X, Z = .95 * math.cos(q), .95 * math.sin(q); G.box(p(X, .95, Z), (.13 * s, 1.9 * s, .13 * s), 'steel'); w = math.radians(135 + 90 * a); X2, Z2 = .95 * math.cos(w), .95 * math.sin(w); G.cyl(p(X, .15, Z), p(X2, 1.75, Z2), .022 * s, 'steel', 5); G.cyl(p(X, 1.75, Z), p(X2, .15, Z2), .022 * s, 'steel', 5); G.box(p((X + X2) / 2, 1.84, (Z + Z2) / 2), ((1.5 if a % 2 == 0 else .1) * s, .14 * s, (.1 if a % 2 == 0 else 1.5) * s), 'steel')
    G.cyl(p(0, 1.9, 0), p(0, 2.02, 0), 1.24 * s, 'wood', 24); n = 30
    for i in range(n):
        a, b = 2 * math.pi * i / n + .012, 2 * math.pi * (i + 1) / n - .012; k = 1 + .012 * math.sin(i * 7.3); u = i * .37 % 1; P = [(r * k * math.cos(q), r * k * math.sin(q)) for q in (a, b)]; t = MATS['wood']['tile']; h = 2.15 + .02 * math.sin(i * 5.1); G.poly([p(P[1][0], 2.02, P[1][1]), p(P[0][0], 2.02, P[0][1]), p(P[0][0] * .97, 2.02 + h, P[0][1] * .97), p(P[1][0] * .97, 2.02 + h, P[1][1] * .97)], 'wood', [(u, 0), (u + .15, 0), (u + .15, h / t), (u, h / t)])
    for i in range(7): h = 2.12 + i * .31; R = (r + .012) * (1 - .03 * (h - 2.02) / 2.15); G.lathe(p(0, h, 0), [(R * s, 0), (R * s, .035 * s)], 'steel', 24)
    G.lathe(p(0, 4.1, 0), [(1.3 * s, 0), (1.32 * s, .05 * s), (.12 * s, .78 * s), (.0, .86 * s)], 'steel', 20); G.tube([p(.5, 2., 1.), p(.5, 1.6, .8), p(.5, .0, .8)], .06 * s, 'steel', 6)
    for i in range(12): G.box(p(-1.24, .35 + i * .33, .16), (.03 * s, .025 * s, .36 * s), 'steel')
    for d in (-.02, .34): G.box(p(-1.24, 2.1, d), (.035 * s, 4.1 * s, .035 * s), 'steel')
def antenna(G, x, y, z, h=3.2, seed=0):
    r = random.Random(seed); G.cyl((x, y, z), (x + r.uniform(-.06, .06), y + h, z), .025, 'black', 5)
    for k, n in ((h * .95, 7), (h * .72, 4)):
        L = 1.1; a = r.uniform(-.4, .4); d = Vector((math.cos(a), 0, math.sin(a))); q = Vector((-d.z, 0, d.x)); c = Vector((x, y + k, z)); G.cyl(c - d * L / 2, c + d * L / 2, .014, 'black', 4)
        for i in range(n): e = c + d * (L * (i / (n - 1) - .5)); w = .32 - .02 * i; G.cyl(e - q * w - Vector((0, w * .12, 0)), e + q * w + Vector((0, w * .12, 0)), .009, 'black', 4)
def dish(G, x, y, z, r=.45, az=-30, el=35, mat='metal', post=.6, seg=20):
    """satellite dish on a bent post"""
    G.cyl((x, y, z), (x, y + post, z), .03 * r / .45, 'steel', 6); C = Vector((x, y + post + r * .35, z)); R = Matrix.Rotation(math.radians(az), 3, 'Y') @ Matrix.Rotation(math.radians(90 - el), 3, 'X'); n = 7; prof = [(r * i / n, r * .28 * (i / n) ** 2) for i in range(n + 1)]
    A = [[C + R @ Vector((q * math.cos(2 * math.pi * k / seg), h, q * math.sin(2 * math.pi * k / seg))) for k in range(seg)] for q, h in prof]; t = MATS[mat]['tile']
    for i in range(n):
        for k in range(seg):
            j = (k + 1) % seg; q = [A[i][k], A[i + 1][k], A[i + 1][j], A[i][j]]; uv = [((v - C).dot(R @ Vector((1, 0, 0))) / t, (v - C).dot(R @ Vector((0, 0, 1))) / t) for v in q]
            if i == 0: q, uv = q[1:], uv[1:]
            d = R @ Vector((0, -.012, 0)); G.poly(q[::-1], mat, uv[::-1]); G.poly([v + d for v in q], mat, uv)
    f = C + R @ Vector((0, r * 1.02, 0))
    for k in (0, 7, 13): G.cyl(A[n][k % seg], f, .012 * r / .45, 'steel', 4)
    G.cyl(f - R @ Vector((0, .02, 0)), f + R @ Vector((0, r * .22, 0)), .05 * r / .45, 'black', 8); G.cyl((x, y + post, z), C - R @ Vector((0, .02, 0)), .035 * r / .45, 'steel', 6)
def neon(G, P, mat, r=.045, z=0, close=False, back=True):
    """glass tube through points (x, y) in front of z, on little holders"""
    q = [Vector((x, y, z + .1)) for x, y in P]; q = q + [q[0]] if close else q; G.tube(q, r, mat, 6)
    for i in range(0, len(q), max(1, len(q) // 6)): G.cyl(q[i] + Vector((0, 0, -.1)), q[i], .02, 'black', 4)
def star(c, r0, r1, n=5): return [(c[0] + (r1 if i % 2 == 0 else r0) * math.sin(math.pi * i / n), c[1] + (r1 if i % 2 == 0 else r0) * math.cos(math.pi * i / n)) for i in range(2 * n)]
def ring(c, r, n=24): return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
OX = [0.]
_lamp = lamp
def lamp(p, w, c=(1, .7, .42), r=.06): return _lamp((p[0] + OX[0], p[1], p[2]), w, c, r)
def nlamp(p, w, c, r=.5): lamp(p, w, c, r)
def ducts(G, x, y, z, n, ry=0, s=1.4):
    scan(G, 'modular_airduct_rectangular_01', 'modular_airduct_rectangular_01_tripple_01', 500, (x, y + .22, z), ry + 90, s)
def aircon(G, x, y, z, ry=0, s=1.25, rust=False):
    """outdoor unit of an air conditioner: case, fan behind a grille, vents, feet; middle of its foot at (x, y, z)"""
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(ry), 4, 'Y') @ Matrix.Scale(s, 4); P = lambda a, b, c: M @ Vector((a, b, c)); mt = 'steel' if rust else 'metal'; w, h, d = .86, .64, .32; f = d / 2; c = (-.12, .37)
    G.box(P(0, .05 + h / 2, 0), (w * s, h * s, d * s), mt, rot=(0, ry, 0), bevel=.018 * s); [G.box(P(a, .03, 0), (.06 * s, .06 * s, (d + .06) * s), 'black', rot=(0, ry, 0)) for a in (-.3, .3)]
    G.slab(disc(.265, 24, c), f, f + .012, mt, bevel=.006, M=M); G.slab(disc(.24, 24, c), f + .012, f + .014, 'black', M=M)
    for r in (.06, .12, .18, .235): q = [P(c[0] + r * math.cos(2 * math.pi * i / 16), c[1] + r * math.sin(2 * math.pi * i / 16), f + .03) for i in range(17)]; G.tube(q, .005 * s, mt, 3, cap=False)
    for i in range(6): e = math.pi * i / 6; G.cyl(P(c[0] - .245 * math.cos(e), c[1] - .245 * math.sin(e), f + .024), P(c[0] + .245 * math.cos(e), c[1] + .245 * math.sin(e), f + .024), .005 * s, mt, 3, cap=False)
    G.cyl(P(*c, f + .01), P(*c, f + .034), .045 * s, mt, 12)
    for i in range(9): G.box(P(.305, .16 + i * .052, f + .004), (.17 * s, .018 * s, .012 * s), 'black', rot=(0, ry, 0), skip=((0, 0, -1),))
    G.box(P(w / 2 + .012, .2, .03), (.03 * s, .16 * s, .14 * s), 'black', rot=(0, ry, 0))
def vent(G, x, y, z, s=1.): G.cyl((x, y, z), (x, y + .55 * s, z), .13 * s, 'galv', 12, cap=False); G.lathe((x, y + .5 * s, z), [(.16 * s, 0), (.27 * s, .06 * s), (.25 * s, .16 * s), (.12 * s, .27 * s), (0, .3 * s)], 'metal', 14)
def skylight(G, x, y, z, w=2.4, d=1.3, h=.75, i=7):
    G.box((x, y + .13, z), (w, .26, d), 'metal', skip=((0, -1, 0),)); y0 = y + .26; n = 4
    for sx in (-1, 1): G.poly([(x + sx * w / 2, y0, z + d / 2), (x + sx * w / 2, y0, z - d / 2), (x + sx * w / 2, y0 + h - .26, z)], 'win_dark', n=(sx, 0, 0))
    for k in range(n):
        a, b = x - w / 2 + w * k / n, x - w / 2 + w * (k + 1) / n; T = Geo(); room(T, 0, .8, 0, .8, 0, i); G.poly([(a, y0, z + d / 2), (b, y0, z + d / 2), (b, y0 + h - .26, z), (a, y0 + h - .26, z)], 'glow_rooms', T.uv[0]); G.poly([(b, y0, z - d / 2), (a, y0, z - d / 2), (a, y0 + h - .26, z), (b, y0 + h - .26, z)], 'win_dark')
    for k in range(n + 1): a = x - w / 2 + w * k / n; G.cyl((a, y0, z + d / 2), (a, y0 + h - .26, z), .028, 'metal', 4); G.cyl((a, y0, z - d / 2), (a, y0 + h - .26, z), .028, 'metal', 4)
    G.cyl((x - w / 2, y0 + h - .26, z), (x + w / 2, y0 + h - .26, z), .04, 'metal', 6); G.box((x, y0, z + d / 2), (w + .06, .05, .05), 'metal')
def bulkhead(G, x, y, z, w=2.5, h=2.7, d=2.2, mat='brick_dark', door='metal'):
    """the little house at the top of the stairs"""
    G.box((x, y + h / 2, z), (w, h, d), mat, skip=((0, -1, 0),)); G.box((x, y + h + .05, z), (w + .24, .12, d + .24), 'metal'); f = z + d / 2; G.box((x - .25, y + 1.06, f + .02), (1.12, 2.12, .08), 'black'); G.box((x - .25, y + 1.03, f + .06), (.96, 2.0, .05), door, bevel=.01)
    for k in (.55, 1.45): G.box((x - .25, y + k, f + .09), (.68, .62, .02), door, bevel=.01)
    G.cyl((x + .12, y + 1.0, f + .08), (x + .12, y + 1.0, f + .15), .035, 'black', 8); G.box((x - .25, y + .04, f + .28), (1.3, .08, .5), 'concrete'); G.lathe((x - .25, y + 2.36, f + .16), [(.17, 0), (.15, .05), (.05, .11), (0, .12)], 'black', 10); G.lathe((x - .25, y + 2.3, f + .16), [(0, -.05), (.05, 0), (.06, .06)], 'glow_warm', 8); G.cyl((x - .25, y + 2.44, f), (x - .25, y + 2.44, f + .16), .02, 'black', 5)
def fescape(G, x, ys, z, w=4.6, d=1.15):
    """iron fire escape: a landing per height, stairs between, seen from the front"""
    bar = lambda a, b, r=.017: G.cyl(a, b, r, 'iron', 3, cap=False)
    for i, y in enumerate(ys):
        for zz in (z + .05, z + d): G.box((x, y, zz), (w, .1, .05), 'iron')
        for xx in (x - w / 2, x, x + w / 2): G.box((xx, y, z + d / 2), (.05, .1, d), 'iron')
        for k in range(7): G.box((x, y + .04, z + .15 + k * (d - .25) / 6), (w, .015, .07), 'iron')
        for sx in (-1, 1): bar((x + sx * (w / 2 - .3), y - .75, z), (x + sx * (w / 2 - .3), y, z + d - .1), .022)
        for h in (.5, 1.): bar((x - w / 2, y + h, z + d), (x + w / 2, y + h, z + d), .021); [bar((x + sx * w / 2, y + h, z), (x + sx * w / 2, y + h, z + d), .021) for sx in (-1, 1)]
        n = 19
        for k in range(n + 1): xx = x - w / 2 + w * k / n; bar((xx, y, z + d), (xx, y + 1., z + d), .024 if k % 6 == 0 else .011)
        if i < len(ys) - 1:
            H = ys[i + 1] - y; a, b = (x - w * .33, y + .05, z + .55), (x + w * .28, y + H, z + .55); f = -1 if i % 2 else 1; a, b = (x + (a[0] - x) * f, a[1], a[2]), (x + (b[0] - x) * f, b[1], b[2])
            for dz in (-.33, .33): v = Vector(b) - Vector(a); L = v.length; ang = math.degrees(math.atan2(v.y, v.x)); c = (Vector(a) + Vector(b)) / 2; G.box((c.x, c.y, c.z + dz), (L, .17, .03), 'iron', rot=(0, 0, ang)); bar((a[0], a[1] + .85, a[2] + dz), (b[0], b[1] + .85, b[2] + dz), .02); [bar((a[0] + (b[0] - a[0]) * t, a[1] + H * t, a[2] + dz), (a[0] + (b[0] - a[0]) * t, a[1] + H * t + .85, a[2] + dz), .015) for t in (.05, .35, .65, .95)]
            for k in range(1, 12): t = k / 12; G.box((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2]), (.24, .025, .62), 'iron')
def body(G, x0, x1, y0, y1, z0, z1, mat, roof='wetfelt'):
    """sides and roof of a building whose front is a facade()"""
    G.poly([(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)], mat, n=(-1, 0, 0)); G.poly([(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], mat, n=(1, 0, 0)); G.poly([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], roof, n=(0, 1, 0))
def parapet(G, x0, x1, y, z0, z1, h, mat, t=.24, cop='metal'):
    for a, b in (((x0 + x1) / 2, x1 - x0), ): G.box((a, y + h / 2, z1 - t / 2), (b, h, t), mat, skip=((0, -1, 0),)); G.box((a, y + h + .03, z1 - t / 2), (b + .12, .07, t + .14), cop)
    for x in (x0 + t / 2, x1 - t / 2): G.box((x, y + h / 2, (z0 + z1 - t) / 2), (t, h, z1 - z0 - t), mat, skip=((0, -1, 0), (0, 0, 1))); G.box((x, y + h + .03, (z0 + z1) / 2 - t / 2), (t + .14, .07, z1 - z0 - t), cop)
def strips():
    mats(); surf('plaster_b', 'grey_plaster_02', 3., tint=(.75, .95, 1.05), px=(512, 512, 0)); MATS['plaster_b']['tile'] = 1
    BOT = -14.; A, B = Geo(), Geo()
    # ---- A
    G = A; z = -10.; facade(G, 1., BOT, z, 3, 6, UA, {'*': ('centered_double_02', 'centered_large_02', 'centered_double_02')}, lit=lit, seed=3); trim(G, 1., 5.8, z, 3, UA, 'crown_standard_standard_01', tris=220); body(G, 1., 10.9, BOT, 6.6, -15.8, z, 'brick_red'); trim(G, 1., -4.1, z, 3, UA, 'cornice_standard_standard_01')
    G.poly([(1., 5.8, z + .02), (10.9, 5.8, z + .02), (10.9, 6.6, z + .02), (1., 6.6, z + .02)], 'metal', n=(0, 0, 1)); tank(G, 4.2, 6.6, -13.); antenna(G, 8.4, 6.6, -11.4, 3.6, 1); dish(G, 9.8, 6.6, -10.7, .5, 20); vent(G, 6.8, 6.6, -11.2)
    for cx, cy in ((0, 3), (2, 4), (1, 2)): aircon(G, 1. + 3.3 * cx + 1.65, BOT + 3.3 * cy + .05, z + .32, 0, 1.15, cx == 1)
    z = -11.8; facade(G, 13.4, BOT, z, 4, 4, UF, {'*': ('centered_large_02', 'centered_medium_02', 'centered_medium_02', 'centered_large_02')}, lit=lit, seed=5); trim(G, 13.4, -1.0, z, 4, UF, 'crown_standard_standard_01'); body(G, 13.4, 26.6, BOT, -.8, -16., z, 'brick_dark'); parapet(G, 13.4, 26.6, -.8, -16., z + .14, .42, 'brick_dark')
    ducts(G, 16.2, -.8, -14.2, 3); ducts(G, 18.7, -.8, -14.2, 3); aircon(G, 21.6, -.8, -13.2, 0, 1.5); aircon(G, 23.2, -.8, -13.2, 0, 1.5, True); vent(G, 15., -.8, -13); vent(G, 25.4, -.8, -13, 1.2); bulkhead(G, 24.4, -.8, -15., door='metal')
    # a bare sign frame with neon: an arrow that means nothing
    for x in (15.6, 18.2, 20.8): G.box((x, 2.2, -14.9), (.12, 6., .12), 'steel'); G.cyl((x, 4.6, -14.9), (x, -.8, -16.), .035, 'steel', 5)
    for y in (2.6, 4.9): G.box((18.2, y, -14.85), (5.9, .1, .1), 'steel')
    for i in range(6): G.cyl((15.6 + i * .87, 2.6 if i % 2 else 4.9, -14.85), (15.6 + (i + 1) * .87, 4.9 if i % 2 else 2.6, -14.85), .025, 'steel', 4)
    neon(G, [(15.5, 3.3), (18.6, 3.3), (18.6, 2.75), (20.6, 3.75), (18.6, 4.75), (18.6, 4.2), (15.5, 4.2)], 'glow_pink', .055, -14.75, True); neon(G, [(15.9, 3.55), (18.9, 3.55), (18.9, 3.25), (20., 3.75), (18.9, 4.25), (18.9, 3.95), (15.9, 3.95)], 'glow_cyan', .035, -14.75, True); nlamp((17.8, 3.8, -13.9), 60, PINK)
    z = -9.4; facade(G, 28.5, BOT, z, 3, 8, UA, {'*': ('centered_large_02', 'centered_double_03', 'centered_large_02')}, lit=lit, seed=8, swap=SW); trim(G, 28.5, 12.4, z, 3, UA, 'crown_standard_standard_01', tris=220); body(G, 28.5, 38.4, BOT, 13.15, -15.8, z, 'concrete'); G.poly([(28.5, 12.4, z + .02), (38.4, 12.4, z + .02), (38.4, 13.15, z + .02), (28.5, 13.15, z + .02)], 'metal', n=(0, 0, 1)); [trim(G, 28.5, BOT + 3.3 * f - .1, z, 3, UA, 'cornice_standard_standard_01') for f in (2, 4, 6)]
    fescape(G, 33.4, [BOT + 3.3 * f + .1 for f in (3, 4, 5, 6, 7)], z + .05)
    for cx, cy in ((0, 5), (2, 3), (0, 4)): aircon(G, 28.5 + 3.3 * cx + 1.65, BOT + 3.3 * cy + .05, z + .32, 0, 1.15)
    # upright neon on the corner
    G.box((28.1, 6.1, z + .5), (.55, 4.6, .3), 'black', bevel=.03); neon(G, ring((28.1, 7.6), .2), 'glow_amber', .03, z + .65, True); neon(G, ring((28.1, 6.9), .2), 'glow_amber', .03, z + .65, True); neon(G, star((28.1, 5.9), .12, .27), 'glow_cyan', .03, z + .65, True); neon(G, [(27.95, 5.2), (28.25, 5.), (27.95, 4.8), (28.25, 4.6), (27.95, 4.4), (28.25, 4.2)], 'glow_pink', .03, z + .65); nlamp((28., 6.4, z + 1.4), 26, (1, .35, .3))
    for a, b, s in (((10.9, 4.4, -10.8), (13.4, 3.2 - 3.9, -12.), .5), ((10.9, 2.2, -11.), (28.5, 1.7, -10.), 1.4), ((10.9, 5.5, -11.), (28.5, 7.4, -10.), 1.2)): cable(G, a, b, s)
    G.poly([(-.0, BOT, -5.), (40., BOT, -5.), (40., BOT, -16.), (0, BOT, -16.)], 'wetroad', n=(0, 1, 0))
    for x in (12.1, 27.5): lamp((x, -9.5, -9.), 420, (1, .5, .2), .3)
    for x, w, c in ((6., 700, (1, .5, .2)), (20., 520, (1, .3, .35)), (33.5, 900, (1, .55, .25))): arealight((x, -9., -5.5), (x, 2., -11.), w, c, 8., 1.5)
    arealight((13., 7., -6.), (8., 2., -10.), 160, (1, .1, .5), 1., 4.); arealight((26., 8., -6.), (31., 4., -10.), 170, (.1, .6, 1.), 1., 4.); pipes(G, 11., 6., BOT, -9.9); pipes(G, 26.8, -.9, BOT, -11.6); pipes(G, 28.35, 12.6, BOT, -9.55)
    # ---- B
    OX[0] = 40.; G = B; z = -11.; facade(G, 1.6, BOT, z, 4, 7, UF, {'*': ('tall_large_01', 'tall_large_01', 'tall_small_01', 'tall_large_01')}, lit=lit, seed=12, rooms=(0, 2, 4, 6, 7, 8, 9, 10, 12, 13)); trim(G, 1.6, 9.1, z, 4, UF, 'crown_standard_standard_01'); body(G, 1.6, 14.8, BOT, 9.45, -16., z, 'brick_red'); G.poly([(1.6, 9.1, z), (14.8, 9.1, z), (14.8, 9.45, z), (1.6, 9.45, z)], 'metal', n=(0, 0, 1)); fescape(G, 5.2, [BOT + 3.3 * f + .1 for f in (4, 5, 6)], z + .05); tank(G, 11.4, 9.45, -13.6, .95); antenna(G, 3., 9.45, -12.2, 3.4, 4); bulkhead(G, 6., 9.45, -14., door='metal')
    z = -9.; facade(G, 16.3, BOT, z, 2, 5, UA, {'*': ('centered_double_02', 'centered_large_01')}, lit=lit, seed=15, swap=SW); trim(G, 16.3, 2.5, z, 2, UA, 'crown_standard_standard_01', tris=220); body(G, 16.3, 22.9, BOT, 2.5, -15.8, z, 'brick_dark'); parapet(G, 16.3, 22.9, 2.5, -15.8, z, .78, 'brick_dark')
    for i, x in enumerate((16.7, 19.6, 22.5)):
        for zz in (-9.6, -14.): G.box((x, 4.1, zz), (.09, 3.2, .09), 'wood')
    for zz in (-9.6, -14.): G.box((19.6, 5.7, zz), (6.2, .1, .08), 'wood')
    for i in range(9): G.box((16.9 + i * .68, 5.8, -11.8), (.06, .09, 4.9), 'wood')
    for a, b in (((16.7, 5.62, -9.55), (19.6, 5.62, -9.55)), ((19.6, 5.62, -9.55), (22.5, 5.62, -9.55)), ((16.7, 5.62, -14.), (19.6, 5.62, -9.6)), ((22.5, 5.62, -14.), (19.6, 5.62, -9.6))): bulbs(G, a, b, .45, 8)
    lamp((18.2, 5., -10.4), 26, WARM, .5); lamp((21.2, 5., -10.6), 26, WARM, .5); scan(G, 'potted_plant_02', None, 900, (17.3, 2.5, -10.), 40, h=1.7); scan(G, 'pachira_aquatica_01', None, 900, (21.9, 2.5, -10.2), 0, h=2.3); aircon(G, 19.6, BOT + 3.3 * 3 + .05, z + .32, 0, 1.15)
    # a modern block: concrete grid, long rows of office windows
    z = -12.2; x0, n, w = 24.6, 8, 1.65; fl = [BOT + 3.05 * i for i in range(9)]; top = fl[-1] + .3; r = random.Random(2); body(G, x0, x0 + n * w, BOT, top, -16., z, 'concrete'); parapet(G, x0, x0 + n * w, top, -16., z + .2, .5, 'concrete')
    for f in fl: G.box((x0 + n * w / 2, f, z + .1), (n * w + .1, .55, .5), 'concrete', skip=((0, 0, -1),))
    for i in range(n + 1): G.box((x0 + i * w, (BOT + top) / 2, z + .16), (.26, top - BOT, .42), 'concrete', skip=((0, 0, -1), (0, 1, 0), (0, -1, 0)))
    for k, f in enumerate(fl[:-1]):
        on = k in (0, 1, 2, 4, 6, 7)
        for i in range(n):
            a, b = x0 + i * w + .1, x0 + (i + 1) * w - .1; y0, y1 = f + .25, f + 2.8
            if on and r.random() < .82: room(G, a, b, y0, y1, z - .12 - .001 * (i % 3), r.choice((2, 7, 13, 0, 8, 9, 15, 4) if k % 3 else (13, 13, 2, 7, 5)))
            else: G.poly([(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z)], 'win_dark')
            G.box(((a + b) / 2, f + 1.95, z + .02), (b - a, .05, .05), 'black', skip=((0, 0, -1),)); G.box((a + (b - a) * .5, f + 1.5, z + .02), (.05, 2.6, .05), 'black', skip=((0, 0, -1),))
    aircon(G, 27., top, -13.6, 0, 1.7); aircon(G, 29., top, -13.6, 0, 1.7); G.box((34.4, top + 1.1, -14.4), (3.4, 2.2, 2.4), 'metal', bevel=.03); [G.box((34.4, top + .5 + .28 * i, -13.17), (3., .05, .1), 'black') for i in range(6)]; antenna(G, 31.6, top, -13., 4.4, 7); G.cyl((36.8, top, -13.4), (36.8, top + 5.4, -13.4), .05, 'black', 6); G.lathe((36.8, top + 5.4, -13.4), [(0, 0), (.09, .06), (.09, .16), (0, .22)], 'glow_red', 8); lamp((36.8, top + 5.7, -13.), 12, (1, .1, .05), .2)
    # neon on the brick wall between
    neon(G, [(15.2, 7.2), (15.9, 7.2), (15.55, 6.55), (15.2, 7.2)], 'glow_cyan', .035, -10.6); neon(G, [(15.55, 6.55), (15.55, 6.)], 'glow_cyan', .035, -10.6); neon(G, [(15.35, 5.98), (15.75, 5.98)], 'glow_cyan', .035, -10.6); neon(G, ring((15.72, 7.3), .1, 10), 'glow_pink', .03, -10.58, True); G.box((15.55, 6.6, -10.62), (.95, 1.9, .06), 'black', bevel=.02); G.cyl((14.8, 7.2, -11.1), (15.2, 7.2, -10.65), .03, 'steel', 5); G.cyl((14.8, 6., -11.1), (15.2, 6., -10.65), .03, 'steel', 5); nlamp((15.6, 6.7, -9.8), 22, CYAN)
    for a, b, s in (((14.8, 6.8, -12.), (16.7, 5.7, -13.), .4), ((14.8, 3.2, -11.6), (24.6, 3.4, -12.), 1.), ((22.9, 3., -9.5), (24.6, 4.9, -12.), .3), ((37.8, 8., -12.4), (39.99, 8., -12.4), .5)): cable(G, a, b, s)
    G.poly([(-.0, BOT, -5.), (40., BOT, -5.), (40., BOT, -16.), (0, BOT, -16.)], 'wetroad', n=(0, 1, 0))
    for x, w, c in ((8., 950, (1, .5, .22)), (19.6, 420, (.95, .35, .5)), (31., 620, (.7, .75, 1.))): arealight((x + 40, -9., -5.), (x + 40, 2., -11.), w, c, 8., 1.5)
    arealight((55.8, 7., -6.), (50., 3., -10.), 150, (.08, .7, 1.), 1., 4.); arealight((79., 5., -6.), (74., 2., -12.), 160, (1, .12, .5), 1., 4.); pipes(G, 15., 9., BOT, -10.8); pipes(G, 23.1, 2.4, BOT, -8.9)
    for x in (15.6, 23.8, 39.): lamp((x, -9.5, -9.), 380, (1, .5, .2), .3)
    for G, w in ((A, 'a'), (B, 'b')): strip(G.done('strip_' + w, fix=False), w)
    merge('strip', ('glow_pink', 'glow_cyan', 'glow_amber', 'glow_warm', 'glow_red'))
    META['points']['steam'] = dict(a=[[6.8, 7.4, -11.2], [15., 0., -13.], [25.4, .1, -13.]], b=[[27., 11., -13.6]])
def pipes(G, x, y1, y0, z):
    G.cyl((x, y0, z), (x, y1, z), .07, 'galv', 6, cap=False); [G.box((x, y, z), (.2, .06, .18), 'iron') for y in np.arange(y0 + 1, y1, 2.4)]; G.box((x, y1 + .1, z), (.3, .3, .24), 'galv')
def cable(G, a, b, sag, r=.022, n=10): a, b = Vector(a), Vector(b); G.tube([a.lerp(b, i / n) - Vector((0, sag * 4 * (i / n) * (1 - i / n), 0)) for i in range(n + 1)], r, 'black', 4, cap=False)
def bulbs(G, a, b, sag, n):
    a, b = Vector(a), Vector(b); p = lambda t: a.lerp(b, t) - Vector((0, sag * 4 * t * (1 - t), 0)); G.tube([p(i / 10) for i in range(11)], .012, 'black', 4, cap=False)
    for i in range(n): q = p((i + .5) / n); G.lathe(q - Vector((0, .15, 0)), [(0, 0), (.045, .035), (.045, .08), (.02, .12)], 'glow_warm', 7); G.cyl(q - Vector((0, .04, 0)), q, .018, 'black', 5)

# ---------------------------------------------------------------- plates
def tower(G, x, w, y0, y1, z, seed, d=8, mod=2.4, fh=3.1, p=.5, rooms=(2, 7, 13, 4, 10, 9), mat='concrete', style=0):
    """a further building. style 0 = grid of piers, 1 = ribbon windows, 2 = small windows in a wall, 3 = glass front"""
    r = random.Random(seed); n = max(2, round(w / mod)); mod = w / n; nf = int((y1 - y0) / fh); y0 = y1 - nf * fh; k = fh / 3.1; body(G, x, x + w, y0 - 6, y1 + .6 * k, z - d, z, mat); G.poly([(x, y1, z), (x + w, y1, z), (x + w, y1 + .6 * k, z), (x, y1 + .6 * k, z)], mat, n=(0, 0, 1)); G.box((x + w / 2, y1 + .62 * k, z), (w + .3 * k, .14 * k, .3 * k), 'metal')
    sl, sd = {0: (.35, .28), 1: (.62, .02), 2: (.62, .55), 3: (.10, .05)}[style]; m = {3: 'black'}.get(style, mat); sl *= k; sd *= mod / 2.4
    for f in range(nf + 1): G.box((x + w / 2, y0 + f * fh, z + (.02 if style > 1 else .1 * k)), (w, 2 * sl, (.05 if style > 1 else .4) * k), m)
    for i in range(n + 1): G.box((x + i * mod, (y0 + y1) / 2, z + (.02 if style > 1 else .14 * k)), (2 * sd, y1 - y0, (.05 if style > 1 else .5) * k), m)
    for f in range(nf):
        q = p * r.choice((.2, .7, 1., 1.5)); one = r.choice(rooms) if style in (1, 3) and r.random() < .6 else None
        for i in range(n):
            a, b = x + i * mod, x + (i + 1) * mod
            if r.random() < q: room(G, a, b, y0 + f * fh + sl * .8, y0 + (f + 1) * fh - sl * .8, z - .05 - .001 * r.randint(0, 5), one if one is not None and r.random() < .8 else r.choice(rooms))
            else: G.poly([(a, y0 + f * fh, z), (b, y0 + f * fh, z), (b, y0 + (f + 1) * fh, z), (a, y0 + (f + 1) * fh, z)], 'win_dark')
def wash(w, y, z, watt, c): return arealight((w / 2, y, z), (w / 2, y + 14, z - 6), watt, c, w * 3, 2.)
def mid0():
    mats(); matte(); surf('plaster_b', 'grey_plaster_02', 3., tint=(.75, .95, 1.05)); MATS['plaster_b']['tile'] = 1; G = Geo(); z = 0; B = -18.2; li = lambda y: .3 if y < -1 else .5
    facade(G, .6, B, z, 3, 7, UF, {'*': ('centered_medium_02', 'centered_large_02', 'centered_medium_02')}, lit=li, seed=31, tris=900); trim(G, .6, 4.9, z, 3, UF, 'crown_standard_standard_01'); body(G, .6, 10.5, B, 5.2, z - 7, z, 'brick_dark'); tank(G, 3.2, 5.2, z - 3); antenna(G, 8., 5.2, z - 2, 3.4, 3)
    tower(G, 11.6, 9.6, B, -.1, z - 2., 5); aircon(G, 13.5, .5, z - 4, 0, 1.9); aircon(G, 15.8, .5, z - 4, 0, 1.9); vent(G, 18.6, .5, z - 3.4, 1.6); antenna(G, 19.8, .5, z - 4, 4.4, 9)
    facade(G, 22.4, B, z + .6, 2, 8, UA, {'*': ('centered_large_02', 'centered_double_02')}, lit=li, seed=33, tris=900, swap=SW); trim(G, 22.4, 8.2, z + .6, 2, UA, 'crown_standard_standard_01', tris=900); body(G, 22.4, 29., B, 9., z - 7, z + .6, 'brick_red'); fescape(G, 25.7, [B + 3.3 * f + .1 for f in range(3, 8)], z + .65, 4.); dish(G, 27.6, 9., z - 1, .8, 30)
    facade(G, 30.2, B, z - 1.4, 3, 5, UA, {'*': ('centered_double_02', 'centered_large_02', 'centered_double_02')}, lit=li, seed=36, tris=900); trim(G, 30.2, -1.7, z - 1.4, 3, UA, 'crown_standard_standard_01', tris=900); body(G, 30.2, 39.5, B, -.9, z - 7, z - 1.4, 'brick_dark'); parapet(G, 30.2, 40.1, -.9, z - 7, z - 1.4, .5, 'brick_dark'); bulkhead(G, 37.6, -.9, z - 4.4, door='metal'); skylight(G, 33.4, -.9, z - 4, 3.6, 2.2, 1.3, 8)
    for x in (31., 33.2, 35.4): G.box((x, 2.8, z - 5.6), (.14, 7.4, .14), 'steel')
    for y in (2.6, 6.2): G.box((33.2, y, z - 5.5), (5., .14, .14), 'steel')
    neon(G, ring((33.2, 4.4), 1.45, 40), 'glow_cyan', .07, z - 5.4, True); neon(G, star((33.2, 4.4), .42, .95), 'glow_pink', .07, z - 5.4, True); lamp((33.2, 4.4, z - 4.2), 160, CYAN, 1.)
    G.box((11.05, 1.6, z + .4), (.7, 5., .3), 'black'); [neon(G, ring((11.05, 0. + 1.05 * i), .24, 18), ('glow_amber', 'glow_red')[i % 2], .05, z + .55, True) for i in range(4)]; lamp((11.1, 2., z + 1.4), 60, AMBER, .5); wash(40, -16, 6, 5200, (1, .48, .22)); wash(40, -13, 9, 1500, (.9, .3, .8)); G.done('m0')
    return dict(z=-22, w=40, y0=-14.5, h=26., ppm=75, haze=((.075, .06, .15), .16), tilt=0)
def mid1():
    mats(); matte(); G = Geo(); r = random.Random(77); W = 80.; R = (2, 7, 13, 2, 7, 4, 10, 9, 12, 0, 3, 6); M = ('concrete', 'brick_dark', 'concrete', 'brick_red')
    def row(L, z, seed, p):
        k = W / sum(l[0] for l in L); x = 0
        for i, (w, h, st, up) in enumerate(L):
            w *= k; tower(G, x + .1, w - .2, -19, h, z - r.uniform(0, 3), seed + i, 4, r.choice((.95, 1.1, 1.3)), r.choice((1.45, 1.6)), p * r.uniform(.6, 1.3), R if st == 2 else (2, 7, 13, 2, 7, 4), M[(i * 5 + seed) % 4] if st != 3 else 'metal', st)
            if up: tower(G, x + w * .2, w * .6, h, h + up, z - 3.4, seed + 50 + i, 3, 1.1, 1.5, p, R, M[(i * 3 + seed) % 4], st)
            t = h + up + .4; q = r.random()
            if q < .3: antenna(G, x + w * .5, t, z - 4, 3., i)
            elif q < .5: tank(G, x + w * .5, t, z - 5, .6)
            elif q < .75: G.box((x + w * .45, t + .5, z - 5), (w * .3, 1., 1.2), 'metal')
            if h + up > 10.5: G.cyl((x + w / 2, t, z - 4), (x + w / 2, t + 2.6, z - 4), .06, 'metal', 6, r2=.02); G.lathe((x + w / 2, t + 2.6, z - 4), [(0, 0), (.16, .1), (.16, .28), (0, .4)], 'glow_red', 8)
            x += w
    lo = lambda L, k, q: [(w, q + (h - 7) * k, st, up and max(1.7, up * k)) for w, h, st, up in L]
    row(lo([(6, 8.4, 2, 0), (4.2, 11.8, 0, 2.2), (6.5, 7.4, 1, 0), (3.6, 13.4, 3, 0), (5.2, 9, 2, 1.6), (7, 7.2, 2, 0), (4, 12.6, 1, 0), (5.6, 8.6, 0, 1.6), (4.4, 14.4, 0, 3.2), (6.4, 7.8, 2, 0), (5, 10.4, 3, 0), (5.4, 8, 1, 0), (4, 13.2, 2, 1.6), (6, 9.2, 0, 0)], .45, 3.2), 0, 1, .5)
    row(lo([(5, 10, 0, 0), (4, 14.6, 3, 2), (6, 9, 2, 0), (4.4, 12, 1, 0), (5, 9.4, 0, 2), (3.4, 16, 0, 0), (5, 11, 2, 0), (6, 9.4, 1, 0), (4, 13, 0, 1.6), (5, 10.6, 3, 0), (4.4, 15, 1, 2.2), (5.6, 9, 2, 0)], .55, 5.6), -9, 21, .42)
    wash(80, -16, 9, 7000, (1, .5, .3)); wash(80, -9, 16, 5200, (.72, .4, 1.)); G.done('m1')
    return dict(z=-50, w=80, y0=-16., h=32., ppm=38, haze=((.10, .075, .19), .30), mist=(-4, -20), tilt=0)
def matte():
    b = MATS['win_dark'].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .03, .055, 1); b.inputs['Roughness'].default_value = .4; b.inputs['Specular IOR Level'].default_value = .15
def back():
    """zoom_far.py's skyline, filling the far view exactly"""
    m = bpy.data.materials.new('far'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o, e, t = [nt.nodes.new('ShaderNode' + k) for k in ('OutputMaterial', 'Emission', 'TexImage')]; t.image = bpy.data.images.load(f'{TEX}/far.hdr'); g = nt.nodes.new('ShaderNodeVectorMath'); g.operation = 'MULTIPLY'; g.inputs[1].default_value = (.46, .47, .60); nt.links.new(t.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])
    MATS['far'] = m; m['tile'] = 1.; m['px'] = [1024, 0, 0]; k = 100 * math.tan(math.radians(50)); q = k * 1550 / 3072; G = Geo(); G.poly([(a * k, 3.2 + b * q, 13.5 - 100) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 'far', [(0, 0), (1, 0), (1, 1), (0, 1)]); return G.done('far')
def mids(): return [mid0, mid1]

# ---------------------------------------------------------------- kit
def kits():
    mats(); surf('plaster_b', 'grey_plaster_02', 3., tint=(.75, .95, 1.05), px=(512, 512, 0)); MATS['plaster_b']['tile'] = 1
    surf('shell', 'smudge', 1.3, tint=(.02, .021, .025), rough=.28, px=(512, 0, 0)); surf('white', 'smudge', 1.3, tint=(.80, .81, .83), rough=.22, px=(512, 0, 0)); surf('red', 'smudge', 1.7, tint=(.72, .018, .014), mr=True, px=(512, 0, 512)); surf('blue', 'smudge', 1.7, tint=(.02, .16, .78), mr=True, px=(512, 0, 512)); surf('green', 'smudge', 1.7, tint=(.02, .42, .12), mr=True, px=(512, 0, 512)); surf('chrome', col=(.70, .72, .76), rough=.24, metal=.9); surf('felt', col=(.055, .058, .068), rough=.95); surf('yellow', 'scuffed', 1.5, tint=(.95, .58, .03), rough=.5, px=(512, 256, 0)); surf('ink', col=(.012, .012, .014), rough=.5)
    surf('glow_rim', col=(.35, .75, 1.), emit=2.5); surf('glow_led', col=(.1, 1., .35), emit=4); surf('glow_btn', col=(.75, .88, 1.), emit=2); surf('glow_green', col=(.08, .9, .2), emit=3); surf('print_back', col=(.55, .58, .62), rough=.6); surf('print_name', col=(.08, .08, .1), rough=.4); surf('print', col=(.82, .84, .88), rough=.55); surf('ph_leaf', col=(.05, .1, .03))
    roofs(); boxes(); buttons(); rest(); merge('kit', ('glow_pink', 'glow_cyan', 'glow_amber', 'glow_warm', 'glow_red', 'glow_green'))
    for n in SMALL: m = bpy.data.materials.get(n); m and m.__setitem__('px', [512, 256, 0])
SMALL = ('concrete', 'ph_modular_factory_facade_trim_01', 'ph_modular_urban_apartments_facade_trim_01', 'ph_modular_urban_apartments_facade_trim_02', 'ph_modular_urban_apartments_facade_objects', 'ph_modular_urban_apartments_facade_plaster', 'brick_dark')      # their pictures are repeated often enough: 512 will do
def roof_block(name, w, wins, a, n, crown, wall, seed, swap=None, lit=.45):
    """the walked roof with the top of its building: y 0 … -9, front at z 1.95, back at z -6.6"""
    G = Geo(); z0, z1 = -6.6, 1.95; W = w / n; H = 3.0; facade(G, -w / 2, -9.3, z1, n, 3, a, {'*': wins}, W=W, H=H, lit=lit, seed=seed, tris=420, swap=swap); trim(G, -w / 2, -.62, z1, n, a, crown, W=W, tris=420, s=.62 / (.75 if a == UA else .32) if a == UA else 1.2)
    G.poly([(-w / 2, -.62, z1 - .01), (w / 2, -.62, z1 - .01), (w / 2, 0, z1 - .01), (-w / 2, 0, z1 - .01)], 'metal', n=(0, 0, 1))
    for sx in (-1, 1): G.poly([(sx * w / 2, -9.3, z0), (sx * w / 2, -9.3, z1), (sx * w / 2, 0, z1), (sx * w / 2, 0, z0)], wall, n=(sx, 0, 0)); G.box((sx * (w / 2 - .04), -.03, (z0 + z1) / 2), (.2, .1, z1 - z0), 'metal')
    m = 5; k = max(4, round(w / 1.4))
    for i in range(k):
        for j in range(m): q = [(-w / 2 + w * a_ / k, 0, z0 + (z1 - z0) * b_ / m) for a_, b_ in ((i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j))]; G.poly(q, 'wetfelt', [((x + seed * 1.7) / 5, -(z + seed * .9) / 5) for x, _, z in q])
    G.box((0, .10, z1 - .12), (w + .16, .22, .34), 'metal', bevel=.03); G.box((0, .3, z0 + .15), (w, .62, .3), wall, skip=((0, -1, 0),)); G.box((0, .64, z0 + .15), (w + .1, .07, .42), 'metal'); G.poly([(w / 2, -9.3, z0), (-w / 2, -9.3, z0), (-w / 2, 0, z0), (w / 2, 0, z0)], 'black'); return G
def crate(G, x, y, z, ry, h=.42): scan(G, 'plastic_crate_01', None, 260, (x, y, z), ry, h=h)
def roofs():
    G = roof_block('roof_a', 11., ('centered_medium_02', 'centered_large_02', 'centered_medium_02'), UF, 3, 'crown_standard_standard_01', 'brick_red', 1)
    bulkhead(G, -3.6, 0, -5., door='red'); skylight(G, .6, 0, -3.9, 2.6, 1.5, .85, 9); vent(G, 2.7, 0, -4.4, 1.1); aircon(G, 4.0, .05, -4.6, -12, 1.5); aircon(G, 4.0, .05 + 1.38, -4.75, -12, 1.35, True); antenna(G, -1.9, 0, -6., 3.6, 2); crate(G, -1.85, 0, -4.6, 20); crate(G, -1.8, .4, -4.65, -8); scan(G, 'plastic_monobloc_chair_01', None, 700, (-1.0, 0, -2.6), 150, h=1.2); G.tube([(4.6, .06, -6.), (4.6, .06, -2.2), (3.9, .06, -2.2), (3.9, .06, -4.2)], .05, 'galv', 6)
    kit('roof_a', G.done('roof_a'), top=0, hang=0, dens=1.); for_lamps('roof_a', [((-3.85, 2.25, -3.3), 26, WARM, .06), ((.6, 1.6, -3.), 10, WARM, .3)]); arealight((-1., -8., 5.5), (0, -2., 1.9), 300, (1, .5, .22), 8, 1.5, 'L_ra', parent=K.KIT['roof_a']); arealight((5.5, 4., -1.), (0, .5, -4.5), 38, (1, .1, .45), 2., 2., 'L_ra2', parent=K.KIT['roof_a'])
    G = roof_block('roof_b', 8., ('centered_double_02', 'centered_large_02', 'centered_double_02'), UA, 3, 'crown_standard_standard_01', 'brick_dark', 4)
    G.box((-1.6, .95, -5.1), (2.9, 1.5, 1.7), 'metal', bevel=.04); [G.box((-1.6, .55 + .16 * i, -4.24), (2.5, .05, .05), 'black') for i in range(7)]; [G.box((sx, .1, -5.1), (.12, .22, 1.7), 'steel') for sx in (-2.7, -.5)]
    for sx in (-2.3, -.9): G.lathe((sx, 1.7, -5.1), [(.5, 0), (.52, .12), (.44, .14), (.42, .02)], 'metal', 18); G.lathe((sx, 1.74, -5.1), [(.42, 0), (0, .03)], 'black', 12)
    G.tube([(-.1, 1.2, -5.1), (.5, 1.2, -5.1), (.5, .15, -5.1), (.5, .15, -6.4)], .11, 'galv', 8); dish(G, 2.9, 0, -5.3, .55, 25); scan(G, 'potted_plant_02', None, 900, (1.6, 0, -4.9), 30, h=1.5, px=(512, 0, 0)); scan(G, 'pachira_aquatica_01', None, 900, (3.3, 0, -3.8), 90, h=1.7, px=(512, 0, 0)); scan(G, 'mid_century_lounge_chair', None, 900, (2.3, 0, -3.), -25, h=1.35); crate(G, 1.2, 0, -3.1, 10)
    for x in (-3.7, 0, 3.7): G.cyl((x, 0, -6.3), (x, 2.9, -6.3), .035, 'steel', 6)
    bulbs(G, (-3.7, 2.88, -6.25), (0, 2.88, -6.25), .35, 9); bulbs(G, (0, 2.88, -6.25), (3.7, 2.88, -6.25), .35, 9); kit('roof_b', G.done('roof_b'), top=0, hang=0); for_lamps('roof_b', [((-1.9, 2.2, -5.6), 14, WARM, .5), ((1.9, 2.2, -5.6), 18, WARM, .5)]); arealight((0., -8., 5.5), (0, -2., 1.9), 260, (1, .5, .22), 6, 1.5, 'L_rb', parent=K.KIT['roof_b']); arealight((-4.5, 4., -1.), (0, .5, -4.5), 34, (.1, .7, 1.), 2., 2., 'L_rb2', parent=K.KIT['roof_b'])
    G = roof_block('roof_c', 6., ('tall_small_01', 'tall_small_01'), UF, 2, 'crown_standard_standard_01', 'brick_red', 7)
    G.box((-1.5, .8, -5.2), (1.7, 1.6, .9), 'brick_red', skip=((0, -1, 0),)); G.box((-1.5, 1.66, -5.2), (1.95, .14, 1.12), 'concrete'); [G.lathe((-2. + .5 * i, 1.73, -5.2), [(.17, 0), (.15, .36), (.19, .4), (.19, .46), (.12, .46), (.1, .2)], 'rust' if 0 else 'steel', 12) for i in range(3)]
    vent(G, .4, 0, -4.8, 1.2); vent(G, 1.2, 0, -5.4, .9); G.box((1.9, .32, -3.6), (1.2, .1, 1.), 'steel'); G.box((1.9, .16, -3.6), (1.1, .32, .9), 'concrete'); G.cyl((1.5, .4, -3.95), (2.3, .4, -3.95), .03, 'steel', 6); antenna(G, 2.4, 0, -5.9, 3., 5); crate(G, -.3, 0, -3.2, 35)
    kit('roof_c', G.done('roof_c'), top=0, hang=0); arealight((0., -8., 5.5), (0, -2., 1.9), 230, (1, .5, .22), 5, 1.5, 'L_rc', parent=K.KIT['roof_c']); arealight((4., 4., -1.), (0, .5, -4.5), 30, (1, .45, .12), 2., 2., 'L_rc2', parent=K.KIT['roof_c'])
def for_lamps(n, L):
    for i, (p, w, c, r) in enumerate(L): l = bpy.data.lights.new(f'L_{n}{i}', 'POINT'); l.energy = w; l.color = c; l.shadow_soft_size = r; q = bpy.data.objects.new(l.name, l); bpy.context.scene.collection.objects.link(q); q.parent = K.KIT[n]; q.location = V(p); q['grp'] = 'lamp'; q.visible_glossy = False
def shellbox(G, w, h, d, t, r, y0, mat='shell', inner='felt', n=5):
    """a rounded box open to the front: outside, front rim, inside; front edge at z = d/2"""
    O = rrect(w, h, r, n, (0, y0 + h / 2)); I = rrect(w - 2 * t, h - 2 * t, max(.03, r - t * .6), n, (0, y0 + h / 2)); z1, z0, b = d / 2, -d / 2, .022; m = len(O); Lp = 0; T = MATS[mat]['tile']
    Ob = rrect(w - 2 * b, h - 2 * b, max(.02, r - b), n, (0, y0 + h / 2)); Ib = rrect(w - 2 * t - 2 * -b, h - 2 * t + 2 * b, max(.03, r - t * .6 + b), n, (0, y0 + h / 2))
    for i in range(m):
        j = (i + 1) % m; e = math.dist(O[i], O[j]); u0, u1 = Lp / T, (Lp + e) / T; Lp += e; q = lambda A, B, za, zb, mt, fl=False: G.poly([(*A[i], za), (*A[j], za), (*B[j], zb), (*B[i], zb)][::-1 if fl else 1], mt, [(u0, za / T), (u1, za / T), (u1, zb / T), (u0, zb / T)][::-1 if fl else 1])
        q(O, O, z0, z1 - b, mat); q(O, Ob, z1 - b, z1, mat); q(Ob, Ib, z1, z1, mat); q(Ib, I, z1, z1 - b, mat); q(I, I, z1 - b, z0 + t, inner)
    Oz = [(x, y) for x, y in O]; G.poly([(x, y, z0) for x, y in Oz][::-1], mat); return I
def boxes():
    w, h, d, t = 3.4, 2.1, 1.5, .09; G = Geo(); shellbox(G, w, h, d, t, .2, 0); z = -d / 2 + t + .012; q = rrect(w - 2 * t - .03, h - 2 * t - .03, .13, 5, (0, h / 2)); x0, x1, y0, y1 = -w / 2 + t, w / 2 - t, t, h - t
    G.poly([(x, y, z) for x, y in q], 'print_back', [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in q])
    O, I = rrect(w - .055, h - .055, .175, 5, (0, h / 2)), rrect(w - .105, h - .105, .15, 5, (0, h / 2)); n = len(O); zz = d / 2 + .012
    for i in range(n): j = (i + 1) % n; G.poly([(*O[i], zz), (*O[j], zz), (*I[j], zz), (*I[i], zz)], 'glow_rim'); G.poly([(*O[j], zz), (*O[i], zz), (*O[i], zz - .015), (*O[j], zz - .015)], 'shell'); G.poly([(*I[i], zz), (*I[j], zz), (*I[j], zz - .015), (*I[i], zz - .015)], 'shell')
    G.slab(rrect(1.02, .3, .07, 3, (-w / 2 + .19 + .51, .16 + .15)), d / 2 - .13, d / 2 - .09, 'shell', bevel=.012); G.poly([(-w / 2 + .22, .185, d / 2 - .087), (-w / 2 + 1.18, .185, d / 2 - .087), (-w / 2 + 1.18, .435, d / 2 - .087), (-w / 2 + .22, .435, d / 2 - .087)], 'print_name', [(0, 0), (1, 0), (1, 1), (0, 1)]); G.lathe((0, h - t / 2, d / 2 + .001), [(.045, 0), (.045, .01), (.03, .014), (0, .016)], 'chrome', 14, rot=(90, 0, 0))
    for x in (-1.25, 1.25): G.box((x, h + .035, -.3), (.34, .09, .5), 'shell', bevel=.02); G.cyl((x, h + .04, -.3), (x, h + .16, -.3), .035, 'chrome', 8)
    for x in (-.9, -.6, -.3, 0, .3, .6, .9): G.box((x, h - .004, .35), (.2, .012, .03), 'ink')
    kit('box', G.done('box'), top=h, hang=0, points=dict(back=[0, h / 2, round(z, 3)], name=[-w / 2 + .7, .31, .66]), lamps=[((0, 1.75, .45), 26, (.93, .96, 1.), .35)])
    # the billboard: a browser window on legs, with a hole that a box fits into
    G = Geo(); W, H, L = 8., 5., 1.15; hx, hy, hw, hh = 0., L + .62 + (H - .86 - 2.2) / 2 - .28, 3.5, 2.2; hc = (hx, hy + hh / 2 + .12); D = .5; hole = [(hx - hw / 2, hc[1] - hh / 2), (hx - hw / 2, hc[1] + hh / 2), (hx + hw / 2, hc[1] + hh / 2), (hx + hw / 2, hc[1] - hh / 2)]
    G.slab(rrect(W, H, .22, 5, (0, L + H / 2)), -D / 2, D / 2, 'white', holes=[hole], bevel=.03, back=True); bar = L + H - .72; f = D / 2
    G.box((0, bar + .02, f + .012), (W - .2, .03, .024), 'metal')
    for i, m in enumerate(('glow_red', 'glow_amber', 'glow_green')): x = -W / 2 + .45 + i * .42; G.lathe((x, bar + .37, f), [(.165, 0), (.165, .05), (.14, .06)], 'chrome', 20, rot=(90, 0, 0)); G.lathe((x, bar + .37, f + .03), [(.135, 0), (.12, .05), (.07, .075), (0, .085)], m, 20, rot=(90, 0, 0))
    G.slab(rrect(W - 2.7, .36, .17, 5, (.75, bar + .37)), f, f + .02, 'metal', bevel=.008); G.slab(rrect(W - 2.76, .30, .14, 5, (.75, bar + .37)), f + .021, f + .024, 'ink'); px0, px1, py0, py1 = -W / 2 + .12, W / 2 - .12, L + .12, bar - .03
    page = [(px0, py0), (px1, py0), (px1, py1), (px0, py1)]; from mathutils.geometry import tessellate_polygon; P = [[Vector((*p, 0)) for p in page], [Vector((*p, 0)) for p in hole]]; A = [p for l in P for p in l]
    for T in tessellate_polygon(P):
        q = [A[i] for i in T]; q = q if (q[1] - q[0]).cross(q[2] - q[0]).z > 0 else q[::-1]; G.poly([(p.x, p.y, f + .012) for p in q], 'print', [((p.x - px0) / (px1 - px0), (p.y - py0) / (py1 - py0)) for p in q])
    for (a, b), (c, d_) in zip(hole, hole[1:] + hole[:1]): G.poly([(a, b, f), (c, d_, f), (c, d_, -1.05), (a, b, -1.05)][::-1], 'metal'); G.box(((a + c) / 2, (b + d_) / 2, f + .02), (abs(c - a) + .1, abs(d_ - b) + .1, .05) if 0 else ((abs(c - a) + .12, .08, .06) if abs(c - a) > .1 else (.08, abs(d_ - b) + .12, .06)), 'steel')
    G.poly([(*p, -1.05) for p in hole][::-1], 'black')
    for x in (-3.2, -1.1, 1.1, 3.2): G.box((x, L / 2 + .3, -.15), (.2, L + .6, .2), 'steel'); G.box((x, .04, -.15), (.5, .08, .5), 'steel'); G.cyl((x, L + 3.4, -.3), (x, .05, -2.1), .06, 'steel', 6); G.box((x, .04, -2.1), (.4, .08, .4), 'steel'); G.box((x, L + 2., -.33), (.12, 3.8, .12), 'steel')
    for a, b in ((-3.2, -1.1), (-1.1, 1.1), (1.1, 3.2)): G.cyl((a, .1, -.15), (b, L, -.15), .03, 'steel', 5); G.cyl((b, .1, -.15), (a, L, -.15), .03, 'steel', 5)
    for x in (-2.6, 0, 2.6): G.tube([(x, L + H, -.1), (x, L + H + .22, .2), (x, L + H + .26, .85)], .03, 'black', 6); G.lathe((x, L + H + .12, .95), [(.2, 0), (.19, .03), (.07, .16), (0, .18)], 'black', 14); G.lathe((x, L + H + .1, .95), [(0, 0), (.13, .03)], 'glow_warm', 12)
    kit('browser', G.done('browser'), top=round(L + H, 3), hang=None, points=dict(hole=[hc[0], round(hc[1], 3), round(f, 3)], hole_base=[0, round(hc[1] - hh / 2, 3), 0]), lamps=[((x, L + H + .05, 1.05), 34, WARM, .12) for x in (-2.6, 0, 2.6)] + [((0, hc[1], -.4), 5, (.6, .8, 1), .3)])
def icon(G, k, y, mat, s=1., h=.035, bev=.012, c=(0, 0)):
    """raised picture lying on a button; its top away from the camera"""
    def put(o, holes=()): G.slab([(c[0] + a * s, c[1] + b * s) for a, b in o], 0, h, mat, holes=[[(c[0] + a * s, c[1] + b * s) for a, b in q] for q in holes], bevel=bev, M=Matrix.Translation((0, y, 0)) @ FLAT)
    if k == 'mic': put(rrect(.24, .44, .119, 6, (0, .13))); put(arc(.205, .265, 180, 360, 16, (0, .08))); put([(-.03, -.32), (.03, -.32), (.03, -.186), (-.03, -.186)]); put(rrect(.3, .06, .029, 4, (0, -.352)))
    if k == 'cam': put(rrect(.5, .4, .07, 5, (-.1, 0))); put([(.2, -.02), (.38, -.15), (.38, .15), (.2, .02)][:4])
    if k == 'share': o = [(-.32, -.3), (.32, -.3), (.32, .06), (.25, .06), (.25, -.23), (-.25, -.23), (-.25, .06), (-.32, .06)]; put(o); put([(-.05, -.12), (.05, -.12), (.05, .16), (.17, .16), (0, .36), (-.17, .16), (-.05, .16)])
    if k == 'leave':
        a = arc(.30, .46, 35, 145, 16, (0, -.36)); put(a); put(rrect(.21, .17, .05, 4, (-.315, -.09))); put(rrect(.21, .17, .05, 4, (.315, -.09)))
def button(name, mat, ic, r=.85, h=.5, s=1.5, cap=False, ink='white'):
    G = Geo(); b = h * .42; G.lathe((0, 0, 0), [(r * 1., 0), (r * 1., b * .75), (r * .97, b), (r * .9, b), (r * .89, b * .7)], 'shell', 48, tile=1.2); G.lathe((0, 0, 0), [(r * .905, b + .004), (r * .955, b + .004)][::-1], 'glow_btn', 48)
    for i in range(8): a = math.pi / 4 * (i + .5); G.lathe((r * .995 * math.cos(a), b * .38, r * .995 * math.sin(a)), [(.035, 0), (.03, .012), (0, .014)], 'chrome', 8, rot=(0, 0, -90) if 0 else (90 * math.sin(a), 0, -90 * math.cos(a)))
    C = Geo() if cap else G; y0 = 0 if cap else b; rr = r * .885; H = h - (0 if not cap else b); top = h - b if cap else h; e = min(.12, (h - b) * .55); C.lathe((0, 0, 0), [(rr, y0 - (.1 if cap else .05)), (rr, top - e - .02), (rr - e * .12, top - e * .45), (rr - e * .5, top - e * .12), (rr - e * 1.1, top - .012), (rr * .5, top - .002), (0, top)], mat, 48, tile=1.7)
    return G, C, top
def buttons():
    for n, m, i in (('btn_mic', 'blue', 'mic'), ('btn_cam', 'shell', 'cam'), ('btn_share', 'green', 'share'), ('btn_leave', 'red', 'leave')): G, C, t = button(n, m, i); icon(G, i, t - .012, 'white', 1.45); kit(n, G.done(n, smooth=50), top=t, hang=None)
    G, C, t = button('mute', 'red', 'mic', 1.3, .9, cap=True); icon(C, 'mic', t - .012, 'white', 2.1, .045, .014); a = math.radians(45); u, v = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a))); M = Matrix.Translation((0, t + .032, 0)) @ FLAT; q = lambda l, w: [tuple(u * x + v * y) for x, y in ((-l, -w), (l, -w), (l, w), (-l, w))]
    C.slab(q(.86, .115), 0, .012, 'red', M=M); C.slab(q(.86, .06), 0, .03, 'white', bevel=.01, M=M); o = kit('mute', G.done('mute', smooth=50), top=.9, hang=None); P = V(0, .9 * .42, 0); c = C.done('cap', smooth=50); c.data.transform(Matrix.Translation(P)); child(c, 'cap', o, (0, .9 * .42, 0))
def rest():
    G = Geo(); G.rbox((0, .16, 0), (1.6, .24, 1.), 'white', .07, 3); G.box((0, .03, 0), (1.3, .06, .8), 'ink')
    for i in range(9): G.box((-.5 + i * .125, .284, -.18), (.06, .008, .36), 'ink')
    G.box((0, .15, .5), (1.42, .075, .012), 'ink', bevel=.004)
    for i in range(6): G.lathe((-.55 + i * .13, .15, .505), [(.022, 0), (.018, .008), (0, .01)], 'glow_led', 10, rot=(90, 0, 0))
    G.lathe((.58, .15, .504), [(.05, 0), (.045, .02), (0, .022)], 'chrome', 14, rot=(90, 0, 0))
    for x, l in ((-.66, 12), (0, -4), (.66, -14)): a = math.radians(l); d = Vector((-math.sin(a), math.cos(a), 0)); p = Vector((x, .27, -.44)); G.cyl(p - Vector((0, .1, 0)), p + d * .09, .06, 'ink', 12); G.cyl(p + d * .09, p + d * .98, .043, 'ink', 12, r2=.032); G.lathe(p + d * .98, [(.032, 0), (.025, .022), (0, .03)], 'ink', 10)
    G.tube([(.4, .12, -.5), (.4, .1, -.66), (.3, .03, -.72), (-.5, .03, -.78), (-.8, .03, -.6)], .025, 'ink', 6); kit('router', G.done('router'), top=.28, hang=None, points=dict(leds=[-.225, .15, .51]))
    G = Geo(); r = random.Random(3); n = 26; up = [(1.8 - 3.6 * i / n, .62 + r.uniform(-.006, .008)) for i in range(n + 1)]; lo = [(-1.8 + 3.6 * i / n, r.uniform(-.004, .012)) for i in range(n + 1)]; G.slab(lo + up, -.35, .35, 'ink', bevel=.018, back=True); kit('bar', G.done('bar', smooth=20), top=.62, hang=0)
    # crane hook: origin at the top of the cable
    G = Geo(); L = 5.
    for x in (-.09, .09): G.cyl((x, 0, 0), (x, -L + .1, 0), .022, 'steel', 6, cap=False)
    G.rbox((0, -L - .16, 0), (.5, .72, .3), 'yellow', .06, 2); G.cyl((0, -L - .08, -.18), (0, -L - .08, .18), .17, 'steel', 20); G.cyl((0, -L - .08, .17), (0, -L - .08, .2), .06, 'chrome', 10); [G.box((x, -L - .16, .152), (.07, .72, .004), 'ink', rot=(0, 0, 0)) for x in ()]
    for i in range(3): G.box((0, -L - .36 - .055 * i, .152), (.42, .026, .006), 'ink')
    G.cyl((0, -L - .5, 0), (0, -L - .72, 0), .07, 'steel', 12); c = Vector((0, -L - 1.08, 0)); R = .235; P = [Vector((0, -L - .7, 0)), Vector((0, -L - .78, 0))] + [c + Vector((R * math.sin(math.radians(a)), R * math.cos(math.radians(a)), 0)) for a in range(20, 301, 20)]; n = len(P)
    ring_ = []; seg = 10; T = MATS['steel']['tile']
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); w = Vector((0, 0, 1)); u = d.cross(w); t = i / (n - 1); a, b = (.07 + .055 * math.sin(math.pi * min(1, t * 1.15)) ** 1.5) * (1 - .55 * max(0, t - .8) / .2), .06 * (1 - .35 * max(0, t - .7) / .3); ring_.append([p + u * a * math.cos(2 * math.pi * k / seg) + w * b * math.sin(2 * math.pi * k / seg) for k in range(seg)])
    for i in range(n - 1):
        for k in range(seg): j = (k + 1) % seg; G.poly([ring_[i][k], ring_[i][j], ring_[i + 1][j], ring_[i + 1][k]], 'steel', [(i * .09 / T, k * .06 / T), (i * .09 / T, (k + 1) * .06 / T), ((i + 1) * .09 / T, (k + 1) * .06 / T), ((i + 1) * .09 / T, k * .06 / T)])
    G.poly(ring_[-1], 'steel'); G.cyl((0, -L - .74, 0), (0, -L - .8, 0), .1, 'steel', 14); G.box((-.13, -L - .93, 0), (.03, .3, .07), 'chrome', rot=(0, 0, -28)); kit('hook', G.done('hook', smooth=50, fix=False), hang=0, points=dict(hook=[0, round(-L - 1.08 - R + .06, 3), 0]))
    G = Geo(); tank(G, 0, 0, 0); kit('tank', G.done('tank'), top=None, hang=None); G = Geo(); dish(G, 0, 0, 0, .95, -28, 38, post=.9, seg=28); G.box((0, .05, 0), (.8, .1, .8), 'concrete', bevel=.02); kit('satellite', G.done('satellite', smooth=50), hang=None)
def dress():
    return [('roof_a', (8, 0, 0), 0), ('roof_b', (27, -.4, 0), 0), ('roof_c', (50, .4, 0), 0), ('roof_a', (68, 0, 0), 0), ('box', (15.8, .3, 0), 0), ('box', (19.6, 1.5, 0), 0), ('browser', (28, -.4, -3.4), 0), ('btn_mic', (6, 0, .1), 0), ('btn_leave', (10, 0, .1), 0), ('mute', (48.6, .4, 0), 0), ('bar', (56, 1.6, 0), 0), ('router', (51.6, .4, 0), 0), ('hook', (14, 9.4, 0), 0), ('hook', (59, 9.6, 0), 0), ('btn_share', (66.5, 0, 0), 0), ('btn_cam', (70, 0, 0), 0), ('tank', (72, 0, -4.4), 0), ('satellite', (64.6, 0, -4.), 0)]
