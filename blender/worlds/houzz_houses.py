"""Six house fronts (11 × 8 × 5 m), z −2.5 … 2.5, open at the back (two stand back to back)."""
from kit import *
def wallz(G, x0, x1, y0, y1, z, mat, holes=(), reveal=.14, rmat='white', top=None):
    """a wall that faces the street, with openings (x, y, w, h: centre x, lower edge y); top = [(x, y), …] a gable outline above y1"""
    X = sorted({x0, x1} | {v for h in holes for v in (h[0] - h[2] / 2, h[0] + h[2] / 2)}); Y = sorted({y0, y1} | {v for h in holes for v in (h[1], h[1] + h[3])})
    for a, b in zip(X, X[1:]):
        for c, d in zip(Y, Y[1:]):
            if not any(abs((a + b) / 2 - h[0]) < h[2] / 2 and h[1] < (c + d) / 2 < h[1] + h[3] for h in holes): G.poly([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], mat)
    for x, y, w, h in [q[:4] for q in holes]:
        a, b, c, d = x - w / 2, x + w / 2, y, y + h
        for P in ([(a, c, z), (a, d, z), (a, d, z - reveal), (a, c, z - reveal)], [(b, d, z), (b, c, z), (b, c, z - reveal), (b, d, z - reveal)], [(a, d, z), (b, d, z), (b, d, z - reveal), (a, d, z - reveal)], [(b, c, z), (a, c, z), (a, c, z - reveal), (b, c, z - reveal)]): G.poly(P, rmat)
    if top: G.poly([(x, y, z) for x, y in top], mat, n=(0, 0, 1))
def wallx(G, x, P, mat, s):
    """side wall: outline [(z, y), …] at x, facing s = ±1"""
    G.poly([(x, y, z) for z, y in P], mat, n=(s, 0, 0))
def window(G, x, y, w, h, z, bars=(2, 1), trim=.13, frame='white', shutter=None, sill=True, head=True, deep=.1, sash=True, u=(0, 1)):
    a, b, c, d = x - w / 2, x + w / 2, y, y + h; zz = z - deep; G.poly([(a, c, zz), (b, c, zz), (b, d, zz), (a, d, zz)], 'window', [(u[0], 0), (u[1], 0), (u[1], 1), (u[0], 1)])
    t = .055
    for q in ((x, c + t / 2, w, t), (x, d - t / 2, w, t), (a + t / 2, y + h / 2, t, h), (b - t / 2, y + h / 2, t, h)) + (((x, y + h * .5, w, t * .9),) if sash else ()): G.box((q[0], q[1], zz + .03), (q[2], q[3], .06), frame, skip=((0, 0, -1),), along=0 if q[2] > q[3] else 1)
    nx, ny = bars
    for i in range(1, nx): G.box((a + w * i / nx, y + h / 2, zz + .015), (.028, h - .08, .03), frame, skip=((0, 0, -1), (0, 1, 0), (0, -1, 0)), along=1)
    for i in range(1, ny * (2 if sash else 1)):
        if sash and i == ny: continue
        G.box((x, c + h * i / (ny * (2 if sash else 1)), zz + .015), (w - .08, .028, .03), frame, skip=((0, 0, -1), (1, 0, 0), (-1, 0, 0)), along=0)
    if trim:
        for s in (-1, 1): G.box((x + s * (w / 2 + trim / 2), y + h / 2, z + .02), (trim, h, .04), frame, skip=((0, 0, -1),), along=1)
        G.box((x, d + trim * .6, z + .03), (w + 2 * trim + .04, trim * 1.2, .06), frame, skip=((0, 0, -1),), along=0)
        if head: G.box((x, d + trim * 1.28, z + .06), (w + 2 * trim + .16, .05, .12), frame, skip=((0, 0, -1),), along=0)
    if sill: G.box((x, c - .045, z + .05), (w + 2 * trim + .1, .08, .16), frame, bevel=.01, along=0)
    if shutter:
        sw = w * .46
        for s in (-1, 1):
            cx = x + s * (w / 2 + trim + sw / 2 + .02)
            for q in ((cx - sw / 2 + .04, y + h / 2, .08, h), (cx + sw / 2 - .04, y + h / 2, .08, h), (cx, c + .05, sw, .1), (cx, d - .05, sw, .1), (cx, y + h * .48, sw, .09)): G.box((q[0], q[1], z + .035), (q[2], q[3], .05), shutter, skip=((0, 0, -1),), along=1 if q[3] > q[2] else 0)
            n = int(h / .085)
            for i in range(n): yy = c + .1 + (h - .2) * (i + .5) / n; G.poly([(cx - sw / 2 + .08, yy - .04, z + .05), (cx + sw / 2 - .08, yy - .04, z + .05), (cx + sw / 2 - .08, yy + .045, z + .012), (cx - sw / 2 + .08, yy + .045, z + .012)], shutter)
