"""The exclamation mark as a shop-front sign: gelcoat fibreglass, mould seam, scuffs down to the white laminate. bar (origin = its bottom end), dot."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
k = Kit('bang', 1024, seed=23); lod(1, 2); Z0 = 1.46; bar = k.part('bar', (0, 0, Z0)); dot = k.part('dot')
def gel(n):
    x, y, z = n.W(); c = n.mix(n.noise(.9, 4, .55), '#4d12a0', '#6420c4'); c = n.mix(n.ss(z, .2, 5.2) * .25, c, '#7a45cf')      # sun has faded the top
    b = n.noise(7, 6, .72); s = n.max(n.gr('scratch', .31), n.gr('scratch', .5, rot=(.3, 1, .4))); fall = n.ss(n.noise(.75, 3, .5), .46, .66)
    scf = n.ss(s * 1.1 + b * .5, .72, .95) * fall; c = n.mix(n.ss(s, .15, .9) * .4, c, '#a683e0'); c = n.mix(scf * .8, c, '#d3c4ec'); e = n.edge(.10, .05, .5); ch = n.ss(e * .8 + b * .62 + n.gr('pits', .2) * .16, .93, .98); c = n.mix(ch, c, n.mix(n.noise(40, 3), '#cfc9b6', '#efeadb'))
    cr = n.ss(n.voro(1.9, 'DISTANCE_TO_EDGE', v=n.vm('ADD', n.P(), n.scaled(n.noise(3, 3, color=True), .3))), .006, .001) * n.ss(n.noise(.9, 2), .60, .66); c = n.mix(cr * .8, c, '#1e0a3a')      # crazing
    dr = n.ss(n.noise((5.5, 5.5, .28), 4, .6), .55, .75) * n.ss(n.noise(1.2, 3), .4, .7); c = n.mix(dr * .22, c, '#cfc3da'); seam = n.ss(n.abs(y), .014, .004); c = n.mix(seam * .4, c, '#2d0a63'); c, d = dirt(n, c, .7, '#1c1420', .2)
    dust = n.ss(n.up(), .55, 1.) * n.ss(n.noise(4, 6, .7), .35, .8); c = n.mix(dust * .3, c, '#a89fae'); r = n.clamp(.11 + n.gr('smudge', .3) * .16 + scf * .45 + ch * .6 + dr * .15 + dust * .3 + d * .3 + s * .1)
    return out(c, r, 0, n.noise(2.2, 3, .5) * .016 + n.noise(34, 2) * .0006 - ch * .008 + seam * .006 - s * .0012, 0)
steel = metal('#918d86', .34, .1, .9, .9, .4, '#4a3020', spot=.6)
# bar: superellipse sections, wide top, tapering, domed ends
H1 = 5.2; L = H1 - Z0; prof = []
lo_, hi_, zb = .20, .46, Z0 + .05; ZQ = [(zb + lo_ * (1 - cos(t)), .70 + .30 * sin(t)) for t in np.linspace(0, pi / 2, 7)] + [(z, 1.) for z in np.linspace(zb + lo_, H1 - hi_, 7)[1:-1]] + [(H1 - hi_ * (1 - cos(t) ** .74), max(.03, sin(t) ** .74)) for t in np.linspace(pi / 2, 0, 13)]
for z, q in ZQ: t = (z - zb) / (H1 - zb); w = .43 + .32 * t ** .9; prof.append((z, w * q, (.30 + .12 * t) * q))
seg = 44; e = 2.5; V, F = [], []
for z, a, b in prof:
    for i in range(seg): t = tau * i / seg; c, s = cos(t), sin(t); V.append((a * abs(c) ** (2 / e) * (1 if c > 0 else -1), b * abs(s) ** (2 / e) * (1 if s > 0 else -1), z))
n_ = len(prof)
for j in range(n_ - 1): F += [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for i in range(seg)]
F += [tuple(range(seg))[::-1], tuple((n_ - 1) * seg + i for i in range(seg))]; b_ = outward(mk('bar', V, F)); rough_up(b_, .012, 1.1); k.add(bar, b_, gel, sharp=50, smart=70)
k.add(bar, lathe(rp([(.0, Z0), (.20, Z0, .01), (.20, Z0 + .055, .01), (0, Z0 + .055)]), 24), steel); k.add(bar, lathe(rp([(0, 1.30), (.085, 1.30), (.085, Z0 + .01), (0, Z0 + .01)]), 16), steel, dens=.7)
for i in range(4): a = tau * i / 4 + .4; k.add(bar, at(stud(.030, .02, 6), (.145 * cos(a), .145 * sin(a), Z0), (pi, 0, 0)), steel)
for z in (2.2, 4.3):       # wall brackets on the back
    w = np.interp(z, [p[0] for p in prof], [p[2] for p in prof]); k.add(bar, box(.50, .05, .16, .012, 1, 'br', (0, w - .002, z)), steel); [k.add(bar, at(stud(.04, .03, 6), (s * .17, w + .022, z), (-pi / 2, 0, 0)), steel) for s in (-1, 1)]
# dot
R = .675; pr = [(0, 0), (.33, 0, .03), (.40, .03, .06)] + [(R * sin(t), .66 - R * cos(t), 0) for t in np.linspace(.78, pi - .28, 17)] + [(.13, 1.325, .02), (0, 1.325)]; k.add(dot, rough_up(lathe(rp(pr), 40), .008, 1.4), gel, sharp=50, dens=1.); k.add(dot, lathe(rp([(.086, 1.31), (.15, 1.318, .0), (.15, 1.345, .008), (.086, 1.35)]), 20), steel)
k.finish(view=(-16, 5), close=(Vector((.2, -.4, 4.4)), .8), close2=(Vector((0, -.5, 1.2)), .8))
