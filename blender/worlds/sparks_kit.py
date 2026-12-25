"""Kit of the snow slope: phones, a guzheng, a gong, an office chair, a restaurant table, a desk on skis, drifts, rocks, a fir, a trail sign."""
from kit import *
import sparks as S
from yahoo import merge, at, beam, patch
TAU = math.tau
def n3(*p): return noise.noise(Vector((*p, .5)[:3]))
def rr(w, h, r, n):
    """outline of a rounded rectangle, counter-clockwise from the front (x, y)"""
    return [(sx * (w / 2 - r) + r * math.cos(a), sy * (h / 2 - r) + r * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [math.radians(a0 + 90 * i / n) for i in range(n + 1)]]
def slab(G, O, y0, y1, b, mat, back=None):
    """outline (x, −z) lying flat between y0 and y1 with a rounded edge b"""
    n = len(O); L = [(1 - 0, y0, .45), (1, y0 + b, 0), (1, y1 - b, 0), (1, y1, .45)]; m = max(abs(p[0]) for p in O), max(abs(p[1]) for p in O); I = lambda p, e: Vector((p[0] * (1 - b * e / m[0]), 0, -p[1] * (1 - b * e / m[1]))); R_ = [[I(p, e * 2) + Vector((0, y, 0)) for p in O] for _, y, e in L]
    for a, c in zip(R_, R_[1:]):
        for i in range(n): e = (i + 1) % n; G.poly([a[i], a[e], c[e], c[i]], mat)
    G.poly(R_[0][::-1], back or mat); return R_[-1]
def phone(big):
    """lies on its back, the long side along x (its top to the right); the screen's picture is upright seen from the camera"""
    L = 6. if big else .9; W, T = L * .515, L * .075; n = 6 if big else 3; G = Geo(); O = rr(L, W, L * .085, n); top = slab(G, O, 0, T, L * .018, 'phone'); G.poly(top, 'phone_glass'); y = T + (.004 if big else .002); sw, sh = L * .74, W * .885; x0 = -L * .012
    G.poly([(x0 - sw / 2, y, sh / 2), (x0 + sw / 2, y, sh / 2), (x0 + sw / 2, y, -sh / 2), (x0 - sw / 2, y, -sh / 2)], 'screen_phone', [(0, 0), (1, 0), (1, 1), (0, 1)], n=(0, 1, 0))
    if not big: G.box((L * .15, T * .55, W / 2), (L * .13, T * .22, L * .012), 'phone_trim', skip=((0, 0, -1),)); G.poly([(L * .425, y, W * .1), (L * .435, y, W * .1), (L * .435, y, -W * .1), (L * .425, y, -W * .1)], 'phone_trim', n=(0, 1, 0)); kit('phone', G.done('phone'), top=round(T, 4), dens=.55); return
    G.box((L * .15, T * .55, W / 2 + .01), (.8, .11, .06), 'phone_trim', bevel=.03, along=0); G.box((L * .30, T * .55, W / 2 + .01), (.34, .11, .06), 'phone_trim', bevel=.03, along=0); G.box((L / 2 + .005, T * .55, -W * .28), (.05, .11, .34), 'phone_trim', bevel=.02, along=2)
    for i in range(16): G.box((L * .43, y, (i - 7.5) * .058), (.05, .008, .035), 'phone_trim', bevel=.003)
    G.lathe((L * .43, y - .004, -W * .3), [(.075, 0), (.07, .012), (.045, .012), (.04, .004), (0, .005)], 'phone_trim', 18); G.box((L * .43, y, W * .29), (.05, .006, .12), 'phone_glass')
    for k, z in enumerate((-.62, 0, .62)):      # three touch keys: back, home, recent
        x = -L * .435
        if k == 0: G.tube([(x + .09, y, z + .1), (x + .09, y, z - .1), (x - .08, y, z), (x + .09, y, z + .1)], .012, 'phone_mark', 4)
        elif k == 1: G.tube([(x + .09 * math.cos(a), y, z + .09 * math.sin(a)) for a in [TAU * i / 16 for i in range(17)]], .012, 'phone_mark', 4)
        else: G.tube([(x + a * .08, y, z + b * .08) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], .012, 'phone_mark', 4)
    G.poly([(L * .47, -.001, .3), (L * .47, -.001, -.3), (L * .45, -.001, -.3), (L * .45, -.001, .3)], 'phone_trim', n=(0, -1, 0)); kit('phone_big', G.done('phone_big'), top=round(T, 3), dens=.9)
def guzheng():
    """21 strings over 21 bridges; the board is arched, the ends curl down"""
    G = Geo(); L, W = 3.6, .82; y0 = .62
    def prof(u): return y0 + .30 + .10 * math.sin(math.pi * min(1, max(0, u))) - .34 * max(0, (u - .86) / .14) ** 2 - .12 * max(0, (.08 - u) / .08) ** 2
    def wid(u): return W * (1 - .14 * u) / 2
    def top(u, v): x = -L / 2 + L * u; s = v * 2 - 1; return (x, prof(u) + .10 * (1 - s * s), -s * wid(u))
    patch(G, top, 30, 8, 'lightwood')
    for s in (-1, 1): f = lambda u, v, s=s: (-L / 2 + L * u, prof(u) - .20 + .20 * v + (0 if v < 1 else 0), s * wid(u) * (1 + .02 * (1 - v))); patch(G, f, 24, 1, 'lacquer', flip=s < 0); G.tube([(-L / 2 + L * u, prof(u) - .005, s * (wid(u) + .006)) for u in [i / 24 for i in range(25)]], .016, 'gold', 5)
    patch(G, lambda u, v: (-L / 2 + L * u, prof(u) - .20, -(v * 2 - 1) * wid(u) * 1.02), 16, 1, 'lacquer', flip=True)
    for u0, d in ((0, -1), (1, 1)): x = -L / 2 + L * u0; h = prof(u0); G.box((x + d * .012, h - .06, 0), (.04, .3, wid(u0) * 2.04), 'lacquer', bevel=.012, along=2); G.box((x + d * .036, h - .06, 0), (.012, .17, wid(u0) * 1.5), 'gold', bevel=.005)
    G.box((-L / 2 + .40, prof(.11) + .10, 0), (.05, .09, W * .93), 'lacquer', bevel=.014, along=2); G.box((L / 2 - .52, prof(.856) + .085, 0), (.045, .08, W * .80), 'lacquer', bevel=.014, along=2)
    for i in range(21):       # string, bridge
        s = i / 20 * 2 - 1; z = -s * W * .41; k = i / 20; ub = .30 + .40 * k + .05 * math.sin(k * 3); h = lambda u: prof(u) + .10 * (1 - (s * .86) ** 2); zz = lambda u: z * (1 - .14 * u) * 1.0; x = lambda u: -L / 2 + L * u; bh = .115; pb = (x(ub), h(ub) + bh, zz(ub)); G.tube([(x(.115), h(.11) + .055, zz(.11)), pb, (x(.853), h(.853) + .05, zz(.853))], .0042, 'gold' if i % 5 == 0 else 'wire', 3, cap=False)
        merge_bridge(G, pb[0], h(ub), pb[2], bh)
    for x in (-1.15, 1.05):    # two trestles
        for s in (-1, 1): beam(G, (x - .16, 0, s * .32), (x - .02, y0 + .02, s * .27), .075, None, 'lacquer'); beam(G, (x + .16, 0, s * .32), (x + .02, y0 + .02, s * .27), .075, None, 'lacquer'); G.box((x, .03, s * .32), (.46, .06, .09), 'lacquer', bevel=.015, along=0)
        G.box((x, y0 + .05, 0), (.12, .07, .78), 'lacquer', bevel=.015, along=2); G.box((x, .3, 0), (.05, .07, .6), 'lacquer', bevel=.012, along=2)
    kit('guzheng', G.done('guzheng'), top=1.1, dens=1.25)
def merge_bridge(G, x, y, z, h):
    for s in (-1, 1): G.poly([(x - .01, y, z + s * .036), (x + .01, y, z + s * .036), (x + .008, y + h, z + s * .006), (x - .008, y + h, z + s * .006)], 'ivory', n=(0, .2, s)); G.poly([(x - .01, y, z + s * .036), (x - .008, y + h, z + s * .006), (x - .008, y + h * .8, z), (x - .01, y, z + s * .012)], 'ivory', n=(-1, 0, 0)); G.poly([(x + .01, y, z + s * .036), (x + .008, y + h, z + s * .006), (x + .008, y + h * .8, z), (x + .01, y, z + s * .012)], 'ivory', n=(1, 0, 0))
def gong():
    G = Geo(); H = 2.4
    for x in (-1, 1): beam(G, (x * 1.02, .1, 0), (x * 1.0, H - .12, 0), .13, None, 'lacquer'); G.box((x * 1.02, .07, 0), (.2, .14, 1.0), 'lacquer', bevel=.03, along=2); [beam(G, (x * 1.02, .12, s * .42), (x * 1.01, .62, s * .05), .07, None, 'lacquer') for s in (-1, 1)]; G.lathe((x * 1.0, H - .5, 0), [(.0, 0), (.095, .0), (.095, .05), (0, .05)], 'gold', 10)
    G.tube([(-1.42, H + .06, 0), (-1.2, H - .06, 0), (-.6, H - .1, 0), (0, H - .11, 0), (.6, H - .1, 0), (1.2, H - .06, 0), (1.42, H + .06, 0)], .085, 'lacquer', 8); G.box((0, .3, 0), (1.98, .11, .08), 'lacquer', bevel=.015, along=0); [G.lathe((x * 1.44, H + .09, 0), [(0, -.02), (.07, .03), (.05, .1), (0, .14)], 'gold', 10) for x in (-1, 1)]
    G.tube([(.78, .36, .12), (.74, .9, .16), (.72, 1.12, .17)], .022, 'lightwood', 7); G.rbox((.715, 1.2, .17), (.2, .17, .17), 'f_red', .06, 3)
    o = kit('gong', G.done('gong', smooth=50), top=H, points=dict(gong=(0, 1.32, .08)), dens=1.1); G = Geo(); c = 1.32; R0 = .78
    G.lathe((0, c, .0), [(R0 * .98, -.11), (R0 * 1.0, -.04), (R0, .02), (R0 * .96, .05), (R0 * .80, .055), (R0 * .76, .04), (R0 * .40, .062), (R0 * .27, .072), (R0 * .24, .12), (R0 * .15, .165), (0, .18)], 'bronze', 44, rot=(90, 0, 0), tile=1.6); G.lathe((0, c, .0), [(0, .0), (R0 * .9, -.01), (R0 * .98, -.11)][::-1], 'bronze', 44, rot=(90, 0, 0), tile=1.6); [G.tube([(R0 * f * math.cos(a), c + R0 * f * math.sin(a), .056 if f > .8 else .05) for a in [TAU * k / 44 for k in range(45)]], .006, 'gold', 4, cap=False) for f in (.86, .58, .5)]
    for s in (-1, 1): G.tube([(s * .36, c + R0 * .86, .0), (s * .37, 1.9, .02), (s * .38, H - .1, .06), (s * .38, H - .0, 0), (s * .39, H - .1, -.06), (s * .37, 1.9, -.03)], .018, 'f_red', 6)
    child(G.done('body', smooth=50), 'gong_body', o, (0, H - .1, 0))
def chair():
    G = Geo(); c = 'leather'; G.rbox((0, .84, .02), (.84, .2, .82), c, .09, 4, puff=.05); G.box((0, .72, 0), (.72, .06, .68), 'iron', bevel=.02)
    for i, (y, h, d) in enumerate(((1.12, .32, .22), (1.40, .32, .2), (1.68, .34, .2))): G.rbox((0, y, -.40 - .05 * i), (.84 - .05 * (i == 2), h, d), c, .085, 4, rot=(-8, 0, 0), puff=.05)
    G.rbox((0, 1.36, -.54), (.76, .92, .07), 'iron', .03, 2, rot=(-8, 0, 0)); [G.tube([(s * .44, .76, -.25), (s * .52, .82, -.25), (s * .53, 1.08, -.22), (s * .53, 1.14, -.05), (s * .52, 1.12, .24), (s * .52, .84, .26), (s * .44, .76, .22)], .028, 'chrome', 7) for s in (-1, 1)]; [G.rbox((s * .53, 1.16, 0), (.12, .07, .5), c, .03, 3) for s in (-1, 1)]
    G.lathe((0, .2, 0), [(.07, 0), (.07, .2), (.045, .22), (.045, .5)], 'chrome', 14)
    for k in range(5): a = TAU * k / 5 + .3; x, z = math.cos(a), math.sin(a); G.tube([(x * .05, .27, z * .05), (x * .3, .235, z * .3), (x * .52, .18, z * .52)], .04, 'chrome', 7, r2=.025); [G.cyl((x * .54 - z * s * .035, .075, z * .54 + x * s * .035), (x * .54 - z * s * .075, .075, z * .54 + x * s * .075), .075, 'iron', 12) for s in (-1, 1)]; G.box((x * .54, .14, z * .54), (.07, .06, .07), 'iron', bevel=.015)
    kit('chair', G.done('chair', smooth=50), top=.95, dens=1.3)
def table():
    """a round restaurant table: the cloth hangs in folds"""
    G = Geo(); R0, H, n = .95, 1.14, 72; dr = .62; fo = lambda a: math.sin(a * 11 + .6 * math.sin(a * 3)) * .5 + .5
    def cl(u, v):
        a = TAU * u
        if v < .02: return (0, H, 0)
        if v <= .5: r = R0 * v / .5; return (r * math.cos(a), H - (.004 if v < .5 else .012), -r * math.sin(a))
        k = (v - .5) / .5; r = R0 + .015 + k * (.03 + .13 * fo(a)) ; q = 1 + .05 * math.cos(4 * a); return (r * math.cos(a), H - .012 - dr * k * q, -r * math.sin(a))
    V_ = (0, .3, .49, .5, .54, .62, .74, .87, 1.); m = len(V_) - 1; t = .5
    for i in range(n):
        for j in range(m): q = [cl(i / n, V_[j + 1]), cl((i + 1) / n, V_[j + 1]), cl((i + 1) / n, V_[j]), cl(i / n, V_[j])]; w = [(p[0] / t, -p[2] / t) for p in q] if j < 3 else [(a * TAU * R0 / t, p[1] / t) for p, a in zip(q, (i / n, (i + 1) / n, (i + 1) / n, i / n))]; q, w = (q[:3], w[:3]) if j == 0 else (q, w); G.poly(q, 'cloth', w)
    G.lathe((0, 0, 0), [(.42, 0), (.42, .04), (.12, .1), (.07, .2), (.07, .9)], 'iron', 16)
    for k in range(4):
        a = TAU * k / 4 + .5; x, z = .6 * math.cos(a), .6 * math.sin(a); G.lathe((x, H, z), [(0, .005), (.12, .005), (.13, .012), (.215, .03), (.22, .036), (.13, .022), (0, .018)], 'china', 26); G.lathe((x + .02, H + .02, z), [(.05, 0), (.06, .02), (.1, .085), (.093, .085), (.05, .02), (0, .015)], 'china', 18); b = a + .42; x, z = .62 * math.cos(b), .62 * math.sin(b); G.lathe((x, H, z), [(.045, .003), (.055, .16), (.05, .16), (.04, .012), (0, .012)], 'glass', 14); c = a - .36; x0, z0 = .58 * math.cos(c), .58 * math.sin(c); [G.cyl((x0 - .16 * math.cos(c) + d * math.sin(c), H + .012, z0 - .16 * math.sin(c) - d * math.cos(c)), (x0 + .17 * math.cos(c) + d * 1.6 * math.sin(c), H + .012, z0 + .17 * math.sin(c) - d * 1.6 * math.cos(c)), .007, 'lacquer', 6) for d in (-.012, .012)]
    G.lathe((.0, H, -.12), [(.1, 0), (.1, .02), (.02, .035), (.012, .06), (.012, .42)], 'chrome', 14); G.box((0, H + .56, -.12), (.44, .3, .02), 'iron', bevel=.006); G.poly([(-.205, H + .425, -.108), (.205, H + .425, -.108), (.205, H + .695, -.108), (-.205, H + .695, -.108)], 'print_sign', [(0, 0), (1, 0), (1, 1), (0, 1)]); G.lathe((.24, H, .1), [(.05, .0), (.085, .05), (.09, .13), (.05, .2), (.035, .21), (.03, .23), (0, .235)], 'china', 16); G.tube([(.32, H + .1, .1), (.38, H + .15, .1), (.4, H + .19, .1)], .016, 'china', 6); G.tube([(.17, H + .16, .1), (.1, H + .15, .1), (.12, H + .06, .1), (.17, H + .05, .1)], .012, 'china', 6); kit('table', G.done('table', smooth=60), top=H, dens=1.2)
def drift():
    """wind-packed snow: a long rise to the right, a lip, a soft fall"""
    G = Geo(); L, D, H = 4., 3.4, .8
    def f(u, v):
        x = -L / 2 + L * u; s = v * 2 - 1; lx = 1.42 + .16 * n3(s * 1.5, 3, 1); r = max(0, (x + 2) / (lx + 2)); y = H * (r ** 1.7 * (3 - 2 * r) / 1 if r <= 1 else max(0, 1 - ((x - lx) / (2 - lx)) ** .8)); y = min(y, H); e = max(0, 1 - abs(s) ** 3.2) ** .8; y = y * e + .035 * n3(x * 1.8, s * 2.4, 5) * e * min(1, y * 5); return (x, max(0, y) - (.03 if e < .02 or u in (0, 1) else 0), -s * D / 2)
    patch(G, f, 34, 20, 'snow_wind'); kit('drift', G.done('drift', smooth=80), top=H, dens=.9)
def rocks_():
    for n, a, w, ry, t in (('rock_a', 'namaqualand_boulder_03', 2.1, 30, 2600), ('rock_b', 'namaqualand_boulder_04', 1.7, 200, 2400)): o = S.stone(a, n + 's', w, t, (1024, 256, 0), ry); kit(n, o, top=round(tight([o])[1][1], 3), dens=.8)
def sign():
    G = Geo(); beam(G, (0, -.2, -.02), (.02, 2.35, 0), .15, None, 'wood', .02); g = Geo(); g.prism([(-.95, 0), (.72, 0), (1.02, .26), (.72, .52), (-.95, .52), (-.9, .26)], -.04, .04, 'wood', back=True); g.poly([(-.84, .05, .046), (.7, .05, .046), (.7, .47, .046), (-.84, .47, .046)], 'print_trail', [(0, 0), (1, 0), (1, 1), (0, 1)]); merge(G, g, at(.05, 1.62, .12, 0, 0, 2))
    patch(G, lambda u, v: (-.92 + 1.72 * u, 2.135 + .06 * u + .075 * math.sin(math.pi * v) * min(1, 9 * u, 9 * (1 - u)) * (1 + .5 * n3(u * 5, 1, 2)), .19 - .16 * v), 14, 5, 'snow'); G.lathe((.02, 2.33, 0), [(.12, 0), (.125, .03), (.09, .1), (.04, .13), (0, .14)], 'snow', 10); G.lathe((0, 0, 0), [(.42, -.04), (.36, .05), (.2, .12), (.09, .15)], 'snow', 14); kit('sign', G.done('sign', smooth=45), dens=1.2)
def desk():
    o = ph('metal_office_desk', 'deskscan', tris=5000, px=(1024, 0, 256))['main']; q = tight([o]); s = 2.6 / (q[1][0] - q[0][0]); scale(o, s); base(o); q = tight([o]); d = q[1][2] - q[0][2]; h0 = .22; o.data.transform(Matrix.Translation(V(0, h0, 0))); G = Geo()
    for z in (-d * .34, d * .34):
        P = [(-1.75, .05), (-1.5, .03), (0, .022), (1.4, .025), (1.75, .06), (1.98, .16), (2.12, .30)]; n = len(P)
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            for a, nn in ((.0, 1), (-.028, -1)): G.poly([(x0, y0 + a, z + .09), (x1, y1 + a, z + .09), (x1, y1 + a, z - .09), (x0, y0 + a, z - .09)], 'ski', n=(0, nn, 0))
            for k in (-1, 1): G.poly([(x0, y0, z + k * .09), (x1, y1, z + k * .09), (x1, y1 - .028, z + k * .09), (x0, y0 - .028, z + k * .09)], 'f_white', n=(0, 0, k)); 
            G.poly([(x0, y0 + .002, z + .03), (x1, y1 + .002, z + .03), (x1, y1 + .002, z - .03), (x0, y0 + .002, z - .03)], 'f_yellow', n=(0, 1, 0))
        for x in (-1.05, 1.05): G.box((x, .13, z), (.34, .2, .15), 'wood', bevel=.02, along=0)
        G.tube([(2.05, .27, z), (1.5, .5, z * .8), (1.28, .62, z * .5)], .014, 'rope', 5)
    kit('desk', join([o, G.done('skis')]), top=round(q[1][1] - q[0][1] + h0, 3), dens=1.)
def kits():
    S.mats(); s = surf; s('phone', 1, .22, col=(.012, .012, .014)); s('phone_glass', 1, .05, col=(.006, .006, .008)); s('phone_trim', 1, .3, col=(.10, .10, .11), metal=1); s('phone_mark', 1, .5, col=(.45, .47, .5)); s('screen_phone', 1, .1, col=(.10, .35, .60)); s('lacquer', 1.2, .22, px=(512, 0, 0)); s('lightwood', 1.6, .35, px=(512, 0, 0)); s('gold', 1, .3, col=(.70, .46, .14), metal=1); s('wire', 1, .3, col=(.62, .62, .62), metal=1); s('ivory', 1, .35, col=(.76, .70, .56)); s('bronze', 1.6, .32, px=(512, 0, 0), metal=.9); s('leather', .8, .38, .6, px=(512, 256, 0)); s('chrome', 1, .15, col=(.72, .73, .75), metal=1); s('cloth', .5, .95, px=(256, 0, 0)); s('china', 1, .12, col=(.80, .80, .78)); s('glass', 1, .03, col=(.8, .9, .9)); s('print_sign', 1, .6, col=(.75, .72, .62)); s('print_trail', 1, .8, col=(.40, .30, .20)); s('ski', 1, .25, col=(.50, .035, .03))
    phone(False); phone(True); guzheng(); gong(); chair(); table(); drift(); rocks_(); sign(); desk(); S.FP.put('fir', 'firkit', (0, 0, 0))
def mids():
    def near():
        S.mats(); w = 60.; r = random.Random(3); L = S.firs(); g = Geo(); hy = lambda x, z: 1.2 * n3(math.cos(TAU * x / w) * 2.2, math.sin(TAU * x / w) * 2.2, z * .06) + .09 * (-22 - z); g.ground(0, w, -21.5, -75, 'snow', hy, 90, 40); g.done('mg', smooth=80)
        for i in range(150): z = -23.5 - 48 * r.random() ** 1.25; x = r.uniform(0, w); o = r.choice(L); q = min(abs((x - c + 30) % 60 - 30) for c in (15, 45)); gap = max(0, min(1, (q - 4.5) / 5)); h = r.uniform(7, 14) * (.30 + .70 * gap); (r.random() < .55 * (1 - gap)) or (z > -30 and r.random() < .35) or heavy(o, (x, hy(x, z) - h * .12, z), r.uniform(0, 360), h / o.dimensions.z, 'mid', mats=[S.snowy(m) for m in o.data.materials])
        return dict(z=-22., w=w, y0=-1., h=19., ppm=70, haze=((.60, .73, .92), .42), mist=(-22, -80), tilt=2.)
    def far(): S.peaks('range', (0, -1.5, -51), (1, .72, 1)); return dict(z=-50., w=200., y0=-2., h=34., ppm=17, haze=((.60, .74, .95), .55), mist=(-55, -165), tilt=2.)
    return [near, far]