def door(G, x, y, w, h, z, mat, glass=False, deep=.1, rows=((.1, .32), (.4, .55)), trim=.16):
    zz = z - deep; G.box((x, y + h / 2, zz - .03), (w, h, .06), mat, skip=((0, 0, -1),), along=1)
    for a, b in rows:
        for s in (-1, 1): G.box((x + s * w * .235, y + h * (a + b) / 2, zz + .008), (w * .36, h * (b - a), .03), mat, bevel=.012, skip=((0, 0, -1),), along=1)
    if glass: window(G, x, y + h * .62, w * .74, h * .31, z, (3, 1), 0, 'white', sill=False, head=False, deep=deep - .012, sash=False)
    G.lathe((x + w * .4, y + h * .45, zz), [(0.0, 0), (.045, .0), (.02, .03), (.045, .07), (.04, .1), (0, .115)], 'brass', 8, rot=(90, 0, 0))
    for s in (-1, 1): G.box((x + s * (w / 2 + trim / 2), y + h / 2, z + .025), (trim, h, .05), 'white', skip=((0, 0, -1),), along=1)
    G.box((x, y + h + .1, z + .035), (w + 2 * trim + .06, .2, .07), 'white', skip=((0, 0, -1),), along=0); G.box((x, y + .02, z + .06), (w + .2, .05, .22), 'concrete')
