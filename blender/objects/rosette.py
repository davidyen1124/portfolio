"""Red and black satin rosette standing (page may hang it): pleated ring, card centre = print, two ribbon tails."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('rosette', 1024, seed=19); p = k.part('rosette'); CZ = .98
def satin(a, b, along):
    def f(n):
        x, y, z = n.L(); t = n.noise((160, 160, 160), 2, .6); c = n.mix(n.noise(3, 4, .6), a, b); c = n.mix(n.ss(n.attr('hem', 'Fac'), .4, .9) * .5, c, n.hsv(a, .5, .9, 1.5)); c = n.mix(n.cav(.10, .1, .8) * .55, c, n.hsv(b, .5, 1.1, .35)); fr = n.ss(n.gr('dust', .7), .3, .9); c = n.mix(fr * .4, c, '#d8b0a8')
        return out(c, n.clamp(.33 + (t - .5) * .2 + n.noise(6, 4) * .1), 0, t * .0014 + n.noise((5, 5, 5), 3, .5, .5) * .006, 0)
    return f
red = satin('#b5161c', '#8c0f16', 0); blk = satin('#17171b', '#0c0c10', 0)
def pleats(r0, r1, n_, amp, y0, dy, lean, seed, thick=.006):
    """box-pleated ring facing -y; V: inner edge gathered, outer edge loops"""
    R = random.Random(seed); V, F, H = [], [], []; m = 8; rows = 5; tot = n_ * m
    ph = [(R.uniform(-.12, .12), R.uniform(.8, 1.2), R.uniform(-.02, .02)) for _ in range(n_)]
    for side in (0, 1):
        for j in range(rows):
            t = j / (rows - 1); r = r0 + (r1 - r0) * t
            for i in range(tot):
                q, u = i // m, (i % m) / m; w = ph[q]; w2 = ph[(q + 1) % n_]; a = tau * (i / tot); prof = [0, .9, 1, .98, .9, .2, -.1, -.05][i % m]; fold = [0, -.10, .25, .5, .75, 1.10, .9, .95][i % m]; a = tau * (q + fold + w[0] * sin(pi * u)) / n_; d = amp * prof * (.45 + .75 * t) * w[1]; rr = r + (w[2] * t) + .012 * t * sin(pi * u * 2)
                y = y0 - d - dy * t + lean * t * t + side * thick; V.append((rr * cos(a), y, CZ + rr * sin(a))); H.append(1 if j == rows - 1 else (.5 if j == rows - 2 else 0))
    I = lambda s, j, i: s * rows * tot + j * tot + i % tot
    for j in range(rows - 1):
        for i in range(tot): F.append((I(0, j, i), I(0, j, i + 1), I(0, j + 1, i + 1), I(0, j + 1, i))); F.append((I(1, j, i), I(1, j + 1, i), I(1, j + 1, i + 1), I(1, j, i + 1)))
    for i in range(tot): F.append((I(0, rows - 1, i), I(0, rows - 1, i + 1), I(1, rows - 1, i + 1), I(1, rows - 1, i))); F.append((I(0, 0, i), I(1, 0, i), I(1, 0, i + 1), I(0, 0, i + 1)))
    o = mk('pleats', V, F); outward(o); attrf(o, 'hem', H); return o
k.add(p, pleats(.24, .515, 20, .075, -.02, .02, .05, 1), red, sharp=70, smart=66, dens=1.); k.add(p, pleats(.22, .385, 18, .060, -.085, .02, .04, 5), blk, sharp=70, smart=66)
def tail(x0, ang, L, w, y, seed, col_):
    R = random.Random(seed); V, F, H = [], [], []; rows, cols = 13, 5; a = radians(ang); d = Vector((sin(a), 0, -cos(a))); s = Vector((cos(a), 0, sin(a)))
    for side in (0, 1):
        for j in range(rows):
            t = j / (rows - 1)
            for i in range(cols):
                u = i / (cols - 1) * 2 - 1; l = L * t - (0 if j < rows - 1 else (1 - abs(u)) * .13) ; c = Vector((x0, y, CZ - .28)) + d * l + s * (u * w * (1 + .06 * t)); c.y += -.045 * sin(t * 4.2 + seed) * t + .022 * sin(u * 2.4 + t * 5 + seed) + .008 * mn.noise(Vector((u * 2, t * 6, seed))) + side * .006; V.append(c); H.append(1 if i in (0, cols - 1) or j == rows - 1 else 0)
    I = lambda s_, j, i: s_ * rows * cols + j * cols + i
    for j in range(rows - 1):
        for i in range(cols - 1): F.append((I(0, j, i), I(0, j, i + 1), I(0, j + 1, i + 1), I(0, j + 1, i))); F.append((I(1, j, i), I(1, j + 1, i), I(1, j + 1, i + 1), I(1, j, i + 1)))
    B = [(0, i) for i in range(cols - 1)] + [(j, cols - 1) for j in range(rows - 1)] + [(rows - 1, i) for i in range(cols - 1, 0, -1)] + [(j, 0) for j in range(rows - 1, 0, -1)]
    for (a0, b0), (a1, b1) in zip(B, B[1:] + B[:1]): F.append((I(0, a0, b0), I(1, a0, b0), I(1, a1, b1), I(0, a1, b1)))
    o = outward(mk('tail', V, F)); attrf(o, 'hem', H); k.add(p, o, col_, sharp=60, dens=.9)
tail(-.15, -14, .74, .125, .012, 1, red); tail(.15, 14, .735, .125, .022, 3, blk); tail(.0, 1.5, .62, .12, .036, 5, red)
card = paper('#ece4d2', .8, .4, .0, .5, .35); gold = metal('#b98f3e', .3, 0, .5, .8, .5, spot=.2)
Y = (pi / 2, 0, 0); k.add(p, at(lathe(rp([(0, 0), (.262, 0), (.262, .012, .003), (0, .016)], n=1), 36), (0, -.165, CZ), Y), card, dens=1.2); k.special(p, plane(.46, .46, '-Y', c=(0, -.1855, CZ), poly=circ(.23, 36)), 'print')
k.add(p, at(lathe([(.248 + .013 * cos(t), .010 + .011 * sin(t)) for t in np.linspace(0, tau, 7)[:-1]], 40, close=True), (0, -.168, CZ), Y), gold, dens=.9)
k.add(p, at(lathe(rp([(0, 0), (.30, 0), (.30, .10), (0, .10)]), 24), (0, .04, CZ), Y), card, dens=.35)
def drop(kk): pass
k.finish(view=(-16, 6), close=(Vector((.2, -.1, 1.2)), .32), close2=(Vector((0, -.05, .35)), .38))
