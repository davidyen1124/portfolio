"""Stuffed manila folder lying flat with a cloth elastic band. back (paper stack, tab, band under it), cover (hinge = left edge, y axis; print over all of it)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('folder', 1024, seed=8); W, H = 2.3, 3.1; bk = k.part('back'); cv = k.part('cover', (-W / 2, 0, .03)); R = random.Random(4)
def manila(n):
    x, y, z = n.W(); g = n.noise(3, 5, .6); c = n.mix(g, '#cfa468', '#dcb67e'); fb = n.noise((70, 70, 70), 3, .7); c = n.mix(n.ss(fb, .58, .78) * .4, c, '#a67c45'); c = n.mix(n.ss(n.gr('dust', .7), .2, .8) * .45, c, '#8f6a3b')
    st = n.ss(n.abs(n.m('SQRT', (x - .55) * (x - .55) + (y - .85) * (y - .85)) - .33 + (n.noise(5, 3) - .5) * .02), .022, .008) * n.ss(n.noise(2.2, 4), .36, .55); c = n.mix(st * .45, c, '#7d5426')    # a mug stood here
    c = n.mix(n.thinedge(.03, .2) * .5, c, '#e9cfa4'); c = n.mix(n.gr('scratch', .5) * .3, c, '#ecd6ae'); c, d = dirt(n, c, .55, '#5c4426'); return out(c, n.clamp(.74 + (fb - .5) * .1 - n.gr('smudge', .4) * .08), 0, fb * .0016 + g * .004, .004)
def pages(n):
    x, y, z = n.W(); l = n.noise((1.3, 1.3, 330), 2, .5); t = n.ss(l, .42, .60); c = n.mix(t, '#b9b1a0', '#efeae0'); c = n.mix(n.ss(n.noise((.4, .4, 60), 2), .60, .66) * .5, c, '#cfd8e2'); c = n.mix(n.ss(n.up(), .7, .9), c, '#efeadf'); c, d = dirt(n, c, .5, '#6b5a40'); return out(c, .9, 0, t * .006, 0)
def web(n):
    x, y, z = n.L(); v = n.sin(y * 420.) ; u = n.sin(x * 560.); c = n.mix(n.ss(v * .6 + u * .4, -.4, .6), '#23262e', '#454a56'); c = n.mix(n.ss(n.noise(3, 5, .7), .5, .8) * .4, c, '#7b7768'); return out(c, .85, 0, (v * .6 + u * .4) * .004, 0)
XU = lambda u: u
def sheetgrid(w, h, nx, ny, t, zf, cx=0, cy=0, edge=0.):
    """thin closed board following z = zf(x, y)"""
    g = [(cx + (XU(i / nx) - .5) * w, cy + (j / ny - .5) * h) for j in range(ny + 1) for i in range(nx + 1)]; m = len(g); V = [(x, y, zf(x, y)) for x, y in g] + [(x, y, zf(x, y) - t) for x, y in g]; I = lambda i, j: j * (nx + 1) + i; F = []
    for j in range(ny):
        for i in range(nx): q = (I(i, j), I(i + 1, j), I(i + 1, j + 1), I(i, j + 1)); F += [q, tuple(a + m for a in q[::-1])]
    B = [I(i, 0) for i in range(nx)] + [I(nx, j) for j in range(ny)] + [I(nx - i, ny) for i in range(nx)] + [I(0, ny - j) for j in range(ny)]
    for a, b in zip(B, B[1:] + B[:1]): F.append((b, a, a + m, b + m))
    return outward(mk('board', V, F))
zb = lambda x, y: .022 + .004 * sin(x * 2) * sin(y * 1.4)
b = sheetgrid(W, H, 6, 8, .022, zb); k.add(bk, b, manila, dens=.8)
tb = prism(rpoly([(-.42, 0), (.42, 0), (.36, .17, .06), (-.36, .17, .06)], .01, 2), .02, 0); k.add(bk, at(tb, (W / 2 - .01, .85, .003), (0, 0, -pi / 2)), manila)
# cover: rises from the hinge, over the stack, corners lifting
def zc(x, y):
    u = (x + W / 2) / W; v = y / (H / 2); r = .03 + (.232 - .03) * (1 - (1 - min(1, u / .17)) ** 2.2) + .050 * sin(pi * min(1, u * 1.02)) * (1 - v * v * .7); r += .030 * smst(u, .78, 1) * smst(-v, .55, 1) + .018 * smst(u, .8, 1) * smst(v, .6, 1); return float(r + .008 * mn.noise(Vector((x * 2.3, y * 2.3, 4))) + .010 * sin(y * 2.1 + 1) * u)
# paper: a few sub-stacks, each a little out of square, bulging in the middle
def zt(x, y): u, v = x / (W / 2), y / (H / 2); return .205 + .055 * (1 - u * u) * (1 - v * v * .8) + .012 * sin(3 * x + y) + .006 * mn.noise(Vector((x * 2, y * 2, 0)))
zt0 = zt
def zt(x, y): return max(.05, min(zt0(x, y), zc(max(-W / 2, min(W / 2, x)), y) - .030))
z0 = .026
for i, (fr, to) in enumerate(((0, .22), (.22, .38), (.38, .64), (.64, .8), (.8, 1.0))):
    w, h = W - .30 - R.uniform(0, .06), H - .16 - R.uniform(0, .08); a = R.uniform(-.018, .018); cx, cy = .085 + R.uniform(-.03, .03), R.uniform(-.03, .03); T = lambda x, y, q: z0 + (zt(x, y) - z0) * q; th = to - fr
    o = sheetgrid(w, h, 8, 10, 0.0, lambda x, y: T(x, y, to)); V = verts(o); m = len(V) // 2; V[m:, 2] = [T(x, y, fr) for x, y in V[m:, :2]]; setverts(o, V); o.data.transform(Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(a, 4, 'Z')); k.add(bk, o, pages, dens=.75)
for w, h, x, y, a, c in ((.9, .62, .74, -1.02, .12, '#e7dfa0'), (1.1, .5, -.35, -1.36, -.05, '#f1ece2')):       # two loose sheets sticking out
    o = sheetgrid(w, h, 5, 4, .006, lambda x, y: .150 + .012 * sin(x * 4)); o.data.transform(Matrix.Translation((x, y, 0)) @ Matrix.Rotation(a, 4, 'Z')); k.add(bk, o, paper(c, .85), dens=.6)
XU = lambda u: .45 * u ** 2 + .55 * u ** 1.15 if u > 0 else 0
c = sheetgrid(W, H, 14, 16, .020, zc); k.add(cv, c, manila, dens=1.1)
nx, ny = 14, 16; g = [((XU(i / nx) - .5) * (W - .03), (j / ny - .5) * (H - .03)) for j in range(ny + 1) for i in range(nx + 1)]; F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
k.special(cv, mk('pr', [(x, y, zc(x, y) + .005) for x, y in g], F, [((g[i][0] / (W - .03)) + .5, g[i][1] / (H - .03) + .5) for f in F for i in f]), 'print', sharp=0)
# spine fold along the hinge
k.add(bk, sweep([(-W / 2, -H / 2 + .01, .016), (-W / 2, 0, .017), (-W / 2, H / 2 - .01, .016)], [(.016 * cos(t), .016 * sin(t)) for t in np.linspace(0, tau, 9)[:-1]], up=(0, 0, 1)), manila, dens=.6)
# elastic band round everything, near the right edge
ex = .78; top = [(ex, y, zc(ex, y) + .012) for y in np.linspace(-H / 2 - .004, H / 2 + .004, 15)]; path = [(ex, -H / 2 - .02, .10)] + top + [(ex, H / 2 + .02, .10), (ex, H / 2 + .005, .004), (ex, 0, .004), (ex, -H / 2 - .005, .004)]
bnd = sweep(path, rrect(.11, .014, .005, 1), closed=True, up=(0, 1, 0)); k.add('band', bnd, web, dens=1.4) if 0 else k.add(bk, bnd, web, dens=1.4)
k.finish(view=(-24, 24), close=(Vector((.75, -1.45, .2)), .5), close2=(Vector((-.9, -1.4, .2)), .45), back=(60, 18))