def slope(G, x0, x1, A, B, mat, th=.09, trim='white', gut=True, ends=True):
    """roof slope between eave A = (y, z) and ridge B, over x0 … x1, with fascia, soffit and gutter"""
    (ya, za), (yb, zb) = A, B; L = math.dist(A, B); t = MATS[mat]['tile']; G.poly([(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], mat, [(x0 / t, 0), (x1 / t, 0), (x1 / t, L / t), (x0 / t, L / t)], n=(0, abs(za - zb) + 1e-3, (yb - ya) * (1 if za > zb else -1)))
    if za > zb: G.box(((x0 + x1) / 2, ya - .09, za - .02), (x1 - x0, .18, .035), trim, along=0); G.poly([(x0, ya - .17, za - .03), (x1, ya - .17, za - .03), (x1, ya - .17, za - .6), (x0, ya - .17, za - .6)], trim, n=(0, -1, 0))
    if gut and za > zb: G.tube([(x0, ya - .04, za + .06), (x1, ya - .04, za + .06)], .065, trim, 7)
    if ends:
        for x in (x0, x1): d = Vector((0, yb - ya, zb - za)); q = [Vector((x, ya, za)), Vector((x, yb, zb)), Vector((x, yb - .2, zb)), Vector((x, ya - .2, za))]; e = .02 * (1 if x == x1 else -1); G.poly([(p.x + e, p.y, p.z) for p in q], trim, n=(1 if x == x1 else -1, 0, 0))
def fgable(G, x0, x1, yb, ya, z0, z1, mat, wall, over=.32, trim='white', win=None):
    """front-facing gable roof: ridge along z at the middle, eave height yb, top ya, from z0 (back) to z1 (wall front)"""
    m = (x0 + x1) / 2; k = (ya - yb) / ((x1 - x0) / 2); t = MATS[mat]['tile']; zf = z1 + over; w = (x1 - x0) / 2 + over; ye = ya - k * w; L = math.hypot(w, ya - ye)
    for s in (-1, 1):
        G.poly([(m, ya, zf), (m, ya, z0), (m + s * w, ye, z0), (m + s * w, ye, zf)], mat, [(zf / t, L / t), (z0 / t, L / t), (z0 / t, 0), (zf / t, 0)], n=(s * k, 1, 0)); a = math.atan2(ya - ye, w)      # slopes, then the white barge boards
        G.poly([(m, ya - .02, zf + .03), (m + s * w, ye - .02, zf + .03), (m + s * w, ye - .26, zf + .03), (m, ya - .28, zf + .03)], trim, n=(0, 0, 1)); G.poly([(m, ya + .03, zf + .06), (m + s * (w + .03), ye + .03, zf + .06), (m + s * (w + .03), ye - .05, zf + .06), (m, ya - .05, zf + .06)], trim, n=(0, 0, 1)); G.poly([(m, ya + .03, zf + .06), (m + s * (w + .03), ye + .03, zf + .06), (m + s * (w + .03), ye + .03, zf - .05), (m, ya + .03, zf - .05)], trim, n=(0, 1, 0))
        G.poly([(m, ya - .28, zf + .03), (m + s * w, ye - .26, zf + .03), (m + s * w, ye - .26, z1), (m, ya - .28, z1)], trim, n=(0, -1, 0)); G.tube([(m + s * (w + .04), ye - .02, z0), (m + s * (w + .04), ye - .02, zf)], .06, trim, 6)
    G.poly([(x0, yb, z1), (x1, yb, z1), (m, ya, z1)], wall, n=(0, 0, 1))
def chimney(G, x, z, y0, y1, w=.95, d=.75):
    G.box((x, (y0 + y1) / 2, z), (w, y1 - y0, d), 'brick', skip=((0, -1, 0),)); G.box((x, y1 - .32, z), (w + .1, .16, d + .1), 'brick'); G.box((x, y1 + .04, z), (w + .16, .1, d + .16), 'concrete', bevel=.02); G.lathe((x, y1 + .08, z), [(.17, 0), (.15, .32), (.18, .34), (.18, .4), (.12, .4), (.12, .1)], 'terra', 10)
def lantern(G, x, y, z):
    G.box((x, y + .22, z + .05), (.1, .2, .04), 'dark'); G.box((x, y + .32, z + .13), (.03, .03, .16), 'dark'); G.box((x, y, z + .2), (.15, .24, .15), 'glow_lamp', bevel=.01); G.lathe((x, y + .12, z + .2), [(.15, 0), (.03, .14), (0, .16)], 'dark', 6)
    for a in (-1, 1):
        for b in (-1, 1): G.box((x + a * .078, y, z + .2 + b * .078), (.02, .26, .02), 'dark')
    G.box((x, y - .13, z + .2), (.18, .03, .18), 'dark')
def base(G, x0, x1, z, zb=-2.5, h=.36, mat='brick'):
    G.poly([(x0, 0, z), (x1, 0, z), (x1, h, z), (x0, h, z)], mat)
    for x, s in ((x0, -1), (x1, 1)): wallx(G, x, [(zb, 0), (z, 0), (z, h), (zb, h)], mat, s)
def corners(G, xs, y0, y1, z, w=.16):
    for x, s in xs: G.box((x - s * (w / 2 - .02), (y0 + y1) / 2, z + .012), (w, y1 - y0, .05), 'white', along=1, skip=((0, 0, -1),)); G.box((x + s * .012, (y0 + y1) / 2, z - w / 2 + .03), (.05, y1 - y0, w), 'white', along=1)
def h1():
    G = Geo(); z = 1.35; base(G, -5.3, 5.3, z); W1 = [-3.95, -2.05, 2.05, 3.95]; W2 = [-3.95, -2.05, 0, 2.05, 3.95]
    H = [(x, 1.15, 1.02, 1.75) for x in W1] + [(x, 4.0, 1.02, 1.55) for x in W2] + [(0, .4, 1.15, 2.5)]; wallz(G, -5.3, 5.3, .36, 6.15, z, 'clap', H)
    for x in W1: window(G, x, 1.15, 1.02, 1.75, z, (3, 2), shutter='shut_blue')
    for x in W2: window(G, x, 4.0, 1.02, 1.55, z, (3, 2), shutter='shut_blue' if x else None)
    door(G, 0, .4, 1.15, 2.5, z, 'shut_blue', rows=((.06, .3), (.36, .56), (.62, .92)))
    for s in (-1, 1): wallx(G, s * 5.3, [(-2.5, .36), (z, .36), (z, 6.15), (-.95, 8.0), (-2.5, 7.1)], 'clap', s)
    corners(G, ((-5.3, -1), (5.3, 1)), .36, 6.1, z); G.box((0, 5.98, z + .02), (10.6, .26, .05), 'white', along=0); slope(G, -5.6, 5.6, (6.1, z + .36), (8.05, -.95), 'roof_grey'); slope(G, -5.6, 5.6, (7.1, -2.5), (8.05, -.95), 'roof_grey', gut=False); G.box((0, 8.06, -.95), (11.2, .05, .28), 'roof_grey', bevel=.02)
    chimney(G, 3.7, -.75, 6.8, 8.95)
    # portico
    for x in (-1.12, 1.12): G.lathe((x, .4, 2.2), [(.2, 0), (.2, .08), (.15, .12), (.145, .5), (.12, 2.35), (.16, 2.4), (.19, 2.5)], 'white', 14)
    G.box((0, .2, 1.95), (3.1, .4, 1.2), 'brick', skip=((0, -1, 0),)); G.box((0, .41, 1.96), (3.16, .06, 1.26), 'concrete', bevel=.02); G.box((0, .1, 2.68), (2.2, .2, .4), 'concrete', bevel=.02); G.box((0, 3.05, 1.9), (2.86, .28, 1.15), 'white', bevel=.02); fgable(G, -1.45, 1.45, 3.18, 3.95, z, 2.45, 'roof_grey', 'white', .14)
    for x in (-.95, .95): lantern(G, x, 2.2, z)
    G.tube([(-5.15, 6.0, z + .4), (-5.15, 5.8, z + .1), (-5.15, .5, z + .1), (-5.15, .35, z + .3)], .055, 'white', 7); return G
def h2():
    G = Geo(); z = .7; base(G, -5.3, 5.3, z, h=.5); H = [(-3.1, 1.25, 2.5, 1.6), (3.1, 1.25, 2.5, 1.6), (0, .55, 1.25, 2.45)]; wallz(G, -5.3, 5.3, .5, 4.6, z, 'shake', H)
    for x in (-3.1, 3.1):
        for k, (dx, w) in enumerate(((-.9, .62), (0, 1.05), (.9, .62))): window(G, x + dx, 1.25, w, 1.6, z, (2 if w < 1 else 3, 1), .07 if k == 1 else .03, sill=False, head=False)
        G.box((x, 1.2, z + .05), (2.85, .09, .18), 'white', bevel=.01, along=0); G.box((x, 2.98, z + .04), (2.85, .22, .09), 'white', along=0)
        for s in (-1, 1): G.box((x + s * 1.32, 2.05, z + .03), (.15, 1.75, .06), 'white', along=1)
    door(G, 0, .55, 1.25, 2.45, z, 'wood', glass=True, rows=((.08, .52),))
    for s in (-1, 1): wallx(G, s * 5.3, [(-2.5, .5), (z, .5), (z, 4.4), (-1.5, 7.0), (-2.5, 6.4)], 'shake', s)
    slope(G, -5.7, 5.7, (3.62, 2.75), (7.15, -1.5), 'roof_brown'); slope(G, -5.7, 5.7, (6.5, -2.5), (7.15, -1.5), 'roof_brown', gut=False)
    # porch: deck, piers, tapered columns, railing
    G.box((0, .27, 1.65), (10.7, .5, 1.9), 'brick', skip=((0, -1, 0),)); G.box((0, .53, 1.68), (10.8, .06, 1.98), 'white', bevel=.015, along=0); G.box((0, 3.3, 2.42), (10.7, .34, .26), 'white', bevel=.015, along=0); G.poly([(-5.3, 3.14, z), (5.3, 3.14, z), (5.3, 3.14, 2.5), (-5.3, 3.14, 2.5)], 'white', n=(0, -1, 0))
    for x in (-5., -1.35, 1.35, 5.):
        G.box((x, 1.05, 2.4), (.56, 1.05, .5), 'brick'); G.box((x, 1.6, 2.4), (.66, .08, .6), 'concrete', bevel=.015); a, b, y0, y1 = .2, .14, 1.64, 3.14
        for (dx, dz) in ((0, 1), (1, 0), (0, -1), (-1, 0)): q = (-dz, dx); G.poly([(x + (dx - q[0]) * a, y0, 2.4 + (dz - q[1]) * a), (x + (dx + q[0]) * a, y0, 2.4 + (dz + q[1]) * a), (x + (dx + q[0]) * b, y1, 2.4 + (dz + q[1]) * b), (x + (dx - q[0]) * b, y1, 2.4 + (dz - q[1]) * b)], 'white', n=(dx, 0, dz))
    for a, b in ((-4.72, -1.63), (1.63, 4.72)):
        for y in (.72, 1.42): G.box(((a + b) / 2, y, 2.42), (b - a, .07, .07), 'white', along=0)
        for i in range(int((b - a) / .16)): G.box((a + .08 + i * .16, 1.07, 2.42), (.035, .64, .035), 'white', along=1, skip=((0, 1, 0), (0, -1, 0)))
    for i, w in enumerate((2.5, 2.2)): G.box((0, .1 + .18 * i, 2.98 - i * .28), (w, .2 + .0 * i, .34), 'concrete', bevel=.015)
    # dormer
    wallz(G, -2.3, 2.3, 4.6, 6.1, .95, 'shake', [(-.75, 4.95, 1.1, 1.05), (.75, 4.95, 1.1, 1.05)])
    for x in (-.75, .75): window(G, x, 4.95, 1.1, 1.05, .95, (3, 1), .1, head=False)
    for s in (-1, 1): wallx(G, s * 2.3, [(-1.4, 4.6), (.95, 4.6), (.95, 6.1), (-1.4, 6.1)], 'shake', s)
    fgable(G, -2.3, 2.3, 6.1, 7.75, -2.5, .95, 'roof_brown', 'shake', .42)
    for x in (-2., 0, 2.): y = 7.55 - abs(x) * .72; G.box((x, y - .3, 1.18), (.11, .14, .5), 'white', bevel=.01)
    lantern(G, .98, 2.05, z); chimney(G, -4.1, -.9, 5.4, 8.3, 1.1, .8); return G
def garage(G, x, y, w, h, z, mat='white', rows=4, cols=4, glass=True):
    zz = z - .12; G.poly([(x - w / 2, y, zz), (x + w / 2, y, zz), (x + w / 2, y + h, zz), (x - w / 2, y + h, zz)], mat)
    for r in range(rows):
        for c in range(cols):
            cx, cy = x - w / 2 + w * (c + .5) / cols, y + h * (r + .5) / rows
            if r == rows - 1 and glass: window(G, cx, cy - h / rows * .3, w / cols * .8, h / rows * .6, zz + .1, (2, 1), 0, 'white', sill=False, head=False, deep=.07, sash=False)
            else: G.box((cx, cy, zz + .012), (w / cols * .82, h / rows * .66, .026), mat, bevel=.014, skip=((0, 0, -1),), along=0)
        G.box((x, y + h * r / rows + .008, zz + .002), (w, .016, .008), 'dark')
def h3():
    G = Geo(); zg, z = 2.2, .9; base(G, -5.4, 5.4, z, h=.3)
    wallz(G, -5.4, -.4, 0, 3.4, zg, 'brick', [(-2.9, .02, 3.9, 2.55)]); garage(G, -2.9, .02, 3.9, 2.55, zg); G.box((-2.9, 2.72, zg + .03), (4.3, .28, .08), 'white', along=0)
    for s in (-1, 1): G.box((-2.9 + s * 2.03, 1.3, zg + .025), (.18, 2.6, .06), 'white', along=1)
    fgable(G, -5.4, -.4, 3.4, 6.3, -2.5, zg, 'roof_grey', 'clapw', .36); window(G, -2.9, 3.95, 1.3, 1.2, zg + .01, (3, 1), deep=-.012); G.box((-2.9, 3.42, zg + .02), (5., .18, .05), 'white', along=0)
    for x, s in ((-5.4, -1), (-.4, 1)): wallx(G, x, [(-2.5, 0), (zg, 0), (zg, 3.4), (-2.5, 3.4)], 'brick', s)
    H = [(3.35, 1., 2.3, 1.75), (1.55, 4.1, 1.1, 1.5), (3.35, 4.1, 1.1, 1.5), (.85, .3, 1.25, 2.55)]; H[1] = (.95, 4.1, 1.1, 1.5); H[2] = (3.35, 4.1, 1.9, 1.5); wallz(G, -.4, 5.4, .3, 6.2, z, 'brick', H, rmat='brick')
    window(G, 3.35, 1., 2.3, 1.75, z, (4, 2), 0, shutter='dark'); window(G, .95, 4.1, 1.1, 1.5, z, (3, 2), 0); window(G, 3.35, 4.1, 1.9, 1.5, z, (4, 2), 0, shutter='dark'); door(G, .85, .3, 1.25, 2.55, z, 'shut_red', glass=True, rows=((.07, .27), (.33, .55)))
    for x, y, w in ((3.35, 2.84, 2.5), (.95, 5.69, 1.3), (3.35, 5.69, 2.1)): G.box((x, y + .1, z + .015), (w, .24, .05), 'concrete', bevel=.01, along=0); 
    wallx(G, 5.4, [(-2.5, .3), (z, .3), (z, 6.2), (-1.1, 8.), (-2.5, 7.1)], 'brick', 1); wallx(G, -.4, [(-2.5, 5), (z, 4), (z, 6.2), (-1.1, 8.), (-2.5, 7.1)], 'clapw', -1); G.box((2.5, 6.08, z + .02), (5.8, .24, .06), 'white', along=0); slope(G, -.75, 5.75, (6.15, z + .36), (8.05, -1.1), 'roof_grey'); slope(G, -.75, 5.75, (7.1, -2.5), (8.05, -1.1), 'roof_grey', gut=False)
    G.box((.85, .15, 1.6), (2.2, .3, 1.4), 'brick', skip=((0, -1, 0),)); G.box((.85, .3, 1.62), (2.3, .05, 1.46), 'concrete', bevel=.015); fgable(G, -.25, 1.95, 3.25, 4.0, z, 2.1, 'roof_grey', 'white', .16)
    for x in (.0, 1.72): G.box((x, 1.75, 2.12), (.17, 2.9, .17), 'white', bevel=.015, along=1)
    G.box((.85, 3.18, 1.6), (2.05, .2, 1.2), 'white', along=0); lantern(G, 1.78, 2.1, z); lantern(G, -5.12, 2.15, zg); lantern(G, -.68, 2.15, zg); chimney(G, 4.5, -1.2, 6.6, 8.9); return G
def h1b():
    G = Geo(); z = 1.7; wallz(G, -5.4, 5.4, 0, 3.3, z, 'stucco', [(-3.4, .05, 3.2, 2.7), (1.0, .06, 1.35, 2.75), (3.6, .6, 2.9, 2.2)], .3, 'stucco')
    for i in range(12): G.box((-3.4, .17 + i * .225, z - .22), (3.2, .2, .05), 'cedar', along=0, skip=((0, 0, -1),))
    G.poly([(-5, .05, z - .26), (-1.8, .05, z - .26), (-1.8, 2.75, z - .26), (-5, 2.75, z - .26)], 'dark'); door(G, 1.0, .06, 1.35, 2.75, z, 'cedar', deep=.26, rows=(), trim=0); window(G, 3.6, .6, 2.9, 2.2, z, (3, 1), 0, 'dark', sill=False, head=False, deep=.24, sash=False)
    for x, s in ((-5.4, -1), (5.4, 1)): wallx(G, x, [(-2.5, 0), (z, 0), (z, 3.3), (-2.5, 3.3)], 'stucco', s)
    zu = 2.5; wallz(G, -1.9, 5.4, 3.3, 6.75, zu, 'cedar', [(1.0, 3.9, 4.6, 2.2)], .35, 'dark'); window(G, 1.0, 3.9, 4.6, 2.2, zu, (4, 1), 0, 'dark', sill=False, head=False, deep=.3, sash=False); G.poly([(-1.9, 3.3, z), (5.4, 3.3, z), (5.4, 3.3, zu), (-1.9, 3.3, zu)], 'stucco', n=(0, -1, 0))
    for x, s in ((-1.9, -1), (5.4, 1)): wallx(G, x, [(-2.5, 3.3), (zu, 3.3), (zu, 6.75), (-2.5, 6.75)], 'cedar', s)
    for x in (4.35, 4.75, 5.12): G.box((x, 5.02, zu + .03), (.07, 3.4, .06), 'dark')
    G.box((1.75, 6.85, 0), (7.6, .22, 5.3), 'dark', bevel=.02); G.box((-3.6, 3.38, -.3), (3.7, .2, 4.3), 'dark', bevel=.02); G.box((-3.65, 3.9, 1.6), (3.3, .06, .06), 'steel'); G.poly([(-5.3, 3.5, 1.6), (-2., 3.5, 1.6), (-2., 3.88, 1.6), (-5.3, 3.88, 1.6)], 'glass'); G.box((-4.4, 5.3, -1.2), (1.3, 5.2, 1.2), 'brick', skip=((0, -1, 0),)); G.box((-4.4, 7.95, -1.2), (1.4, .1, 1.3), 'dark'); wallz(G, -5.4, -1.9, 3.3, 6.0, -1.4, 'stucco', [(-2.9, 3.6, 1.3, 2.1)], .1, 'dark'); window(G, -2.9, 3.6, 1.3, 2.1, -1.4, (1, 1), 0, 'dark', sill=False, head=False, sash=False); G.box((-3.65, 6.05, -2.), (3.7, .16, 1.4), 'dark')
    G.box((1., .04, 2.2), (2.2, .08, .9), 'concrete', bevel=.01); lantern(G, 2.0, 2., z); return G
def timbers(G, z, S, w=.17):
    for (xa, ya), (xb, yb) in S:
        L = math.hypot(xb - xa, yb - ya); a = math.degrees(math.atan2(yb - ya, xb - xa)); G.box(((xa + xb) / 2, (ya + yb) / 2, z + .02), (L, w, .06), 'timber', rot=(0, 0, a), along=0, skip=((0, 0, -1),))
def h2b():
    G = Geo(); z, zl = .9, 1.7; wallz(G, -.4, 5.4, 0, 3.2, z, 'brick', [(3.6, 1.0, 2.0, 1.6), (.95, .1, 1.35, 2.5)], .14, 'timber'); wallz(G, -5.3, -.3, 0, 3.2, zl, 'brick', [(-2.8, .9, 2.9, 1.75)], .14, 'timber')
    window(G, 3.6, 1.0, 2.0, 1.6, z, (6, 2), .12, 'timber', head=False); window(G, -2.8, .9, 2.9, 1.75, zl, (9, 2), .12, 'timber', head=False); door(G, .95, .1, 1.35, 2.5, z, 'wood', rows=((.05, .95),), trim=.16)
    G.box((2.5, 3.28, z + .06), (5.9, .2, .22), 'timber', bevel=.015, along=0); G.box((-2.8, 3.28, zl + .06), (5.2, .22, .26), 'timber', bevel=.015, along=0); wallz(G, -.4, 5.4, 3.38, 5.3, z, 'stucco', [(1.4, 3.8, 1.2, 1.2), (3.9, 3.8, 1.2, 1.2)], .1, 'timber'); wallz(G, -5.4, -.2, 3.38, 4.9, zl + .12, 'stucco', [(-2.8, 3.75, 1.9, 1.15)], .1, 'timber')
    window(G, 1.4, 3.8, 1.2, 1.2, z, (4, 1), .1, 'timber', head=False); window(G, 3.9, 3.8, 1.2, 1.2, z, (4, 1), .1, 'timber', head=False); window(G, -2.8, 3.75, 1.9, 1.15, zl + .12, (6, 1), .1, 'timber', head=False)
    timbers(G, z, [((x, 3.38), (x, 5.3)) for x in (-.05, .6, 2.2, 2.65, 3.1, 4.7, 5.32)] + [((2.2, 3.4), (3.1, 5.2)), ((-.4, 5.24), (5.4, 5.24))]); L = zl + .12; timbers(G, L, [((x, 3.38), (x, 4.95)) for x in (-5.3, -4.55, -3.95, -1.65, -1.05, -.3)] + [((-5.4, 4.98), (-.2, 4.98)), ((-4.1, 6.2), (-1.5, 6.2)), ((-2.8, 5.), (-2.8, 7.7)), ((-5.2, 3.45), (-4.6, 4.9)), ((-.4, 3.45), (-1., 4.9)), ((-3.9, 5.05), (-3.1, 6.15)), ((-1.7, 5.05), (-2.5, 6.15))], .16)
    for x, s, zz in ((-5.3, -1, zl), (5.4, 1, z)): wallx(G, x, [(-2.5, 0), (zz, 0), (zz, 5 if s < 0 else 5.3), (-1.3, 8 if s > 0 else 5), (-2.5, 7 if s > 0 else 5)], 'stucco', s)
    slope(G, -.6, 5.75, (5.25, z + .42), (8.05, -1.3), 'roof_brown', trim='timber'); slope(G, -.6, 5.75, (7.0, -2.5), (8.05, -1.3), 'roof_brown', trim='timber', gut=False); fgable(G, -5.4, -.2, 4.95, 8.35, -2.5, L, 'roof_brown', 'stucco', .38, 'timber'); fgable(G, -.1, 2., 2.95, 4.05, z, 1.9, 'roof_brown', 'stucco', .2, 'timber')
    for x in (.08, 1.82): G.box((x, 1.5, 1.9), (.18, 2.95, .18), 'timber', bevel=.02, along=1)
    G.box((.95, .05, 1.6), (2.3, .1, 1.5), 'concrete', bevel=.02); lantern(G, 1.95, 2.0, z); chimney(G, 4.2, -.6, 6.3, 9.1, 1.15, .85); return G
def h3b():
    G = Geo(); z = .7; base(G, -5.2, 5.3, z, h=.6); H = [(1.35, 1.35, 1., 1.85), (3.9, 1.35, 1., 1.85), (-.55, .65, 1.2, 2.6)]; wallz(G, -2.2, 5.3, .6, 6.2, z, 'clap_pink', H + [(1.2, 4.2, 1., 1.6), (3.6, 4.2, 1.7, 1.6), (-.7, 4.2, .9, 1.6)])
    for x in (1.35, 3.9): window(G, x, 1.35, 1., 1.85, z, (2, 1))
    window(G, 3.6, 4.2, 1.7, 1.6, z, (4, 1)); window(G, 1.2, 4.2, 1., 1.6, z, (2, 1)); window(G, -.7, 4.2, .9, 1.6, z, (2, 1)); door(G, -.55, .65, 1.2, 2.6, z, 'shut_blue', glass=True)
    for x, s in ((-4.8, -1), (5.3, 1)): wallx(G, x, [(-2.5, .6), (z, .6), (z, 6.2), (-1.2, 7.6), (-2.5, 6.9)], 'clap_pink', s)
    slope(G, -5., 5.6, (6.2, z + .3), (7.9, -1.3), 'roof_grey'); slope(G, -5., 5.6, (7., -2.5), (7.9, -1.3), 'roof_grey', gut=False); wallz(G, 1.9, 5.3, 6.2, 6.21, z + .02, 'clap_pink'); fgable(G, 1.9, 5.3, 6.2, 8.5, -1.9, z + .02, 'roof_grey', 'shake', .34); G.box((3.6, 6.2, z + .05), (3.5, .16, .1), 'white', along=0); window(G, 3.6, 6.65, .7, .8, z + .03, (2, 1), .08, deep=-.01, head=False)
    # turret: eight sides
    cx, cz, r = -3.55, .75, 1.72; n = 8; V_ = [(cx + r * math.cos(math.radians(22.5 + 45 * k)), cz + r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    for k in range(8):
        a, b = V_[k], V_[(k + 1) % 8]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); nx, nz = (m[0] - cx) / (r * .924), (m[1] - cz) / (r * .924)
        if nz < -.5: continue
        g = Geo(); L = math.dist(a, b); hw = L / 2; wins = [(0, 1.35, .82, 1.85), (0, 4.1, .82, 1.6)] if nz > .3 else []; wallz(g, -hw, hw, .6, 6.35, 0, 'clap_pink', wins); wallz(g, -hw, hw, 0, .6, .03, 'brick')
        for q in wins: window(g, *q, 0, (2, 1), .1)
        for s in (-1, 1): g.box((s * (hw - .05), 3.45, .015), (.13, 5.7, .06), 'white', along=1, skip=((0, 0, -1),))
        for y, h in ((3.65, .2), (6.25, .26)): g.box((0, y, .05), (L + .05, h, .12), 'white', along=0)
        g.box((0, 3.1, .02), (L, .08, .05), 'white', along=0); ang = math.atan2(nx, nz); R_ = Matrix.Rotation(ang, 4, 'Z'); T = Matrix.Translation(V(m[0], 0, m[1])) @ R_
        off = len(G.v); G.v += [T @ v for v in g.v]; G.f += [[i + off for i in f] for f in g.f]; G.uv += g.uv; G.m += g.m
    t = 3.; ro = r + .32; pts = [(cx + ro * math.cos(math.radians(22.5 + 45 * k)), cz + ro * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    for k in range(8):
        a, b = pts[k], pts[(k + 1) % 8]; w = math.dist(a, b); G.poly([(a[0], 6.4, a[1]), (b[0], 6.4, b[1]), (cx, 9.5, cz)], 'roof_grey', [(k * w / t, 0), ((k + 1) * w / t, 0), ((k + .5) * w / t, 3.6 / t)], n=(a[0] + b[0] - 2 * cx, 1, a[1] + b[1] - 2 * cz)); G.box(((a[0] + b[0]) / 2, 6.36, (a[1] + b[1]) / 2), (w + .06, .1, .1), 'white', rot=(0, math.degrees(math.atan2(-(b[1] - a[1]), b[0] - a[0])), 0), along=0); G.poly([(a[0], 6.32, a[1]), (b[0], 6.32, b[1]), (cx, 6.32, cz)], 'white', n=(0, -1, 0))
    G.lathe((cx, 9.4, cz), [(.07, 0), (.03, .18), (.1, .3), (.03, .42), (.02, .8), (0, .82)], 'brass', 8)
    # porch
    G.box((1.75, .3, 1.55), (7.3, .55, 1.7), 'brick', skip=((0, -1, 0),)); G.box((1.75, .6, 1.58), (7.4, .07, 1.78), 'white', bevel=.015, along=0); slope(G, -1.95, 5.55, (3.55, 2.62), (4.05, z), 'roof_grey'); G.box((1.75, 3.33, 2.35), (7.3, .22, .16), 'white', along=0); G.poly([(-1.9, 3.4, z), (5.4, 3.4, z), (5.4, 3.4, 2.5), (-1.9, 3.4, 2.5)], 'white', n=(0, -1, 0))
    PX = [-1.8, .35, 2.4, 4.0, 5.3]
    for x in PX:
        G.lathe((x, .63, 2.35), [(.1, 0), (.1, .8), (.06, .84), (.085, .95), (.055, 1.1), (.05, 1.7), (.075, 1.82), (.05, 1.92), (.1, 1.98), (.1, 2.6)], 'white', 9)
        for s in (-1, 1): G.poly([(x + s * .08, 3.24, 2.36), (x + s * .5, 3.24, 2.36), (x + s * .3, 3.12, 2.36), (x + s * .14, 2.95, 2.36), (x + s * .08, 2.72, 2.36)], 'white', n=(0, 0, 1))
    for a, b in ((.35, 2.4), (2.4, 4.0), (4.0, 5.3)):
        for y in (.8, 1.45): G.box(((a + b) / 2, y, 2.35), (b - a, .06, .06), 'white', along=0)
        for i in range(int((b - a) / .17)): G.lathe((a + .1 + i * .17, .82, 2.35), [(.026, 0), (.018, .1), (.034, .3), (.018, .5), (.026, .6)], 'white', 5)
    for i in range(int(7.1 / .15)): G.box((-1.8 + i * .15, 3.15, 2.35), (.02, .16, .02), 'white', along=1)
    G.box((1.75, 3.06, 2.35), (7.1, .04, .05), 'white', along=0)
    for i in range(3): G.box((-.6, .08 + .17 * i, 3.1 - i * .27), (1.7, .17, .32), 'concrete', bevel=.012)
    lantern(G, .3, 2.2, z); return G
def houses():
    for n, f in (('house_1', h1), ('house_2', h2), ('house_3', h3), ('house_1b', h1b), ('house_2b', h2b), ('house_3b', h3b)): kit(n, f().done(n), dens=.72)
